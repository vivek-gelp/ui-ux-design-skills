# Review checklist: business and field apps

Last reviewed: 2026-12

Contents
1. How to use
2. Floor checks
3. Structure and archetypes
4. Tables, filters, bulk
5. Workflows, drafts, approvals
6. Roles, density, keyboard
7. Field and offline
8. Dashboards
9. Needs a human

Use this as the domain lens in `design-review`, or on its own after building. Each item: pass / fail / not assessable, with evidence (screenshot, selector or file:line). Label each result as measured, inspected or not measured.

---

## 1. How to use

- Run section 2 on every screen. Run the other sections for screens that contain the element.
- Severity: Floor = must fix; P1 major; P2 minor; P3 finish.
- Do not mark an item as passed if it was not checked. "Not measured" is an honest result.

## 2. Floor checks

- [ ] No entered or captured data is lost on navigation, refresh, error, timeout, app kill or network loss.
- [ ] Every list, table, record and widget distinguishes loading, empty, error and offline; no "No items" while loading; no blank containers.
- [ ] Errors say what happened, why if known, and how to fix it, in place, with input kept and a retry. No "Something went wrong".
- [ ] Status (row status, sync state, KPI delta, chip) is never conveyed by colour alone.
- [ ] Text contrast at least 4.5:1 (3:1 large); control boundaries, icons and chart marks at least 3:1; both themes.
- [ ] Targets at least 24×24 px (legal floor); touch screens designed to 44–48 px.
- [ ] Field: the core workflow completes with no network.
- [ ] Every gesture has a visible single-tap alternative.
- [ ] No invented data in shipped UI (sample numbers, fake names, lorem ipsum).

## 3. Structure and archetypes

- [ ] Each screen has an archetype that matches its task.
- [ ] Each role lands on its own work, not a generic dashboard.
- [ ] Global actions in the header, table actions in the toolbar, finalising actions in a footer bar.
- [ ] One primary action per area.
- [ ] Vocabulary matches the incumbent tool and users' words; no internal jargon.
- [ ] Import from and export to the incumbent tool exist where users come from spreadsheets.

## 4. Tables, filters, bulk

- [ ] Numbers right-aligned with tabular numerals; units in headers.
- [ ] Sticky header; sticky identifier column when scrolling horizontally.
- [ ] Density toggle on sovereign tables; default 40 px rows.
- [ ] Three-state sort; icon only on the active column; current sort visible.
- [ ] Tri-state header checkbox; batch bar replaces toolbar with a count; row actions disabled during batch.
- [ ] "Select all N matching" offered when a full page is selected.
- [ ] Pre-check warns how many will fail and why; result reports partial success with a way to see failures.
- [ ] Filters update live (or a Go button justified by performance); chips plus "Clear all"; filter state in URL.
- [ ] Saved views at page level.
- [ ] No-results state echoes filters and offers Clear all.
- [ ] Decision-critical fields never truncated; truncation elsewhere has an escape (tooltip, detail).
- [ ] No nested tables.
- [ ] Phone layout turns rows into cards or keeps a sticky first column.

## 5. Workflows, drafts, approvals

- [ ] Drafts autosave with a visible "Draft saved" status, and drafts are labelled as drafts in lists.
- [ ] Commit action is a named verb, not "Save" or "Submit".
- [ ] Submit not pre-disabled; disabled only while submitting, label kept, double submission prevented.
- [ ] Edit conflicts are detected and shown with who and when.
- [ ] Approval screen shows full context (amount, requester, budget, attachments, history) without leaving.
- [ ] Reject and send-back require a reason that the requester sees.
- [ ] Reversible actions use undo; irreversible ones confirm with the consequence named; buttons are verbs.
- [ ] Long jobs run in the background with progress, notification and a job log.
- [ ] Audit trail visible on the record: who, when, what changed, why.

## 6. Roles, density, keyboard

- [ ] Actions a role can never take are hidden.
- [ ] Temporarily unavailable actions are disabled with a visible reason.
- [ ] No-permission states say who grants access.
- [ ] Every action reachable by keyboard; tab order matches visual order; focus visible and not hidden by sticky chrome.
- [ ] Shortcuts shown beside actions and in a "?" cheat sheet; command palette on sovereign apps.
- [ ] No animation on high-frequency actions.
- [ ] Last-used values, filters and column settings persist.

## 7. Field and offline

- [ ] Four sync states; Offline grey and neutral; Failed amber with cause and fix; no red for offline.
- [ ] Per-record sync state on lists and records; "Last synced" on lists and records, not fields.
- [ ] No retry countdowns; reassuring copy ("Saved on this phone…").
- [ ] Sync page with last sync, next sync, queued and failed items, and "Sync now".
- [ ] Initial sync is an explicit step with an estimate and Wi-Fi advice.
- [ ] Conflicts shown with both versions for important fields.
- [ ] Home shows today's assigned work; one tap into the active job.
- [ ] Step form with local autosave per field and one named final submit.
- [ ] Scan, camera with automatic time and location, pickers and last-used values minimise typing.
- [ ] Targets ≥ 48 px; no inline edit, tiny toggles or compact dropdowns on field screens.
- [ ] High-contrast dark-on-light; status readable in words.
- [ ] Haptic plus visual confirmation on scan and submit (haptics through a native plugin in a shell; not available to iOS web).
- [ ] Android back never discards a draft; safe-area insets respected.

## 8. Dashboards

- [ ] Role's key numbers above the fold; exceptions next.
- [ ] Each KPI tile has value, label, comparison with sign and arrow, time range, freshness, link.
- [ ] Per-widget loading, error and retry; no page-level blocking.
- [ ] Charts built with the chart skill if available; otherwise the minimal rules in `dashboards.md`.
- [ ] No decorative sparklines; no gauges or 3D.

## 9. Needs a human

Always list these as open items unless evidence from a real test is provided:
- Outdoor sunlight readability on the target device.
- Use with work gloves.
- Budget device performance with low storage.
- Real network loss mid-upload; recovery after a day offline.
- Keyboard walk-through by an expert daily user.
- Real data volumes and worst-case content from production.
