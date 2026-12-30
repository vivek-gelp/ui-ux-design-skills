# Layout and hierarchy

Last reviewed: 2026-12

Read before laying out any screen, setting hierarchy, spacing or type, or deciding responsive behaviour. Colour palettes and tokens are chosen in the directions skill; this file covers how to use them on a screen.

## Contents
1. Hierarchy
2. Grouping and spacing
3. Type on the screen
4. Colour on the screen
5. Depth
6. Thumb zones and width
7. Responsive behaviour
8. Finish checks

## 1. Hierarchy
- **One focal element per view.** Reflex. Hierarchy comes from size, weight and colour together, not size alone. To emphasise something, de-emphasise what surrounds it.
- **Grayscale first.** Lay out in greys; add colour last. If the hierarchy only works in colour, it does not work.
- **One primary button per screen area.** Reflex. Secondary is outlined or muted; tertiary is text. A destructive action is not large and red until its confirmation step.
- **Highlight sparingly.** About 10% of a view at most, and no more than two highlighting techniques at once (for example weight and colour, not weight, colour, size and a badge). Treat 10% as a heuristic.
- **Progressive disclosure.** Core options visible; advanced options on demand; at most two levels; the hidden layer has a clear label. Never hide something people need often.
- **Squint test.** Blur the screen (or step back): the hierarchy still reads and nothing is harsh.
- **Labels last.** Prefer self-explaining data ("12 left") to label–value pairs. Where labels are needed, make the value stronger than the label.

## 2. Grouping and spacing
- **Proximity** [V]. Space inside a group is smaller than space between groups. A heading sits closer to the content it introduces than to the section above. Check again at every breakpoint.
- Group with space **or** borders, not both. Fewer borders: separate with spacing, a background change or a shadow. Every border, shadow and colour must earn its place.
- **Similarity.** Interactive styling is reserved for interactive things. Never style static text like a link. One colour must not mean link, heading and label at once.
- **Spacing scale** (Reflex): one scale on a 4 px unit: 4, 8, 12, 16, 24, 32, 48, 64, 96. Adjacent steps differ by at least about 25%. Start with too much space and remove it.
- **Rhythm.** Vary spacing to show structure. Uniform padding everywhere is a generated-UI tell.
- Form rhythm: 24 between groups, 8 label to input, 4 input to help text. Card padding 16–24.

## 3. Type on the screen
Floor (FL3): web body at least 16 px; nothing below 12 px; mobile web inputs at least 16 px. Native: iOS body 17 pt (minimum 11), Android body 16 sp.

Reflex:
- **One constrained scale.** Hand-picked (12/14/16/18/20/24/30/36/48/60) or a ratio (1.125–1.2 for dense apps, 1.25 general, 1.333+ marketing). Few sizes, chosen once. At most 2–3 sizes inside one component.
- **Two weights** (400–500 and 600–700), at most three. No UI text under 400.
- **One or two families.**
- **Tabular numerals** wherever numbers are compared or update live. Right-align numbers in tables; put units in the column header.

Readability:
- Line length 45–75 characters for Latin body text (lint range 40–80; 30–50 on phones).
- Line height: body 1.5 (required for long text); headings 1.1–1.3; UI labels 1.0–1.2.
- Text must survive user spacing overrides (line height 1.5, paragraph spacing 2, letter 0.12, word 0.16 em) without clipping (FL4).
- Tracking: all caps +0.05 to +0.1 em; large headings −0.01 to −0.02 em.
- For Indic scripts, see `localisation-india.md` (taller line height, wider labels, no fixed heights).

## 4. Colour on the screen
- **Contrast is Floor (FL1)**: 4.5:1 body text, 3:1 large text and non-text. Check both themes.
- **Never colour alone (FL2).** Add an icon, text, shape or pattern.
- **One interaction colour**, reserved for interactive elements. Saturated colour only for actions and status. Reflex.
- Neutrals carry a slight tint; avoid pure #000 and #FFF on large areas. Reflex.
- On a coloured background, use a darker or lighter shade of that hue for text, never grey.
- Interactive states (hover, pressed, selected, focus) have more contrast than the rest state.

## 5. Depth
- One light source, from above. A 3–5 level elevation scale mapped to role (card, dropdown, dialog). Two-layer shadows (ambient plus direct) look more natural than one. Semi-transparent borders blend better than solid grey.
- Dark themes show elevation with lighter surfaces, not shadows.

## 6. Thumb zones and width
- **Phones**: primary actions in the bottom-centre thumb zone; controls below the content they act on; destructive controls out of the easy zone.
- **Tablets**: controls at the sides, where hands hold the device.
- **Content width**: body text 600–800 px, forms 400–600 px. Do not stretch to fill a wide screen; use the space for a second pane or leave it.

## 7. Responsive behaviour
At each breakpoint decide, element by element (Fluent's checklist): **reposition, resize, reflow, show/hide, re-architect**.
- Navigation switches by width class (see `brief-and-structure.md` §4).
- Floor (FL4, FL5): reflow at 320 CSS px with no horizontal scrolling; text at 200% with no loss; no overlapping or clipped controls at 320 and 390 px.
- Tables on phones: rows become cards (key value plus 2–3 attributes) or keep a sticky first column; decision-critical fields are never truncated.
- Phone landscape is medium width but compact height: no two-pane layout there.

## 8. Finish checks
Reported, never blocking.
- Optical alignment within 1 px; icons optically centred, not just boxed.
- Nested corner radii are concentric: inner radius = outer radius − padding, and never larger than the parent.
- Everything aligns to something; no orphan offsets.
- Text never sits on a busy image without a scrim.
