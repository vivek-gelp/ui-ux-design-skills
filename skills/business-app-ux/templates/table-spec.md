# Table spec: [table name]

One file per table. Fill every section; write "n/a" with a reason rather than leaving blanks. Rules behind each field are in `references/tables-filters-bulk.md`.

## Purpose
- Screen and archetype: [list report / worklist / analytical list / related records on object page]
- Task in one line: [who finds or acts on what, and why]
- Roles that see it: [roles]; roles that can act: [roles]
- Posture: [office / field]; on phones: [cards / sticky first column / hidden]

## Data
- Typical row count: [n]; worst case: [n]
- Server-side sort/filter/pagination: [yes / no, reason]
- Freshness: [live / refreshed on open / "Updated hh:mm"]
- Offline: [cached? per-row sync state?]

## Columns

| # | Column title (users' words) | Field | Type | Align | Width / truncation | Sortable | Default visible | Notes (units, format, never truncate) |
|---|---|---|---|---|---|---|---|---|
| 1 | | | identifier | left | sticky, never truncate | | yes | |
| 2 | | | status | centre/left | | | yes | text + icon |
| 3 | | | number | right | tabular numerals | | | unit in header |

## Defaults
- Default sort: [column, direction, why]
- Default filters: [filters, why]
- Default density: [40 / 32 / 24 / 48]
- Saved views shipped: [names]

## Filters and search
- Filters (live / Go button and why): [list]
- Search scope and accepted ID formats: [details]
- Facet counts: [yes / no]

## Selection and actions
- Selection: [none / single / multi]
- Toolbar actions (≤ 5 visible): [list]
- Batch actions (label with count): [list]; pre-check failure reasons: [list]
- Row actions (inline if < 3, else overflow): [list]
- Hidden for roles: [action → roles]; disabled-with-reason conditions: [action → reason text]

## Editing
- Inline-editable fields (office only): [list]
- Side-panel edit: [yes / no]
- Inline row add / paste from spreadsheet: [yes / no]
- Validation messages: [per field]

## States

| State | Content |
|---|---|
| First use | |
| No results | |
| No permission | |
| Loading | skeleton rows matching columns |
| Partial | |
| Error | |
| Offline | |
| Worst case | longest values, largest numbers, all scripts in use |

## Export / import
- Export formats and scope: [current view / all]
- Import: [template, mapping, validation report]

## Keyboard
- Row navigation, select, open, edit shortcuts: [list]

## Open questions / assumptions
- [ ]
