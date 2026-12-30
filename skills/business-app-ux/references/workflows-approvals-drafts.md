# Workflows, approvals, drafts and audit

Last reviewed: 2026-12

Contents
1. Drafts, autosave and commit
2. Edit conflicts
3. Status models
4. Approvals
5. Non-linear and interrupted work
6. Long-running jobs
7. Audit trail
8. Confirmation, undo and destructive actions
9. Copy patterns

Sources of ideas: SAP Fiori draft handling and action placement, NN/g complex-app guidance, Cooper's excise concept, Polaris contextual save bar.

---

## 1. Drafts, autosave and commit

Where sources disagree, the rule here is:

- **Floor: work is never lost.** Anything typed or captured survives navigation, refresh, session expiry, an error and loss of network.
- **Reflex: drafts autosave** within seconds, with a quiet visible status: "Draft saved · 10:42". On failure the status changes to a warning with the cause ("Not saved: you're offline. Saved on this device.").
- **Reflex: committing is a named action.** The button says what happens to the business object: "Submit report", "Post invoice", "Send for approval", "Create purchase order". Not "Save", "OK" or "Submit".
- Before commit, a draft is visibly a draft (label in the header, in lists, and in search results), so nobody mistakes it for a posted record.
- Discarding a draft is explicit ("Discard draft"), secondary, and confirmed only if it destroys substantial work.
- Edit an existing committed record: changes are a draft until "Apply changes" (or a named verb); the committed version stays in force meanwhile and is what others see.
- Simple settings toggles apply immediately; groups of dependent fields use an explicit save with an unsaved-changes guard.
- Submit button: never pre-disabled. On click, disable only while submitting, keep the label, show a progress indicator, send an idempotency key so a double tap does not create two records.

## 2. Edit conflicts

- Detect when someone else changed the record since it was opened.
- Show who and when: "Edited by A. Rao 2 min ago. Review changes."
- Offer: review side by side, keep mine, take theirs, or merge field by field. Last-writer-wins silently is acceptable only for low-risk fields.
- Optional presence: "B. Singh is also editing" on records with frequent collisions.
- For offline edits, see `field-offline.md` section 5.

## 3. Status models

- Write the lifecycle down before designing screens: for example Draft → Submitted → Approved / Rejected / Sent back → Posted → Cancelled.
- Each status has: a name in the users' words, an icon or shape, a colour as secondary cue, who can move it to which next status, and what the user sees about the next step.
- Show the current status in the object header and in list rows; show the history in the audit section.
- A progress indicator (stepper or path) for lifecycles longer than three steps, with guidance on what is needed to advance.
- Actions not allowed in the current status are disabled with the reason ("Can't post: awaiting approval"), or hidden if the role can never take them.

## 4. Approvals

- **Inbox / worklist** of items waiting on the approver, with age and SLA visible, oldest or most urgent first, filterable by type and amount.
- **Full context on one screen:** what is requested, amount, requester, budget or limit remaining, attachments (viewable inline), prior history and comments. The approver should not need another system or another tab to decide.
- **Actions:** Approve, Reject (reason required), Send back for changes (comment required). Optional: Delegate, Request information.
- **Reject reason** is a real field, shown to the requester verbatim and stored in the audit trail.
- **Delegation and out-of-office:** set a delegate with dates; items show "Approving for P. Iyer".
- **Bulk approve** in the worklist for low-risk items, following the bulk sequence in `tables-filters-bulk.md`. High-value items are excluded from bulk or require individual review.
- **Mobile approval:** one tap for routine items; a biometric or PIN step for high-value ones, proportional to risk.
- **Requester side:** shows where the request is, who holds it, since when, and what happens next. Notification when it moves.
- **Escalation:** items past SLA are flagged to the approver and, if configured, escalated, with the escalation visible to both sides.

## 5. Non-linear and interrupted work

Office users are interrupted constantly; field users more so.
- Resumable flows: leaving and returning restores the step, the scroll position and the entered data.
- "Continue where you left off" on the home screen for unfinished drafts.
- Parallel work in tabs or windows does not corrupt drafts (one draft per record per user, or clear conflict handling).
- Remember last-used values, column widths, filters and panel sizes.
- Notes and history help users track their own reasoning across days.
- Copy, export and deep links coordinate with the other tools users use alongside this one.

## 6. Long-running jobs

- Jobs over about 10 s (imports, bulk updates, report generation, sync of large sets) run in the background.
- Show determinate progress (count or percentage), a time estimate when one is honest, Cancel where safe, and let the user keep working.
- On completion: notification plus an entry in a job log with outcome, counts, errors and a link to the affected records.
- Failed jobs say what failed, how many items, and offer retry for the failures only.
- Never stall a progress bar at 99%; never add artificial delay.

## 7. Audit trail

Treat it as a feature:
- Every change records who, when, what changed (before → after), from which device or channel, and why (reason fields, comments).
- Visible on the object page as a History section, filterable by field and person.
- Status changes, approvals, rejections with reasons, and bulk actions all appear.
- Exportable for compliance. Compliance needs must not slow the daily path (buyer vs user split): capture reasons only where they matter.

## 8. Confirmation, undo and destructive actions

| Action | Pattern |
|---|---|
| Reversible (archive, reassign, change status back) | Do it, toast with Undo for 4–10 s, no dialog |
| Irreversible but routine (send to an external party, post to ledger) | Review step or confirmation naming the consequence; button is the verb |
| Destructive (delete records) | Confirmation naming the count and consequence; button "Delete 12 drafts" |
| Catastrophic (delete a project, purge data) | Require typing the resource name |

- Every unnecessary "Are you sure?" weakens the important ones; confirm only what cannot be undone.
- Confirmation dialogs name the action and consequence; buttons are verbs, never OK/Cancel.

## 9. Copy patterns

| Moment | Example |
|---|---|
| Autosave status | "Draft saved · 10:42" |
| Commit button | "Submit report" / "Post invoice" / "Approve 10" |
| Disabled with reason | "Select at least one order to approve" |
| Status blocked | "Can't post yet: waiting for approval from Finance" |
| Partial success | "10 approved, 2 skipped: missing purchase order. View skipped" |
| Conflict | "Changed by A. Rao at 10:40. Review changes before applying yours." |
| Reject reason prompt | "Reason for rejecting (shown to the requester)" |
| Job done | "Import finished: 1,182 rows added, 18 need fixing. View errors" |

Avoid: "Something went wrong", "Invalid input", "Are you sure?", "Submit", "OK".
