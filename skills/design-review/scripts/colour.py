"""Colour maths for design-review scripts (stdlib only).

Parsing: hex, rgb()/rgba(), hsl()/hsla(), oklch(), oklab(), color(srgb ...), a few names.
Metrics: WCAG 2.x relative luminance and contrast ratio (the gate),
APCA-W3 0.0.98G-4g lightness contrast Lc (advisory), OKLab/OKLCH and deltaE_OK.

Constants verified 2026-12 against:
- WCAG 2.2 glossary "relative luminance" and "contrast ratio" (w3.org/TR/WCAG22).
- APCA-W3 constants published in the SAPC-APCA repository documentation, and
  cross-checked against the apca-w3 0.1.9 npm package (see tests).
"""
from __future__ import annotations

import math
import re

RGBA = tuple  # (r, g, b, a) with r,g,b in 0..255 floats, a in 0..1

_NAMED = {
    "black": (0, 0, 0), "white": (255, 255, 255), "red": (255, 0, 0),
    "green": (0, 128, 0), "blue": (0, 0, 255), "gray": (128, 128, 128),
    "grey": (128, 128, 128), "silver": (192, 192, 192), "maroon": (128, 0, 0),
    "purple": (128, 0, 128), "fuchsia": (255, 0, 255), "lime": (0, 255, 0),
    "olive": (128, 128, 0), "yellow": (255, 255, 0), "navy": (0, 0, 128),
    "teal": (0, 128, 128), "aqua": (0, 255, 255), "orange": (255, 165, 0),
}

_NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?"


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _parse_component(tok: str, scale: float) -> float:
    tok = tok.strip()
    if tok == "none":
        return 0.0
    if tok.endswith("%"):
        return float(tok[:-1]) / 100.0 * scale
    return float(tok)


def _split_args(inner: str):
    inner = inner.replace(",", " ")
    alpha = None
    if "/" in inner:
        inner, alpha = inner.split("/", 1)
    parts = inner.split()
    return parts, (alpha.strip() if alpha else None)


def _alpha(tok):
    if tok is None:
        return 1.0
    return _clamp(_parse_component(tok, 1.0), 0.0, 1.0)


def parse_colour(value: str):
    """Return (r, g, b, a) with r,g,b 0..255 floats and a 0..1, or None if unparseable."""
    if value is None:
        return None
    s = str(value).strip().lower()
    if not s:
        return None
    if s == "transparent":
        return (0.0, 0.0, 0.0, 0.0)
    if s in _NAMED:
        r, g, b = _NAMED[s]
        return (float(r), float(g), float(b), 1.0)
    if s.startswith("#"):
        h = s[1:]
        if not re.fullmatch(r"[0-9a-f]{3,8}", h) or len(h) not in (3, 4, 6, 8):
            return None
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        a = int(h[6:8], 16) / 255.0 if len(h) == 8 else 1.0
        return (float(r), float(g), float(b), a)
    m = re.fullmatch(r"(rgba?|hsla?|oklch|oklab|color)\((.*)\)", s)
    if not m:
        return None
    fn, inner = m.group(1), m.group(2)
    try:
        if fn in ("rgb", "rgba"):
            parts, al = _split_args(inner)
            if len(parts) == 4 and al is None:
                al = parts[3]
            r, g, b = (_parse_component(p, 255.0) for p in parts[:3])
            return (_clamp(r, 0, 255), _clamp(g, 0, 255), _clamp(b, 0, 255), _alpha(al))
        if fn in ("hsl", "hsla"):
            parts, al = _split_args(inner)
            if len(parts) == 4 and al is None:
                al = parts[3]
            hue = float(parts[0].replace("deg", ""))
            sat = _parse_component(parts[1], 1.0) if parts[1].endswith("%") else float(parts[1]) / 100
            lig = _parse_component(parts[2], 1.0) if parts[2].endswith("%") else float(parts[2]) / 100
            r, g, b = _hsl_to_rgb(hue, sat, lig)
            return (r, g, b, _alpha(al))
        if fn == "oklch":
            parts, al = _split_args(inner)
            L = _parse_component(parts[0], 1.0)
            C = _parse_component(parts[1], 0.4)
            H = float(parts[2].replace("deg", "")) if parts[2] != "none" else 0.0
            a_ = C * math.cos(math.radians(H))
            b_ = C * math.sin(math.radians(H))
            r, g, b = oklab_to_srgb255(L, a_, b_)
            return (r, g, b, _alpha(al))
        if fn == "oklab":
            parts, al = _split_args(inner)
            L = _parse_component(parts[0], 1.0)
            a_ = _parse_component(parts[1], 0.4)
            b_ = _parse_component(parts[2], 0.4)
            r, g, b = oklab_to_srgb255(L, a_, b_)
            return (r, g, b, _alpha(al))
        if fn == "color":
            parts, al = _split_args(inner)
            if parts and parts[0] == "srgb":
                r, g, b = (_parse_component(p, 1.0) * 255.0 for p in parts[1:4])
                return (_clamp(r, 0, 255), _clamp(g, 0, 255), _clamp(b, 0, 255), _alpha(al))
            return None
    except (ValueError, IndexError):
        return None
    return None


def _hsl_to_rgb(h, s, l):
    h = (h % 360) / 360.0

    def f(n):
        k = (n + h * 12) % 12
        a = s * min(l, 1 - l)
        return l - a * max(-1, min(k - 3, 9 - k, 1))

    return (f(0) * 255, f(8) * 255, f(4) * 255)


def composite(top, bottom):
    """Alpha-composite colour `top` over opaque-or-not `bottom` (both RGBA)."""
    ta = top[3]
    ba = bottom[3]
    out_a = ta + ba * (1 - ta)
    if out_a <= 0:
        return (0.0, 0.0, 0.0, 0.0)
    ch = [(top[i] * ta + bottom[i] * ba * (1 - ta)) / out_a for i in range(3)]
    return (ch[0], ch[1], ch[2], out_a)


def to_hex(c) -> str:
    return "#%02x%02x%02x" % tuple(int(round(_clamp(v, 0, 255))) for v in c[:3])


# ---------------------------------------------------------------- WCAG 2.x

def _lin_wcag(v8: float) -> float:
    c = v8 / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(c) -> float:
    r, g, b = c[:3]
    return 0.2126 * _lin_wcag(r) + 0.7152 * _lin_wcag(g) + 0.0722 * _lin_wcag(b)


def wcag_ratio(fg, bg) -> float:
    """WCAG 2.x contrast ratio. Translucent fg is composited over bg first; bg must be opaque."""
    if fg[3] < 1:
        fg = composite(fg, bg)
    l1, l2 = relative_luminance(fg), relative_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


LARGE_REGULAR_PX = 24.0          # 18 pt x 4/3
LARGE_BOLD_PX = 14.0 * 4.0 / 3.0  # 14 pt x 4/3 = 18.667 px (WCAG Understanding says "approximately 18.5px")


def is_large_text(size_px: float, weight: float) -> bool:
    """WCAG 'large scale': >= 18 pt, or >= 14 pt bold (bold taken as weight >= 700)."""
    if size_px is None:
        return False
    if size_px >= LARGE_REGULAR_PX - 1e-9:
        return True
    return weight is not None and weight >= 700 and size_px >= LARGE_BOLD_PX - 0.01


def wcag_text_threshold(size_px, weight) -> float:
    return 3.0 if is_large_text(size_px, weight) else 4.5


# ---------------------------------------------------------------- APCA-W3 0.0.98G-4g

_APCA = dict(
    mainTRC=2.4, sRco=0.2126729, sGco=0.7151522, sBco=0.0721750,
    normBG=0.56, normTXT=0.57, revTXT=0.62, revBG=0.65,
    blkThrs=0.022, blkClmp=1.414, scaleBoW=1.14, scaleWoB=1.14,
    loBoWoffset=0.027, loWoBoffset=0.027, deltaYmin=0.0005, loClip=0.1,
)


def _apca_y(c) -> float:
    k = _APCA
    r, g, b = (v / 255.0 for v in c[:3])
    return k["sRco"] * r ** k["mainTRC"] + k["sGco"] * g ** k["mainTRC"] + k["sBco"] * b ** k["mainTRC"]


def apca_lc(fg, bg) -> float:
    """APCA Lc (signed: positive = dark text on light, negative = light on dark)."""
    k = _APCA
    if fg[3] < 1:
        fg = composite(fg, bg)
    ytxt, ybg = _apca_y(fg), _apca_y(bg)
    ytxt = ytxt if ytxt > k["blkThrs"] else ytxt + (k["blkThrs"] - ytxt) ** k["blkClmp"]
    ybg = ybg if ybg > k["blkThrs"] else ybg + (k["blkThrs"] - ybg) ** k["blkClmp"]
    if abs(ybg - ytxt) < k["deltaYmin"]:
        return 0.0
    if ybg > ytxt:
        sapc = (ybg ** k["normBG"] - ytxt ** k["normTXT"]) * k["scaleBoW"]
        out = 0.0 if sapc < k["loClip"] else sapc - k["loBoWoffset"]
    else:
        sapc = (ybg ** k["revBG"] - ytxt ** k["revTXT"]) * k["scaleWoB"]
        out = 0.0 if sapc > -k["loClip"] else sapc + k["loWoBoffset"]
    return out * 100.0


def apca_advice(lc: float, size_px, weight) -> tuple[float, str]:
    """Advisory APCA target from the APCA author's published guidance (not a standard).

    Returns (target Lc, label). Simplified: body-size text -> 75, large or bold -> 60,
    headline-size (>= 32 px, or >= 24 px bold) -> 45.
    """
    size_px = size_px or 16
    weight = weight or 400
    if size_px >= 32 or (size_px >= 24 and weight >= 700):
        return 45.0, "headline"
    if is_large_text(size_px, weight):
        return 60.0, "large or bold"
    return 75.0, "body"


# ---------------------------------------------------------------- OKLab / OKLCH

def _lin_srgb(v8):
    c = v8 / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _delin(c):
    c = _clamp(c, 0.0, 1.0)
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def srgb_to_oklab(c):
    r, g, b = (_lin_srgb(v) for v in c[:3])
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (math.copysign(abs(x) ** (1 / 3), x) for x in (l, m, s))
    return (
        0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
        1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
        0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_,
    )


def oklab_to_srgb255(L, a, b):
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return (_delin(r) * 255, _delin(g) * 255, _delin(bb) * 255)


def srgb_to_oklch(c):
    L, a, b = srgb_to_oklab(c)
    C = math.hypot(a, b)
    H = math.degrees(math.atan2(b, a)) % 360 if C > 1e-6 else 0.0
    return (L, C, H)


def delta_e_ok(c1, c2) -> float:
    a = srgb_to_oklab(c1)
    b = srgb_to_oklab(c2)
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def hue_distance(h1, h2) -> float:
    d = abs(h1 - h2) % 360
    return min(d, 360 - d)


def find_colours(text: str):
    """Yield colour literals found in free text or CSS (hex, rgb/hsl/oklch functions)."""
    pat = re.compile(
        r"#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3,4}\b|"
        r"(?:rgba?|hsla?|oklch|oklab)\([^)]*\)"
    )
    for m in pat.finditer(text):
        yield m.group(0), m.start()
