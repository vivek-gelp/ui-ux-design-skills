#!/usr/bin/env python3
"""Scaffold or validate a website's page inventory (templates/page-inventory.csv).

Usage:
  python3 page_inventory.py scaffold --type services|product|content|docs [--langs en,ta] --out pages.csv
  python3 page_inventory.py validate pages.csv [--today 2026-12-13] [--site dist/]

The inventory is one row per page: what visitor question it answers, the one
next step, its template, parent, URL, owner and review date
(references/site-structure.md section 3). Validate prints JSON on stdout and a
summary on stderr and exits 1 on a Floor failure (SF21, or SF16 for redirects):
missing columns, duplicate ids or URLs, live pages without purpose, primary
action, template, owner, title or lang, unknown templates or parents, invalid
URLs, redirects without a live target, no home, contact or 404 page; with
--site, a live row with no built page. Reflex warnings: no audience, no privacy
page (seo_check gates that when a form collects data), long or duplicate
titles, past review dates, orphans, depth over 3, translation gaps, URL style
(uppercase, underscore, .html), built pages missing from the inventory. Rows with status planned are listed but not checked
as pages.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import os
import re
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import Findings, html_files, url_for  # noqa: E402

COLUMNS = ["id", "url", "title", "purpose", "audience", "primary_action", "template", "parent_id",
           "nav_location", "owner", "review_by", "status", "redirect_to", "lang", "translation_of",
           "source_updated", "audit"]
REQUIRED = ["id", "url", "title", "purpose", "primary_action", "template", "parent_id", "nav_location",
            "owner", "review_by", "status", "lang"]
TEMPLATES = {"home", "landing", "hub", "service", "project", "about", "team", "contact", "location", "article",
             "docs", "listing", "resource", "event", "donate", "legal", "search", "404", "thanks", "lesson", "course"}
NAV = {"header", "footer", "hub", "none"}
STATUS = {"planned", "draft", "live", "withdrawn", "redirected"}
PLACEHOLDER_RE = re.compile(r"^\(|^\[|\b(tbd|tbc|todo|to name|to be (named|supplied|confirmed|written))\b|^(write|who|name)$",
                            re.I)


def segment_ok(seg: str) -> bool:
    """A path segment of letters (any script), marks, digits, hyphens or %XX escapes. Linear time, no backtracking."""
    i = 0
    while i < len(seg):
        ch = seg[i]
        if ch == "%":
            if not re.fullmatch(r"[0-9A-Fa-f]{2}", seg[i + 1:i + 3]):
                return False
            i += 3
            continue
        if not (ch.isalnum() or ch in "-_." or unicodedata.category(ch).startswith("M")):
            return False
        i += 1
    return True


def url_problems(url: str):
    """(floor problems, reflex problems) for an inventory URL."""
    floor, reflex = [], []
    if not url.startswith("/"):
        return ["does not start with /"], []
    if re.search(r"[\s?#]", url):
        floor.append("has a space, ? or #")
    segs = [s for s in url.strip("/").split("/") if s] if url != "/" else []
    if "//" in url:
        floor.append("has an empty segment")
    for sg in segs:
        if not segment_ok(sg):
            floor.append(f"segment '{sg[:40]}' has characters that need escaping")
        if sg.lower().endswith((".html", ".htm", ".php")):
            reflex.append("ends in a file extension")
        if any(c.isupper() for c in re.sub(r"%[0-9A-Fa-f]{2}", "", sg)):
            reflex.append("has capital letters")
        if "_" in sg:
            reflex.append("uses underscores instead of hyphens")
    return floor, reflex

SCAFFOLDS = {
    "services": [
        ("home", "/", "home", "", "header", "What do you do, for whom, and how do I start?", "Ask for a quote"),
        ("services", "/services/", "hub", "home", "header", "Which service fits my need?", "Open a service"),
        ("svc-1", "/services/service-one", "service", "services", "hub", "What exactly is it, what does it cost, how does it work?", "Ask for a quote"),
        ("projects", "/projects/", "listing", "home", "header", "Have they done work like mine?", "Open a project"),
        ("proj-1", "/projects/project-one", "project", "projects", "hub", "Did they solve a problem like mine?", "Ask for a quote"),
        ("about", "/about", "about", "home", "header", "Can I trust them?", "Contact us"),
        ("contact", "/contact", "contact", "home", "header", "How do I reach a person and how fast?", "Send an enquiry"),
        ("thanks", "/contact/thanks", "thanks", "contact", "none", "Did my enquiry arrive and what happens next?", "Back to services"),
        ("privacy", "/privacy", "legal", "home", "footer", "What happens to my data?", "Contact us"),
        ("404", "/404", "404", "home", "none", "Where do I go now?", "Go to home or search"),
    ],
    "product": [
        ("home", "/", "home", "", "header", "What is it and is it for me?", "Try it"),
        ("features", "/features", "hub", "home", "header", "What can it do?", "Try it"),
        ("pricing", "/pricing", "landing", "home", "header", "What does it cost?", "Choose a plan"),
        ("docs", "/docs/", "hub", "home", "header", "How do I use it?", "Open a guide"),
        ("doc-1", "/docs/getting-started", "docs", "docs", "hub", "How do I start?", "Next step"),
        ("about", "/about", "about", "home", "footer", "Who makes it?", "Contact us"),
        ("contact", "/contact", "contact", "home", "footer", "How do I get help?", "Send a message"),
        ("privacy", "/privacy", "legal", "home", "footer", "What happens to my data?", "Contact us"),
        ("terms", "/terms", "legal", "home", "footer", "What am I agreeing to?", "Contact us"),
        ("404", "/404", "404", "home", "none", "Where do I go now?", "Go to home or search"),
    ],
    "content": [
        ("home", "/", "home", "", "header", "What is here and where do I start?", "Read the latest"),
        ("articles", "/articles/", "listing", "home", "header", "Which article do I want?", "Open an article"),
        ("art-1", "/articles/article-one", "article", "articles", "hub", "Is this worth my time and who wrote it?", "Read a related article"),
        ("topics", "/topics/", "hub", "home", "header", "What topics are covered?", "Open a topic"),
        ("about", "/about", "about", "home", "header", "Who writes this and why trust it?", "Contact us"),
        ("contact", "/contact", "contact", "home", "footer", "How do I reach them?", "Send a message"),
        ("privacy", "/privacy", "legal", "home", "footer", "What happens to my data?", "Contact us"),
        ("404", "/404", "404", "home", "none", "Where do I go now?", "Go to home or search"),
    ],
    "docs": [
        ("home", "/", "home", "", "header", "What can I learn here and where do I start?", "Get started"),
        ("start", "/getting-started", "docs", "home", "header", "How do I begin?", "Next step"),
        ("guides", "/guides/", "hub", "home", "header", "How do I do a task?", "Open a guide"),
        ("guide-1", "/guides/guide-one", "docs", "guides", "hub", "How do I do this task?", "Next guide"),
        ("reference", "/reference/", "hub", "home", "header", "What does this setting do?", "Open an item"),
        ("search", "/search", "search", "home", "header", "Where is the page I need?", "Open a result"),
        ("contact", "/contact", "contact", "home", "footer", "How do I get help?", "Send a message"),
        ("privacy", "/privacy", "legal", "home", "footer", "What happens to my data?", "Contact us"),
        ("404", "/404", "404", "home", "none", "Where do I go now?", "Search the docs"),
    ],
}


def scaffold(kind, langs, out):
    rows = []
    langs = langs or ["en"]
    base = langs[0]
    for lang in langs:
        prefix = "" if lang == base else f"/{lang}"
        for pid, url, tmpl, parent, nav, purpose, action in SCAFFOLDS[kind]:
            if lang != base and tmpl == "404":
                continue
            rid = pid if lang == base else f"{lang}-{pid}"
            par = parent if (lang == base or not parent) else f"{lang}-{parent}"
            if lang != base and tmpl == "home":
                par = ""
            rows.append({
                "id": rid, "url": (prefix + url) if url != "/" else (prefix + "/" if prefix else "/"),
                "title": "(write)", "purpose": purpose, "audience": "(who)", "primary_action": action,
                "template": tmpl, "parent_id": par, "nav_location": nav, "owner": "(name a person or role)",
                "review_by": "", "status": "draft", "redirect_to": "", "lang": lang,
                "translation_of": "" if lang == base else pid, "source_updated": "", "audit": "",
            })
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {out}. Replace every (placeholder) before validating.", file=sys.stderr)
    return 0


def validate(path, today, site=None):
    F = Findings("page_inventory")
    F.default_floor_rule = "SF21"
    if not os.path.isfile(path):
        F.nm(f"{path} not found")
        return F.emit({"file": path, "rows": 0})
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        header = [h.strip() for h in (reader.fieldnames or [])]
        rows = [{(k or "").strip(): (v or "").strip() for k, v in r.items()} for r in reader]
    missing_cols = [c for c in REQUIRED if c not in header]
    if missing_cols:
        F.add("missing-columns", "floor", "[S]", "Missing columns: " + ", ".join(missing_cols),
              "Start from templates/page-inventory.csv.")
        return F.emit({"file": path, "rows": len(rows)})

    ids, urls = {}, {}
    for i, r in enumerate(rows, 2):
        r["_line"] = i
        if r["id"] in ids:
            F.add("duplicate-id", "floor", "[S]", f"id '{r['id']}' appears twice (lines {ids[r['id']]['_line']} and {i}).")
        ids[r["id"]] = r
        key = r["url"].rstrip("/") or "/"
        if r["status"] != "redirected" and key in urls:
            F.add("duplicate-url", "floor", "[V]", f"URL {r['url']} is used by '{urls[key]['id']}' and '{r['id']}'.",
                  "One page per URL.")
        if r["status"] != "redirected":
            urls[key] = r

    def placeholder(v):
        return not v or bool(PLACEHOLDER_RE.search(v))

    live = [r for r in rows if r["status"] in ("live", "draft")]
    really_live = [r for r in rows if r["status"] == "live"]
    titles = {}
    for r in rows:
        rid = r["id"]
        if r["status"] not in STATUS:
            F.add("bad-status", "floor", "[S]", f"'{rid}': status '{r['status']}' is not one of {sorted(STATUS)}.")
        if r["template"] not in TEMPLATES:
            F.add("unknown-template", "floor", "[S]", f"'{rid}': template '{r['template']}' is not a known type.",
                  "Use one of: " + ", ".join(sorted(TEMPLATES)) + " (site-structure.md section 7).")
        if r["nav_location"] and r["nav_location"] not in NAV:
            F.add("bad-nav-location", "reflex", "[S]", f"'{rid}': nav_location '{r['nav_location']}' should be one of {sorted(NAV)}.")
        url = r["url"]
        if r["template"] != "404":
            fl, rf = url_problems(url)
            if fl:
                F.add("url-invalid", "floor", "[V]", f"'{rid}': URL '{url}' {'; '.join(fl)}.",
                      "Use /section/page-name; native-script words are fine (site-structure.md section 6).")
            for why in sorted(set(rf)):
                F.add("url-style", "reflex", "[S]", f"'{rid}': URL '{url}' {why}.",
                      "Prefer lowercase, hyphens and no extension (site-structure.md section 6).")
        if url.count("/") - (1 if url.endswith("/") else 0) > 3:
            F.add("url-deep", "reflex", "[S]", f"'{rid}': URL '{url}' is more than three levels deep.")
        if r["status"] == "redirected":
            tgt = r.get("redirect_to", "")
            tkey = tgt.rstrip("/") or "/"
            if not tgt:
                F.add("redirect-no-target", "floor", "[V]", f"'{rid}' is redirected but has no redirect_to.",
                      "Map every retired URL to its closest live page with a 301 (SF16).", rule="SF16")
            elif tkey not in urls or urls[tkey]["status"] not in ("live", "draft"):
                F.add("redirect-target-not-live", "floor", "[V]", f"'{rid}' redirects to {tgt}, which is not a live page in the inventory.",
                      "Point it at a live page; no chains (SF16).", rule="SF16")
            continue
        if r["status"] in ("withdrawn", "planned"):
            continue
        for col, fid in (("purpose", "no-purpose"), ("audience", "no-audience"), ("primary_action", "no-primary-action"),
                         ("owner", "no-owner")):
            if col == "audience" and "audience" not in header:
                continue
            if placeholder(r.get(col, "")):
                tier = "floor" if r["status"] == "live" and col != "audience" else "reflex"
                F.add(fid, tier, "[S]", f"'{rid}': {col} is empty or a placeholder.",
                      "Every page answers one visitor question, offers one next step and has a named owner.")
        if placeholder(r.get("title", "")):
            F.add("no-title", "floor" if r["status"] == "live" else "reflex", "[V]", f"'{rid}': title is empty or a placeholder.")
        else:
            if len(r["title"]) > 65:
                F.add("title-long", "finish", "[S]", f"'{rid}': title is {len(r['title'])} characters; guidance is about 65.")
            titles.setdefault((r["lang"], r["title"].lower()), []).append(rid)
        par = r.get("parent_id", "")
        if r["template"] != "home" and not par:
            F.add("no-parent", "floor", "[S]", f"'{rid}' has no parent_id.", "Every page except home has exactly one parent.")
        elif par and par not in ids:
            F.add("unknown-parent", "floor", "[S]", f"'{rid}': parent '{par}' is not in the inventory.")
        if not r.get("lang"):
            F.add("no-lang", "floor", "[V]", f"'{rid}': lang is empty.", "Set the page language, e.g. en, ta, hi.")
        rb = r.get("review_by", "")
        if r["status"] == "live":
            if not rb:
                F.add("no-review-date", "reflex", "[S]", f"'{rid}': no review_by date.")
            else:
                try:
                    if dt.date.fromisoformat(rb) < today:
                        F.add("review-overdue", "reflex", "[S]", f"'{rid}': review date {rb} has passed.")
                except ValueError:
                    F.add("bad-review-date", "reflex", "[S]", f"'{rid}': review_by '{rb}' is not YYYY-MM-DD.")
        # orphan: not in nav and parent is not a page that lists children
        if r["template"] not in ("home", "404", "thanks") and r.get("nav_location") == "none":
            ptmpl = ids.get(par, {}).get("template")
            if ptmpl not in ("home", "hub", "listing"):
                F.add("orphan", "reflex", "[V]", f"'{rid}' is in no navigation and its parent is not a hub or listing.",
                      "Link it from the nav, a hub or a related page.")
        # depth
        depth, cur, seen = 0, r, set()
        while cur.get("parent_id") and cur["id"] not in seen:
            seen.add(cur["id"])
            cur = ids.get(cur["parent_id"], {})
            depth += 1
            if not cur:
                break
        if depth > 3:
            F.add("deep-page", "reflex", "[S]", f"'{rid}' is {depth} levels below home.", "Flatten the structure where you can.")
        if cur and cur.get("id") in seen and cur.get("parent_id"):
            F.add("parent-cycle", "floor", "[S]", f"'{rid}': parent chain loops.")
        # translations
        tof = r.get("translation_of", "")
        if tof:
            src = ids.get(tof)
            if not src:
                F.add("translation-source-missing", "reflex", "[S]", f"'{rid}': translation_of '{tof}' is not in the inventory.")
            elif src.get("lang") == r.get("lang"):
                F.add("translation-same-lang", "reflex", "[S]", f"'{rid}' is a translation of '{tof}' in the same language.")

    for (lang, t), rids in titles.items():
        if len(rids) > 1:
            F.add("title-duplicate", "reflex", "[V]", f"Title used by {', '.join(rids)} ({lang}).", "Unique titles per page.")

    tmpls = {r["template"] for r in live}
    if not really_live and live:
        F.add("all-draft", "info", "[S]", f"All {len(live)} page rows are drafts; launch checks treat drafts as not yet live.")
    for need, why in (("home", "a home page"), ("contact", "a contact page"), ("404", "a 404 page")):
        if need not in tmpls:
            F.add(f"no-{need}-page", "floor", "[S]", f"The inventory has no {why}.")
    if not any(r["template"] == "legal" and "privacy" in (r["url"] + r["title"]).lower() for r in live):
        F.add("no-privacy-page", "reflex", "[S]", "No privacy page in the inventory (to confirm).",
              "Needed if the site collects personal data: a form, analytics or cookies (SF18; enquiries-consent.md). "
              "seo_check.py raises the Floor finding when a page has such a form.")

    langs = {r["lang"] for r in live if r.get("lang")}
    if len(langs) > 1:
        base = max(langs, key=lambda l: sum(1 for r in live if r["lang"] == l))
        translated = {r["translation_of"] for r in live if r.get("translation_of")}
        base_pages = [r["id"] for r in live if r["lang"] == base and r["template"] not in ("404", "thanks")]
        gaps = [p for p in base_pages if p not in translated]
        if gaps:
            F.add("translation-gaps", "info", "[S]", f"{len(gaps)} {base} page(s) have no translation: {', '.join(gaps[:8])}.",
                  "Fine if intended; the language switcher must then not offer those pages (multilingual.md).")

    if site:
        built = {url_for(site, f).rstrip("/") or "/" for f in html_files(site)}
        for r in really_live:
            key = r["url"].rstrip("/") or "/"
            if r["template"] != "404" and key not in built:
                F.add("live-page-not-built", "floor", "[S]", f"'{r['id']}' ({r['url']}) is live in the inventory but not in the build.",
                      "Build the page, or mark the row planned or redirected (SF16).")
        known = {(r["url"].rstrip("/") or "/") for r in rows}
        extra = sorted(b for b in built if b not in known and not b.endswith("/404") and b != "/404")
        if extra:
            F.add("built-page-not-in-inventory", "reflex", "[S]",
                  f"{len(extra)} built page(s) have no inventory row: {', '.join(extra[:8])}.",
                  "Add a row for each, or remove the page.")
    else:
        F.nm("build comparison (no --site given)")

    return F.emit({"file": path, "rows": len(rows), "languages": sorted(langs)})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scaffold")
    s.add_argument("--type", choices=sorted(SCAFFOLDS), required=True)
    s.add_argument("--langs", default="en")
    s.add_argument("--out", required=True)
    v = sub.add_parser("validate")
    v.add_argument("file")
    v.add_argument("--today", default=None)
    v.add_argument("--site", help="Built site folder to compare with the inventory")
    args = ap.parse_args(argv)
    if args.cmd == "scaffold":
        return scaffold(args.type, [l.strip() for l in args.langs.split(",") if l.strip()], args.out)
    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    return validate(args.file, today, os.path.abspath(args.site) if args.site else None)


if __name__ == "__main__":
    sys.exit(main())
