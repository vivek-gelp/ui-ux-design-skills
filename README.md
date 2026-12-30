# UI/UX design skills for Claude

Seven skills that help Claude design interfaces and check them properly:

- **Options first.** Claude renders two or three measurably different looks on the same real screen, then waits for you to pick one.
- **Measured review.** Scripts check contrast, text size, touch targets, overflow and accessibility on phone, tablet and desktop, in light and dark. Anything that could not be checked is reported as "not measured", not guessed.

## Install

### Claude (web or desktop app)
1. Download [ui-ux-design-skills-plugin.zip](https://github.com/vivek-gelp/ui-ux-design-skills/raw/main/dist/ui-ux-design-skills-plugin.zip). Do not unzip it.
2. In Claude, open **Plugins** in the sidebar, click **Add**, then **Upload plugin**, and choose the file.
3. Make sure code execution is on. The checks run as scripts.

To add only one skill, download its zip from [`dist/skills`](dist/skills) and upload it as a skill.

### Claude Code
```
/plugin marketplace add vivek-gelp/ui-ux-design-skills
/plugin install ui-ux-design-skills@ui-ux-design-skills
```

## The skills

| Skill | Use it for | Try saying |
|---|---|---|
| [design-directions](skills/design-directions/SKILL.md) | Two or three different looks, then colours, type and tokens for the one you pick | "Show me 3 design directions for this app" |
| [design-review](skills/design-review/SKILL.md) | Readability, contrast, touch targets and layout on every screen size | "Review this page for readability on all devices" |
| [app-design](skills/app-design/SKILL.md) | The full workflow: brief, structure, screens, build, review | "Redesign this app" |
| [website-design](skills/website-design/SKILL.md) | Multi-page sites: structure, speed, SEO, languages | "Plan a website for my company" |
| [business-app-ux](skills/business-app-ux/SKILL.md) | Rules for ERP, CRM, dashboards and field apps | Used with the above |
| [consumer-app-ux](skills/consumer-app-ux/SKILL.md) | Rules for onboarding, payments and retention | Used with the above |
| [ai-feature-ux](skills/ai-feature-ux/SKILL.md) | Rules for chat, copilots and agents | Used with the above |

Usual order: design-directions, pick one, app-design or website-design, then design-review. The skills refer to each other, so they work best installed together.

## Requirements and limits

- Python 3. Rendering uses [Playwright](https://playwright.dev) with Chromium. The accessibility scan downloads a pinned axe-core from npm on first use.
- Without a browser, checks that need one are reported as "not measured".
- Automated checks catch only part of accessibility problems. A clean report is not a WCAG certification.
- Notes on privacy and consumer law are design guidance, not legal advice.

## Licence and credits

[MIT](LICENSE): free to use, change and share, including for commercial work. Keep the licence notice with copies. The projects, standards and books the skills draw ideas from are credited in each skill's `NOTICE.md`.
