# Platform: iOS

Last reviewed: 2026-12. Describes iOS and iPadOS 26 (Liquid Glass). Items about iOS 27 (WWDC26) come from press coverage and are tagged [U]; re-check against the Human Interface Guidelines before relying on them.

Read before building native iOS screens, or when adding iOS-specific behaviour to a web app in a shell (for the shell itself read `platform-web-shell.md` first).

## Contents
1. Materials and chrome
2. Navigation
3. Sheets, menus and toolbars
4. Type and targets
5. Accessibility settings
6. Permissions and privacy
7. Onboarding and ratings
8. Icons
9. Motion and haptics

## 1. Materials and chrome
- Liquid Glass is a material for the **functional layer** (bars, controls, sheets) floating above content. Content leads; chrome recedes.
- Use standard SwiftUI or UIKit components; they adopt the material and its accessibility adaptations automatically.
- Remove custom backgrounds from navigation bars, tab bars and toolbars; custom fills fight the material and the scroll-edge effect.
- Custom glass only on the most important functional elements; **never glass on glass**; never glass as decoration in the content layer.
- Colour in chrome sparingly: system colours, or custom colours with light, dark and increased-contrast variants.
- Nested shapes are concentric with the device corners; controls trend toward capsules.
- **In a cross-platform web app, do not imitate glass** (see `platform-web-shell.md`).

## 2. Navigation
- **Tab bar for navigation only, never actions.** Actions go in a toolbar.
- Few tabs; avoid the "More" tab. Never hide or disable a tab; explain the empty state inside it.
- Tab labels are single words with filled symbols. Badges only for critical information.
- On iPhone the tab bar floats at the bottom and may minimise on scroll. Use the search tab role and let the system place it.
- iPad: the tab bar can become a sidebar; support arbitrary window sizes; use split views with inspector columns for complex structures.
- Back: leading back button plus the edge swipe. Never block the swipe.
- Search: bottom toolbar on iPhone; top trailing on iPad and Mac.

## 3. Sheets, menus and toolbars
- Sheets for subtasks, with detents; half sheets are inset from the edges. Dialogs (alerts) only for blocking decisions.
- Action sheets originate from the control that triggered them; set the source.
- Toolbars: group related items; never mix text and icons in one group; every icon has an accessibility label.
- The top actions of a context menu match the swipe actions for the same item.
- List section headers use **Title Case** from iOS 26.
- Prefer explicit dismissal to auto-dismissing, time-boxed UI.

## 4. Type and targets
| Thing | Value |
|---|---|
| Body | 17 pt (Dynamic Type "Body") [V] |
| Minimum text | 11 pt [V] |
| Text enlargement | At least 200%, through Dynamic Type text styles [V] |
| Target | 44 × 44 pt default, 28 × 28 pt minimum [V] |
| Padding | About 12 pt around bezelled controls, about 24 pt around borderless ones |

- Use Dynamic Type text styles, not fixed sizes. At accessibility sizes, horizontal arrangements stack vertically and nothing truncates.
- Thin weights need larger sizes.
- Every gesture has an on-screen alternative (an Edit or Delete button as well as swipe-to-delete) (FL8). Avoid custom multi-finger gestures.

## 5. Accessibility settings
Test custom surfaces under each, and in light and dark mode:
- Reduce Transparency, Increase Contrast, Bold Text, Reduce Motion, Dim Flashing Lights.
- The glass appearance preference (clear or tinted) in iOS 26; iOS 27 reportedly adds a transparency slider [U].
- VoiceOver: group a card as one element with custom actions; announce asynchronous changes; return focus after dismissing a sheet.
- Contrast: WCAG AA (4.5:1 text up to 17 pt; 3:1 for 18 pt and above or bold) (FL1). Provide a higher-contrast variant when Increase Contrast is on.
- Aim to be able to claim every App Store accessibility label for the app's main tasks.

## 6. Permissions and privacy
- Ask **in context, at first use** of the feature. At launch only if the app cannot work without it.
- Purpose string: one specific, active sentence explaining the benefit ("Uses your location to show jobs near you."). Not "for a better experience".
- An optional pre-permission screen has **exactly one button** ("Continue"), which opens the system prompt; never a button labelled "Allow", and no Cancel unless legally required.
- Tracking permission: no incentives, no imitation alerts, no arrows pointing at "Allow". App Review rejects these.
- Prefer passkeys, Sign in with Apple and Face ID or Touch ID; store secrets in the Keychain. Never build a custom authentication scheme.

## 7. Onboarding and ratings
- Ideally none: the app teaches itself. If needed: fast, optional, after launch rather than part of it.
- Teach by doing with contextual tips near the relevant control, not an up-front carousel.
- A skipped tutorial never reappears on its own but stays findable in Help or Settings.
- No legal text in onboarding; postpone non-essential setup; good defaults.
- Ask for ratings or purchases only after the person has engaged.

## 8. Icons
App icons are layered (foreground, middle, background) and need default, dark, clear and tinted variants. Do not bake in masks, blur or shadows; the system adds them.

## 9. Motion and haptics
- System springs and standard transitions. Under Reduce Motion: less bounce, direct gesture tracking, fades instead of movement, no depth or blur animation (FL10).
- System haptic patterns only for their meaning: impact, selection, notification success, warning, error. Pair with visual cues; never the only channel.
- In a wrapped web app, haptics come from the wrapper's plugin (see `motion-feel.md`).
