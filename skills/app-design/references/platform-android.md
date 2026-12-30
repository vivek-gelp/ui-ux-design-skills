# Platform: Android

Last reviewed: 2026-12. Describes Android 16 with Material 3 Expressive (May 2025 onward). API-level details are tagged [U]; re-check per release.

Read before building native Android screens, or when adding Android-specific behaviour to a web app in a shell (for the shell itself read `platform-web-shell.md` first).

## Contents
1. Colour roles
2. Shape
3. Type
4. Adaptive layout and navigation
5. Components and when to use them
6. Back, edge-to-edge, insets
7. Motion
8. Accessibility

## 1. Colour roles
- Roles come in pairs: **X / on-X** (primary / on-primary, primary-container / on-primary-container, and the same for secondary, tertiary, error). Always draw text and icons in the on-X of their fill.
- Containers carry lower emphasis than solid fills.
- Elevation is a **tonal surface-container ladder** (lowest, low, default, high, highest), not shadows or tint overlays.
- Users can select contrast levels (standard, medium, high) on Android 14+; support them.
- Dynamic colour derives a scheme from wallpaper or a seed. If a brand colour must survive dynamic colour, harmonise custom colours toward the primary hue.

## 2. Shape
Corner scale [V from component docs]: 0 / 4 / 8 / 12 / 16 / 20 / 28 / 32 / 48 / full.
Typical: dialog 28; bottom sheet top corners 28; side sheet 16; chip 8; text field 4 (top corners).
Expressive shapes and shape morphing are for emphasis (avatar, floating action button, loading indicator), used sparingly.

## 3. Type
- 15 baseline roles: Display, Headline, Title, Body, Label, each Large, Medium, Small. Expressive adds emphasized (heavier) variants for hero numbers, selected states and key headlines.
- Body large is 16 sp. Use sp so text follows the user's font scale; never fix the height of a text container (FL4).

## 4. Adaptive layout and navigation
Width classes in dp [V]: compact < 600, medium 600–839, expanded 840–1199, large 1200–1599, extra-large ≥ 1600. Height classes: compact < 480, medium 480–899, expanded ≥ 900.

| Situation | Navigation |
|---|---|
| Width or height compact | Short navigation bar, 3–5 destinations |
| Otherwise | Navigation rail (collapsed about 96 dp, expanded 220–360 dp) |
| Expanded and wider | Expanded rail or permanent drawer optional |

- Canonical layouts: list-detail, supporting pane, feed. Two panes from expanded width.
- A phone in landscape is medium width but compact height: no two-pane layout there.
- Design for expanded first, then specialise for medium and compact.
- On large screens (smallest width ≥ 600 dp) Android 16 ignores orientation, aspect-ratio and resizability restrictions, so every screen must handle any size [U: API 36 detail].

## 5. Components and when to use them
| Need | Component |
|---|---|
| The screen's one primary action | Floating action button (56 / 80 / 96 dp) |
| 2–6 related primary actions | FAB menu |
| One primary action with variants ("Save", "Save as…") | Split button |
| Mutually exclusive options | Connected button group (replaces segmented buttons) |
| Contextual page actions | Floating toolbar; docked toolbar replaces the bottom app bar |
| Indeterminate wait under about 5 s | Morphing loading indicator |
| Determinate progress | Linear or wavy progress indicator |
| Critical decision | Dialog |
| Subtask | Bottom sheet or side sheet |

Metrics [U: from a third-party summary of the component specs]: text field and search bar 56 dp tall; list rows 56 / 72 / 88 dp for one, two and three lines; menu item 48 dp; toolbar 64 dp. **Minimum target 48 × 48 dp, at least 8 dp apart** [V].

## 6. Back, edge-to-edge, insets
- **System Back works at every level**: close sheet or dialog → previous screen → exit at root. Support predictive back (the gesture previews the destination).
- No in-app back button duplicating system Back, except the top app bar's Up arrow.
- Edge-to-edge is enforced for apps targeting SDK 35+ [U]: draw behind system bars and pad content with window insets.
- In a wrapped web app: handle the hardware/gesture Back event from the wrapper and route it through the same close → pop → exit order.

## 7. Motion
Spring tokens (damping / stiffness) [V from component source]:
| Token | Damping | Stiffness | Use |
|---|---|---|---|
| Fast spatial | 0.9 | 1400 | Small components moving or resizing |
| Default spatial | 0.9 | 700 | Partial-screen (sheet, drawer) |
| Slow spatial | 0.9 | 300 | Full-screen transitions |
| Fast effects | 1.0 | 3800 | Small-component colour or opacity |
| Default effects | 1.0 | 1600 | Partial-screen effects |
| Slow effects | 1.0 | 800 | Full-screen effects |

- Spatial springs may overshoot slightly; effects springs never bounce.
- Pick speed by the size of the moving area.
- The "expressive" motion scheme is bouncier; use it for hero moments only. Operate screens use the standard scheme [U for exact expressive values].
- Legacy curves remain valid: emphasized decelerate `cubic-bezier(0.05, 0.7, 0.1, 1)` to enter, emphasized accelerate `cubic-bezier(0.3, 0, 0.8, 0.15)` to exit, standard `cubic-bezier(0.2, 0, 0, 1)`. Durations are tokenised from 50 to 1000 ms [U: read from a mirror of the tokens]. On native Android an accelerating exit is acceptable for elements leaving permanently (see `motion-feel.md`).

## 8. Accessibility
- TalkBack: content descriptions on every icon button; group related content; announce changes politely; test in each supported language, including regional languages.
- Font scale up to the largest setting; layouts reflow.
- Contrast levels and the high-contrast text setting honoured.
- Touch targets 48 dp even when the visual is smaller (extend the hit area).
