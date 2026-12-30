---
name: "business-app-ux"
description: Design rules for work software, such as ERP, CRM, admin panels, internal tools, back-office consoles and dashboards, and for field-worker mobile apps. Use when the UI involves data tables, filters, saved views, bulk actions, approvals, drafts and autosave, roles and permissions, audit trails, keyboard shortcuts, density, KPI tiles or dashboard layout; or mobile use on site, such as offline-first flows, sync status and conflicts, inspections, checklists, photo and scan capture, gloves, sunlight or one-handed use. Gives screen archetypes by task, action placement, hide-versus-disable rules, table metrics, offline sync states and field ergonomics. Works alongside app-design, which owns the overall workflow; for audits, design-review leads and this skill supplies the domain checklist. Not for consumer onboarding or retention (use consumer-app-ux), AI features (use ai-feature-ux), or building individual charts.
---

# Business app UX

Domain rules for software people use to do their jobs: office consoles used all day, and phone apps used for minutes at a time on site. This skill supplies the domain knowledge. It does not run the design workflow.

**Works alongside `app-design`.** If `app-design` is loaded, follow its gates (brief, structure, visual system, build, review) and use this skill at its Structure and Build steps. If it is not loaded, still produce a short brief, a screen inventory with archetypes and a state matrix before building anything.

**Proportionality.** A single-screen tweak (say, a clearer bulk-approve bar) needs only the relevant reference and the review checklist. The full path below is for new modules, new products and redesigns.

## Tiers and tags used here

- **Floor**: never ships if violated. **Reflex**: default; override only with a reason recorded in DESIGN.md. **Finish**: craft, reported but never blocking.
- Rules are standard practice unless tagged. **[V]** = checked against a primary source. **[U]** = unverified practitioner rule: advisory only, never a Floor rule.
- Floor rules restated from the shared list are in `references/floor.md` (synced from the repo's shared source). Read it once per session before building or reviewing.

## Step 1: Split by posture

Work software usually has two postures over one data model:

| | Office (sovereign) | Field (transient) |
|---|---|---|
| Use | All day, full screen, repeated hundreds of times | Minutes at a time, standing, interrupted |
| Input | Keyboard and mouse; shortcuts matter | One thumb, possibly gloves; typing is costly |
| Density | High, user-adjustable | Low; big targets and type |
| Editing | Inline edit in tables for single fields | Step-by-step forms; no inline edit |
| Network | Assumed present | Assumed absent; offline is normal |
| Environment | Desk, monitor | Sunlight, noise, dust, rain |

Design these as **two interfaces**, not one responsive layout stretched between them. The same record gets an inline-editable row at a desk and a stepwise form on site (resolved by posture).

Write the posture for each interface into PRODUCT.md. If the brief mixes them ("the ERP, plus a phone app for site engineers"), say so and plan both.

## Step 2: Name the incumbent

Find what people use today: a spreadsheet, paper forms, a messaging group, a legacy ERP. Then:
- Keep its vocabulary for objects, statuses and columns (users' words, not internal jargon).
- Provide import paths from it: paste from a spreadsheet, CSV import, and export back out.
- Keep its column order and identifiers where users have memorised them.
- When replacing a live tool, plan the migration: a period of parallel running or an old-view opt-out, and no silent renaming of familiar terms. (Published guidance on change management in work tools is thin; flag it as a gap rather than inventing a process.)

## Step 3: Pick an archetype per screen

Choose by the task, not by habit. Read `references/archetypes.md` **before writing the screen inventory**: it maps tasks to archetypes (list report, object page, worklist, initial page, analytical list, overview, wizard, flexible columns, and their field equivalents) and fixes where global, table and finalising actions go.

Two rules that apply everywhere:
- **Reflex: role-based home.** Each role lands on its own work (queue, approvals waiting, today's jobs, today's numbers), not a generic dashboard.
- **Reflex: action placement.** Page-level actions in the header; table actions in the table toolbar; finalising actions (Submit, Post, Cancel) in a footer bar in edit mode.

## Step 4: Apply the rule sets by area

Read each reference **when the screen contains that element**:

| Read | When |
|---|---|
| `references/tables-filters-bulk.md` | Any data table, list with filters, search, saved views, selection or bulk action. Copy `templates/table-spec.md` to specify each table. |
| `references/workflows-approvals-drafts.md` | Any create/edit flow, approval or review step, draft, autosave, status change, long-running job, audit trail or edit conflict. |
| `references/roles-density-keyboard.md` | Any screen whose content differs by role or permission; any sovereign screen (density, shortcuts, command palette, focus order). |
| `references/field-offline.md` | Any mobile screen used on site, any offline requirement, or a web app that will ship as PWA and later inside a native shell. Copy `templates/sync-states.md` for the sync copy. |
| `references/dashboards.md` | Any dashboard, KPI tile, overview page or role home with numbers. |

Key rules, stated here so they are not missed (full detail in the references):

- **Floor (FL16): no lost work.** Entered data survives navigation, refresh, timeouts, errors and loss of network. Drafts save automatically with a visible "Draft saved · 10:42" status.
- **Reflex: commit is a named action.** Autosave keeps drafts; committing a business object is an explicit verb ("Submit report", "Post invoice", "Approve 12 orders"), never a generic "Save".
- **Reflex: hide vs disable.** Hide what the role can never do. Disable, with a visible reason, what is unavailable right now (nothing selected, wrong status). Selection-dependent toolbar actions are disabled until something is selected.
- **Reflex: bulk results are honest.** Before running, say how many items will be skipped and why; after, report partial success with a way to see the failures ("10 approved, 2 skipped: missing PO. View").
- **Reflex: undo over confirm** for reversible actions; confirm only irreversible ones; reject requires a reason.
- **Floor (FL14): states are specified.** Every list, table and record has empty (first use, cleared, no results, no permission), loading, partial, error, success, offline and worst-case-content states before build. Never "No items" while loading.
- **Floor (FL2): status is never colour alone**, in tables, chips, KPI deltas and sync indicators.

## Step 5: Field path

When any interface is used on site:

1. **Offline is the normal state (Floor, FL21).** The core workflow (open today's job, complete the checklist, capture photos, sign off, submit) completes with no network. Submissions queue and sync later.
2. **Sync model.** Four global states (Offline, Syncing, Synced, Failed) plus per-record state (synced, queued, failed) and "Last synced" on lists and records. Offline is grey and neutral; only Failed is amber, with a cause and a fix. Use the copy in `templates/sync-states.md`.
3. **Ergonomics (Reflex).** Targets at least 48 px; body text at least 16 px everywhere, larger on field screens; high-contrast dark-on-light; tap and long-press as the only primary gestures; minimal typing (scan, camera with auto timestamp and location, pickers, last-used values). The common practitioner figures (56 px for gloves, 18 and 22 px text) are **[U]**: use them as starting values, not requirements.
4. **Home = today's assigned work**, ordered by priority or route, one tap into the active job.
5. **Shell.** If the app is a web app that will be wrapped for the stores, apply the shell rules in `references/field-offline.md` (safe areas, system back, storage, camera, haptics through a plugin). `app-design` owns full platform behaviour; this skill covers what the field case adds.
6. **Needs a human.** Outdoor glare, gloves, a budget device, real network dropouts and the noise of a site cannot be simulated. List them as open items in the review, never as passes.

## Step 6: Dashboard path

1. Start from the role home: what must this person notice or act on today? Put that above the fold.
2. KPI tiles: value, label, comparison (delta with sign and arrow, not colour alone), time range, freshness. Sparkline only if it carries data.
3. Per-widget loading, error and "Updated 2 min ago"; never block the whole page.
4. **Charts: defer.** If a chart or data-visualisation skill is available in the environment, use it to build every chart. This skill covers dashboard layout and KPI tile anatomy only. If none is available, use the minimal chart rules in `references/dashboards.md`.

## Step 7: Review

Before handing off, run `references/review-checklist.md` against every screen. `design-review` also uses that checklist as its domain lens for business tools. Report:
- Floor failures first, each with the fix.
- Items checked by inspection versus measured.
- Items that need a human (outdoor test, gloves, budget device, keyboard walk by an expert user, real data volumes).

## Output

- Short summary first: postures found, archetype per screen, top risks.
- Then the screen inventory, table specs, sync copy and state coverage as files or an artifact, not long chat text.
- End with one next-step offer.

## What this skill does not cover

- Visual identity, palettes and type choices: `design-directions` (or the project's DESIGN.md).
- Chart construction: a dedicated chart skill if installed.
- Consumer onboarding, payments and retention: `consumer-app-ux`.
- AI assistants and agents inside the tool: `ai-feature-ux`.
- Backend sync architecture: this skill states what the UI must show, not how to build replication.
