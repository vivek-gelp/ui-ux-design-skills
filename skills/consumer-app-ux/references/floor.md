# Floor rules

Last reviewed: 2026-12. The same file ships in several skills of this set; keep the copies identical.

A Floor rule is never broken in shipped UI. There is no override, not even at the user's request; if asked, decline that element, say why in one line, offer the compliant alternative and continue with the rest. Rules marked *(when …)* apply only in that context. IDs are stable: other files cite them as `FL<n>`.

Tags: [V] checked against a primary source, [S] standard practice, [U] unverified (none of the Floor rules below rely on [U] numbers).

## Perceivable
- **FL1 Contrast** [V]. WCAG 2.2 AA: body text 4.5:1; large text (at least 24 CSS px regular, or 18.66 CSS px bold) 3:1; UI component boundaries, focus indicators, meaningful icons and chart marks 3:1 against their neighbours. Check every theme. APCA is reported as an advisory second number, never as the gate.
- **FL2 Not colour alone** [S]. Status, errors, selection and categories also carry text, an icon, shape or position.
- **FL3 Text size** [S]. Web body at least 16 px; nothing below 12 px; inputs on mobile web at least 16 px (smaller triggers iOS zoom). Native: iOS body 17 pt, minimum 11 pt; Android body 16 sp.
- **FL4 Resize and reflow** [V]. Text scales to 200% with no loss; layout reflows at 320 CSS px with no two-way scrolling; text-spacing overrides (line height 1.5, paragraph 2, letter 0.12, word 0.16 em) do not clip. Never fix the height of a container that holds text: use `min-height`.
- **FL5 No broken phone layout** [S]. No horizontal overflow, clipped labels or overlapping controls at 320 and 390 px widths.

## Operable
- **FL6 Target size** [V]. Every pointer target at least 24×24 CSS px or spaced so a 24 px circle does not overlap a neighbour (SC 2.5.8). This is the legal minimum; the design default is 44–48 on touch (see numbers card).
- **FL7 Keyboard and focus** [V]. Everything operable by keyboard; no trap; focus order follows visual order; focus always visible (3:1) and never hidden under sticky chrome. Never remove an outline without a replacement.
- **FL8 Gesture alternative** [V]. Every gesture or drag has a visible single-pointer alternative (SC 2.5.1, 2.5.7).
- **FL9 Zoom and orientation** [V]. Never disable zoom (`user-scalable=no`, `maximum-scale=1`); never lock orientation unless essential.
- **FL10 Motion safety** [V]. Reduced-motion preference honoured (keep opacity and colour changes, drop movement, zoom, parallax); no more than 3 flashes per second; anything auto-moving for more than 5 s can be paused.
- **FL11 Responsive input** [V]. Every action shows a visible response within 100 ms (press state at minimum). Animation never blocks input; every animation is interruptible.

## Understandable
- **FL12 Name, role, value** [V]. Every control exposes an accessible name, role and state; icon-only buttons have a name; the visible label is part of the accessible name; status messages are announced without moving focus.
- **FL13 Signifiers** [S]. If it looks actionable it is actionable, and if it is actionable it looks it.
- **FL14 States designed** [S]. Before build, every screen has its applicable states specified: empty (first use, cleared, no results, no permission), loading, partial, error, success, offline, dense, worst-case content. Loading, empty and error are always distinguishable; never a blank container; never "No items" while loading.
- **FL15 Errors that help** [S]. Say what happened, why (if known) and how to fix it, in the user's words, next to the problem, with a way forward (retry, edit, contact). Never "Something went wrong" alone; no blame; no jokes when something is lost.
- **FL16 Input is never lost** [S]. Errors never clear what the user typed; on submit, show an error summary and move focus to the first error; long work autosaves as a draft. Never ask for the same information twice in one process (SC 3.3.7).
- **FL17 Accessible authentication** [V]. Paste, password managers and passkeys work; no cognitive test without an alternative (SC 3.3.8).

## Honest
- **FL18 No invented facts** [S]. No fake metrics, testimonials, logos, addresses, reviews or lorem ipsum in anything shipped or shown as real. Placeholder content is labelled as placeholder.
- **FL19 No deceptive patterns** [S]. None of the 18 types (sneaking, obstruction, forced action, comparison prevention, hidden costs, hidden subscription, preselection, hard to cancel, visual interference, fake social proof, trick wording, fake urgency, disguised ads, fake scarcity, addictive design, nagging, confirmshaming, currency confusion). Tests: cancelling takes no more steps than signing up; decline has the same visual weight as accept; full price including fees from the first price shown; no pre-ticked consent; no countdown without a real deadline.
- **FL20 No staged waits** [S]. Narrate real work only. No artificial delay and no fabricated "verifying…" sequence. The only permitted padding is a 300–500 ms minimum display that stops an indicator flickering.

## Context-specific
- **FL21 Offline core** *(when the app is used in the field or on unreliable networks)* [S]. The core workflow completes with no network; offline is shown as a neutral state, not an error.
- **FL22 Money moves visibly** *(when payments or transfers are involved)* [S]. Before confirmation show amount, payee, fees, rate and arrival time. Every payment shows one of pending, processing, success, failed or reversed, with time, a copyable reference and the next step. Retries are idempotent.
- **FL23 Agents preview first** *(when software acts for the user)* [S]. Irreversible, external, financial or data-sharing actions show a plain-language preview (what, to whom, cost) with Proceed / Edit / Do it myself before they run.
- **FL24 Legal and financial confirmation** [V]. Submissions with legal, financial or data consequences are reversible, checked, or confirmed on a review step (SC 3.3.4).

## Where the full checklists live
- WCAG 2.2 AA items beyond these (headings and landmarks, hover content, time limits, consistent help, change of context): the accessibility reference of the review skill, or the WCAG 2.2 quick reference.
- The numbers behind these rules: `numbers.md`.
