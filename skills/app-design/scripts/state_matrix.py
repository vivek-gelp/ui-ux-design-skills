#!/usr/bin/env python3
"""Scaffold or validate a screen x state matrix (Floor FL14: every screen designed in every applicable state).

Usage:
  python3 state_matrix.py scaffold --screens "Home,Job detail,Submit report" [--archetypes "Overview,Object page,Wizard"] [--out state-matrix.md]
  python3 state_matrix.py validate state-matrix.md

Validate rules:
  FAIL  a required state column is missing
  FAIL  a cell is blank or still says TODO
  FAIL  a cell says n/a without a reason (write "n/a: <reason>")
  WARN  Loading or Error marked n/a (fine for static screens; check it is true)
  FAIL  a screen has no archetype (blank or TODO); every screen needs one chosen by task (gate G2)

scaffold prints JSON only on stdout (the markdown is included under "markdown"); pass --out to write
the markdown file. --archetypes takes archetypes in the same order as --screens; screens without one
get TODO and fail validate until filled.

Prints JSON on stdout and a one-paragraph summary on stderr. Exit code 1 on any FAIL.
"""
import argparse
import json
import re
import sys
from pathlib import Path

STATES = [
    ("Empty: first use", "empty_first"),
    ("Empty: no results", "empty_results"),
    ("Empty: cleared", "empty_cleared"),
    ("Empty: no permission", "empty_permission"),
    ("Loading", "loading"),
    ("Partial", "partial"),
    ("Error", "error"),
    ("Success", "success"),
    ("Offline", "offline"),
    ("Dense", "dense"),
    ("Worst-case content", "worst_case"),
]
WARN_IF_NA = {"Loading", "Error"}


def scaffold(screens, archetypes, out):
    header = ["Screen", "Archetype"] + [s for s, _ in STATES]
    lines = [
        "# State matrix",
        "",
        "Every cell is either a short description of what that state shows, or `n/a: <reason>`.",
        "Never leave a cell blank. Validate with `python3 scripts/state_matrix.py validate state-matrix.md`.",
        "",
        "| " + " | ".join(header) + " |",
        "|" + "---|" * len(header),
    ]
    for i, s in enumerate(screens):
        arch = archetypes[i] if i < len(archetypes) else "TODO"
        lines.append("| " + " | ".join([s, arch] + ["TODO"] * len(STATES)) + " |")
    text = "\n".join(lines) + "\n"
    if out:
        Path(out).write_text(text, encoding="utf-8")
    return text


def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", line)]


def parse_tables(text):
    tables, cur = [], None
    for line in text.splitlines():
        if line.strip().startswith("|"):
            cells = split_row(line)
            if cur is None:
                cur = {"header": cells, "rows": []}
            elif all(re.fullmatch(r":?-{2,}:?", c) or c == "" for c in cells):
                continue
            else:
                cur["rows"].append(cells)
        else:
            if cur is not None:
                tables.append(cur)
                cur = None
    if cur is not None:
        tables.append(cur)
    return tables


def norm(h):
    return re.sub(r"[^a-z]", "", h.lower())


def validate(path):
    text = Path(path).read_text(encoding="utf-8")
    tables = [t for t in parse_tables(text) if any(norm(h) == "screen" for h in t["header"])]
    result = {"file": str(path), "screens": 0, "cells_checked": 0, "fails": [], "warns": []}
    if not tables:
        result["fails"].append("no table with a 'Screen' column found")
        return result
    for t in tables:
        hdr = [norm(h) for h in t["header"]]
        idx = {h: i for i, h in enumerate(hdr)}
        missing = [s for s, _ in STATES if norm(s) not in idx]
        for m in missing:
            result["fails"].append(f"missing state column '{m}'")
        if "archetype" not in idx:
            result["fails"].append("missing 'Archetype' column")
        for row in t["rows"]:
            row = row + [""] * (len(hdr) - len(row))
            screen = row[idx["screen"]] or "(unnamed)"
            result["screens"] += 1
            if "archetype" in idx and row[idx["archetype"]].strip() in ("", "TODO"):
                result["fails"].append(f"{screen}: no archetype (choose one by task)")
            for s, _ in STATES:
                if norm(s) not in idx:
                    continue
                cell = row[idx[norm(s)]].strip()
                result["cells_checked"] += 1
                if cell == "" or cell.upper() == "TODO":
                    result["fails"].append(f"{screen} / {s}: blank or TODO")
                elif re.fullmatch(r"n/?a\.?", cell, re.I):
                    result["fails"].append(f"{screen} / {s}: 'n/a' needs a reason (n/a: <reason>)")
                elif re.match(r"n/?a\b", cell, re.I) and s in WARN_IF_NA:
                    result["warns"].append(f"{screen} / {s}: marked n/a; confirm the screen never loads or fails")
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scaffold")
    s.add_argument("--screens", required=True, help="comma-separated screen names")
    s.add_argument("--archetypes", default="", help="comma-separated archetypes, same order")
    s.add_argument("--out", default="")
    v = sub.add_parser("validate")
    v.add_argument("path")
    a = ap.parse_args()

    if a.cmd == "scaffold":
        screens = [x.strip() for x in a.screens.split(",") if x.strip()]
        archs = [x.strip() for x in a.archetypes.split(",") if x.strip()]
        text = scaffold(screens, archs, a.out)
        res = {"cmd": "scaffold", "screens": screens, "states": [s for s, _ in STATES],
               "archetypes_missing": [sc for i, sc in enumerate(screens) if i >= len(archs)],
               "written_to": a.out or None}
        if not a.out:
            res["markdown"] = text
        print(json.dumps(res, indent=2))
        print(f"Scaffolded a state matrix for {len(screens)} screen(s) x {len(STATES)} states"
              + (f" into {a.out}." if a.out else " (markdown in the JSON under 'markdown'; use --out to write a file).")
              + " Fill every cell with what the state shows, or 'n/a: <reason>', then run validate.",
              file=sys.stderr)
        sys.exit(0)

    res = validate(a.path)
    print(json.dumps(res, indent=2))
    ok = not res["fails"]
    print(f"State matrix {a.path}: {res['screens']} screen(s), {res['cells_checked']} cells checked, "
          f"{len(res['fails'])} failure(s), {len(res['warns'])} warning(s). "
          + ("Passes gate G2's state coverage check." if ok else
             "Does not pass: every applicable state must be designed before build (Floor FL14)."),
          file=sys.stderr)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
