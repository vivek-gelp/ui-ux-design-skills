# Heuristic review checklist

Last reviewed: 2026-12

Twenty checks merged from Nielsen's ten heuristics, Shneiderman's eight golden rules and Norman's interaction principles, with duplicates folded together. Use it in step 5 of the review, after you have looked at the screenshots and walked the top flow.

## Contents
1. How to score
2. The review order (before scoring)
3. The twenty checks
4. Severity
5. Plane tag
6. Common misuses of "laws"

## 1. How to score
- Mark each check **pass**, **fail** or **not assessable** (say why: no flow to walk, screenshot only, state not rendered).
- A fail needs evidence you can point to: a screenshot and region, a selector, or a file and line. No evidence, no finding.
- One check can produce several findings. Write each one separately in the finding format (see `report-format.md`).
- Score what is on screen, not what the builder intended. If you were given the builder's rationale, set it aside.
- These checks are **inspected** judgments. Never label them measured.

## 2. The review order (before scoring)
Run these in order, so early impressions are not overwritten by detail.
1. **Two-second impression.** Before reading anything: what is this screen for, what is the one thing to do, where does the eye land? Write it down in one line.
2. **Task walk-through of the top flow** using Norman's seven stages: goal → plan → specify the action → perform → perceive the result → interpret it → compare with the goal. At each screen ask "what can I do here?" and "what just happened?". Note every stage where the answer is unclear.
3. **Hierarchy and squint.** Blur your view of the screenshot (or imagine it at arm's length). The focal element should still lead; nothing should be harsh.
4. **States vs the state matrix.** Compare what exists with the required set: empty (first use, cleared, no results, no permission), loading, partial, error, success, offline, dense, worst-case content. Missing states are findings, and the empty, loading and error distinction is Floor (FL14).
5. **Consistency.** Same thing, same name, same icon, same place, across screens.
6. **Copy.** Verbs on buttons, error formula, sentence case, no happy talk.
7. **Motion**, if it can be run (`motion-review.md`).

## 3. The twenty checks
| # | Check | Pass looks like | Typical failure |
|---|---|---|---|
| 1 | System status is visible | Current place, selection, mode and progress are always shown; nothing consequential happens silently | Silent saves; unclear sync state; spinner with no context |
| 2 | Feedback for every action, scaled to its weight | Press state within 100 ms; small acknowledgement for frequent actions, clear confirmation for rare big ones | Button with no pressed state; big celebration for a routine save |
| 3 | The user's language and real-world order | Words the users use (or the incumbent tool uses); natural ordering | Internal jargon ("entity", "master record"); raw codes |
| 4 | Exits, undo and reversal | Cancel and Back everywhere; undo for destructive and bulk actions | Delete with no undo; wizard with no Back; modal trap |
| 5 | Internal consistency | One term, icon and position per concept | "Delete", "Remove" and "Trash" for the same act |
| 6 | Platform conventions | Back, navigation, sheets and text fields behave as the platform expects | Broken browser Back; custom controls that ignore system settings |
| 7 | Error prevention and constraints | Pickers for bounded values, sensible defaults, invalid options unavailable, warnings before loss | Free-text dates; destructive button beside Save; no unsaved-changes warning |
| 8 | Recognition over recall | Options visible or one step away; data carried between steps; recents | Must remember a code from the previous screen; hidden commands |
| 9 | Accelerators for experts | Shortcuts, bulk actions, saved views, command palette in sovereign apps | Power users forced through the novice path every time |
| 10 | Minimal; hierarchy serves the goal | One focal element; rare options moved back | Everything equal weight; decoration competing with the task |
| 11 | Errors: plain, specific, constructive, input kept | What happened, why, how to fix, next to the problem; nothing typed is lost | "Invalid input"; error at the top of a long form; cleared fields |
| 12 | Help in context | Short help where the question arises; searchable if long | Help only in a separate manual |
| 13 | Signifiers on every action | Anything clickable looks clickable and the reverse | Links styled as body text; clickable cards with no cue; styled text that does nothing |
| 14 | Natural mapping | Controls sit next to and move like the thing they affect | Settings order differs from the preview order |
| 15 | Coherent conceptual model; honest labels | Users can predict results; labels say what happens | "Archive" that deletes; unclear device-to-device sync |
| 16 | Discoverability of primary actions | Main actions visible without long-press, hover or hunting | Key action only in an overflow menu |
| 17 | Closure at the end of flows | A clear end with confirmation and the next step | Flow ends on a blank form or a vanished modal |
| 18 | User in control; no surprises | No autoplay, no unexpected navigation, no auto-advancing carousels without controls | Focus jumps; content shifts under the finger |
| 19 | Universal usability | Works for novices and experts, keyboard and touch, small and large text, all supported scripts | Desktop-only affordances; English-only layout that clips other scripts |
| 20 | No mode errors | Modes avoided, or the current mode is loud and obvious | Hidden edit mode; same key doing different things unannounced |

## 4. Severity
| Severity | Meaning | Report tier |
|---|---|---|
| 4 | Blocks the task, loses data, excludes users, or breaks a Floor rule | Floor (must fix) |
| 3 | Major: users will fail or struggle often | P1 |
| 2 | Minor: slows or confuses, workaround exists | P2 |
| 1 | Cosmetic or finish | P3 |
| 0 | Not a problem | — |

Rate by frequency (how many users, how often) × impact (how bad when it happens) × persistence (does it keep happening once learned). A rare problem that loses money or data is still a 4.

## 5. Plane tag
Tag every finding with the plane where its cause lives: **Strategy** (wrong goal or audience), **Scope** (missing or surplus features), **Structure** (navigation, flow, information architecture), **Skeleton** (layout, placement, controls) or **Surface** (visual). If most serious findings are Scope or Structure, say so in the verdict: polishing the surface will not fix them, and the work belongs in app-design rather than in a list of fixes.

## 6. Common misuses of "laws"
- **Hick's law** concerns time to choose among unfamiliar, equally likely options. Do not fail a screen for having many options if they are sorted, grouped, searchable or familiar. Count decisions, not items.
- **Choice overload** mostly does not replicate. Recommend defaults, filters and comparison before recommending removal.
- **Miller's 7±2** is not a menu limit. Never write "more than 7 items" as a finding.
- **Doherty's 400 ms** is a target, not a perceptual constant. Use the 0.1 / 1 / 10 s response ladder in `numbers.md`.
- **Aesthetic-usability effect** cuts both ways: a polished screen hides problems in a quick look. Judge task success, not attractiveness.
