---
name: "design-directions"
description: "Create or evolve the visual identity of a product, site or page and record it as DESIGN.md with tokens. Use when asked what something should look like, for visual options, a new look, a theme, palette, typography, a design system, design tokens, a landing, marketing or investor-facing page, or when output looks generic, templated or like every other AI design. Grounds choices in the subject, then renders two or three genuinely different directions on a real screen for the user to choose before anything more is built. Enforces rules against default palettes and layouts and checks that options differ measurably. Owns landing, marketing and investor pages end to end: visual, page structure and copy. If a DESIGN.md or brand already exists, it refines within it instead of proposing new directions. Not for app structure, flows or state design (use app-design), not for audits (use design-review), not for charts or slide decks."
---

# Design directions

Produces a product's visual identity: grounded in its subject, dealt as 2–3 measurably different directions, rendered on the real key screen, chosen by the user, then written down as DESIGN.md and tokens. Also the entry point for Persuade-mode pages and for extending an existing brand without replacing it.

**Tiers.** **Floor** rules never ship broken (`references/floor.md`; contrast FL1 and honesty FL18–FL19 matter most here). **Reflex** rules are defaults, overridden only with a reason in DESIGN.md (banned default looks are Reflex: the user may explicitly allow one). **Finish** is craft, reported, never blocking. Tags: [V] checked, [S] standard (default), [U] unverified, never a gate.

**Other skills.** If a general frontend-aesthetics skill is also loaded, follow this skill's gates and treat the other as supplementary taste guidance. Charts: use a chart skill if installed. Screens, flows and states: app-design. Audits: design-review. If one of these is not installed, say so in one line and carry on.

**Cost control.** Directions are cheap on purpose: one key screen, no secondary screens, no polish, until the user picks. Do not finalise anything before the choice is made.

## Step 0 — Orient
1. **Environment.** Is there a shell, can Playwright launch a browser, is there network for fonts, which artifact types exist? In claude.ai, list artifact types at run time and read the chosen type's own instructions; they win over this file where they conflict (for example on when to preview). Use a design-canvas type for the options if one exists; otherwise one HTML page with directions stacked.
2. **Read** `PRODUCT.md` (persona, mode, platforms, scripts) and `DESIGN.md` if present. No PRODUCT.md: get persona, mode, platform and scripts from the conversation; ask at most 3 short questions, only ones that change the look.
3. **Mode.** Operate (restraint), Persuade (bold in one place), Read (type first), Experience (expressive). Persuade: also read `references/persuade-pages.md` now.

## Step 1 — Explore or refine
- **Existing company check (always, before anything visual).** If the work is for a company or product that already exists, search every place the user's files live (connected cloud drives across all accounts, the repo, and ask about files on their computer) for its logo files, brand guide, brand voice and style guide, colour and type specs and any component or asset library. Use the original logo file as is, never a redrawn one. Follow the brand voice in all copy. Record in DESIGN.md which files were used and where they were found. If nothing is found, say so plainly and ask the user for the files before dealing new directions; do not invent a brand for an existing company.
- **DESIGN.md, brand guide, token file or established component library exists** → read `references/refine-existing.md` and follow that path: audit pairs, extend ramps, fill missing roles, document. **No new directions.** Refinement preserves; redesign replaces only on explicit request.
- **The user named a specific look** ("dark with gold", "like a newspaper") → skip exploration, execute it well, still run the Floor checks in Step 6. If it matches a banned cluster, record the override (Step 8).
- **Otherwise** → explore: Steps 2–7.

## Step 2 — Ground in the subject (Gate D1)
Read `references/subject-grounding.md` before writing anything visual. Write down:
- at least 5 domain concepts (concrete nouns from the users' world);
- at least 5 colours that occur in that world, named by source, sampled as hex;
- 1 signature element only this product would have;
- 3 defaults this category usually falls into, to avoid.
Run the remove-the-name test on the idea. **D1 passes** when all four lists exist in the notes.

## Step 3 — Deal directions
Read `references/anti-convergence.md` (axes, dealing, clusters, ledger). Then:
```
python3 scripts/deal.py --project "<product>" --mode <Mode> --platform touch|pointer \
  --subject-colours "<the 5+ hexes>" --scripts latin,<others> [--posture sovereign|transient|daemonic] \
  [--environment indoor|mixed|outdoor] [--design-md DESIGN.md] [--count 3] [--counter 0]
```
- `--posture` comes from PRODUCT.md: `transient` (brief, occasional use) removes compact density from the deal.
- `--environment` comes from where the product is used. `outdoor` (field, site, sunlight) deals only light or mid surfaces (L ≥ 0.88), sets body text to at least 7:1 and the accent to at least 4.5:1 against the surface. `mixed` keeps dark surfaces but raises the same targets, and a dark seed then needs a light theme for daylight. `indoor` is the default.

It returns 2–3 seeds that differ on at least 4 of 8 axes (always accent hue, type genre and layout archetype), with at least one accent from the subject's colours, none matching a banned cluster or a rejected direction. A two-hue seed takes its second colour from another subject colour when one is at least 30° away. You may adjust a seed to the subject (hue within its band, a specific family within the genre, lightness for contrast) but must keep the separation. If the script cannot run, deal by hand from `data/axes.json` with the same rules and say so.

**Re-deal (escape hatch).** If an adjustment collapses two seeds, or a dealt seed breaks a domain Reflex rule (for example a dark surface for an outdoor field app when `--environment` was not set, or density that does not suit the posture) or is unusable for the subject, do not patch it by hand: re-run with the right flags and the next `--counter` (1, 2, …). Log each re-deal in the DESIGN.md decision log: the counter used, which seed was dropped and why.

## Step 4 — Plan each direction (two passes)
For each seed, read `references/colour-type-space.md` and write a compact plan:
- a letter and a two-word name;
- 4–6 named colours with roles (surface, text, border, interaction, status, optional supporting hue), each traced to the colour world;
- type roles (heading, body, numeric) with families and the reason;
- spacing and density, shape, depth;
- where the signature element appears;
- one sentence of rationale tied to the subject.
Then ask of each plan: "Would this come out for any similar prompt?" Revise what is generic. Check each family's script coverage now if the product needs non-Latin scripts: `python3 scripts/glyph_coverage.py --font <file> --scripts <list>` (gate; if no font file is available, say coverage was not measured).

## Step 5 — Render (Gate D2)
- All directions on **the same real key screen with the same real content** (from PRODUCT.md: the screen users see most, or the hero for Persuade), at **390 px width first**, stacked vertically on one page. Start from `templates/directions-page.html`; set each section's `--dd-*` properties from the plan.
- Each direction shows its letter, two-word name and one-sentence rationale.
- Real content only: no lorem ipsum, no invented numbers or testimonials (FL18). Unknown content is a labelled bracket, not a fabrication.
- No full build, no secondary screens, no polish.
- Fonts: install from npm with `@fontsource/<family>` by default (Google Fonts may be blocked); for Indic scripts add `@fontsource/noto-sans-<script>` as the fallback (see `references/colour-type-space.md` §8). If web fonts cannot load, keep the intended family first in the stack and state that the render used a fallback.
- The template supports every layout archetype deal.py can emit: set `data-layout` on each screen to its seed's layout so each option shows a different skeleton.

## Step 6 — Check before showing
Run, and fix until they pass:
1. **Contrast (Floor, FL1)** on every text/surface and fill/foreground pair: `python3 scripts/contrast.py <fg> <bg> …` (or `--pairs`). WCAG 2.2 AA is the gate; APCA is advisory.
2. **Divergence (must pass):** `python3 scripts/divergence.py directions.html [--design-md DESIGN.md] --screenshot shots/directions.png`. It also fails banned colour clusters and failing body-text or button-label contrast. Without a browser it falls back to declared properties: say "declared, not rendered".
3. **Banned clusters** (`data/default-clusters.json`): also check by eye the non-colour ones (card kits, gradient text, glass, template trim, unreasoned default font).
4. **The four tests** (swap, squint, signature, token), stated honestly: say which you checked and how.
Look at the screenshot yourself before showing it. If you could not render, say so.

## Step 7 — Present and stop
- Show the page (artifact or file) and a short chat summary: one line per direction, what was checked, what was not.
- Ask the user to pick or remix ("A's layout with C's type"). On a phone-sized conversation, offer the letters as quick choices.
- **Stop.** Do not build further screens, a design system or tokens until the user chooses.

## Step 8 — Write DESIGN.md and tokens (Gate D3)
After the pick, read `references/tokens-theming.md` and `references/design-md-format.md`. Then:
1. `python3 scripts/ramp.py "<hex>" --name <role> [--text-target 12]` for each hue in the chosen direction (light and dark). The seed stays exact at the step matching its lightness (`seed_step`); use `--text-target 12` for outdoor use; act on any cluster warning. `--json-tokens` prints a DTCG document to merge into tokens.json.
2. Fill `templates/tokens.json` (primitives from the ramps, semantic tokens with descriptions, dark mode overrides, pairs to verify).
3. `python3 scripts/tokens_build.py tokens.json --out tokens.css`. Must exit 0 (every pair passes in every theme).
4. Fill `templates/DESIGN.md`: feel in specific words tied to the subject, signature, colour tokens **with intended use and never-use**, type roles and script coverage (with the glyph check result), spacing, shape, motion, component rules, accessibility minimums, do/don't.
5. **Rejected directions**: add each direction not chosen (or rejected later) to the ledger in the exact `axes:` format, with the user's reason. **Allowed clusters**: record any banned look the user explicitly asked for, in their words.
6. **Decision log**: every user correction becomes a rule with its reason.
Where there is no persistent file system, hand DESIGN.md, tokens.json and tokens.css to the user and ask them to keep them with the project. **D3 passes** when DESIGN.md and tokens exist, the user has accepted the direction, and tokens_build passes.

## Persuade-mode pages
This skill owns these pages end to end: visual system, section structure and copy (`references/persuade-pages.md`); app-design is not involved. In short: one bold move; real content only (FL18); no fake urgency or scarcity (FL19); formal register and general, descriptive headings for investor-facing material; deal with `--mode Persuade`.

## Output rules
- Chat: verdict first, one line per direction, what was measured, what was not, one next step. Detail lives in the page and files.
- Never claim a check that was not run; label measured, inspected, not measured.
- Do not lecture about defaults. If the user asks for a banned look, comply, record the override, keep the Floor.

## Files in this skill
| File | Read or run when |
|---|---|
| `references/floor.md` | Always; the rules that never break |
| `references/design-md-format.md` | Reading or writing PRODUCT.md / DESIGN.md (Steps 0 and 8) |
| `references/subject-grounding.md` | Step 2, before any visual decision |
| `references/anti-convergence.md` | Step 3 and before showing; when output looks generic |
| `references/colour-type-space.md` | Step 4, planning palette, type, spacing |
| `references/tokens-theming.md` | Step 8, and when adding themes |
| `references/persuade-pages.md` | Landing, marketing, pricing, store or investor pages |
| `references/refine-existing.md` | Step 1 when a brand or DESIGN.md exists |
| `data/axes.json` | Read by deal.py and divergence.py; consult when dealing by hand |
| `data/default-clusters.json` | Banned default looks; read by deal.py and divergence.py |
| `scripts/deal.py` | Step 3 (`--selftest 1000` verifies the constraints) |
| `scripts/divergence.py` | Step 6 |
| `scripts/contrast.py` | Step 6 and Step 8 |
| `scripts/ramp.py` | Step 8 and the refine path |
| `scripts/tokens_build.py` | Step 8 |
| `scripts/glyph_coverage.py` | Step 4 and Step 8 for any non-Latin or diacritic text |
| `scripts/colour_math.py` | Shared colour maths imported by the other scripts |
| `templates/directions-page.html` | Step 5 |
| `templates/tokens.json` | Step 8 |
| `templates/DESIGN.md` | Step 8 |