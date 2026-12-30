# Review checklist: AI features and agents

Last reviewed: 2026-12

Contents
1. How to use
2. Floor checks
3. The 18 human-AI interaction guidelines as checks
4. Chat and embedded controls
5. Streaming and status
6. Agents
7. Needs a human

Built on the Microsoft Guidelines for Human-AI Interaction (Amershi et al., CHI 2019; 18 guidelines in four phases) [V: microsoft.com/en-us/haxtoolkit/ai-guidelines], rewritten as checks in our own words, plus this skill's Floor rules. Each item: pass / fail / not assessable, with evidence. Label each result as measured, inspected or not measured.

---

## 1. How to use

- Run section 2 on every AI surface. Run sections 3–6 where they apply.
- Severity: Floor = must fix; P1 major; P2 minor; P3 finish.
- A check that could not be performed (for example, behaviour with real model errors) is "not assessable", not a pass.

## 2. Floor checks

- [ ] Every irreversible, external, financial or data-sharing action has a preview showing plan, recipients, payload and cost, with Proceed / Edit / Do it myself.
- [ ] No staged or artificially delayed "working" sequence; narrated steps correspond to real system events.
- [ ] No citation points to a source that does not exist or does not support the claim.
- [ ] Failed or stopped generations keep the user's prompt, attachments and settings.
- [ ] AI output that lands in user content or records is not applied silently.
- [ ] Shared Floor rules (contrast, focus, targets, not colour alone, states) hold for AI surfaces too.

## 3. The 18 guidelines as checks

**Initially**
- [ ] G1 The user can tell what the feature does and does not do, near the feature.
- [ ] G2 The user can tell how reliable it is, in terms they can act on.

**During interaction**
- [ ] G3 It acts or interrupts at a sensible moment given the user's current task and context.
- [ ] G4 It shows information relevant to the current task, not generic output.
- [ ] G5 Its tone and behaviour fit the social and cultural setting of the users.
- [ ] G6 Output was checked for stereotypes and unfair treatment of groups (state how, or mark not assessable).

**When wrong**
- [ ] G7 Easy to invoke when wanted.
- [ ] G8 Easy to dismiss or ignore when not wanted, at no cost.
- [ ] G9 Easy to edit, refine or recover when it is wrong.
- [ ] G10 When unsure, it narrows scope or asks instead of guessing.
- [ ] G11 The user can find out why it did what it did.

**Over time**
- [ ] G12 It remembers recent interactions where that helps, visibly.
- [ ] G13 It adapts to the user's behaviour where that helps, visibly.
- [ ] G14 Changes to its behaviour are gradual and do not disrupt established use.
- [ ] G15 Users can give fine-grained feedback.
- [ ] G16 Users are told how their actions (feedback, corrections) will change future behaviour.
- [ ] G17 Global controls exist (memory off, data use, autonomy, turn the feature off).
- [ ] G18 Users are told when capabilities change.

## 4. Chat and embedded controls

- [ ] The choice of chat versus embedded control fits the task (narrow intent is not forced into a chat box).
- [ ] The prompt box is scaffolded: starters, capability hints, scope controls, follow-ups.
- [ ] Structured answers are rendered as components (table, cards, choices, form), and those components are accessible.
- [ ] Feature names are plain; icons are standard and labelled; AI identity is consistent and not overused.
- [ ] Context the assistant is using is visible and adjustable.
- [ ] AI-filled fields are marked until confirmed.
- [ ] AI-generated content is labelled where it could be mistaken for human or verified content.
- [ ] Citations are inline, clickable, previewable and dated where time-sensitive.
- [ ] Memory is visible, editable, deletable; a temporary mode exists.

## 5. Streaming and status

- [ ] Output streams; layout stays stable; auto-scroll stops when the user scrolls up.
- [ ] Partial output is usable; Stop is visible and immediate; stopped output is kept and marked.
- [ ] Status names specific steps with counts, not "Thinking…" alone.
- [ ] Waits over about 10 s show progress, allow continued work, and notify on completion.
- [ ] Timeout, quota, network-loss and refusal states are designed, with plain causes and next steps.
- [ ] Screen readers get start and completion announcements, not token-by-token noise.

## 6. Agents

- [ ] Every action is classified (internal reversible, internal irreversible, external, financial, data-sharing).
- [ ] Autonomy is set per task type, visible where the agent's work appears, and lowerable at any time.
- [ ] Autonomous level is used only for low-risk, reversible, pre-approved task types.
- [ ] Action log with status, rationale and Undo; time-limited Undo shows its deadline.
- [ ] Runs can be paused, stopped and steered; stopping reports what already happened.
- [ ] Step and tool-call log available, collapsed by default.
- [ ] Each action has a rationale grounded in the user's own instructions or settings.
- [ ] Escalation asks specific questions with options; a human route exists where possible.
- [ ] Repair copy acknowledges, states the fix, offers a human route.
- [ ] Permissions are narrow, stated in plain language, revocable; limits and hard stops exist for money and external sends.
- [ ] Any metric targets are presented as team-set starting points, not benchmarks.

## 7. Needs a human

List as open items unless real evidence is provided:
- Behaviour with real model errors and edge-case inputs (not just happy-path demos).
- Bias and fairness review with affected users.
- Trust calibration: do users over- or under-rely on it in practice?
- Screen-reader experience of streaming and agent status.
- Users' understanding of autonomy settings and what they authorised.
