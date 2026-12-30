#!/usr/bin/env python3
"""Check that rendered direction options really differ, and that none is a banned default look.

Measures per direction (each direction is an element with data-direction="A" etc.; the key
screen inside it is marked data-role="screen", the primary action data-role="primary"):
  surface colour, accent colour (primary action fill), heading font family, body font family,
  median corner radius of controls and cards, median control height, layout archetype
  (data-layout on the screen wrapper; when it is missing in rendered mode, a skeleton fingerprint:
  the vertical order of card, list, field and primary action plus the number of list columns).
A pair counts as similar on a measure when (starting thresholds, tune with use):
  surface deltaE_OK < 0.08 | accent hue difference < 45 deg (both monochrome counts as similar)
  same heading genre | same body genre | radius within 2 px | control height within 4 px | same layout
FAIL when any pair is similar on more than 3 of the 7 measures.
Also FAIL when a direction matches a colour-signature default cluster (data/default-clusters.json)
that DESIGN.md has not allowed, or when its body text or primary-action label fails WCAG 2.2 AA (Floor FL1).

Modes:
  rendered  Playwright opens the page at 390 px and reads computed styles (preferred).
  declared  No browser: reads --dd-* custom properties declared on each [data-direction] element
            (the directions-page template declares them). Reported as declared, not rendered.
  json      --json file with a list of {"letter","surface","accent","heading_family","body_family","radius_px","control_h_px","layout"}.

Usage:
  python3 divergence.py directions.html [--design-md DESIGN.md] [--screenshot shots/directions.png]
  python3 divergence.py directions.html --declared
  python3 divergence.py --json measures.json

Prints JSON on stdout and a one-paragraph summary on stderr. Exit 1 on divergence failure, banned cluster or Floor contrast failure.
"""
import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import colour_math as cm  # noqa: E402

DATA = HERE.parent / "data"
T = {"surface_de": 0.08, "accent_hue": 45, "radius": 2, "control_h": 4}
MAX_SIMILAR = 3

JS = r"""
() => {
  const firstFam = s => (s || '').split(',')[0].trim().replace(/^["']|["']$/g, '');
  const med = a => { a = a.filter(x => !isNaN(x) && x !== null).sort((x, y) => x - y); return a.length ? a[Math.floor(a.length / 2)] : null; };
  const clear = c => !c || c === 'transparent' || /rgba\(.*,\s*0\)$/.test(c);
  const bgOf = el => { while (el) { const c = getComputedStyle(el).backgroundColor; if (!clear(c)) return c; el = el.parentElement; } return 'rgb(255, 255, 255)'; };
  return [...document.querySelectorAll('[data-direction]')].map(sec => {
    const frame = sec.querySelector('[data-role="screen"]') || sec;
    const h = frame.querySelector('h1, h2, h3');
    const p = frame.querySelector('p, li, td, dd');
    const prim = frame.querySelector('[data-role="primary"]') || frame.querySelector('button');
    let accent = null, onAccent = null;
    if (prim) {
      const ps = getComputedStyle(prim);
      accent = clear(ps.backgroundColor) ? (ps.borderTopColor || ps.color) : ps.backgroundColor;
      onAccent = clear(ps.backgroundColor) ? null : ps.color;
    }
    const ctrls = [...frame.querySelectorAll('button, input, select, textarea, [role="button"], [data-role="primary"]')];
    const shaped = [...frame.querySelectorAll('button, input, select, textarea, [data-role="card"], [data-role="primary"]')];
    return {
      letter: sec.dataset.direction,
      surface: bgOf(frame), text: p ? getComputedStyle(p).color : null, text_bg: p ? bgOf(p) : null,
      text_px: p ? parseFloat(getComputedStyle(p).fontSize) : null,
      accent, on_accent: onAccent,
      heading_family: h ? firstFam(getComputedStyle(h).fontFamily) : null,
      body_family: p ? firstFam(getComputedStyle(p).fontFamily) : null,
      radius_px: med(shaped.map(e => parseFloat(getComputedStyle(e).borderTopLeftRadius))),
      layout: frame.dataset.layout || null,
      layout_fingerprint: (() => {
        const parts = [['card', '[data-role="card"]'], ['list', 'ul, ol, table'], ['field', 'input, select, textarea'], ['primary', '[data-role="primary"]']]
          .map(([n, q]) => { const e = frame.querySelector(q); if (!e) return null; const r = e.getBoundingClientRect();
                             return (r.width && r.height) ? [n, Math.round(r.top)] : null; })
          .filter(Boolean).sort((x, y) => x[1] - y[1]).map(x => x[0]);
        const lis = [...frame.querySelectorAll('ul > li, ol > li, tr')].slice(0, 6);
        const cols = new Set(lis.map(e => Math.round(e.getBoundingClientRect().left))).size;
        return parts.join('>') + '|cols=' + cols;
      })(),
      control_h_px: med(ctrls.map(e => e.getBoundingClientRect().height))
    };
  });
}
"""


class DeclaredParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if "data-direction" in d:
            props = dict(re.findall(r"(--dd-[a-z-]+)\s*:\s*([^;]+)", d.get("style", "")))
            self.found.append((d["data-direction"], props))
        if "data-layout" in d and self.found and "__layout" not in self.found[-1][1]:
            self.found[-1][1]["__layout"] = d["data-layout"]


def declared(path):
    text = Path(path).read_text(encoding="utf-8")
    p = DeclaredParser()
    p.feed(text)
    blocks = {m.group(1): dict(re.findall(r"(--dd-[a-z-]+)\s*:\s*([^;]+)", m.group(2)))
              for m in re.finditer(r"\[data-direction=[\"']?([A-Z])[\"']?\]\s*\{([^}]*)\}", text)}
    out = []
    for letter, props in p.found:
        props = {**blocks.get(letter, {}), **props}

        def num(k):
            v = props.get(k)
            m = re.match(r"\s*([\d.]+)", v or "")
            return float(m.group(1)) if m else None

        def fam(k):
            v = props.get(k)
            return v.split(",")[0].strip().strip("'\"") if v else None
        out.append({"letter": letter, "surface": (props.get("--dd-surface") or "").strip() or None,
                    "text": (props.get("--dd-text") or "").strip() or None,
                    "accent": (props.get("--dd-accent") or "").strip() or None,
                    "on_accent": (props.get("--dd-on-accent") or "").strip() or None,
                    "heading_family": fam("--dd-font-heading"), "body_family": fam("--dd-font-body"),
                    "radius_px": num("--dd-radius"), "control_h_px": num("--dd-control-h"), "text_px": num("--dd-text-size"),
                    "layout": props.get("__layout")})
    return out


def rendered(target, shot):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return None, "Playwright not installed"
    url = target if re.match(r"^[a-z]+://", target) else Path(target).resolve().as_uri()
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            pg.goto(url, wait_until="networkidle", timeout=30000)
            data = pg.evaluate(JS)
            if shot:
                Path(shot).parent.mkdir(parents=True, exist_ok=True)
                pg.screenshot(path=shot, full_page=True)
            b.close()
        return data, None
    except Exception as e:  # noqa: BLE001
        return None, f"browser could not render the page ({str(e).splitlines()[0]})"


def genre(family, fg):
    if not family:
        return None
    return fg.get(family.lower(), "unknown:" + family.lower())


def lch(colour):
    c = cm.parse_color(colour) if colour else None
    return cm.srgb_to_oklch(*c[:3]) if c else None


def compare(a, b, fg):
    sim, detail = 0, {}
    ca, cb = cm.parse_color(a["surface"] or ""), cm.parse_color(b["surface"] or "")
    if ca and cb:
        d = cm.oklab_distance(ca, cb)
        detail["surface_deltaE_ok"] = round(d, 3)
        if d < T["surface_de"]:
            sim += 1
            detail["surface"] = "similar"
    la, lb = lch(a.get("accent")), lch(b.get("accent"))
    mono_a = la is None or la[1] < 0.03
    mono_b = lb is None or lb[1] < 0.03
    if mono_a and mono_b:
        sim += 1
        detail["accent"] = "similar (both monochrome)"
    elif not mono_a and not mono_b:
        hd = cm.hue_diff(la[2], lb[2])
        detail["accent_hue_diff"] = round(hd, 1)
        if hd < T["accent_hue"]:
            sim += 1
            detail["accent"] = "similar"
    for k in ("heading_family", "body_family"):
        ga, gb = genre(a.get(k), fg), genre(b.get(k), fg)
        detail[k.replace("family", "genre")] = [ga, gb]
        if ga and ga == gb:
            sim += 1
    for k, t in (("radius_px", T["radius"]), ("control_h_px", T["control_h"])):
        if a.get(k) is not None and b.get(k) is not None:
            ra, rb = min(a[k], 64), min(b[k], 64)
            detail[k] = [a[k], b[k]]
            if abs(ra - rb) <= t:
                sim += 1
    la_, lb_ = a.get("layout"), b.get("layout")
    if la_ or lb_:
        detail["layout"] = [la_, lb_]
        same = la_ == lb_
    else:
        fa, fb = a.get("layout_fingerprint"), b.get("layout_fingerprint")
        detail["layout_fingerprint"] = [fa, fb]
        same = fa is not None and fa == fb
    if same:
        sim += 1
        detail["layout_similar"] = True
    return sim, detail


def allowed_from(design_md):
    if not design_md or not Path(design_md).exists():
        return set()
    text = Path(design_md).read_text(encoding="utf-8")
    sec = re.search(r"^##\s+Allowed clusters\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    return set(re.findall(r"^\s*-\s*([a-z0-9-]+)\s*:", sec.group(1), re.M)) if sec else set()


def cluster_hits(m, clusters, allowed):
    hits = []
    s, a = lch(m.get("surface")), lch(m.get("accent"))
    for cl in clusters:
        sig = cl.get("signature", {})
        keys = [k for k in ("surface", "accent") if k in sig]
        if not keys or cl["id"] in allowed or any(k not in ("surface", "accent") for k in sig):
            continue
        ok = True
        for k in keys:
            v = s if k == "surface" else a
            if v is None:
                ok = False
                break
            L, C, H = v
            g = sig[k]
            ok &= ("L_max" not in g or L <= g["L_max"]) and ("L_range" not in g or g["L_range"][0] <= L <= g["L_range"][1])
            ok &= ("C_min" not in g or C >= g["C_min"]) and ("C_range" not in g or g["C_range"][0] <= C <= g["C_range"][1])
            ok &= "H_range" not in g or cm.hue_in_range(H, g["H_range"])
        if ok:
            hits.append(cl["id"])
    return hits


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", nargs="?", help="directions HTML file or URL")
    ap.add_argument("--json", default="")
    ap.add_argument("--declared", action="store_true", help="skip the browser; read declared --dd-* properties")
    ap.add_argument("--design-md", default="")
    ap.add_argument("--screenshot", default="")
    a = ap.parse_args()
    fg = json.loads((DATA / "axes.json").read_text(encoding="utf-8"))["font_genres"]
    clusters = json.loads((DATA / "default-clusters.json").read_text(encoding="utf-8"))["clusters"]

    notes, how = [], None
    if a.json:
        measures, how = json.loads(Path(a.json).read_text(encoding="utf-8")), "json"
    elif a.target:
        measures = None
        if not a.declared:
            measures, err = rendered(a.target, a.screenshot)
            if measures is not None:
                how = "rendered"
            else:
                notes.append(f"NOT MEASURED (rendered): {err}; fell back to declared properties")
        if measures is None:
            if re.match(r"^[a-z]+://", a.target):
                print(json.dumps({"measured": False, "reason": "no browser and target is a URL"}))
                print("NOT MEASURED: no browser available and declared properties cannot be read from a URL.", file=sys.stderr)
                sys.exit(0)
            measures, how = declared(a.target), "declared"
    else:
        ap.error("give a directions HTML file, a URL, or --json")

    if len(measures) < 2:
        print(json.dumps({"measured": how, "directions": measures, "error": "fewer than two directions found"}))
        print("Found fewer than two [data-direction] elements; nothing to compare. Mark each option with data-direction=\"A\", \"B\", \"C\".", file=sys.stderr)
        sys.exit(1)

    allowed = allowed_from(a.design_md)
    pairs, fails = [], []
    for i in range(len(measures)):
        for j in range(i + 1, len(measures)):
            sim, det = compare(measures[i], measures[j], fg)
            name = measures[i]["letter"] + measures[j]["letter"]
            ok = sim <= MAX_SIMILAR
            pairs.append({"pair": name, "similar_measures": sim, "of": 7, "pass": ok, "detail": det})
            if not ok:
                fails.append(f"pair {name} similar on {sim} of 7 measures")
    floor = []
    for m in measures:
        m["clusters"] = cluster_hits(m, clusters, allowed)
        for cid in m["clusters"]:
            fails.append(f"direction {m['letter']} matches banned default cluster '{cid}'")
        if m.get("text") and m.get("surface"):
            fgc, bgc = cm.parse_color(m["text"]), cm.parse_color(m.get("text_bg") or m["surface"])
            if fgc and bgc:
                r = cm.wcag_ratio(fgc, bgc)
                need = 3.0 if cm.is_large_text(m.get("text_px")) else 4.5
                m["text_ratio"] = round(r, 2)
                if r < need:
                    floor.append(f"direction {m['letter']}: body text {r:.2f}:1 (needs {need})")
        if m.get("accent") and m.get("on_accent"):
            ac, on = cm.parse_color(m["accent"]), cm.parse_color(m["on_accent"])
            if ac and on:
                r = cm.wcag_ratio(on, ac)
                m["on_accent_ratio"] = round(r, 2)
                if r < 4.5:
                    floor.append(f"direction {m['letter']}: primary action label {r:.2f}:1 (needs 4.5)")
    out = {"measured": how, "thresholds": T, "max_similar": MAX_SIMILAR, "directions": measures, "pairs": pairs,
           "divergence_and_cluster_failures": fails, "floor_failures": floor, "allowed_clusters": sorted(allowed),
           "notes": notes + (["Font families are the declared first family; a missing web font may render as a fallback."] if how == "rendered" else [])}
    print(json.dumps(out, indent=2))
    worst = max(pairs, key=lambda p: p["similar_measures"])
    print(f"Divergence check ({how}) on {len(measures)} directions: closest pair {worst['pair']} is similar on "
          f"{worst['similar_measures']} of 7 measures (limit {MAX_SIMILAR}). "
          f"{len(fails)} divergence or banned-cluster failure(s); {len(floor)} Floor contrast failure(s). "
          + ("FAILED: " + "; ".join((fails + floor)[:4]) + "." if fails or floor else "PASS: the options differ measurably and none is a banned default look.")
          + (" " + " ".join(notes) if notes else ""), file=sys.stderr)
    sys.exit(1 if fails or floor else 0)


if __name__ == "__main__":
    main()
