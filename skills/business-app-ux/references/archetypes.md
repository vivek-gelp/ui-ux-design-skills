# Screen archetypes for work software

Last reviewed: 2026-12

Contents
1. Choosing an archetype
2. The archetypes
3. Field equivalents
4. Role-based home
5. Action placement
6. Composing archetypes into a module

Sources of ideas: SAP Fiori floorplans (vocabulary only, rewritten), NN/g complex-application guidance, Carbon.

---

## 1. Choosing an archetype

Ask what the user is trying to do on this screen, then pick the archetype that fits the task. Do not start from "a dashboard and some tables".

| The user needs to… | Archetype |
|---|---|
| Find, filter and act on many records | List report |
| See or edit one record in full | Object page |
| Process a short queue one item at a time | Worklist |
| Jump straight to a record whose ID they know | Initial page (lookup) |
| Find the cause of a variance or exception | Analytical list |
| See their role's work and numbers at a glance | Overview (role home) |
| Create something long and linear, rarely | Wizard |
| Move between a list, a record and a sub-record without losing place | Flexible columns (list / detail / sub-detail) |

If two fit, pick the one that matches the most frequent version of the task. Name the archetype next to each screen in the inventory.

## 2. The archetypes

### List report
- Header: title, saved-view picker, filter bar (collapsible), page-level actions.
- Body: one table (see `tables-filters-bulk.md`). Row click opens the object page or a side panel.
- When the filter bar is collapsed, summarise it: "Filtered by (3): Status, Site, Due this week" or "Not filtered".
- Mandatory filters get sensible defaults so the first load is useful.
- States: first use (nothing created yet, with Create and Import), no results (echo filters, offer Clear all), no permission (say who grants access), loading (table skeleton), error (banner with retry, keep filters).

### Object page
- Header: identifier, status (text plus icon), key facts (amount, owner, dates), primary actions.
- Sections with an anchor bar or tabs for long records. Most-used section first.
- Read mode by default for records that are mostly consulted; edit mode switches in a footer bar with the finalising actions.
- History and audit trail is a section, not a hidden page.
- Related records as compact tables with a link to the full list.

### Worklist
- A queue with age or SLA visible on each item, sorted by urgency by default.
- Processing removes the item from the queue in most cases; a "keep processed items visible until refresh" mode suits reconciliation work.
- Counter of remaining items. "All caught up" is a real empty state, worth a modest confirmation.

### Initial page (lookup)
- One prominent search field that accepts the ID formats users actually have (with or without prefixes, spaces, dashes).
- Recent items below the field.
- Exact match goes straight to the record.

### Analytical list
- A chart or summary band above a table, both driven by the same filters.
- Selecting a chart segment filters the table.
- Build the chart with a chart skill if one is available; see `dashboards.md`.

### Overview (role home)
- Cards, each answering one question for this role, each with a way into the full list.
- See section 4.

### Wizard
- For long, linear, infrequent creation only. Frequent tasks should not be wizards.
- One topic per step; completed steps collapse to editable summaries; a review step before the named commit action.
- Drafts autosave between steps; leaving and returning resumes at the same step.

### Flexible columns
- Up to three panes on wide screens: list, detail, sub-detail.
- Collapses to one pane at a time on narrower windows, with the browser or system back moving one level up.
- Use when users compare or step through records quickly.

## 3. Field equivalents

The same objects, re-cut for the transient posture:

| Office archetype | Field equivalent |
|---|---|
| List report | Today's jobs: a short list of cards, by priority or route, with sync state per card |
| Object page | Job summary: the 3–5 facts needed on site, then the task steps |
| Worklist | Checklist of steps within a job |
| Initial page | Scan-to-open (barcode, QR) with manual ID entry as fallback |
| Wizard | Step form: identify → condition → photos → sign-off → submit |
| Overview | Usually unnecessary; a header with counts (today, overdue, waiting to sync) is enough |

## 4. Role-based home

- Each role lands on its own work: a queue, approvals waiting, today's jobs, exceptions, today's numbers. Not a generic company dashboard.
- Ordering: things needing action now, then things to watch, then reference numbers.
- Every card links to the filtered list behind it. A number that cannot be clicked through is a dead end.
- Users with several roles get a role switcher, or a home that combines their roles' cards with clear grouping.
- Empty cards say what will appear and why it is empty now ("No approvals waiting. New requests appear here.").

## 5. Action placement

| Action type | Where | Example |
|---|---|---|
| Global to the page | Page header toolbar | Create, Import, Export all |
| Acting on table rows | Table toolbar, replaced by a batch bar when rows are selected | Approve, Assign, Export selected |
| Acting on one row | Inline icon buttons if fewer than 3; otherwise an overflow menu that stays visible on touch | Edit, Duplicate |
| Finalising an edit | Footer bar, shown in edit mode | Submit report, Discard draft |
| Navigation | Sidebar, rail or bottom bar, never mixed with actions | |

- One primary button per area (Reflex). In a footer bar the commit action is primary; Discard is secondary.
- Destructive actions are not large and red until the confirmation step.
- On phones, primary actions sit in a bottom action bar in the thumb zone; destructive ones are kept away from it.

## 6. Composing archetypes into a module

A typical module: role home → list report → object page (with a side panel for quick edits) → wizard for rare creation. On site: today's jobs → job summary → step form → submit.

Checklist when writing the inventory:
- Every screen has an archetype and a one-line task statement.
- Every list has a route to its records and back with filters intact (URL holds filter, sort and page state on the web).
- Every record has a route to its history.
- Every role has a home.
- Every screen has its state set listed (see the state matrix in `app-design` if loaded).
