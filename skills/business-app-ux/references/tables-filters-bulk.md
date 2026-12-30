# Tables, filters, search and bulk actions

Last reviewed: 2026-12

Contents
1. Table anatomy and metrics
2. Columns and cells
3. Sorting, selection and row actions
4. Editing in tables
5. Filters and saved views
6. Search
7. Bulk actions
8. Large data, loading and export
9. Tables on phones
10. Table states

Sources of ideas: IBM Carbon data-table usage [V for metrics], SAP Fiori list report, NN/g data tables, Vercel web guidelines.

---

## 1. Table anatomy and metrics

From top: title and saved-view picker → filter bar → table toolbar (or batch bar when rows are selected) → header row → rows → pagination or "load more".

| Item | Value | Tag |
|---|---|---|
| Row heights | 24 / 32 / 40 (default) / 48 / 64 px; 64 only for two-line rows | [V] Carbon |
| Header, toolbar, batch bar, pagination height | Match the row height | [V] Carbon |
| Global toolbar actions | At most 5 visible; rest in overflow | [V] Carbon |
| Inline row actions | Fewer than 3 as icon buttons; otherwise an overflow menu | [V] Carbon |
| Density toggle | Default 40; compact 32 and 24 for experts | |
| Personalisation dialog (sort, group, columns) | Needed once there are many columns (Fiori uses more than 20 as its threshold) | |

- **Reflex:** sticky header; sticky first (identifier) column when the table scrolls horizontally.
- **Reflex:** row hover highlight even on non-interactive rows, to help the eye track across.
- Zebra striping is optional; pick one and apply it everywhere.
- **Never nest tables.** Expandable rows for secondary data; if the expansion gets cramped, use a side panel or the object page. No expand-all by default.

## 2. Columns and cells

- Column titles 1–2 words in the users' vocabulary; wrap to two lines, then truncate with a tooltip.
- **Reflex:** right-align numbers and use tabular numerals; left-align text; centre only icons and status marks.
- Units in the header ("Capacity (kWp)"), not repeated in every cell.
- Currency: one format per table, 0 or 2 decimals, never mixed; locale grouping (Indian grouping where users expect it, via `Intl.NumberFormat('en-IN')`).
- Dates in one format per product; relative ("2 h ago") for recency columns, absolute for due dates.
- Status cells: text plus icon or shape; colour is secondary (**Floor:** never colour alone).
- Decision-critical fields (amount, status, due date, identifier) are never truncated.
- Empty cell: an en dash with an accessible label ("Not set"), not blank.
- Long free text: clamp to one line with the full value on hover/focus and in the detail view.
- Column chooser lets users hide, show and reorder; widths and order persist per user.

## 3. Sorting, selection and row actions

- Three sort states: unsorted, ascending, descending. Only the active column shows a sort icon; others show it on hover or focus. Show the current sort in the header.
- Default sort answers the task (worklist: oldest or most urgent first; list report: most recently changed).
- Multi-select by checkbox in the first column; the header checkbox is tri-state (none / some / all on this page).
- Single-select uses radio buttons in the first column, or row click if selection is the only action.
- Clicking the row (outside controls) opens the record; the checkbox only selects. Make the two hit areas visually distinct.
- Row actions in an overflow menu stay visible on touch devices (no hover-only actions).

## 4. Editing in tables

- **Office posture:** inline edit for quick single-field changes (status, assignee, quantity). Save on blur or Enter with a visible saved state; Escape cancels.
- Multi-field edits go to a side panel or the object page, not a row of inputs.
- Inline row add for fast data entry, with Tab moving across cells in visual order.
- Paste a block from a spreadsheet into an editable grid where users come from spreadsheets; validate per cell and show which cells failed.
- **Field posture:** no inline edit. Rows open a step form (see `field-offline.md`).
- Validation errors inline in the cell with text, plus a summary count in the toolbar ("3 rows have errors · Show").

## 5. Filters and saved views

- **Reflex:** filters update results live. A Go/Apply button only where a query is slow enough to make live update painful.
- Applied filters appear as removable chips plus one "Clear all".
- On the web, filter, sort, page and open-panel state live in the URL so views can be shared and Back works.
- Saved views at page level (filters + columns + sort + density together), named by the user, with one marked default. Avoid separate per-table variants on the same page.
- Show result counts on facet values; disable zero-result values instead of hiding them, so the filter list does not jump.
- Mobile: a full-screen filter sheet with a live result count on its button ("Show 124 results").
- Remember the last-used filters per user unless the task needs a clean start.

## 6. Search

- A visible search field on any list users search often; not icon-only on desktop.
- Accept the identifier formats users actually type (with or without prefix, spaces, dashes, leading zeros). Tolerate typos in names.
- Recent searches and recent records as suggestions.
- No results: echo the query, suggest removing filters or a spelling fix, never a dead end.
- Sovereign apps also get a command palette for jumping to records and running actions (see `roles-density-keyboard.md`).

## 7. Bulk actions

Sequence:

1. **Select.** Batch bar replaces the toolbar and shows the count: "12 selected". When the whole page is selected, offer "Select all 1,240 matching".
2. **Row actions are disabled while the batch bar is shown.** Exit by Cancel or clearing the selection.
3. **Pre-check.** Before running, say how many items will fail and why, and let the user continue with the rest or cancel: "2 of 12 can't be approved: missing purchase order. Approve the other 10?"
4. **Run.** Short jobs run inline with the button showing progress. Long jobs (more than about 10 s) run in the background with progress, a notification when done, and an entry in a job log.
5. **Report partial success honestly.** "10 approved, 2 skipped: missing purchase order. View skipped." The skipped items stay selected or are listed so they can be fixed.
6. **Undo** where the action is reversible ("Undo" in the toast for the batch); confirmation where it is not, naming the count and consequence ("Delete 12 drafts? This can't be undone.").

Rules:
- The batch action label includes the count: "Approve 10", not "Approve".
- Reject in bulk still requires a reason (one reason for the batch, editable per item).
- Never run a bulk action on items hidden by a filter without saying so.

## 8. Large data, loading and export

- Server-side sort, filter and pagination for large sets; virtualise long client-side lists (from about 50 rows).
- Pagination at the bottom with the total count; page size choice remembered.
- **Reflex:** skeleton rows for table loads (mirror the column layout); never "No items" while loading.
- Refreshing data keeps the user's scroll position, selection and open panel.
- "Updated 10:42" freshness note when data is not live.
- Export: current view (filters and columns applied) or all, in the formats users' next tool needs (CSV, spreadsheet). Large exports run as background jobs with a download link when ready.
- Import: template download, column mapping step, row-level validation report, nothing committed until the user confirms.

## 9. Tables on phones

- Rows become cards: identifier and the key value prominent, 2–3 attributes, status with text.
- If a true table is unavoidable: sticky first column, horizontal scroll with a visible edge cue, tabular numbers.
- Details open in a sheet; filters in a full-screen sheet with "Clear all".
- Selection on phones: long-press or an explicit "Select" mode, with the count in a bottom bar. Never rely on swipe alone.

## 10. Table states

Specify each before build:

| State | What to show |
|---|---|
| First use | What this list will hold, why it is empty, Create and Import actions |
| No results | The query and filters, "Clear all", spelling or broaden suggestions |
| No permission | That access is restricted and who grants it |
| Loading | Skeleton rows in the real column layout |
| Partial | Rows loaded so far, with a clear indicator that more are loading |
| Error | Banner above the table: what failed, retry, filters kept |
| Offline | Cached rows with "Last synced" and per-row sync state (see `field-offline.md`) |
| Dense / worst case | 1 row, 10,000 rows, the longest name, the largest amount, every script in use |
