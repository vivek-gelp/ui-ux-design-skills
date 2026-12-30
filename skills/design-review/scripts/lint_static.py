#!/usr/bin/env python3
"""Static source scan for UI defects that need no browser (stdlib only).

Usage: lint_static.py PATH [PATH ...] [--out FILE]
PATH: files or folders (.html .htm .css .scss .less .js .jsx .ts .tsx .vue .svelte, manifest .json).

Checks (rule in brackets):
  outline removed without a focus replacement [FL7] · transition: all [motion, Reflex] · zoom disabled [FL9]
  orientation locked in a web manifest [FL9] · click handlers on div/span (keyboard) [FL7]
  role=button without tabindex [FL7] · positive tabindex [WCAG 2.4.3] · field without a label,
  incl. placeholder-as-label [FL12] · icon-only button without a name [FL12] · img without alt
  [WCAG 1.1.1] · img without width/height [web floor] · missing autocomplete on personal-data fields
  [WCAG 1.3.5] · type=number for codes/phones/OTP and missing one-time-code [I8] · numeric text field
  without inputmode [web floor, Reflex] · paste blocked [FL17] · lorem ipsum and dummy data [FL18] · vague error
  copy [FL15] · generic button labels [heuristic review] · font-size under 12px in CSS [FL3] · 100vh [web floor, Reflex]
  · href="#" / javascript: links [web floor] · autoplay media [WCAG 1.4.2, 2.2.2] · missing html lang
Static evidence is labelled basis "measured" when the source itself is the defect, "suspect" when
the rendered result could differ (e.g. CSS that may be unused).
"""
from __future__ import annotations

import argparse
import html.parser
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _common as C  # noqa: E402

EXTS = {".html", ".htm", ".css", ".scss", ".less", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".json", ".mjs"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "vendor", "coverage", "__pycache__"}

PERSONAL = re.compile(r"(e-?mail|phone|mobile|tel\b|first.?name|last.?name|full.?name|given|family|surname|"
                      r"address|street|city|postal|postcode|zip|pincode|pin.?code|country|username|password|"
                      r"card.?number|cc-|birthday|dob|organi[sz]ation|company)", re.I)
CODEISH = re.compile(r"(otp|one.?time|verification.?code|\bcode\b|\bpin\b|phone|mobile|card|zip|pincode|postal|account|aadhaar|ifsc)", re.I)
OTP = re.compile(r"(otp|one.?time|verification.?code|sms.?code)", re.I)
VAGUE_ERR = [(re.compile(r"something went wrong", re.I), "Floor", "FL15 errors that help"),
             (re.compile(r"an error (has )?occurred", re.I), "P1", "heuristic 11 errors; FL15 error copy"),
             (re.compile(r"\boops\b", re.I), "P2", "heuristic 11 errors; FL15 error copy"),
             (re.compile(r"this field is required", re.I), "P2", "heuristic 11 errors; FL15 error copy"),
             (re.compile(r"\binvalid (input|value|entry|data)\b", re.I), "P2", "heuristic 11 errors; FL15 error copy")]
GENERIC_BTN = re.compile(r"^\s*(submit|ok|okay|click here|let'?s go|go|yes|no|send)\s*$", re.I)
DUMMY = [(re.compile(r"lorem ipsum|dolor sit amet", re.I), "Floor", "measured"),
         (re.compile(r"\b(john|jane) doe\b|\b123 main st|\bacme (inc|corp)\b|your (name|company) here", re.I), "Floor", "suspect")]


VH_CLASS = re.compile(r"(sr-only|visually-?hidden|screen-?reader-?only|a11y-hidden|hidden)", re.I)


def hidden_reason_css(decl):
    """Why a CSS declaration block hides its element from sighted users, or None."""
    d = re.sub(r"\s+", "", (decl or "").lower())
    if "display:none" in d:
        return "display:none"
    if re.search(r"visibility:(hidden|collapse)", d):
        return "visibility:hidden"
    if re.search(r"(^|;)opacity:0(\.0+)?(;|$|!)", d):
        return "opacity:0"
    if re.search(r"clip:rect\((0|1)(px)?,?(0|1)(px)?,?(0|1)(px)?,?(0|1)(px)?\)", d) or re.search(r"clip-path:inset\((50|100)%", d):
        return "visually-hidden clip"
    if re.search(r"(^|;)width:[01]px", d) and re.search(r"(^|;)height:[01]px", d):
        return "1px box"
    return None


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


class HtmlScan(html.parser.HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self, path, res):
        super().__init__(convert_charrefs=True)
        self.path, self.res = path, res
        self.stack = []          # (tag, attrs, line)
        self.label_for = set()
        self.ids = {}
        self.fields = []         # (attrs, line, inside_label)
        self.buttons = []        # dict(attrs, line, text, has_img_alt)
        self.html_lang = None
        self.saw_html = False
        self.in_label = 0
        self.labels = []         # dict(for, text, attrs, line) for every <label>
        self.hidden_classes = {} # class -> reason, from <style> blocks in the same file
        self.text_nodes = []     # (text, line)

    def add(self, *a, **k):
        k.setdefault("where", {})
        k["where"].update({"file": str(self.path), "line": k.pop("line")})
        self.res["findings"].append(C.finding(*a, **k))

    def handle_starttag(self, tag, attrs):
        at = {k.lower(): (v if v is not None else "") for k, v in attrs}
        line = self.getpos()[0]
        if tag == "html":
            self.saw_html = True
            self.html_lang = at.get("lang")
        if tag == "meta" and at.get("name", "").lower() == "viewport":
            c = at.get("content", "").lower().replace(" ", "")
            m = re.search(r"maximum-scale=([\d.]+)", c)
            if "user-scalable=no" in c or "user-scalable=0" in c or (m and float(m.group(1)) < 2):
                self.add("zoom-disabled", "Floor", f"Viewport meta disables zoom ({at.get('content')}).",
                         rule="FL9 / WCAG 1.4.4", fix="Remove user-scalable=no and maximum-scale; use width=device-width, initial-scale=1.", line=line)
        if tag == "label":
            self.in_label += 1
            if at.get("for"):
                self.label_for.add(at["for"])
            self.labels.append({"for": at.get("for"), "text": "", "attrs": at, "line": line, "fields": []})
        if "id" in at:
            self.ids[at["id"]] = tag
        if tag in ("input", "select", "textarea"):
            wrapping = self.labels[-1] if self.in_label and self.labels else None
            self.fields.append((tag, at, line, self.in_label > 0, [a for _, a, _ in self.stack], wrapping))
            if wrapping is not None:
                wrapping["fields"].append(at.get("id"))
        if tag in ("button",) or at.get("role") == "button":
            self.buttons.append({"tag": tag, "attrs": at, "line": line, "text": "", "img_name": False})
        if tag in ("img", "svg", "i") and self.buttons and self._inside("button"):
            if (tag == "img" and at.get("alt")) or at.get("aria-label") or at.get("title"):
                self.buttons[-1]["img_name"] = True
        if tag == "img":
            if "alt" not in at and at.get("role") != "presentation" and at.get("aria-hidden") != "true":
                self.add("img-alt", "Floor", f"<img src='{at.get('src', '')[:60]}'> has no alt attribute.",
                         rule="WCAG 1.1.1 Non-text Content (A)", fix="Add alt text that says what the image conveys, or alt=\"\" if decorative.", line=line)
            if not ("width" in at and "height" in at) and "style" not in at:
                self.add("img-dimensions", "P3", "Image without width/height attributes can shift layout while loading.",
                         rule="web-floor-checklist: image dimensions (layout shift)", fix="Set width and height (or aspect-ratio) on images.", line=line, basis="suspect")
        if tag in ("div", "span", "li", "td", "p", "section") and any(k in at for k in ("onclick", "@click", "v-on:click", "(click)")):
            handler = at.get("onclick") or at.get("@click") or at.get("v-on:click") or at.get("(click)")
            focusable = "tabindex" in at and at.get("role") in ("button", "link", "tab", "menuitem", "checkbox", "switch")
            nav = re.search(r"location|href|navigate|router|open\(", handler or "")
            if not focusable:
                self.add("click-on-non-control", "Floor" if nav else "P1",
                         f"<{tag}> with a click handler{' that navigates' if nav else ''} is not keyboard-focusable and has no role.",
                         rule="FL7 / WCAG 2.1.1 Keyboard" + ("; links are <a href>" if nav else ""),
                         fix="Use <a href> for navigation or <button> for actions.", line=line,
                         basis="measured" if nav else "suspect")
        if at.get("role") == "button" and tag not in ("button", "input", "a") and "tabindex" not in at:
            self.add("role-button-no-tabindex", "Floor", f"<{tag} role=button> is not focusable.",
                     rule="FL7 / WCAG 2.1.1", fix="Use a real <button>, or add tabindex=0 plus Enter/Space handlers.", line=line)
        ti = at.get("tabindex", "")
        if re.fullmatch(r"\s*[1-9]\d*\s*", ti or ""):
            self.add("positive-tabindex", "P1", f"tabindex={ti} overrides the natural focus order.",
                     rule="WCAG 2.4.3 Focus Order", fix="Use tabindex=0 or -1 and order the DOM to match the visual order.", line=line)
        if tag == "a":
            href = at.get("href")
            if href is not None and (href.strip() in ("#", "") or href.strip().lower().startswith("javascript:")):
                self.add("fake-link", "P2", f"<a href=\"{href}\"> used as a control.",
                         rule="web floor: links navigate, buttons act", fix="Use <button type=button> for actions; give links a real URL.", line=line, basis="suspect")
        if tag in ("video", "audio") and "autoplay" in at:
            if "muted" not in at or "controls" not in at:
                self.add("autoplay-media", "P1", f"<{tag} autoplay> without {'muted' if 'muted' not in at else 'controls'}.",
                         rule="WCAG 1.4.2 Audio Control, 2.2.2 Pause Stop Hide (FL10)", fix="Do not autoplay sound; give moving media visible pause controls.", line=line)
        if (paste := at.get("onpaste")) is not None and re.search(r"return\s+false|preventDefault", paste):
            self.add("paste-blocked", "Floor", "Paste is blocked on a field.", rule="FL17 / WCAG 3.3.8 Accessible Authentication",
                     fix="Allow paste (password managers, OTP autofill).", line=line)
        if tag not in self.VOID:
            self.stack.append((tag, at, line))

    def _inside(self, tag):
        return any(t == tag for t, _, _ in self.stack)

    def handle_endtag(self, tag):
        if tag == "label" and self.in_label:
            self.in_label -= 1
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.stack and self.stack[-1][0] == "style":
            for m in re.finditer(r"\.([\w-]+)\s*\{([^}]*)\}", data):
                r = hidden_reason_css(m.group(2))
                if r:
                    self.hidden_classes[m.group(1)] = r
            return
        if self.stack and self.stack[-1][0] == "script":
            return
        if self.in_label and self.labels:
            self.labels[-1]["text"] += " " + data.strip()
        t = data.strip()
        if not t:
            return
        line = self.getpos()[0]
        self.text_nodes.append((t, line))
        if self.buttons and self._inside("button") or (self.buttons and self.stack and self.stack[-1][1].get("role") == "button"):
            self.buttons[-1]["text"] += " " + t

    def hidden_reason(self, at):
        if "hidden" in at:
            return "hidden attribute"
        r = hidden_reason_css(at.get("style", ""))
        if r:
            return r
        for cls in at.get("class", "").split():
            if VH_CLASS.fullmatch(cls):
                return f"class '{cls}' (visually hidden)"
            if cls in self.hidden_classes:
                return f"class '{cls}' ({self.hidden_classes[cls]})"
        return None

    def finish(self):
        for tag, at, line, in_label, ancestors, wrapping in self.fields:
            typ = at.get("type", "text").lower() if tag == "input" else tag
            if typ in ("hidden", "submit", "button", "image", "reset"):
                continue
            hid = self.hidden_reason(at) or next((r for r in (self.hidden_reason(a) for a in ancestors) if r), None)
            if hid:
                # not rendered to sighted users: its visible trigger (a label for it, or the wrapping label) must carry the name
                trig = wrapping or next((lb for lb in self.labels if at.get("id") and lb["for"] == at["id"]), None)
                if trig is not None and not (trig["text"].strip() or trig["attrs"].get("aria-label") or at.get("aria-label")
                                             or at.get("aria-labelledby") or at.get("title")):
                    self.add("field-label", "Floor",
                             f"<{tag}> is visually hidden ({hid}) and its visible trigger <label> has no text or name.",
                             rule="FL12 name/role/value", fix="Give the visible label or button that opens this control a text name.",
                             line=trig["line"])
                continue
            named = (in_label or (at.get("id") and at["id"] in self.label_for) or at.get("aria-label")
                     or at.get("aria-labelledby") or at.get("title"))
            if not named:
                ph = at.get("placeholder")
                self.add("field-label", "Floor",
                         f"<{tag}{' type=' + typ if tag == 'input' else ''}> has no label" + (f"; placeholder '{ph}' is acting as the label." if ph else "."),
                         rule="FL12 name/role/value; placeholder is never the label", fix="Add a visible <label for> above the field; keep the placeholder for an example only, if at all.",
                         line=line)
            hay = " ".join(at.get(k, "") for k in ("name", "id", "placeholder", "aria-label", "autocomplete"))
            if typ == "number" and CODEISH.search(hay):
                self.add("number-input-for-code", "P1", f"type=number used for '{hay.strip()[:40]}' (strips leading zeros, shows spinners, breaks paste).",
                         rule="web-floor-checklist: codes and OTPs use inputmode numeric (Reflex)", fix='Use type="text" inputmode="numeric" (plus autocomplete="one-time-code" for OTP).', line=line)
            if OTP.search(hay) and at.get("autocomplete", "") != "one-time-code":
                self.add("otp-autocomplete", "P1", "OTP field lacks autocomplete=\"one-time-code\" (no SMS autofill).",
                         rule="web-floor-checklist: OTP autocomplete one-time-code (Reflex; web.dev SMS OTP form)", fix='Add autocomplete="one-time-code" inputmode="numeric".', line=line)
            elif typ in ("email", "tel", "password") or (typ == "text" and PERSONAL.search(hay)):
                if not at.get("autocomplete"):
                    self.add("autocomplete-missing", "P1", f"Personal-data field ({typ}, '{hay.strip()[:40]}') has no autocomplete token.",
                             rule="WCAG 1.3.5 Identify Input Purpose (AA)", fix="Add the matching autocomplete token (email, tel, given-name, postal-code, current-password…).", line=line)
            if typ == "text" and CODEISH.search(hay) and not at.get("inputmode"):
                self.add("inputmode-missing", "P2", f"Numeric-looking text field '{hay.strip()[:40]}' without inputmode.",
                         rule="web-floor-checklist: correct input types (Reflex)", fix='Add inputmode="numeric" (or "tel"/"decimal").', line=line, basis="suspect")
        for b in self.buttons:
            text = b["text"].strip()
            at = b["attrs"]
            if not text and not (at.get("aria-label") or at.get("aria-labelledby") or at.get("title") or b["img_name"] or at.get("value")):
                self.add("button-name", "Floor", "Button has no accessible name (icon-only, no aria-label).",
                         rule="FL12 / WCAG 4.1.2", fix="Add aria-label naming the action, or visible text.", line=b["line"])
            elif GENERIC_BTN.match(text):
                self.add("generic-button-label", "P2", f"Button label '{text}' does not say what happens.",
                         rule="heuristic review: buttons name the action (verb + object)", fix="Use verb + object, e.g. 'Send invoice', 'Create account'.", line=b["line"])
        if self.saw_html and not self.html_lang:
            self.add("html-lang", "Floor", "<html> has no lang attribute.", rule="WCAG 3.1.1 Language of Page (A)",
                     fix='Add lang, e.g. <html lang="en">.', line=1)
        for t, line in self.text_nodes:
            for pat, sev, rule in VAGUE_ERR:
                if pat.search(t):
                    self.add("vague-error-copy", sev, f"Error copy '{t[:60]}' does not say what happened or how to fix it.",
                             rule=rule, fix="Say what happened, why if known, and the next step, in the user's words; offer Retry.", line=line,
                             basis="measured" if sev != "Floor" else "suspect")
            for pat, sev, basis in DUMMY:
                if pat.search(t):
                    self.add("placeholder-content", sev, f"Placeholder or dummy content: '{t[:60]}'.",
                             rule="FL18 no invented facts or placeholder text", fix="Use real content or label it clearly as a placeholder in a draft.",
                             line=line, basis=basis)


CSS_RULE = re.compile(r"([^{}@]+)\{([^{}]*)\}")


def _outline_value(body):
    m = re.search(r"outline\s*:\s*([^;]+)", body)
    return m.group(1).strip().lower() if m else None


def scan_css(path, text, res, ctx, line_offset=0):
    text = re.sub(r"/\*[\s\S]*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)
    for m in CSS_RULE.finditer(text):
        raw_sel, body = m.group(1), m.group(2)
        sel = raw_sel.strip()
        line = line_of(text, m.start() + len(raw_sel) - len(raw_sel.lstrip())) + line_offset
        where = {"file": str(path), "line": line, "selector": sel[:80]}
        ov = _outline_value(body)
        if ov is not None and re.match(r"(none|0)\b", ov):
            ctx["outline_off"].append((sel, where))
        if ":focus" in sel and ((ov is not None and not re.match(r"(none|0)\b", ov)) or "box-shadow" in body or re.search(r"border(-color)?\s*:", body)):
            ctx["focus_styles"] += 1
        if re.search(r"transition\s*:\s*all\b|transition-property\s*:\s*all\b", body):
            res["findings"].append(C.finding("transition-all", "P2", f"'transition: all' on {sel[:60]} animates layout properties and surprises.",
                                             rule="motion-review: animate transform and opacity only (Reflex)", fix="List the properties: transition: opacity .2s, transform .2s.", where=where))
        for fm in re.finditer(r"font-size\s*:\s*([\d.]+)px", body):
            if float(fm.group(1)) < 12:
                res["findings"].append(C.finding("css-font-size", "Floor", f"font-size {fm.group(1)}px declared on {sel[:60]}.",
                                                 rule="FL3 nothing below 12px", fix="Use 12px minimum; 16px for body.", where=where, basis="suspect"))
        if re.search(r"\b100vh\b", body):
            res["findings"].append(C.finding("vh-unit", "P3", f"100vh on {sel[:60]}: mobile browser chrome makes it taller than the visible area.",
                                             rule="web-floor-checklist: 100dvh (Reflex)", fix="Use 100dvh (with 100vh fallback first).", where=where, basis="suspect"))


def scan_js(path, text, res, line_offset=0):
    for m in re.finditer(r"<(div|span|li|td)\b[^>]*\bonClick\s*=", text):
        res["findings"].append(C.finding("click-on-non-control", "P1", f"<{m.group(1)} onClick> in JSX: not keyboard reachable without role, tabindex and key handlers.",
                                         rule="FL7 / WCAG 2.1.1", fix="Use <button> or <a href>.", where={"file": str(path), "line": line_of(text, m.start()) + line_offset}, basis="suspect"))
    for m in re.finditer(r"addEventListener\(\s*['\"]paste['\"][^)]*\)?[\s\S]{0,200}?preventDefault", text):
        res["findings"].append(C.finding("paste-blocked", "Floor", "A paste listener calls preventDefault.", rule="FL17 / WCAG 3.3.8",
                                         fix="Allow paste.", where={"file": str(path), "line": line_of(text, m.start()) + line_offset}, basis="suspect"))
    for pat, sev, basis in DUMMY:
        for m in pat.finditer(text):
            res["findings"].append(C.finding("placeholder-content", sev, f"Placeholder or dummy content in source: '{m.group(0)}'.",
                                             rule="FL18", fix="Replace with real content.", where={"file": str(path), "line": line_of(text, m.start()) + line_offset}, basis="suspect"))


def scan_manifest(path, text, res):
    try:
        data = json.loads(text)
    except Exception:
        return
    if isinstance(data, dict) and "orientation" in data and data["orientation"] not in ("any", "natural"):
        res["findings"].append(C.finding("orientation-lock", "P1", f"Web manifest locks orientation to '{data['orientation']}'.",
                                         rule="FL9 / WCAG 1.3.4 Orientation", fix="Use 'any' unless the orientation is essential.",
                                         where={"file": str(path)}, basis="suspect"))


def iter_files(paths):
    for p in paths:
        p = pathlib.Path(p)
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in p.rglob("*"):
                if f.is_file() and f.suffix.lower() in EXTS and not any(part in SKIP_DIRS for part in f.parts):
                    yield f


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    res = C.new_result("lint_static", ", ".join(a.paths))
    ctx = {"outline_off": [], "focus_styles": 0}
    files = list(iter_files(a.paths))
    if not files:
        C.not_measured(res, "static source scan", "no source files found at the given paths")
        return C.emit(res, a.out)
    for f in files:
        text = C.read_text_safe(f)
        suf = f.suffix.lower()
        if suf in (".html", ".htm", ".vue", ".svelte"):
            hs = HtmlScan(f, res)
            try:
                hs.feed(text)
                hs.close()
            except Exception as exc:  # malformed markup: keep going
                C.not_measured(res, f"HTML parse of {f}", str(exc)[:120])
            hs.finish()
            for sm in re.finditer(r"<style[^>]*>([\s\S]*?)</style>", text, re.I):
                scan_css(f, sm.group(1), res, ctx, line_offset=line_of(text, sm.start(1)) - 1)
            for sm in re.finditer(r"<script[^>]*>([\s\S]*?)</script>", text, re.I):
                scan_js(f, sm.group(1), res, line_offset=line_of(text, sm.start(1)) - 1)
        elif suf in (".css", ".scss", ".less"):
            scan_css(f, text, res, ctx)
        elif suf in (".js", ".jsx", ".ts", ".tsx", ".mjs"):
            scan_js(f, text, res)
        elif suf == ".json" and f.name.endswith(("manifest.json", ".webmanifest")):
            scan_manifest(f, text, res)
    for sel, where in ctx["outline_off"]:
        if ctx["focus_styles"]:
            res["findings"].append(C.finding("outline-removed", "P2", f"outline removed on '{sel[:60]}'; a focus style exists elsewhere, confirm it covers these elements.",
                                             rule="FL7 focus visible", fix="Pair outline:none with a :focus-visible style on the same elements.", where=where, basis="suspect"))
        else:
            res["findings"].append(C.finding("outline-removed", "Floor", f"outline removed on '{sel[:60]}' and no replacement focus style found in the scanned sources.",
                                             rule="FL7 / WCAG 2.4.7 Focus Visible", fix=":focus-visible { outline: 2px solid <3:1 colour>; outline-offset: 2px }", where=where))
    res["checks_run"] = ["static HTML/CSS/JS scan"]
    res["stats"]["files_scanned"] = len(files)
    return C.emit(res, a.out)


if __name__ == "__main__":
    sys.exit(main())
