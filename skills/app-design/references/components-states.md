# Components and states

Last reviewed: 2026-12

Read before building controls, lists, overlays, notifications, settings or search, and before designing any empty, loading, error, success or offline state.

## Contents
1. Controls
2. Empty states
3. Loading and waiting
4. Errors
5. Success and confirmation
6. Overlays
7. Notifications
8. Settings
9. Search and filters
10. Command palette

## 1. Controls
- **Signifiers (Floor, FL13).** Looks clickable → is clickable; is clickable → looks it.
- **Sourcing order (Reflex):** native element → accessible primitive (one that implements the WAI-ARIA Authoring Practices keyboard behaviour) → hand-rolled last. Keyboard behaviour comes from the primitive.
- **Compose from the existing system first.** A new component needs a stated reason. Before creating a component system, inventory the interface: screenshot every button, input, card and colour in use, then consolidate.
- **Constraints beat error messages**: pickers for bounded values, invalid options unavailable, correct input types.
- **Frequent controls never move.** Position becomes habit; moving a control breaks it. Content may change; chrome stays.
- **Icons**: one family, one stroke weight; selected state by fill or weight, not colour alone; 16 inline, 20 in buttons, 24 standalone. Label icons unless they are universally known (search, close). Every icon-only button has an accessible name (FL12).
- **Disabled controls**: explain why they are unavailable (tooltip or helper text) unless the reason is obvious from the screen (nothing selected). Never disable submit in advance (see `forms.md`).

## 2. Empty states
Floor (FL14): loading, empty and error are always distinguishable; never a blank container.

Formula: **what will appear here + why it is empty + the one action that fills it.**
| Kind | Content |
|---|---|
| First use | "Your inspections will appear here. Start one from today's jobs." + primary action |
| No results | Echo the query ("No jobs match 'pump 14'"), offer "Clear filters" and a spelling-tolerant suggestion |
| Cleared | "All caught up" plus what happens next; Undo if just cleared |
| No permission | What is restricted and who can grant access ("Ask your site manager for approval rights") |
| Error-caused | Treat as an error (section 4), not as empty |

An illustration is allowed only when it carries meaning. A bottom-bar tab is never hidden because it is empty.

## 3. Loading and waiting
Response ladder (details and tags in `numbers.md`):
| Wait | Show |
|---|---|
| ≤ 100 ms | The result; press state at minimum (FL11) |
| 100 ms – 1 s | Nothing, or an indicator armed after 150–300 ms that then stays at least 300–500 ms |
| 1 – 10 s | Skeleton for a known layout; spinner for an action or one module; label in the busy button ("Saving…") |
| > 10 s | Determinate progress, estimate, Cancel, let the user keep working, notify when done |
| Stuck | After about 10–15 s turn into a real error with Retry |

Skeleton rules:
- Mirrors the final layout so nothing shifts when content arrives.
- For content regions, not for button actions, uploads or conversions.
- Not a substitute for speed.
- Per-widget loading with freshness ("Updated 2 min ago"); never block the whole page for one slow part.

Making waits feel shorter:
- Explain and estimate; unexplained, uncertain waits feel longer [V].
- Show named steps and counts ("Uploading 3 of 8 photos").
- Start early (upload when the file is chosen) and finish early (show partial results).
- Rotating messages need 4–6 s each to be read. Never stall at 99%.
- **Honesty (Floor, FL20):** narrate real work only; never add artificial delay or a staged "Verifying…" over an instant result. If users might doubt an instant result, show what was checked.

Mark busy regions with `aria-busy="true"` and announce completion politely.

## 4. Errors
Floor (FL15): **what happened + why (if known) + how to fix it**, in the user's words, in place, with a way forward. Reference codes go in secondary text. No blame, no jokes when something was lost. Never "Something went wrong" alone; never a dead end.

Placement:
| Scope | Pattern |
|---|---|
| One field | Inline under the field, icon plus text (see `forms.md`) |
| One module | Inline in the module with Retry; the rest of the page still works |
| Whole page | Banner at the top with the fix |
| Nothing can render | Full-page error with Retry, a way home and a contact route |

Copy formulas are in `microcopy.md`.

## 5. Success and confirmation
- Every completed action is confirmed (Reflex). Scale the feedback to the action's weight: a subtle state change for frequent minor actions; a clear confirmation for rare major ones.
- Flows end on a confirmation screen with what happened, a reference if relevant, and the next step. Endings are remembered (peak-end).
- **Undo over "Are you sure?"** for reversible actions. Confirm only irreversible or destructive ones. For catastrophic ones, require a specific act (type the project name). Every unnecessary confirmation trains people to click through the important one [V].
- **Optimistic updates**: apply at once, reconcile in the background, roll back visibly (with Undo or an error) if it fails.

## 6. Overlays
- **Sheets and side panels for subtasks; dialogs only for decisions that must block.** Modal-by-default is a generated-UI tell.
- Focus moves into the overlay, is trapped while it is open, and returns to the trigger on close (FL7). Escape closes non-blocking overlays.
- Popovers grow from their trigger; dialogs stay centred.
- A dialog names the action and its consequence; buttons are verbs ("Delete 3 photos" / "Keep photos"), never OK / Cancel.
- Hover and focus content (tooltips) can be dismissed without moving the pointer, can be hovered, and stays until dismissed.

## 7. Notifications
Pick the lowest tier that works: **inline status → toast → banner → dialog → in-app inbox → push or email.**
- Toasts last 4–10 s, are announced through a polite live region, never carry the only copy of critical information, and include Undo for destructive actions.
- Banners persist until resolved or dismissed; one at a time per region.
- Push and email belong to the consumer skill's rules if it is installed.

## 8. Settings
- Group by the user's mental model, not the code's. Most-changed settings first.
- Toggles apply immediately; groups of dependent fields use an explicit Save.
- Show the current value in the row ("Language: Tamil").
- Add search above about 20 settings.
- Respect system settings (theme, text size, reduced motion) with an in-app override.

## 9. Search and filters
- A visible search field on content-heavy apps, not an icon hiding a field.
- Typo-tolerant; recent searches; results update as the user types where fast enough.
- Filters show as removable chips with one "Clear all". Filter state lives in the URL on the web.
- On phones, a filter sheet shows a live result count on its apply button ("Show 24 jobs").
- Facet values with zero results are disabled with their count, not hidden.

## 10. Command palette
For sovereign desktop tools:
- One shortcut opens and closes it (commonly Cmd/Ctrl+K).
- Every action is a named command with its shortcut, defined while the UI is designed, not retrofitted.
- Fuzzy search; shortcuts shown beside commands; recent commands first.
- No open animation; it is used too often.
