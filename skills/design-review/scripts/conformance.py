#!/usr/bin/env python3
"""Token conformance: are rendered colours, type sizes, families, spacing and radii on the design system?

Usage: conformance.py --tokens DESIGN.md|tokens.json|vars.css [--url TARGET] [--src PATH ...]
                      [--viewport desktop] [--tolerance-de 0.02] [--out FILE]
  --url  computed styles of every visible element (Playwright) compared with the tokens
  --src  static fallback: literal colours in CSS that are not tokens (custom-property definitions excluded)
Token reading: DTCG JSON ($value/$type), CSS custom properties, or DESIGN.md in the design-directions format
(colour tables, the Type table's Family and Size columns, Space and Shape sections where bare numbers are px,
fenced json tokens). Given DESIGN.md, sibling tokens.json and tokens.css in the same folder are merged in.
Border widths (tokens named border/stroke/outline, "1 px borders") are kept out of the spacing scale, and
rendered 0-1 px offsets are not counted as spacing. Off-system values are Reflex (P2):
they never fail the Floor. Colour match: OKLab distance <= tolerance (default 0.02). Sizes: within 0.5 px.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _common as C  # noqa: E402
from colour import delta_e_ok, find_colours, parse_colour, to_hex  # noqa: E402

GENERIC_FAMILIES = {"serif", "sans-serif", "monospace", "system-ui", "ui-sans-serif", "ui-serif", "ui-monospace",
                    "-apple-system", "blinkmacsystemfont", "cursive", "fantasy", "emoji", "math"}


def _px(v):
    v = str(v).strip()
    m = re.fullmatch(r"(-?[\d.]+)\s*(px|rem)?", v)
    if not m:
        return None
    n = float(m.group(1))
    return n * 16 if m.group(2) == "rem" else n


def tokens_from_dtcg(data, t):
    """Collect colour, dimension and family tokens from a DTCG (2025.10) tree into t."""
    def dim(val):
        if isinstance(val, dict):
            return _px(f"{val.get('value')}{val.get('unit', 'px')}")
        return _px(val)

    def walk(node, trail, inherited_type=None):
        if not isinstance(node, dict):
            return
        typ = node.get("$type", inherited_type)
        if "$value" in node:
            val, name = node["$value"], ".".join(trail).lower()
            if isinstance(val, str) and val.startswith("{"):
                return  # alias: its target is collected on its own
            if typ == "color" or (isinstance(val, str) and parse_colour(val)):
                c = parse_colour(val) if isinstance(val, str) else None
                if c:
                    t["colours"][".".join(trail)] = c
            elif typ == "fontFamily" or "family" in name:
                vals = val if isinstance(val, list) else str(val).split(",")
                t["families"].update(x.strip().strip("'\"").lower() for x in vals)
            elif typ == "dimension" or dim(val) is not None:
                v = dim(val)
                if v is None:
                    return
                if re.search(r"radius|radii|corner|shape", name):
                    t["radii"].add(v)
                elif re.search(r"border|stroke|outline|ring|hairline|divider", name):
                    t["borders"].add(v)  # border widths are not spacing
                elif re.search(r"font|type|text|line-height|leading", name):
                    t["sizes"].add(v)
                else:
                    t["spacing"].add(v)
            return
        for k, v in node.items():
            if not k.startswith("$"):
                walk(v, trail + [k], typ)

    walk(data, [])
    return t


def _empty():
    return {"colours": {}, "sizes": set(), "spacing": set(), "radii": set(), "families": set(), "borders": set(),
            "sources": []}


def _split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _families_from(cell):
    out = set()
    for x in re.split(r",|/|\+| or ", cell):
        x = re.sub(r"\(.*?\)", "", x).strip().strip("`'\"*").strip()
        if x and not re.search(r"\d|#|:", x) and len(x) < 40:
            out.add(x.lower())
    return out


def tokens_from_css(text, t):
    for m in re.finditer(r"(--[\w-]+)\s*:\s*([^;]+);", text):
        name, val = m.group(1).lower(), m.group(2).strip()
        c = parse_colour(val)
        if c:
            t["colours"][name] = c
        elif "family" in name or ("font-" in name and "," in val):
            t["families"].update(x.strip().strip("'\"").lower() for x in val.split(","))
        elif _px(val) is not None:
            v = _px(val)
            if "radius" in name:
                t["radii"].add(v)
            elif re.search(r"border|stroke|outline|ring|hairline|divider", name):
                t["borders"].add(v)
            elif re.search(r"font|text|size|line-height|leading", name):
                t["sizes"].add(v)
            else:
                t["spacing"].add(v)


def tokens_from_design_md(text, t):
    """Parse the DESIGN.md format the design-directions template produces: colour tables, a Type table with
    Family and Size / line height columns, free-text Space and Shape sections (bare numbers count as px
    there), fenced ```json tokens blocks. Numbers attached to 'border' are border widths, not spacing."""
    section, header = "", None
    lines = text.splitlines()
    for idx, line in enumerate(lines):
        h = re.match(r"^#+\s*(.+)", line)
        if h:
            section, header = h.group(1).lower(), None
            continue
        if line.strip().startswith("|"):
            nxt = lines[idx + 1] if idx + 1 < len(lines) else ""
            if re.match(r"^\s*\|?\s*:?-{2,}", nxt):
                header = [c.lower() for c in _split_row(line)]
                continue
            if re.match(r"^\s*\|?\s*:?-{2,}", line):
                continue
        else:
            header = None if not line.strip() else header
        for i, (lit, _) in enumerate(find_colours(line)):
            c = parse_colour(lit)
            if c:
                nm = re.search(r"`([^`]+)`", line)
                first = _split_row(line)[0] if line.strip().startswith("|") else ""
                key = nm.group(1) if nm and not parse_colour(nm.group(1)) else (first if first and not parse_colour(first) else lit)
                t["colours"][key + (f"@{i + 1}" if i else "")] = c
        clean = re.sub(r"(\d+(?:\.\d+)?)\s*px\s+(?:solid\s+)?borders?", "", line, flags=re.I)  # "1 px borders"
        nums = [float(x) for x in re.findall(r"(?<![\w#.])(\d+(?:\.\d+)?)\s*px\b", clean)]
        for b in re.findall(r"(\d+(?:\.\d+)?)\s*px\s+(?:solid\s+)?borders?", line, re.I):
            t["borders"].add(float(b))
        if header and line.strip().startswith("|") and re.search(r"type|typograph|font", section):
            row = dict(zip(header, _split_row(line)))
            for k, v in row.items():
                if "famil" in k:
                    t["families"].update(_families_from(v))
                elif "size" in k:
                    m = re.match(r"\s*(\d+(?:\.\d+)?)", v)
                    if m and float(m.group(1)) >= 8:
                        t["sizes"].add(float(m.group(1)))
            continue
        if re.search(r"spac|density|grid|layout", section):
            t["spacing"].update(nums)
            seq = re.search(r"(\d+(?:\s*[,/·]\s*\d+){3,})", clean)
            if seq:
                t["spacing"].update(float(x) for x in re.findall(r"\d+", seq.group(1)))
            for m in re.finditer(r"(\d+)\s*(?:px\s*)?(?:padding|gap|between|gutter|margin)", clean, re.I):
                t["spacing"].add(float(m.group(1)))
        elif re.search(r"shape|radius|radii|corner|elevation", section):
            t["radii"].update(nums)
            if re.search(r"radi", clean, re.I):  # "Radius 8 controls, 12 sections": bare numbers are px here
                t["radii"].update(float(x) for x in re.findall(r"(?<![\w#.])(\d+(?:\.\d+)?)(?![\d.]*\s*(?:%|ms|s\b|em|rem))", clean)
                                  if float(x) < 1000)
        elif re.search(r"type|typograph|font", section):
            t["sizes"].update(n for n in nums if n >= 8)
            fm = re.search(r"famil(?:y|ies)\s*[:|]\s*([^|\n]+)", line, re.I)
            if fm:
                t["families"].update(_families_from(fm.group(1)))
            for bt in re.findall(r"`([^`]+)`", line):
                if not re.search(r"\d|#|\(|:", bt):
                    t["families"].add(bt.strip().lower())
    fence = re.search(r"```json\s+tokens\s*\n([\s\S]*?)```", text)
    if fence:
        try:
            tokens_from_dtcg(json.loads(fence.group(1)), t)
        except ValueError:
            pass


def load_tokens(path):
    """Read tokens from DTCG JSON, CSS custom properties or DESIGN.md. For DESIGN.md, sibling tokens.json and
    tokens.css (same folder) are read too and merged, since the design-directions skill writes all three."""
    t = _empty()
    p = pathlib.Path(path)
    text = C.read_text_safe(path)
    if path.endswith(".json"):
        tokens_from_dtcg(json.loads(text), t)
    elif path.endswith(".css"):
        tokens_from_css(text, t)
    else:
        tokens_from_design_md(text, t)
        for sib, fn in (("tokens.json", lambda x: tokens_from_dtcg(json.loads(x), t)), ("tokens.css", lambda x: tokens_from_css(x, t))):
            sp = p.parent / sib
            if sp.exists():
                try:
                    fn(C.read_text_safe(str(sp)))
                    t["sources"].append(str(sp))
                except ValueError:
                    pass
    t["sources"].insert(0, path)
    t["families"] = {f for f in t["families"] if f and len(f) < 40}
    t["spacing"] -= {v for v in t["borders"] if v <= 2}
    return t


RENDER_JS = r"""
() => {
  const vis = (el) => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
  const out = [];
  for (const el of Array.from(document.querySelectorAll('body, body *')).filter(vis).slice(0, 4000)) {
    const cs = getComputedStyle(el);
    const hasText = Array.from(el.childNodes).some(n => n.nodeType === 3 && n.textContent.trim());
    out.push({ selector: window.__drSel(el), hasText,
      color: hasText ? cs.color : null,
      bg: cs.backgroundColor,
      border: parseFloat(cs.borderTopWidth) > 0 ? cs.borderTopColor : null,
      size: hasText ? parseFloat(cs.fontSize) : null,
      family: hasText ? cs.fontFamily : null,
      radius: parseFloat(cs.borderTopLeftRadius) || 0,
      pad: [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft].map(parseFloat),
      gap: parseFloat(cs.rowGap) || 0, mar: [cs.marginTop, cs.marginBottom].map(parseFloat) });
  }
  return out;
}
"""


def nearest_colour(c, toks):
    best = min(((delta_e_ok(c, v), k) for k, v in toks.items()), default=(9, None))
    return best


def run_render(a, res, toks):
    try:
        pw, browser = C.launch_browser()
    except C.BrowserUnavailable as exc:
        C.not_measured(res, "rendered token conformance", str(exc))
        return
    vp = {v["name"]: v for v in C.load_viewports()["core"]}.get(a.viewport) or C.load_viewports()["core"][-1]
    try:
        ctx, page = C.open_page(browser, a.url, width=vp["width"], height=vp["height"])
        items = page.evaluate(RENDER_JS)
        ctx.close()
    finally:
        browser.close()
        pw.stop()
    res["checks_run"].append(f"rendered token conformance @ {vp['name']}")
    off = defaultdict(lambda: defaultdict(list))
    totals = Counter()

    def near(v, scale):
        return any(abs(v - s) <= 0.5 for s in scale)
    for it in items:
        if toks["colours"]:
            for prop in ("color", "bg", "border"):
                c = parse_colour(it[prop]) if it[prop] else None
                if not c or c[3] == 0:
                    continue
                totals["colour"] += 1
                d, name = nearest_colour(c[:3] + (1.0,), toks["colours"])
                if d > a.tolerance_de:
                    off["colour"][to_hex(c) + ("" if c[3] >= 1 else f" @{c[3]:.2f}")].append(it["selector"])
        if toks["sizes"] and it["size"]:
            totals["size"] += 1
            if not near(it["size"], toks["sizes"]):
                off["font-size"][f"{it['size']:g}px"].append(it["selector"])
        if toks["families"] and it["family"]:
            totals["family"] += 1
            first = it["family"].split(",")[0].strip().strip("'\"").lower()
            if first not in toks["families"] and first not in GENERIC_FAMILIES:
                off["font-family"][first].append(it["selector"])
        if toks["radii"] and it["radius"] > 0:
            totals["radius"] += 1
            if not near(it["radius"], toks["radii"] | {9999.0}) and it["radius"] < 999:
                off["radius"][f"{it['radius']:g}px"].append(it["selector"])
        if toks["spacing"]:
            for v in [*it["pad"], it["gap"], *it["mar"]]:
                if v > 1:  # 0 and 1 px are hairline/border offsets, not spacing
                    totals["spacing"] += 1
                    if not near(v, toks["spacing"]):
                        off["spacing"][f"{v:g}px"].append(it["selector"])
    for kind in ("colour", "font-size", "font-family", "radius", "spacing"):
        vals = off.get(kind)
        if not vals:
            continue
        uses = sum(len(v) for v in vals.values())
        top = sorted(vals.items(), key=lambda kv: -len(kv[1]))[:8]
        res["findings"].append(C.finding(
            f"off-system-{kind}", "P2",
            f"{len(vals)} {kind} value(s) not in DESIGN.md tokens, used {uses} time(s): "
            + "; ".join(f"{v} x{len(s)} (e.g. {s[0]})" for v, s in top) + ".",
            rule="tokens by meaning; DESIGN.md is the source of truth (Reflex)",
            fix="Map each to the nearest token by role, or add a token with its intended use to DESIGN.md if it is a real new role.",
            where={"selector": top[0][1][0]}, value=len(vals)))
    res["stats"]["checked"] = dict(totals)
    res["stats"]["off_system_unique"] = {k: len(v) for k, v in off.items()}


def run_src(a, res, toks):
    files = []
    for p in a.src:
        p = pathlib.Path(p)
        files += [p] if p.is_file() else [f for f in p.rglob("*") if f.suffix in (".css", ".scss", ".html", ".vue", ".svelte", ".jsx", ".tsx")]
    lits = Counter()
    where = {}
    for f in files:
        text = C.read_text_safe(f)
        text = re.sub(r"--[\w-]+\s*:[^;]+;", "", text)  # token definitions are allowed literals
        for lit, off in find_colours(text):
            c = parse_colour(lit)
            if not c or not toks["colours"]:
                continue
            d, _ = nearest_colour(c[:3] + (1.0,), toks["colours"])
            if d > a.tolerance_de:
                lits[to_hex(c)] += 1
                where.setdefault(to_hex(c), {"file": str(f), "line": text.count("\n", 0, off) + 1})
    res["checks_run"].append("static colour literals vs tokens")
    if lits:
        top = lits.most_common(8)
        res["findings"].append(C.finding("off-system-colour-source", "P3",
            f"{len(lits)} hard-coded colour(s) in source that match no token: " + ", ".join(f"{h} x{n}" for h, n in top) + ".",
            rule="components use semantic tokens (Reflex)", basis="suspect", where=where[top[0][0]],
            fix="Replace literals with semantic tokens (var(--color-...))."))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tokens", help="DESIGN.md, tokens.json or CSS with custom properties (default: DESIGN.md near target)")
    ap.add_argument("--url")
    ap.add_argument("--src", nargs="*", default=[])
    ap.add_argument("--viewport", default="desktop")
    ap.add_argument("--tolerance-de", type=float, default=0.02)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    res = C.new_result("conformance", a.url or ", ".join(a.src))
    tok_path = a.tokens or (str(C.find_design_md(a.url)) if a.url and "://" not in a.url and C.find_design_md(a.url) else None)
    if not tok_path:
        C.not_measured(res, "token conformance", "no DESIGN.md or token file found; nothing to conform to")
        return C.emit(res, a.out)
    toks = load_tokens(tok_path)
    res["stats"]["tokens"] = {"file": tok_path, "read_from": toks["sources"], "colours": len(toks["colours"]), "sizes": sorted(toks["sizes"]),
                              "spacing": sorted(toks["spacing"]), "radii": sorted(toks["radii"]), "families": sorted(toks["families"])}
    for k, label in (("colours", "colour"), ("sizes", "font-size"), ("spacing", "spacing"), ("radii", "radius"), ("families", "font-family")):
        if not toks[k]:
            C.not_measured(res, f"{label} conformance", f"no {label} tokens found in {tok_path}")
    if a.url:
        run_render(a, res, toks)
    if a.src:
        run_src(a, res, toks)
    if not a.url and not a.src:
        C.not_measured(res, "conformance", "give --url and/or --src")
    return C.emit(res, a.out)


if __name__ == "__main__":
    sys.exit(main())
