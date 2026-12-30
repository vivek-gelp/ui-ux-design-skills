#!/usr/bin/env python3
"""Static and optional live performance checks for a built website.

Usage:
  python3 perf_check.py SITE_DIR [--url https://example.com/] [--runs 3] [--psi]

Static checks read the built files and need no browser (references/performance.md):
unsized img/video/iframe, lazy-loaded or unprioritised first image, srcset
without sizes, CSS-only hero without preload, image bytes and formats, oversized
intrinsic width, @font-face font-display and formats, font preloads, @import,
same-script Indic unicode-range splits, render-blocking head scripts, blocking
stylesheets, third-party origins, live YouTube/Vimeo/maps iframes (no facade),
autoplay video without muted/playsinline, video poster/preload, unload
listeners, _headers limits and caching, page weight against the budget table.

Live (optional): --url measures lab LCP and CLS with Playwright under the
Lighthouse mobile profile (median of --runs); --psi calls the PageSpeed
Insights API when PSI_API_KEY is set. Missing tools give NOT MEASURED.
Exit 1 when a Floor rule fails.
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import re
import statistics
import struct
import sys
import urllib.parse
import urllib.request
from urllib.parse import urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import (INDIC_BLOCKS, SHARED_INDIC, Findings, font_faces, html_files, indic_scripts_in,  # noqa: E402
                     internal_path, parse_file, parse_unicode_range,
                     resolve_local, strip_css_comments, url_for)

KB = 1024
# Budgets from references/performance.md section 2 [S]; compressed bytes.
BUDGETS = {
    "service": {"html": 50, "css": 50, "js": 50, "lcp_img": 100, "page": 1024, "origins": 3},
    "article": {"html": 80, "css": 50, "js": 50, "lcp_img": 100, "page": 1536, "origins": 3},
    "home": {"html": 60, "css": 60, "js": 100, "lcp_img": 150, "page": 1536, "origins": 4},
}
EMBED_RE = re.compile(r"(youtube(-nocookie)?\.com/embed|player\.vimeo\.com|google\.[a-z.]+/maps/embed|maps\.google\.)", re.I)
HASHED_DIR_RE = re.compile(r"^/(assets|_astro|_next/static|static|build|dist)/", re.I)


def gz(b: bytes) -> int:
    return len(gzip.compress(b, 6))


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def image_size(path):
    """(width, height) from the file header for PNG, GIF, JPEG, WebP; None otherwise."""
    try:
        with open(path, "rb") as f:
            head = f.read(64 * 1024)
    except OSError:
        return None
    if head[:8] == b"\x89PNG\r\n\x1a\n" and len(head) >= 24:
        return struct.unpack(">II", head[16:24])
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", head[6:10])
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        chunk = head[12:16]
        if chunk == b"VP8X":
            w = int.from_bytes(head[24:27], "little") + 1
            h = int.from_bytes(head[27:30], "little") + 1
            return w, h
        if chunk == b"VP8 ":
            w, h = struct.unpack("<HH", head[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if chunk == b"VP8L":
            b = head[21:25]
            w = 1 + (((b[1] & 0x3F) << 8) | b[0])
            h = 1 + (((b[3] & 0xF) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
            return w, h
    if head[:2] == b"\xff\xd8":
        i = 2
        while i < len(head) - 9:
            if head[i] != 0xFF:
                i += 1
                continue
            marker = head[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                h, w = struct.unpack(">HH", head[i + 5:i + 9])
                return w, h
            seg = struct.unpack(">H", head[i + 2:i + 4])[0]
            i += 2 + seg
    try:  # AVIF and others, if Pillow happens to be installed
        from PIL import Image  # type: ignore
        with Image.open(path) as im:
            return im.size
    except Exception:
        return None


def page_type(url):
    if url == "/":
        return "home"
    if re.search(r"/(blog|news|articles?|posts?|docs?|guides?|learn|resources?|lessons?|courses?|tutorials?)/", url + "/"):
        return "article"
    return "service"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site_dir")
    ap.add_argument("--url", help="Live URL for lab LCP/CLS through Playwright")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--psi", action="store_true", help="Also query PageSpeed Insights (needs PSI_API_KEY)")
    args = ap.parse_args(argv)
    site = os.path.abspath(args.site_dir)
    F = Findings("perf_check")
    meta = {"site": args.site_dir, "pages": 0, "page_weights": {}, "live": None}
    if not os.path.isdir(site):
        F.nm(f"{args.site_dir} is not a directory")
        return F.emit(meta)

    files = html_files(site)
    meta["pages"] = len(files)
    css_cache, js_cache = {}, {}

    def local_css(path):
        if path not in css_cache:
            try:
                css_cache[path] = read_bytes(path).decode("utf-8", errors="replace")
            except OSError:
                css_cache[path] = ""
        return css_cache[path]

    all_css_text = ""
    for root, _, fs in os.walk(site):
        for f in fs:
            if f.endswith(".css"):
                all_css_text += local_css(os.path.join(root, f))
    def aspect_selectors_in(css_text):
        out = set()
        for m in re.finditer(r"([^{}]+)\{[^}]*aspect-ratio\s*:", strip_css_comments(css_text), re.I):
            for sel in m.group(1).split(","):
                sel = sel.strip()
                if sel and not sel.startswith("@"):
                    out.add(sel)
        return out

    site_aspect = aspect_selectors_in(all_css_text)

    def css_reserves_space(el, aspect_selectors):
        """True when an aspect-ratio rule plausibly targets this element (tag, class or id in its last compound)."""
        classes = set((el.get("class") or "").split())
        for sel in aspect_selectors:
            last = re.split(r"[\s>+~]+", sel)[-1]
            last = re.sub(r"::?[a-z-]+(\([^)]*\))?", "", last, flags=re.I)
            tag = re.match(r"^[a-z][a-z0-9]*", last, re.I)
            if tag and tag.group(0).lower() != el.tag:
                continue
            need_cls = set(re.findall(r"\.([\w-]+)", last))
            need_id = re.findall(r"#([\w-]+)", last)
            if need_cls <= classes and all(i == el.get("id") for i in need_id) and (tag or need_cls or need_id):
                return True
        return False

    # ---- site-wide JS: unload listeners --------------------------------
    for root, _, fs in os.walk(site):
        if "node_modules" in root:
            continue
        for f in fs:
            if f.endswith((".js", ".mjs")):
                p = os.path.join(root, f)
                try:
                    t = read_bytes(p).decode("utf-8", errors="replace")
                except OSError:
                    continue
                js_cache[os.path.normpath(p)] = t
                if re.search(r"addEventListener\(\s*['\"]unload['\"]|\bonunload\s*=", t):
                    F.add("unload-listener", "reflex", "[V]", f"{os.path.relpath(p, site)} listens for 'unload', which "
                          "disables the back/forward cache.", "Use 'pagehide' instead.", page="/" + os.path.relpath(p, site))

    # ---- fonts: faces from all CSS (inline + files) ----------------------
    def check_faces(faces, where):
        groups = {}
        for d in faces:
            fam = d.get("font-family", "").strip("'\" ").lower()
            key = (fam, d.get("font-weight", "400"), d.get("font-style", "normal"))
            disp = d.get("font-display", "").lower()
            if not disp:
                F.add("font-display-missing", "reflex", "[V]", f"@font-face '{fam}' has no font-display.",
                      "Use optional for body text, swap for display type; never block.", page=where)
            elif disp == "block":
                F.add("font-display-block", "reflex", "[S]", f"@font-face '{fam}' uses font-display: block.",
                      "Use optional or swap.", page=where)
            src = d.get("src", "")
            if src and "woff2" not in src.lower():
                F.add("font-not-woff2", "reflex", "[V]", f"@font-face '{fam}' has no woff2 source.", "Serve woff2 only.", page=where)
            if "unicode-range" in d:
                rr = parse_unicode_range(d["unicode-range"])
                for name, (lo, hi) in INDIC_BLOCKS.items():
                    if name.startswith("Vedic") or "Extended" in name or hi - lo != 0x7F:
                        continue
                    touches = any(a <= hi and b >= lo and not (SHARED_INDIC[0] <= a and b <= SHARED_INDIC[1]) for a, b in rr)
                    core = range(lo + 0x15, lo + 0x4E)  # consonants through the virama
                    if touches and not all(any(a <= c <= b for a, b in rr) for c in core):
                        F.add("indic-partial-script", "floor", "[V]",
                              f"@font-face '{fam}' covers only part of {name} ({d['unicode-range'][:60]}); "
                              "consonants, vowel signs and the virama must come from one file or conjuncts break.",
                              f"Ship all of {name} in one file; split only by script (SF13).", page=where)
                scripts = indic_scripts_in(rr)
                for s in scripts:
                    groups.setdefault((key, s), []).append(d["unicode-range"])
        for (key, script), ranges in groups.items():
            if len(ranges) > 1:
                F.add("indic-unicode-range-split", "floor", "[V]",
                      f"Font '{key[0]}' {key[1]} {key[2]} splits {script} across {len(ranges)} unicode-range files; "
                      "conjuncts and vowel signs can break.",
                      f"Ship all of {script} in one file; split only by script (SF13).", page=where)

    for root, _, fs in os.walk(site):
        for f in fs:
            if f.endswith(".css"):
                p = os.path.join(root, f)
                css = local_css(p)
                check_faces(font_faces(css), "/" + os.path.relpath(p, site))
                if re.search(r"@import\s+(url\()?['\"]?[^;]*font", strip_css_comments(css), re.I):
                    F.add("font-import", "reflex", "[V]", f"{os.path.relpath(p, site)} loads fonts with @import.",
                          "Declare @font-face in head CSS; self-host the files.", page="/" + os.path.relpath(p, site))

    # ---- _headers ---------------------------------------------------------
    hdr = os.path.join(site, "_headers")
    if os.path.isfile(hdr):
        rules, cur = [], None
        for n, line in enumerate(open(hdr, encoding="utf-8", errors="replace"), 1):
            if len(line.rstrip("\n")) > 2000:
                F.add("headers-line-too-long", "reflex", "[V]", f"_headers line {n} is over 2,000 characters; Pages ignores it.",
                      page="/_headers")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if not line[0].isspace():
                cur = {"path": line.strip(), "headers": []}
                rules.append(cur)
            elif cur is not None:
                cur["headers"].append(line.strip())
        if len(rules) > 100:
            F.add("headers-too-many-rules", "reflex", "[V]", f"_headers has {len(rules)} rules; Pages applies only 100.",
                  "Merge rules with wildcards.", page="/_headers")
        cc_rules = [r for r in rules if any(h.lower().startswith("cache-control:") for h in r["headers"])]
        for r in cc_rules:
            cc = " ".join(h for h in r["headers"] if h.lower().startswith("cache-control:")).lower()
            detached = any(h.replace(" ", "").lower() == "!cache-control" for h in r["headers"])
            if HASHED_DIR_RE.match(r["path"]) and "immutable" not in cc:
                F.add("hashed-assets-not-immutable", "reflex", "[V]", f"{r['path']} looks like hashed assets but is not cached "
                      "for a year as immutable.", "Cache-Control: public, max-age=31536000, immutable", page="/_headers")
            if r["path"] in ("/*", "/") and "no-store" in cc:
                F.add("html-no-store", "reflex", "[V]", "HTML is sent with no-store, which disables the back/forward cache.",
                      "Use no-cache for HTML.", page="/_headers")
            def covers(general, specific):
                g = general.split("://", 1)[-1]
                if g == specific:
                    return True
                if g.endswith("*"):
                    return specific.startswith(g[:-1])
                return False
            others = [o for o in cc_rules if o is not r and covers(o["path"], r["path"]) and o["path"] != r["path"]]
            same = [o for o in cc_rules if o is not r and o["path"] == r["path"]]
            if others and not detached:
                F.add("headers-cache-control-joined", "reflex", "[V]", f"{r['path']} sets Cache-Control while {others[0]['path']} also "
                      "does; Pages joins both values with a comma.", "Add '! Cache-Control' in the more specific rule first.",
                      page="/_headers")
            if same and rules.index(r) < rules.index(same[0]):
                F.add("headers-cache-control-joined", "reflex", "[V]", f"{r['path']} has two rules that both set Cache-Control; "
                      "Pages joins them.", "Merge them into one rule.", page="/_headers")
            if "immutable" in cc and not HASHED_DIR_RE.match(r["path"]) and r["path"] not in ("/*",):
                F.add("immutable-unhashed", "info", "[S]", f"{r['path']} is immutable; make sure those file names change on every "
                      "edit.", page="/_headers")
            if r["path"] in ("/*",) and "immutable" in cc:
                F.add("html-immutable", "reflex", "[S]", "Every file, HTML included, is cached as immutable; deploys will not show.",
                      "Keep HTML no-cache; immutable only for hashed assets.", page="/_headers")

    # ---- per page ---------------------------------------------------------
    for f in files:
        url = url_for(site, f)
        if os.path.basename(f).lower() == "404.html":
            continue
        try:
            p = parse_file(f)
        except Exception as e:  # pragma: no cover
            F.add("parse-error", "reflex", "[S]", str(e), page=url)
            continue
        ptype = page_type(url)
        budget = BUDGETS[ptype]
        html_b = read_bytes(f)
        weight = {"html": gz(html_b), "css": 0, "js": 0, "images": 0, "fonts": 0, "third_party_origins": 0}

        # inline CSS fonts
        inline_css = "\n".join(p.styles)
        check_faces(font_faces(inline_css), url)

        # stylesheets
        blocking_css = 0
        page_css_text = inline_css
        for l in p.links("stylesheet"):
            href = l.get("href", "")
            ip = internal_path(href, url, None)
            if ip:
                lf = resolve_local(site, ip)
                if lf:
                    b = read_bytes(lf)
                    weight["css"] += gz(b)
                    page_css_text += local_css(lf)
            if l.get("media", "all") in ("all", "screen", "") and "print" not in l.get("media", ""):
                blocking_css += 1
        if blocking_css > 2:
            F.add("blocking-stylesheets", "reflex", "[S]", f"{blocking_css} render-blocking stylesheets.",
                  "Inline critical CSS; load the rest without blocking (at most two).", page=url)
        inline_kb = len(inline_css.encode()) / KB
        if inline_kb > 14:
            F.add("inline-css-large", "finish", "[S]", f"Inline CSS is {inline_kb:.0f} KB; aim for about 14 KB of critical CSS.", page=url)

        # scripts
        origins = set()
        for s in p.scripts:
            a = s["attrs"]
            src = a.get("src")
            if src:
                parts = urlsplit(src)
                if parts.netloc:
                    origins.add(parts.netloc.lower())
                else:
                    lf = resolve_local(site, internal_path(src, url, None) or "")
                    if lf:
                        weight["js"] += gz(read_bytes(lf))
                if s["in_head"] and "defer" not in a and "async" not in a and a.get("type", "").lower() != "module":
                    F.add("render-blocking-script", "reflex", "[V]", f"<script src=\"{src[:80]}\"> in <head> blocks rendering.",
                          "Add defer (site scripts) or async (independent third-party tags).", page=url)
            elif s["text"].strip() and a.get("type", "text/javascript") in ("", "text/javascript", "module"):
                weight["js"] += gz(s["text"].encode())
        for l in p.find("link"):
            if "stylesheet" in l.get("rel", "") and urlsplit(l.get("href", "")).netloc:
                origins.add(urlsplit(l.get("href", "")).netloc.lower())

        # fonts referenced by this page's CSS
        font_files = set()
        for m in re.finditer(r"url\(\s*['\"]?([^'\")]+\.(?:woff2?|ttf|otf))", page_css_text, re.I):
            font_files.add(m.group(1))
        font_bytes, indic_page = 0, bool(indic_scripts_in(
            [r for d in font_faces(page_css_text) for r in parse_unicode_range(d.get("unicode-range", ""))]))
        for ff in font_files:
            if urlsplit(ff).netloc:
                origins.add(urlsplit(ff).netloc.lower())
                continue
            ip = internal_path(ff, url, None)
            lf = resolve_local(site, ip) if ip else None
            if lf is None:
                # relative to a stylesheet; search by basename as a fallback
                base = os.path.basename(ff)
                for root, _, fs in os.walk(site):
                    if base in fs:
                        lf = os.path.join(root, base)
                        break
            if lf:
                font_bytes += os.path.getsize(lf)
        weight["fonts"] = font_bytes
        fbudget = 200 if indic_page else 100
        if font_bytes > fbudget * KB:
            F.add("font-budget", "reflex", "[S]", f"Fonts referenced by this page total {font_bytes / KB:.0f} KB "
                  f"(budget {fbudget} KB{' with an Indic script' if indic_page else ''}).",
                  "Fewer weights; static weights; subset Latin.", page=url)

        preloads = [l for l in p.links("preload") if l.get("as") == "font"]
        if len(preloads) > 2:
            F.add("font-preloads-many", "reflex", "[V]", f"{len(preloads)} font preloads; preload only the one or two critical files.", page=url)
        for l in preloads:
            if "crossorigin" not in l.attrs:
                F.add("font-preload-no-crossorigin", "reflex", "[V]", f"Font preload {l.get('href')} lacks crossorigin; it will be "
                      "fetched twice.", "Add crossorigin.", page=url)
            if l.get("href") and os.path.basename(l.get("href")) not in page_css_text:
                F.add("font-preload-unused", "reflex", "[V]", f"Preloaded font {l.get('href')} is not referenced by this page's CSS.",
                      "Remove the preload.", page=url)

        # images
        imgs = p.find("img")
        first = None
        for el in p.elements:
            if el.tag in ("h2", "footer"):
                break
            if el.tag == "img" and not el.inside("nav", "footer"):
                if el.inside("header") and el.inside("a"):
                    continue  # the logo link
                w = el.get("width", "")
                if w.isdigit() and int(w) < 160:
                    continue  # logos and icons are rarely the LCP element
                first = el
                break
        if first is not None:
            if first.get("loading", "").lower() == "lazy":
                F.add("lcp-image-lazy", "floor", "[V]", f"The first content image ({first.get('src', '')[:80]}) is lazy-loaded; "
                      "it is the likely LCP element.", "Remove loading=lazy; add fetchpriority=\"high\" (SF11).", page=url)
            elif first.get("fetchpriority", "").lower() != "high":
                F.add("lcp-image-no-priority", "reflex", "[V]", "The first content image has no fetchpriority=\"high\".", page=url)
        else:
            hero_bg = re.search(r"\.hero[^{]*{[^}]*background(-image)?\s*:[^;}]*url\(", page_css_text, re.I)
            img_preload = [l for l in p.links("preload") if l.get("as") == "image"]
            if hero_bg and not img_preload:
                F.add("css-hero-no-preload", "reflex", "[V]", "The hero image is a CSS background with no preload; the browser "
                      "finds it late.", "Use an <img>, or <link rel=preload as=image fetchpriority=high>.", page=url)
        high = [i for i in imgs if i.get("fetchpriority", "").lower() == "high"]
        if len(high) > 2:
            F.add("fetchpriority-many", "reflex", "[V]", f"{len(high)} images have fetchpriority=high; keep it to one or two.", page=url)

        seen_imgs = set()
        for el in p.elements:
            if el.tag == "audio" and el.get("autoplay") is not None and el.get("muted") is None:
                F.add("autoplay-sound", "floor", "[V]", "An <audio> element autoplays.",
                      "Remove autoplay; let the visitor press play (SF14).", page=url)
            if el.tag not in ("img", "video", "iframe"):
                continue
            style = el.get("style", "")
            sized = (el.get("width") and el.get("height")) or "aspect-ratio" in style
            if el.tag == "iframe" and el.get("hidden") is not None:
                sized = True
            if not sized:
                if css_reserves_space(el, site_aspect | aspect_selectors_in(page_css_text)):
                    F.add("media-unsized-confirm", "reflex", "[V]",
                          f"<{el.tag} src=\"{el.get('src', '')[:60]}\"> has no width/height; site CSS uses aspect-ratio, "
                          "so confirm space is reserved (to confirm).", page=url)
                else:
                    F.add("media-unsized", "floor", "[V]", f"<{el.tag} src=\"{el.get('src', '')[:60]}\"> has no width and height "
                          "and no aspect-ratio: layout shift.", "Add width and height attributes (SF12).", page=url)
            if el.tag == "img":
                srcset = el.get("srcset", "")
                if re.search(r"\s\d+w\b", srcset) and not el.get("sizes"):
                    F.add("srcset-no-sizes", "reflex", "[V]", "srcset with w descriptors but no sizes; phones over-download.",
                          "Add sizes.", page=url)
                src = el.get("src", "")
                parts = urlsplit(src)
                if parts.netloc:
                    if el.get("loading") != "lazy":
                        origins.add(parts.netloc.lower())
                    continue
                ip = internal_path(src, url, None)
                lf = resolve_local(site, ip) if ip else None
                if not lf or lf in seen_imgs:
                    continue
                seen_imgs.add(lf)
                size = os.path.getsize(lf)
                weight["images"] += size
                kb = size / KB
                if kb > 1024:
                    F.add("image-huge", "reflex", "[S]", f"{src} is {kb / 1024:.1f} MB.", "Resize and compress (AVIF/WebP).", page=url)
                elif kb > 300:
                    F.add("image-heavy", "reflex", "[S]", f"{src} is {kb:.0f} KB (over 300 KB).", "Resize and compress.", page=url)
                if el is first and kb > budget["lcp_img"]:
                    F.add("lcp-image-budget", "reflex", "[S]", f"Likely LCP image is {kb:.0f} KB; budget {budget['lcp_img']} KB "
                          f"for a {ptype} page.", "Serve a smaller mobile variant via srcset.", page=url)
                ext = os.path.splitext(lf)[1].lower()
                in_picture = el.inside("picture")
                if ext in (".jpg", ".jpeg", ".png") and kb > 30 and not in_picture and ".avif" not in srcset and ".webp" not in srcset:
                    F.add("image-legacy-format", "reflex", "[V]", f"{src} is {ext[1:].upper()} with no AVIF/WebP alternative.",
                          "Use <picture> with AVIF then WebP sources.", page=url)
                dims = image_size(lf)
                w_attr = el.get("width", "")
                if dims and w_attr.isdigit() and int(w_attr) > 0 and dims[0] > 2.5 * int(w_attr) and not srcset:
                    F.add("image-oversized", "reflex", "[S]", f"{src} is {dims[0]} px wide for a {w_attr} px slot.",
                          "Resize, or provide srcset.", page=url)
            if el.tag == "iframe":
                src = el.get("src", "")
                if urlsplit(src).netloc and el.get("loading") != "lazy":
                    origins.add(urlsplit(src).netloc.lower())
                q = urllib.parse.parse_qs(urlsplit(src).query)
                if q.get("autoplay", ["0"])[0] == "1" and q.get("mute", q.get("muted", ["0"]))[0] not in ("1", "true"):
                    F.add("autoplay-sound", "floor", "[V]", f"Embedded player {src[:80]} autoplays with sound.",
                          "Remove autoplay=1, or add mute=1 (SF14).", page=url)
                if EMBED_RE.search(src):
                    F.add("embed-no-facade", "reflex", "[V]", f"Live embed {src[:80]} loads on page load.",
                          "Use a click-to-load facade (performance.md section 7).", page=url)
            if el.tag == "video":
                if el.get("autoplay") is not None:
                    if el.get("muted") is None:
                        F.add("autoplay-sound", "floor", "[V]", "A video autoplays without muted.",
                              "Add muted (and playsinline), or do not autoplay (SF14).", page=url)
                    if el.get("playsinline") is None:
                        F.add("autoplay-no-playsinline", "reflex", "[V]", "Autoplay video lacks playsinline.", page=url)
                else:
                    if el.get("poster") is None:
                        F.add("video-no-poster", "reflex", "[V]", "Video has no poster.", page=url)
                    if el.get("preload", "auto") != "none":
                        F.add("video-preload", "reflex", "[V]", "Video does not use preload=\"none\".", page=url)

        weight["third_party_origins"] = len(origins)
        if len(origins) > budget["origins"]:
            F.add("third-party-origins", "reflex", "[S]", f"{len(origins)} third-party origins at load ({', '.join(sorted(origins))}); "
                  f"budget {budget['origins']}.", "Remove or defer what does not earn its place.", page=url)
        for k in ("html", "css", "js"):
            if weight[k] > budget[k] * KB:
                F.add(f"{k}-budget", "reflex", "[S]", f"{k.upper()} is {weight[k] / KB:.0f} KB compressed; budget {budget[k]} KB "
                      f"for a {ptype} page.", page=url)
        total = weight["html"] + weight["css"] + weight["js"] + weight["images"] + weight["fonts"]
        if total > budget["page"] * KB:
            F.add("page-budget", "reflex", "[S]", f"Page weighs about {total / KB:.0f} KB (budget {budget['page']} KB for a {ptype} page).",
                  page=url)
        weight["total_kb"] = round(total / KB, 1)
        weight["type"] = ptype
        meta["page_weights"][url] = weight

    meta["note"] = ("Weights: HTML/CSS/JS gzip-estimated, images and fonts as stored; local files only. "
                    "Budgets are starting points [S], never gates.")

    # ---- live -------------------------------------------------------------
    if args.url:
        meta["live"] = live_measure(args.url, args.runs, F)
    else:
        F.nm("lab LCP/CLS (no --url given)")
    if args.psi:
        meta["psi"] = psi(args.url, F)
    return F.emit(meta)


OBSERVER_JS = """
window.__wd = {lcp: 0, lcpEl: null, cls: 0};
new PerformanceObserver(l => { for (const e of l.getEntries()) { window.__wd.lcp = e.startTime;
  const n = e.element; window.__wd.lcpEl = n ? (n.tagName + (n.id ? '#' + n.id : '') + (n.currentSrc ? ' ' + n.currentSrc : '')) : null; } })
  .observe({type: 'largest-contentful-paint', buffered: true});
let s = 0, w = 0, first = 0, last = 0;
new PerformanceObserver(l => { for (const e of l.getEntries()) { if (e.hadRecentInput) continue;
  if (s && (e.startTime - last > 1000 || e.startTime - first > 5000)) { w = Math.max(w, s); s = 0; }
  if (!s) first = e.startTime; s += e.value; last = e.startTime; window.__wd.cls = Math.max(w, s); } })
  .observe({type: 'layout-shift', buffered: true});
"""


def live_measure(url, runs, F):
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except ImportError:
        F.nm("lab LCP/CLS: Playwright is not installed (pip install playwright && playwright install chromium)")
        return None
    results = []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for _ in range(max(1, runs)):
                ctx = browser.new_context(viewport={"width": 412, "height": 823}, device_scale_factor=1.75,
                                          is_mobile=True, has_touch=True)
                page = ctx.new_page()
                cdp = ctx.new_cdp_session(page)
                cdp.send("Network.enable")
                cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": 562.5,
                                                               "downloadThroughput": 1.4744 * 1024 * 1024 / 8,
                                                               "uploadThroughput": 750 * 1024 / 8})
                cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
                page.add_init_script(OBSERVER_JS)
                page.goto(url, wait_until="load", timeout=90000)
                page.wait_for_timeout(3000)
                results.append(page.evaluate("window.__wd"))
                ctx.close()
            browser.close()
    except Exception as e:
        F.nm(f"lab LCP/CLS: browser run failed ({str(e).splitlines()[0][:120]})")
        return None
    lcp = statistics.median(r["lcp"] for r in results) / 1000
    cls = statistics.median(r["cls"] for r in results)
    out = {"kind": "lab", "profile": "Playwright, 412x823, 562.5 ms RTT, 1.47 Mbps, 4x CPU (DevTools Slow 4G applied)", "runs": len(results),
           "lcp_s": round(lcp, 2), "cls": round(cls, 3), "lcp_element": results[-1].get("lcpEl")}
    if lcp > 2.5:
        F.add("lab-lcp", "reflex", "[S]", f"Lab LCP {lcp:.2f} s (median of {len(results)}); target 2.5 s.", page=url)
    if cls > 0.05:
        F.add("lab-cls", "reflex", "[S]", f"Lab CLS {cls:.3f}; target 0.05 in the lab (0.1 in the field).", page=url)
    return out


def psi(url, F):
    key = os.environ.get("PSI_API_KEY")
    if not url:
        F.nm("PageSpeed Insights: --psi needs --url")
        return None
    if not key:
        F.nm("PageSpeed Insights: PSI_API_KEY not set (keyless calls are rate-limited)")
        return None
    q = urllib.parse.urlencode({"url": url, "strategy": "mobile", "key": key, "category": "performance"})
    try:
        with urllib.request.urlopen("https://www.googleapis.com/pagespeedonline/v5/runPagespeed?" + q, timeout=120) as r:
            data = json.load(r)
    except Exception as e:
        F.nm(f"PageSpeed Insights: request failed ({e})")
        return None
    field = (data.get("loadingExperience") or {}).get("metrics") or {}
    audits = (data.get("lighthouseResult") or {}).get("audits") or {}

    def p75(k):
        m = field.get(k)
        return {"p75": m.get("percentile"), "category": m.get("category")} if m else None

    out = {"field": {"LCP_ms": p75("LARGEST_CONTENTFUL_PAINT_MS"), "INP_ms": p75("INTERACTION_TO_NEXT_PAINT"),
                     "CLS_x100": p75("CUMULATIVE_LAYOUT_SHIFT_SCORE")} if field else "no field data yet",
           "lab": {k: audits.get(k, {}).get("displayValue") for k in
                   ("largest-contentful-paint", "cumulative-layout-shift", "total-blocking-time")},
           "lighthouse_version": (data.get("lighthouseResult") or {}).get("lighthouseVersion")}
    return out


if __name__ == "__main__":
    sys.exit(main())
