# Visual craft checks

Last reviewed: 2026-12

Read this during the "look" step, after the scripts have run, to judge hierarchy, layout, type, colour and finish from the screenshots. Most items are inspected judgments; the few with a measurement say which script supplies the number. DESIGN.md wins over any default here: if the project chose something deliberately, judge it against that choice.

## Contents
1. Hierarchy
2. Layout and spacing
3. Type
4. Colour
5. Depth and surfaces
6. Tokens and system conformance
7. Finish (never blocks)
8. Squint and swap tests

## 1. Hierarchy
| Check | Tier | How to judge |
|---|---|---|
| One focal element per view | Reflex | In the two-second look, did one thing lead? If three things compete, name them. |
| Hierarchy comes from size, weight and colour together, and from quieting the surroundings | Reflex | Is the primary item only bigger, with everything else equally loud? |
| One primary button per area; secondary is outlined or muted; tertiary is text | Reflex | `tells_scan.py` flags side-by-side filled buttons of one colour. Check menus and footers by eye. |
| Destructive actions are not large and red until the confirmation step | Reflex | Look for red primary buttons on ordinary screens. |
| Interactive styling only on interactive things; one colour does not mean link, heading and label at once | Reflex | Styled text that does nothing; links that look like body text. |
| At most about 10% of a view highlighted, with at most two highlighting techniques at once | Finish (heuristic, not a measurement) | Bold + colour + background + icon on the same item is too many. |

## 2. Layout and spacing
| Check | Tier | How to judge |
|---|---|---|
| Proximity: space inside a group is smaller than space between groups; headings sit closer to what they introduce | Reflex | Check at each breakpoint in the screenshots. |
| Group with space or a border, not both | Reflex | Boxes inside padding inside boxes. |
| One spacing scale (4 px unit: 4, 8, 12, 16, 24, 32, 48, 64, 96) | Reflex | `conformance.py` lists off-scale padding, gap and margin values when DESIGN.md has a spacing scale. |
| Spacing varies to create rhythm; uniform padding everywhere is a generic tell | Reflex | `tells_scan.py` reports identical padding across most containers. |
| Content width fits the content: reading text about 600–800 px, forms about 400–600 px | Reflex | Full-width paragraphs on desktop; `shoot.py` reports characters per line over 80. |
| Phone: primary actions within thumb reach (bottom area); destructive actions out of the easy zone | Reflex | Phone screenshot. |
| Responsive: at each breakpoint the layout repositions, resizes, reflows, shows or hides, or re-architects as needed, not just shrinks | Reflex | Compare the three core screenshots. |
| Progressive disclosure: frequent items visible, advanced on demand, no more than two levels deep | Reflex | Hidden frequent actions are a failure. |

## 3. Type
| Check | Tier | How to judge |
|---|---|---|
| Body at least 16 px on the web; nothing under 12 px; mobile inputs 16 px | Floor FL3 | `shoot.py` measures all three. |
| One constrained size scale; two or three sizes per component at most | Reflex | Count distinct sizes in one card; `conformance.py` lists off-scale sizes. |
| Two weights (regular 400–500 and bold 600–700), three at most; nothing under 400 in UI text | Reflex | Thin grey text is a common legibility failure, especially in dark themes. |
| Line height about 1.5 for body, 1.1–1.3 for headings | Reflex | `shoot.py` flags long text under 1.3. |
| Tabular numerals where numbers are compared or update live; numbers right-aligned in tables; units in headers | Reflex | Columns of figures that do not line up. |
| One or two families; all-caps text tracked +0.05 to +0.1 em; large headings slightly negative tracking | Finish | — |
| Tall scripts (Devanagari, Tamil, Malayalam) get more line height and width; emphasis never relies on capitals or letter-spacing | Reflex [U for the exact figures] | Look at every script in the screenshots; clipping is Floor (FL4). |

## 4. Colour
| Check | Tier | How to judge |
|---|---|---|
| Contrast passes in every theme | Floor FL1 | `contrast.py`. Inspect text over images yourself. |
| Never colour alone for meaning | Floor FL2 | Status chips, errors, chart series, required fields: is there also text, an icon or a shape? |
| One interaction colour reserved for interactive elements; saturated colour only for actions and status | Reflex | Accent used on decoration dilutes it. |
| Semantic set present and consistent: danger, warning, success, info | Reflex | Same meaning, same colour, everywhere. |
| Neutrals carry a slight tint; large areas avoid pure #000 and #FFF | Finish | `tells_scan.py` notes a pure white or black main surface. |
| Text on a coloured background uses a shade of that hue, not grey | Finish | `tells_scan.py` counts grey-on-colour text. |
| Interactive states (hover, pressed, focus, selected) have more contrast than rest | Reflex | Selected tab barely different from unselected. |
| Dark theme is a separate mapping: dark grey surfaces (about #121212–#1E1E1E), lighter for higher elevation, desaturated accents | Reflex | Check the dark screenshots; `shoot.py` notes when dark renders equal light. |

## 5. Depth and surfaces
- One light source from above; a small elevation scale (3–5 levels) mapped to roles: card, dropdown, dialog. Two-layer shadows (ambient plus direct) read better than one heavy blur. [Reflex]
- In dark themes, show elevation with lighter surfaces rather than shadows. [Reflex]
- Translucency only on floating chrome (bars, sheets), with text above it still at 4.5:1. `tells_scan.py` reports `backdrop-filter` elsewhere. [Reflex]
- Modal dialogs only for blocking decisions; sheets and side panels for sub-tasks. A modal for every action is a tell. [Reflex]

## 6. Tokens and system conformance
- Run `conformance.py` when DESIGN.md or a token file exists. Each off-system colour, size, radius or spacing value is a P2 finding: map it to the nearest token **by role**, not by nearest value.
- Each colour token should be used for its stated purpose (DESIGN.md "Use for"). A call-to-action colour on decoration is a finding even when the hex matches.
- New components need a reason; first check the existing inventory for one that fits.

## 7. Finish (never blocks)
- Optical alignment within about 1 px; icons optically centred in buttons.
- Nested radii concentric: inner radius ≈ outer radius minus padding; child never larger than parent.
- Everything aligns to something; ragged left edges in forms and lists.
- Icon set: one family, one stroke weight; 16 inline, 20 in buttons, 24 standalone; selected state by fill or weight, not colour alone.
- Real typographic characters: curly quotes, real ellipsis, non-breaking space before units.

## 8. Squint and swap tests
State the result honestly in the report, as inspected:
- **Squint:** blur the screenshot. Is the hierarchy still readable, and is anything harsh?
- **Swap:** would swapping in a generic font, palette or layout change anything? If not, the design has no identity of its own; refer to `tells.md`.
- **Signature:** can you point to the product's own signature element (from DESIGN.md) in at least a few places?
