#!/usr/bin/env python3
"""Render a URL or HTML file across the review matrix, screenshot it, and measure it.

Matrix (data/viewports.json): phone 390, tablet 768, desktop 1440 in light and dark;
reduced motion on phone; 320 px reflow; 200% text (simulated). For every render it injects
measure.js (targets, type, overflow, clipping, fixed heights, line length, CLS proxy,
animations) and, at phone and desktop, walks focus with the Tab key (visible indicator,
obscured focus, traps).

Usage:
  shoot.py TARGET [--out DIR] [--quick] [--viewports FILE] [--hook state.js] [--no-shots]
TARGET is an http(s) URL or a local .html path. Writes DIR/shots/*.png and DIR/shoot.json.
Screenshots per render: LABEL.png (first viewport, as seen), LABEL-scroll-N.png (one per scrolled
viewport, up to --max-scrolls), LABEL-full.png (whole page with position:fixed bars hidden, because a
stitched full-page capture paints fixed bars mid-page). Judge sticky and fixed chrome from the viewport shots.
Exit 1 if any measured Floor failure; prints NOT MEASURED and exits 0 if no browser.
"""
from __future__ import annotations

import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _common as C  # noqa: E402
from colour import parse_colour, wcag_ratio  # noqa: E402

FOCUS_JS = r"""
(prev) => {
  const el = document.activeElement;
  if (!el || el === document.body || el === document.documentElement) return null;
  const cs = getComputedStyle(el);
  const r = el.getBoundingClientRect();
  const key = window.__drSel(el);
  const snap = (window.__drUnfocused || {})[key] || null;
  const now = { outline: cs.outlineStyle + ' ' + cs.outlineWidth + ' ' + cs.outlineColor,
    shadow: cs.boxShadow, border: cs.borderTopColor + ' ' + cs.borderTopWidth + ' ' + cs.borderBottomColor + ' ' + cs.borderBottomWidth,
    bg: cs.backgroundColor, deco: cs.textDecorationLine, color: cs.color };
  const outlineOn = cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0;
  let changed = outlineOn;
  if (snap) { for (const k of ['shadow', 'border', 'bg', 'deco', 'color']) if (snap[k] !== now[k]) changed = true; }
  // obscured: is the centre point covered by something that is not the element?
  // SC 2.4.11 (AA) fails only when the focused element is entirely hidden; sample centre + inset corners
  let obscured = false, coveredBy = null, partly = false;
  const pts = [[0.5, 0.5], [0.15, 0.15], [0.85, 0.15], [0.15, 0.85], [0.85, 0.85]]
    .map(([fx, fy]) => [r.left + r.width * fx, r.top + r.height * fy])
    .filter(([x, y]) => x >= 0 && y >= 0 && x <= innerWidth && y <= innerHeight);
  if (!pts.length) { obscured = 'offscreen'; }
  else {
    let covered = 0;
    for (const [x, y] of pts) {
      const hit = document.elementFromPoint(x, y);
      if (hit && hit !== el && !el.contains(hit) && !hit.contains(el) && !(el.labels && Array.from(el.labels).some(l => l.contains(hit)))) {
        covered++; coveredBy = coveredBy || window.__drSel(hit);
      }
    }
    obscured = covered === pts.length;
    partly = covered > 0 && !obscured;
  }
  let outlineContrastBg = null;
  if (outlineOn) { const bg = window.__drBg(el.parentElement || el); outlineContrastBg = bg.rgba; }
  return { selector: key, tag: el.tagName.toLowerCase(), indicator: changed, outlineOn,
    outlineColor: cs.outlineColor, outlineBg: outlineContrastBg, obscured, coveredBy, partly,
    y: Math.round(r.top + scrollY), x: Math.round(r.left) };
}
"""

SNAP_JS = r"""
() => {
  const sel = 'a[href], button, input:not([type=hidden]), select, textarea, summary, [tabindex]:not([tabindex="-1"]), [contenteditable=true]';
  const m = {};
  document.querySelectorAll(sel).forEach(el => {
    const cs = getComputedStyle(el);
    m[window.__drSel(el)] = { shadow: cs.boxShadow,
      border: cs.borderTopColor + ' ' + cs.borderTopWidth + ' ' + cs.borderBottomColor + ' ' + cs.borderBottomWidth,
      bg: cs.backgroundColor, deco: cs.textDecorationLine, color: cs.color };
  });
  window.__drUnfocused = m;
  if (document.activeElement && document.activeElement.blur) document.activeElement.blur();
  return Object.keys(m).length;
}
"""


def add(agg, key, finding, label):
    """Aggregate identical findings across renders; remember where they occurred."""
    if key in agg:
        agg[key]["where"].setdefault("renders", [])
        if label not in agg[key]["where"]["renders"]:
            agg[key]["where"]["renders"].append(label)
    else:
        finding["where"]["renders"] = [label]
        agg[key] = finding


def analyse(m, label, vp, agg, stats):
    touch = vp["width"] < 1024
    is_reflow = vp["name"].startswith("reflow")
    is_text = vp.get("text_scale", 1) != 1
    rule_overflow = "FL4 / WCAG 1.4.10 Reflow" if is_reflow else "FL5 no broken phone layout"
    # page overflow
    sw, cw = m["page"]["scrollWidth"], m["page"]["clientWidth"]
    if sw > cw + 1:
        offenders = ", ".join(o["selector"] for o in m["overflow"][:5]) or "unknown element"
        add(agg, ("hscroll", vp["name"]), C.finding(
            "horizontal-overflow", "Floor",
            f"Page scrolls sideways at {cw}px (content {sw}px wide). Offenders: {offenders}.",
            rule=rule_overflow + ("; FL4 text resize" if is_text else ""),
            fix="Let the offending boxes shrink: max-width:100%, min-width:0 on flex/grid children, wrap long strings (overflow-wrap:anywhere), or scroll tables inside their own container.",
            where={"selector": m["overflow"][0]["selector"] if m["overflow"] else "html"},
            value=sw, threshold=cw), label)
    # targets
    under = [t for t in m["targets"]["items"] if t.get("undersized") and not t.get("spacingException")]
    for t in under:
        add(agg, ("target", t["selector"]), C.finding(
            "target-size", "Floor",
            f"Target '{t['name'] or t['tag']}' is {t['w']}x{t['h']}px and too close to {t.get('conflictsWith') or 'a neighbour'} for the spacing exception.",
            rule="FL6 / WCAG 2.5.8 Target Size (Minimum) 24x24",
            fix="Make the hit area at least 24x24 (design default 48 on touch) with padding or a pseudo-element, or space targets so 24px circles do not overlap.",
            where={"selector": t["selector"]}, value=[t["w"], t["h"]], threshold=24), label)
    if touch:
        small = [t for t in m["targets"]["items"] if t.get("below48") and not t.get("inline") and not (t.get("undersized") and not t.get("spacingException"))]
        if small:
            names = ", ".join(f"{t['selector']} ({t['w']}x{t['h']})" for t in small[:6])
            add(agg, ("target48", vp["name"]), C.finding(
                "target-size-touch-default", "P2",
                f"{len(small)} touch target(s) meet the 24px legal floor but are under the 48px cross-platform design default: {names}.",
                rule="numbers card: 48 cross-platform, 44pt iOS, 48dp Android (Reflex)",
                fix="Raise to 48px (56 for glove use) unless DESIGN.md records a reason.",
                where={"selector": small[0]["selector"]}, value=len(small), threshold=48), label)
    stats.setdefault("targets_checked", 0)
    stats["targets_checked"] = max(stats["targets_checked"], m["targets"]["total"])
    # type
    for f in m["text"]["tiny"]:
        add(agg, ("tiny", f["selector"]), C.finding(
            "text-size-min", "Floor", f"Text '{f['text']}' renders at {f['size']}px (below 12px).",
            rule="FL3 text size: nothing below 12px", fix="Use at least 12px; body 16px.",
            where={"selector": f["selector"]}, value=f["size"], threshold=12), label)
    if not is_text:
        for f in m["text"]["smallBody"]:
            strict = f["tag"] in ("p", "li", "dd", "blockquote")
            add(agg, ("smallbody", f["selector"]), C.finding(
                "body-text-size", "Floor",
                f"Running text ({f['chars']} chars, <{f['tag']}>) at {f['size']}px; web body minimum is 16px.",
                rule="FL3 text size: web body >= 16px", fix="Set body copy to 16px or more.",
                basis="measured" if strict else "suspect",
                where={"selector": f["selector"]}, value=f["size"], threshold=16), label)
        for f in m["text"]["tightBody"]:
            add(agg, ("tight", f["selector"]), C.finding(
                "line-height", "P2", f"Long text with line-height {f['lineHeight']:.2f} (body target 1.5).",
                rule="numbers: body line height about 1.5 (Finish)", fix="Use line-height about 1.5 for body text.",
                where={"selector": f["selector"]}, value=round(f["lineHeight"], 2), threshold=1.5), label)
    if touch and not is_text:
        for i in m["inputs"]:
            if i["size"] < 16:
                add(agg, ("input16", i["selector"]), C.finding(
                    "input-font-size", "Floor", f"Input {i['selector']} font-size {i['size']}px on a touch viewport; iOS Safari zooms the page below 16px.",
                    rule="FL3 inputs on mobile web >= 16px", fix="Set input, select and textarea font-size to 16px or more.",
                    where={"selector": i["selector"]}, value=i["size"], threshold=16), label)
    if vp["name"] == "desktop":
        for l in m["lineLength"]:
            if l["cpl"] > 80:
                add(agg, ("ll", l["selector"]), C.finding(
                    "line-length", "P2", f"About {l['cpl']} characters per line (lint range 40-80, target 45-75).",
                    rule="visual-craft: line length (Finish)", fix="Constrain the text column (max-width about 65ch).",
                    where={"selector": l["selector"]}, value=l["cpl"], threshold=80), label)
    # clipping and fixed heights
    for c_ in m["clipped"]:
        add(agg, ("clip", c_["selector"]), C.finding(
            "clipped-text", "Floor",
            f"Text '{c_['text']}' is cut off (content {c_['scrollW']}x{c_['scrollH']} in a {c_['clientW']}x{c_['clientH']} box with overflow hidden).",
            rule="FL4 resize/reflow, FL5 no clipped labels", fix="Remove fixed height/width on the text box; use min-height and let it wrap.",
            where={"selector": c_["selector"]}), label)
    for c_ in m["ellipsis"]:
        add(agg, ("ell", c_["selector"]), C.finding(
            "truncation", "P3", f"'{c_['text']}' is truncated with an ellipsis; confirm it is not decision-critical and has an escape (tooltip, detail view).",
            rule="web-floor-checklist: truncation never hides decision-critical text (Reflex)", fix="Wrap, or provide the full text on focus/tap.",
            basis="suspect", where={"selector": c_["selector"]}), label)
    for fh in m["fixedHeight"]:
        if fh["clips"]:
            add(agg, ("fhclip", fh["selector"]), C.finding(
                "fixed-height-text", "Floor",
                f"Text box '{fh['text']}' has a fixed height {fh['declared']} but its content needs {fh['natural']}px.",
                rule="FL4 never fix the height of a container that holds text", fix="Replace height with min-height; allow wrapping. Tall scripts (Devanagari, Tamil) need more line height.",
                where={"selector": fh["selector"]}, value=fh["natural"], threshold=fh["height"]), label)
        else:
            add(agg, ("fh", fh["selector"]), C.finding(
                "fixed-height-text", "P2",
                f"Text box '{fh['text']}' has a fixed height {fh['declared']}; it fits now but will clip with larger text or another script.",
                rule="FL4 (preventive) use min-height", fix="Use min-height instead of height.",
                where={"selector": fh["selector"]}), label)
    if m["headings"]["h1"] != 1 and vp["name"] == "desktop":
        add(agg, ("h1",), C.finding(
            "heading-structure", "P2", f"Page has {m['headings']['h1']} <h1> elements (expected one).",
            rule="WCAG 1.3.1 semantic structure", fix="One h1 naming the screen; nest h2-h6 below it.",
            where={"selector": "h1"}, value=m["headings"]["h1"], threshold=1), label)
    if not m.get("lang") and vp["name"] == "desktop":
        add(agg, ("lang",), C.finding(
            "page-language", "Floor", "<html> has no lang attribute.", rule="WCAG 3.1.1 Language of Page (A)",
            fix="Set <html lang=\"en\"> (or the page's language).", where={"selector": "html"}), label)
    if m.get("cls") is not None and m["cls"] > 0.1 and not is_text:
        add(agg, ("cls", vp["name"]), C.finding(
            "layout-shift", "P2", f"Layout shift score {m['cls']:.3f} during load (lab proxy; budget 0.1 at p75 in the field).",
            rule="web-floor-checklist: layout shift under 0.1 (Reflex)", fix="Reserve space for images, fonts and async content; skeletons must match the final layout.",
            where={"selector": "document"}, value=round(m["cls"], 3), threshold=0.1), label)


def analyse_reduced(m, label, agg):
    anims = m.get("animations") or []
    moving = [a for a in anims if a.get("iterations") in (None, float("inf"), "Infinity") or (a.get("duration") or 0) > 0]
    if moving:
        names = ", ".join(a["selector"] for a in moving[:5])
        add(agg, ("rm",), C.finding(
            "reduced-motion", "Floor",
            f"{len(moving)} animation(s) still running with prefers-reduced-motion: reduce ({names}). Confirm whether they move, zoom or parallax; opacity/colour changes are allowed.",
            rule="FL10 motion safety / WCAG 2.3.3, 2.2.2", basis="suspect",
            fix="Wrap movement in @media (prefers-reduced-motion: no-preference) or swap to a fade.",
            where={"selector": moving[0]["selector"]}), label)


def focus_walk(page, label, agg, stats, limit=80):
    count = page.evaluate(SNAP_JS)
    if count == 0:
        return 0
    page.mouse.click(1, 1)  # neutral start
    page.evaluate("document.activeElement && document.activeElement.blur && document.activeElement.blur()")
    seen, prev_sel, repeat = [], None, 0
    for _ in range(min(limit, count + 6)):
        page.keyboard.press("Tab")
        info = page.evaluate(FOCUS_JS, None)
        if not info:
            prev_sel, repeat = None, 0  # focus left the page (browser chrome): not a trap
            continue
        if info["selector"] == prev_sel:
            repeat += 1
            if repeat < 3:
                continue
            if repeat >= 3:
                add(agg, ("trap", info["selector"]), C.finding(
                    "keyboard-trap", "Floor", f"Focus stays on {info['selector']} after repeated Tab presses.",
                    rule="FL7 / WCAG 2.1.2 No Keyboard Trap", fix="Let Tab move on; trap focus only inside an open modal and release it on close.",
                    where={"selector": info["selector"]}), label)
                break
        else:
            repeat = 0
        if repeat:
            continue  # same element again: keep pressing to test for a trap
        prev_sel = info["selector"]
        if info["selector"] in [s["selector"] for s in seen]:
            break  # wrapped around
        seen.append(info)
        if not info["indicator"]:
            add(agg, ("nofocus", info["selector"]), C.finding(
                "focus-visible", "Floor", f"No visible focus indicator on {info['tag']} {info['selector']}.",
                rule="FL7 / WCAG 2.4.7 Focus Visible", fix="Add a :focus-visible style (2px outline with 3:1 contrast, offset 2px). Never outline:none without a replacement.",
                where={"selector": info["selector"]}), label)
        elif info["outlineOn"] and info.get("outlineBg"):
            oc = parse_colour(info["outlineColor"])
            bg = tuple(info["outlineBg"])
            if oc and oc[3] > 0:
                ratio = wcag_ratio(oc, bg)
                if ratio < 3.0:
                    add(agg, ("focusc", info["selector"]), C.finding(
                        "focus-contrast", "Floor", f"Focus outline contrast {ratio:.2f}:1 against its background on {info['selector']}.",
                        rule="FL1 focus indicators 3:1 / WCAG 1.4.11", fix="Use an outline colour with at least 3:1 against the adjacent background.",
                        where={"selector": info["selector"]}, value=round(ratio, 2), threshold=3.0), label)
        if info.get("partly"):
            add(agg, ("partly", info["selector"]), C.finding(
                "focus-partly-obscured", "P2", f"Focused {info['selector']} is partly covered by {info['coveredBy']}.",
                rule="WCAG 2.4.12 Focus Not Obscured (Enhanced, AAA)", fix="Add scroll-padding for sticky chrome so the whole focused element shows.",
                where={"selector": info["selector"]}), label)
        if info["obscured"] is True:
            add(agg, ("obscured", info["selector"]), C.finding(
                "focus-obscured", "Floor", f"Focused {info['selector']} is entirely covered by {info['coveredBy']}.",
                rule="FL7 / WCAG 2.4.11 Focus Not Obscured (Minimum)", fix="Add scroll-padding for sticky headers/footers or move the overlay.",
                where={"selector": info["selector"]}), label)
    # visual order: large upward jumps in the same column
    jumps = sum(1 for a, b in zip(seen, seen[1:]) if b["y"] < a["y"] - 80 and abs(b["x"] - a["x"]) < 200)
    if jumps:
        add(agg, ("order",), C.finding(
            "focus-order", "P2", f"{jumps} place(s) where Tab jumps back up the page; confirm order follows the visual order.",
            rule="FL7 / WCAG 2.4.3 Focus Order", basis="suspect", fix="Match DOM order to visual order; avoid positive tabindex.",
            where={"selector": seen[0]["selector"] if seen else ""}), label)
    stats["focus_stops_" + label] = len(seen)
    return len(seen)


HIDE_FIXED_JS = r"""
() => { const hidden = [];
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    if (cs.position === 'fixed' && cs.visibility !== 'hidden') { el.setAttribute('data-dr-hidden-fixed', el.style.visibility || ''); el.style.visibility = 'hidden'; hidden.push(window.__drSel ? window.__drSel(el) : el.tagName); }
  }
  return hidden; }
"""
RESTORE_FIXED_JS = r"""
() => { for (const el of document.querySelectorAll('[data-dr-hidden-fixed]')) { el.style.visibility = el.getAttribute('data-dr-hidden-fixed'); el.removeAttribute('data-dr-hidden-fixed'); } }
"""


def capture(page, shots, label, max_scrolls):
    """Viewport-true screenshots. A full-page capture paints position:fixed bars wherever the stitched
    viewport happened to be (often mid-page), so instead:
      LABEL.png             the first viewport, exactly as a user sees it (fixed bars in place);
      LABEL-scroll-N.png    one viewport per scroll step (fixed bars in place on every frame);
      LABEL-full.png        the whole page with position:fixed elements hidden (content only).
    Returns (files, info)."""
    files = []
    page.evaluate("window.scrollTo({top: 0, left: 0, behavior: 'instant'})")
    page.wait_for_timeout(80)
    f = shots / f"{label}.png"
    page.screenshot(path=str(f))
    files.append(str(f))
    vh = page.evaluate("innerHeight")
    total = page.evaluate("Math.max(document.documentElement.scrollHeight, document.body ? document.body.scrollHeight : 0)")
    step = max(200, int(vh * 0.85))
    n, y = 0, 0
    while y + vh < total and n < max_scrolls:
        y += step
        n += 1
        page.evaluate(f"window.scrollTo({{top: {y}, left: 0, behavior: 'instant'}})")
        page.wait_for_timeout(80)
        f = shots / f"{label}-scroll-{n}.png"
        page.screenshot(path=str(f))
        files.append(str(f))
    page.evaluate("window.scrollTo({top: 0, left: 0, behavior: 'instant'})")
    hidden = page.evaluate(HIDE_FIXED_JS)
    f = shots / f"{label}-full.png"
    page.screenshot(path=str(f), full_page=True)
    files.append(str(f))
    page.evaluate(RESTORE_FIXED_JS)
    return files, {"page_height": total, "viewport_height": vh, "scroll_shots": n,
                   "truncated": y + vh < total, "fixed_hidden_in_full": hidden[:10]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--out", default="design-review-out")
    ap.add_argument("--quick", action="store_true", help="phone light + reflow-320 only")
    ap.add_argument("--viewports")
    ap.add_argument("--hook", help="JS file evaluated after load (open a menu, fill a form, trigger a state)")
    ap.add_argument("--no-shots", action="store_true")
    ap.add_argument("--max-scrolls", type=int, default=5, help="viewport screenshots per render after the first (default 5)")
    a = ap.parse_args(argv)

    res = C.new_result("shoot", a.target)
    out = pathlib.Path(a.out)
    shots = out / "shots"
    try:
        C.target_to_url(a.target)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    try:
        pw, browser = C.launch_browser()
    except C.BrowserUnavailable as exc:
        for chk in ("screenshots", "target-size", "text-size", "overflow/clipping", "focus-visible", "reflow-320", "text-200", "reduced-motion"):
            C.not_measured(res, chk, str(exc))
        return C.emit(res, str(out / "shoot.json"))

    vps = C.load_viewports(a.viewports)
    measure_js = C.script_path("measure.js").read_text(encoding="utf-8")
    renders = []
    if a.quick:
        renders.append(({**vps["core"][0]}, "light", "no-preference"))
        renders.append(({**vps["stress"][0]}, "light", "no-preference"))
    else:
        for vp in vps["core"]:
            for theme in vps.get("themes", ["light"]):
                renders.append((vp, theme, "no-preference"))
        rm = next((v for v in vps["core"] if v["name"] == vps.get("reduced_motion_on", "phone")), vps["core"][0])
        renders.append((rm, "light", "reduce"))
        for vp in vps["stress"]:
            renders.append((vp, "light", "no-preference"))

    agg, stats, shot_files, bodies = {}, {}, [], {}
    try:
        for vp, theme, motion in renders:
            label = f"{vp['name']}-{theme}" + ("-reduced-motion" if motion == "reduce" else "")
            ctx, page = C.open_page(browser, a.target, width=vp["width"], height=vp["height"],
                                    color_scheme=theme, reduced_motion=motion,
                                    text_scale=vp.get("text_scale", 1.0), hook=a.hook)
            try:
                m = page.evaluate(measure_js, {"max": 400})
                bodies[label] = page.evaluate("getComputedStyle(document.body).backgroundColor + '|' + getComputedStyle(document.body).color")
                if motion == "reduce":
                    analyse_reduced(m, label, agg)
                else:
                    analyse(m, label, vp, agg, stats)
                if theme == "light" and motion != "reduce" and vp["name"] in ("phone", "desktop"):
                    focus_walk(page, label, agg, stats)
                if not a.no_shots:
                    shots.mkdir(parents=True, exist_ok=True)
                    files, info = capture(page, shots, label, a.max_scrolls)
                    shot_files += files
                    stats.setdefault("capture", {})[label] = info
            finally:
                ctx.close()
    finally:
        browser.close()
        pw.stop()

    res["checks_run"] = ["render-matrix", "horizontal-overflow", "target-size (2.5.8 incl. spacing exception)",
                         "text-size", "input-font-size", "line-length", "line-height", "clipped-text",
                         "fixed-height-text", "heading-count", "page-language", "layout-shift (lab proxy)",
                         "reduced-motion animations", "keyboard focus walk (visible, obscured, trap, order)"]
    if any("text-200" in k for k in bodies):
        stats["text_200_method"] = "simulated: computed font sizes x2 (no text-only zoom in headless Chromium)"
    light = {k.split("-light")[0]: v for k, v in bodies.items() if "-light" in k and "reduced" not in k}
    dark = {k.split("-dark")[0]: v for k, v in bodies.items() if "-dark" in k}
    same = [k for k in dark if light.get(k) == dark[k]]
    if dark and len(same) == len(dark):
        stats["dark_theme"] = "page does not respond to prefers-color-scheme: dark renders equal light"
    res["findings"] = list(agg.values())
    res["stats"] = {**stats, "renders": [r for r in bodies], "screenshots": shot_files}
    C.not_measured(res, "real-device touch, screen reader, outdoor legibility", "needs a human on a real device")
    nf = sum(1 for f in res["findings"] if f["severity"] == "Floor" and f["basis"] == "measured")
    res["summary"] = (f"shoot: rendered {len(bodies)} configurations of {a.target} and saved {len(shot_files)} screenshots in {shots}. "
                      f"Measured Floor failures: {nf}; other findings: {len(res['findings']) - nf}. "
                      + (stats.get("dark_theme", "") + ". " if stats.get("dark_theme") else "")
                      + "Open the screenshots before judging hierarchy, copy or states; numbers here cover only mechanics.")
    return C.emit(res, str(out / "shoot.json"))


if __name__ == "__main__":
    sys.exit(main())
