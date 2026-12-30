# Motion review

Last reviewed: 2026-12

Read this when the UI animates and can be run (a page, prototype or recording). Screenshots cannot show motion: if you only have stills, mark motion as NOT MEASURED and list what a human should check.

## Contents
1. What the scripts tell you
2. How to look at motion
3. Should it animate at all?
4. Durations and easing
5. Springs and bounce
6. Mechanics
7. Reduced motion and safety
8. Haptics and sound

## 1. What the scripts tell you
- `shoot.py` renders once with `prefers-reduced-motion: reduce` and lists animations still running; each is a suspect against FL10 that you confirm by looking.
- `lint_static.py` flags `transition: all`.
- `shoot.py` reports a layout-shift score during load as a lab proxy.
- Nothing else about motion is measured. Durations, curves, interruptibility and feel are inspected.

## 2. How to look at motion
1. Trigger each animation at normal speed, then slow it 2–5× (browser DevTools animation panel, or `document.getAnimations().forEach(a => a.playbackRate = 0.25)` in a hook) and step through frames.
2. Check the transform origin: popovers should grow from their trigger; modals stay centred.
3. Interrupt it: click again mid-animation, open and close quickly, scroll during a transition. It must retarget smoothly and never block input.
4. Gesture-driven motion (drag, swipe, sheets) needs a real device: mark it "needs a human" if you cannot.

## 3. Should it animate at all?
Decide by how often the user sees it [single-author taste rule, widely adopted; not research]:
| Frequency | Motion |
|---|---|
| Hundreds of times a day (typing, list navigation, command palette) | None |
| Tens of times a day (toggles, tabs, row actions) | Remove or make very short |
| Occasional (dialogs, drawers, toasts) | Standard |
| Rare or first time (onboarding, success moments) | Expressive allowed |

Valid purposes: orient, show a state change, explain a relationship, give feedback, avoid a jarring jump. If none applies, recommend removing it. Operate-mode screens (apps, dashboards, admin) get precise, quiet motion; expressive motion belongs to rare moments.

## 4. Durations and easing
| Element | Typical duration |
|---|---|
| Press, hover, toggle | 100–160 ms |
| Tooltip, small popover | 125–200 ms |
| Dropdown, select | 150–250 ms |
| Dialog, drawer, sheet, toast | 200–500 ms |
| Full-screen transition on mobile | about 300 ms, up to about 375 ms |
| Anything functional | under about 1 s |

- Exit about 70–85% of the enter duration; desktop faster than mobile; duration grows with distance and area.
- Stagger lists by 20–50 ms per item, capped in total, never blocking interaction.
- Anything that responds to user input starts fast: ease-out. On the web use ease-out for both enter and exit (exit shorter). An accelerate curve is acceptable only for a permanent exit in a native Android context using its motion tokens.
- Linear only for progress indicators and continuous marquees.
- Findings: an ease-in start on a user-triggered action reads as lag (P2); a 600 ms dropdown is too slow (P2); identical fade-in on every element is a generic tell (P3).

## 5. Springs and bounce
| Situation | Expect |
|---|---|
| Web, fixed motion | Duration plus curve |
| Gesture-driven, interruptible | Spring, about 0.5 s, little or no bounce |
| Native Android | Platform motion tokens (critically damped effects; spatial springs) |
| Native iOS | System components and system springs |
| Operate mode on any platform | No visible bounce |
| Persuade or Experience hero moment | Some bounce allowed, in one place |

Colour and opacity never bounce. Nothing scales from 0: start around 0.9–0.97 with opacity; pressables shrink to about 0.97 when pressed.

## 6. Mechanics
- Animate only `transform` and `opacity` (exceptions: `clip-path`, a measured accordion height). Never `transition: all`. [Reflex]
- Use CSS transitions for UI that can be re-triggered quickly (they retarget); keyframe animations restart.
- First tooltip delayed; neighbouring tooltips then open instantly.
- Command palettes and other high-frequency surfaces open with no animation.
- Animation never blocks input; everything is interruptible. [Floor FL11]

## 7. Reduced motion and safety
- With reduced motion on: keep opacity and colour changes, drop movement, zoom and parallax. Gentler, not zero. [Floor FL10]
- No more than three flashes per second. [Floor FL10]
- Anything that moves automatically for more than 5 s (carousels, marquees, animated backgrounds) has pause, stop or hide. [Floor FL10]
- Autoplaying sound needs a control at once. [WCAG 1.4.2]

## 8. Haptics and sound
- System haptics only for their documented meaning (success, warning, error, selection, impact), mapped consistently, matched in strength to the visual, never the only channel, and switchable off.
- In noisy or field contexts, a haptic on scan and submit is more reliable than a sound or a toast.
- In a web or PWA shell, haptics need a native plugin; do not assume them in a browser.
- Feel claims ("feels 10× better") are not evidence; judge whether cues are congruent and synchronous with the visual (within about 100 ms).
