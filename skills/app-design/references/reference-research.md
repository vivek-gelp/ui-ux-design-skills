# Reference research

Last reviewed: 2026-12

Read at Step 4, when the task pattern is unfamiliar or users will arrive with strong expectations from other apps (checkout, job checklists, approvals, chat). The aim is to learn what users already expect, then design our own surface.

## Contents
1. Two kinds of reference
2. Procedure
3. Tools and fallbacks
4. What to record
5. Rules

## 1. Two kinds of reference
| Kind | Examples | Use for | Never use for |
|---|---|---|---|
| Pattern libraries of shipped apps | Mobbin, Refero, Page Flows; official design-system pattern pages | Operate work: what flows and screens real products use for this task | Copying a screen or a brand |
| Galleries of visual work | Dribbble, Godly, Land-book | Persuade-mode mood only, when exploring a look | Patterns. Many shots are unshippable concepts and are a source of the generic AI look |

## 2. Procedure
1. **State the question as a task pattern.** "How do field-service apps show a job checklist offline?" not "inspiration for checklists".
2. **Search.** If a pattern-library connector is available, search flows and screens for the task. Otherwise web-search for shipped products, their help-centre screenshots and official pattern documentation (platform guidelines, mature design systems).
3. **Triangulate at least 3 shipped examples**, ideally from different companies and including the incumbent tool users know.
4. **Record what is common** (that is the expectation: deviate only with a reason) and **what varies** (that is where you have freedom).
5. **Extract the pattern in words**: steps, controls, states, copy conventions. Do not copy a screen, layout or visual style.
6. **Diverge in surface.** Keep the expected behaviour; make the look this product's own (the directions skill handles the look).
7. **Write it down** in PRODUCT.md under "Conventions users will expect", naming the products checked and the date.

## 3. Tools and fallbacks
- Name capabilities, not tool identifiers; connectors change often. If a pattern-library connector is present, use it; if not, web search plus official pattern docs; if neither is available, skip the step and say so in the summary.
- Nothing in this procedure requires a paid connector.

## 4. What to record
```markdown
## Conventions users will expect
### Offline job checklist (checked 2026-12-13: product A, product B, product C, plus the spreadsheet users have today)
- Common: one item per row with a large checkbox; photo attached per item; progress count in the header; submit only when required items are done.
- Varies: whether optional items are collapsed; where notes go.
- Our decision: follow the common pattern; collapse optional items (they are rare for our users).
```

## 5. Rules
- Never clone a real brand's look, DESIGN.md or screens (trade-dress and impersonation risk).
- Prefer evidence of use (shipped products, platform guidance) over popularity in galleries.
- Three examples that agree beat one beautiful example.
- If research contradicts a platform convention, follow the platform unless the users' incumbent tool says otherwise.
