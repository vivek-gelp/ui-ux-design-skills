#!/usr/bin/env python3
"""Run the whole measurement pipeline on one target and draft the report.

Usage: review.py TARGET [--out DIR] [--src PATH ...] [--tokens FILE] [--quick] [--hook state.js]
                 [--inspected INSPECTED.json] [--scope TEXT] [--mode TEXT]
Runs, in order: shoot.py (render + measure.js + focus walk), contrast.py page, axe_run.py,
lint_static.py (source: --src, or the target file's folder for local files), tells_scan.py,
deceptive_scan.py, conformance.py (when DESIGN.md or --tokens is available), then report.py.
Each step writes DIR/<tool>.json; a missing dependency becomes NOT MEASURED, never a crash.
The report draft lands in DIR/report.md. Re-run report.py with --inspected after looking at
the screenshots to add the reviewer's own findings.
Exit 1 if any measured Floor failure.
"""
from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import _common as C  # noqa: E402


def run(step, args, out_dir, log):
    cmd = [sys.executable, str(HERE / step)] + args
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    summary = p.stderr.strip().splitlines()[-1] if p.stderr.strip() else ""
    log.append((step, p.returncode, summary))
    if p.returncode not in (0, 1):
        print(f"[{step}] failed with exit {p.returncode}: {p.stderr.strip()[-400:]}", file=sys.stderr)
    return p.returncode


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target")
    ap.add_argument("--out", default="design-review-out")
    ap.add_argument("--src", nargs="*")
    ap.add_argument("--tokens")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--hook")
    ap.add_argument("--inspected")
    ap.add_argument("--scope", default="not stated")
    ap.add_argument("--mode", default="not stated")
    a = ap.parse_args(argv)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    local = "://" not in a.target and pathlib.Path(a.target).exists()
    src = a.src if a.src is not None else ([a.target] if local and pathlib.Path(a.target).is_file() else ([a.target] if local else []))
    tokens = a.tokens or (str(C.find_design_md(a.target)) if local and C.find_design_md(a.target) else None)
    log = []

    shoot_args = [a.target, "--out", str(out)] + (["--quick"] if a.quick else []) + (["--hook", a.hook] if a.hook else [])
    run("shoot.py", shoot_args, out, log)
    run("contrast.py", ["page", a.target, "--out", str(out / "contrast.json")], out, log)
    run("axe_run.py", [a.target, "--out", str(out / "axe.json")], out, log)
    if src:
        run("lint_static.py", src + ["--out", str(out / "lint_static.json")], out, log)
    tells = ["--url", a.target, "--out", str(out / "tells.json")] + (["--src"] + src if src else [])
    if tokens:
        tells += ["--design-md", tokens]
    run("tells_scan.py", tells, out, log)
    run("deceptive_scan.py", [a.target, "--out", str(out / "deceptive.json")], out, log)
    if tokens:
        run("conformance.py", ["--tokens", tokens, "--url", a.target, "--out", str(out / "conformance.json")]
            + (["--src"] + src if src else []), out, log)
    rep = [str(out), "--md", str(out / "report.md"), "--out", str(out / "report-merged.json"), "--scope", a.scope, "--mode", a.mode]
    if a.inspected:
        rep += ["--inspected", a.inspected]
    code = subprocess.run([sys.executable, str(HERE / "report.py")] + rep, capture_output=True, text=True).returncode

    print("Pipeline steps:")
    for step, rc, summary in log:
        print(f"  {step:18s} exit {rc}  {summary[:220]}")
    if not tokens:
        print("  conformance.py     skipped: no DESIGN.md or --tokens (NOT MEASURED)")
    if not src:
        print("  lint_static.py     skipped: no source given (NOT MEASURED); pass --src")
    shots = sorted((out / "shots").glob("*.png")) if (out / "shots").exists() else []
    print(f"\nReport draft: {out / 'report.md'}" + (f"  Screenshots ({len(shots)}): {out / 'shots'}" if shots else "  No screenshots (no browser)."))
    print("Next: " + ("open the screenshots, " if shots else "ask for screenshots or judge from source, ")
          + "write the inspected findings JSON, then re-run report.py with --inspected.")
    return code


if __name__ == "__main__":
    sys.exit(main())
