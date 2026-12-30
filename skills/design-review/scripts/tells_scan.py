#!/usr/bin/env python3
"""Scan for generic default-look tells: banned clusters (data/default-clusters.json) and layout/type tells.

Usage: tells_scan.py [--url TARGET] [--src PATH ...] [--design-md DESIGN.md] [--viewport desktop] [--out FILE]
  --url   rendered scan (Playwright) of a URL or HTML file: dominant surface, accent, gradients,
          glows, clip-text, backdrop-filter, fonts, card kits, nested cards (boxes >= 120 px, padded), uniform radius/padding,
          all-primary buttons, template chrome, pure black/white surfaces, grey text on colour.
  --src   static scan of source files for the same signals where a source pattern exists.
At least one of --url/--src. DESIGN.md (given or found near the target) wins: clusters listed under
"Allowed clusters" and font families named in it are not reported (a tell is a default without a reason).
Tells are Reflex/Finish tier: they never fail the Floor, so the exit code is 0 unless the run errors.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys
from collections import Counter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _common as C  # noqa: E402
from colour import parse_colour, srgb_to_oklch, to_hex  # noqa: E402

DEFAULT_FONTS = ["inter", "roboto", "system-ui", "-apple-system", "blinkmacsystemfont", "segoe ui",
                 "helvetica", "helvetica neue", "arial", "sans-serif", "ui-sans-serif"]

RENDER_JS = r"""
() => {
  const vw = innerWidth, vh = innerHeight;
  const vis = (el) => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
  const els = Array.from(document.querySelectorAll('body, body *')).filter(vis).slice(0, 5000);
  // dominant surface: effective background at a 6x6 grid over the first viewport
  const surf = [];
  for (let i = 0; i < 6; i++) for (let j = 0; j < 6; j++) {
    const x = (i + 0.5) * vw / 6, y = (j + 0.5) * Math.min(vh, document.documentElement.scrollHeight) / 6;
    const hit = document.elementFromPoint(x, y);
    if (hit) { const b = window.__drBg(hit); if (!b.unresolved) surf.push(b.rgba.map(Math.round).join(',')); }
  }
  const btns = Array.from(document.querySelectorAll('button, [role=button], a.btn, a.button, input[type=submit], a[class*=btn], a[class*=button]')).filter(vis);
  const buttons = btns.map(b => { const cs = getComputedStyle(b); const r = b.getBoundingClientRect();
    return { selector: window.__drSel(b), bg: cs.backgroundColor, fg: cs.color, area: r.width * r.height,
      parent: window.__drSel(b.parentElement), text: (b.innerText || b.value || '').trim().slice(0, 40), border: cs.borderTopWidth + ' ' + cs.borderTopColor }; });
  const links = Array.from(document.querySelectorAll('a[href]')).filter(vis).map(a => getComputedStyle(a).color);
  const gradients = [], shadows = [], clipText = [], backdrop = [];
  const radii = [], paddings = [], cardish = [];
  const fontChars = {};
  const eyebrows = [], dots = [], arrows = [];
  const greyOnColour = [];
  for (const el of els) {
    const cs = getComputedStyle(el);
    if (/gradient\(/.test(cs.backgroundImage)) gradients.push({ selector: window.__drSel(el), value: cs.backgroundImage.slice(0, 400) });
    if (cs.boxShadow !== 'none') shadows.push({ selector: window.__drSel(el), kind: 'box', value: cs.boxShadow.slice(0, 300) });
    if (cs.textShadow !== 'none') shadows.push({ selector: window.__drSel(el), kind: 'text', value: cs.textShadow.slice(0, 300) });
    if (/drop-shadow/.test(cs.filter)) shadows.push({ selector: window.__drSel(el), kind: 'filter', value: cs.filter.slice(0, 300) });
    if (cs.backgroundClip === 'text' || cs.webkitBackgroundClip === 'text') clipText.push({ selector: window.__drSel(el), tag: el.tagName.toLowerCase(), text: (el.innerText || '').slice(0, 40) });
    if (cs.backdropFilter && cs.backdropFilter !== 'none') backdrop.push({ selector: window.__drSel(el), position: cs.position });
    const hasBox = (cs.backgroundColor !== 'rgba(0, 0, 0, 0)' || parseFloat(cs.borderTopWidth) > 0 || cs.boxShadow !== 'none');
    const r = parseFloat(cs.borderTopLeftRadius);
    if (hasBox && el !== document.body) {
      if (r > 0) radii.push(Math.round(r));
      const p = [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft].map(parseFloat);
      if (p.some(v => v > 0) && el.children.length > 0) paddings.push(p.map(Math.round).join(' '));
      if (r > 0 && (cs.boxShadow !== 'none' || parseFloat(cs.borderTopWidth) > 0)) cardish.push(el);
    }
    const t = Array.from(el.childNodes).filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim();
    if (t) {
      const fam = cs.fontFamily.split(',')[0].replace(/["']/g, '').trim().toLowerCase();
      fontChars[fam] = (fontChars[fam] || 0) + t.length;
      const ls = parseFloat(cs.letterSpacing) / parseFloat(cs.fontSize);
      if (cs.textTransform === 'uppercase' && ls >= 0.05 && t.length < 40) eyebrows.push(window.__drSel(el));
      if (/\s·\s/.test(t)) dots.push(window.__drSel(el));
      if (/(→|↗|->|›)\s*$/.test(t) && (el.closest('a, button'))) arrows.push(window.__drSel(el));
      const fg = window.__drParse(cs.color), bg = window.__drBg(el);
      if (fg && !bg.unresolved) greyOnColour.push({ selector: window.__drSel(el), fg, bg: bg.rgba });
    }
  }
  // card kit: >= 3 siblings with identical radius+shadow whose first child is an icon tile and a heading follows
  const kits = [];
  const parents = new Set(cardish.map(c => c.parentElement));
  for (const p of parents) {
    if (!p) continue;
    const kids = Array.from(p.children).filter(c => cardish.includes(c));
    if (kids.length < 3) continue;
    const sig = c => { const cs = getComputedStyle(c); return cs.borderTopLeftRadius + '|' + cs.boxShadow + '|' + cs.borderTopWidth; };
    const groups = {};
    kids.forEach(k => { (groups[sig(k)] = groups[sig(k)] || []).push(k); });
    for (const g of Object.values(groups)) {
      if (g.length < 3) continue;
      const iconFirst = g.filter(k => { const f = k.firstElementChild; if (!f) return false; const r = f.getBoundingClientRect();
        const iconish = ['SVG', 'IMG', 'I'].includes(f.tagName.toUpperCase()) || (r.width <= 72 && r.height <= 72 && Math.abs(r.width - r.height) < 12);
        const head = k.querySelector('h2, h3, h4, h5, strong, b');
        return iconish && head; }).length;
      kits.push({ parent: window.__drSel(p), count: g.length, iconFirst });
    }
  }
  // nested cards: only boxes big enough and padded enough to read as cards (>= 120 px both ways, >= 8 px padding);
  // small chips, badges, inputs and icon tiles inside a card are not "cards inside cards".
  const cardSized = (el) => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    const pad = Math.max(...[cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft].map(parseFloat));
    return r.width >= 120 && r.height >= 120 && pad >= 8 && !['INPUT', 'SELECT', 'TEXTAREA', 'BUTTON', 'IMG'].includes(el.tagName); };
  const cards = cardish.filter(cardSized);
  let nested = 0; const nestedEx = [];
  for (const c of cards) { const inner = cards.find(o => o !== c && c.contains(o)); if (inner) { nested++; if (nestedEx.length < 3) nestedEx.push(window.__drSel(inner)); } }
  return { surf, buttons, links, gradients: gradients.slice(0, 60), shadows: shadows.slice(0, 200), clipText, backdrop, radii, paddings,
           fontChars, eyebrows: eyebrows.slice(0, 10), dots: dots.slice(0, 10), arrows: arrows.slice(0, 10), kits, nested, nestedEx,
           greyOnColour: greyOnColour.slice(0, 800) };
}
"""


def lch(rgba):
    return srgb_to_oklch(rgba)


def in_range(v, rng):
    return rng[0] <= v <= rng[1]


def parse_stops(gradient):
    cols = re.findall(r"rgba?\([^)]*\)|oklch\([^)]*\)|#[0-9a-f]{3,8}", gradient, re.I)
    return [c for c in (parse_colour(x) for x in cols) if c and c[3] > 0]


GRADIENT_MIN_SPAN = 20.0  # degrees of hue the in-band stops must cover to count as a purple-to-blue gradient


def purple_blue(stops, band):
    """True when >= 2 chromatic stops sit in the band AND they span >= GRADIENT_MIN_SPAN degrees of hue.
    A one-hue tint gradient (light indigo to dark indigo) is not the purple-to-blue tell."""
    hues = sorted(s[2] for s in stops if s[1] > 0.05 and in_range(s[2], band))
    return len(hues) >= 2 and hues[-1] - hues[0] >= GRADIENT_MIN_SPAN


def parse_shadow_parts(value):
    """Yield (colour, blur_px) for each shadow layer."""
    for layer in re.split(r",(?![^()]*\))", value):
        col = re.search(r"rgba?\([^)]*\)|#[0-9a-f]{3,8}|oklch\([^)]*\)", layer, re.I)
        nums = [float(n) for n in re.findall(r"(-?[\d.]+)px", layer)]
        blur = nums[2] if len(nums) >= 3 else (nums[0] if "drop-shadow" in value and nums else 0)
        if "drop-shadow" in value and len(nums) >= 3:
            blur = nums[2]
        c = parse_colour(col.group(0)) if col else None
        if c:
            yield c, blur


def load_design_md(path):
    if not path:
        return "", set()
    text = C.read_text_safe(path)
    allowed = set()
    clean = re.sub(r"<!--[\s\S]*?-->", "", text)
    m = re.search(r"(?im)^#+\s*allowed[ _-]clusters.*$([\s\S]*?)(?=^#+\s|\Z)", clean)
    block = m.group(1) if m else ""
    m2 = re.search(r"(?im)^\s*allowed_clusters\s*:(.*(?:\n\s+-.*)*)", clean)
    block += m2.group(1) if m2 else ""
    for cid in re.findall(r"(?m)^\s*-\s*`?([a-z]+(?:-[a-z]+)+)`?\s*:", block):
        allowed.add(cid)
    for cid in re.findall(r"(?m)^\s*-\s*`?([a-z]+(?:-[a-z]+)+)`?\s*$", block):
        allowed.add(cid)
    return text, allowed


def font_reasoned(design_text, fam):
    if not design_text:
        return False
    sec = re.search(r"(?ims)^#+\s*(type|typography|fonts?)\b.*?(?=^#+\s|\Z)", design_text)
    hay = sec.group(0) if sec else design_text
    return fam.lower() in hay.lower()


def scan_rendered(target, viewport, res, clusters, design_text, allowed):
    try:
        pw, browser = C.launch_browser()
    except C.BrowserUnavailable as exc:
        C.not_measured(res, "rendered tells (surface, accent, fonts, cards, shadows)", str(exc))
        return
    vp = {v["name"]: v for v in C.load_viewports()["core"]}.get(viewport) or C.load_viewports()["core"][-1]
    try:
        ctx, page = C.open_page(browser, target, width=vp["width"], height=vp["height"])
        d = page.evaluate(RENDER_JS)
        ctx.close()
    finally:
        browser.close()
        pw.stop()
    res["checks_run"].append(f"rendered tells @ {vp['name']}")
    sig = {c["id"]: c.get("signature", {}) for c in clusters}

    surf_rgba = None
    if d["surf"]:
        top = Counter(d["surf"]).most_common(1)[0][0]
        surf_rgba = tuple(float(x) for x in top.split(",")) + ((1.0,) if top.count(",") == 2 else ())
        surf_rgba = surf_rgba[:3] + (1.0,)
    accents = Counter()
    for b in d["buttons"]:
        c = parse_colour(b["bg"])
        if c and c[3] > 0.5 and lch(c)[1] > 0.06:
            accents[to_hex(c)] += max(b["area"], 1)
    for l in d["links"]:
        c = parse_colour(l)
        if c and lch(c)[1] > 0.06:
            accents[to_hex(c)] += 200
    accent = parse_colour(accents.most_common(1)[0][0]) if accents else None
    s_l = lch(surf_rgba) if surf_rgba else None
    a_l = lch(accent) if accent else None
    res["stats"]["surface"] = {"hex": to_hex(surf_rgba), "oklch": [round(x, 3) for x in s_l]} if s_l else None
    res["stats"]["accent"] = {"hex": to_hex(accent), "oklch": [round(x, 3) for x in a_l]} if a_l else None

    def hit(cid, msg, sev="P1", where=None, fix=""):
        if cid in allowed:
            res["stats"].setdefault("allowed_by_design_md", []).append(cid)
            return
        res["findings"].append(C.finding(f"tell:{cid}", sev, msg + " Not allowed unless the brief or DESIGN.md asks for it.",
                                         rule="Reflex: banned default clusters (data/default-clusters.json)", where=where or {},
                                         fix=fix or "Return to the subject notes and choose a surface/accent from that world; record the choice in DESIGN.md."))

    if s_l and a_l:
        g = sig.get("dark-metallic-accent", {})
        if s_l[0] < g.get("surface", {}).get("L_max", 0.25) and in_range(a_l[2], g.get("accent", {}).get("H_range", [60, 100])) and a_l[1] > g.get("accent", {}).get("C_min", 0.08):
            hit("dark-metallic-accent", f"Dark surface {to_hex(surf_rgba)} (L {s_l[0]:.2f}) with a metallic accent {to_hex(accent)} (H {a_l[2]:.0f}, C {a_l[1]:.2f}).")
        g = sig.get("near-black-acid", {})
        if s_l[0] < g.get("surface", {}).get("L_max", 0.2) and a_l[1] > g.get("accent", {}).get("C_min", 0.2):
            hit("near-black-acid", f"Near-black surface {to_hex(surf_rgba)} with an acid accent {to_hex(accent)} (C {a_l[1]:.2f}).")
    if s_l:
        g = sig.get("cream-parchment", {}).get("surface", {})
        if in_range(s_l[0], g.get("L_range", [0.92, 0.98])) and in_range(s_l[2], g.get("H_range", [60, 100])) and in_range(s_l[1], g.get("C_range", [0.01, 0.05])):
            hit("cream-parchment", f"Cream/parchment surface {to_hex(surf_rgba)} (L {s_l[0]:.2f}, C {s_l[1]:.3f}, H {s_l[2]:.0f}).")
        if to_hex(surf_rgba) in ("#ffffff", "#000000"):
            res["findings"].append(C.finding("tell:pure-black-white", "P3", f"Main surface is pure {to_hex(surf_rgba)}.",
                                             rule="visual-craft: neutrals carry a slight tint (Finish)", fix="Tint the neutral slightly toward the product's hue; keep text contrast.",
                                             where={"selector": "body"}))
    span = sig.get("purple-blue-gradient", {}).get("gradient", {}).get("stops_H_span", [250, 310])
    for gr in d["gradients"]:
        stops = [lch(c) for c in parse_stops(gr["value"])]
        chroma = [s for s in stops if s[1] > 0.05]
        if purple_blue(stops, span):
            hit("purple-blue-gradient", f"Gradient with stops in the purple-blue band (H {', '.join(f'{s[2]:.0f}' for s in chroma)}).", where={"selector": gr["selector"]})
            break
    dark_glow_l = sig.get("dark-glow", {}).get("surface", {}).get("L_max", 0.3)
    if s_l and s_l[0] < dark_glow_l:
        glows = [s for s in d["shadows"] if any(lch(c)[1] > 0.08 and blur >= 12 for c, blur in parse_shadow_parts(s["value"]))]
        if glows:
            hit("dark-glow", f"Dark theme with {len(glows)} coloured glow shadow(s).", where={"selector": glows[0]["selector"]})
    if d["clipText"]:
        hit("gradient-text", f"{len(d['clipText'])} element(s) use background-clip: text (e.g. '{d['clipText'][0]['text']}').",
            sev="P2", where={"selector": d["clipText"][0]["selector"]}, fix="Use a solid text colour; put emphasis in size, weight or one accent colour.")
    non_chrome = [b for b in d["backdrop"] if b["position"] not in ("fixed", "sticky")]
    if len(d["backdrop"]) > 3 or non_chrome:
        hit("glass-everywhere", f"backdrop-filter on {len(d['backdrop'])} element(s), {len(non_chrome)} of them not floating chrome.",
            sev="P2", where={"selector": (non_chrome or d["backdrop"])[0]["selector"]}, fix="Keep translucency for floating bars and sheets; use solid surfaces elsewhere.")
    # fonts
    total = sum(d["fontChars"].values()) or 1
    fams = {f: n / total for f, n in d["fontChars"].items()}
    res["stats"]["fonts"] = {f: round(v, 2) for f, v in sorted(fams.items(), key=lambda kv: -kv[1])}
    defaults = sig.get("default-font-unreasoned", {}).get("fonts", {}).get("only_families")
    dset = [x.lower() for x in defaults] if defaults else DEFAULT_FONTS
    main_fams = [f for f, share in fams.items() if share > 0.05]
    if main_fams and all(f in dset for f in main_fams):
        unreasoned = [f for f in main_fams if not font_reasoned(design_text, f)]
        if unreasoned:
            hit("default-font-unreasoned", f"Only default UI families render ({', '.join(main_fams)}) and no DESIGN.md entry chooses them.",
                sev="P2", fix="Choose type from the subject (genre on the direction axes) or record why the default is right in DESIGN.md.")
        else:
            res["stats"].setdefault("allowed_by_design_md", []).append("default-font-unreasoned (family named in DESIGN.md)")
    # card kit / nested cards
    kit = [k for k in d["kits"] if k["iconFirst"] >= 3]
    if kit:
        hit("saas-card-kit", f"{kit[0]['count']} identical sibling cards with an icon tile above a heading.", sev="P2",
            where={"selector": kit[0]["parent"]}, fix="Let content decide the layout: a list, a table, one featured item, or varied sizes.")
    if d["nested"]:
        res["findings"].append(C.finding("tell:nested-cards", "P2", f"{d['nested']} card(s) inside other cards.",
                                         rule="tells: cards inside cards (Reflex)", fix="Flatten: separate inner groups with spacing or a divider, not another card.",
                                         where={"selector": d["nestedEx"][0] if d["nestedEx"] else ""}))
    # uniform radius / padding
    if len(d["radii"]) >= 6 and len(set(d["radii"])) == 1:
        res["findings"].append(C.finding("tell:uniform-radius", "P3", f"Every rounded element uses the same {d['radii'][0]}px radius ({len(d['radii'])} elements).",
                                         rule="tells: same radius everywhere; visual-craft: concentric radii (Finish)", fix="Use a small radius scale; inner radius = outer radius minus padding."))
    if len(d["paddings"]) >= 6:
        val, n = Counter(d["paddings"]).most_common(1)[0]
        if n / len(d["paddings"]) >= 0.8:
            res["findings"].append(C.finding("tell:uniform-padding", "P3", f"{n} of {len(d['paddings'])} padded containers use identical padding ({val}).",
                                             rule="visual-craft: vary spacing for rhythm (Reflex)", fix="Use the spacing scale to separate levels: tighter inside groups, looser between."))
    # all-primary buttons
    by_parent = {}
    for b in d["buttons"]:
        c = parse_colour(b["bg"])
        if c and c[3] > 0.5 and lch(c)[1] > 0.06:
            by_parent.setdefault(b["parent"], []).append(to_hex(c))
    for parent, cols in by_parent.items():
        if len(cols) >= 3 and len(set(cols)) == 1:
            res["findings"].append(C.finding("tell:all-primary-buttons", "P1", f"{len(cols)} buttons side by side are all filled {cols[0]}: no primary action stands out.",
                                             rule="visual-craft: one primary per area (Reflex)", fix="Keep one filled primary; make the rest secondary (outline) or tertiary (text).",
                                             where={"selector": parent}))
            break
    # template chrome
    if d["eyebrows"] and d["dots"] and d["arrows"]:
        hit("template-chrome", "Tracked all-caps eyebrow, middle-dot meta line and arrow-suffixed CTA appear together.", sev="P2",
            where={"selector": d["eyebrows"][0]}, fix="Drop at least two of the three; let the heading carry the section.")
    # grey text on colour
    greys = 0
    ex = None
    for g in d["greyOnColour"]:
        fg = tuple(float(x) for x in g["fg"])
        bg = tuple(float(x) for x in g["bg"])
        fl, bl = lch(fg), lch(bg)
        if fl[1] < 0.02 and 0.3 < fl[0] < 0.8 and bl[1] > 0.08:
            greys += 1
            ex = ex or g["selector"]
    if greys:
        res["findings"].append(C.finding("tell:grey-on-colour", "P3", f"{greys} text element(s) in neutral grey on a coloured background.",
                                         rule="visual-craft: on colour, use a shade of that hue for text (Finish)", fix="Use a darker or lighter step of the background's hue.",
                                         where={"selector": ex}))


def scan_source(paths, res, design_text, allowed):
    files = []
    for p in paths:
        p = pathlib.Path(p)
        files += [p] if p.is_file() else [f for f in p.rglob("*") if f.suffix.lower() in (".css", ".scss", ".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte")
                                          and "node_modules" not in f.parts]
    if not files:
        C.not_measured(res, "source tells", "no source files")
        return
    res["checks_run"].append("source tells")
    text = "\n".join(C.read_text_safe(f) for f in files)
    flat = re.sub(r"/\*[\s\S]*?\*/", "", text)
    rendered_ids = {f["check"] for f in res["findings"]}

    def add(cid, msg, sev="P2"):
        if f"tell:{cid}" in rendered_ids or cid in allowed:
            return
        res["findings"].append(C.finding(f"tell:{cid}", sev, msg + " (source scan)", rule="Reflex: banned default clusters", basis="suspect",
                                         fix="Confirm in the render; if present, replace with a subject-grounded choice or record the reason in DESIGN.md."))
    if re.search(r"background-clip\s*:\s*text|-webkit-text-fill-color\s*:\s*transparent", flat):
        add("gradient-text", "background-clip: text found in styles.")
    n_bd = len(re.findall(r"backdrop-filter\s*:", flat))
    if n_bd > 3:
        add("glass-everywhere", f"backdrop-filter declared {n_bd} times.")
    for g in re.findall(r"(?:linear|radial|conic)-gradient\(([^;]*)\)", flat):
        stops = [lch(c) for c in parse_stops(g)]
        if purple_blue(stops, [250, 310]):
            add("purple-blue-gradient", "Gradient with purple-blue stops declared.", "P1")
            break
    fams = set()
    for decl in re.findall(r"font-family\s*:\s*([^;}{]+)", flat):
        first = decl.split(",")[0].strip().strip("'\"").lower()
        if first and not first.startswith("var("):
            fams.add(first)
    if fams and all(f in DEFAULT_FONTS for f in fams) and not all(font_reasoned(design_text, f) for f in fams):
        add("default-font-unreasoned", f"Only default families declared ({', '.join(sorted(fams))}) and DESIGN.md does not choose them.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url")
    ap.add_argument("--src", nargs="*", default=[])
    ap.add_argument("--design-md")
    ap.add_argument("--viewport", default="desktop")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if not a.url and not a.src:
        ap.error("give --url and/or --src")
    res = C.new_result("tells_scan", a.url or ", ".join(a.src))
    dm = a.design_md or C.find_design_md(a.url if a.url and "://" not in a.url else (a.src[0] if a.src else None))
    design_text, allowed = load_design_md(str(dm) if dm else None)
    res["stats"]["design_md"] = str(dm) if dm else None
    res["stats"]["allowed_clusters"] = sorted(allowed)
    try:
        clusters = C.load_json(C.DATA_DIR / "default-clusters.json")["clusters"]
        res["stats"]["clusters_version"] = C.load_json(C.DATA_DIR / "default-clusters.json").get("version")
    except Exception as exc:
        clusters = []
        C.not_measured(res, "cluster signatures from data/default-clusters.json", f"file unreadable ({exc}); built-in thresholds used")
    if a.url:
        scan_rendered(a.url, a.viewport, res, clusters, design_text, allowed)
    if a.src:
        scan_source(a.src, res, design_text, allowed)
    if not dm:
        res["stats"]["note"] = "No DESIGN.md found: every default is reported; a recorded choice would suppress it."
    return C.emit(res, a.out)


if __name__ == "__main__":
    sys.exit(main())
