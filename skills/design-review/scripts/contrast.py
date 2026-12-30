#!/usr/bin/env python3
"""Contrast checks: WCAG 2.x ratio is the gate (Floor); APCA Lc is an advisory second number.

Modes
  contrast.py pair FG BG [--size PX] [--weight N]     one pair, e.g. '#767676' '#fff'
  contrast.py tokens FILE [--pairs PAIRS.json]        DESIGN.md, tokens.json (DTCG) or CSS custom properties
  contrast.py page TARGET [--viewport phone|tablet|desktop] [--theme light|dark|both]
                                                      computed text colours vs effective background, plus
                                                      form-control boundaries (1.4.11), in a real browser;
                                                      elements not rendered to sighted users ([hidden], opacity 0,
                                                      display/visibility, visually-hidden 1px clip) are skipped
  contrast.py selftest                                known values (WCAG and APCA reference pairs)
Common: --out FILE writes the JSON result.

Thresholds (verified 2026-12, WCAG 2.2 Recommendation): text 4.5:1; large text 3:1 where large is
>= 18 pt (24 CSS px) or >= 14 pt bold (18.67 CSS px, weight >= 700); non-text UI 3:1. Ratios are not
rounded (4.499 fails). APCA guidance values (Lc 75 body / 60 large / 45 headline) come from the APCA
author's documentation; APCA is not part of WCAG 2.x and the WCAG 3 draft has not chosen an algorithm.
Exit 1 when a definite pair fails WCAG; 0 otherwise (including NOT MEASURED).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _common as C  # noqa: E402
from colour import (apca_advice, apca_lc, find_colours, is_large_text, parse_colour,  # noqa: E402
                    to_hex, wcag_ratio, wcag_text_threshold, composite)

WCAG_RULE = "FL1 / WCAG 2.2 SC 1.4.3 Contrast (Minimum)"
NONTEXT_RULE = "FL1 / WCAG 2.2 SC 1.4.11 Non-text Contrast"


def assess(fg, bg, size=16.0, weight=400, nontext=False):
    if bg[3] < 1:
        bg = composite(bg, (255.0, 255.0, 255.0, 1.0))
    ratio = wcag_ratio(fg, bg)
    thr = 3.0 if nontext else wcag_text_threshold(size, weight)
    lc = apca_lc(fg, bg)
    if nontext:
        target, label = 45.0, "non-text"
    else:
        target, label = apca_advice(lc, size, weight)
    return {
        "fg": to_hex(composite(fg, bg) if fg[3] < 1 else fg), "bg": to_hex(bg),
        "wcag_ratio": round(ratio, 2), "wcag_ratio_exact": ratio, "wcag_threshold": thr,
        "wcag_pass": ratio >= thr, "large_text": (not nontext) and is_large_text(size, weight),
        "apca_lc": round(lc, 1), "apca_target": target, "apca_class": label,
        "apca_pass": abs(lc) >= target,
    }


def pair_findings(res, a, label, where, basis="measured", nontext=False):
    if not a["wcag_pass"]:
        res["findings"].append(C.finding(
            "contrast-nontext" if nontext else "contrast-text", "Floor",
            f"{label}: {a['fg']} on {a['bg']} = {a['wcag_ratio_exact']:.2f}:1, needs {a['wcag_threshold']}:1"
            + (" (large text)" if a["large_text"] else "") + f". APCA Lc {a['apca_lc']} (advisory target {a['apca_target']:.0f}).",
            rule=NONTEXT_RULE if nontext else WCAG_RULE,
            fix="Darken the foreground or lighten the background (or the reverse in dark themes) until it passes; "
                "pick from the next ramp step rather than inventing a new colour.",
            where=where, value=round(a["wcag_ratio_exact"], 2), threshold=a["wcag_threshold"], basis=basis))
    elif not a["apca_pass"]:
        res["findings"].append(C.finding(
            "contrast-apca-advisory", "P2",
            f"{label}: passes WCAG ({a['wcag_ratio']}:1) but APCA Lc {a['apca_lc']} is under the advisory {a['apca_target']:.0f} for {a['apca_class']}{'' if nontext else ' text'}. "
            "Common on dark themes and thin or small text.",
            rule="accessibility: APCA advisory (not a gate)", fix="Raise contrast or size/weight until both pass, or record the reason in DESIGN.md.",
            where=where, value=a["apca_lc"], threshold=a["apca_target"], basis=basis))


# ---------------------------------------------------------------- token parsing

def _walk_dtcg(node, path, out):
    if isinstance(node, dict):
        if "$value" in node:
            out[".".join(path)] = node["$value"]
            return
        for k, v in node.items():
            if not k.startswith("$"):
                _walk_dtcg(v, path + [k], out)


def load_tokens(path):
    text = C.read_text_safe(path)
    raw = {}
    if path.endswith(".json"):
        data = json.loads(text)
        _walk_dtcg(data, [], raw)
        # flat {"name": "#hex"} maps also accepted
        if not raw:
            raw = {k: v for k, v in data.items() if isinstance(v, str)}
        for _ in range(5):  # resolve {alias.path}
            for k, v in list(raw.items()):
                if isinstance(v, str):
                    m = re.fullmatch(r"\{([^}]+)\}", v.strip())
                    if m and m.group(1) in raw:
                        raw[k] = raw[m.group(1)]
    elif path.endswith(".css") or "--" in text and path.endswith((".scss", ".less")):
        for m in re.finditer(r"(--[\w-]+)\s*:\s*([^;]+);", text):
            raw[m.group(1)] = m.group(2).strip()
        for _ in range(5):
            for k, v in list(raw.items()):
                m = re.fullmatch(r"var\((--[\w-]+)\)", v)
                if m and m.group(1) in raw:
                    raw[k] = raw[m.group(1)]
    else:  # DESIGN.md / markdown: a name and a colour on the same line
        dark_col = False
        for line in text.splitlines():
            if line.strip().startswith("|") and re.search(r"\|\s*dark\s*\|", line, re.I):
                dark_col = True
            elif line.strip().startswith("#"):
                dark_col = False  # new section: forget the previous table header
            cols = list(find_colours(line))
            if not cols:
                continue
            name = None
            m = re.search(r"`([^`]+)`", line)
            if m and not parse_colour(m.group(1)):
                name = m.group(1)
            else:
                m = re.search(r"([A-Za-z][\w.\-/ ]{1,40}?)\s*[:|=]\s*(?:`)?(?:#|rgb|hsl|oklch)", line)
                if m:
                    name = m.group(1).strip(" -*|")
            if name:
                raw.setdefault(name, cols[0][0])
                if len(cols) > 1 and dark_col:  # Light | Dark table: second colour is the dark theme
                    raw.setdefault(name + "@dark", cols[1][0])
    toks = {}
    for k, v in raw.items():
        c = parse_colour(v) if isinstance(v, str) else None
        if c:
            toks[k] = c
    return toks


FG_PAT = re.compile(r"(^|[.\-_/ ])(on[.\-_]|text|fg|foreground|ink|label|link|heading|body|title|content)", re.I)
BG_PAT = re.compile(r"(bg|background|surface|canvas|paper|page|card|base|container|backdrop)", re.I)
NONTEXT_PAT = re.compile(r"(border|outline|focus|ring|divider|stroke|icon)", re.I)
MODIFIER_PAT = re.compile(r"(inverse|inverted|bold|strong|primary|accent|brand|danger|error|success|warning|info|selected|hover|active|pressed|disabled)", re.I)


def classify(name):
    n = name.lower()
    if re.search(r"(^|[.\-_/ ])on[.\-_]", n):
        return "fg"
    if NONTEXT_PAT.search(n):
        return "nontext"
    if FG_PAT.search(n) and not BG_PAT.search(n.split(".")[-1]):
        return "fg"
    if BG_PAT.search(n):
        return "bg"
    return None


def token_pairs(toks):
    fgs = {k: v for k, v in toks.items() if classify(k) == "fg"}
    bgs = {k: v for k, v in toks.items() if classify(k) == "bg"}
    nts = {k: v for k, v in toks.items() if classify(k) == "nontext"}
    pairs = []
    theme = lambda k: "@dark" if k.endswith("@dark") else ""
    for fk, fv in fgs.items():
        m = re.search(r"(?:^|[.\-_/ ])on[.\-_](.+?)(?:@dark)?$", fk, re.I)
        if m:  # on-X pairs with X only
            target = m.group(1).lower()
            for bk, bv in toks.items():
                if bk.lower().replace("@dark", "").endswith(target) and bk != fk and theme(bk) == theme(fk):
                    pairs.append((fk, fv, bk, bv, False, True))
            continue
        for bk, bv in bgs.items():
            if theme(bk) != theme(fk):
                continue
            definite = not MODIFIER_PAT.search(fk) and not MODIFIER_PAT.search(bk)
            pairs.append((fk, fv, bk, bv, False, definite))
    for nk, nv in nts.items():
        for bk, bv in bgs.items():
            if MODIFIER_PAT.search(bk) or theme(bk) != theme(nk):
                continue
            pairs.append((nk, nv, bk, bv, True, not MODIFIER_PAT.search(nk) or "focus" in nk.lower()))
    return pairs, fgs, bgs, nts


def run_tokens(args, res):
    toks = load_tokens(args.file)
    res["stats"]["tokens_found"] = len(toks)
    res["checks_run"].append("token-pair contrast (WCAG 2 gate + APCA advisory)")
    rows = []
    if args.pairs:
        spec = C.load_json(args.pairs)
        for p in spec:
            fg = toks.get(p["fg"]) or parse_colour(p["fg"])
            bg = toks.get(p["bg"]) or parse_colour(p["bg"])
            if not fg or not bg:
                C.not_measured(res, f"pair {p}", "colour not found or unparseable")
                continue
            a = assess(fg, bg, p.get("size", 16), p.get("weight", 400), p.get("nontext", False))
            rows.append({"fg_token": p["fg"], "bg_token": p["bg"], **a})
            pair_findings(res, a, f"{p['fg']} on {p['bg']}", {"file": args.file}, nontext=p.get("nontext", False))
    else:
        pairs, fgs, bgs, nts = token_pairs(toks)
        if not pairs:
            C.not_measured(res, "token pairs", "could not tell text tokens from surface tokens by name; pass --pairs PAIRS.json")
        for fk, fv, bk, bv, nontext, definite in pairs:
            a = assess(fv, bv, 16, 400, nontext)
            a_large = assess(fv, bv, 24, 400, nontext) if not nontext else a
            rows.append({"fg_token": fk, "bg_token": bk, "definite": definite, "passes_large_only": (not a["wcag_pass"]) and a_large["wcag_pass"], **a})
            pair_findings(res, a, f"{fk} on {bk}" + ("" if definite else " (assumed pairing; confirm it is used)"),
                          {"file": args.file, "tokens": [fk, bk]}, basis="measured" if definite else "suspect", nontext=nontext)
    for r in rows:
        r.pop("wcag_ratio_exact", None)
    res["stats"]["pairs"] = rows


# ---------------------------------------------------------------- page mode

PAGE_JS = r"""
() => {
  const out = { text: [], controls: [], unresolved: [] };
  const opacityChain = (el) => { let o = 1; for (let c = el; c && c.nodeType === 1; c = c.parentElement) o *= parseFloat(getComputedStyle(c).opacity); return o; };
  // Not rendered to sighted users: [hidden], display/visibility, opacity 0 anywhere up the chain, zero or 1px boxes,
  // and the visually-hidden pattern (clip rect 0/1px, clip-path inset 50%+). Such elements are skipped; their visible
  // trigger (label or button) is what gets checked.
  const clipped = (cs) => /rect\((0|1)px,? ?(0|1)px,? ?(0|1)px,? ?(0|1)px\)/.test(cs.clip || '') ||
                          /inset\((50|100)%/.test(cs.clipPath || '');
  const vis = (el) => {
    if (el.closest('[hidden]')) return false;
    if (el.checkVisibility && !el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return false;
    const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    if (r.width <= 1 || r.height <= 1) return false;
    if (cs.visibility !== 'visible' || cs.display === 'none') return false;
    if (opacityChain(el) === 0) return false;
    for (let c = el, i = 0; c && c.nodeType === 1 && i < 4; c = c.parentElement, i++) if (clipped(getComputedStyle(c))) return false;
    return true; };
  const els = Array.from(document.querySelectorAll('body *')).slice(0, 4000);
  for (const el of els) {
    const txt = Array.from(el.childNodes).filter(n => n.nodeType === 3).map(n => n.textContent).join('').replace(/\s+/g, ' ').trim();
    const isField = ['INPUT', 'TEXTAREA', 'SELECT'].includes(el.tagName);
    if (!txt && !(isField && (el.value || el.placeholder))) continue;
    if (!vis(el)) continue;
    const cs = getComputedStyle(el);
    const clipText = (cs.backgroundClip === 'text' || cs.webkitBackgroundClip === 'text');
    const fg = window.__drParse(cs.color);
    const bg = window.__drBg(el);
    const item = { selector: window.__drSel(el), text: (txt || el.value || el.placeholder || '').slice(0, 50),
      size: parseFloat(cs.fontSize), weight: parseInt(cs.fontWeight, 10) || 400, fg, bg: bg.rgba,
      opacity: opacityChain(el), disabled: !!el.disabled || el.getAttribute('aria-disabled') === 'true' };
    if (clipText || (fg && fg[3] === 0)) { out.unresolved.push({ ...item, reason: 'gradient or clipped text (background-clip: text)' }); continue; }
    if (bg.unresolved) { out.unresolved.push({ ...item, reason: bg.unresolved }); continue; }
    if (cs.textShadow && cs.textShadow !== 'none') item.textShadow = cs.textShadow;
    out.text.push(item);
    if (isField && el.placeholder && !el.value) {
      const ph = getComputedStyle(el, '::placeholder');
      out.text.push({ ...item, selector: item.selector + '::placeholder', text: el.placeholder.slice(0, 50), fg: window.__drParse(ph.color), placeholder: true });
    }
  }
  const fields = Array.from(document.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]):not([type=range]):not([type=submit]):not([type=button]), select, textarea')).filter(vis);
  for (const el of fields) {
    const cs = getComputedStyle(el);
    const parentBg = window.__drBg(el.parentElement);
    const bw = Math.max(parseFloat(cs.borderTopWidth), parseFloat(cs.borderBottomWidth));
    const boundary = bw >= 1 ? window.__drParse(cs.borderBottomColor) : window.__drParse(cs.backgroundColor);
    out.controls.push({ selector: window.__drSel(el), boundary, borderWidth: bw, parentBg: parentBg.rgba, unresolved: parentBg.unresolved,
      ownBg: window.__drParse(cs.backgroundColor) });
  }
  return out;
}
"""


def run_page(args, res):
    try:
        pw, browser = C.launch_browser()
    except C.BrowserUnavailable as exc:
        C.not_measured(res, "rendered text contrast", str(exc))
        C.not_measured(res, "form-control boundary contrast", str(exc))
        return
    vps = {v["name"]: v for v in C.load_viewports()["core"]}
    vp = vps.get(args.viewport, vps["phone"])
    themes = ["light", "dark"] if args.theme == "both" else [args.theme]
    groups, unresolved_total = {}, 0
    try:
        datas = {}
        for theme in themes:
            ctx, page = C.open_page(browser, args.target, width=vp["width"], height=vp["height"], color_scheme=theme)
            try:
                datas[theme] = page.evaluate(PAGE_JS)
            finally:
                ctx.close()
        if len(datas) == 2:
            sig = lambda d: sorted((json.dumps(t["fg"]), json.dumps(t["bg"]), t["selector"]) for t in d["text"])
            if sig(datas["light"]) == sig(datas["dark"]):
                del datas["dark"]
                res["stats"]["dark_theme"] = "identical to light (page does not respond to prefers-color-scheme); dark results omitted"
        themes = list(datas)
        for theme, data in datas.items():
            for t in data["text"]:
                if not t["fg"]:
                    continue
                fg = tuple(float(x) for x in t["fg"])
                fg = (fg[0], fg[1], fg[2], fg[3] * t["opacity"])
                bg = tuple(float(x) for x in t["bg"])
                a = assess(fg, bg, t["size"], t["weight"])
                if t.get("disabled"):
                    continue  # inactive components are exempt from 1.4.3
                key = (theme, a["fg"], a["bg"], a["large_text"], t.get("placeholder", False))
                g = groups.setdefault(key, {"a": a, "items": [], "theme": theme, "placeholder": t.get("placeholder", False),
                                            "shadow": t.get("textShadow")})
                g["items"].append(t)
            for u in data["unresolved"]:
                unresolved_total += 1
                if unresolved_total <= 10:
                    res["findings"].append(C.finding(
                        "contrast-unresolved", "P2",
                        f"Could not compute contrast for '{u['text']}' ({u['reason']}); check it in the screenshot or sample pixels.",
                        rule=WCAG_RULE, basis="suspect", fix="Ensure the darkest/lightest part of the image or gradient behind the text still gives 4.5:1, or add a solid scrim.",
                        where={"selector": u["selector"], "theme": theme}))
            for c in data["controls"]:
                if not c["boundary"] or c["unresolved"]:
                    continue
                bnd = tuple(float(x) for x in c["boundary"])
                if bnd[3] == 0:
                    bnd = tuple(float(x) for x in c["ownBg"]) if c["ownBg"] else bnd
                if bnd[3] == 0:
                    res["findings"].append(C.finding(
                        "contrast-nontext", "Floor", f"Field {c['selector']} has no visible boundary (transparent border and background).",
                        rule=NONTEXT_RULE, fix="Give fields a border or fill with 3:1 against the surrounding surface.",
                        where={"selector": c["selector"], "theme": theme}))
                    continue
                pb = tuple(float(x) for x in c["parentBg"])
                a = assess(bnd, pb, nontext=True)
                pair_findings(res, a, f"Field boundary {c['selector']} ({theme})", {"selector": c["selector"], "theme": theme}, nontext=True)
    finally:
        browser.close()
        pw.stop()
    res["checks_run"] += ["rendered text contrast (" + ", ".join(themes) + f" @ {vp['name']})", "form-control boundary contrast"]
    rows = []
    for key, g in groups.items():
        a = g["a"]
        sels = [i["selector"] for i in g["items"]]
        label = f"{'Placeholder' if g['placeholder'] else 'Text'} '{g['items'][0]['text']}' ({g['theme']}, {len(sels)} element(s))"
        where = {"selector": sels[0], "also": sels[1:5], "theme": g["theme"]}
        before = len(res["findings"])
        pair_findings(res, a, label, where, basis="suspect" if g.get("shadow") else "measured")
        if g.get("shadow") and len(res["findings"]) > before:
            res["findings"][-1]["message"] += " Text has a text-shadow, which may raise effective contrast; confirm visually."
        rows.append({"theme": g["theme"], "fg": a["fg"], "bg": a["bg"], "ratio": a["wcag_ratio"], "needs": a["wcag_threshold"],
                     "apca_lc": a["apca_lc"], "count": len(sels), "example": sels[0]})
    res["stats"]["pairs"] = sorted(rows, key=lambda r: r["ratio"])[:60]
    res["stats"]["unique_pairs"] = len(rows)
    if unresolved_total:
        C.not_measured(res, f"contrast of {unresolved_total} text element(s) over images/gradients/clip-text", "needs pixel sampling; inspect the screenshot")


def selftest(res):
    cases = [("#767676", "#ffffff", 4.54, True), ("#777777", "#ffffff", 4.48, False),
             ("#000000", "#ffffff", 21.0, True), ("#ffffff", "#ffffff", 1.0, False)]
    apca = [("#888888", "#ffffff", 63.056469930209424), ("#ffffff", "#888888", -68.54146436644962),
            ("#000000", "#aaaaaa", 58.146262578561334), ("#aaaaaa", "#000000", -56.24113336839742),
            ("#112233", "#ddeeff", 91.66830811481631)]
    ok = True
    for fg, bg, want, passes in cases:
        a = assess(parse_colour(fg), parse_colour(bg))
        good = abs(a["wcag_ratio"] - want) < 0.01 and a["wcag_pass"] == passes
        ok &= good
        res["stats"].setdefault("wcag", []).append({"fg": fg, "bg": bg, "ratio": a["wcag_ratio"], "want": want, "ok": good})
    for fg, bg, want in apca:
        lc = apca_lc(parse_colour(fg), parse_colour(bg))
        good = abs(lc - want) < 1e-6
        ok &= good
        res["stats"].setdefault("apca", []).append({"fg": fg, "bg": bg, "lc": lc, "want": want, "ok": good})
    large = [(24, 400, True), (23.9, 400, False), (18.67, 700, True), (18.5, 700, False), (19, 600, False)]
    for size, weight, want in large:
        good = is_large_text(size, weight) == want
        ok &= good
        res["stats"].setdefault("large_text", []).append({"size": size, "weight": weight, "large": want, "ok": good})
    res["checks_run"].append("selftest")
    res["summary"] = "contrast selftest: " + ("all reference values reproduced." if ok else "MISMATCH, see stats.")
    return ok


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    p1 = sub.add_parser("pair"); p1.add_argument("fg"); p1.add_argument("bg")
    p1.add_argument("--size", type=float, default=16); p1.add_argument("--weight", type=float, default=400)
    p1.add_argument("--nontext", action="store_true")
    p2 = sub.add_parser("tokens"); p2.add_argument("file"); p2.add_argument("--pairs")
    p3 = sub.add_parser("page"); p3.add_argument("target")
    p3.add_argument("--viewport", default="phone"); p3.add_argument("--theme", default="both", choices=["light", "dark", "both"])
    sub.add_parser("selftest")
    for p in (p1, p2, p3, sub.choices["selftest"]):
        p.add_argument("--out")
    a = ap.parse_args(argv)

    res = C.new_result("contrast", getattr(a, "target", None) or getattr(a, "file", None))
    if a.mode == "pair":
        fg, bg = parse_colour(a.fg), parse_colour(a.bg)
        if not fg or not bg:
            print("unparseable colour", file=sys.stderr)
            return 2
        r = assess(fg, bg, a.size, a.weight, a.nontext)
        r.pop("wcag_ratio_exact")
        res["stats"]["pair"] = r
        res["checks_run"].append("pair")
        pair_findings(res, assess(fg, bg, a.size, a.weight, a.nontext), f"{a.fg} on {a.bg}", {}, nontext=a.nontext)
        res["summary"] = (f"{a.fg} on {a.bg}: WCAG {r['wcag_ratio']}:1 (needs {r['wcag_threshold']}, "
                          f"{'PASS' if r['wcag_pass'] else 'FAIL'}); APCA Lc {r['apca_lc']} "
                          f"(advisory {r['apca_target']:.0f}, {'ok' if r['apca_pass'] else 'below'}).")
    elif a.mode == "tokens":
        run_tokens(a, res)
    elif a.mode == "page":
        run_page(a, res)
    else:
        ok = selftest(res)
        C.emit(res, a.out)
        return 0 if ok else 1
    return C.emit(res, a.out)


if __name__ == "__main__":
    sys.exit(main())
