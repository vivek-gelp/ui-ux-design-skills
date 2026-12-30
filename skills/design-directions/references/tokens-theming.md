# Tokens and theming

Last reviewed: 2026-12

Read at step 8 when writing DESIGN.md and tokens, and whenever adding a theme (dark, high contrast, outdoor, density).

## Contents
1. Three tiers
2. Naming
3. File format
4. Building and verifying
5. Themes
6. What DESIGN.md records about tokens

## 1. Three tiers
Reflex:
| Tier | Example | Used by |
|---|---|---|
| Primitive | `color.primitive.green.9`, `space.4` | Semantic tokens only; never components |
| Semantic | `color.text.default`, `color.action.primary`, `color.border.focus`, `color.status.danger` | Components; themes swap these |
| Component | `button.primary.background` | Only where a component must diverge from the semantic layer |

- Choose a token by meaning, not by value: a muted label uses `color.text.muted` even if another token has the same hex.
- Every fill role has its foreground pair: `color.action.primary` with `color.on-action.primary`.

## 2. Naming
- Semantic names say the role and, where needed, the emphasis: `background.danger.bold`, `text.muted`.
- Each colour token carries its intended use (`$description` in the file, a "Use for / Never use for" row in DESIGN.md). This is what stops the action colour ending up on decoration.
- Finish tier, anti-convergence nudge: names may evoke the product's world (`surface.sunlit`, `text.ink`) as long as the role stays obvious. Weak evidence; never at the cost of clarity.

## 3. File format
- Interchange format: W3C Design Tokens Community Group format module 2025.10 [V]: tokens are objects with `$value`, optional `$type` (inherited from groups) and `$description`; aliases are written `{group.token}`; colour values may be strings or colour objects; dimensions are `{"value": 16, "unit": "px"}`.
- Start from `templates/tokens.json`. Keep themes as overrides under `$extensions.design-skills.modes.<name>` and declare pairs to verify under `$extensions.design-skills.pairs`.
- Transform to platform code (CSS variables, Swift, Compose) with `scripts/tokens_build.py` for CSS, or a standard token transformer such as Style Dictionary for other targets.

## 4. Building and verifying
`python3 scripts/tokens_build.py tokens.json --out tokens.css`
- Resolves aliases, writes `:root` variables, a `[data-theme="dark"]` block and a `prefers-color-scheme` block for themes.
- Verifies every declared pair and every inferred `on-X` / `X` pair in every theme against WCAG 2.2 AA; exits non-zero on any Floor failure.
- A tokens block can also live inside DESIGN.md as a fenced ```` ```json tokens ```` block.

## 5. Themes
- **Dark** is a separate semantic mapping: dark grey surfaces, lighter for higher elevation, desaturated accents, all pairs re-verified. Not an inversion.
- **Default to the system preference with a manual override**; set the theme before first paint so nothing flashes.
- **High contrast**: support `forced-colors` (use system colour keywords for borders and focus) and an increased-contrast variant where the platform offers one.
- **Outdoor** (field use): dark text on light, high contrast, no mid-tone text, status never by colour alone. A legitimate theme, not an afterthought.
- **Density, motion, type scale** are themeable too: a compact/comfortable density token set, reduced-motion durations, a larger type scale.
- Theme switches only swap semantic tokens; components never reference primitives directly.

## 6. What DESIGN.md records about tokens
- The colour table with light and dark values, use, and never-use.
- Verified pairs with WCAG ratio, APCA Lc and the date checked.
- Type roles with family, size, line height, weight and script coverage.
- Spacing scale and density modes; radius scale; elevation levels; motion durations and curves.
- Where the token file lives and how to rebuild CSS.
