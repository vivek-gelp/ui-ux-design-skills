#!/usr/bin/env python3
"""Build CSS custom properties from design tokens and verify every declared colour pair.

Input: a W3C Design Tokens (DTCG 2025.10) JSON file, or a DESIGN.md containing a fenced
block that starts with ```json tokens. Supports nested groups, inherited $type, aliases
("{color.green.600}"), DTCG colour objects ({"colorSpace","components","alpha","hex"}),
dimension objects ({"value","unit"}), and simple shadow/typography composites.

Themes: put overrides for other modes under
  "$extensions": {"design-skills": {"modes": {"dark": { ...same shape, only changed tokens... }}}}
Pairs to verify: "$extensions": {"design-skills": {"pairs": [{"fg": "color.text.default", "bg": "color.surface.default", "use": "text"}]}}
Pairs are also inferred: a token path segment "on-X" is paired with the same path using "X".

Usage:
  python3 tokens_build.py tokens.json [--out tokens.css] [--modes light,dark]
  python3 tokens_build.py DESIGN.md --out tokens.css

Prints JSON on stdout (with the CSS under "css" when --out is not given) and a
one-paragraph summary on stderr. Exit 1 if any pair fails WCAG 2.2 AA for its use (Floor FL1)
or an alias cannot be resolved.
"""
import argparse
import copy
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import colour_math as cm  # noqa: E402

EXT = "design-skills"


def load_tokens(path):
    text = Path(path).read_text(encoding="utf-8")
    if str(path).lower().endswith(".md"):
        m = re.search(r"```json\s+tokens\s*\n(.*?)\n```", text, re.S)
        if not m:
            raise SystemExit(f"no ```json tokens block found in {path}")
        text = m.group(1)
    return json.loads(text)


def deep_merge(base, over):
    out = copy.deepcopy(base)
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict) and "$value" not in v:
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def walk(node, path=(), inherited_type=None, out=None):
    out = {} if out is None else out
    t = node.get("$type", inherited_type) if isinstance(node, dict) else inherited_type
    for k, v in node.items():
        if k.startswith("$"):
            continue
        if isinstance(v, dict) and "$value" in v:
            out[".".join(path + (k,))] = {"value": v["$value"], "type": v.get("$type", t),
                                         "description": v.get("$description", "")}
        elif isinstance(v, dict):
            walk(v, path + (k,), t, out)
    return out


def to_css_value(v, typ):
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, str):
        return v
    if isinstance(v, dict):
        if "hex" in v and v.get("hex"):
            hexv = v["hex"]
            a = v.get("alpha", 1)
            if a is not None and a < 1:
                c = cm.parse_color(hexv)
                return f"rgb({round(c[0]*255)} {round(c[1]*255)} {round(c[2]*255)} / {a})"
            return hexv
        if "colorSpace" in v and "components" in v:
            cs, comp, a = v["colorSpace"], v["components"], v.get("alpha", 1)
            if cs == "srgb":
                return cm.to_hex(*comp) if a in (None, 1) else f"rgb({round(comp[0]*255)} {round(comp[1]*255)} {round(comp[2]*255)} / {a})"
            if cs == "oklch":
                return f"oklch({comp[0]} {comp[1]} {comp[2]}" + (f" / {a})" if a not in (None, 1) else ")")
            return f"color({cs} {' '.join(map(str, comp))})"
        if "value" in v and "unit" in v:
            return f"{v['value']}{v['unit']}"
        if typ == "shadow" or {"offsetX", "offsetY"} <= set(v):
            def d(x):
                return to_css_value(x, "dimension")
            return f"{d(v.get('offsetX', 0))} {d(v.get('offsetY', 0))} {d(v.get('blur', 0))} {d(v.get('spread', 0))} {to_css_value(v.get('color', '#000'), 'color')}"
        if typ == "cubicBezier":
            return None
        return None
    if isinstance(v, list):
        if typ == "cubicBezier" and len(v) == 4:
            return f"cubic-bezier({', '.join(map(str, v))})"
        if typ == "fontFamily":
            return ", ".join(f'"{x}"' if " " in x else x for x in v)
        if typ == "shadow":
            parts = [to_css_value(x, "shadow") for x in v]
            return ", ".join(p for p in parts if p)
    return None


def resolve(doc, mode="light", report=None):
    """Return {path: css_value} for one mode, with aliases resolved."""
    if mode and mode != "light":
        modes = doc.get("$extensions", {}).get(EXT, {}).get("modes", {})
        if mode in modes:
            doc = deep_merge(doc, modes[mode])
    raw = walk(doc)
    flat, errors = {}, []

    def res(path, seen=()):
        if path in flat:
            return flat[path]
        if path not in raw:
            errors.append(f"alias target '{path}' not found")
            return None
        if path in seen:
            errors.append(f"alias cycle at '{path}'")
            return None
        v = raw[path]["value"]
        if isinstance(v, str) and re.fullmatch(r"\{[^}]+\}", v.strip()):
            out = res(v.strip()[1:-1], seen + (path,))
        elif isinstance(v, str) and "{" in v:
            out = re.sub(r"\{([^}]+)\}", lambda m: str(res(m.group(1), seen + (path,))), v)
        else:
            out = to_css_value(v, raw[path]["type"])
        flat[path] = out
        return out

    for p in raw:
        res(p)
    if report is not None:
        report.extend(sorted(set(errors)))
    return {k: v for k, v in flat.items() if v is not None}


def collect_pairs(doc, flat):
    pairs = list(doc.get("$extensions", {}).get(EXT, {}).get("pairs", []))
    seen = {(p["fg"], p["bg"]) for p in pairs}
    for path in flat:
        segs = path.split(".")
        for i, s in enumerate(segs):
            if s.startswith("on-"):
                other = ".".join(segs[:i] + [s[3:]] + segs[i + 1:])
                if other in flat and (path, other) not in seen:
                    pairs.append({"fg": path, "bg": other, "use": "text", "inferred": True})
                    seen.add((path, other))
    return pairs


def css_name(path):
    return "--" + re.sub(r"[^a-z0-9]+", "-", path.lower()).strip("-")


def build_css(doc, modes):
    blocks = []
    light = resolve(doc, "light")
    blocks.append(":root {\n" + "\n".join(f"  {css_name(k)}: {v};" for k, v in sorted(light.items())) + "\n}")
    for m in modes:
        if m == "light":
            continue
        flat = resolve(doc, m)
        changed = {k: v for k, v in flat.items() if light.get(k) != v}
        body = "\n".join(f"  {css_name(k)}: {v};" for k, v in sorted(changed.items()))
        blocks.append(f'[data-theme="{m}"] {{\n{body}\n}}')
        if m == "dark":
            blocks.append("@media (prefers-color-scheme: dark) {\n  :root:not([data-theme=\"light\"]) {\n"
                          + "\n".join(f"    {css_name(k)}: {v};" for k, v in sorted(changed.items())) + "\n  }\n}")
    return "/* Generated by tokens_build.py from design tokens. Do not edit by hand. */\n" + "\n\n".join(blocks) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("--out", default="")
    ap.add_argument("--modes", default="")
    a = ap.parse_args()
    import contrast  # local module

    doc = load_tokens(a.source)
    declared = list(doc.get("$extensions", {}).get(EXT, {}).get("modes", {}).keys())
    modes = [m for m in (a.modes.split(",") if a.modes else ["light"] + declared) if m]
    errors, checks = [], []
    for m in modes:
        flat = resolve(doc, m, errors)
        for p in collect_pairs(doc, flat):
            fg, bg = flat.get(p["fg"]), flat.get(p["bg"])
            if fg is None or bg is None:
                errors.append(f"[{m}] pair {p['fg']} / {p['bg']}: token missing")
                continue
            r = contrast.check_pair(fg, bg, p.get("use", "text"), f"[{m}] {p['fg']} on {p['bg']}")
            r["inferred"] = p.get("inferred", False)
            checks.append(r)
    css = build_css(doc, modes)
    if a.out:
        Path(a.out).write_text(css, encoding="utf-8")
    fails = [c for c in checks if not c["pass"]]
    out = {"source": a.source, "modes": modes, "tokens": len(resolve(doc, "light")), "css_written_to": a.out or None,
           "pair_checks": checks, "floor_failures": len(fails), "errors": sorted(set(errors))}
    if not a.out:
        out["css"] = css  # no --out: the CSS travels inside the JSON so stdout stays one document
    print(json.dumps(out, indent=2))
    bad = ", ".join(f"{c['name']} {c['wcag_ratio']}:1" for c in fails[:4])
    print(f"Built CSS variables for {out['tokens']} tokens in {len(modes)} mode(s) ({', '.join(modes)}). "
          f"Checked {len(checks)} colour pair(s): {len(fails)} Floor failure(s){': ' + bad if bad else ''}. "
          f"{len(out['errors'])} resolution error(s). "
          + ("FAILED." if fails or out["errors"] else "OK: every declared and inferred pair passes."), file=sys.stderr)
    sys.exit(1 if fails or out["errors"] else 0)


if __name__ == "__main__":
    main()
