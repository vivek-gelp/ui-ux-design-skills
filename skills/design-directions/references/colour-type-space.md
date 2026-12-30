# Colour, type and space

Last reviewed: 2026-12

Read when planning each direction's palette, type and spacing (step 4), and when writing DESIGN.md (step 8). Screen-level use of these systems (hierarchy, grouping) belongs to the app-design skill; this file covers choosing the systems.

## Contents
1. Colour roles
2. Building ramps
3. Contrast
4. Neutrals and surfaces
5. Dark themes
6. Type: families and genres
7. Type: scale, weight, rhythm
8. Scripts and fallbacks
9. Spacing and density
10. Shape and depth

## 1. Colour roles
- Start from roles, not swatches: surface (1–3 levels), text (default, muted), border (subtle, control, focus), one **interaction colour**, status colours (danger, warning, success, info), and optionally one supporting hue.
- **One interaction colour**, reserved for interactive elements. Saturated colour only for actions and status. Reflex.
- 4–6 named colours per direction, each with its role and its source in the subject's colour world.
- Every fill has a foreground pair (X / on-X) chosen at the same time.
- Never colour alone for meaning (FL2).

## 2. Building ramps
- 8–12 steps per hue with fixed roles per step. The 12-step model: 1–2 backgrounds, 3–5 component states, 6–8 borders, 9–10 solid fills, 11–12 text.
- Build in a perceptual space (OKLCH), never with lighten/darken on hex values; equal steps then look equal.
- `python3 scripts/ramp.py "<hex>" --name <role>` builds light and dark ramps, keeps the seed exactly as step 9, solves steps 11 and 12 for text contrast, and reports whether the seed can be text, a boundary or only a fill.
- A brand colour that fails contrast is kept as a fill with a dark (or light) foreground; text and links use a darker step of the same hue.

## 3. Contrast
Floor (FL1) [V]: text 4.5:1; large text (at least 24 px, or 18.66 px bold) 3:1; UI boundaries, focus rings, meaningful icons and chart marks 3:1. Check every theme.
- `python3 scripts/contrast.py <fg> <bg> [--use text|large-text|non-text]` for single pairs; `--tokens tokens.json` for a whole token set.
- APCA Lc is reported alongside as advisory only. APCA is not part of WCAG 2, and the current WCAG 3 draft has not chosen a contrast algorithm [V, status April 2026]. Guide values [U]: Lc 75 body, 60 large or bold, 45 non-text. When WCAG passes but APCA is low (common in dark themes and thin text), strengthen the pair.
- Adjacent fills that must be told apart (a brand green next to a brand yellow) need a separating boundary or a non-colour cue if their mutual contrast is low.
- Outdoor and sunlight use: dark on light, high contrast, no mid-tone text; an outdoor theme is a legitimate theme.

## 4. Neutrals and surfaces
- Neutrals carry a slight tint (cool, warm or the accent's hue) at very low chroma. Avoid pure #000 and #FFF on large areas. Reflex.
- Warm light neutrals stay below the cream-parchment signature (chroma under about 0.01 at hue 60–100) unless that cluster is allowed.
- On a coloured background, text is a darker or lighter shade of that hue, never grey.
- Interactive states (hover, pressed, selected) increase contrast relative to rest.

## 5. Dark themes
- A separate semantic mapping, not an inversion: dark grey surfaces (about #121212–#1E1E1E), lighter surfaces for higher elevation, desaturated accents, every pair re-verified.
- Shadows do little on dark; use surface steps and borders.
- A dark theme is a theme, not an identity. A direction whose only idea is "dark" is generic.

## 6. Type: families and genres
- One or two families. Choose by genre (axes), then by the subject: a reading need (long text → a text face), a cultural or material echo (field forms, signage, ledgers), and script coverage.
- Genres: humanist sans (open, friendly, good at small sizes), geometric sans (clean, can be cold, weak at small sizes), grotesque (neutral workhorse; the default risk), condensed display with a sans (dense headings, signage), serif text with a sans (reading, authority; cliché risk with cream), slab (sturdy, mechanical), mono-led (data, code; decoration risk).
- **A default family is a tell only when unreasoned.** If you pick Inter, Roboto or system UI, write why in DESIGN.md (for example: best Indic pairing available, platform consistency, the brand already uses it).
- Font sources (default route): install the family from npm with Fontsource, for example `npm install @fontsource/source-serif-4 @fontsource-variable/inter`, then import the CSS or copy the woff2 files from `node_modules/@fontsource/<family>/files/` for glyph_coverage.py. Google Fonts and other web-font APIs are often blocked in sandboxes, so do not depend on them. If npm is unreachable too, render with a system fallback, keep the intended family first in the stack and in DESIGN.md, and state that the render used a fallback.

## 7. Type: scale, weight, rhythm
Reflex [S]:
- One scale, few sizes: hand-picked (12/14/16/18/20/24/30/36/48/60) or a ratio (1.125–1.2 dense apps, 1.25 general product, 1.333+ marketing).
- Two weights (400–500 and 600–700), at most three; no UI text under 400.
- Body 16 px web minimum (FL3); 17 pt iOS; 16 sp Android; 18+ for field use [U].
- Line height: body 1.5; headings 1.1–1.3; labels 1.0–1.2. Line length 45–75 characters.
- Tracking: all caps +0.05 to +0.1 em; large headings −0.01 to −0.02 em.
- Tabular numerals for compared or live numbers.

## 8. Scripts and fallbacks
- **Gate**: before committing to any family, run `python3 scripts/glyph_coverage.py --font <file> --scripts <list>` for every script the product needs (from PRODUCT.md). A family without the script falls back per glyph and breaks the look.
- Name an explicit fallback per script in the font stack and in DESIGN.md, with its own line height if needed. Indic fallback: `@fontsource/noto-sans-<script>` from npm (for example `noto-sans-tamil`, `noto-sans-devanagari`, `noto-sans-malayalam`); run glyph_coverage.py on the brand font and the Noto file together (`glyph_coverage.py Brand.woff2 NotoSansTamil.woff2 --scripts latin,tamil`) to measure the stack.
- Indic rules: `min-height` not fixed height on anything holding text; no emphasis by capitals or letter-spacing; Devanagari line height about 1.8 [U]; 30–40% more width for Tamil and Malayalam labels [U].
- Character coverage is not shaping: render real words (conjuncts, vowel signs) and look.

## 9. Spacing and density
- One scale on a 4 px unit: 4, 8, 12, 16, 24, 32, 48, 64, 96; adjacent steps differ by at least about 25%.
- Density follows posture: compact for sovereign desktop tools (with a toggle), default, comfortable for transient or field use.
- Control heights: pointer 32 / 40 / 48; touch 44 / 48 / 56 (never under 44 on touch).
- Vary spacing to show structure; uniform padding everywhere is a tell.

## 10. Shape and depth
- One radius scale mapped to roles (control, card, sheet). Nested radii concentric (inner = outer − padding).
- Shape is an axis: sharp, soft, round, pill. Keep it consistent within a direction; vary it between directions.
- Depth: one light source from above; 3–5 elevation levels mapped to role; two-layer shadows; semi-transparent borders. Or flat with surface steps; choose and state why.
- Glass or blur only on floating chrome, with text above it still at 4.5:1; never on ordinary surfaces.
