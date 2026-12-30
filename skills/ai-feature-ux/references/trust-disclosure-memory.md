# Trust, disclosure, citations and memory

Last reviewed: 2026-12

Contents
1. Setting expectations
2. Disclosure and labelling
3. Citations and grounding
4. Uncertainty and confidence
5. Errors: cost, recovery and correction
6. Memory and personal data
7. Feedback
8. Copy patterns

Sources of ideas: Microsoft HAX guidelines (G1, G2, G10, G11, G12, G16, G17), NN/g explainable-AI and disclosure articles, Shape of AI governor and trust-builder pattern names, Nudelman and Kempka "UX for AI" (value matrix idea.

---

## 1. Setting expectations

- At first contact, say what the feature does and what it does not, in one or two plain sentences, near the feature, not in a terms page.
- Say how reliable it is in terms the user can act on ("Check figures before sending", "Works best on typed invoices; handwritten ones may need correction").
- When a request is outside scope or ambiguous, say so and narrow it, or ask a clarifying question with tappable options. Do not guess silently.
- Announce capability changes ("Can now read spreadsheets") in context, once.

## 2. Disclosure and labelling

- **Reflex:** label AI-generated content wherever someone could mistake it for human-written, reviewed or verified content: drafts, summaries, auto-filled fields, generated images, messages sent on the user's behalf.
- The label stays with the content when it is copied into records or shared, where the product controls that (for example a "Drafted with AI" note on a sent message, if the user's organisation requires it).
- Fields filled by AI are marked until a person confirms them.
- How much to disclose depends on audience, context and degree of AI involvement; recipients outside the product (customers, regulators) deserve more disclosure than the author.
- Never present AI output as a human's words, or as a system-of-record fact, without that being true.

## 3. Citations and grounding

- **Floor:** no invented sources. A citation points to a real document, record or page that supports the specific claim it is attached to.
- **Reflex:** citations inline, next to the claim, clickable, with a preview (title, snippet, date) on hover or tap; the source opens at the relevant passage where possible.
- Prefer the product's own records as sources and link to them in the product.
- Distinguish sourced statements from the model's own synthesis (for example, cited sentences versus an unmarked summary line, or an explicit "Not found in your documents").
- When nothing relevant is found, say so instead of answering from general knowledge without flagging it.
- Show the date of time-sensitive sources.

## 4. Uncertainty and confidence

- Caveat low-confidence claims in words, near the claim.
- Show a numeric or icon confidence only when it changes what the user does (review this one carefully; this one is safe to accept in bulk). Otherwise it is noise.
- If confidence is shown, it must be calibrated: high-confidence items should in fact be right more often. Uncalibrated scores mislead.
- Low-confidence items can route to a review queue instead of being applied.
- Never express certainty the system does not have, and never hide uncertainty to make a demo look better.

## 5. Errors: cost, recovery and correction

Before designing, write for each AI step:

| Question | Example |
|---|---|
| What does a false positive cost, and who pays? | Invoice marked as duplicate and held: supplier paid late |
| What does a false negative cost? | Duplicate invoice paid twice |
| How does the user notice? | Held invoices appear in a review list with the matched pair |
| How cheap is correction? | One tap to release; reason optional |

- Pick thresholds after costing both error types, not by default.
- Efficient dismissal: one action to reject a suggestion, with no penalty.
- Efficient correction: edit in place; the correction is kept (and, if the product learns from it, the user is told how it will be used).
- Explain on request why the system did something ("Suggested because these two invoices share number and amount").
- Tweak-and-regenerate controls over starting again.
- A failed generation keeps the prompt and attachments (Floor: no lost input) and says what failed in plain words, with retry.

## 6. Memory and personal data

- **Reflex:** what the assistant remembers about the user is visible in one place, editable and deletable item by item.
- A temporary mode (incognito) that neither uses nor stores memory, clearly indicated while active.
- Tell the user, in the moment, when something is being remembered ("I'll remember you prefer weekly summaries. Manage memory").
- Say how user content and corrections are used (product improvement, training, nothing) before the user provides them; respect the organisation's data rules in work products.
- Global controls: turn memory off, clear history, export data.
- Shared devices: memory and history must not leak between users; make the active account obvious.

## 7. Feedback

- Thumbs up and down per answer, with an optional reason chosen from a short list plus free text.
- Feedback never blocks the flow and is never required.
- Tell users what feedback does (if it changes future answers for them, say so; if it only goes to the team, say that).
- Versioned outputs: users can compare a regenerated answer with the previous one and keep either.

## 8. Copy patterns

| Moment | Example |
|---|---|
| Capability statement | "Summarises threads and drafts replies. It can't send messages without you." |
| Reliability note | "Check amounts before posting. Handwritten receipts may be misread." |
| Out of scope | "I can only search this project's documents. Search all projects instead?" |
| Ambiguous request | "Which report did you mean?" + choices |
| Nothing found | "No matching clause in the 3 contracts you selected." |
| Low confidence | "Not sure about this date: the scan is unclear. Please check." |
| AI label | "Draft by assistant · review before sending" |
| Memory saved | "Saved to memory: prefers weekly summaries. Manage" |
| Failure | "Couldn't finish the summary: the file is password-protected. Remove the password or upload another copy." |

Avoid: "As an AI…", false modesty or false confidence, "Something went wrong", jokes when something failed.
