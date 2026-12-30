# Motion and feel

Last reviewed: 2026-12

Read before adding or changing any animation, transition, gesture, press state or haptic. Duration and spring numbers are also in `numbers.md`.

## Contents
1. Feedback first
2. Whether to animate
3. Durations
4. Easing and springs
5. Technique
6. Gestures
7. Reduced motion and safety
8. Haptics and sound
9. Reviewing motion

## 1. Feedback first
- **Every action shows a visible response within 100 ms** (Floor, FL11): a press state at minimum.
- Scale feedback to the action's weight: modest for frequent minor actions, substantial for rare major ones.
- **Animation never blocks input; everything is interruptible** (Floor, FL11). A user tapping during a transition gets their tap.
- Undo beats confirmation for reversible actions; optimistic updates make actions feel instant (see `components-states.md`).

## 2. Whether to animate
Decide by frequency (Reflex) [S, single-author taste]:
| How often a user sees it | Motion |
|---|---|
| 100+ times a day (typing, list navigation, command palette) | None |
| Tens of times a day (tab switch, row expand) | Remove or reduce to a quick fade |
| Occasionally (dialogs, drawers, toasts) | Standard |
| Rarely or first time (onboarding success, milestone) | Delight allowed |

Valid purposes only: orient (where did this come from), show a state change, explain a relationship, give feedback, avoid a jarring jump. If none applies, cut it.

Mode sets the ceiling: Operate surfaces get functional motion only, no visible bounce. Persuade and Experience moments may spend motion in one place.

## 3. Durations
Reconciled by element size [S unless tagged]:
| Element | Duration |
|---|---|
| Press, hover, toggle | 100–160 ms |
| Tooltip, small popover | 125–200 ms |
| Dropdown, select | 150–250 ms |
| Dialog, drawer, sheet, toast | 200–500 ms |
| Full-screen transition on mobile | about 300 ms, up to 375 [V] |
| Anything functional | under about 1 s |

- Exits take 70–85% of the entry duration [V].
- Desktop is faster than mobile; longer distances and larger areas take longer.
- Stagger lists by 20–50 ms per item, with a total cap; never make the user wait for the last item.

## 4. Easing and springs
**Anything that responds to user input starts fast (ease-out).** An ease-in start delays the first visible movement and reads as lag. On the web, use ease-out for both enter and exit, with a shorter exit. An accelerating curve is acceptable only for an element leaving permanently in native Android using the platform tokens.

| Situation | Use | Parameters |
|---|---|---|
| Web, fixed motion | Duration plus curve | ease-out `cubic-bezier(0.23, 1, 0.32, 1)`; on-screen move `cubic-bezier(0.77, 0, 0.175, 1)`; linear only for progress and marquees [S, single author] |
| Gesture-driven, interruptible | Spring | about 0.5 s, bounce 0–0.2 |
| Native Android | Material 3 spring tokens | spatial damping 0.9, stiffness 1400 / 700 / 300 by area; effects damping 1.0 [V] |
| Native iOS | System components and system springs | — |
| Operate surfaces, any platform | No visible bounce | damping at least 0.9 |
| Hero moment (Persuade, Experience) | Bounce allowed, one place | bounce 0.1–0.3 |

Colour and opacity never bounce.

## 5. Technique
Reflex:
- Animate only `transform` and `opacity` (exceptions: `clip-path`, and a measured height for accordions). **Never `transition: all`.**
- Use CSS transitions for UI that is re-triggered quickly (they retarget smoothly); keyframe animations restart.
- Never animate from `scale(0)`. Enter from 0.9–0.97 with opacity. Pressables scale to about 0.97 while pressed.
- Popovers and menus grow from their trigger (set `transform-origin`); dialogs stay centred.
- Tooltips: delay the first; once one is open, neighbours open instantly.
- Set the theme before first paint so the page does not flash.

## 6. Gestures
- **Every gesture has a visible single-pointer alternative** (Floor, FL8). Gestures are accelerators, never the only path.
- Track the finger 1:1, then animate to rest after a threshold, carrying the release velocity.
- Destructive swipe actions fire on gesture end, never mid-gesture; light actions may fire mid-gesture.
- Do not block the iOS edge-swipe back gesture; handle Android system back at every level (see the platform references).

## 7. Reduced motion and safety
Floor (FL10):
- Honour `prefers-reduced-motion` (and the native settings): keep opacity and colour changes, remove movement, zoom and parallax. Gentler, not zero; state changes must still be visible.
- No more than 3 flashes per second.
- Anything that moves automatically for more than 5 s can be paused, stopped or hidden.

```css
@media (prefers-reduced-motion: reduce) {
  * { animation-duration: 0.01ms !important; animation-iteration-count: 1 !important; scroll-behavior: auto !important; }
  .fade { transition: opacity 150ms ease-out; }
}
```
(Use the blanket rule only as a safety net; design the reduced variant deliberately.)

## 8. Haptics and sound
- Use system haptics only for their documented meanings: notification success, warning, error; impact; selection. Keep the mapping consistent. Match intensity to visual weight.
- Haptics and sound are never the only channel, and users can turn them off.
- In field and noisy settings, a haptic on scan and submit is more reliable than a sound or a toast.
- **Web and PWA:** the Vibration API (`navigator.vibrate`) is not supported in Safari on iOS, so web haptics cannot be relied on there [U: re-check current Safari support]. In an app wrapped with a native shell, use the shell's haptics plugin, which calls the native APIs. Treat haptics as a native or plugin feature, not a web one.
- Cross-modal cues (haptic plus visual) help only when synchronous (within about 100 ms) and congruent; mismatched cues create doubt. Claims of large "feel" gains are marketing.

## 9. Reviewing motion
- Watch at 2–5× slow motion (browser devtools animation panel) and step frames; check transform origins and that nothing jumps.
- Interrupt every animation: tap during it, reverse it, trigger it twice.
- Test gestures on a real device; a desktop simulator hides timing and thumb problems. List this as needing a human if no device is available.
