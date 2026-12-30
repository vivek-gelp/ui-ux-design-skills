---
name: "ai-feature-ux"
description: Design rules for AI-powered features and agents inside a product. Use when designing a chat or assistant interface, copilot, prompt box, AI suggestions, summarise or generate actions, voice or multimodal input, streaming responses, citations, AI disclosure, memory controls, or an agent that takes actions for the user, including approvals, autonomy levels, action previews, activity logs, undo and human hand-off. Helps decide between chat and embedded controls, sets latency and status behaviour, and provides a review checklist based on established human-AI interaction guidelines. Works alongside app-design, which owns the overall workflow; for audits, design-review leads and this skill supplies the domain checklist. Not for general app design without an AI feature, prompt engineering, model selection or building the AI backend.
---

# AI feature UX

Rules for any part of a product where a model generates, decides or acts. This skill supplies domain rules. It does not run the overall design workflow.

**Works alongside `app-design`.** If `app-design` is loaded, follow its gates and use this skill when a screen or flow contains an AI step. If it is not loaded, still write a one-paragraph brief (who, what task, what happens when the AI is wrong) before designing.

**Proportionality.** Adding a "Summarise" button needs steps 1–4 only. An agent that sends, pays, deletes or shares on the user's behalf needs every step.

## Tiers and tags used here

- **Floor**: never ships if violated. **Reflex**: default; override only with a reason recorded in DESIGN.md. **Finish**: craft, reported but never blocking.
- Rules are standard practice unless tagged. **[V]** = checked against a primary source. **[U]** = unverified or single-source: advisory only, never Floor.
- Shared Floor rules are in `references/floor.md` (synced from the repo's shared source). Read it once per session before building or reviewing.

## Floor rules for AI features

1. **Preview before commit (FL23)** for any action that is irreversible, external (leaves the product: email, message, post, API call to a third party), financial, or shares data. The preview shows the plan in plain language, what will be sent to whom, cost or time if known, and offers Proceed / Edit / Do it myself.
2. **No fake work (FL20).** Status narration describes steps that are really happening. Never add artificial delay or a staged "Verifying…" sequence over an instant result. The only padding allowed is a minimum display of about 300–500 ms so an indicator does not flicker.
3. **No invented facts presented as sourced (FL18).** A citation must point to a real source that supports the claim. If the model cannot ground a claim, it says so or drops the claim.
4. **No lost input (FL16).** A failed or stopped generation keeps the user's prompt, attachments and settings so they can retry or edit.

Strong Reflex: streaming output and running agents have a visible Stop control that works immediately.

Primary sources for these rules are listed at the top of each reference file.

## Step 1: Does this need chat?

Read `references/chat-vs-embedded.md` **before choosing the interaction model**.

- Narrow, known intent (rewrite this, summarise this, fill this form, categorise these rows) → **embedded control** at the point of work: an inline action, a smart default, a suggestion the user accepts or dismisses, a preset, a slider.
- Open-ended exploration, questions across many sources, multi-turn refinement → **chat**, with scaffolding (starters, capability hints, scope controls, one-click follow-ups).
- Structured answers (comparisons, options, records, locations) → render as components (table, cards, choices, form, map), not paragraphs.
- Reflex: tapping and selecting beats typing. If the user would type the same prompt repeatedly, make it a button or preset.

## Step 2: What happens when it is wrong?

For each AI step, write two lines in the spec:
- **Cost of a wrong output** (false positive and false negative separately) and who bears it.
- **Recovery path**: how the user notices, dismisses, corrects or undoes it, and how cheap that is.

Rules (Reflex):
- Prefer use cases where errors are cheap to spot and fix. If an error is expensive and hard to detect, the step needs a human check or should not be automated.
- Restate understanding before acting on an ambiguous request; ask rather than guess when the request is unclear.
- Offer tweak-and-regenerate controls (shorter, more formal, include X) rather than forcing a full re-prompt.
- Dismissal is one action; correction is in place.

## Step 3: Latency and status

Read `references/latency-streaming.md` **before designing any wait over about one second**.

- Stream text output token by token where the model supports it; keep layout stable while streaming; partial output is usable (copyable, readable).
- Narrate real, specific, present-tense steps with counts: "Reading 4 invoices… Matching to purchase orders (2 of 4)…", not "Thinking…".
- Jobs longer than about 10 s get determinate progress where possible, let the user keep working, and notify on completion. Long agent runs go to the background with a notification.
- A timeout becomes a real error with retry, input kept.

## Step 4: Trust

Read `references/trust-disclosure-memory.md` **before designing any AI output the user will rely on, share, or act on**.

- Reflex: say what the feature can do and how well, at first contact, in plain words. Scope down or ask when unsure.
- Reflex: label AI-generated content where people could mistake it for human-written or verified content.
- Reflex: citations inline and clickable, with a preview of the source; caveat low-confidence claims. Show a confidence indicator only when it helps a decision.
- Reflex: memory is visible and editable, with a way to turn it off or use a temporary (incognito) mode.
- Use plain, non-branded names for features and standard labelled icons. Do not decorate every AI touchpoint with sparkles.

## Step 5: If it acts for the user

Read `references/agents.md` **before designing any agent that takes actions**. The agent set:

1. **Preview** (Floor for irreversible, external, financial or data-sharing actions): plan, recipients, payload summary, cost or time, Proceed / Edit / Do it myself.
2. **Autonomy level per task type**, not one global switch: observe and suggest → plan and propose → act with confirmation → act autonomously. Autonomous only for low-risk, reversible, pre-approved task types, with a notification after. The user can lower the level at any time.
3. **Action log** with status, rationale and Undo; time-limited Undo shows its deadline.
4. **Interrupt and steer** mid-run; expandable step and tool-call log, collapsed by default.
5. **Rationale**: each action carries a short reason grounded in what the user said or set.
6. **Escalation and repair**: when unsure, ask or offer options; offer a human route where one exists; after an error, acknowledge it, say what was fixed, and offer the human route.

## Step 6: Review

Run `references/review-checklist.md` (built on the 18 Microsoft human-AI interaction guidelines plus the Floor rules above). `design-review` uses the same file as its domain lens for AI features. Report Floor failures first, then other findings, and list what was not measured.

Use `references/pattern-vocabulary.md` **when naming options or comparing designs**: it gives a shared vocabulary (pattern groups, autonomy ladder, loop positions). It is a vocabulary, not a checklist.

## Step 7: Instrumentation (suggestions only)

If the team wants to measure the feature, suggest events such as: preview accepted without edit, preview edited, "do it myself" chosen, actions undone, escalations, regenerations, dismissals, thumbs with reason. One published article proposes numeric targets for these (for example accepting about 85% of previews) **[U]**: they are an author's proposals with no study behind them. Present any thresholds as starting points for the team to set, never as benchmarks.

## Output

- Short summary first: chat or embedded, the riskiest AI step and its recovery path, autonomy levels chosen.
- Then specs (state set including streaming, partial, stopped, failed, low-confidence, refused, offline), preview layouts and copy, as files or an artifact.
- End with one next-step offer.

## What this skill does not cover

- Prompt writing, model choice, evaluation and backend architecture.
- General screen design without an AI step: `app-design`.
- Visual identity: `design-directions`.
- Review of a whole product: `design-review` (which can apply this skill's checklist).
