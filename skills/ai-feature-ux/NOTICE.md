# NOTICE

The skills in this repository were written from scratch. No third-party SKILL.md, rule file or script was copied, vendored or executed. The projects below were read for ideas; every rule here is expressed in our own words, and facts (contrast ratios, durations, sizes) are cited to their primary standards where possible. Licences are as reported during research (December 2026); entries marked "unconfirmed" were used for ideas only, with no text taken.

If a passage or code is ever carried over substantially, add that project's licence text below and a change note (Apache-2.0 §4, MIT notice). None is at the time of writing.

## Skills and guidelines read for ideas

| Source | Licence | Ideas taken (re-expressed) |
|---|---|---|
| Anthropic `frontend-design` skill, github.com/anthropics/skills | Apache-2.0 (reported; one conflicting report) | Plan before building; naming the default looks to avoid; restraint. Our directions skill coexists with it rather than forking it. |
| Anthropic knowledge-work design plugin (ux-copy, design-critique), github.com/anthropics/knowledge-work-plugins | Apache-2.0 | Error and empty-state formulas; critique order; feedback tone. |
| interface-design, github.com/Dammyjay93/interface-design | MIT | Intent-first brief; domain exploration (concepts, colour world, signature, defaults to avoid); declare before build; swap, squint, signature and token tests; a per-project memory file. |
| impeccable, github.com/pbakaus/impeccable | Apache-2.0 | Surface modes (Operate, Persuade, Read, Experience); PRODUCT.md and DESIGN.md as project memory; "refinement preserves, redesign replaces"; operational definitions of adjectives; P0–P3 style severity. |
| Vercel Web Interface Guidelines, github.com/vercel-labs/web-interface-guidelines | MIT | Web behaviour checklist (keyboard, focus, forms, URL state, motion, layout, content), rewritten without framework phrasing. |
| Emil Kowalski skill, github.com/emilkowalski/skill | MIT | Animate-by-frequency rule, duration and easing defaults, interruptibility, scale-from-0.95 not 0, break-the-UI and interrupt-the-UI tests, turning corrections into rules. Marked in our files as single-author taste. |
| hallmark, github.com/Nutlope/hallmark | Unconfirmed | Floor / Reflex / Finish tiering; a reviewer with a fresh context. Ideas only. |
| deterministic-design-skill, github.com/connerkward/deterministic-design-skill | MIT | Render, then measure; separate measured, judged and user-tested claims. Re-implemented; nothing run. |
| bencium marketplace (design QE), github.com/bencium/bencium-marketplace | MIT (earlier unclear) | Printing "NOT MEASURED" instead of guessing; checking computed styles against the design file. |
| taste-skill, github.com/Leonxlnx/taste-skill | MIT | Constrained randomness ("dealing") for directions; a machine-checked finish gate; several viewports. |
| ui-ux-pro-max, github.com/nextlevelbuilder/ui-ux-pro-max-skill | MIT | Only the tie-break priority order (accessibility, then touch, then performance). |
| AccessLint marketplace and web-quality-skills, github.com/accesslint/claude-marketplace, github.com/addyosmani/web-quality-skills | MIT | Evidence labels (verified, confirm with a human, human-required). |
| DESIGN.md collections, github.com/VoltAgent/awesome-design-md | MIT (repository) | The idea of a plain-markdown design file. No brand file is used as a style source. |

## Standards and method sources (facts, not licensed text)
- W3C WCAG 2.2 (w3.org/TR/WCAG22): contrast, target size, reflow, authentication criteria.
- W3C Design Tokens Community Group format module 2025.10 (designtokens.org): token file shape.
- OKLab colour space, Björn Ottosson (bottosson.github.io/posts/oklab): conversion matrices, re-implemented in `colour_math.py`.
- APCA-W3, Myndex (github.com/Myndex/apca-w3): published constants re-implemented for an advisory Lc number. APCA is not a WCAG recommendation; our gates use WCAG 2.2.
- Radix Colors 12-step scale (radix-ui.com/colors): the role-per-step model used by `ramp.py`.
- Material Design 3 and Apple Human Interface Guidelines: platform numbers in `numbers.md` and the platform references.
- SAP Fiori floorplans, IBM Carbon data table guidance, GOV.UK Design System: vocabulary and metrics cited in references.
- Nielsen Norman Group response-time limits; Garrett's planes; Cooper's postures; Norman's stages of action: method vocabulary.
- web.dev one-time-code guidance: OTP field recipe.
- deceptive.design (Harry Brignull and contributors): deceptive-pattern type names and fairness tests.
- Microsoft HAX Toolkit, Guidelines for Human-AI Interaction (Amershi et al., CHI 2019): 18 guidelines used as the AI review checklist.
- Shape of AI (Emily Campbell, shapeof.ai): AI pattern group and pattern names as vocabulary.
- Smashing Magazine — Yocco, "Designing Agentic AI: Practical UX Patterns" (Feb 2026): intent preview, autonomy dial, audit and undo, escalation; its metrics kept as unverified proposals. Friedman, "Design Patterns for AI Interfaces" (2025): task UI over chat.
- AI Interaction Atlas (quietloudlab, Apache-2.0): audit questions per AI step.
- Google Open Health Stack offline-sync guideline; Microsoft Dynamics 365 Field Service offline guidance: sync states, manual sync, data scoping.
- India CCPA Guidelines for Prevention and Regulation of Dark Patterns, 2023 (PIB release): 13 specified patterns; check the notified text before legal quoting.
- Baymard Institute (checkout, e-commerce only); Duolingo blog (streak lessons); Android notification-permission docs; UX4G (Government of India) payment pattern; Paytm UPI confirm-name guidance; Lightspeed India multilingual essay; Microsoft Research novice-user study.
- Nir Eyal, Hooked, with published critiques (restricted habit mechanics); Cooper, About Face (posture, excise); Nielsen's heuristics and severity scale; Shneiderman's golden rules; Norman's principles.

## Libraries (used as libraries, not vendored)
- Playwright (Apache-2.0), optional, for rendering. Scripts print NOT MEASURED when it is absent.
- fontTools (MIT), optional, for glyph coverage. Scripts print NOT MEASURED when it is absent.
- axe-core (MPL-2.0) 4.14.1, optional, fetched from npm into a cache by the review skill on first use and pinned; not vendored. Prints NOT MEASURED when offline.
