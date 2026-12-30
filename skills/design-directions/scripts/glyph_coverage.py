#!/usr/bin/env python3
"""Check that a font (or a stack of fonts) covers the characters a product needs.

A display or brand font that lacks a script falls back glyph by glyph and breaks the
look mid-word. Run this for every family named in DESIGN.md against every script in
PRODUCT.md before committing to it.

Limits: this checks the character map only. Correct conjuncts and vowel-sign placement
also need the font's shaping tables; render real words and look (report that as
"inspected", not "measured").

Usage:
  python3 glyph_coverage.py --font Brand-Regular.ttf --scripts latin,tamil
  python3 glyph_coverage.py Display.woff2 NotoSansTamil.woff2 --scripts latin,tamil        # positional files work too
  python3 glyph_coverage.py --font Display.woff2 --font NotoSansTamil.ttf --scripts latin,devanagari,tamil   # a stack: first font that has the glyph wins
  python3 glyph_coverage.py --family "Noto Sans Tamil" --scripts tamil     # resolve an installed family with fc-match
  python3 glyph_coverage.py --font X.ttf --text "ஸ்ரீ ராம் धर्म ā ṛ ṣ"         # custom sample

Scripts: latin, latin-diacritics (IAST / ISO 15919 transliteration), devanagari, tamil,
bengali, gujarati, gurmukhi, kannada, malayalam, odia, telugu.
Curated core sets are used for latin, latin-diacritics, devanagari and tamil; other Indic
scripts use the letters, marks and digits of their Unicode block (threshold 95%, [U]).

Requires fontTools (and brotli for .woff2). If missing, prints NOT MEASURED and exits 0.
Prints JSON on stdout and a one-paragraph summary on stderr. Exit 1 if a required script is not fully covered.
"""
import argparse
import json
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path


def rng(a, b):
    return list(range(a, b + 1))


CORE = {
    "latin": [ord(c) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,:;!?'\"()-–—%&@/₹"],
    "latin-diacritics": [ord(c) for c in "āĀīĪūŪṛṚṝṜḷḶḹḸēĒōŌṅṄñÑṭṬḍḌṇṆśŚṣṢḥḤṃṂṁ"],
    "devanagari": rng(0x0901, 0x0903) + rng(0x0905, 0x0914) + rng(0x0915, 0x0939) + rng(0x093C, 0x094D)
                  + [0x0950] + rng(0x0960, 0x0965) + rng(0x0966, 0x096F),
    "tamil": rng(0x0B82, 0x0B83) + rng(0x0B85, 0x0B8A) + rng(0x0B8E, 0x0B90) + rng(0x0B92, 0x0B95)
             + rng(0x0B99, 0x0B9A) + [0x0B9C] + rng(0x0B9E, 0x0B9F) + rng(0x0BA3, 0x0BA4) + rng(0x0BA8, 0x0BAA)
             + rng(0x0BAE, 0x0BB9) + rng(0x0BBE, 0x0BC2) + rng(0x0BC6, 0x0BC8) + rng(0x0BCA, 0x0BCD)
             + [0x0BD0, 0x0BD7] + rng(0x0BE6, 0x0BEF),
}
BLOCKS = {"bengali": (0x0980, 0x09FF), "gurmukhi": (0x0A00, 0x0A7F), "gujarati": (0x0A80, 0x0AFF),
          "odia": (0x0B00, 0x0B7F), "telugu": (0x0C00, 0x0C7F), "kannada": (0x0C80, 0x0CFF),
          "malayalam": (0x0D00, 0x0D7F)}
SAMPLES = {"devanagari": "क्षत्रिय श्री धर्म", "tamil": "ஸ்ரீ தமிழ் க்ஷ", "latin-diacritics": "kṛṣṇa śānti"}


def script_set(name):
    if name in CORE:
        return CORE[name], 1.0
    if name in BLOCKS:
        lo, hi = BLOCKS[name]
        cps = []
        for cp in range(lo, hi + 1):
            try:
                cat = unicodedata.category(chr(cp))
            except ValueError:
                continue
            if cat in ("Lo", "Mn", "Mc", "Nd") and unicodedata.name(chr(cp), ""):
                cps.append(cp)
        return cps, 0.95
    raise SystemExit(f"unknown script '{name}'")


def resolve_family(family):
    if not shutil.which("fc-match"):
        return None, "fc-match not available"
    try:
        out = subprocess.run(["fc-match", "-f", "%{file}\t%{family}", family], capture_output=True, text=True, timeout=10).stdout
    except Exception as e:  # noqa: BLE001
        return None, str(e)
    if not out:
        return None, "fc-match returned nothing"
    path, fam = (out.split("\t") + [""])[:2]
    if family.lower() not in fam.lower():
        return None, f"'{family}' is not installed (fc-match fell back to '{fam}')"
    return path, None


def load_cmap(path):
    from fontTools.ttLib import TTFont, TTCollection
    p = str(path)
    if p.lower().endswith((".ttc", ".otc")):
        coll = TTCollection(p)
        cmap = set()
        for f in coll.fonts[:1]:
            cmap |= set(f.getBestCmap() or {})
        return cmap
    f = TTFont(p, lazy=True)
    return set(f.getBestCmap() or {})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fonts", nargs="*", help="font files (a fallback stack, first font that has the glyph wins)")
    ap.add_argument("--font", action="append", default=[], help="font file; repeat for a fallback stack")
    ap.add_argument("--family", action="append", default=[], help="installed family name (resolved with fc-match)")
    ap.add_argument("--scripts", default="latin")
    ap.add_argument("--text", default="", help="custom sample text that must be covered")
    a = ap.parse_args()

    try:
        import fontTools  # noqa: F401
    except ImportError:
        print(json.dumps({"measured": False, "reason": "fontTools not installed"}))
        print("NOT MEASURED: fontTools is not installed (pip install fonttools). Glyph coverage was not checked; "
              "say so in the report and do not claim the font covers the scripts.", file=sys.stderr)
        sys.exit(0)

    fonts, notes = [], []
    for f in list(a.fonts) + a.font:
        fonts.append(f)
    for fam in a.family:
        path, err = resolve_family(fam)
        if path:
            fonts.append(path)
        else:
            notes.append(f"family '{fam}': {err}")
    if not fonts:
        print(json.dumps({"measured": False, "reason": "; ".join(notes) or "no font given"}))
        print("NOT MEASURED: no font file could be loaded (" + ("; ".join(notes) or "no font given")
              + "). Provide the font file(s) as arguments or with --font.", file=sys.stderr)
        sys.exit(0)

    cmaps, loaded = [], []
    for f in fonts:
        try:
            cmaps.append(load_cmap(f))
            loaded.append(f)
        except Exception as e:  # noqa: BLE001
            msg = str(e)
            if "brotli" in msg.lower() or f.lower().endswith(".woff2"):
                msg += " (reading .woff2 needs the brotli package)"
            notes.append(f"{f}: NOT MEASURED, could not read ({msg})")
    if not cmaps:
        print(json.dumps({"measured": False, "notes": notes}))
        print("NOT MEASURED: none of the fonts could be read. " + " ".join(notes), file=sys.stderr)
        sys.exit(0)

    union = set().union(*cmaps)
    required = [s.strip().lower() for s in a.scripts.split(",") if s.strip()]
    results, failed = [], []
    targets = [(s, *script_set(s)) for s in required]
    if a.text:
        targets.append(("custom-text", sorted({ord(c) for c in a.text if not c.isspace()}), 1.0))
    for name, cps, need in targets:
        missing = [cp for cp in cps if cp not in union]
        cov = 1 - len(missing) / len(cps) if cps else 1.0
        per_font = []
        for f, cm_ in zip(loaded, cmaps):
            per_font.append({"font": Path(f).name, "coverage": round(1 - sum(1 for cp in cps if cp not in cm_) / len(cps), 3)})
        ok = cov + 1e-9 >= need
        if not ok:
            failed.append(name)
        results.append({"script": name, "chars_checked": len(cps), "coverage": round(cov, 3), "required": need,
                        "pass": ok, "per_font": per_font,
                        "missing_sample": "".join(chr(cp) for cp in missing[:30]),
                        "missing_codepoints": [f"U+{cp:04X}" for cp in missing[:30]],
                        "render_check_words": SAMPLES.get(name)})
    out = {"measured": True, "fonts": [Path(f).name for f in loaded], "results": results, "notes": notes,
           "limit": "Character map only; conjunct shaping and mark placement need a rendered check."}
    print(json.dumps(out, indent=2, ensure_ascii=False))
    summ = "; ".join(f"{r['script']} {round(r['coverage'] * 100, 1)}%" for r in results)
    print(f"Glyph coverage for {', '.join(out['fonts'])} (as a fallback stack): {summ}. "
          + (f"FAILED for {', '.join(failed)}: name a fallback family that covers it in DESIGN.md, with its own line height, "
             "or choose another font." if failed else "All required scripts covered by the character map.")
          + " Shaping was not measured; render the sample words and inspect.", file=sys.stderr)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
