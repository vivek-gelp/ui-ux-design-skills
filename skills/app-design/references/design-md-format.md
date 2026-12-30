# PRODUCT.md and DESIGN.md format

Last reviewed: 2026-12. The same file ships in several skills of this set; keep the copies identical.

Two plain-markdown files live with each project (repository root, or handed to the user to keep with the project). They are the project's memory: skills hold no brand or product data. Read them at the start of any design task; write back to them at the end.

## Contents
1. Rules for both files
2. PRODUCT.md template
3. DESIGN.md template
4. Machine-read sections (ledger, allowed clusters, tokens)
5. Who wins when sources disagree
6. Declare before build (the one canonical block)

## 1. Rules for both files
- Plain words, specific to this product. "Calm, exact, outdoor-legible" beats "modern and clean".
- Every assumption the model made is marked `(assumption)` until the user confirms it.
- Every rule carries its reason. A rule without a reason gets argued away in the next session.
- Dates in ISO format (2026-12-13).
- Never paste another company's DESIGN.md or brand values in as a starting point (trade-dress and impersonation risk). Use this format with your own content.

## 2. PRODUCT.md template
```markdown
# PRODUCT.md — <product name>

## In one sentence
<who it is for, what it lets them do, why it beats what they use now>

## Outcome
<behaviour change we want, e.g. "inspectors submit the report before leaving site">

## Personas (one primary per interface)
| Persona | Interface | Context 5 min before / after | Verb they must accomplish | Should feel |
|---|---|---|---|---|

## Interfaces, mode and posture
| Interface | Mode (Operate / Persuade / Read / Experience) | Posture (sovereign / transient / daemonic) | Platforms |
|---|---|---|---|

## Platforms, devices, network
<web / PWA / wrapped native / native; device floor (e.g. 2 GB RAM Android); network (offline, patchy, office Wi-Fi)>

## Languages and scripts
<languages, scripts, who owns each language's copy>

## Incumbent tool and vocabulary
<what they use today (spreadsheet, paper, chat app, legacy system); words they use; imports to support>

## Top tasks (by frequency)
1.
2.
3.

## Objects and actions
| Object | Key attributes | Actions |
|---|---|---|

## Conventions users will expect
<patterns found by reference research, with the products checked>

## Constraints and legal context
<accessibility target (default WCAG 2.2 AA), regulation, brand, existing design system, deadlines>

## Out of scope
-

## Assumptions (to confirm)
-
```

## 3. DESIGN.md template
```markdown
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
<!-- deal.py reads this section. One block per rejected direction. -->

## Decision log
| Date | Decision | Reason | Source (user correction / review finding / test) |
|---|---|---|---|
```

## 4. Machine-read sections
Scripts read three things from DESIGN.md. Keep the shapes exactly.

**Rejected directions ledger.** Under `## Rejected directions`, one block per direction:
```markdown
### Night Ledger (2026-12-13)
- axes: surface=dark; neutral=warm; accent_hue=amber-ochre; accent_strategy=single; type_genre=serif-text-sans; shape=sharp; layout=list-detail; density=default
- look: near-black page, brass accent on totals, serif headings
- why rejected: user said it reads like every premium template
```
Axis names and allowed values are listed in `axes.json` inside the design-directions skill. Unknown values are ignored with a warning. A new direction that matches a ledger entry on 6 or more of the 8 axes is redrawn.

**Allowed clusters.** Under `## Allowed clusters`, lines of the form `- dark-metallic-accent: "dark with gold, like our print brochure" (2026-12-13)`. Only a user's explicit request creates a line. Cluster ids are listed in `default-clusters.json`.

**Tokens.** Either a `tokens.json` file next to DESIGN.md in W3C Design Tokens (DTCG 2025.10) format, or a fenced block in DESIGN.md that starts with ```` ```json tokens ````. `tokens_build.py` reads either.

## 5. Who wins when sources disagree
1. Floor rules (`floor.md`). Nothing overrides them.
2. The user's explicit instruction in this conversation.
3. DESIGN.md and PRODUCT.md.
4. Platform conventions for the target platform.
5. Reflex defaults in the skills.
6. Taste and Finish guidance.

A default that DESIGN.md deliberately chose (for example Inter as the brand body face) is not a "default look" tell. A tell is a default with no recorded reason.

## 6. Declare before build
The one canonical block, used by every design skill. Write it in 3–8 lines before rendering a direction (design-directions) or building a screen (app-design), and paste it into the screen spec. If you cannot give a reason for a line, you are defaulting. Lines marked *visual* are needed only when the visual system is being decided (direction rendering, or a screen that adds something DESIGN.md does not cover); otherwise write "per DESIGN.md".

- **Intent:** what the user should understand and do within two seconds.
- **Focal element:** the one thing that leads the view.
- **Primary action:** verb + object; secondary actions and where they live.
- **Archetype / layout:** the screen archetype (app-design) or layout axis value (design-directions), and why it fits the task.
- **States covered:** which state-matrix cells this build includes (screens only).
- *visual* **Palette and surfaces:** which colours, traced to the colour world; how many surface levels and what separates them.
- *visual* **Type and depth:** families and why (a concept or a reading need); flat, layered or elevated, and why.
- **Spacing and density:** from posture and platform.
- **Deliberately left out:** what is not here and where it went.
