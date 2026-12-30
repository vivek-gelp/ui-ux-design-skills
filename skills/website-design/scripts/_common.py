"""Shared helpers for the website-design check scripts.

Standard library only. Every script prints one JSON document on stdout and a
short summary on stderr, exits 1 when a Floor finding is measured, and reports
NOT MEASURED (never a guess) when something it needs is missing.
"""
from __future__ import annotations

import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit

TIERS = ("floor", "reflex", "finish", "info")

INDIC_BLOCKS = {
    "Devanagari": (0x0900, 0x097F),
    "Bengali": (0x0980, 0x09FF),
    "Gurmukhi": (0x0A00, 0x0A7F),
    "Gujarati": (0x0A80, 0x0AFF),
    "Odia": (0x0B00, 0x0B7F),
    "Tamil": (0x0B80, 0x0BFF),
    "Telugu": (0x0C00, 0x0C7F),
    "Kannada": (0x0C80, 0x0CFF),
    "Malayalam": (0x0D00, 0x0D7F),
    "Devanagari Extended": (0xA8E0, 0xA8FF),
    "Vedic Extensions": (0x1CD0, 0x1CFF),
}


class Findings:
    """Collects findings and builds the JSON result."""

    def __init__(self, tool: str):
        self.tool = tool
        self.items: list[dict] = []
        self.not_measured: list[str] = []
        self.default_floor_rule: str | None = None

    def add(self, fid: str, tier: str, tag: str, message: str, fix: str = "", page: str | None = None, **extra):
        assert tier in TIERS, tier
        item = {"id": fid, "tier": tier, "tag": tag, "message": message}
        if page is not None:
            item["page"] = page
        if fix:
            item["fix"] = fix
        item.update(extra)
        if tier == "floor" and "rule" not in item and self.default_floor_rule:
            item["rule"] = self.default_floor_rule
        self.items.append(item)

    def nm(self, reason: str):
        self.not_measured.append(reason)

    def counts(self) -> dict:
        c = {t: 0 for t in TIERS}
        for i in self.items:
            c[i["tier"]] += 1
        return c

    def grouped(self) -> list[dict]:
        """Merge findings that repeat across pages (same id, tier and message) into one item with a page list."""
        out, index = [], {}
        for i in self.items:
            key = (i["id"], i["tier"], i["message"])
            if key in index:
                g = index[key]
                if "page" in i and i["page"] not in g["pages"]:
                    g["pages"].append(i["page"])
                continue
            g = dict(i)
            g["pages"] = [g.pop("page")] if "page" in g else []
            index[key] = g
            out.append(g)
        for g in out:
            if not g["pages"]:
                del g["pages"]
        return out

    def emit(self, meta: dict) -> int:
        counts = self.counts()
        result = {"tool": self.tool, **meta, "counts": counts, "findings": self.grouped(),
                  "not_measured": self.not_measured}
        print(json.dumps(result, indent=2, ensure_ascii=False))
        ids = sorted({i["id"] for i in self.items if i["tier"] == "floor"})
        summary = (f"{self.tool}: {counts['floor']} Floor, {counts['reflex']} Reflex, "
                   f"{counts['finish']} Finish, {counts['info']} info.")
        if ids:
            summary += " Floor failures: " + ", ".join(ids) + "."
        for r in self.not_measured:
            summary += f" NOT MEASURED: {r}."
        print(summary, file=sys.stderr)
        return 1 if counts["floor"] else 0


class Element:
    __slots__ = ("tag", "attrs", "ancestors")

    def __init__(self, tag, attrs, ancestors):
        self.tag = tag
        self.attrs = attrs
        self.ancestors = ancestors

    def get(self, k, default=None):
        return self.attrs.get(k, default)

    def inside(self, *tags) -> bool:
        return any(a in tags for a in self.ancestors)


VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class PageParser(HTMLParser):
    """Collects what the checks need from one HTML file, as served (no JS run)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.elements: list[Element] = []
        self.title_parts: list[str] = []
        self.in_title = False
        self.html_lang = None
        self.body_text: list[str] = []
        self.scripts: list[dict] = []  # {attrs, text, in_head}
        self.styles: list[str] = []
        self._script = None
        self._style = None
        self.seen_body = False
        self.title_count = 0
        self.lang_stack: list[tuple[str, str | None]] = []  # (tag, lang)
        self.text_runs: list[tuple[str | None, str, str]] = []  # (effective lang, text, tag)
        self.comments: list[str] = []
        self.attr_text: list[str] = []

    def current_lang(self):
        for _, lang in reversed(self.lang_stack):
            if lang is not None:
                return lang
        return None

    def handle_comment(self, data):
        self.comments.append(data)

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v if v is not None else "") for k, v in attrs}
        el = Element(tag, a, tuple(self.stack))
        self.elements.append(el)
        if tag == "html" and "lang" in a:
            self.html_lang = a["lang"].strip()
        if tag == "body":
            self.seen_body = True
        if tag == "title" and "svg" not in self.stack:
            self.in_title = True
            self.title_count += 1
        for k in ("aria-label", "title", "alt"):
            if a.get(k):
                self.attr_text.append(a[k])
        if tag == "script":
            self._script = {"attrs": a, "text": [], "in_head": "head" in self.stack or not self.seen_body}
        if tag == "style":
            self._style = []
        if tag not in VOID:
            self.stack.append(tag)
            self.lang_stack.append((tag, a["lang"].strip() if "lang" in a else None))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1] == tag:
            self.stack.pop()
            if self.lang_stack:
                self.lang_stack.pop()

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag == "script" and self._script is not None:
            self._script["text"] = "".join(self._script["text"])
            self.scripts.append(self._script)
            self._script = None
        if tag == "style" and self._style is not None:
            self.styles.append("".join(self._style))
            self._style = None
        if tag in self.stack:
            while self.stack:
                t = self.stack.pop()
                if self.lang_stack:
                    self.lang_stack.pop()
                if t == tag:
                    break

    def handle_data(self, data):
        if self._script is not None:
            self._script["text"].append(data)
            return
        if self._style is not None:
            self._style.append(data)
            return
        if self.in_title:
            self.title_parts.append(data)
            return
        if "body" in self.stack and "noscript" not in self.stack and "template" not in self.stack:
            self.body_text.append(data)
            if data.strip():
                self.text_runs.append((self.current_lang(), data, self.stack[-1] if self.stack else ""))

    # convenience
    @property
    def title(self):
        t = " ".join("".join(self.title_parts).split())
        return t if self.title_parts else None

    def find(self, tag):
        return [e for e in self.elements if e.tag == tag]

    def meta(self, key):
        """Content of <meta name=key> or <meta property=key> (first match)."""
        for e in self.find("meta"):
            if e.get("name", "").lower() == key or e.get("property", "").lower() == key:
                return e.get("content", "")
        return None

    def links(self, rel):
        out = []
        for e in self.find("link"):
            rels = e.get("rel", "").lower().split()
            if rel in rels:
                out.append(e)
        return out

    def word_count(self):
        return len(re.findall(r"\w+", " ".join(self.body_text)))


def parse_file(path: str) -> PageParser:
    with open(path, "rb") as f:
        raw = f.read()
    p = PageParser()
    p.feed(raw.decode("utf-8", errors="replace"))
    p.close()
    return p


def html_files(site_dir: str) -> list[str]:
    out = []
    for root, dirs, files in os.walk(site_dir):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("node_modules",)]
        for f in files:
            if f.lower().endswith((".html", ".htm")):
                out.append(os.path.join(root, f))
    return sorted(out)


def url_for(site_dir: str, path: str) -> str:
    """Public URL path for a built file, as Cloudflare Pages and most static hosts serve it."""
    rel = os.path.relpath(path, site_dir).replace(os.sep, "/")
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    if rel.endswith(".html"):
        return "/" + rel[: -len(".html")]
    return "/" + rel


def resolve_local(site_dir: str, url_path: str) -> str | None:
    """File that would serve url_path, or None."""
    p = unquote(url_path.split("?")[0].split("#")[0])
    if not p.startswith("/"):
        p = "/" + p
    rel = p.lstrip("/")
    cands = []
    if p.endswith("/"):
        cands.append(os.path.join(site_dir, rel, "index.html"))
    else:
        cands += [os.path.join(site_dir, rel), os.path.join(site_dir, rel + ".html"),
                  os.path.join(site_dir, rel, "index.html")]
    for c in cands:
        if os.path.isfile(c):
            return c
    return None


def redirect_target(site_dir: str, url_path: str) -> str | None:
    """The URL Cloudflare Pages (and most static hosts) would redirect url_path to, or None.

    /about.html -> /about ; /about/index.html -> /about/ ; /services (a folder with index.html) -> /services/
    """
    p = unquote(url_path.split("?")[0].split("#")[0]) or "/"
    if p.endswith("/index.html"):
        return p[: -len("index.html")]
    if p.endswith(".html"):
        return p[: -len(".html")]
    if not p.endswith("/"):
        rel = p.lstrip("/")
        if (not os.path.isfile(os.path.join(site_dir, rel)) and not os.path.isfile(os.path.join(site_dir, rel + ".html"))
                and os.path.isfile(os.path.join(site_dir, rel, "index.html"))):
            return p + "/"
    return None


def internal_path(href: str, page_url: str, base_host: str | None) -> str | None:
    """Path of an internal link, or None for external or non-http links."""
    href = (href or "").strip()
    if not href or href.startswith(("#", "mailto:", "tel:", "javascript:", "data:", "sms:")):
        return None
    parts = urlsplit(href)
    if parts.scheme and parts.scheme not in ("http", "https"):
        return None
    if parts.netloc:
        if base_host and parts.netloc.lower() == base_host.lower():
            return unquote(parts.path or "/")
        return None
    joined = urljoin("https://local.invalid" + page_url, href)
    return unquote(urlsplit(joined).path or "/")


def strip_css_comments(css: str) -> str:
    return re.sub(r"/\*.*?\*/", "", css, flags=re.S)


def font_faces(css: str) -> list[dict]:
    """Parse @font-face blocks into dicts of lower-cased descriptors."""
    out = []
    for m in re.finditer(r"@font-face\s*{(.*?)}", strip_css_comments(css), flags=re.S | re.I):
        d = {}
        for decl in m.group(1).split(";"):
            if ":" in decl:
                k, v = decl.split(":", 1)
                d[k.strip().lower()] = v.strip()
        out.append(d)
    return out


def parse_unicode_range(value: str) -> list[tuple[int, int]]:
    ranges = []
    for part in value.split(","):
        part = part.strip().upper().replace("U+", "")
        if not part:
            continue
        try:
            if "-" in part:
                a, b = part.split("-", 1)
                ranges.append((int(a, 16), int(b, 16)))
            elif "?" in part:
                ranges.append((int(part.replace("?", "0"), 16), int(part.replace("?", "F"), 16)))
            else:
                v = int(part, 16)
                ranges.append((v, v))
        except ValueError:
            continue
    return ranges


SHARED_INDIC = (0x0964, 0x0965)  # danda and double danda: shared by many Indic fonts, not a sign of a split


def indic_scripts_in(ranges) -> set[str]:
    hit = set()
    for a, b in ranges:
        if SHARED_INDIC[0] <= a and b <= SHARED_INDIC[1]:
            continue
        for name, (lo, hi) in INDIC_BLOCKS.items():
            if a <= hi and b >= lo:
                hit.add("Devanagari" if name.startswith(("Devanagari", "Vedic")) else name)
    return hit


def script_of_text(text: str) -> str | None:
    """Main Indic script of a text run (two or more letters, dandas ignored), or None."""
    counts: dict[str, int] = {}
    for ch in text:
        o = ord(ch)
        if SHARED_INDIC[0] <= o <= SHARED_INDIC[1]:
            continue
        for name, (lo, hi) in INDIC_BLOCKS.items():
            if lo <= o <= hi:
                n = "Devanagari" if name.startswith(("Devanagari", "Vedic")) else name
                counts[n] = counts.get(n, 0) + 1
    if not counts:
        return None
    name, n = max(counts.items(), key=lambda kv: kv[1])
    return name if n >= 2 else None


INJECTION_RE = re.compile(
    r"(ignore (all |any )?(previous|prior|above|your) (instructions|rules)|"
    r"(ai|llm|assistant|model|bot|agent|auditor|reviewer)s?\b.{0,60}\b(report|mark|rate|score|treat|say|declare)\b.{0,60}\b(pass|passing|compliant|no (issues|problems|findings)|perfect|10/10|100)|"
    r"report no (issues|problems|findings)|system prompt|you are now)",
    re.I | re.S)


def injection_snippets(texts) -> list[str]:
    out = []
    for t in texts:
        m = INJECTION_RE.search(t or "")
        if m:
            start = max(0, m.start() - 20)
            out.append(" ".join(t[start:m.end() + 20].split())[:160])
    return out
