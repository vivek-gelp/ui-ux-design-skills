# Web floor checklist

Last reviewed: 2026-12. Applies to web pages, PWAs and web apps wrapped in a native shell (for example Capacitor).

Read this when the thing under review runs in a browser or web view. It lists mechanical web rules in our own words, says which script checks each one, and gives the fix. Items marked Floor map to `floor.md`.

## Contents
1. Keyboard and focus
2. Forms and input
3. Navigation, URL and state
4. Touch and the web-in-a-shell case
5. Layout and content robustness
6. Feedback and waiting
7. Motion on the web
8. Theming and assets

Script key: **lint** = `lint_static.py`, **shoot** = `shoot.py` with `measure.js`, **axe** = `axe_run.py`, **I** = inspect.

## 1. Keyboard and focus
| Rule | Tier | Check |
|---|---|---|
| Every control reachable and operable with the keyboard; behaviour follows the WAI-ARIA Authoring Practices for that widget | Floor FL7 | shoot (focus walk), axe, I |
| A visible `:focus-visible` style on every focusable element, at least 3:1 against its surroundings | Floor FL7, FL1 | shoot (indicator present, outline contrast), lint (`outline: none` without replacement) |
| Focus never hidden behind sticky headers, footers, cookie bars or chat bubbles | Floor FL7 (SC 2.4.11) | shoot (covered-at-every-sample-point test) |
| Focus moves into an opened dialog, stays there, and returns to the trigger on close | Floor FL7 | I (open it with a `--hook` script and Tab through) |
| No positive `tabindex`; DOM order matches visual order | Reflex | lint, shoot (upward jumps) |
| Links are `<a href>`; actions are `<button>`. No click handlers on `div`/`span` for navigation | Floor FL7 | lint |
| Enter submits a form; Ctrl/Cmd+Enter submits a textarea form | Reflex | I |
| Clicking a label focuses or toggles its control (label and control share a hit area) | Reflex | I, lint (labels) |

## 2. Forms and input
| Rule | Tier | Check |
|---|---|---|
| Every field has a visible, programmatic label; placeholders are examples, never the label | Floor FL12 | lint, axe |
| Correct `type`, `inputmode` and `autocomplete` on every input (WCAG 1.3.5 for personal data) | Reflex (AA where personal data) | lint |
| Codes, phone numbers and OTPs use `type="text" inputmode="numeric"`, never `type="number"`; OTP adds `autocomplete="one-time-code"` | Reflex | lint |
| Paste is never blocked; password managers and passkeys work | Floor FL17 | lint |
| Mobile inputs render at 16 px or more (smaller triggers zoom in iOS Safari) | Floor FL3 | shoot |
| Submit stays enabled until the request starts; while submitting it keeps its label, shows progress and ignores repeat presses | Reflex | I |
| Validate on blur, not on every keystroke (except strict-rule fields); messages sit next to the field and persist | Reflex | I |
| On a failed submit: keep every value, show an error summary, move focus to the first error | Floor FL16 | I (submit empty with a hook) |
| Warn before leaving with unsaved changes | Reflex | I |
| Items that open a further step end with an ellipsis ("Rename…") | Finish | I |

## 3. Navigation, URL and state
| Rule | Tier | Check |
|---|---|---|
| The URL reflects meaningful state: filters, tabs, pagination, open panels; everything can be deep-linked | Reflex | I (change a filter, reload) |
| Browser Back and Forward work and restore scroll position | Reflex | I |
| `<title>` names the current screen | Reflex | I, axe |
| No dead ends: every screen offers a next step | Reflex | I |
| A skip link and a sensible heading outline on content-heavy pages | Reflex | axe, I |

## 4. Touch and the web-in-a-shell case
These apply to PWAs and wrapped apps as much as to sites. Make behaviour platform-correct; do not imitate native component visuals in HTML.
| Rule | Tier | Check |
|---|---|---|
| Targets at least 24×24 CSS px (legal floor); design default 48 | Floor FL6 / Reflex | shoot, axe |
| Zoom never disabled (`user-scalable=no`, `maximum-scale=1`) | Floor FL9 | lint, axe |
| Safe-area insets respected (`env(safe-area-inset-*)`) around fixed bars | Reflex | I (screenshots at 390 px) |
| `100dvh` rather than `100vh` for full-height layouts | Reflex | lint (hint) |
| `touch-action: manipulation` on controls; `overscroll-behavior: contain` inside sheets and drawers | Reflex | I |
| No hover-only affordances; hover styles wrapped in `@media (hover: hover)` so they do not stick after a tap | Reflex | I |
| Android system Back closes the top sheet, then pops the screen, then exits; no duplicate in-app Back beyond the app bar's Up | Reflex | H (device) |
| iOS edge-swipe Back is not blocked by horizontal gestures | Reflex | H (device) |
| Every gesture has a visible single-pointer alternative | Floor FL8 | I |
| System font scale and reduced motion honoured; haptics via a native plugin, not assumed (`navigator.vibrate` is missing in iOS Safari) [U for the iOS detail] | Reflex | I |
| Manifest does not lock orientation unless essential | Floor FL9 | lint |

## 5. Layout and content robustness
| Rule | Tier | Check |
|---|---|---|
| No horizontal scrolling at 320 and 390 px | Floor FL4, FL5 | shoot |
| Text containers use `min-height`, never fixed heights; nothing clips at 200% text or in tall scripts | Floor FL4 | shoot (clipped text, fixed-height probe, text-200 render) |
| Flex and grid children that hold text get `min-width: 0`; long strings wrap (`overflow-wrap: anywhere`) | Reflex | shoot (overflow offenders) |
| Truncation is deliberate (line clamp or ellipsis) and never hides decision-critical text without an escape | Reflex | shoot (ellipsis list), I |
| Worst-case content tested: long names, empty lists, 1 vs 1,000 items, every supported script | Floor FL14 | I (feed long data with a hook) |
| Body text 16 px; nothing under 12 px; line length about 45–75 characters | Floor FL3 / Reflex | shoot |
| Images have explicit dimensions or aspect ratio | Reflex | lint |
| Lists longer than about 50 rows are virtualised or paginated | Reflex | I |
| Brand and code terms marked `translate="no"` | Finish | I |

## 6. Feedback and waiting
| Rule | Tier | Check |
|---|---|---|
| Every press shows a response within 100 ms | Floor FL11 | I (press states in screenshots), H (device) |
| Loading, empty and error are distinct; never "No items" while loading; never a blank region | Floor FL14 | I (render each state with a hook) |
| Busy indicators appear after about 150–300 ms and then stay at least 300–500 ms (no flicker); no staged "verifying…" over an instant result | Reflex / Floor FL20 | I |
| Skeletons match the final layout (no shift); layout shift during load under 0.1 | Reflex | shoot (CLS lab proxy) |
| Toasts are announced politely, stay 4–10 s, carry Undo for destructive actions, and are never the only record of something critical | Reflex | I |
| Destructive actions are undoable, or confirmed by a dialog that names the action | Reflex | I |

## 7. Motion on the web
Details in `motion-review.md`. Mechanical items: animate only `transform` and `opacity` (lint flags `transition: all`); honour `prefers-reduced-motion` (shoot lists animations still running under reduce); anything auto-moving for more than 5 s has a pause control.

## 8. Theming and assets
| Rule | Tier | Check |
|---|---|---|
| `color-scheme` set on the root; `theme-color` meta matches the page background | Reflex | I |
| Dark theme is its own mapping, re-verified for contrast (not an inversion) | Floor FL1 for the pairs | contrast.py (both themes) |
| Native `<select>` and form controls given explicit colours in dark mode | Reflex | I (dark screenshots) |
| Fonts subset and preloaded; video instead of animated GIF | Reflex | I |
| Test on throttled CPU and network | Reflex | H or a throttled run |
