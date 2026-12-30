<!-- Template from the design-directions skill. Format rules: references/design-md-format.md. -->
# DESIGN.md — <product name>

Status: <exploring | accepted YYYY-MM-DD>
Applies to: <interfaces>

## Feel
<three to five specific words, each tied to the subject; what it must never feel like>

## Signature
<the one element only this product would have, and where it appears>

## Colour tokens (with intended use)
| Token | Light | Dark | Use for | Never use for |
|---|---|---|---|---|
| color.surface.default | | | page background | |
| color.text.default | | | body text | |
| color.action.primary | | | the one primary action per area | decoration, headings |
| color.on-action.primary | | | text/icon on primary | |
| color.status.danger | | | errors, destructive confirm | |
Verified pairs: <list of fg/bg pairs with WCAG ratio and APCA Lc, and the date checked>

## Type
| Role | Family | Size / line height | Weight | Notes |
|---|---|---|---|---|
| Body | | 16/24 | 400 | |
| Heading 1 | | | | |
| Numeric data | | | | tabular numerals |
Fallback stack and script coverage: <per script: font that covers it, checked with glyph_coverage.py on YYYY-MM-DD>

## Space and density
<scale; density modes; card padding; form rhythm>

## Shape and elevation
<radius scale; elevation levels and what each is for; border use>

## Motion
<durations and curves by element; what never animates; reduced-motion behaviour>

## Components
<rules per component that differ from defaults; the component inventory location>

## Accessibility minimums
<WCAG 2.2 AA; target size default; outdoor theme if any; tested assistive tech>

## Do / Don't
| Do | Don't | Why |
|---|---|---|

## Allowed clusters
<!-- design-skills:allowed-clusters -->
<!-- One line per override, only when the user explicitly asked for a default look. -->
<!-- - <cluster-id>: "<the user's words>" (YYYY-MM-DD) -->

## Rejected directions
<!-- design-skills:ledger -->
<!-- deal.py reads this section. One block per rejected direction, e.g.:
### Night Ledger (2026-12-13)
- axes: surface=dark; neutral=warm; accent_hue=amber-ochre; accent_strategy=single; type_genre=serif-text-sans; shape=sharp; layout=list-detail; density=default
- look: near-black page, brass accent on totals, serif headings
- why rejected: user said it reads like every premium template
-->

## Decision log
| Date | Decision | Reason | Source (user correction / review finding / test) |
|---|---|---|---|
