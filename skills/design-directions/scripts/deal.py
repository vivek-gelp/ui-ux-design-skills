#!/usr/bin/env python3
"""Deal 2-3 direction seeds that are guaranteed to differ (constrained randomness).

Each seed is one value on each of the 8 axes in data/axes.json plus concrete starting
colours, radius and control height. Guarantees for every pair of seeds:
  - differ on at least 4 of 8 axes,
  - type_genre differs,
  - layout archetype differs (so every option renders a different skeleton),
  - accent hues at least 60 degrees apart (or one seed is monochrome + status).
At least one seed takes its accent from the subject's own colour world (--subject-colours).
Seeds that match a banned default cluster (data/default-clusters.json) or a rejected
direction in the DESIGN.md ledger (6+ equal axes) are redrawn. Clusters the user explicitly
allowed (DESIGN.md 'Allowed clusters') are not banned.

Randomness is seeded from --project and --counter: the same inputs give the same deal,
different projects give different deals. Increase --counter to re-deal.

Usage:
  python3 deal.py --project "Crop diary" --mode Operate --platform touch \
      --subject-colours "#5b7f3a,#c2a25a,#8a5a3c,#d9d2c1,#3d6f8f" \
      [--design-md DESIGN.md] [--scripts latin,tamil] [--posture transient] [--environment outdoor] \
      [--count 3] [--counter 0]
  python3 deal.py --selftest 1000

--environment outdoor keeps surfaces light or mid (L >= 0.88), raises body text to 7:1 and the accent to
4.5:1 against the surface; mixed keeps every surface but raises the same targets. Every accent is solved
for lightness so its label reaches 4.5:1 and the accent reaches the surface target.

Prints JSON on stdout and a one-paragraph summary on stderr. Exit 1 if a valid deal cannot be made or the self-test fails.
"""
import argparse
import hashlib
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import colour_math as cm  # noqa: E402

DATA = HERE.parent / "data"
AXES = ["surface", "neutral", "accent_hue", "accent_strategy", "type_genre", "shape", "layout", "density"]
INDIC = {"devanagari", "tamil", "telugu", "kannada", "malayalam", "bengali", "gujarati", "gurmukhi", "odia"}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def parse_design_md(path):
    """Return (ledger: list of axis dicts, allowed: set of cluster ids, warnings)."""
    ledger, allowed, warns = [], set(), []
    if not path:
        return ledger, allowed, warns
    p = Path(path)
    if not p.exists():
        warns.append(f"DESIGN.md not found at {path}; no ledger or allowed clusters used")
        return ledger, allowed, warns
    text = p.read_text(encoding="utf-8")
    sec = re.search(r"^##\s+Rejected directions\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if sec:
        for m in re.finditer(r"^\s*-\s*axes:\s*(.+)$", sec.group(1), re.M):
            entry = {}
            for part in m.group(1).split(";"):
                if "=" in part:
                    k, v = (x.strip() for x in part.split("=", 1))
                    if k in AXES:
                        entry[k] = v
                    else:
                        warns.append(f"ledger: unknown axis '{k}' ignored")
            if entry:
                ledger.append(entry)
    sec = re.search(r"^##\s+Allowed clusters\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if sec:
        for m in re.finditer(r"^\s*-\s*([a-z0-9-]+)\s*:", sec.group(1), re.M):
            allowed.add(m.group(1))
    return ledger, allowed, warns


def band_of(h, bands):
    for name, (lo, hi) in bands.items():
        if lo <= h % 360 < hi:
            return name
    return "crimson-rose"


def sig_match(sig, lch):
    if lch is None:
        return False
    L, C, H = lch
    if "L_max" in sig and not L <= sig["L_max"]:
        return False
    if "L_range" in sig and not sig["L_range"][0] <= L <= sig["L_range"][1]:
        return False
    if "C_min" in sig and not C >= sig["C_min"]:
        return False
    if "C_range" in sig and not sig["C_range"][0] <= C <= sig["C_range"][1]:
        return False
    if "H_range" in sig and not cm.hue_in_range(H, sig["H_range"]):
        return False
    return True


def cluster_hits(seed, conc, clusters, allowed):
    hits = []
    for cl in clusters:
        if cl["id"] in allowed:
            continue
        sig = cl.get("signature", {})
        colour_keys = [k for k in ("surface", "accent") if k in sig]
        if colour_keys and all(k in ("surface", "accent") for k in sig) :
            ok = all(sig_match(sig[k], conc.get(f"{k}_oklch")) for k in colour_keys)
            if ok:
                hits.append(cl["id"])
                continue
        sm = cl.get("seed_match")
        if not sm:
            continue
        ok = True
        for k, v in sm.items():
            if k in ("surface", "neutral", "accent_strategy"):
                ok &= seed[k] in v
            elif k == "accent_H_range":
                ok &= conc.get("accent_oklch") is not None and cm.hue_in_range(conc["accent_oklch"][2], v)
            elif k == "second_H_range":
                ok &= conc.get("second_oklch") is not None and cm.hue_in_range(conc["second_oklch"][2], v)
            elif k == "accent_C_min":
                ok &= conc.get("accent_oklch") is not None and conc["accent_oklch"][1] >= v
            elif k == "surface_C_min":
                ok &= conc["surface_oklch"][1] >= v
            elif k == "surface_H_range":
                ok &= cm.hue_in_range(conc["surface_oklch"][2], v)
        if ok:
            hits.append(cl["id"])
    return hits


SUBJECT_HUE_TOL = 12.0  # degrees: an accent counts as "from the subject" only within this of a subject hue
ENVIRONMENTS = {
    # surfaces allowed, mid-surface minimum L, body-text target, accent-vs-surface target
    "indoor": {"surfaces": ["light", "mid", "dark"], "mid_L_min": None, "text": 4.5, "accent_vs_surface": 3.0},
    "mixed": {"surfaces": ["light", "mid", "dark"], "mid_L_min": None, "text": 7.0, "accent_vs_surface": 4.5},
    "outdoor": {"surfaces": ["light", "mid"], "mid_L_min": 0.88, "text": 7.0, "accent_vs_surface": 4.5},
}
ON_ACCENT_TARGET = 4.5   # label on the accent fill (WCAG 2.2 AA body text)
ACCENT_L_RANGE = (0.25, 0.9)
ACCENT_C_MIN = 0.08


def solve_L(C, H, constraints, accent_lighter):
    """Find an OKLCH lightness for (C, H) that meets every (other_rgb, target) WCAG constraint.

    accent_lighter=True: the accent sits above its counterparts in lightness (dark surfaces), so
    contrast rises with L and we want the LOWEST passing L (keeps chroma). accent_lighter=False:
    the accent sits below (light surfaces), contrast falls with L and we want the HIGHEST passing L.
    Returns None when no L in ACCENT_L_RANGE satisfies all constraints.
    """
    def ok(L):
        hexv, _c = cm.oklch_to_hex_gamut(L, C, H)
        rgb = cm.parse_color(hexv)
        return all(cm.wcag_ratio(rgb, o) >= t for o, t in constraints)

    lo, hi = ACCENT_L_RANGE
    if accent_lighter:
        if not ok(hi):
            return None
        for _ in range(40):
            mid = (lo + hi) / 2
            if ok(mid):
                hi = mid
            else:
                lo = mid
        return hi
    if not ok(lo):
        return None
    for _ in range(40):
        mid = (lo + hi) / 2
        if ok(mid):
            lo = mid
        else:
            hi = mid
    return lo


# kept for callers of the old name
def solve_L_for_contrast(C, H, other_rgb, target, lighter):
    return solve_L(C, H, [(other_rgb, target)], accent_lighter=not lighter)


def concretise(seed, rng, ax, platform, allowed, subject_hue=None, env="indoor", second_pool=None):
    a = ax["axes"]
    envd = ENVIRONMENTS[env]
    lo_L, hi_L = a["surface"]["L"][seed["surface"]]
    if seed["surface"] == "mid" and envd["mid_L_min"]:
        lo_L = max(lo_L, envd["mid_L_min"])
    sL = rng.uniform(lo_L, max(lo_L, hi_L))
    nH = rng.uniform(*a["neutral"]["H"][seed["neutral"]])
    nC = rng.uniform(*a["neutral"]["C"][seed["neutral"]])
    if seed["surface"] == "light" and seed["neutral"] == "warm" and "cream-parchment" not in allowed:
        nC = min(nC, a["neutral"]["C_cap_light_warm"])
    surface_hex, nC = cm.oklch_to_hex_gamut(sL, nC, nH)
    surf_rgb = cm.parse_color(surface_hex)
    dark = seed["surface"] == "dark"
    text_L = 0.93 if dark else 0.22
    if envd["text"] >= 7.0:
        text_L = 0.96 if dark else 0.18
    text_hex, _ = cm.oklch_to_hex_gamut(text_L, min(nC, 0.02), nH)
    out = {"surface": surface_hex, "surface_oklch": [round(sL, 3), round(nC, 4), round(nH, 1)],
           "text": text_hex, "environment": env}
    white, near_black = cm.parse_color("#ffffff"), cm.parse_color("#141414")
    if seed["accent_hue"] == "none":
        out.update({"accent": None, "accent_oklch": None, "on_accent": None})
        acc_H = None
    else:
        lo, hi = a["accent_hue"]["bands"][seed["accent_hue"]]
        acc_H = subject_hue if subject_hue is not None else rng.uniform(lo + 4, hi - 4)
        acc_C = rng.uniform(0.12, 0.17)
        need_s = envd["accent_vs_surface"]
        if dark:
            on, on_rgb = "#141414", near_black
            cons = [(near_black, ON_ACCENT_TARGET), (surf_rgb, need_s)]
        else:
            on, on_rgb = "#ffffff", white
            cons = [(white, ON_ACCENT_TARGET), (surf_rgb, need_s)]
        acc_hex = None
        for c_try in (acc_C, 0.12, 0.10, ACCENT_C_MIN + 0.005):
            L = solve_L(c_try, acc_H, cons, accent_lighter=dark)
            if L is None:
                continue
            hx, _c = cm.oklch_to_hex_gamut(L, c_try, acc_H)
            aL, aC, aH = cm.srgb_to_oklch(*cm.parse_color(hx)[:3])
            if aC >= ACCENT_C_MIN:  # gamut mapping can strip chroma; an accent must stay chromatic
                acc_hex = hx
                break
        if acc_hex is None:
            return None  # no lightness passes for this hue/surface; caller redraws
        out.update({"accent": acc_hex, "accent_oklch": [round(aL, 3), round(aC, 4), round(aH % 360, 1)],
                    "on_accent": on,
                    "on_accent_ratio": round(cm.wcag_ratio(on_rgb, cm.parse_color(acc_hex)), 2),
                    "accent_vs_surface_ratio": round(cm.wcag_ratio(cm.parse_color(acc_hex), surf_rgb), 2),
                    "accent_vs_surface_required": need_s})
    if seed["accent_strategy"] == "two-hue" and acc_H is not None:
        cands = [(src, h) for src, h in (second_pool or []) if cm.hue_diff(h, acc_H) >= 30]
        second_note = None
        if cands:
            src2, h2 = rng.choice(cands)
        else:
            src2, h2 = None, (acc_H + rng.choice([1, -1]) * rng.uniform(90, 160)) % 360
            if second_pool:
                second_note = ("every other subject colour is within 30 degrees of the accent hue, "
                               "so the second hue was generated; replace it with a subject colour if one fits")
        if second_note:
            out["second_note"] = second_note
        # supporting hue: emphasis/data, must reach 3:1 against the surface (non-text UI, WCAG 1.4.11)
        L2 = solve_L(0.12, h2, [(surf_rgb, 3.0)], accent_lighter=dark)
        if L2 is None:
            L2 = 0.72 if dark else 0.5
        h2hex, c2 = cm.oklch_to_hex_gamut(L2, 0.12, h2)
        sL2, sC2, sH2 = cm.srgb_to_oklch(*cm.parse_color(h2hex)[:3])
        out.update({"second": h2hex, "second_oklch": [round(sL2, 3), round(sC2, 4), round(sH2 % 360, 1)],
                    "second_from_subject": src2})
    rr = a["shape"]["radius_px"][seed["shape"]]
    out["radius_px"] = rr[0] if rr[0] == rr[1] else rng.randint(rr[0], rr[1])
    out["control_height_px"] = a["density"]["control_height_px"][platform][seed["density"]]
    out["text_on_surface_ratio"] = round(cm.wcag_ratio(cm.parse_color(text_hex), surf_rgb), 2)
    out["text_on_surface_required"] = envd["text"]
    return out


def axis_diff(a, b):
    return sum(1 for k in AXES if a[k] != b[k])


def accent_gap_ok(ca, cb, gap):
    if ca["accent_oklch"] is None or cb["accent_oklch"] is None:
        return True
    return cm.hue_diff(ca["accent_oklch"][2], cb["accent_oklch"][2]) >= gap


def deal(project, counter=0, mode="Operate", platform="touch", posture="", subject=None,
         scripts=None, design_md=None, count=3, max_tries=4000, environment="indoor"):
    ax, clusters_doc = load("axes.json"), load("default-clusters.json")
    clusters = clusters_doc["clusters"]
    a = ax["axes"]
    ledger, allowed, warns = parse_design_md(design_md)
    scripts = {s.strip().lower() for s in (scripts or []) if s.strip()}
    rng = random.Random(int(hashlib.sha256(f"{project}|{counter}".encode()).hexdigest()[:16], 16))
    mode = mode if mode in a["layout"]["values_by_mode"] else "Operate"
    layouts = a["layout"]["values_by_mode"][mode]
    genres = list(a["type_genre"]["values"])
    if scripts & INDIC:
        genres = [g for g in genres if a["type_genre"]["indic_ok"][g]]
    densities = list(a["density"]["values"])
    if posture == "transient":
        densities = [d for d in densities if d != "compact"]
    bands = a["accent_hue"]["bands"]
    environment = environment if environment in ENVIRONMENTS else "indoor"
    surfaces = ENVIRONMENTS[environment]["surfaces"]
    if environment == "mixed":
        warns.append("environment mixed: dark seeds need a light theme for daylight use; text targets 7:1")

    subj_hues = []
    for s in subject or []:
        c = cm.parse_color(s)
        if c is None:
            warns.append(f"subject colour '{s}' not understood; ignored")
            continue
        L, C, H = cm.srgb_to_oklch(*c[:3])
        if C >= 0.03:
            subj_hues.append((s, H))
    if not subject:
        warns.append("no --subject-colours given: gate D1 (subject grounding) is not satisfied; no seed is drawn from the subject's colour world")
    elif not subj_hues:
        warns.append("subject colours are all near-neutral; they inform neutrals only, no accent drawn from them")

    rejected = {"banned_cluster": 0, "ledger": 0, "pair_constraint": 0, "no_passing_lightness": 0}

    def draw(subject_hue=None, subject_src=None):
        """Return a candidate seed, or None if no accent lightness passes for it."""
        strategy = rng.choice(["single", "two-hue"]) if subject_hue is not None else rng.choice(a["accent_strategy"]["values"])
        if strategy == "mono-status":
            hue = "none"
        elif subject_hue is not None:
            hue = band_of(subject_hue, bands)
        else:
            hue = rng.choice([b for b in a["accent_hue"]["values"] if b != "none"])
        seed = {"surface": rng.choice(surfaces), "neutral": rng.choice(a["neutral"]["values"]),
                "accent_hue": hue, "accent_strategy": strategy, "type_genre": rng.choice(genres),
                "shape": rng.choice(a["shape"]["values"]), "layout": rng.choice(layouts),
                "density": rng.choice(densities)}
        others = [(src, h) for src, h in subj_hues if src != subject_src]
        conc = concretise(seed, rng, ax, platform, allowed, subject_hue, environment,
                          others if len(subj_hues) >= 2 else None)
        if conc is None:
            return None
        if subject_src is not None and (conc["accent_oklch"] is None or
                                        cm.hue_diff(conc["accent_oklch"][2], subject_hue) > SUBJECT_HUE_TOL):
            subject_src = None  # the realised accent drifted away from the subject hue; do not claim it
        return {"axes": seed, "start": conc, "from_subject": subject_src}

    for attempt in range(max_tries):
        seeds = []
        pool = subj_hues[:]
        rng.shuffle(pool)
        ok_all = True
        for i in range(count):
            placed = False
            for _ in range(200):
                if i == 0 and pool and not any(x["from_subject"] for x in seeds):
                    src, h = pool[0] if len(pool) == 1 else rng.choice(pool)
                    cand = draw(h, src)
                    if cand is not None and not cand["from_subject"]:
                        rejected["no_passing_lightness"] += 1
                        continue
                elif pool and rng.random() < 0.35:
                    src, h = rng.choice(pool)
                    cand = draw(h, src)
                else:
                    cand = draw()
                if cand is None:
                    rejected["no_passing_lightness"] += 1
                    continue
                hits = cluster_hits(cand["axes"], cand["start"], clusters, allowed)
                if hits:
                    rejected["banned_cluster"] += 1
                    continue
                if any(sum(1 for k in AXES if e.get(k) == cand["axes"][k]) >= ax["ledger_match_axes"] for e in ledger):
                    rejected["ledger"] += 1
                    continue
                good = all(axis_diff(cand["axes"], s["axes"]) >= ax["min_axes_different"]
                           and cand["axes"]["type_genre"] != s["axes"]["type_genre"]
                           and (cand["axes"]["layout"] != s["axes"]["layout"] or len(layouts) < count)
                           and accent_gap_ok(cand["start"], s["start"], ax["min_accent_hue_gap_deg"])
                           for s in seeds)
                if not good:
                    rejected["pair_constraint"] += 1
                    continue
                seeds.append(cand)
                placed = True
                break
            if not placed:
                ok_all = False
                break
        if ok_all:
            break
    else:
        return {"ok": False, "error": "could not deal seeds satisfying the constraints", "warnings": warns,
                "rejected": rejected}

    letters = "ABCDE"
    for i, s in enumerate(seeds):
        s["letter"] = letters[i]
        s["genre_examples"] = a["type_genre"]["examples"][s["axes"]["type_genre"]]
        s["to_fill"] = ["two-word name", "4-6 named colours with roles (adjust the start colours to the subject)",
                        "type roles (heading, body, numeric)", "one-line rationale tied to the subject",
                        "signature element placement"]
    pairs = []
    for i in range(len(seeds)):
        for j in range(i + 1, len(seeds)):
            si, sj = seeds[i], seeds[j]
            gap = None
            if si["start"]["accent_oklch"] and sj["start"]["accent_oklch"]:
                gap = round(cm.hue_diff(si["start"]["accent_oklch"][2], sj["start"]["accent_oklch"][2]), 1)
            pairs.append({"pair": si["letter"] + sj["letter"], "axes_different": axis_diff(si["axes"], sj["axes"]),
                          "accent_hue_gap_deg": gap})
    if pool and not any(x["from_subject"] for x in seeds):
        warns.append("no seed's realised accent stayed within tolerance of a subject hue")
    return {"ok": True, "project": project, "counter": counter, "mode": mode, "platform": platform,
            "environment": environment, "posture": posture or None,
            "scripts": sorted(scripts), "allowed_clusters": sorted(allowed), "ledger_entries": len(ledger),
            "seeds": seeds, "pairs": pairs, "rejected_draws": rejected, "warnings": warns}


def check_colours(seed, subj_hues, env):
    """Concrete-colour assertions for one dealt seed. Returns a list of failure strings."""
    f = []
    st = seed["start"]
    envd = ENVIRONMENTS[env]
    surf = cm.parse_color(st["surface"])
    if env == "outdoor" and seed["axes"]["surface"] == "dark":
        f.append("dark surface dealt for outdoor use")
    if cm.wcag_ratio(cm.parse_color(st["text"]), surf) < envd["text"]:
        f.append(f"text {st['text_on_surface_ratio']}:1 below {envd['text']}")
    if st["accent"] is not None:
        aL, aC, aH = cm.srgb_to_oklch(*cm.parse_color(st["accent"])[:3])
        if not ACCENT_L_RANGE[0] - 0.005 <= aL <= ACCENT_L_RANGE[1] + 0.005:
            f.append(f"accent {st['accent']} L {aL:.3f} outside {ACCENT_L_RANGE}")
        if aC < ACCENT_C_MIN - 0.002:
            f.append(f"accent {st['accent']} chroma {aC:.3f} < {ACCENT_C_MIN}")
        if st["accent"].lower() in ("#000000", "#ffffff"):
            f.append(f"accent collapsed to {st['accent']}")
        acc = cm.parse_color(st["accent"])
        if cm.wcag_ratio(acc, surf) < envd["accent_vs_surface"]:
            f.append(f"accent {st['accent']} {cm.wcag_ratio(acc, surf):.2f}:1 on surface (< {envd['accent_vs_surface']})")
        if cm.wcag_ratio(cm.parse_color(st["on_accent"]), acc) < ON_ACCENT_TARGET:
            f.append(f"label on accent {st['on_accent_ratio']}:1 (< {ON_ACCENT_TARGET})")
    if seed["axes"]["accent_strategy"] == "two-hue" and st["accent"] is not None and len(subj_hues) >= 2:
        usable = [sc for sc, h in subj_hues if sc != seed["from_subject"]
                  and cm.hue_diff(h, st["accent_oklch"][2]) >= 30]
        if usable and not st.get("second_from_subject"):
            f.append("two-hue second colour generated although a subject colour was available")
    if seed["from_subject"]:
        h = dict(subj_hues).get(seed["from_subject"])
        if st["accent"] is None or h is None or cm.hue_diff(st["accent_oklch"][2], h) > SUBJECT_HUE_TOL:
            f.append(f"from_subject={seed['from_subject']} but accent hue is not within {SUBJECT_HUE_TOL} deg of it")
    return f


def selftest(n):
    ax, cl = load("axes.json"), load("default-clusters.json")
    rng = random.Random(7)
    failures = []
    modes = list(ax["axes"]["layout"]["values_by_mode"])
    accents = []
    for k in range(n):
        subj = [cm.to_hex(rng.random(), rng.random(), rng.random()) for _ in range(rng.randint(0, 5))]
        env = rng.choice(list(ENVIRONMENTS))
        res = deal(f"proj-{k}", 0, rng.choice(modes), rng.choice(["touch", "pointer"]),
                   rng.choice(["", "transient"]), subj, rng.choice([[], ["latin", "tamil"]]), None, rng.choice([2, 3]),
                   environment=env)
        if not res["ok"]:
            failures.append(f"proj-{k}: {res['error']}")
            continue
        seeds = res["seeds"]
        subj_hues = []
        for sc in subj:
            L, C, H = cm.srgb_to_oklch(*cm.parse_color(sc)[:3])
            if C >= 0.03:
                subj_hues.append((sc, H))
        for i in range(len(seeds)):
            if cluster_hits(seeds[i]["axes"], seeds[i]["start"], cl["clusters"], set()):
                failures.append(f"proj-{k}: banned cluster in seed {seeds[i]['letter']}")
            for msg in check_colours(seeds[i], subj_hues, env):
                failures.append(f"proj-{k} seed {seeds[i]['letter']} ({env}): {msg}")
            if seeds[i]["start"]["accent"]:
                accents.append(seeds[i]["start"]["accent"])
            for j in range(i + 1, len(seeds)):
                a, b = seeds[i], seeds[j]
                if axis_diff(a["axes"], b["axes"]) < 4 or a["axes"]["type_genre"] == b["axes"]["type_genre"] \
                        or not accent_gap_ok(a["start"], b["start"], 60) \
                        or (a["axes"]["layout"] == b["axes"]["layout"]
                            and len(ax["axes"]["layout"]["values_by_mode"][res["mode"]]) >= len(seeds)):
                    failures.append(f"proj-{k}: pair {a['letter']}{b['letter']} too similar")
        if subj_hues and not any(s["from_subject"] for s in seeds):
            failures.append(f"proj-{k}: no seed drawn from subject colours")
    again = deal("repeat-check", 0, "Operate", "touch", "", ["#5b7f3a"], [], None, 3)
    again2 = deal("repeat-check", 0, "Operate", "touch", "", ["#5b7f3a"], [], None, 3)
    if json.dumps(again, sort_keys=True) != json.dumps(again2, sort_keys=True):
        failures.append("same inputs gave different deals")
    distinct = len(set(accents))
    if accents and distinct < 0.5 * len(accents):
        failures.append(f"accents not varied: {distinct} distinct of {len(accents)}")
    return {"selftest_deals": n, "accents_checked": len(accents), "distinct_accents": distinct,
            "failures": failures[:20], "failure_count": len(failures)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default="")
    ap.add_argument("--counter", type=int, default=0)
    ap.add_argument("--mode", default="Operate", choices=["Operate", "Persuade", "Read", "Experience"])
    ap.add_argument("--platform", default="touch", choices=["touch", "pointer"])
    ap.add_argument("--posture", default="", choices=["", "sovereign", "transient", "daemonic"],
                    help="transient (brief, occasional use) drops compact density")
    ap.add_argument("--environment", default="indoor", choices=list(ENVIRONMENTS),
                    help="outdoor: light/mid high-L surfaces only, text >= 7:1, accent >= 4.5:1 on surface; "
                         "mixed: any surface, same raised targets, dark seeds need a light theme")
    ap.add_argument("--subject-colours", default="", help="comma-separated CSS colours from the subject's world")
    ap.add_argument("--scripts", default="latin", help="comma-separated scripts the product must render")
    ap.add_argument("--design-md", default="", help="DESIGN.md with ledger and allowed clusters")
    ap.add_argument("--count", type=int, default=3, choices=[2, 3])
    ap.add_argument("--selftest", type=int, default=0)
    a = ap.parse_args()

    if a.selftest:
        res = selftest(a.selftest)
        print(json.dumps(res, indent=2))
        print(f"Self-test: {res['selftest_deals']} deals, {res['accents_checked']} accents "
              f"({res['distinct_accents']} distinct), {res['failure_count']} failures. "
              + ("All deals kept pairwise separation, avoided banned clusters, met accent lightness, chroma and "
                 "contrast targets, and only claimed subject colours they used." if not res["failure_count"] else "FAILED."),
              file=sys.stderr)
        sys.exit(1 if res["failure_count"] else 0)
    if not a.project:
        ap.error("--project is required")
    subj = [s.strip() for s in a.subject_colours.split(",") if s.strip()]
    res = deal(a.project, a.counter, a.mode, a.platform, a.posture, subj,
               a.scripts.split(","), a.design_md or None, a.count, environment=a.environment)
    print(json.dumps(res, indent=2))
    if not res["ok"]:
        print(f"Deal failed: {res['error']}. Try another --counter, allow fewer constraints, or check the ledger.",
              file=sys.stderr)
        sys.exit(1)
    desc = "; ".join(f"{s['letter']}: {s['axes']['surface']} {s['axes']['neutral']} surface, accent {s['start']['accent']}, "
                     f"{s['axes']['accent_hue']} {s['axes']['accent_strategy']} accent, {s['axes']['type_genre']}, "
                     f"{s['axes']['shape']}, {s['axes']['layout']}, {s['axes']['density']}"
                     + (" (accent from subject)" if s["from_subject"] else "") for s in res["seeds"])
    print(f"Dealt {len(res['seeds'])} direction seeds for '{a.project}' (counter {a.counter}, {a.environment}). {desc}. "
          f"Every pair differs on at least 4 axes including accent hue and type genre; "
          f"{sum(res['rejected_draws'].values())} draws were rejected (banned cluster, ledger or too similar). "
          + (" Warnings: " + " | ".join(res["warnings"]) if res["warnings"] else "")
          + " Next: adjust each seed to the subject, name it, plan it, and render all on the same key screen.",
          file=sys.stderr)


if __name__ == "__main__":
    main()
