# Roles, permissions, density and keyboard use

Last reviewed: 2026-12

Contents
1. Roles and permissions in the UI
2. Hide versus disable
3. Permission-aware states
4. Density
5. Keyboard and accelerators
6. Command palette
7. Removing excise
8. Learning in place
9. Perpetual intermediates

Sources of ideas: Cooper (posture, excise, intermediates), SAP Fiori (role-based design, hide vs disable), NN/g complex-application guidelines, Salesforce and Atlassian density settings, Linear/Superhuman command-palette practice.

---

## 1. Roles and permissions in the UI

- List roles in PRODUCT.md with each role's top tasks and what they may never do. Design the home and navigation per role.
- Navigation shows only areas the role can use. A user with no access to Finance does not see a Finance section.
- Within a screen, content and actions follow the rules in section 2.
- Users with several roles: a visible role or workspace switcher, or a combined home grouped by role.
- Admins get a "view as role" preview so they can check what others see.
- Permission changes take effect without a reinstall and are explained if they remove something the user had ("Your access to Purchasing ended on 1 Dec. Ask an admin to restore it.").

## 2. Hide versus disable

Where sources disagree, the rule here is:

| Situation | Treatment |
|---|---|
| The role can never perform the action | **Hide** it |
| Available to the role, but not right now (nothing selected, wrong status, missing data) | **Disable with a visible reason** (tooltip on focus and hover, or helper text) |
| Selection-dependent toolbar action, nothing selected | Disabled until selection |
| Line-item action that applies only to some rows | Show it; on use, explain why it cannot apply to this row, rather than greying it silently |
| Online-only feature while offline | Disabled with "Needs a connection" or hidden if it would clutter a field screen |

- A disabled control without an explanation is a dead end. The reason names what would make it available.
- Disabled controls must remain readable (contrast still meets the non-text minimum for the control boundary; the label stays legible).
- Never make a control look enabled and then refuse on click without saying why.

## 3. Permission-aware states

- No-access empty state: what this area is for, that access is restricted, who grants it, and a request action if one exists.
- Partially visible data: say what is hidden ("Salary columns hidden for your role") rather than showing blanks.
- Access-denied on a deep link: same pattern, never a generic error page.

## 4. Density

- Sovereign screens default to a 40 px row height with compact options (32, 24) and a comfortable one (48), chosen by the user and remembered.
- Density is a theme dimension: it changes row height, padding and control height together, not just font size.
- Compact density keeps text at least 12 px and table body at 14 px or more; it removes padding, not legibility.
- Touch devices never get the 24 px row option; targets stay at least 44–48 px on touch.
- Field screens are always the comfortable end; no density toggle there.
- Do not reduce density by hiding frequently used information. Reduce clutter by removing noise, not capability.

## 5. Keyboard and accelerators

For sovereign screens:
- Every action reachable by keyboard; tab order follows visual order; focus always visible and never hidden behind sticky headers or footers.
- Shortcuts for the most frequent actions, decided when the screen is designed, not added later. Show them next to the action (menu items, tooltips) and in a cheat sheet opened with "?".
- Common set to consider: `/` focus search, `j`/`k` or arrows to move through rows, `x` select row, `Enter` open, `e` edit, `Esc` close panel or cancel edit, Ctrl/Cmd+Enter submit a form or textarea, Ctrl/Cmd+S apply draft where users expect it.
- Shortcuts never fire while typing in a field (except modified ones like Ctrl/Cmd+Enter).
- Enter submits single-line dialogs; it does not submit multi-line text.
- Inline row add and Tab across cells in editable grids.
- No animation on actions performed tens or hundreds of times a day (row selection, list navigation, palette open).
- Avoid modes; where one exists (bulk-select mode, edit mode), make it loudly visible and easy to leave.

## 6. Command palette

- One shortcut opens and closes it (commonly Ctrl/Cmd+K). It opens instantly with no animation.
- Every action is a named command with its shortcut shown beside it; navigation targets and records are searchable too.
- Fuzzy matching; recent commands first; results scoped to the current context first.
- Commands respect permissions (the hide rule applies).
- The palette is an accelerator, never the only route to an action.

## 7. Removing excise

Excise is work the tool demands that does not advance the user's goal. Remove:
- Re-entering data the system already has (prefill from the related record, last-used values, defaults inferred from context such as site, project or date).
- Navigation hops to look something up (show it inline or in a side panel).
- Confirmation dialogs for reversible actions (use undo).
- Re-applying filters and column settings every visit (persist them).
- Copying between this tool and the incumbent (offer import, paste and export).

## 8. Learning in place

From the NN/g complex-application guidance, rewritten as rules:
- Safe exploration: undo and drafts make it safe to try things.
- Teach efficient methods in context ("Tip: press X to select all on this page"), shown at the moment of use and dismissible.
- Flexible pathways: the same outcome reachable by menu, shortcut, palette and bulk action.
- Ease movement between primary and secondary information with side panels and previews instead of page changes.
- Salience by subtraction: make the important thing visible by removing noise around it.

## 9. Perpetual intermediates

Most users are neither beginners nor experts for long.
- Optimise the middle: clear labels, visible primary actions, predictable placement.
- On-ramps for beginners: good empty states, sample data where appropriate, contextual tips. No forced tours.
- Accelerators for experts: shortcuts, palette, bulk, saved views, density.
- Frequently used controls never move between releases or between screens; content changes, chrome stays put.
