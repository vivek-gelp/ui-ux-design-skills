# Numbers card

Last reviewed: 2026-12. The same file ships in several skills of this set; keep the copies identical. Platform rows describe iOS 26 and Android with Material 3 Expressive (2025–26).

Tags: [V] checked against a primary source; [S] standard practice; [U] practitioner rule or unverified, use as a starting point, not a gate. A number tagged [U] never decides a Floor failure.

## Contents
1. Feedback and waiting
2. Contrast and colour
3. Targets and touch
4. Type
5. Space, layout, breakpoints
6. Motion
7. Components
8. Platform comparison
9. Review

## 1. Feedback and waiting
| Wait | Show | Tag |
|---|---|---|
| ≤ 100 ms | The result; the press state must land in this window | V |
| 100 ms – 1 s | Nothing, or an indicator armed after 150–300 ms that then stays at least 300–500 ms so it does not flicker | S |
| 1 – 10 s | Skeleton for a known layout; spinner for an action or one module; label inside the busy button | V |
| > 10 s | Determinate progress (percent, step or count), estimate, Cancel, keep working, notify when done | V |
| Any | Convert to a real error with Retry after about 10–15 s; `aria-busy` on the region | S |

- Acknowledge within about 400 ms (Doherty): a target, not a human constant. [V citation]
- Web vitals at p75: LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1. Mutations under about 500 ms. Virtualise lists beyond about 50 rows. [S]
- Rotating wait messages: 4–6 s each. Never stall at 99%. [S]
- Toasts stay 4–10 s. [S]

## 2. Contrast and colour
| Pair | Minimum | Tag |
|---|---|---|
| Body text | 4.5:1 | V |
| Large text: ≥ 24 px regular or ≥ 18.66 px bold (18 pt / 14 pt) | 3:1 | V |
| UI boundaries, focus ring, meaningful icons, chart marks | 3:1 | V |
| APCA Lc, advisory only: 90 preferred body, 75 minimum body, 60 large or bold, 45 headlines and non-text, 30 incidental | — | U |

- Colour-vision deficiency affects roughly 1 in 12 men and 1 in 200 women (about 4.5% of people overall). [S]
- Dark surfaces about #121212–#1E1E1E; lighter surface = higher elevation. [S]
- Ramps: 12 steps per hue, roles 1–2 backgrounds, 3–5 component states, 6–8 borders, 9–10 solid fills, 11–12 text. [S]

## 3. Targets and touch
| Context | Size | Tag |
|---|---|---|
| Legal floor (WCAG 2.5.8 AA) | 24 × 24 CSS px, or spacing equivalent | V |
| iOS | 44 × 44 pt (smallest allowed 28) | V |
| Android | 48 × 48 dp, at least 8 dp apart | V |
| Cross-platform design default | 48 | S |
| Gloves, field use | 56 | U |

## 4. Type
| Thing | Value | Tag |
|---|---|---|
| Body, web | 16 px (minimum); nothing below 12 px | S |
| Body, iOS / Android | 17 pt / 16 sp; iOS minimum 11 pt | V |
| Body, field apps | ≥ 18; key data (ID, status, due date) ≥ 22 | U |
| Line length, Latin body | 45–75 characters target; lint range 40–80; phones 30–50 | S |
| Line height | body 1.5; headings 1.1–1.3; labels 1.0–1.2 | S |
| Line height, Devanagari and other tall scripts | about 1.8 | U |
| Width budget for Tamil and Malayalam labels | 30–40% more than English | U |
| Weights | two (400–500 and 600–700), at most three; nothing under 400 in UI text | S |
| Scale ratio | 1.125–1.2 dense apps; 1.25 general; 1.333+ marketing | S |
| Hand-picked scale | 12 / 14 / 16 / 18 / 20 / 24 / 30 / 36 / 48 / 60 | S |
| Tracking | all caps +0.05 to +0.1 em; large headings −0.01 to −0.02 em | S |
| Families | one or two | S |

## 5. Space, layout, breakpoints
| Thing | Value | Tag |
|---|---|---|
| Spacing scale (4 px unit) | 4, 8, 12, 16, 24, 32, 48, 64, 96 | S |
| Form rhythm | 24 between groups; 8 label to input; 4 input to help | S |
| Card padding | 16–24 | S |
| Content width | body 600–800 px; forms 400–600 px | S |
| Window classes | compact < 600; medium 600–839; expanded 840–1199; large 1200–1599; extra-large ≥ 1600 | V |
| Navigation by width | < 600 bottom bar; 600–839 rail; ≥ 840 rail or sidebar with two panes | V |
| Bottom bar | 3–5 destinations | S |
| Disclosure depth | at most 2 levels | S |
| Reflow | 320 CSS px; text to 200% | V |
| Review viewports | 390 × 844, 768 × 1024, 1440 × 900, plus 320 reflow | S |

## 6. Motion
| Element | Duration | Tag |
|---|---|---|
| Press, hover, toggle | 100–160 ms | S |
| Tooltip, small popover | 125–200 ms | S |
| Dropdown, select | 150–250 ms | S |
| Modal, drawer, sheet, toast | 200–500 ms | S |
| Full-screen transition, mobile | about 300 ms, up to 375 | V |
| Anything functional | under about 1 s | S |

- Exit 70–85% of enter. Desktop faster than mobile. Larger distance, longer duration. [V]
- Stagger 20–50 ms per item, capped in total. [S]
- Press scale about 0.97; enter from 0.9–0.97 with opacity, never from 0. [S, single-author taste]
- Web ease-out `cubic-bezier(0.23, 1, 0.32, 1)`; on-screen move `cubic-bezier(0.77, 0, 0.175, 1)`. [S, single-author taste]
- Gesture springs: about 0.5 s, bounce 0–0.2. Operate surfaces: no visible bounce (damping ≥ 0.9). Hero moments: bounce 0.1–0.3, one place. [S]
- Android M3 springs: spatial damping 0.9 with stiffness 1400 / 700 / 300 by area; effects damping 1.0. [V]
- Flashing at most 3 per second; auto-moving content over 5 s gets pause. [V]

## 7. Components
| Thing | Value | Tag |
|---|---|---|
| Table row heights | 24 / 32 / 40 (default) / 48 / 64 | V |
| Table toolbar | at most 5 global actions | V |
| Row actions inline | fewer than 3, else overflow menu | V |
| Icons | 16 inline, 20 in buttons, 24 standalone | S |
| Elevation levels | 3–5, mapped to role | S |
| OTP resend timer | about 30 s | S |
| Highlighted share of a view | about 10%, at most 2 techniques at once | S, heuristic |

## 8. Platform comparison
| Topic | iOS 26 | Android (M3 Expressive) | Web | Cross-platform rule |
|---|---|---|---|---|
| Phone navigation | Floating tab bar at the bottom | Short bottom navigation bar, 3–5 | Bottom bar on small screens | Native component per platform; never actions in the tab bar |
| Large screens | Tab bar becomes sidebar; split view and inspector | Rail ≥ 600 dp; expanded rail or drawer ≥ 840 dp | Sidebar and panes | Switch on window size class |
| Primary action | Toolbar button | FAB, FAB menu or floating toolbar | Primary button in the header | Per platform |
| Back | Leading back button and edge swipe | System back with predictive preview | Browser Back works | Never break Back |
| Target | 44 pt | 48 dp | 24 px floor, 44+ on touch | 48 |
| Header case | Title Case | Sentence case | Sentence case | Follow the platform |
| Search | Bottom on iPhone; top trailing on iPad and Mac | Top search bar | Visible field | Follow the platform |
| Surfaces | Translucent material on the functional layer only | Opaque tonal surface-container ladder | Translucency only on floating chrome, text still ≥ 4.5:1 | Never mix the two languages |
| Sheets | Inset sheets with detents | Bottom sheets; dialogs for critical choices | Sheet or side panel | Sheets for subflows; dialogs only for blocking decisions |

iOS 27 details announced at WWDC26 rest on press coverage and are [U] until checked against the HIG.

## 9. Review
| Thing | Value | Tag |
|---|---|---|
| Evaluators | 3–5; one evaluator finds roughly a third of problems | V (soften: older studies) |
| Users per test round | about 5 per user group, repeated | S |
| SUS | about 68 average; above 80 roughly top decile | S |
| Severity | 0–4 by frequency × impact × persistence | V |
| Automated accessibility coverage | roughly half of issues (vendor estimate 57%) | U |
