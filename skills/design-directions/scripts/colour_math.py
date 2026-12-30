"""Colour maths shared by the design skills (stdlib only).

The same file ships in design-directions and design-review; keep the copies identical.

Provides: CSS colour parsing (hex, rgb(), hsl(), oklch(), named basics),
sRGB <-> OKLab/OKLCH, WCAG 2.x relative luminance and contrast ratio,
APCA-W3 lightness contrast (Lc, advisory), OKLab distance, hue difference,
and simple gamut mapping by chroma reduction.

References (ideas and published constants, re-implemented here):
- WCAG 2.2 relative luminance and contrast ratio (w3.org/TR/WCAG22).
- OKLab by Bjorn Ottosson (bottosson.github.io/posts/oklab).
- APCA-W3 0.0.98G-4g constants (github.com/Myndex/apca-w3). APCA is not part of
  any WCAG recommendation; use its Lc only as an advisory number.
"""
import math
import re

NAMED = {
    "black": "#000000", "white": "#ffffff", "red": "#ff0000", "green": "#008000",
    "blue": "#0000ff", "gray": "#808080", "grey": "#808080", "transparent": None,
}


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


# ---------- parsing ----------

def parse_color(s):
    """Return (r, g, b, a) with r,g,b in 0..1 sRGB and alpha 0..1, or None."""
    if s is None:
        return None
    s = s.strip().lower()
    if s in NAMED:
        if NAMED[s] is None:
            return (0.0, 0.0, 0.0, 0.0)
        s = NAMED[s]
    m = re.fullmatch(r"#([0-9a-f]{3,8})", s)
    if m:
        h = m.group(1)
        if len(h) in (3, 4):
            h = "".join(c * 2 for c in h)
        if len(h) not in (6, 8):
            return None
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1.0
        return (r, g, b, a)
    m = re.fullmatch(r"rgba?\(([^)]*)\)", s)
    if m:
        parts = [p for p in re.split(r"[\s,/]+", m.group(1).strip()) if p]
        vals = []
        for i, p in enumerate(parts[:4]):
            if p.endswith("%"):
                v = float(p[:-1]) / 100
                vals.append(v if i == 3 else v)
            else:
                v = float(p)
                vals.append(v if i == 3 else v / 255)
        if len(vals) == 3:
            vals.append(1.0)
        return tuple(vals[:4]) if len(vals) == 4 else None
    m = re.fullmatch(r"hsla?\(([^)]*)\)", s)
    if m:
        parts = [p for p in re.split(r"[\s,/]+", m.group(1).strip()) if p]
        h = float(parts[0].replace("deg", ""))
        sat = float(parts[1].rstrip("%")) / 100
        lig = float(parts[2].rstrip("%")) / 100
        a = float(parts[3].rstrip("%")) / (100 if parts[3].endswith("%") else 1) if len(parts) > 3 else 1.0
        r, g, b = _hsl_to_rgb(h, sat, lig)
        return (r, g, b, a)
    m = re.fullmatch(r"oklch\(([^)]*)\)", s)
    if m:
        parts = [p for p in re.split(r"[\s,/]+", m.group(1).strip()) if p]
        L = float(parts[0].rstrip("%")) / (100 if parts[0].endswith("%") else 1)
        C = float(parts[1])
        H = float(parts[2].replace("deg", "")) if parts[2] != "none" else 0.0
        a = float(parts[3].rstrip("%")) / (100 if parts[3].endswith("%") else 1) if len(parts) > 3 else 1.0
        r, g, b = oklch_to_srgb(L, C, H)
        return (clamp(r), clamp(g), clamp(b), a)
    return None


def _hsl_to_rgb(h, s, l):
    h = (h % 360) / 360
    if s == 0:
        return (l, l, l)
    q = l * (1 + s) if l < 0.5 else l + s - l * s
    p = 2 * l - q

    def hue(t):
        t %= 1
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p
    return (hue(h + 1 / 3), hue(h), hue(h - 1 / 3))


def to_hex(r, g, b):
    return "#" + "".join(f"{round(clamp(c) * 255):02x}" for c in (r, g, b))


def composite(fg, bg):
    """Alpha-composite fg (r,g,b,a) over opaque bg (r,g,b[,a])."""
    a = fg[3]
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3)) + (1.0,)


# ---------- WCAG 2 ----------

def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def relative_luminance(rgb):
    r, g, b = (_lin(c) for c in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def wcag_ratio(fg, bg):
    l1, l2 = relative_luminance(fg), relative_luminance(bg)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def is_large_text(px, weight=400):
    """WCAG large text: >= 18pt (24 CSS px) regular or >= 14pt (18.66 CSS px) bold (700+)."""
    if px is None:
        return False
    return px >= 24 or (weight >= 700 and px >= 18.66)


# ---------- APCA (advisory) ----------

def apca_lc(fg, bg):
    """APCA-W3 0.0.98G-4g lightness contrast. Positive = dark text on light bg."""
    def y(rgb):
        r, g, b = rgb[:3]
        return 0.2126729 * r ** 2.4 + 0.7151522 * g ** 2.4 + 0.0721750 * b ** 2.4
    blk_thrs, blk_clmp = 0.022, 1.414
    ytxt, ybg = y(fg), y(bg)
    ytxt = ytxt + (blk_thrs - ytxt) ** blk_clmp if ytxt < blk_thrs else ytxt
    ybg = ybg + (blk_thrs - ybg) ** blk_clmp if ybg < blk_thrs else ybg
    if abs(ybg - ytxt) < 0.0005:
        return 0.0
    if ybg > ytxt:
        sapc = (ybg ** 0.56 - ytxt ** 0.57) * 1.14
        out = 0.0 if sapc < 0.1 else sapc - 0.027
    else:
        sapc = (ybg ** 0.65 - ytxt ** 0.62) * 1.14
        out = 0.0 if sapc > -0.1 else sapc + 0.027
    return out * 100


# ---------- OKLab / OKLCH ----------

def srgb_to_oklab(r, g, b):
    r, g, b = _lin(r), _lin(g), _lin(b)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(v) ** (1 / 3), v) for v in (l, m, s))
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def _delin(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * (abs(c) ** (1 / 2.4)) * (1 if c >= 0 else -1) - 0.055


def oklab_to_srgb(L, a, b):
    l = L + 0.3963377774 * a + 0.2158037573 * b
    m = L - 0.1055613458 * a - 0.0638541728 * b
    s = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l ** 3, m ** 3, s ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return (_delin(r), _delin(g), _delin(bb))


def srgb_to_oklch(r, g, b):
    L, a, bb = srgb_to_oklab(r, g, b)
    C = math.hypot(a, bb)
    H = math.degrees(math.atan2(bb, a)) % 360
    return (L, C, H)


def oklch_to_srgb(L, C, H):
    a = C * math.cos(math.radians(H))
    b = C * math.sin(math.radians(H))
    return oklab_to_srgb(L, a, b)


def in_gamut(rgb, eps=1e-4):
    return all(-eps <= c <= 1 + eps for c in rgb)


def oklch_to_hex_gamut(L, C, H):
    """Map into sRGB by reducing chroma (keeps L and H). Returns (hex, C_used)."""
    lo, hi = 0.0, C
    rgb = oklch_to_srgb(L, C, H)
    if in_gamut(rgb):
        return to_hex(*rgb), C
    for _ in range(30):
        mid = (lo + hi) / 2
        if in_gamut(oklch_to_srgb(L, mid, H)):
            lo = mid
        else:
            hi = mid
    rgb = oklch_to_srgb(L, lo, H)
    return to_hex(*rgb), lo


def oklab_distance(c1, c2):
    """Euclidean distance in OKLab between two sRGB colours (deltaE_OK, 0..~1)."""
    a = srgb_to_oklab(*c1[:3])
    b = srgb_to_oklab(*c2[:3])
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def hue_diff(h1, h2):
    d = abs(h1 - h2) % 360
    return min(d, 360 - d)


def hue_in_range(h, rng):
    lo, hi = rng
    h %= 360
    return lo <= h <= hi if lo <= hi else (h >= lo or h <= hi)


def describe(color_str):
    c = parse_color(color_str)
    if c is None:
        return None
    L, C, H = srgb_to_oklch(*c[:3])
    return {"input": color_str, "hex": to_hex(*c[:3]), "alpha": round(c[3], 3),
            "oklch": [round(L, 4), round(C, 4), round(H, 1)]}
