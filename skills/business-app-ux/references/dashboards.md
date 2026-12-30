# Dashboards and KPI tiles

Last reviewed: 2026-12

Contents
1. Scope: what this file covers and what it defers
2. Purpose and type
3. Layout
4. KPI tile anatomy
5. Freshness, loading and errors
6. Colour and emphasis
7. Minimal chart rules (only when no chart skill is available)
8. Copy
9. Dashboard states

Sources of ideas: NN/g dashboard articles, Stephen Few and Cole Nussbaumer Knaflic, Carbon and Fiori overview pages.

---

## 1. Scope

- This file covers dashboard purpose, layout, KPI tile anatomy and states.
- **Chart construction is deferred.** If a chart or data-visualisation skill is available in the environment, use it for every chart (chart choice, palette, marks, axes, tooltips, legends). Do not restate or override its rules here.
- Section 7 gives a minimal fallback only for environments without such a skill.

## 2. Purpose and type

- A dashboard is for monitoring at a glance on one screen. Exploration belongs in an analytical list or report.
- Decide the type first:
  - **Operational:** live or near-live, action-oriented, exceptions first ("3 sites offline", "5 approvals overdue").
  - **Analytical:** trends and comparisons over time, less time pressure.
- Start from the role: what must this person notice or act on today? Those items go above the fold.
- Group by business meaning, not by data source. There is no fixed "right number" of metrics; one screen and a clear hierarchy is the rule (the often-quoted 5–9 comes from a misapplied memory study; do not use it).

## 3. Layout

- Top row: the few numbers that answer the role's main question.
- Then exceptions and items needing action, each linking to the filtered list.
- Then trends and supporting detail.
- One focal element; the rest is quieter. Avoid identical card grids where every tile shouts equally.
- Every tile and chart links to the data behind it. A number that cannot be clicked through is a dead end.
- Filters that affect the whole dashboard (period, site, team) sit at the top and are reflected in the URL on the web. Show the active period on the page.
- Phones: one column, the top numbers first, charts simplified or replaced by the number plus trend arrow, detail on tap.

## 4. KPI tile anatomy

| Part | Rule |
|---|---|
| Value | Large, tabular numerals, unit attached, locale formatting, sensible rounding (no false precision) |
| Label | What the number is, in users' words, short |
| Comparison | Delta versus target or prior period, with sign **and** arrow **and** text; colour only as a secondary cue (**Floor:** not colour alone) |
| Time range | "This month", "Last 7 days", stated, not implied |
| Trend | Sparkline only if it shows real data for the stated range; no decorative sparklines |
| Freshness | "Updated 10:42" when not live |
| Link | The whole tile opens the detail view |

- Context for every number: target, comparison or trend. Variance against target is often the more useful measure than the raw value.
- Say which direction is good. A rise in cost is bad; a rise in output is good. Do not colour every increase green.
- Avoid the generic "hero metric" tile (huge number, tiny label, decorative gradient) unless the number really is the one thing that matters.

## 5. Freshness, loading and errors

- **Reflex:** load per widget. One slow query never blocks the page. Each widget has its own skeleton, error and retry.
- Show data freshness per widget or per page ("Updated 2 min ago"); mark stale data visibly.
- A widget that fails says what failed and offers retry; the rest of the dashboard stays usable.
- Distinguish "no data for this period" from "failed to load" from "still loading" (**Floor**).
- Auto-refresh does not move the layout or reset the user's scroll, filters or open tooltips.

## 6. Colour and emphasis

- Grey base for normal data; one or two alert colours for exceptions.
- Colour is a secondary cue paired with position, shape, icon or text.
- Highlight sparingly: a small share of the screen, at most two techniques at once.
- Check all chart marks and tile boundaries at 3:1 non-text contrast, both themes.

## 7. Minimal chart rules (only when no chart skill is available)

- Encode quantity with length (bars) and position (lines, dots).
- Bars start at zero; sort bars by value unless order is meaningful (time, stages).
- Prefer bullet graphs to gauges; avoid pies and donuts except for very unequal two- or three-part splits; no 3D; no secondary y-axis; no treemaps on action dashboards.
- Direct labels on series instead of a legend where possible.
- Action titles that state the finding ("Output fell 12% after the inverter fault"), not just "Output".
- Provide the numbers as an accessible table or text alternative.

## 8. Copy

- Action titles over topic titles where a finding is known.
- Units in labels and headers, not repeated in every value.
- Empty widgets say what will appear and when ("No faults reported this week").
- Avoid jargon from the data warehouse; use the role's terms.

## 9. Dashboard states

| State | What to show |
|---|---|
| First use / no data yet | What will appear and what creates it (first job completed, first invoice posted) |
| Loading | Per-widget skeletons in final layout |
| Partial | Loaded widgets usable; pending ones show skeletons |
| Error | Per-widget message with retry |
| Stale / offline | Last values with "Last updated" and a neutral offline marker |
| No permission | Widget hidden if never permitted; otherwise who grants access |
| Worst case | Very large and very small values, negative values, long labels, many series |
