#!/usr/bin/env python3
"""WCAG 2.2 contrast ratio (the gate) plus APCA Lc (advisory) for colour pairs.

Floor FL1: text 4.5:1; large text (>= 24 px, or >= 18.66 px at weight 700+) 3:1;
non-text (UI boundaries, focus rings, icons, chart marks) 3:1.
APCA Lc is reported as a second number only. Guide values [U]: 75 body, 60 large/bold,
45 headlines and non-text, 30 incidental. APCA is not part of WCAG 2 or the current WCAG 3 draft.

Usage:
  python3 contrast.py "#767676" "#ffffff"                     # one or more fg bg pairs
  python3 contrast.py "#00000099" "#ffffff" --use non-text    # alpha is composited over bg
  python3 contrast.py --pairs pairs.json                      # [{"name","fg","bg","use","px","weight"}]
  python3 contrast.py --tokens tokens.json [--mode dark]      # pairs declared in the token file

use: text (default) | large-text | non-text | decorative (reported, never fails)

Prints JSON on stdout and a one-paragraph summary on stderr. Exit 1 if any pair fails its use (a Floor failure).
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import colour_math as cm  # noqa: E402

THRESH = {"text": 4.5, "large-text": 3.0, "non-text": 3.0, "decorative": 0.0}
APCA_GUIDE = {"text": 75, "large-text": 60, "non-text": 45, "decorative": 0}


def check_pair(fg_s, bg_s, use="text", name=None, px=None, weight=400):
    fg, bg = cm.parse_color(fg_s), cm.parse_color(bg_s)
    if fg is None or bg is None:
        return {"name": name, "fg": fg_s, "bg": bg_s, "error": "colour not understood", "pass": False}
    if bg[3] < 1:
        bg = cm.composite(bg, (1.0, 1.0, 1.0, 1.0))
    if fg[3] < 1:
        fg = cm.composite(fg, bg)
    if use == "text" and px is not None and cm.is_large_text(px, weight):
        use = "large-text"
    ratio = cm.wcag_ratio(fg, bg)
    lc = cm.apca_lc(fg, bg)
    need = THRESH.get(use, 4.5)
    ok = ratio + 1e-9 >= need
    apca_ok = abs(lc) >= APCA_GUIDE.get(use, 75)
    res = {"name": name, "fg": fg_s, "bg": bg_s, "use": use,
           "wcag_ratio": round(ratio, 2), "required": need, "pass": ok,
           "passes": {"text": ratio >= 4.5, "large_text": ratio >= 3.0, "non_text": ratio >= 3.0},
           "apca_lc": round(lc, 1), "apca_guide": APCA_GUIDE.get(use), "apca_advisory_ok": apca_ok}
    if ok and not apca_ok and use != "decorative":
        res["note"] = "Passes WCAG 2 but is below the APCA guide value; common for dark themes and thin text. Consider strengthening."
    if not ok and apca_ok:
        res["note"] = "Fails WCAG 2 (the gate) although APCA looks fine. Does not ship without a recorded reason; fix until both pass."
    return res


def pairs_from_tokens(path, mode):
    import tokens_build as tb  # shares the resolver
    doc = tb.load_tokens(path)
    flat = tb.resolve(doc, mode)
    return [{"name": f"{p['fg']} on {p['bg']}", "fg": flat.get(p["fg"]), "bg": flat.get(p["bg"]),
             "use": p.get("use", "text")} for p in tb.collect_pairs(doc, flat)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("colours", nargs="*", help="fg bg [fg bg ...]")
    ap.add_argument("--use", default="text", choices=list(THRESH))
    ap.add_argument("--px", type=float, default=None, help="font size in CSS px (decides large text)")
    ap.add_argument("--weight", type=int, default=400)
    ap.add_argument("--pairs", default="")
    ap.add_argument("--tokens", default="")
    ap.add_argument("--mode", default="light")
    a = ap.parse_args()

    items = []
    if len(a.colours) % 2:
        ap.error("colours must come in fg bg pairs")
    for i in range(0, len(a.colours), 2):
        items.append({"fg": a.colours[i], "bg": a.colours[i + 1], "use": a.use, "px": a.px, "weight": a.weight})
    if a.pairs:
        items += json.loads(Path(a.pairs).read_text(encoding="utf-8"))
    if a.tokens:
        items += pairs_from_tokens(a.tokens, a.mode)
    if not items:
        ap.error("give colour pairs, --pairs or --tokens")

    results = [check_pair(it.get("fg"), it.get("bg"), it.get("use", "text"), it.get("name"),
                          it.get("px"), it.get("weight", 400)) for it in items]
    fails = [r for r in results if not r["pass"]]
    advis = [r for r in results if r.get("pass") and not r.get("apca_advisory_ok", True) and r.get("use") != "decorative"]
    print(json.dumps({"results": results, "floor_failures": len(fails), "apca_advisories": len(advis)}, indent=2))
    worst = sorted([r for r in results if "wcag_ratio" in r], key=lambda r: r["wcag_ratio"] - r["required"])[:3]
    worst_s = ", ".join(f"{r.get('name') or (r['fg'] + ' on ' + r['bg'])} {r['wcag_ratio']}:1 (needs {r['required']})" for r in worst)
    print(f"Checked {len(results)} pair(s) against WCAG 2.2 AA (the gate) with APCA as an advisory second number. "
          f"{len(fails)} Floor failure(s); {len(advis)} pair(s) pass WCAG but sit below the APCA guide. "
          f"Tightest: {worst_s}. "
          + ("FAILED: fix the failing pairs before showing or shipping." if fails else "All pairs pass their intended use."), file=sys.stderr)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
