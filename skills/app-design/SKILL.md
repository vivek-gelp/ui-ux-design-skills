---
name: "app-design"
description: "Design or redesign an app, feature, flow or screen from brief to built UI. Use when asked to design, build, restructure or improve product UI for web, PWA, iOS or Android, such as navigation, screens, forms, lists, settings, empty, loading and error states, motion, or platform behaviour, or when an app \"isn't working well\" and needs rethinking. Owns microcopy and error messages for every skill. Runs a gated workflow: brief (PRODUCT.md), structure and state matrix, visual system (DESIGN.md), build, then review. Covers localisation, including Indian languages and low-end Android. Hands off to design-directions for a new visual identity, design-review for audits, and business-app-ux, ai-feature-ux or consumer-app-ux for domain rules. Not for marketing, landing or investor pages (use design-directions), reviewing existing UI without changing it (use design-review), charts alone, slide decks, documents, or backend work."
---

# App design

The workflow for designing or redesigning product UI, from brief to built screens to review. This skill owns the process and the cross-cutting foundations (layout, components and states, forms, copy, motion, platform behaviour, localisation). It routes to other skills at fixed steps and does not repeat their content.

**Tiers.** Every rule is **Floor** (never ships broken, no override; see `references/floor.md`), **Reflex** (default; override only with a reason written into DESIGN.md) or **Finish** (craft; reported, never blocks). Confidence tags: [V] checked against a primary source, [S] standard practice (the default where no tag appears), [U] unverified, never a gate.

## 1. When this applies, and where it hands off

| The request is… | Do this |
|---|---|
| Design, build, restructure or improve screens, flows, navigation, forms, states | This skill, from Step 0 |
| "What should it look like?", options, palette, type, design system | `design-directions` skill (this skill calls it at Step 5) |
| Landing, marketing, pricing or investor page | `design-directions` owns it end to end (visual, structure and copy); not this skill |
| "Looks cheap, fix it" on existing UI | `design-review` diagnoses first, then hands the fixes here (or to `design-directions` if the visual identity itself is the problem) |
| Audit, critique, accessibility check of existing UI with no redesign | `design-review` skill |
| Tables, filters, approvals, roles, dashboards, field or offline work | Load `business-app-ux` at Step 3 |
| Chat, copilot, AI suggestions, agents acting for the user | Load `ai-feature-ux` at Step 3 |
| Onboarding, permissions, notifications, streaks, paywalls, checkout, payments | Load `consumer-app-ux` at Step 3 |
| A single chart | A chart skill if one is installed; this skill does not cover chart construction |

If a skill named above is not installed, say so in one line and continue with this skill's references; do not invent its rules.

**Microcopy.** This skill owns UI text: labels, errors, empty states, confirmations, notifications (`references/microcopy.md`). Domain skills' copy templates defer to it.

**Minimum read set.** Read only what the task needs; the rest when a step calls for it.

| Task | Read first | Skip unless needed |
|---|---|---|
| Single screen inside an existing app | DESIGN.md, `references/floor.md`, `references/layout-hierarchy.md`, `references/components-states.md` | brief, structure, directions |
| New app or feature | `references/brief-and-structure.md`, `references/floor.md`, `references/design-md-format.md`, then each Step's table | platform files for platforms not targeted |
| Form or input flow | `references/forms.md`, `references/microcopy.md`, `references/floor.md` | motion, reference research |
| Fix-only (copy, one control, one bug) | DESIGN.md, `references/floor.md`, the one reference for the area | everything else; go straight to Step 6 then Step 7 |
| Review handoff (fixing design-review findings) | the report, DESIGN.md, `references/floor.md`, the reference named per finding | brief, structure, directions |

**Proportionality (say this to yourself every time).** A small change inside an existing system (one control, one screen, copy fix) runs: read DESIGN.md → change → short review (Step 7). Skip the brief, structure and directions. The full path is for new products, new features and redesigns. Never bury a small request in process.

## 2. Step 0 — Orient

1. **Environment.** Check, don't assume: is there a repository and a shell; can a headless browser launch (try Playwright); is there network egress for fonts and packages; which artifact types exist (in claude.ai, list them at run time and read the chosen type's own instructions; if they conflict with a step here, the type's instructions win).
2. **Project memory.** Look for `PRODUCT.md`, `DESIGN.md`, a component library, a tokens file. Format: `references/design-md-format.md`.
3. **Mode per interface.** Operate (apps, dashboards, admin), Persuade (landing, pricing, investor), Read (docs, learning), Experience (celebrations, hero moments). Mode sets visual ambition: Operate is precise and restrained. A product usually has several modes.
4. **Posture per interface.** Sovereign (all-day, dense, keyboard-rich), transient (brief, bold, self-explanatory), daemonic (background). One product can have both; design them as two interfaces over one data model.
5. **New or refine.** If a design system or DESIGN.md exists: refine and preserve. Redesign replaces only when the user asks for it.

## 3. Step 1 — Brief (Gate G1)

Read `references/brief-and-structure.md` before writing a brief. Fill `templates/PRODUCT.md` from the conversation. Propose answers for gaps and mark them `(assumption)`.

- Ask at most 3 questions, only ones whose answer changes the design. On a phone-sized conversation, make them short tappable choices or answerable in a few words.
- If the product is unknown to you, ask; never guess what a named product is.

**G1 passes when** PRODUCT.md names persona, verb, context, mode, posture, platforms, constraints and incumbent tool, with assumptions marked. Skip when a current PRODUCT.md exists.

## 4. Step 2 — Diagnose the plane (redesigns only)

Place each stated problem on Garrett's planes: Strategy → Scope → Structure → Skeleton → Surface. A visual fix cannot cure a scope or structure problem. If most problems sit in Scope or Structure, say so plainly and fix those before any visual work. For a product described as "not working well", start with an audit (hand to `design-review` if no redesign is yet agreed) and this diagnosis, not a reskin. Method: `references/brief-and-structure.md` §Diagnose.

## 5. Step 3 — Structure (Gate G2)

Read `references/brief-and-structure.md` (objects, tasks, navigation, archetypes) and `references/layout-hierarchy.md` before drawing any screen.

1. Objects (nouns), actions per object, top tasks by frequency.
2. Navigation model by window width class (numbers in `references/numbers.md`).
3. Screen inventory: each screen gets an archetype chosen by task.
4. **State matrix** (Floor, FL14): every screen × every applicable state. Scaffold with `scripts/state_matrix.py scaffold --screens … --archetypes … --out state-matrix.md` and validate with `scripts/state_matrix.py validate state-matrix.md` (blank cells and blank archetypes fail); template `templates/state-matrix.md`. Read `references/components-states.md` for what each state must contain.
5. Load the domain skill now if the brief matches the routing table.
6. For each key screen, a short spec from `templates/screen-spec.md`.

**G2 passes when** every screen has an archetype and the state matrix validates with no blank cells (each cell designed or marked `n/a: reason`). Skip for a single-component tweak.

## 6. Step 4 — Reference research (optional)

When the task pattern is unfamiliar or users will carry strong expectations, read `references/reference-research.md` and follow its procedure: triangulate at least 3 shipped products, extract the pattern in words, diverge in surface. Record results in PRODUCT.md under "Conventions users will expect". Skip and say so when there is no time or no tool.

## 7. Step 5 — Visual system (Gate G3)

- **No DESIGN.md and no brand:** invoke `design-directions`. It renders 2–3 directions on the real key screen. **Stop and wait for the user to pick.** Do not build further screens before the pick.
- **DESIGN.md exists:** read it and follow it. Its choices beat Reflex defaults (a recorded brand font is not a "default font" tell).
- **Brand exists but no DESIGN.md:** ask `design-directions` for its refine path (no new directions), or write DESIGN.md from the brand yourself using `references/design-md-format.md`.

**G3 passes when** a DESIGN.md exists that the user has accepted.

## 8. Step 6 — Build

Before each screen, write the declare-before-build block defined once in design-md-format.md (section "Declare before build") into its screen spec. If you cannot say why a choice was made, you are defaulting.

Then build, reading the reference for each area **before** you work on it:

| Before you… | Read |
|---|---|
| Lay out any screen, set hierarchy, spacing, responsive behaviour | `references/layout-hierarchy.md` |
| Build controls, lists, overlays, empty / loading / error / success states, search, settings | `references/components-states.md` |
| Build any form, input, validation or multi-step flow | `references/forms.md` |
| Write any button label, error, empty state, confirmation, notification | `references/microcopy.md` |
| Add or change any animation, transition, gesture or haptic | `references/motion-feel.md` |
| Ship web, PWA or a web app wrapped as native | `references/platform-web-shell.md` |
| Build native iOS screens (or iOS-specific behaviour in a shell) | `references/platform-ios.md` |
| Build native Android screens (or Android-specific behaviour in a shell) | `references/platform-android.md` |
| Support any Indian language, non-Latin script, or budget Android devices | `references/localisation-india.md` |
| Need a specific number (sizes, durations, breakpoints) | `references/numbers.md` |

Build rules that apply throughout:
- **Floor rules apply from the first render** (FL1–FL20, plus FL21–FL24 where their context applies). Check them as you go, not at the end.
- Compose from the existing component system first. A new component needs a stated reason. Reflex.
- Native element → accessible primitive → hand-rolled, in that order. Reflex.
- Worst-case content from the first render: long names, empty, 1 vs 1,000 items, every target script, 200% text. Never lorem ipsum (FL18); use realistic sample data labelled as sample.
- One primary action per screen area; one focal element per view. Reflex.
- Do not imitate platform materials (Liquid Glass, Material components) in HTML for a cross-platform web app; make behaviour platform-correct instead (`references/platform-web-shell.md`).

**Output environment.** claude.ai: HTML artifacts or files. Repository: edit the codebase and reuse its components. Screenshots for your own check: Playwright if available, otherwise the environment's artifact-viewing skill if present; if neither, say what was not seen.

## 9. Step 7 — Review (Gate G4)

Invoke `design-review` on what was built, in a fresh context (a subagent) where the surface offers one; otherwise do an explicit reviewer pass that re-reads only the built files, PRODUCT.md and DESIGN.md, not your own rationale.

- Fix every Floor failure and every P1. Batch fixes, then re-review. At most 3 rounds; then report what remains.
- If `design-review` is not installed: render at 390, 768 and 1440 px, run the Floor list in `references/floor.md` as a checklist, and label every claim measured, inspected or not measured.

**G4 passes when** there are no Floor failures, P1s are fixed or explicitly deferred by the user, and the not-measured list is reported.

## 10. Step 8 — Record (Gate G5)

Append to DESIGN.md: decisions made, user corrections turned into rules with their reasons, and any new component. Append to PRODUCT.md: confirmed assumptions. Where there is no persistent file system, hand the updated files to the user and ask them to keep them with the project. Skip when nothing changed.

## 11. Output rules

- Chat reply: verdict or result first, then 3–5 bullets (what was decided, what was not measured), then one next-step offer. Long detail goes into files or the artifact.
- Never claim a check that was not run. Label claims measured / inspected / not measured.
- Never invent product facts, metrics or testimonials to fill a screen (FL18).
- If asked for a deceptive element (confirmshaming, pre-ticked add-on, fake scarcity), decline that element in one line, offer the honest alternative, and continue with the rest (FL19).
- Do not finalise or polish before the content and structure are settled; show cheap versions first.

## 12. Files in this skill

| File | Read when |
|---|---|
| `references/floor.md` | Always, before building; it is one screen |
| `references/numbers.md` | Whenever you need a size, duration, breakpoint or threshold |
| `references/design-md-format.md` | Reading or writing PRODUCT.md or DESIGN.md |
| `references/brief-and-structure.md` | Steps 1–3 |
| `references/layout-hierarchy.md` | Before laying out any screen |
| `references/components-states.md` | Before building controls or any state |
| `references/forms.md` | Before any form or input |
| `references/microcopy.md` | Before writing any UI text |
| `references/motion-feel.md` | Before any motion, gesture or haptic |
| `references/platform-web-shell.md` | Web, PWA, or web wrapped as native |
| `references/platform-ios.md` | Native iOS or iOS behaviour |
| `references/platform-android.md` | Native Android or Android behaviour |
| `references/localisation-india.md` | Indian languages, non-Latin scripts, budget devices |
| `references/reference-research.md` | Step 4 |
| `templates/PRODUCT.md` | Step 1 |
| `templates/state-matrix.md` | Step 3 |
| `templates/screen-spec.md` | Step 3, per key screen |
| `scripts/state_matrix.py` | Step 3: `python3 scripts/state_matrix.py scaffold --screens "Home,Job detail" --archetypes "Overview,Object page" --out state-matrix.md` to start (stdout is JSON only; without `--out` the markdown is inside the JSON); `python3 scripts/state_matrix.py validate state-matrix.md` before G2 (a blank or TODO archetype fails) |
