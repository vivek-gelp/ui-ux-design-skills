# Platform: web, PWA, and web wrapped as native

Last reviewed: 2026-12. Describes browsers current in late 2026, iOS 26 Safari, Android 16 Chrome, and native wrappers such as Capacitor.

Read before shipping any web app, PWA, or one web codebase wrapped for the app stores. This is the commonest case for small teams and the one platform guidelines do not address; much of this file is synthesis from platform rules [S].

## Contents
1. Decide which kind of app this is
2. One design system, platform-correct behaviour
3. Navigation and primary action
4. Shell behaviour checklist
5. Web essentials
6. Performance
7. What to test on real devices

## 1. Decide which kind of app this is
| Kind | Design approach |
|---|---|
| Web app in a browser | Web conventions: URL state, Back works, keyboard first on desktop |
| PWA installed to home screen | Web conventions plus standalone-mode chrome: no browser Back button, so in-app navigation must always offer a way back |
| One web codebase wrapped for stores (Capacitor or similar) | This file in full; then `platform-ios.md` and `platform-android.md` for behaviour only |
| Separate native apps | The native platform files |

## 2. One design system, platform-correct behaviour
- **Do not imitate Liquid Glass or Material components in HTML.** Imitations miss system accessibility settings (Reduce Transparency, contrast levels), date quickly, and look wrong on the other platform. Ship one own design system. Reflex.
- **Make behaviour platform-correct** (back, safe areas, keyboard, pickers, share, haptics). Users notice broken behaviour far more than unfamiliar styling.
- Touch target default **48 px** in cross-platform design (covers Apple 44 pt and Android 48 dp). Floor minimum remains 24 px (FL6).
- Header case: pick one for the product (sentence case is the safe cross-platform default).

## 3. Navigation and primary action
- Phones: a bottom bar for 3–5 destinations. Switch to a rail or sidebar by width class (600 / 840).
- Primary action: a prominent button in the page header or a bottom action bar. A floating action button is an Android convention; use it in a cross-platform app only if the product is Android-first.
- Back on Android: the system Back gesture must work at every level: close the open sheet or dialog → go back one screen → leave the app from the root. Do not add a second in-app back button that duplicates system Back, beyond the app bar's Up arrow.
- Back on iOS: do not block the left-edge swipe; give every pushed screen a leading back control.
- In standalone PWA mode there is no browser chrome; every screen needs an in-app way back or home.

## 4. Shell behaviour checklist
Apply all of these in a PWA or wrapped app:
- [ ] **Safe areas**: `viewport-fit=cover` and `env(safe-area-inset-*)` padding on fixed headers, bottom bars and full-bleed content.
- [ ] **Viewport height**: `100dvh` (or `svh`), not `100vh`, which ignores the mobile browser's collapsing bars.
- [ ] **Zoom stays enabled** (FL9). No `user-scalable=no` or `maximum-scale=1`. Prevent accidental zoom on inputs by using 16 px input text instead (FL3).
- [ ] `touch-action: manipulation` on interactive elements to remove double-tap delay.
- [ ] `overscroll-behavior: contain` inside sheets and scroll panes so the page behind does not scroll or pull-to-refresh.
- [ ] **No sticky hover**: wrap hover styles in `@media (hover: hover) and (pointer: fine)`.
- [ ] System **font scale** honoured (rem units; no fixed-height text containers, FL4). In wrapped apps, check the webview respects the OS text-size setting; enable it if the wrapper disables it.
- [ ] `prefers-reduced-motion` and `prefers-color-scheme` honoured; `color-scheme` and `theme-color` meta set for both themes.
- [ ] **Keyboard**: the focused input scrolls into view above the on-screen keyboard; bottom bars hide or move when the keyboard is open; correct `enterkeyhint` ("next", "send", "done").
- [ ] **Native pickers and share** through the wrapper's plugins (date, file, camera, share sheet) rather than custom HTML imitations.
- [ ] **Haptics** through the wrapper's haptics plugin; never assume web vibration works (Safari on iOS lacks the Vibration API [U: re-check]).
- [ ] **Offline**: a service worker caches the shell; data queued and synced (field apps: FL21; the business skill covers sync states if installed).
- [ ] **Status bar** colour and style match the theme in both modes.
- [ ] **Deep links** open the right screen in the installed app.
- [ ] **Text selection and long-press**: disable the callout only on controls that are not text; leave content selectable.

## 5. Web essentials
Condensed from the Vercel Web Interface Guidelines, rewritten [V for the rule list]:
- Links are `<a href>`; never `<div onClick>` for navigation. Buttons are `<button>`. Middle-click and Cmd-click open links in new tabs.
- Enter submits single-line forms; Cmd/Ctrl+Enter submits textareas. Label and control share one hit target.
- Focus: visible `:focus-visible` ring with 3:1 contrast (FL7); never `outline: none` without a replacement.
- URL reflects state: filters, tabs, pagination, open panels. Back and Forward restore scroll position.
- Native `<select>` gets explicit background and text colours in dark mode (some platforms render it unreadably otherwise).
- Explicit `width` and `height` on images (no layout shift); fonts subset and preloaded; `<video>` instead of animated GIFs.
- Flex and grid children that hold text get `min-width: 0` so long content truncates or wraps instead of overflowing. Truncate or clamp deliberately; never accidental scrollbars.
- `translate="no"` on brand names and code.
- Check at mobile, laptop and ultra-wide widths.

## 6. Performance
- Web vitals at p75: LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1. Mutations complete in under about 500 ms.
- Virtualise lists beyond about 50 rows.
- Test on throttled CPU and network and in iOS Low Power Mode; budget Android devices are the baseline in many markets (see `localisation-india.md`).
- Skeletons mirror final layout so nothing shifts.

## 7. What to test on real devices
List these as "needs a human" when no device is available:
- System Back on Android at every depth, including with a sheet open.
- iOS edge-swipe back.
- On-screen keyboard covering inputs or bottom bars.
- Safe areas on a notched phone in both orientations.
- OS text size at the largest setting.
- Outdoor legibility if used outside.
