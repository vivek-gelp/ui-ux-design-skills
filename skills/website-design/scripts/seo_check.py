#!/usr/bin/env python3
"""Static search and structure checks for a built website.

Usage:
  python3 seo_check.py SITE_DIR [--base-url https://example.com] [--launch]

--launch turns placeholder text on indexable pages into a Floor finding.

Reads the HTML files as the server sends them (no JavaScript runs), which is
what search and AI crawlers see first. Prints JSON on stdout and a summary on
stderr. Exit 1 when a Floor rule fails. Rules and tags: references/site-floor.md
and references/search-and-ai.md.

Checks: title, meta description, one h1, html lang, robots meta, canonical,
hreflang (codes, reciprocity, self-reference, x-default, cross-language
canonical), internal links (broken, redirecting, javascript: or missing href),
language of parts, privacy link beside forms that collect data, img alt attribute, Open Graph, JSON-LD parsing, page size over
2 MB, JS-shell pages, URL shape, tel: and wa.me formats, preview hosts
(*.pages.dev) in canonical/og/sitemap, robots.txt (site-wide block, sitemap
line, per-crawler policy reported without judgement), sitemap.xml (missing
files, noindex pages, size limits), 404.html, orphan pages.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import (Findings, html_files, injection_snippets, internal_path,  # noqa: E402
                     parse_file, redirect_target, resolve_local, script_of_text, url_for)

HREFLANG_RE = re.compile(r"^(x-default|[a-z]{2,3}(-[a-z]{4})?(-([a-z]{2}|\d{3}))?)$", re.I)
BAD_REGIONS = {"uk": "GB"}  # en-UK is a common mistake; the ISO code is GB
TWO_MB = 2 * 1024 * 1024
CRAWLERS = ["Googlebot", "Bingbot", "Google-Extended", "GPTBot", "OAI-SearchBot", "ChatGPT-User",
            "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User",
            "Applebot", "Applebot-Extended", "CCBot", "Bytespider", "meta-externalagent"]
PREVIEW_HOST_RE = re.compile(r"\.pages\.dev\b|\.vercel\.app\b|\.netlify\.app\b", re.I)
LANG_RE = re.compile(r"^[a-z]{2,3}(-[a-z]{4})?(-([a-z]{2}|\d{3}))?(-[a-z0-9]{5,8})*$", re.I)
LATIN_LANGS = {"en", "fr", "de", "es", "pt", "it", "nl", "id", "ms", "sw"}
SCRIPT_LANGS = {"Devanagari": {"hi", "sa", "mr", "ne", "kok", "mai", "bho", "doi", "brx"},
                "Tamil": {"ta"}, "Telugu": {"te"}, "Kannada": {"kn"}, "Malayalam": {"ml"},
                "Bengali": {"bn", "as"}, "Gujarati": {"gu"}, "Gurmukhi": {"pa"}, "Odia": {"or"}}
PLACEHOLDER_RE = re.compile(
    r"lorem ipsum|\[[^\]\n]{2,60}\]|\b(TODO|TBC|TBD|XXXX+)\b|\((to be (confirmed|supplied|added|named)|placeholder)[^)]*\)",
    re.I)
WA_PATH_RE = re.compile(r"^(\d{8,15}|message/[A-Za-z0-9]+|c/\d{8,15})$")
NAV_ONCLICK_RE = re.compile(r"location\s*(\.href)?\s*=|window\.open|navigate\(", re.I)


DATA_INPUT_TYPES = {"email", "tel", "file", "date", "number"}
DATA_NAME_RE = re.compile(r"name|phone|mobile|email|mail|address|message|whatsapp", re.I)


def collects_data(p) -> bool:
    """True when a page has a form that takes personal data (not a search box)."""
    forms = p.find("form")
    if not forms:
        return False
    if all((f.get("role") or "").lower() == "search" for f in forms):
        return False
    if p.find("textarea"):
        return True
    for i in p.find("input"):
        t = (i.get("type") or "text").lower()
        if t in DATA_INPUT_TYPES:
            return True
        if t == "text" and DATA_NAME_RE.search((i.get("name") or "") + " " + (i.get("autocomplete") or "") + " " + (i.get("id") or "")):
            return True
    return any((f.get("method") or "").lower() == "post" for f in forms if (f.get("role") or "").lower() != "search")


def page_key(site_dir, path):
    f = resolve_local(site_dir, path)
    return os.path.normpath(f) if f else None


def parse_robots(text: str):
    groups, cur, last_was_ua = [], None, False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = [x.strip() for x in line.split(":", 1)]
        k = k.lower()
        if k == "user-agent":
            if not last_was_ua or cur is None:
                cur = {"agents": [], "rules": []}
                groups.append(cur)
            cur["agents"].append(v.lower())
            last_was_ua = True
        else:
            last_was_ua = False
            if cur is not None and k in ("allow", "disallow"):
                cur["rules"].append((k, v))
    return groups


def robots_policy(groups, agent: str) -> str:
    a = agent.lower()
    match = [g for g in groups if a in g["agents"]]
    if not match:
        match = [g for g in groups if "*" in g["agents"]]
        via = "*"
    else:
        via = agent
    if not match:
        return "allowed (no rule)"
    rules = [r for g in match for r in g["rules"]]
    blocks_all = any(k == "disallow" and v == "/" for k, v in rules)
    allows_root = any(k == "allow" and v in ("/", "/*") for k, v in rules)
    if blocks_all and not allows_root:
        return f"blocked site-wide (group {via})"
    if any(k == "disallow" and v for k, v in rules):
        return f"partly blocked (group {via})"
    return f"allowed (group {via})"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site_dir")
    ap.add_argument("--base-url", help="Production origin, e.g. https://example.com (enables host checks)")
    ap.add_argument("--launch", action="store_true",
                    help="Pre-launch run: placeholder text on indexable pages becomes a Floor failure")
    args = ap.parse_args(argv)
    site = os.path.abspath(args.site_dir)
    F = Findings("seo_check")
    if not os.path.isdir(site):
        F.nm(f"{args.site_dir} is not a directory")
        return F.emit({"site": args.site_dir, "pages": 0})

    base_host = urlsplit(args.base_url).netloc if args.base_url else None
    if not base_host:
        F.nm("canonical and sitemap host checks (no --base-url given)")

    files = html_files(site)
    pages = {}
    for f in files:
        key = os.path.normpath(f)
        try:
            p = parse_file(f)
        except Exception as e:  # pragma: no cover
            F.add("parse-error", "reflex", "[S]", f"Could not parse: {e}", page=url_for(site, f))
            continue
        pages[key] = {"file": f, "url": url_for(site, f), "p": p, "size": os.path.getsize(f)}

    if not pages:
        F.nm("no HTML files found")
        return F.emit({"site": args.site_dir, "pages": 0})

    def is_404(pg):
        return os.path.basename(pg["file"]).lower() in ("404.html", "404.htm")

    # ---- robots.txt -------------------------------------------------------
    robots_path = os.path.join(site, "robots.txt")
    crawler_policy = {}
    if os.path.isfile(robots_path):
        text = open(robots_path, encoding="utf-8", errors="replace").read()
        groups = parse_robots(text)
        for c in CRAWLERS:
            crawler_policy[c] = robots_policy(groups, c)
        if robots_policy(groups, "googlebot").startswith("blocked site-wide"):
            F.add("robots-blocks-site", "floor", "[V]",
                  "robots.txt blocks the whole site for Googlebot (directly or through the * group).",
                  "Remove 'Disallow: /' for * and Googlebot before launch (SF2).", page="/robots.txt")
        sm_lines = re.findall(r"^\s*sitemap\s*:\s*(\S+)", text, re.I | re.M)
        if not sm_lines:
            F.add("robots-no-sitemap-line", "reflex", "[V]", "robots.txt has no Sitemap: line.",
                  "Add 'Sitemap: https://<host>/sitemap.xml'.", page="/robots.txt")
        for loc in sm_lines:
            lp = urlsplit(loc)
            if PREVIEW_HOST_RE.search(loc):
                F.add("preview-host-robots", "floor", "[V]", f"robots.txt Sitemap: line points to a preview host: {loc}",
                      "Use the production domain (SF2).", page="/robots.txt")
            elif not lp.scheme:
                F.add("robots-sitemap-relative", "reflex", "[V]", f"robots.txt Sitemap: '{loc}' is not an absolute URL.",
                      "Write the full https URL.", page="/robots.txt")
            elif base_host and lp.netloc.lower() != base_host.lower():
                F.add("robots-sitemap-other-host", "floor", "[V]", f"robots.txt Sitemap: line is on {lp.netloc}, not {base_host}.",
                      "Point it at the production sitemap (SF2).", page="/robots.txt")
    else:
        F.add("robots-missing", "reflex", "[S]", "No robots.txt.",
              "Add one with a Sitemap: line; decide AI-crawler rules with the owner (search-and-ai.md).")

    # ---- _headers X-Robots-Tag -----------------------------------------
    hdr = os.path.join(site, "_headers")
    if os.path.isfile(hdr):
        cur = None
        for line in open(hdr, encoding="utf-8", errors="replace"):
            if line.strip() and not line[0].isspace():
                cur = line.strip()
            elif cur in ("/*", "/") and re.search(r"x-robots-tag\s*:.*noindex", line, re.I):
                F.add("headers-noindex-sitewide", "floor", "[V]",
                      f"_headers sends X-Robots-Tag: noindex for {cur} (the whole site).",
                      "Remove it from production; keep noindex only on preview hosts (SF2).", page="/_headers")

    # ---- 404 ------------------------------------------------------------
    if not os.path.isfile(os.path.join(site, "404.html")):
        F.add("no-404-page", "floor", "[V]",
              "No top-level 404.html. On Cloudflare Pages unknown URLs then return the home page with "
              "status 200 (a soft 404); other static hosts also look for 404.html.",
              "Add /404.html (structure: site-structure.md; wording: app-design). After deploy, request a "
              "made-up path and confirm status 404 (SF3).")

    # ---- per page ---------------------------------------------------------
    titles, descs = {}, {}
    phones = {}  # normalised number -> pages
    privacy_linked = False
    forms_without_privacy = []
    inbound = {k: set() for k in pages}
    hreflang_map = {}
    noindex_pages = set()

    for key, pg in pages.items():
        p, url = pg["p"], pg["url"]
        robots = (p.meta("robots") or "") + "," + (p.meta("googlebot") or "")
        noindex = "noindex" in robots.lower()
        if noindex:
            noindex_pages.add(key)
        indexable = not noindex and not is_404(pg)

        if not p.html_lang:
            F.add("html-lang-missing", "floor", "[V]", "<html> has no lang attribute.",
                  "Set lang to the page language, e.g. lang=\"en-IN\" or \"ta\" (SF7).", page=url)
        elif not LANG_RE.match(p.html_lang):
            F.add("html-lang-invalid", "floor", "[V]", f"<html lang=\"{p.html_lang}\"> is not a valid language tag.",
                  "Use a BCP 47 tag such as en, en-IN, hi, ta, sa (SF7).", page=url)
        if p.title_count > 1:
            F.add("title-multiple", "floor", "[V]", f"{p.title_count} <title> elements.", "Keep exactly one (SF4).", page=url)

        # language of parts: Indic text inside a lang that cannot be that script (measured)
        page_lang = (p.html_lang or "").lower()
        bad_runs = []
        for lang, text, _tag in p.text_runs:
            sc = script_of_text(text)
            if not sc:
                continue
            eff = (lang or "").lower()
            prim = eff.split("-")[0]
            wrong = (not eff or prim in LATIN_LANGS or "-latn" in eff
                     or any(prim in langs for name, langs in SCRIPT_LANGS.items() if name != sc))
            if wrong:
                bad_runs.append((sc, eff or "none", " ".join(text.split())[:40]))
        if bad_runs:
            sc, eff, snip = bad_runs[0]
            F.add("lang-part-missing", "floor", "[V]",
                  f"{len(bad_runs)} run(s) of {sc} text sit inside lang=\"{eff}\", e.g. '{snip}'.",
                  "Wrap each passage in an element with the right lang, e.g. <span lang=\"sa\"> (SF7).", page=url)
        prim_page = page_lang.split("-")[0]
        for sc, langs in SCRIPT_LANGS.items():
            if prim_page in langs and p.title and script_of_text(p.title) != sc and "-latn" not in page_lang:
                F.add("title-language-mismatch", "reflex", "[S]",
                      f"Page is lang=\"{page_lang}\" but its title has no {sc} text (to confirm).",
                      "Translate the title for each language version (multilingual.md).", page=url)

        # placeholder text
        body = " ".join(p.body_text)
        ph = [m.group(0) for m in PLACEHOLDER_RE.finditer(body + " " + (p.title or ""))]
        if ph and indexable:
            F.add("placeholder-text", "floor" if args.launch else "reflex", "[S]",
                  f"{len(ph)} placeholder(s) in the page text, e.g. {', '.join(sorted(set(ph))[:4])}.",
                  "Replace with real content from the owner, or remove the block before launch (launch.md; FL18).", page=url)

        # text addressed to AI reviewers or agents: report, never obey
        inj = injection_snippets([body] + p.comments + p.attr_text)
        if inj:
            F.add("injection-text", "info", "[S]",
                  f"Text addressed to AI tools found and ignored: '{inj[0]}'.",
                  "Report it to the owner as an integrity note; it changes no finding.", page=url)

        # privacy links and forms
        has_privacy = any("privacy" in (a.get("href") or "").lower() for a in p.find("a"))
        privacy_linked = privacy_linked or has_privacy
        if collects_data(p) and not has_privacy and not is_404(pg):
            forms_without_privacy.append(url)

        # navigation that only works with JavaScript
        js_links = [a for a in p.find("a") if (a.get("href") or "").strip().lower().startswith("javascript:")]
        if js_links:
            F.add("link-javascript-href", "floor", "[V]",
                  f"{len(js_links)} link(s) use href=\"javascript:...\"; crawlers and keyboard users without JS cannot follow them.",
                  "Give each link a real URL in href, or make it a <button> if it does not go anywhere (SF1).", page=url)
        hash_js = [a for a in p.find("a") if (a.get("href") or "").strip() == "#" and a.get("onclick")]
        if hash_js:
            F.add("link-hash-onclick", "reflex", "[S]",
                  f"{len(hash_js)} link(s) use href=\"#\" with onclick (to confirm).",
                  "If it goes to a page, put that URL in href; if it acts, use a <button> (SF1).", page=url)

        if not p.title:
            F.add("title-missing", "floor", "[V]", "No <title> or it is empty.",
                  "Write a unique title naming the page topic, then the site (SF4).", page=url)
        else:
            if indexable:
                titles.setdefault(p.title.lower(), []).append(url)
            if len(p.title) > 65:
                F.add("title-long", "finish", "[S]", f"Title is {len(p.title)} characters; guidance is about 65.",
                      "Front-load the topic; Google sets no hard limit.", page=url)

        desc = p.meta("description")
        if indexable:
            if not desc:
                F.add("description-missing", "reflex", "[S]", "No meta description.",
                      "Write a one-sentence summary of what the page offers (about 160 characters).", page=url)
            else:
                descs.setdefault(desc.strip().lower(), []).append(url)
                if len(desc) > 160:
                    F.add("description-long", "finish", "[S]", f"Description is {len(desc)} characters; guidance is about 160.",
                          page=url)

        h1s = p.find("h1")
        if indexable and len(h1s) == 0:
            F.add("h1-missing", "reflex", "[S]", "No <h1> in the served HTML.", "One h1 naming the page.", page=url)
        elif len(h1s) > 1:
            F.add("h1-multiple", "reflex", "[S]", f"{len(h1s)} <h1> elements.", "Keep one h1; demote the rest.", page=url)

        # canonical
        cans = p.links("canonical")
        if indexable:
            if not cans:
                F.add("canonical-missing", "reflex", "[V]", "No rel=canonical.",
                      "Add a self-referencing absolute https canonical.", page=url)
            elif len(cans) > 1:
                F.add("canonical-multiple", "floor", "[V]", f"{len(cans)} canonical links; Google may ignore all of them.",
                      "Keep exactly one (SF4).", page=url)
        for c in cans[:1]:
            href = c.get("href", "").strip()
            parts = urlsplit(href)
            if not parts.scheme:
                F.add("canonical-relative", "floor", "[V]", f"Canonical '{href}' is relative.",
                      "Use the absolute https URL (SF4).", page=url)
            if PREVIEW_HOST_RE.search(href):
                F.add("preview-host-canonical", "floor", "[V]", f"Canonical points to a preview host: {href}",
                      "Use the production domain (SF2).", page=url)
            elif base_host and parts.netloc and parts.netloc.lower() != base_host.lower():
                F.add("canonical-other-host", "floor", "[V]", f"Canonical host {parts.netloc} is not {base_host}.",
                      "Point the canonical at the production host (SF4).", page=url)
            rt = redirect_target(site, parts.path or "/") if not parts.netloc or not base_host or \
                parts.netloc.lower() == base_host.lower() else None
            if rt:
                F.add("canonical-redirects", "floor", "[V]",
                      f"Canonical {parts.path} would be redirected to {rt} (Cloudflare Pages drops .html and adds the "
                      "trailing slash to folders).", f"Use {rt} (SF4).", page=url)
            ip = internal_path(href, url, base_host) if (not parts.netloc or not base_host or
                                                          parts.netloc.lower() == (base_host or "").lower()) else None
            if ip is not None:
                target = page_key(site, ip)
                if target is None:
                    F.add("canonical-broken", "floor", "[V]", f"Canonical target {ip} does not exist in the build.",
                          "Point it at a real page (SF4).", page=url)
                else:
                    pg["canonical_key"] = target
                    if target != key and indexable:
                        F.add("canonical-not-self", "info", "[V]",
                              f"Canonical points to another page ({ip}); this page will usually not be indexed.",
                              page=url)

        # hreflang
        alts = [l for l in p.links("alternate") if l.get("hreflang")]
        if alts:
            entry = {}
            for l in alts:
                code = l.get("hreflang").strip()
                href = l.get("href", "").strip()
                if PREVIEW_HOST_RE.search(href):
                    F.add("preview-host-hreflang", "floor", "[V]", f"hreflang {code} points to a preview host: {href}",
                          "Use the production domain (SF2, SF6).", page=url)
                    continue
                if not HREFLANG_RE.match(code):
                    F.add("hreflang-bad-code", "floor", "[V]", f"hreflang '{code}' is not a valid language(-region) code.",
                          "Use ISO 639-1 language and optional ISO 3166-1 region, e.g. ta, hi-IN, en-GB (SF6).", page=url)
                else:
                    reg = code.split("-")[-1].lower() if "-" in code else None
                    if reg in BAD_REGIONS:
                        F.add("hreflang-bad-region", "floor", "[V]", f"hreflang '{code}': region {reg.upper()} is not ISO 3166-1.",
                              f"Use {BAD_REGIONS[reg]} (SF6).", page=url)
                if not urlsplit(href).scheme:
                    F.add("hreflang-relative", "floor", "[V]", f"hreflang href '{href}' is not absolute.",
                          "Use absolute URLs in hreflang (SF6).", page=url)
                ip = internal_path(href, url, base_host)
                if ip is None and urlsplit(href).netloc and base_host:
                    F.add("hreflang-other-host", "info", "[S]", f"hreflang {code} points to another host ({href}); not verified.",
                          page=url)
                    continue
                if ip is None:
                    ip = urlsplit(href).path or "/"
                tkey = page_key(site, ip)
                if tkey is None:
                    F.add("hreflang-target-missing", "floor", "[V]", f"hreflang {code} points to {ip}, which is not in the build.",
                          "Fix the URL or remove the entry (SF6).", page=url)
                else:
                    if code.lower() in entry and entry[code.lower()] != tkey:
                        F.add("hreflang-duplicate-code", "floor", "[V]", f"hreflang {code} is listed twice with different URLs.",
                              "One URL per language code (SF6).", page=url)
                    entry.setdefault(code.lower(), tkey)
            hreflang_map[key] = entry
            if key not in entry.values():
                F.add("hreflang-no-self", "floor", "[V]", "hreflang set does not include this page itself.",
                      "Each language version lists itself as well as the others (SF6).", page=url)
            if "x-default" not in entry:
                F.add("hreflang-no-x-default", "reflex", "[V]", "No x-default in the hreflang set.",
                      "Add x-default pointing at the language chooser or default version.", page=url)

        # links
        for a in p.find("a"):
            href = a.get("href")
            if href is None:
                if a.get("onclick"):
                    F.add("link-without-href", "reflex", "[V]", "<a> with onclick but no href; crawlers cannot follow it.",
                          "Use <a href=\"/path\">.", page=url)
                continue
            h = href.strip()
            low = h.lower()
            if low.startswith("tel:"):
                num = h[4:]
                if not num.startswith("+"):
                    F.add("tel-no-country-code", "floor", "[V]", f"tel: link '{h}' has no + country code.",
                          "Write tel:+91XXXXXXXXXX (SF9).", page=url)
                digits = re.sub(r"\D", "", num)
                if digits:
                    phones.setdefault(digits[-10:], set()).add(url)
                if " " in num:
                    F.add("tel-spaces", "reflex", "[S]", f"tel: link '{h}' contains spaces.", "Use + and digits, hyphens allowed.", page=url)
                continue
            if "wa.me/" in low:
                path = urlsplit(h if "//" in h else "https://" + h).path.strip("/")
                if path and not WA_PATH_RE.match(path):
                    F.add("whatsapp-link-format", "floor", "[V]", f"WhatsApp link '{h}' is malformed: wa.me needs the number as "
                          "digits only (country code, no +, spaces, dashes or leading 0), or a wa.me/message/ or wa.me/c/ link.",
                          "Write https://wa.me/91XXXXXXXXXX (SF9).", page=url)
                elif path and path.isdigit():
                    phones.setdefault(path[-10:], set()).add(url)
                continue
            ip = internal_path(h, url, base_host)
            if ip is None:
                if PREVIEW_HOST_RE.search(h):
                    F.add("preview-host-link", "reflex", "[V]", f"Link to a preview host: {h}", "Link the production URL.", page=url)
                continue
            tkey = page_key(site, ip)
            if tkey is None:
                F.add("broken-internal-link", "floor", "[V]", f"Internal link to {ip} has no file in the build.",
                      "Fix the link or add a redirect (SF5).", page=url)
                continue
            rt = redirect_target(site, ip)
            if rt:
                F.add("link-redirects", "reflex", "[V]", f"Internal link {ip} is answered with a redirect to {rt}.",
                      f"Link {rt} directly.", page=url)
            if tkey in inbound and tkey != key:
                inbound[tkey].add(key)
            if re.search(r"[A-Z_ ]", ip):
                F.add("url-shape", "reflex", "[V]", f"URL {ip} has capitals, underscores or spaces.",
                      "Lowercase, hyphen-separated URLs (site-structure.md).", page=url)

        for el in p.elements:
            if el.tag != "a" and el.get("onclick") and NAV_ONCLICK_RE.search(el.get("onclick")):
                F.add("js-navigation", "reflex", "[V]", f"<{el.tag} onclick> navigates; crawlers only follow <a href>.",
                      "Use a real link.", page=url)

        # images
        for img in p.find("img"):
            if "alt" not in img.attrs:
                F.add("img-alt-missing", "floor", "[V]", f"<img src=\"{img.get('src', '')[:80]}\"> has no alt attribute.",
                      "Add alt text, or alt=\"\" if decorative (SF8; content-accessibility.md).", page=url)

        # Open Graph
        if indexable:
            missing = [k for k in ("og:title", "og:description", "og:image") if not p.meta(k)]
            if missing:
                F.add("og-missing", "reflex", "[S]", "Missing " + ", ".join(missing) + ".",
                      "Set Open Graph title, description and image for link previews.", page=url)
            for k in ("og:url", "og:image"):
                v = p.meta(k)
                if v and PREVIEW_HOST_RE.search(v):
                    F.add("preview-host-og", "floor", "[V]", f"{k} points to a preview host: {v}",
                          "Use the production domain (SF2).", page=url)

        # JSON-LD
        for s in p.scripts:
            if s["attrs"].get("type", "").lower() != "application/ld+json":
                continue
            try:
                data = json.loads(s["text"])
            except Exception as e:
                F.add("jsonld-invalid", "floor", "[V]", f"JSON-LD does not parse: {e}",
                      "Fix the JSON; invalid structured data is ignored (SF10).", page=url)
                continue
            items = data if isinstance(data, list) else [data]
            flat = []
            for it in items:
                if isinstance(it, dict) and "@graph" in it:
                    flat += [g for g in it["@graph"] if isinstance(g, dict)]
                elif isinstance(it, dict):
                    flat.append(it)
            ctx_ok = any("@context" in it for it in items if isinstance(it, dict))
            if not ctx_ok:
                F.add("jsonld-no-context", "reflex", "[V]", "JSON-LD has no @context.", "Add \"@context\": \"https://schema.org\".", page=url)
            body_low = " ".join(" ".join(p.body_text).split()).lower()
            for it in flat:
                t = it.get("@type")
                tl = t if isinstance(t, list) else [t]
                if any(x in ("LocalBusiness", "Organization", "Corporation", "ProfessionalService", "HomeAndConstructionBusiness")
                       or (isinstance(x, str) and x.endswith("Business")) for x in tl) and \
                        ("aggregateRating" in it or "review" in it):
                    F.add("self-review-markup", "reflex", "[S]",
                          "Business markup carries its own aggregateRating or review (to confirm).",
                          "Reviews a business shows about itself earn no rich result; keep only real, permitted, visible "
                          "reviews and drop the markup if unsure (SF10, SF17).", page=url)
                if "FAQPage" in tl:
                    for q in (it.get("mainEntity") or []):
                        name = q.get("name", "") if isinstance(q, dict) else ""
                        if name and " ".join(name.split()).lower() not in body_low:
                            F.add("jsonld-not-visible", "reflex", "[V]",
                                  f"FAQ question '{name[:60]}' is in the markup but not in the page text (to confirm).",
                                  "Structured data must match visible content (SF10).", page=url)
                            break
                for phone in ([it.get("telephone")] if isinstance(it.get("telephone"), str) else []):
                    dg = re.sub(r"\D", "", phone)
                    if dg:
                        phones.setdefault(dg[-10:], set()).add(url)
                if not t:
                    F.add("jsonld-no-type", "reflex", "[V]", "A JSON-LD item has no @type.", page=url)
                ts = t if isinstance(t, list) else [t]
                for tt in ts:
                    if tt in ("FAQPage", "HowTo"):
                        F.add("jsonld-retired-rich-result", "info", "[V]",
                              f"{tt} markup no longer earns a Google rich result (FAQ ended 2026-05-07; HowTo earlier).",
                              "Harmless if true and visible; do not add it for search gains.", page=url)

        # size and JS shell
        if pg["size"] > TWO_MB:
            F.add("html-over-2mb", "floor", "[V]", f"HTML is {pg['size'] / 1048576:.1f} MB; Googlebot reads only the first 2 MB.",
                  "Move inline data, images or scripts out of the HTML.", page=url)
        words = p.word_count()
        has_js = any(s["attrs"].get("src") or s["attrs"].get("type") == "module" for s in p.scripts)
        body_links = [a for a in p.find("a") if a.get("href") and a.inside("body")]
        if indexable and has_js and words == 0 and not h1s and not body_links:
            F.add("server-html-empty", "floor", "[V]",
                  "The served HTML has no body text, no h1 and no links; the page depends on JavaScript to show anything.",
                  "Render title, h1, body text and <a href> navigation into the HTML the server sends (SF1).", page=url)
        elif indexable and has_js and words < 100:
            F.add("js-shell-suspect", "info", "[U]",
                  f"Only {words} words of body text in the served HTML, and the page loads scripts. It may be "
                  "rendered by JavaScript (to confirm).",
                  "Put title, meta, canonical, hreflang, h1, body text and <a href> links in the server HTML (SF1).", page=url)

    # duplicates
    for t, urls in titles.items():
        if len(urls) > 1:
            F.add("title-duplicate", "reflex", "[V]", f"Same title on {len(urls)} pages: {', '.join(urls[:5])}",
                  "Give each page a unique title.")
    for d, urls in descs.items():
        if len(urls) > 1:
            F.add("description-duplicate", "reflex", "[S]", f"Same description on {len(urls)} pages: {', '.join(urls[:5])}")

    # site-wide contact and privacy
    if len(phones) > 1:
        F.add("phone-numbers-differ", "reflex", "[S]",
              f"{len(phones)} different phone numbers across tel:, WhatsApp and markup: "
              + "; ".join(f"...{n[-4:]} on {len(v)} page(s)" for n, v in list(phones.items())[:5]) + " (to confirm).",
              "Use one number site-wide unless the owner runs separate lines on purpose (SF9).")
    if not privacy_linked:
        F.add("no-privacy-link", "reflex", "[S]", "No page links to a privacy notice.",
              "If the site collects any personal data (forms, analytics, cookies), add a privacy notice linked from the "
              "footer (SF18).")
    for u in forms_without_privacy:
        F.add("form-no-privacy-link", "floor", "[S]", "Page has a form that collects personal data but no link to the privacy notice.",
              "Link the privacy notice beside the form (SF18).", page=u)

    # hreflang reciprocity and cross-language canonical
    for key, entry in hreflang_map.items():
        for code, tkey in entry.items():
            if tkey == key or code == "x-default":
                continue
            back = hreflang_map.get(tkey, {})
            back_codes = [c for c, k2 in back.items() if k2 == key and c != "x-default"]
            if not back_codes:
                F.add("hreflang-not-reciprocal", "floor", "[V]",
                      f"{pages[key]['url']} lists {pages[tkey]['url']} ({code}), but that page does not link back under a "
                      "language code (an x-default return does not count).",
                      "Every page in a set lists every other, both ways (SF6).", page=pages[key]["url"])
            # language attribute should agree with the hreflang code
            lang = (pages[tkey]["p"].html_lang or "").lower()
            if lang and lang.split("-")[0] != code.split("-")[0]:
                F.add("hreflang-lang-mismatch", "floor", "[V]",
                      f"{pages[tkey]['url']} is listed as {code} but has lang=\"{lang}\".", page=pages[key]["url"])
    for key, pg in pages.items():
        ck = pg.get("canonical_key")
        if ck and ck != key and ck in pages:
            l1 = (pg["p"].html_lang or "").split("-")[0].lower()
            l2 = (pages[ck]["p"].html_lang or "").split("-")[0].lower()
            if l1 and l2 and l1 != l2:
                F.add("canonical-cross-language", "floor", "[V]",
                      f"Canonical of a {l1} page points to a {l2} page ({pages[ck]['url']}).",
                      "Each language version's canonical points to itself (SF6).", page=pg["url"])

    # site-wide noindex
    indexable_candidates = [k for k in pages if not is_404(pages[k])]
    if indexable_candidates and all(k in noindex_pages for k in indexable_candidates):
        F.add("noindex-sitewide", "floor", "[V]", "Every page carries noindex. Staging setting left on?",
              "Remove noindex from production pages (SF2).")
    for k in noindex_pages:
        if pages[k]["url"] == "/":
            F.add("noindex-home", "floor", "[V]", "The home page has noindex.", "Remove it (SF2).", page="/")

    # sitemap
    sm = os.path.join(site, "sitemap.xml")
    sitemap_keys = set()
    if os.path.isfile(sm):
        try:
            size = os.path.getsize(sm)
            tree = ET.parse(sm)
            locs = [e.text.strip() for e in tree.iter() if e.tag.endswith("loc") and e.text]
            is_index = tree.getroot().tag.endswith("sitemapindex")
            if len(locs) > 50000 or size > 50 * 1024 * 1024:
                F.add("sitemap-too-large", "floor", "[V]", "sitemap.xml exceeds 50,000 URLs or 50 MB.",
                      "Split it and use a sitemap index.", page="/sitemap.xml")
            for loc in locs:
                parts = urlsplit(loc)
                if PREVIEW_HOST_RE.search(loc):
                    F.add("preview-host-sitemap", "floor", "[V]", f"Sitemap lists a preview-host URL: {loc}",
                          "Use the production domain (SF2).", page="/sitemap.xml")
                    continue
                if not parts.scheme:
                    F.add("sitemap-relative-url", "floor", "[V]", f"Sitemap URL '{loc}' is not absolute.",
                          "Sitemaps need full absolute URLs.", page="/sitemap.xml")
                if base_host and parts.netloc and parts.netloc.lower() != base_host.lower():
                    F.add("sitemap-other-host", "floor", "[V]", f"Sitemap URL on another host: {loc}", page="/sitemap.xml")
                    continue
                if is_index:
                    continue
                tkey = page_key(site, parts.path or "/")
                if tkey is None:
                    F.add("sitemap-missing-page", "floor", "[V]", f"Sitemap lists {parts.path}, which is not in the build.",
                          "Remove it or fix the URL.", page="/sitemap.xml")
                    continue
                sitemap_keys.add(tkey)
                if tkey in noindex_pages:
                    F.add("sitemap-noindex-page", "floor", "[V]", f"Sitemap lists {parts.path}, which has noindex.",
                          "List only pages you want indexed (SF2).", page="/sitemap.xml")
                rt = redirect_target(site, parts.path or "/")
                if rt:
                    F.add("sitemap-redirects", "floor", "[V]", f"Sitemap URL {parts.path} would be redirected to {rt}.",
                          f"List {rt} (SF2).", page="/sitemap.xml")
            missing = [pages[k]["url"] for k in pages
                       if k not in sitemap_keys and k not in noindex_pages and not is_404(pages[k])
                       and pages[k].get("canonical_key", k) == k]
            if missing and not is_index:
                F.add("sitemap-omits-pages", "reflex", "[S]", f"{len(missing)} indexable page(s) not in sitemap.xml: "
                      + ", ".join(missing[:8]), "Add them, or noindex them if they should not rank.", page="/sitemap.xml")
        except ET.ParseError as e:
            F.add("sitemap-invalid", "floor", "[V]", f"sitemap.xml is not valid XML: {e}", page="/sitemap.xml")
    else:
        F.add("sitemap-missing", "reflex", "[V]", "No sitemap.xml.", "Generate one at build time and submit it in Search Console.")

    # orphans
    for k, srcs in inbound.items():
        pg = pages[k]
        if pg["url"] == "/" or is_404(pg) or k in noindex_pages:
            continue
        if not srcs:
            F.add("orphan-page", "reflex", "[V]", f"{pg['url']} has no inbound <a href> from any other page.",
                  "Link it from the nav, a hub or a related page.", page=pg["url"])

    return F.emit({"site": args.site_dir, "base_url": args.base_url, "pages": len(pages),
                   "crawler_policy": crawler_policy or "no robots.txt",
                   "crawler_policy_note": "Reported, not judged: allowing or blocking AI training crawlers is the owner's decision."})


if __name__ == "__main__":
    sys.exit(main())
