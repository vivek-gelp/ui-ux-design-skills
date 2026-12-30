#!/usr/bin/env python3
"""Run axe-core (pinned) in a rendered page and map results to WCAG success criteria.

Usage: axe_run.py TARGET [--viewports phone,desktop] [--theme light] [--no-install] [--out FILE]

axe-core is used as a library, never vendored: the script looks for axe.min.js in $AXE_CORE_PATH,
~/.cache/design-review/node_modules, ./node_modules and the global npm root. If it is missing and
npm is available, it installs the pinned version into ~/.cache/design-review (skip with --no-install).
axe-core is MPL-2.0; automated rules find only part of accessibility problems (vendor estimate
about 57%, unverified), so a clean run is never reported as "accessible".

Mapping: violations tagged WCAG 2.x A/AA -> Floor (the project targets WCAG 2.2 AA);
best-practice violations -> P1 (critical/serious), P2 (moderate), P3 (minor);
"incomplete" results -> basis "suspect" (needs a human or model look).
"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _common as C  # noqa: E402

AXE_VERSION = "4.14.1"   # pinned; verified on npm 2026-12 (licence MPL-2.0)
CACHE = pathlib.Path(os.path.expanduser("~/.cache/design-review"))
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"]


def find_axe():
    cands = []
    if os.environ.get("AXE_CORE_PATH"):
        cands.append(pathlib.Path(os.environ["AXE_CORE_PATH"]))
    cands += [CACHE / "node_modules/axe-core/axe.min.js", pathlib.Path.cwd() / "node_modules/axe-core/axe.min.js"]
    if shutil.which("npm"):
        try:
            root = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True, timeout=20).stdout.strip()
            if root:
                cands.append(pathlib.Path(root) / "axe-core/axe.min.js")
        except Exception:
            pass
    for c in cands:
        if c.is_file():
            return c
    return None


def axe_version(path: pathlib.Path):
    pj = path.parent / "package.json"
    try:
        return json.loads(pj.read_text())["version"]
    except Exception:
        return "unknown"


def install_axe():
    if not shutil.which("npm"):
        return None, "npm not found"
    CACHE.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["npm", "install", "--prefix", str(CACHE), f"axe-core@{AXE_VERSION}",
                        "--no-audit", "--no-fund", "--silent"], capture_output=True, text=True, timeout=180)
    p = CACHE / "node_modules/axe-core/axe.min.js"
    if p.is_file():
        return p, None
    return None, (r.stderr or r.stdout or "npm install failed").strip().splitlines()[-1][:200]


def sc_from_tags(tags):
    out = []
    for t in tags:
        m = re.fullmatch(r"wcag(\d)(\d)(\d+)", t)
        if m:
            out.append(f"{m.group(1)}.{m.group(2)}.{m.group(3)}")
    return out


def level(tags):
    if any(t in tags for t in ("wcag2a", "wcag21a", "wcag22a")):
        return "A"
    if any(t in tags for t in ("wcag2aa", "wcag21aa", "wcag22aa")):
        return "AA"
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--viewports", default="phone,desktop")
    ap.add_argument("--theme", default="light")
    ap.add_argument("--no-install", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    res = C.new_result("axe", a.target)

    axe = find_axe()
    if not axe and not a.no_install:
        axe, err = install_axe()
        if not axe:
            C.not_measured(res, "axe-core rules", f"axe-core unavailable ({err}); our own measure.js subset still runs via shoot.py")
            return C.emit(res, a.out)
    if not axe:
        C.not_measured(res, "axe-core rules", "axe-core not installed and --no-install given")
        return C.emit(res, a.out)
    ver = axe_version(axe)
    res["stats"]["axe_version"] = ver
    if ver != AXE_VERSION:
        res["stats"]["axe_version_note"] = f"found {ver}, pinned {AXE_VERSION}; results may differ slightly"

    try:
        pw, browser = C.launch_browser()
    except C.BrowserUnavailable as exc:
        C.not_measured(res, "axe-core rules", str(exc))
        return C.emit(res, a.out)

    vps = {v["name"]: v for v in C.load_viewports()["core"]}
    seen = {}
    try:
        for name in [v.strip() for v in a.viewports.split(",") if v.strip()]:
            vp = vps.get(name)
            if not vp:
                continue
            ctx, page = C.open_page(browser, a.target, width=vp["width"], height=vp["height"], color_scheme=a.theme)
            try:
                page.add_script_tag(path=str(axe))
                out = page.evaluate("""async (tags) => {
                    const r = await axe.run(document, { runOnly: { type: 'tag', values: tags }, resultTypes: ['violations', 'incomplete'] });
                    const slim = (list) => list.map(v => ({ id: v.id, impact: v.impact, tags: v.tags, help: v.help, helpUrl: v.helpUrl,
                        nodes: v.nodes.slice(0, 8).map(n => ({ target: n.target.join(' '), summary: (n.failureSummary || '').slice(0, 300) })),
                        count: v.nodes.length }));
                    return { violations: slim(r.violations), incomplete: slim(r.incomplete) };
                }""", TAGS)
            finally:
                ctx.close()
            for kind in ("violations", "incomplete"):
                for v in out[kind]:
                    key = (kind, v["id"])
                    if key in seen:
                        seen[key]["where"]["renders"].append(name)
                        continue
                    lvl, scs = level(v["tags"]), sc_from_tags(v["tags"])
                    if kind == "violations" and lvl:
                        sev, basis = "Floor", "measured"
                    elif kind == "violations":
                        sev = {"critical": "P1", "serious": "P1", "moderate": "P2"}.get(v["impact"], "P3")
                        basis = "measured"
                    else:
                        sev = "Floor" if lvl else "P2"
                        basis = "suspect"
                    rule = (f"WCAG {', '.join(scs)} ({lvl})" if scs else "axe best practice") + f" [axe {v['id']}]"
                    nodes = "; ".join(n["target"] for n in v["nodes"][:4])
                    f = C.finding(
                        f"axe:{v['id']}", sev,
                        f"{v['help']} ({v['count']} node(s){', needs review' if kind == 'incomplete' else ''}): {nodes}",
                        rule=rule, basis=basis, fix=(v["nodes"][0]["summary"] if v["nodes"] else "") + f" See {v['helpUrl']}",
                        where={"selector": v["nodes"][0]["target"] if v["nodes"] else "", "renders": [name],
                               "nodes": [n["target"] for n in v["nodes"]]})
                    f["wcag_sc"] = scs
                    seen[key] = f
    finally:
        browser.close()
        pw.stop()
    res["findings"] = list(seen.values())
    res["checks_run"] = [f"axe-core {ver} rules ({', '.join(TAGS)}) at {a.viewports}"]
    C.not_measured(res, "accessibility beyond automated rules", "keyboard walk on a device, screen reader pass and testing with disabled users need a human")
    v = sum(1 for f in res["findings"] if f["basis"] == "measured")
    i = len(res["findings"]) - v
    res["summary"] = (f"axe-core {ver}: {v} violation rule(s), {i} rule(s) needing review. Automated rules catch only part of "
                      "accessibility problems; a clean run is not a pass.")
    return C.emit(res, a.out)


if __name__ == "__main__":
    sys.exit(main())
