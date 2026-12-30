"""Shared helpers for design-review scripts: result schema, output, browser access.

Result schema (every script):
{
  "tool": str, "version": str, "target": str|None,
  "status": "ok" | "partial" | "not_measured",
  "checks_run": [str],                     # what was actually measured
  "not_measured": [{"check": str, "reason": str}],
  "findings": [Finding], "stats": {...}, "summary": str
}
Finding = {"check", "tier": Floor|Reflex|Finish, "severity": Floor|P1|P2|P3,
           "basis": measured|inspected|suspect, "rule", "message", "fix",
           "where": {"selector"|"file"|"line"|"viewport"|...}, "value", "threshold"}
"basis":"suspect" = a pattern matched that a human or the model must confirm.
Exit code: 1 if any finding has severity Floor and basis measured; else 0.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

VERSION = "1.0.0"
SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = SKILL_DIR / "data"

SEVERITY_ORDER = {"Floor": 0, "P1": 1, "P2": 2, "P3": 3}


def new_result(tool: str, target=None) -> dict:
    return {
        "tool": tool, "version": VERSION, "target": target, "status": "ok",
        "checks_run": [], "not_measured": [], "findings": [], "stats": {}, "summary": "",
    }


def finding(check, severity, message, *, rule="", fix="", where=None, value=None,
            threshold=None, basis="measured", tier=None):
    if tier is None:
        tier = {"Floor": "Floor", "P1": "Reflex", "P2": "Reflex", "P3": "Finish"}[severity]
    f = {"check": check, "tier": tier, "severity": severity, "basis": basis,
         "rule": rule, "message": message, "fix": fix, "where": where or {}}
    if value is not None:
        f["value"] = value
    if threshold is not None:
        f["threshold"] = threshold
    return f


def not_measured(result: dict, check: str, reason: str):
    result["not_measured"].append({"check": check, "reason": reason})
    print(f"NOT MEASURED: {check}: {reason}", file=sys.stderr)


def floor_failures(result: dict) -> int:
    return sum(1 for f in result["findings"]
               if f["severity"] == "Floor" and f.get("basis") == "measured")


def emit(result: dict, out_path: str | None = None) -> int:
    """Print JSON to stdout (and to out_path if given), summary paragraph to stderr. Return exit code."""
    result["findings"].sort(key=lambda f: (SEVERITY_ORDER.get(f["severity"], 9), f["check"]))
    if result["not_measured"] and result["status"] == "ok":
        result["status"] = "partial" if result["checks_run"] else "not_measured"
    if not result["summary"]:
        result["summary"] = default_summary(result)
    text = json.dumps(result, indent=2, ensure_ascii=False)
    if out_path:
        pathlib.Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(out_path).write_text(text, encoding="utf-8")
    print(text)
    print("\n" + result["summary"], file=sys.stderr)
    return 1 if floor_failures(result) else 0


def default_summary(result: dict) -> str:
    counts = {}
    for f in result["findings"]:
        key = f"{f['severity']}" + (" (to confirm)" if f.get("basis") == "suspect" else "")
        counts[key] = counts.get(key, 0) + 1
    parts = ", ".join(f"{v} {k}" for k, v in sorted(counts.items())) or "no findings"
    s = (f"{result['tool']}: {parts}. Ran {len(result['checks_run'])} check(s)"
         f"{': ' + ', '.join(result['checks_run']) if result['checks_run'] else ''}.")
    if result["not_measured"]:
        s += " NOT MEASURED: " + "; ".join(f"{n['check']} ({n['reason']})" for n in result["not_measured"]) + "."
    nf = floor_failures(result)
    s += f" Floor failures (measured): {nf}."
    return s


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def load_viewports(path=None):
    p = pathlib.Path(path) if path else DATA_DIR / "viewports.json"
    return load_json(p)


def target_to_url(target: str) -> str:
    if "://" in target or target.startswith("data:") or target.startswith("about:"):
        return target
    p = pathlib.Path(target).expanduser().resolve()
    if not p.exists():
        raise FileNotFoundError(f"target not found: {target}")
    return p.as_uri()


# ---------------------------------------------------------------- browser

class BrowserUnavailable(Exception):
    pass


def launch_browser():
    """Return (playwright, browser). Raise BrowserUnavailable with a reason otherwise."""
    try:
        from playwright.sync_api import sync_playwright  # noqa: WPS433
    except Exception as exc:  # pragma: no cover - depends on env
        raise BrowserUnavailable(
            f"Python Playwright not importable ({exc.__class__.__name__}); "
            "install with: pip install playwright && playwright install chromium")
    try:
        pw = sync_playwright().start()
    except Exception as exc:
        raise BrowserUnavailable(f"Playwright failed to start: {exc}")
    try:
        browser = pw.chromium.launch()
    except Exception as exc:
        pw.stop()
        raise BrowserUnavailable(
            f"Chromium could not launch ({str(exc).splitlines()[0][:160]}); "
            "try: playwright install chromium")
    return pw, browser


def open_page(browser, target, *, width=390, height=844, color_scheme="light",
              reduced_motion="no-preference", text_scale=1.0, wait_ms=400, hook=None):
    """Open target in a fresh context with the given emulation. Returns (context, page)."""
    ctx = browser.new_context(viewport={"width": width, "height": height},
                              color_scheme=color_scheme, reduced_motion=reduced_motion,
                              device_scale_factor=1, has_touch=width < 1024)
    ctx.add_init_script(CLS_INIT_JS)
    ctx.add_init_script(SELECTOR_JS)
    ctx.add_init_script(BG_JS)
    page = ctx.new_page()
    page.goto(target_to_url(target), wait_until="load", timeout=30000)
    try:
        page.wait_for_load_state("networkidle", timeout=5000)
    except Exception:
        pass
    if text_scale and text_scale != 1.0:
        scale_text(page, text_scale)
    if hook:
        page.evaluate(pathlib.Path(hook).read_text(encoding="utf-8"))
    page.wait_for_timeout(wait_ms)
    return ctx, page


def scale_text(page, factor: float):
    """Approximate browser text-only zoom: multiply every element's computed font-size.

    Chromium has no text-only zoom in Playwright, so this is a simulation. Layout
    effects (clipping, overflow) are realistic; it is labelled 'simulated' in output.
    """
    page.evaluate(
        """(f) => {
          const els = Array.from(document.querySelectorAll('body, body *'));
          const sizes = els.map(e => parseFloat(getComputedStyle(e).fontSize) || 0);
          els.forEach((e, i) => { if (sizes[i]) e.style.setProperty('font-size', (sizes[i]*f)+'px', 'important'); });
        }""", factor)


CLS_INIT_JS = """
window.__drCLS = 0;
try {
  new PerformanceObserver((list) => {
    for (const e of list.getEntries()) { if (!e.hadRecentInput) window.__drCLS += e.value; }
  }).observe({type: 'layout-shift', buffered: true});
} catch (e) { window.__drCLS = null; }
"""


SELECTOR_JS = """
window.__drSel = function(el) {
  if (!el || el.nodeType !== 1) return '';
  if (el.id) return '#' + CSS.escape(el.id);
  const parts = [];
  let cur = el, depth = 0;
  while (cur && cur.nodeType === 1 && depth < 5) {
    let p = cur.tagName.toLowerCase();
    if (cur.id) { parts.unshift('#' + CSS.escape(cur.id)); break; }
    const cls = Array.from(cur.classList).filter(c => !/^(is-|has-)/.test(c)).slice(0, 2);
    if (cls.length) p += '.' + cls.map(c => CSS.escape(c)).join('.');
    const parent = cur.parentElement;
    if (parent) {
      const sib = Array.from(parent.children).filter(s => s.tagName === cur.tagName);
      if (sib.length > 1) p += ':nth-of-type(' + (sib.indexOf(cur) + 1) + ')';
    }
    parts.unshift(p);
    cur = parent; depth++;
  }
  return parts.join(' > ');
};
"""


BG_JS = """
window.__drParse = function(c) {
  if (!c) return null;
  const m = c.match(/^rgba?\\(([^)]+)\\)$/);
  if (!m) {
    // non-sRGB syntax (oklch(), color(), lab()): rasterise one pixel to read sRGB
    try {
      const cv = window.__drCanvas || (window.__drCanvas = document.createElement('canvas'));
      cv.width = cv.height = 1;
      const g = cv.getContext('2d', { willReadFrequently: true });
      g.clearRect(0, 0, 1, 1); g.fillStyle = '#000'; g.fillStyle = c; g.fillRect(0, 0, 1, 1);
      const d = g.getImageData(0, 0, 1, 1).data;
      return [d[0], d[1], d[2], d[3] / 255];
    } catch (e) { return null; }
  }
  const p = m[1].replace(/\\//g, ' ').replace(/,/g, ' ').trim().split(/\\s+/).map(parseFloat);
  return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1];
};
// Effective background behind el: composite ancestor background-colors until opaque.
// Returns {rgba:[r,g,b,a], unresolved: reason|null}. Images/gradients => unresolved.
window.__drBg = function(el) {
  const layers = [];
  let unresolved = null;
  for (let cur = el; cur && cur.nodeType === 1; cur = cur.parentElement) {
    const cs = getComputedStyle(cur);
    if (cs.backgroundImage && cs.backgroundImage !== 'none') { unresolved = 'background-image or gradient behind text'; break; }
    if (cs.backdropFilter && cs.backdropFilter !== 'none') { unresolved = 'backdrop-filter behind text'; }
    const c = window.__drParse(cs.backgroundColor);
    if (c && c[3] > 0) { layers.push(c); if (c[3] >= 1) break; }
  }
  // canvas: white, or Chromium's dark canvas when the page opts into color-scheme: dark
  const darkCanvas = matchMedia('(prefers-color-scheme: dark)').matches &&
    /dark/.test(getComputedStyle(document.documentElement).colorScheme || '');
  let out = darkCanvas ? [18, 18, 18, 1] : [255, 255, 255, 1];
  for (let i = layers.length - 1; i >= 0; i--) {
    const t = layers[i], a = t[3];
    out = [t[0]*a + out[0]*(1-a), t[1]*a + out[1]*(1-a), t[2]*a + out[2]*(1-a), 1];
  }
  return { rgba: out, unresolved };
};
"""


def script_path(name: str) -> pathlib.Path:
    return pathlib.Path(__file__).resolve().parent / name


def read_text_safe(path) -> str:
    try:
        return pathlib.Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def find_design_md(start=None):
    """Look for DESIGN.md next to the target or in cwd and parents."""
    candidates = []
    if start:
        p = pathlib.Path(start)
        if p.exists():
            base = p if p.is_dir() else p.parent
            candidates += [base] + list(base.parents)[:3]
    cwd = pathlib.Path(os.getcwd())
    candidates += [cwd] + list(cwd.parents)[:2]
    for d in candidates:
        f = d / "DESIGN.md"
        if f.exists():
            return f
    return None
