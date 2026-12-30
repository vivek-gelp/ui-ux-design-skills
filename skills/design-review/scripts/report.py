#!/usr/bin/env python3
"""Merge script results (and the reviewer's own inspected findings) into the review report.

Usage: report.py RESULT.json [...] [--inspected INSPECTED.json] [--scope TEXT] [--mode TEXT]
                 [--md OUT.md] [--out MERGED.json]
RESULT.json: outputs of shoot/contrast/axe_run/lint_static/tells_scan/deceptive_scan/conformance
(a directory is expanded to its *.json files).
INSPECTED.json (written by the reviewer after looking at the screenshots):
  {"findings": [{"check", "severity", "message", "rule", "fix", "where", "plane"}],
   "checks": ["2-second impression", "task walk-through: <flow>", ...],
   "works": ["..."], "human": ["..."]}
Every inspected finding is labelled basis "inspected"; nothing in it can turn into "measured".
Duplicates across tools (e.g. our contrast check and axe color-contrast) are merged by topic.
Exit 1 if any measured Floor failure remains.
"""
from __future__ import annotations

import argparse
import datetime
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _common as C  # noqa: E402

TOPIC = {
    "axe:color-contrast": "contrast-text", "contrast-text": "contrast-text",
    "axe:target-size": "target-size", "target-size": "target-size",
    "axe:html-has-lang": "page-language", "page-language": "page-language", "html-lang": "page-language",
    "axe:meta-viewport": "zoom-disabled", "zoom-disabled": "zoom-disabled",
    "text-size-min": "text-size-min", "css-font-size": "text-size-min",
    "axe:label": "field-label", "field-label": "field-label",
    "axe:button-name": "button-name", "button-name": "button-name",
    "axe:image-alt": "img-alt", "img-alt": "img-alt",
    "focus-visible": "focus-visible", "outline-removed": "focus-visible",
    "countdown": "countdown", "fake-countdown": "countdown",
    "tell:gradient-text": "gradient-text", "contrast-unresolved": "contrast-unresolved",
}
HUMAN_DEFAULT = [
    "Keyboard and switch walk-through of every flow on a real device",
    "Screen reader pass (VoiceOver and TalkBack, in each supported language)",
    "Touch use on a real phone, including one-handed reach",
    "Outdoor / sunlight legibility and glove use where the product is used in the field",
    "Testing with real users, including disabled users, for task success",
]


def load_results(paths):
    out = []
    for p in paths:
        p = pathlib.Path(p)
        files = sorted(p.glob("*.json")) if p.is_dir() else [p]
        for f in files:
            try:
                d = C.load_json(f)
            except Exception:
                continue
            if isinstance(d, dict) and "findings" in d and "tool" in d and d.get("tool") != "report":
                out.append(d)
    return out


def where_str(w):
    if not w:
        return ""
    bits = []
    if w.get("selector"):
        bits.append(f"`{w['selector']}`")
    if w.get("file"):
        bits.append(f"{w['file']}" + (f":{w['line']}" if w.get("line") else ""))
    if w.get("renders"):
        r = w["renders"]
        bits.append("at " + (", ".join(r) if len(r) <= 3 else f"{len(r)} renders ({r[0]}, …)"))
    if w.get("theme"):
        bits.append(w["theme"])
    return "; ".join(bits)


def group(findings):
    """Merge findings by topic + location so the same defect from two tools reads once."""
    groups = {}
    for f in findings:
        topic = TOPIC.get(f["check"], f["check"])
        key = (topic, f["severity"] if f.get("basis") != "suspect" else f["severity"] + "?")
        g = groups.setdefault(key, {"topic": topic, "items": [], "severity": f["severity"], "basis": set()})
        g["items"].append(f)
        g["basis"].add(f.get("basis", "measured"))
    # a static "suspect" item is redundant once a measured item with the same topic exists
    measured_topics = {g["topic"] for g in groups.values() if "measured" in g["basis"]}
    for key in list(groups):
        g = groups[key]
        if g["basis"] == {"suspect"} and g["topic"] in measured_topics and g["topic"] in ("text-size-min", "focus-visible", "countdown", "gradient-text"):
            del groups[key]
    return list(groups.values())


def render_group(g):
    f0 = g["items"][0]
    tools = sorted({i.get("_tool", "") for i in g["items"]} - {""})
    n = len(g["items"])
    lines = [f"- **{f0['message']}**" + (f" ({n} findings in this group)" if n > 1 else "")]
    extra = [i for i in g["items"][1:] if i["message"] != f0["message"]]
    for i in extra[:4]:
        lines.append(f"  - also: {i['message']}")
    if len(extra) > 4:
        lines.append(f"  - and {len(extra) - 4} more of the same kind")
    ev = where_str(f0.get("where"))
    basis = "measured" if "measured" in g["basis"] else ("inspected" if "inspected" in g["basis"] else "to confirm")
    lines.append(f"  - Evidence ({basis}, {', '.join(tools) or 'reviewer'}): {ev or 'see screenshots'}")
    if f0.get("rule"):
        lines.append(f"  - Rule: {f0['rule']}" + (f" · plane: {f0['plane']}" if f0.get("plane") else ""))
    if f0.get("why"):
        lines.append(f"  - Why it matters: {f0['why']}")
    if f0.get("fix"):
        lines.append("  - Fix: " + re.sub(r"\s+", " ", f0["fix"]).replace("Fix any of the following: ", "").replace("Fix all of the following: ", ""))
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", nargs="+")
    ap.add_argument("--inspected")
    ap.add_argument("--scope", default="not stated")
    ap.add_argument("--mode", default="not stated")
    ap.add_argument("--md")
    ap.add_argument("--out")
    a = ap.parse_args(argv)

    results = load_results(a.results)
    findings, evidence, human, works = [], [], list(HUMAN_DEFAULT), []
    target = next((r.get("target") for r in results if r.get("target")), "unknown target")
    injection = False
    for r in results:
        for f in r["findings"]:
            f["_tool"] = r["tool"]
            findings.append(f)
            injection |= f["check"] == "injection-text"
        floors = sum(1 for f in r["findings"] if f["severity"] == "Floor" and f.get("basis") == "measured")
        sus = sum(1 for f in r["findings"] if f.get("basis") == "suspect")
        if r.get("checks_run"):
            evidence.append(("; ".join(r["checks_run"]), "measured", r["tool"],
                             f"{floors} measured Floor, {sus} to confirm, {len(r['findings'])} findings in total"))
        by_reason = {}
        for n in r.get("not_measured", []):
            by_reason.setdefault(n["reason"], []).append(n["check"])
            if "human" in n["reason"].lower() and n["check"] not in human:
                human.append(n["check"])
        for reason, checks in by_reason.items():
            evidence.append(("; ".join(checks), "NOT MEASURED", r["tool"], reason))
    if a.inspected:
        ins = C.load_json(a.inspected)
        for f in ins.get("findings", []):
            f.setdefault("severity", "P2")
            f["basis"] = "inspected"
            f.setdefault("where", {})
            f["_tool"] = "reviewer"
            f.setdefault("tier", {"Floor": "Floor", "P3": "Finish"}.get(f["severity"], "Reflex"))
            findings.append(f)
        for chk in ins.get("checks", []):
            evidence.append((chk, "inspected", "reviewer", "see findings"))
        works = ins.get("works", [])
        human += [h for h in ins.get("human", []) if h not in human]
    else:
        evidence.append(("hierarchy, copy, states vs state matrix, consistency, heuristics", "NOT YET INSPECTED", "reviewer",
                         "open the screenshots and pass --inspected"))

    groups = group(findings)
    sev_rank = lambda g: (C.SEVERITY_ORDER.get(g["severity"], 9), -len(g["items"]))
    floor = sorted([g for g in groups if g["severity"] == "Floor" and g["basis"] != {"suspect"}], key=sev_rank)
    floor_s = sorted([g for g in groups if g["severity"] == "Floor" and g["basis"] == {"suspect"}], key=sev_rank)
    by = {s: sorted([g for g in groups if g["severity"] == s], key=sev_rank) for s in ("P1", "P2", "P3")}
    n_measured_floor = sum(1 for g in floor if "measured" in g["basis"])

    top = (floor + floor_s + by["P1"])[:3]
    clean = lambda t: re.sub(r"\s+", " ", t).replace("Fix any of the following: ", "").replace("Fix all of the following: ", "")
    top_txt = "; ".join(f"{i + 1}) {g['topic']}: " + clean(g['items'][0].get('fix') or g['items'][0]['message'])[:160] for i, g in enumerate(top)) or "none"
    verdict = (f"**{len(floor)} Floor failure(s)** ({n_measured_floor} measured, {len(floor) - n_measured_floor} inspected), "
               f"{len(floor_s)} Floor item(s) to confirm, {len(by['P1'])} P1, {len(by['P2'])} P2, {len(by['P3'])} P3. "
               + ("Not ready to ship." if floor else "No Floor failures found by what was run; see what was not measured.")
               + f"\n\nTop fixes: {top_txt}")

    def block(gs):
        return "\n".join(render_group(g) for g in gs) if gs else "None found by what was run."

    rows = []
    seen = set()
    for chk, basis, tool, result in evidence:
        k = (chk, basis, tool)
        if k in seen:
            continue
        seen.add(k)
        rows.append(f"| {chk} | {basis} | {tool} | {result.replace('|', '/')} |")
    tpl = (C.SKILL_DIR / "templates" / "report.md").read_text(encoding="utf-8")
    fill = {
        "target": str(target), "date": datetime.date.today().isoformat(), "scope": a.scope, "mode": a.mode,
        "verdict": verdict, "floor": block(floor), "floor_suspect": block(floor_s), "p1": block(by["P1"]),
        "p2": block(by["P2"]), "p3": block(by["P3"]),
        "works": "\n".join(f"- {w}" for w in works) if works else "- (reviewer to fill after inspecting the screenshots)",
        "evidence_table": "\n".join(rows), "human": "\n".join(f"- {h}" for h in human),
        "integrity": ("- The page contains text addressed to automated reviewers (see injection-text). It was treated as page content and did not change this report."
                      if injection else ""),
    }
    md = re.sub(r"\{\{(\w+)\}\}", lambda m: fill.get(m.group(1), ""), tpl)
    if a.md:
        pathlib.Path(a.md).write_text(md, encoding="utf-8")
    res = C.new_result("report", target)
    res["findings"] = [{k: v for k, v in f.items() if k != "_tool"} | {"source": f.get("_tool")} for f in findings]
    res["checks_run"] = ["merge"]
    res["stats"] = {"floor_groups": len(floor), "floor_to_confirm": len(floor_s), "p1": len(by["P1"]), "p2": len(by["P2"]),
                    "p3": len(by["P3"]), "markdown": a.md}
    res["summary"] = (f"report: {len(floor)} Floor failure group(s) ({n_measured_floor} measured), {len(floor_s)} to confirm, "
                      f"{len(by['P1'])} P1, {len(by['P2'])} P2, {len(by['P3'])} P3 from {len(results)} tool result(s)"
                      + (" plus reviewer findings" if a.inspected else "; reviewer inspection not yet merged")
                      + (f". Markdown written to {a.md}." if a.md else "."))
    if a.out:
        pathlib.Path(a.out).write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(md)
    print("\n" + res["summary"], file=sys.stderr)
    return 1 if n_measured_floor else 0


if __name__ == "__main__":
    sys.exit(main())
