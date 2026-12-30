# Brief and structure

Last reviewed: 2026-12

Read during Steps 1–3: writing PRODUCT.md, diagnosing a redesign, and building the object model, navigation, screen inventory and state matrix.

## Contents
1. Diagnose the plane (redesigns)
2. The brief
3. Objects, actions, tasks
4. Navigation model
5. Screen archetypes
6. Walking a flow
7. State matrix
8. Research, sized honestly

## 1. Diagnose the plane (redesigns)
Garrett's five planes, bottom to top: **Strategy** (who is it for, what outcome) → **Scope** (which features and content) → **Structure** (how screens and flows connect, the conceptual model) → **Skeleton** (layout of each screen, navigation placement) → **Surface** (visual treatment).

Procedure:
1. List every complaint the user or reviewer made, in their words.
2. Tag each with the lowest plane that explains it. "Engineers keep phoning the office to ask what to do next" is Structure (no task home), not Surface.
3. Count. If most tags are Scope or Structure, say so first and propose structural fixes before any visual work. A reskin will not fix them. [S]
4. For a product described as "not working well", begin with an audit of the current screens (the review skill if installed), then this diagnosis.

Write the outcome as a behaviour change, not a feature: "site reports are submitted before the engineer leaves site", not "add a report screen". State what is out of scope.

## 2. The brief
Minimum content before design starts (template: `templates/PRODUCT.md`). Propose answers when the user is silent and mark them `(assumption)`.

- **One primary persona per interface**: who, the context five minutes before and after use, the verb they must accomplish, how it should feel in specific words.
- **Mode and posture** per interface (see the skill's Step 0). Match density to posture: sovereign tools can be dense and keyboard-rich; transient tools are bold and self-explanatory.
- **Perpetual intermediates.** Most users are neither beginners nor experts. Give on-ramps for beginners and accelerators for experts, but optimise for the middle.
- **Incumbent tool.** Name what people use today (spreadsheet, paper, a chat app, a legacy system). Keep its vocabulary; support paste-from-spreadsheet and CSV import where it matters. Users' expectations come from the tools they already use (Jakob's law).
- **Constraints**: platforms, devices and their floor, network quality, languages and scripts, accessibility target (default WCAG 2.2 AA), legal regime, existing brand and design system.

Questions: at most three, only those whose answers change the design. Good: "Will engineers have signal on site?" Bad: "What is your target audience?" when the conversation already says.

## 3. Objects, actions, tasks
1. List the **objects** (nouns) users act on and the **actions** per object. This is the conceptual model; screens come from it, not the other way round.
2. Rank **top tasks** by frequency. The vital few get prominence; the rest go to secondary places (80/20). Use analytics or interviews when they exist instead of guessing.
3. **Name things in the users' words**, checked against their own language (reviews, interviews, the incumbent tool). Internal jargon ("entity", "master data") is a usability failure.
4. **Who carries the complexity** (Tesler). The system carries what it can infer: last-used values, location, lookups such as bank details from a code. Do not simplify so far that users cannot reach their goal.

## 4. Navigation model
Choose by window width, not device type [V for the Android breakpoints]:

| Width class | Navigation |
|---|---|
| Compact, under 600 | Bottom bar, 3–5 top-level peer destinations |
| Medium, 600–839 | Navigation rail |
| Expanded, 840 and up | Rail or sidebar, two panes where the content allows |

Rules:
- The bottom bar is for navigation only, never actions. Never hide or disable a tab; show an explained empty state inside it. Avoid a "More" overflow tab.
- Deep business apps on wide screens: collapsible sidebar, global search or command palette, recents and favourites; breadcrumbs from three levels of hierarchy.
- Navigation stays visible. A hamburger-only menu lowers discoverability on desktop.
- **Trunk test**: on any screen a user can tell which app this is, the screen's name, the major sections, the local options, where they are, and how to search. The screen title matches what they tapped to get there.
- Put the most important destinations first and last in a sequence (serial position); this matters less in scanned grids.
- Web: the URL reflects state (filters, tabs, page, open panel); Back and Forward restore scroll; everything is deep-linkable.

## 5. Screen archetypes
Choose an archetype by task, not habit. The SAP Fiori floorplans are a useful shared vocabulary:

| Task | Archetype |
|---|---|
| Find and act on many items | List report |
| Everything about one object | Object page (header, then anchored sections) |
| Work through a short queue | Worklist |
| Jump to an item by known ID | Initial page (single search field) |
| Find the root cause in data | Analytical list (chart over table) |
| Role home | Overview (cards of the role's work) |
| Long linear creation | Wizard |
| List, detail and sub-detail together | Flexible columns |

Consumer equivalents: feed, detail, composer, stepper, settings, home with one primary task. Record the archetype per screen in the inventory. Domain skills add more (field task home, approval inbox).

## 6. Walking a flow
Walk each key flow through Norman's seven stages: goal, plan, specify, perform, perceive, interpret, compare. At each screen check two questions: "What can I do here?" and "What just happened?". A flow that cannot answer both at every step has a gap.

## 7. State matrix
Floor (FL14): every screen is specified in every applicable state **before** build. Happy-path-only design is the most common failure of generated UI.

States (columns):
| State | What it must contain |
|---|---|
| Empty: first use | What will appear here, why it is empty, the one action that fills it |
| Empty: no results | Echo the query; offer to clear filters |
| Empty: cleared | Confirmation that the user cleared it; how to get it back if possible |
| Empty: no permission | What is restricted and who to ask |
| Loading | Skeleton mirroring the layout, or a spinner for a module; never "No items" |
| Partial | What loaded, what did not, retry for the missing part |
| Error | What happened, why, how to fix, retry; input kept |
| Success | Confirmation and next step |
| Offline | Neutral notice; what still works; queued changes |
| Dense | 1,000 rows; long lists; pagination or virtualisation |
| Worst-case content | Longest names, every script, 200% text, missing images |

Not every state applies to every screen; a cell may say `n/a: <reason>` but never be blank. Scaffold with `python3 scripts/state_matrix.py scaffold --screens "A,B,C"`; validate before G2 with `python3 scripts/state_matrix.py validate state-matrix.md`.

## 8. Research, sized honestly
- Interview for specific past stories ("Tell me about the last time you…"), not opinions about features.
- Generate at least three solutions per problem before choosing.
- Test the riskiest assumption first, at the lowest fidelity that answers it.
- About five users per round per user group, repeated, beats one large study. The "five users find most problems" figure applies to one homogeneous group in one round; a product with several roles needs rounds per role.
- For a small team working with an agent, the useful residue of discovery frameworks is: an outcome statement, an assumptions list, three alternatives, and the cheapest test. Skip the rituals.
