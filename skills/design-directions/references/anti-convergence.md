# Anti-convergence

Last reviewed: 2026-12

Read before dealing directions, before showing them, and whenever output starts to look like every other generated design. It explains the tells, why ban lists fail, and the mechanisms this skill uses instead.

## Contents
1. The tells
2. Why ban lists are not enough
3. The mechanisms
4. Direction axes
5. Dealing
6. Divergence check
7. Banned default clusters and overrides
8. The ledger and the learning loop
9. The four tests before showing

## 1. The tells
Each is a Reflex-tier default: avoid it unless the brief or DESIGN.md asks for it with a reason.
- **Palette**: purple-to-blue gradients; cyan or neon on dark; near-black with one metallic or acid accent (including dark with gold); warm cream or parchment with a serif and terracotta; gradient text; dark-with-glow as the default theme; grey text on coloured backgrounds; pure #000 and #FFF.
- **Type**: Inter, Roboto or the system font chosen by default; monospace as "tech" decoration; one accented word in a headline; tracked all-caps eyebrow labels; middle-dot meta strings; arrow-suffixed calls to action.
- **Layout**: cards everywhere and cards in cards; identical three-up icon, heading and text grids; the "hero metric" tile; everything centred; uniform padding and radius; an icon tile above every heading; a thick coloured side border on a rounded panel.
- **Detail**: glass effects everywhere; the same soft shadow on everything; decorative sparklines with no data; modals by default.
- **Motion**: nothing moves, or everything fades in the same way; bounce and elastic on work surfaces.
- **Content**: generic headlines; every button primary; happy path only; everything visible at once; placeholder or invented data.

## 2. Why ban lists are not enough
1. **They rot.** Each list pushes models to the next cluster: banning purple gradients produced cream and serif; banning that produced near-black and acid. A static list is always one cluster behind.
2. **The fix is generative.** Ground choices in the subject so the result could not belong to another product (`subject-grounding.md`).
3. **A tell is a default without a reason**, not a forbidden ingredient. Inter as a deliberate, recorded brand face is fine; Inter because nothing was decided is the tell. DESIGN.md and the brief always win.
4. **Today's fresh sources become tomorrow's tells.** Popular free font foundries, one icon set and one component kit's defaults are already converging. Rotate sources; do not let any example list in `data/axes.json` become a new default.

## 3. The mechanisms
| Mechanism | Where |
|---|---|
| Subject grounding and the remove-the-name test | `subject-grounding.md`, gate D1 |
| Constrained randomness: deal directions from axes rather than choosing freely | `scripts/deal.py` |
| Divergent rendered options, chosen by the user | Gate D2, `templates/directions-page.html` |
| Measured divergence between options | `scripts/divergence.py` |
| Banned default clusters with explicit overrides | `data/default-clusters.json` |
| Per-project memory of rejected directions | DESIGN.md ledger, read by `deal.py` |
| Fresh-context review for tells | The review skill, if installed |
| Corrections become rules | DESIGN.md decision log |

## 4. Direction axes
Each direction is one point on eight axes (`data/axes.json`):
| Axis | Values |
|---|---|
| Surface stance | light, mid, dark |
| Neutral temperature | cool, true, warm (always low chroma) |
| Accent hue family | 12 bands of 30° in OKLCH, or none |
| Accent strategy | single accent, two hues, monochrome plus status colours only |
| Type genre | humanist sans, geometric sans, grotesque, condensed display with sans, serif text with sans, slab, mono-led |
| Shape | sharp 0–2 px, soft 4–8, round 12–16, pill |
| Layout archetype (by mode) | Operate: list-detail, card feed, table-first, task stepper. Persuade: split hero, editorial column, product-led, statement |
| Density | compact, default, comfortable |

## 5. Dealing
`python3 scripts/deal.py --project "<name>" --mode Operate --platform touch --subject-colours "<hexes>" --scripts latin,<others> --design-md DESIGN.md`
- Returns 2–3 seeds where every pair differs on at least 4 of 8 axes, always including accent hue (at least 60° apart, or one monochrome) and type genre.
- At least one seed takes its accent from the subject's colour world.
- Seeds matching a banned cluster or a rejected direction (6 or more equal axes) are redrawn.
- When Indic scripts are required, genres with poor Indic coverage are avoided [U].
- Reproducible: the same project and counter give the same deal. Use `--counter 1` to re-deal.
- **You may adjust a seed to fit the subject** (shift a hue within its band, pick a specific family in the genre, tune lightness for contrast) **but must keep the axis separation.** If an adjustment would collapse two seeds together, re-deal instead.

## 6. Divergence check
`python3 scripts/divergence.py directions.html [--design-md DESIGN.md]`
- Measures each rendered direction: surface colour, accent colour, heading genre, body genre, median radius, median control height.
- A pair fails when similar on more than 3 of 6 measures (starting thresholds: surface ΔE_OK < 0.08, accent hue < 45°, same genre, radius within 2 px, control height within 4 px). Thresholds are a first guess; record any tuning in the repo's tests.
- Also fails on a banned colour cluster that DESIGN.md has not allowed, and on body text or primary-label contrast below WCAG AA.
- Without a browser it reads the declared `--dd-*` properties and says so; say "declared, not rendered" in your summary.

## 7. Banned default clusters and overrides
Rule (Reflex): a default look from `data/default-clusters.json` may not be used unless the brief or DESIGN.md explicitly asks for it. Current entries: dark surface with metallic accent; cream or parchment surface; purple-blue gradient; near-black with acid accent; dark with glow; identical feature-card kits; gradient text; glass everywhere; a default font with no recorded reason; template trim (eyebrow, middle-dot meta, arrow CTA together).

**Override.** If the user explicitly asks for a banned look ("I want dark with gold"): comply. Record it in DESIGN.md under `## Allowed clusters` as `- <cluster-id>: "<the user's words>" (date)`. The look must still pass every Floor rule, contrast first. Ground it anyway: which gold, which dark, why, from the subject. Do not lecture; one line noting it is a common look is enough if useful.

## 8. The ledger and the learning loop
- When the user rejects a direction, add it to `## Rejected directions` in DESIGN.md: name and date, the `axes:` line (exact format in `design-md-format.md`), a short look description, and the reason in the user's words.
- `deal.py` reads the ledger and will not deal a near-copy again.
- When there is no persistent file system, write the ledger into the DESIGN.md handed to the user and ask them to keep it with the project.
- Any correction ("too dark", "the type feels like a bank") becomes a rule in the decision log with its reason.

## 9. The four tests before showing
State each result honestly in the working notes; do not claim a pass you did not check.
1. **Swap**: would swapping in the usual font, layout or palette change anything? If not, the choice was a default.
2. **Squint**: blurred, does hierarchy still read and does nothing feel harsh?
3. **Signature**: point to the places the signature element appears (aim for about five, at least three on the key screen).
4. **Token**: do the token names belong to this product's world while keeping their roles obvious (`tokens-theming.md`)? Finish tier.
