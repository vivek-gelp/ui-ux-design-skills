# Refining an existing system

Last reviewed: 2026-12

Read first whenever a DESIGN.md, a brand guide, a token file or an established component library already exists. **Refinement preserves; redesign replaces.** When asked to polish, extend or fix an established system, never propose new directions. Redesign only when the user explicitly asks to replace the look.

## Contents
1. Decide the path
2. Interface inventory
3. Audit colour pairs
4. Extend ramps around brand colours
5. Fill missing roles
6. Type and script coverage
7. Document
8. What to tell the user

## 1. Decide the path
| Situation | Path |
|---|---|
| DESIGN.md exists and is accepted | Refine. Read it; follow it; extend only where it is silent |
| Brand guide or brand colours/fonts exist, no DESIGN.md | Refine. Build DESIGN.md from the brand, then extend |
| User says "make it look better" about an established product | Refine first; show what changes; ask before replacing anything visible |
| User explicitly asks for a new look | Explore (the main workflow); record the old system as a rejected direction only if the user rejects it |

Brand choices beat Reflex defaults. A brand font that happens to be a common default (Inter, Roboto) is recorded with its reason and is not a "default font" tell.

## 2. Interface inventory
Before changing anything, inventory what exists:
1. Collect every colour, font size, weight, radius, shadow and spacing value in use (from the token file, the CSS, or computed styles of real screens).
2. Collect every variant of buttons, inputs, cards, lists, badges and alerts.
3. Group near-duplicates (#2E7D32 and #2F7E33; 15 px and 16 px). Each group becomes one token.
4. Note which values are brand (must keep) and which are accidents (may consolidate).

## 3. Audit colour pairs
Run every real foreground/background combination through `scripts/contrast.py` (or `--tokens` on the token file). Typical findings with bright brand colours:
- A mid-light brand green or yellow often fails as text on white (below 4.5:1) and sometimes even as a boundary or icon (below 3:1).
- White text on that same brand colour usually fails too; dark text on it usually passes.
- Two bright brand colours placed next to each other may have very low mutual contrast, so their boundary cannot be relied on.
Report each failing pair with its ratio and the use it fails (text, large text, non-text).

## 4. Extend ramps around brand colours
For each brand colour: `python3 scripts/ramp.py "<brand hex>" --name <brand-role>`.
- The brand colour stays exactly as step 9 (the brand fill).
- Text and links use a darker step of the same hue that passes 4.5:1 on the light surfaces (the script reports which step).
- If the brand colour fails 3:1 on white, it cannot be an icon, a control border or a focus ring on white; use a darker step for those.
- Foreground on the brand fill: whichever passes (often a near-black from the same ramp rather than white).
- Bright yellows and similar: fill, highlight and status only, always with dark text and a non-colour cue.
- Field and outdoor use makes these fixes more pressing.

## 5. Fill missing roles
Typical gaps in a brand that was made for print or marketing:
- Status colours (danger, warning, success, info) that do not clash with the brand hues and pass contrast.
- Neutrals with a slight tint toward the brand.
- Focus ring colour (3:1 against every surface it appears on).
- Dark theme mapping (if needed): a separate mapping, every pair re-verified.
- Disabled, hover, pressed and selected states.
- Component tokens only where a component must diverge.

## 6. Type and script coverage
- Keep brand families. Check every family against every script the product needs with `scripts/glyph_coverage.py`. Condensed display faces commonly lack Indic scripts; name a fallback per script (Noto families are the safe default) with adjusted line height.
- Check the brand's sizes against the Floor (16 px body on web, FL3) and the platform minimums; propose the smallest change that passes.

## 7. Document
Write or update DESIGN.md (`references/design-md-format.md`):
- Colour table with brand values kept, new steps added, intended use and never-use for each.
- Verified pairs with ratios and the date.
- The fallback stack per script, with the coverage result.
- Decision log entries for every change and its reason ("Text links moved from brand green to green step 11: brand green is 2.9:1 on white").
- Then build tokens and CSS with `scripts/tokens_build.py`.

## 8. What to tell the user
Short and concrete:
- What was kept (the brand colours and fonts, unchanged).
- What fails and by how much (ratios), and the minimal fix for each.
- What was added (ramp steps, status colours, fallbacks).
- What was not measured (real devices, outdoor legibility, shaping of Indic text if not rendered).
- One next step.
