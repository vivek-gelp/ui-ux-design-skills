# Accessibility review

Last reviewed: 2026-12. Describes WCAG 2.2 (W3C Recommendation, also ISO/IEC 40500:2025).

Read this before scoring accessibility, and whenever a script reports NOT MEASURED for an accessibility check. It says what each script covers, what you must inspect, and what only a human can test.

## Contents
1. Target and policy
2. Contrast: the gate and the advisory number
3. The checklist (WCAG 2.2 AA, grouped) with coverage
4. Mobile and native specifics
5. What automated checks cannot tell you
6. Law, as pointers only

## 1. Target and policy
- Review against **WCAG 2.2 Level AA** [V]. It includes 2.1 and is the benchmark referenced for the web by EN 301 549, India's GIGW 3.0 and IS 17802.
- Do not review against WCAG 3: it is a Working Draft and not expected to be final for years [V].
- Every AA failure is a Floor failure in this skill set (floor.md, FL1–FL17 cover the most common ones).

## 2. Contrast: the gate and the advisory number
- **Gate: WCAG 2.x contrast ratio** [V, WCAG 2.2]: text 4.5:1; large text 3:1, where large means at least 18 pt (24 CSS px) or at least 14 pt bold (about 18.5–18.7 CSS px, weight 700+); UI component boundaries, focus indicators, meaningful icons and chart marks 3:1 against neighbours. Ratios are not rounded: 4.499:1 fails.
- Inactive (disabled) components, pure decoration and logotypes are exempt from 1.4.3; say so rather than reporting them.
- **Advisory: APCA Lc** [V for what the APCA author publishes; not a standard]. Guidance values: Lc 90 preferred for body text, 75 minimum for body text, 60 for other content text, 45 for large or heavy text and detailed icons, 30 absolute minimum for incidental text, 15 for discernible non-text such as dividers. APCA is not part of WCAG 2.x, and the current WCAG 3 draft says its contrast algorithm is still to be determined (APCA was removed from the draft in July 2023).
- Rule: gate on WCAG 2.x; report APCA alongside. If WCAG passes and APCA is well below guidance (common in dark themes and with thin or small text), report P2 and recommend fixing until both pass. A pair that fails WCAG is a Floor failure whatever APCA says.
- `contrast.py page` resolves the effective background by compositing ancestor backgrounds. Text over images, gradients, `backdrop-filter` or `background-clip: text` is reported as NOT MEASURED: check those in the screenshot and say you did.

## 3. The checklist (WCAG 2.2 AA, grouped) with coverage
Coverage key: **S** = a script here measures it; **A** = axe-core reports it when available; **I** = you inspect it; **H** = needs a human.

| # | Check | SC | Coverage |
|---|---|---|---|
| 1 | Text contrast 4.5:1 / large 3:1; non-text 3:1 | 1.4.3, 1.4.11 | S (contrast.py), A |
| 2 | Colour is not the only cue (status, errors, links in text, charts) | 1.4.1 | I |
| 3 | Target at least 24×24 CSS px or spaced (24 px circle test); design default 48 on touch | 2.5.8 | S (measure.js), A |
| 4 | Keyboard operable; no trap; focus order matches visual order | 2.1.1, 2.1.2, 2.4.3 | S (focus walk: trap, order hint), I, H |
| 5 | Focus visible with 3:1 indicator; not hidden by sticky chrome | 2.4.7, 2.4.11, 1.4.11 | S (focus walk), I |
| 6 | Name, role, value on every control; visible label inside the accessible name; icon buttons named | 4.1.2, 2.5.3 | A, S (lint: labels, button names), I |
| 7 | Semantic structure: one h1, nested headings, landmarks, lists, tables, programmatic labels | 1.3.1 | A, S (h1 count), I |
| 8 | Reflow at 320 CSS px without two-way scrolling | 1.4.10 | S (reflow-320 render) |
| 9 | Text resizable to 200% without loss | 1.4.4 | S (text-200 render, simulated), H on device |
| 10 | Text-spacing overrides do not clip (line 1.5, paragraph 2, letter 0.12, word 0.16 em) | 1.4.12 | S partly (fixed-height text boxes), I |
| 11 | Status messages announced without moving focus | 4.1.3 | I (look for `aria-live`/role=status in source), H |
| 12 | Errors identified in text, with suggestions; legal, financial and data submissions reversible, checked or confirmed | 3.3.1, 3.3.3, 3.3.4 | I |
| 13 | No redundant entry in one process; help in a consistent place | 3.3.7, 3.2.6 | I |
| 14 | Accessible authentication: paste, password managers, passkeys work; no puzzle without an alternative | 3.3.8 | S (lint: paste blocked, autocomplete), I |
| 15 | Dragging has a single-pointer alternative; gestures have a visible alternative | 2.5.7, 2.5.1 | I |
| 16 | No change of context on focus or input; navigation consistent | 3.2.1, 3.2.2, 3.2.3 | I |
| 17 | Orientation not locked; zoom never disabled | 1.3.4, 1.4.4 | S (lint: viewport meta, manifest), A |
| 18 | Motion: reduced-motion honoured; pause, stop, hide for anything moving over 5 s; at most 3 flashes per second | 2.2.2, 2.3.1 | S (animations still running under reduce), I |
| 19 | Hover and focus content dismissible, hoverable, persistent | 1.4.13 | I, H |
| 20 | Time limits adjustable; session timeout warns and extends | 2.2.1 | I |
| 21 | Input purpose identified (`autocomplete` tokens on personal data) | 1.3.5 | S (lint) |
| 22 | Page language set | 3.1.1 | S, A |
| 23 | Images have text alternatives (or empty alt if decorative) | 1.1.1 | S (lint), A |

## 4. Mobile and native specifics
- Screen readers: a card should read as one element with custom actions, not ten fragments; async changes are announced; focus returns to the trigger after a modal closes.
- Dynamic Type and Android font scale up to the largest accessibility sizes: layouts reflow vertically, nothing truncates text a user needs.
- Honour Increase Contrast, Bold Text, Reduce Transparency and Reduce Motion; test custom translucent surfaces under each.
- For native apps, aim to be able to claim every App Store Accessibility Nutrition Label category.
- Indic scripts: test every string in every script at large sizes; fixed-height containers clip tall scripts first. TalkBack in the regional language is a human test.

## 5. What automated checks cannot tell you
- By the axe-core vendor's own estimate, its standard rules find about 57% of issues [U: vendor figure, not independently checked]. Treat a clean run as necessary, never as "accessible".
- Scripts cannot judge: whether alt text is meaningful, whether focus order makes sense, whether error messages help, whether a custom widget is operable with a screen reader, whether colour-only meaning exists in a chart.
- Always list as **needs a human**: keyboard walk on the real device, VoiceOver and TalkBack passes (per language), switch access, zoom on a phone, testing with disabled users.

## 6. Law, as pointers only
Not legal advice. Verify current status before quoting any of these to a user.
- **EU:** the European Accessibility Act applies since 28 June 2025 to many consumer products and services (e-commerce, consumer banking, transport, e-books); the benchmark is EN 301 549 (WCAG 2.1 AA today; WCAG 2.2 expected). An accessibility statement is required; service microenterprises are exempt [V: Directive (EU) 2019/882; EN 301 549].
- **India:** the RPwD Act 2016 with GIGW 3.0 and IS 17802 applies to government ICT [S]. Draft amendment rules (2026) would extend duties to private establishments, and SEBI set an accessibility audit deadline for regulated entities [U: verify against the primary notification].
- Practical default: WCAG 2.2 AA, an accessibility statement with a grievance contact, Indic text tested at large sizes, and screen-reader testing in the regional languages offered.
