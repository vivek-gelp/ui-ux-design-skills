# Pattern vocabulary for AI features

Last reviewed: 2026-12

Contents
1. How to use this file
2. Pattern groups (names only)
3. Autonomy ladder
4. Loop positions
5. Human-AI interaction phases
6. Audit questions per AI step

This is shared vocabulary for naming options and comparing designs. It is **not a checklist**: do not try to include every pattern. Use `review-checklist.md` for review.

Sources of ideas: Shape of AI (Emily Campbell; group names and pattern names), Microsoft HAX phases, Yocco's ladder of autonomy, AI Interaction Atlas (quietloudlab; audit questions). Descriptions below are our own one-liners.

---

## 1. How to use this file

- When proposing options, name them with these terms so the user can compare ("Option A: inline action plus draft mode; Option B: chat with action plan and verification").
- When reviewing, use the names to say what is missing ("no governor before the external send").

## 2. Pattern groups (names only)

| Group | What it is for | Pattern names worth knowing |
|---|---|---|
| Wayfinders | Helping users start | Example gallery, suggestions, templates, initial call to action, follow-up questions, nudges |
| Inputs | Ways to ask | Open input, inline action, auto-fill, describe, expand, summary, transform, restructure, restyle, regenerate, inpainting (regenerate one region), madlibs (fill-in-the-blank prompts), chained actions |
| Tuners | Shaping the request | Attachments, connectors, filters, modes, parameters, preset styles, saved styles, voice and tone, prompt enhancer, model choice |
| Governors | Human oversight | Action plan, verification, cost estimate, draft mode, sample response, citations, references, controls (pause and stop), branches, variations, memory, stream of thought (visible steps), shared vision |
| Trust builders | Honesty and consent | Disclosure, caveat, consent, data ownership, footprints (trace from prompt to result), incognito, watermark |
| Identifiers | How the AI presents itself | Name, avatar, colour, iconography, personality |

Governors and trust builders matter most for products that act on the user's behalf.

## 3. Autonomy ladder

1. Observe and suggest.
2. Plan and propose.
3. Act with confirmation.
4. Act autonomously, then report (low-risk, reversible, pre-approved only).

Set per task type; earn each rung; the user can step down at any time. See `agents.md`.

## 4. Loop positions

- **In the loop**: a person approves each step. High stakes, new tasks.
- **On the loop**: the agent acts while a person watches and can interrupt.
- **Out of the loop**: the agent acts alone and leaves an audit trail. Only low-risk, reversible, pre-approved tasks.

## 5. Human-AI interaction phases

The Microsoft HAX guidelines group their 18 items into four phases. Use the phases to check coverage across the user's whole relationship with the feature:

| Phase | Design question |
|---|---|
| Initially | Does the user know what it can do, and how well? |
| During interaction | Is it timely, relevant, socially appropriate and free of bias? |
| When wrong | Can the user invoke, dismiss and correct it cheaply, and understand why it acted? |
| Over time | Does it remember sensibly, adapt carefully, accept feedback, explain consequences, offer global controls, and announce changes? |

Full checks: `review-checklist.md`.

## 6. Audit questions per AI step

For each step in a flow, answer:
- Is this step probabilistic (model) or deterministic (rules, code)?
- Where does human judgment sit: before, during, after, or nowhere?
- Who is accountable when it fails, and how would they find out?
- What constraint dominates: latency, privacy, accuracy or cost?
- Through which touchpoint does the user meet it: screen, notification, voice, API, email?
