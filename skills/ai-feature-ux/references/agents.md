# Agents that act for the user

Last reviewed: 2026-12

Contents
1. Classify every action
2. Preview before commit
3. Autonomy levels per task type
4. Action log and undo
5. Interrupt, steer and observe
6. Rationale
7. Escalation and repair
8. Permissions and scope
9. Rollout
10. Instrumentation (suggestions, not benchmarks)
11. Copy patterns

Sources of ideas: Smashing Magazine "Designing Agentic AI: Practical UX Patterns" (Yocco, Feb 2026) [V for content; its metrics are proposals], Yocco's ladder of autonomy, Macfadyen "Designing AI Interfaces" (reveal the plan, interruptibility, Shape of AI governor patterns, Microsoft HAX.

---

## 1. Classify every action

List every action the agent can take and tag each:

| Tag | Meaning | Examples |
|---|---|---|
| Internal, reversible | Stays in the product and can be undone | Draft a reply, tag records, reorder a list |
| Internal, irreversible | Stays in the product but cannot be undone | Delete permanently, post to a ledger |
| External | Leaves the product | Send email or message, post publicly, call a third-party API, place an order |
| Financial | Moves or commits money | Pay an invoice, buy, refund, change a subscription |
| Data-sharing | Discloses user or third-party data | Share a file, add a collaborator, send personal details |

The tag decides the minimum safeguard. An action with any of the last four tags requires a preview (Floor).

## 2. Preview before commit

**Floor:** before any irreversible, external, financial or data-sharing action, show a preview and wait for the user.

The preview contains:
- The plan in plain language, step by step if there are several actions.
- Exactly what will be sent or changed, to whom: recipients, amounts, files, fields (a diff for edits, a draft card for messages, "Will send 3 emails to…" for batches).
- Cost and time if known (money, credits, how long).
- What cannot be undone, stated plainly.
- Three choices: **Proceed** (verb naming the action: "Send 3 invoices"), **Edit** (opens the draft or plan for changes), **Do it myself** (hands over the prepared material without acting).

Rules:
- Batches show the count and allow removing items before proceeding.
- The preview is the real payload, not a paraphrase of it.
- Financial actions add a step proportional to risk (PIN, biometric) after the preview.
- A preview approved once does not authorise a later, different action.

## 3. Autonomy levels per task type

Four levels, set per task type, never one global switch:

| Level | Agent does | User does | Use for |
|---|---|---|---|
| 1. Observe and suggest | Notices and suggests | Decides and acts | New task types; high stakes |
| 2. Plan and propose | Prepares a full plan or draft | Approves, edits or rejects each | Most external or financial work at first |
| 3. Act with confirmation | Acts after a one-tap confirm on the preview | Confirms | Routine tasks with a track record |
| 4. Act autonomously | Acts, then notifies | Reviews the log, undoes if needed | Only low-risk, reversible, pre-approved task types |

- Earn each level: move a task type up only after it has worked reliably at the level below, and with the user's explicit consent.
- The user can lower any level at any time, in one place, and the change takes effect immediately.
- Level 4 never applies to irreversible, financial or data-sharing actions.
- Show the current level where the user meets the agent's work ("Auto-filing receipts · change").
- Loop vocabulary: human *in* the loop (approves each step), *on* the loop (monitors live, can interrupt), *out of* the loop (reviews afterwards). Levels 1–3 are in the loop; level 4 is on or out.

## 4. Action log and undo

- A chronological log of every action: what, when, on what, status (done, pending, failed, undone), the rationale, and Undo where possible.
- **Time-limited undo shows its deadline** ("Undo until 10:47").
- Undo over confirmation for reversible steps: do it, report it, allow undo.
- Failed actions in the log say why and offer retry or hand-off.
- The log is reachable from every notification and summary.
- After a background run, a summary at the top: done, pending, failed, needs your input.

## 5. Interrupt, steer and observe

- The run can be paused, stopped or redirected at any point; stopping says what already happened.
- Users can add instructions mid-run ("skip the overdue ones") without restarting.
- Show the plan before or as the run starts, and progress against it.
- A step and tool-call log (what was read, which tools were called, with what result) is available, **collapsed by default**, for audit and debugging.
- Narrated status follows the rules in `latency-streaming.md` (real steps only).

## 6. Rationale

- Each action carries a short reason, grounded in what the user said or set: "Sent because you asked for reminders 3 days before due dates."
- "Why?" is one tap from any action in the log.
- Do not invent reasons after the fact; the rationale reflects the rule or instruction actually used.

## 7. Escalation and repair

Escalation, when the agent is unsure or blocked:
- Ask a specific question with options, rather than guessing.
- Offer alternatives when the requested action is impossible.
- Hand off to a human (a teammate, support) where such a route exists, with context attached so nobody re-explains.

Repair, after an error:
- Acknowledge it plainly.
- Say what was done to fix it (undone, corrected, recipient informed).
- Offer the human route.
- A well-handled failure can preserve trust; a hidden one destroys it.

## 8. Permissions and scope

- Grant the agent the narrowest permissions the task needs; show them in plain language ("Can read your invoices and draft emails. Can't send without your approval.").
- Scopes are visible and revocable in one place.
- The agent states its scope when asked to go beyond it ("I can only manage travel bookings").
- Spending limits and recipient allow-lists for financial and external actions.
- Hard stops (circuit breakers) for unusual volume, amount or recipients: pause and ask.

## 9. Rollout

Sequence suggested by the source article, rewritten:
1. Suggest and propose only, with preview and log built first.
2. Act with confirmation, adding per-task autonomy settings and rationales.
3. Autonomy only for low-risk, pre-approved task types, decided from data gathered in step 2.

## 10. Instrumentation (suggestions, not benchmarks)

Events worth logging: preview shown, accepted unchanged, edited, "do it myself", rejected; actions undone; escalations and their outcome; autonomy level changes; "Why?" opened.

The source article proposes targets such as about 85% of previews accepted unchanged, reviewing the model if overrides exceed about 10%, disabling automation for a task if more than about 5% of its actions are undone, an escalation rate of 5–15%, and recovery after escalation above 90% **[U]**. The article calls them representative benchmarks but cites no study. Present them only as starting points for a team to set and tune, never as thresholds the design must meet.

## 11. Copy patterns

| Moment | Example |
|---|---|
| Preview header | "Ready to send 3 invoices" |
| Preview detail | "To: accounts@… (2), billing@… (1). Total ₹4,12,000. Can't be unsent." |
| Choices | "Send 3 invoices" · "Edit" · "I'll send them myself" |
| Autonomy setting | "Filing receipts: Ask me first / Do it and tell me" |
| Log entry | "10:42 · Filed 12 receipts to March expenses · because you set auto-filing · Undo until 10:52" |
| Escalation | "Two invoices have no PO number. Send them anyway, skip them, or ask Finance?" |
| Repair | "I sent the reminder to the wrong contact. I've sent a correction and updated the contact. Talk to support?" |
| Scope | "I can draft emails but can't send without your approval." |
