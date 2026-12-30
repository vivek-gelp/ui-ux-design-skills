# Generic-design tells

Last reviewed: 2026-12. Cluster list version: see `data/default-clusters.json`.

Read this when running `tells_scan.py` and before writing any finding about a design looking generic, templated, "AI-made" or cheap. It defines what counts as a tell, how DESIGN.md changes the verdict, and how to phrase the finding so it leads somewhere useful.

## Contents
1. The rule: a tell is a default without a reason
2. Banned clusters (machine-checked)
3. Other tells, by group
4. What the scan measures and what you inspect
5. Writing the finding
6. Why a list is not enough

## 1. The rule: a tell is a default without a reason
- A tell is a **default nobody chose**, not a forbidden ingredient. Inter as a recorded brand face is fine; Inter because nothing was decided is a tell.
- **DESIGN.md wins.** If DESIGN.md names the font, palette or pattern with a reason, or lists the cluster under "Allowed clusters" with the user's words, do not report it. `tells_scan.py` reads both and suppresses accordingly; say in the report that it was suppressed and why.
- Tier: Reflex. Tells never fail the Floor. Banned colour clusters are reported as P1 (they define the whole look); structural tells P2; finish-level tells P3.
- Review in a fresh context where possible. A reviewer who wrote the design will explain its defaults away.

## 2. Banned clusters (machine-checked)
The signatures live in `data/default-clusters.json`; this table is for reading the scan output.
| Cluster id | What it looks like |
|---|---|
| `dark-metallic-accent` | Very dark surface with a gold, amber, brass or bronze accent ("dark with gold highlights") |
| `cream-parchment` | Warm cream or parchment page, often with serif headings and terracotta or olive accents |
| `purple-blue-gradient` | Gradients running through violet and blue |
| `near-black-acid` | Near-black surface with one acid accent (lime, cyan, magenta) |
| `dark-glow` | Dark theme with coloured glow or blur shadows on cards or text |
| `saas-card-kit` | Three or more identical sibling cards, each an icon tile above a heading and text |
| `gradient-text` | Headings or numbers filled with a gradient (`background-clip: text`) |
| `glass-everywhere` | Frosted translucency on ordinary surfaces, not just floating bars and sheets |
| `default-font-unreasoned` | Only Inter, Roboto, Arial, Helvetica or system-ui, with no DESIGN.md entry choosing them |
| `template-chrome` | Tracked all-caps eyebrow plus a middle-dot meta line plus an arrow-suffixed button, together |

## 3. Other tells, by group
Report these when you see them and DESIGN.md does not explain them.
- **Palette:** cyan or neon on dark as the default theme; grey text on coloured backgrounds; pure #000 or #FFF for large areas.
- **Type:** monospace used as "tech" decoration; one accented word in every headline; eyebrow labels on every section.
- **Layout:** cards everywhere and cards inside cards; everything centred; the same radius and padding on every element; an icon tile above every heading; a thick coloured left border on a rounded panel; the oversized "hero metric" tile.
- **Detail:** the same soft shadow on everything; decorative sparklines with no data; modal dialogs by default.
- **Motion:** nothing moves at all, or everything fades in the same way; bounce and elastic easing on work screens.
- **Content:** generic headlines that fit any product; every button primary; only the happy path designed; everything visible at once; placeholder or invented data (the last is Floor FL18).
- **Next-wave tells:** some currently fashionable free font foundries, a single default icon set and stock component-library defaults are becoming recognisable as generic. Treat any unexamined default the same way.

## 4. What the scan measures and what you inspect
| Signal | Source |
|---|---|
| Dominant surface colour (sampled grid of effective backgrounds) and accent (largest filled buttons and link colour), in OKLCH | `tells_scan.py --url` |
| Gradients and their stop hues; coloured blur shadows; `background-clip: text`; `backdrop-filter` and whether the element is fixed or sticky | `tells_scan.py --url` |
| Font families weighted by rendered characters | `tells_scan.py --url` |
| Sibling-card groups with identical radius, shadow and an icon tile above a heading; nested cards | `tells_scan.py --url` |
| Uniform radius; uniform padding; side-by-side filled buttons of one colour; template chrome trio; grey text on colour | `tells_scan.py --url` |
| The same signals in source when no browser is available (reported as "to confirm") | `tells_scan.py --src` |
| Whether the look fits the subject, generic headlines, signature element present, motion tells | You, from screenshots and copy |

## 5. Writing the finding
- Name the tell and the evidence: "Dark surface #0f0f12 with an amber accent (H 78, C 0.14): `dark-metallic-accent`."
- Say what it costs: a look any product in the category could have, so it identifies none; or a legibility cost (gradient text, glass).
- Give a direction, not a replacement palette: "Return to the subject notes in DESIGN.md and pick the surface and accent from that world." A review does not redesign; for a new look, hand off to the design-directions skill.
- Use operational words. "Make it premium" means consistency, feedback and finish, not dark with gold. "Bolder" means stronger hierarchy and decisive type, not gradients.

## 6. Why a list is not enough
Each banned look pushes generators to the next one: banning purple gradients produced cream-and-serif; banning that produced near-black-and-acid. A static list is always one cluster behind, so the scan is a backstop. The real fix is upstream: grounding the design in the product's subject and recording deliberate choices in DESIGN.md. When the scan is clean but the design still feels like it could belong to any product, report that as an inspected finding.
