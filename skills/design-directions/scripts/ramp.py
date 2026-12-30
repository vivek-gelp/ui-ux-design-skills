#!/usr/bin/env python3
"""Build a 12-step colour ramp in OKLCH from one seed colour, with a role per step.

Roles (Radix-style 12-step model): 1-2 app and subtle backgrounds; 3-5 component
backgrounds (rest, hover, pressed/selected); 6-8 borders (subtle, control, strong/focus);
9-10 solid fills and hover; 11 low-contrast text; 12 high-contrast text.
Step 11 is solved to reach at least 4.5:1 against step 2; step 12 reaches --text-target
(default 7; use 12 or more for outdoor or sunlight use) when the hue allows.

The brand seed is always kept exactly, but it is placed at the step whose lightness it fits
(reported as seed_step). A mid-lightness seed lands on step 9 as before. A very light seed
(for example a pale yellow) or, in the dark ramp, a deep seed (for example navy) lands on the
step it matches, and step 9 is generated at a usable fill lightness, so the ramp stays in
lightness order instead of breaking at step 9.

Warns when any background step (1-5) falls into a banned surface cluster from data/default-clusters.json
(for example the cream-parchment band) or when a dark ramp's background and fill together
match a banned dark cluster.

Usage:
  python3 ramp.py "#2b6f7a" [--name accent] [--mode light|dark|both] [--text-target 12] [--css] [--json-tokens]

Output: JSON on stdout and a one-paragraph summary on stderr. With --json-tokens, stdout is a
single W3C Design Tokens (DTCG) document only (dark steps under $extensions.design-skills.modes.dark),
ready to merge into tokens.json. With --css, the CSS custom properties are included in the JSON as "css".
Exit 0 unless the input is invalid; the seed's own limits and warnings are reported, not failed.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import colour_math as cm  # noqa: E402

DATA = HERE.parent / "data"
ROLES = {1: "app background", 2: "subtle background", 3: "component background", 4: "component hover",
         5: "component pressed / selected", 6: "subtle border, separators", 7: "control border",
         8: "strong border, focus ring", 9: "solid fill", 10: "solid fill hover",
         11: "low-contrast text", 12: "high-contrast text"}
L_LIGHT = {1: 0.993, 2: 0.982, 3: 0.958, 4: 0.935, 5: 0.908, 6: 0.875, 7: 0.83, 8: 0.76, 9: 0.6}
L_DARK = {1: 0.17, 2: 0.20, 3: 0.245, 4: 0.285, 5: 0.325, 6: 0.375, 7: 0.44, 8: 0.53, 9: 0.68}
C_FACTOR = {1: 0.06, 2: 0.12, 3: 0.22, 4: 0.3, 5: 0.38, 6: 0.48, 7: 0.6, 8: 0.78, 9: 1.0, 10: 1.0, 11: 0.85, 12: 0.45}
# a seed lands on step 9 when its lightness is inside the fill band for that mode
FILL_BAND = {"light": (0.40, 0.74), "dark": (0.55, 0.88)}


def solve(C, H, against, target, lighter):
    """Highest (lighter=False) or lowest (lighter=True) L whose colour reaches target against `against`."""
    lo, hi, best = 0.0, 1.0, None
    for _ in range(40):
        mid = (lo + hi) / 2
        hx, _ = cm.oklch_to_hex_gamut(mid, C, H)
        ok = cm.wcag_ratio(cm.parse_color(hx), against) >= target
        if ok:
            best = mid
            lo, hi = (lo, mid) if lighter else (mid, hi)
        else:
            lo, hi = (mid, hi) if lighter else (lo, mid)
    return best


def lch_of(hexv):
    return cm.srgb_to_oklch(*cm.parse_color(hexv)[:3])


def build(seed_hex, mode, text_target=7.0):
    c = cm.parse_color(seed_hex)
    seed_exact = cm.to_hex(*c[:3])
    sL, sC, sH = cm.srgb_to_oklch(*c[:3])
    Ls = L_LIGHT if mode == "light" else L_DARK
    dark = mode == "dark"
    steps = {i: cm.oklch_to_hex_gamut(Ls[i], sC * C_FACTOR[i], sH)[0] for i in range(1, 9)}
    lo_b, hi_b = FILL_BAND[mode]
    seed_step = 9 if lo_b <= sL <= hi_b else None
    fill_L = sL if seed_step == 9 else Ls[9]
    steps[9] = seed_exact if seed_step == 9 else cm.oklch_to_hex_gamut(fill_L, sC, sH)[0]
    l10 = fill_L + 0.045 if dark else fill_L - 0.045
    steps[10] = cm.oklch_to_hex_gamut(max(0, min(1, l10)), sC, sH)[0]
    bg2 = cm.parse_color(steps[2])
    l11 = solve(sC * C_FACTOR[11], sH, bg2, 4.7, dark)
    t12 = max(text_target, 10.0 if dark else 11.0)
    l12 = solve(sC * C_FACTOR[12], sH, bg2, t12, dark)
    if l12 is None:
        l12 = solve(sC * C_FACTOR[12], sH, bg2, text_target, dark)
    if l12 is None:  # hue cannot reach the target at this chroma: drop chroma to neutral
        l12 = solve(0.0, sH, bg2, text_target, dark) or (0.99 if dark else 0.0)
    if dark:
        l11 = max(l11, min(0.97, l10 + 0.04))
        l12 = max(l12, min(0.99, l11 + 0.08))
    else:
        l11 = min(l11, max(0.05, l10 - 0.04))
        l12 = min(l12, max(0.0, l11 - 0.12))
    steps[11] = cm.oklch_to_hex_gamut(l11, sC * C_FACTOR[11], sH)[0]
    steps[12] = cm.oklch_to_hex_gamut(l12, sC * C_FACTOR[12], sH)[0]

    if seed_step is None:
        # place the exact seed on the step whose lightness it fits (text steps only if it meets their target)
        cands = []
        for i in range(1, 13):
            if i in (9, 10):
                continue
            if i == 11 and cm.wcag_ratio(c, bg2) < 4.5:
                continue
            if i == 12 and cm.wcag_ratio(c, bg2) < text_target:
                continue
            cands.append((abs(lch_of(steps[i])[0] - sL), i))
        seed_step = min(cands)[1]
        steps[seed_step] = seed_exact

    out = []
    s1 = cm.parse_color(steps[1])
    bg2 = cm.parse_color(steps[2])
    for i in range(1, 13):
        rgb = cm.parse_color(steps[i])
        L, C, H = cm.srgb_to_oklch(*rgb[:3])
        role = ROLES[i] + (" (brand seed, exact)" if i == seed_step else "")
        out.append({"step": i, "hex": steps[i], "oklch": [round(L, 3), round(C, 4), round(H, 1)], "role": role,
                    "vs_step1": round(cm.wcag_ratio(rgb, s1), 2), "vs_step2": round(cm.wcag_ratio(rgb, bg2), 2),
                    "vs_white": round(cm.wcag_ratio(rgb, (1, 1, 1)), 2), "vs_black": round(cm.wcag_ratio(rgb, (0, 0, 0)), 2)})
    Lseq = [s["oklch"][0] for s in out]
    mono = all((Lseq[i + 1] >= Lseq[i] - 0.002) if dark else (Lseq[i + 1] <= Lseq[i] + 0.002) for i in range(11))
    meta = {"seed_step": seed_step, "seed_role": ROLES[seed_step], "monotonic": mono,
            "step12_vs_step2": out[11]["vs_step2"], "text_target": text_target,
            "step12_meets_text_target": out[11]["vs_step2"] >= text_target}
    return out, meta


def cluster_warnings(ramp, mode, clusters):
    """Steps that land in a banned surface cluster, or dark background + fill matching a banned dark cluster."""
    warns = []
    for cl in clusters:
        sig = cl.get("signature", {})
        if set(sig) == {"surface"}:
            g = sig["surface"]
            for s in ramp[:5]:  # background roles only (steps 1-5)
                L, C, H = s["oklch"]
                if ("L_range" not in g or g["L_range"][0] <= L <= g["L_range"][1]) and \
                   ("C_range" not in g or g["C_range"][0] <= C <= g["C_range"][1]) and \
                   ("L_max" not in g or L <= g["L_max"]) and \
                   ("H_range" not in g or cm.hue_in_range(H, g["H_range"])):
                    warns.append({"mode": mode, "step": s["step"], "hex": s["hex"], "cluster": cl["id"],
                                  "note": f"step {s['step']} sits in the '{cl['id']}' band; do not use it as a page surface "
                                          "unless DESIGN.md allows the cluster"})
        elif set(sig) == {"surface", "accent"} and mode == "dark":
            gs, ga = sig["surface"], sig["accent"]
            fill = ramp[8]["oklch"]
            fill_hit = ("C_min" not in ga or fill[1] >= ga["C_min"]) and ("H_range" not in ga or cm.hue_in_range(fill[2], ga["H_range"]))
            bg_hit = any("L_max" in gs and s["oklch"][0] <= gs["L_max"] for s in ramp[:3])
            if fill_hit and bg_hit:
                warns.append({"mode": mode, "step": 9, "hex": ramp[8]["hex"], "cluster": cl["id"],
                              "note": f"dark steps 1-3 with step 9 as the accent match '{cl['id']}'; pair this hue with a "
                                      "light or mid surface, or record the override in DESIGN.md"})
    return warns


def seed_report(seed_hex, ramp_light):
    c = cm.parse_color(seed_hex)
    white, black = (1, 1, 1), (0, 0, 0)
    near_black = cm.parse_color(ramp_light[11]["hex"])
    rw, rb, rn = cm.wcag_ratio(c, white), cm.wcag_ratio(c, black), cm.wcag_ratio(c, near_black)
    fg_choice = "white" if rw >= 4.5 else ("step 12 (dark)" if rn >= 4.5 else ("black" if rb >= 4.5 else "none reaches 4.5:1"))
    text_step = next((s for s in ramp_light if s["step"] >= 9 and s["vs_white"] >= 4.5), None)
    return {"seed": seed_hex, "on_white": round(rw, 2), "as_text_on_white": rw >= 4.5,
            "as_boundary_or_icon_on_white": rw >= 3.0,
            "foreground_on_seed_fill": fg_choice,
            "ratio_white_on_seed": round(rw, 2), "ratio_step12_on_seed": round(rn, 2), "ratio_black_on_seed": round(rb, 2),
            "text_safe_step_on_white": text_step["step"] if text_step else None,
            "advice": ("Seed can be text and a control colour on white." if rw >= 4.5 else
                       "Keep the seed as a fill with a dark foreground; use step 11 for text and links on light surfaces"
                       + ("; the seed still works as a boundary or icon (>= 3:1)." if rw >= 3.0 else
                          "; the seed cannot be a boundary, icon or text on white (< 3:1)."))}


def dtcg(name, ramps):
    def grp(r):
        return {name: {str(s["step"]): {"$value": s["hex"], "$description": s["role"]} for s in r}}
    doc = {"color": {"$type": "color", "primitive": grp(ramps.get("light") or ramps["dark"])}}
    if "light" in ramps and "dark" in ramps:
        doc["$extensions"] = {"design-skills": {"modes": {"dark": {"color": {"primitive": grp(ramps["dark"])}}}}}
    return doc


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("seed")
    ap.add_argument("--name", default="accent")
    ap.add_argument("--mode", default="both", choices=["light", "dark", "both"])
    ap.add_argument("--text-target", type=float, default=7.0,
                    help="contrast step 12 must reach against step 2 (default 7; outdoor or sunlight: 12)")
    ap.add_argument("--css", action="store_true", help="include CSS custom properties in the JSON as 'css'")
    ap.add_argument("--json-tokens", action="store_true", help="print only a DTCG token document on stdout")
    a = ap.parse_args()
    if cm.parse_color(a.seed) is None:
        print(json.dumps({"error": f"seed colour '{a.seed}' not understood"}))
        print(f"Seed colour '{a.seed}' not understood.", file=sys.stderr)
        sys.exit(2)
    clusters = json.loads((DATA / "default-clusters.json").read_text(encoding="utf-8"))["clusters"]
    modes = ["light", "dark"] if a.mode == "both" else [a.mode]
    built = {m: build(a.seed, m, a.text_target) for m in modes}
    ramps = {m: r for m, (r, _meta) in built.items()}
    meta = {m: mt for m, (_r, mt) in built.items()}
    light = ramps.get("light") or build(a.seed, "light", a.text_target)[0]
    warns = [w for m in modes for w in cluster_warnings(ramps[m], m, clusters)]
    res = {"name": a.name, "ramps": ramps, "placement": meta, "cluster_warnings": warns,
           "seed_report": seed_report(a.seed, light)}
    if a.css:
        res["css"] = "\n".join(
            ("" if m == "light" else "\n") + (":root" if m == "light" else '[data-theme="dark"]') + " {\n"
            + "\n".join(f"  --{a.name}-{s['step']}: {s['hex']};" for s in r) + "\n}" for m, r in ramps.items())
    print(json.dumps(dtcg(a.name, ramps) if a.json_tokens else res, indent=2))

    sr = res["seed_report"]
    parts = []
    for m in modes:
        mt, r = meta[m], {s["step"]: s for s in ramps[m]}
        parts.append(f"{m.capitalize()}: seed kept exactly at step {mt['seed_step']} ({mt['seed_role']})"
                     + ("" if mt["seed_step"] == 9 else f", step 9 generated as {r[9]['hex']}")
                     + f"; step 11 {r[11]['hex']} {r[11]['vs_step2']}:1 and step 12 {r[12]['hex']} {r[12]['vs_step2']}:1 on step 2"
                     + ("" if mt["step12_meets_text_target"] else f" (below the {a.text_target}:1 text target)")
                     + ("" if mt["monotonic"] else "; WARNING: lightness order breaks"))
    print(f"Built {' and '.join(modes)} 12-step ramps for {a.seed}. " + ". ".join(parts) + ". "
          f"Seed on white is {sr['on_white']}:1, so: {sr['advice']} Foreground on the seed fill: {sr['foreground_on_seed_fill']}."
          + (" Cluster warnings: " + "; ".join(w["note"] for w in warns) + "." if warns else ""), file=sys.stderr)


if __name__ == "__main__":
    main()
