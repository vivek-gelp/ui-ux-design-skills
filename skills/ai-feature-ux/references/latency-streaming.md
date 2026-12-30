# Latency, streaming and status

Last reviewed: 2026-12

Contents
1. The response ladder for AI waits
2. Streaming
3. Status narration: real work only
4. Long and background jobs
5. Stop, cancel, timeout and failure
6. States to specify
7. Copy patterns

Sources of ideas: NN/g response-time limits [V], Maister's psychology of waiting, Vercel web guidelines (indicator delay and minimum display), Smashing and HAX material on AI status.

---

## 1. The response ladder for AI waits

| Wait | Show |
|---|---|
| Up to about 100 ms | The press state of the control, always [V] |
| 100 ms – 1 s | Nothing extra, or an indicator armed after 150–300 ms that then stays at least 300–500 ms to avoid flicker |
| 1 – 10 s | Streamed output as soon as the first tokens arrive; before that, a status line naming the current step |
| Over 10 s | Named steps with counts, determinate progress where possible, Cancel, and the ability to keep working; notify on completion if the user leaves |
| Any | A timeout becomes a real error with retry and input kept. The general app rule is about 10–15 s with no progress; generation that is visibly streaming or narrating steps can run longer. Set the value per task [U: no source gives an AI-specific figure] |

- Time to first visible output should feel under about one second; this is a derived target, not a measured threshold.
- The 400 ms "Doherty threshold" is a productivity finding from terminal research, useful as a target to acknowledge input, not a perceptual constant.

## 2. Streaming

- Stream text token by token or in small chunks as it is generated.
- **Keep layout stable** while streaming: no jumping containers, no reflow of content above the stream, no scroll hijacking. Auto-scroll follows the stream only while the user is at the bottom; if they scroll up, stop following and show a "Jump to latest" control.
- Render structure progressively (headings, lists) without flashing raw markup; tables and code blocks can appear once their structure is known.
- **Partial results are usable**: readable, selectable, copyable while streaming.
- Stop replaces Send during generation and works instantly; stopped output stays visible, marked as stopped, with Continue or Regenerate.
- Screen readers: announce start and completion politely; do not announce every token. Mark the region busy while streaming.

## 3. Status narration: real work only

Where sources disagree, the rule here is: **narrate real work; never add artificial delay.**

- Narrate specific present-tense steps, with counts and the current item: "Searching 3 projects… Reading 12 documents (4 of 12)… Drafting summary…".
- Steps come from the system's actual events (tool calls, retrieval, processing stages). Do not script a sequence that runs regardless of what the system is doing.
- **Floor: no fake work.** No staged "Analysing…" or "Verifying…" animation over a result that is already available; no artificial delay to seem thorough. This is the Sneaking pattern and fails the Floor.
- The only allowed padding is the minimum display time that prevents an indicator from flickering (about 300–500 ms).
- If a result is instant and users might doubt it, show evidence of what was checked (a short summary of sources or rules applied), not a wait.
- Rotating messages need about 4–6 s each to be readable; never stall at 99%.
- "Thinking…" alone gives no information. If the model is reasoning with no observable steps, say what it is working on ("Working out the schedule for 6 crews…").

## 4. Long and background jobs

- Jobs over about 10 s: show steps and progress, let the user keep working elsewhere in the product.
- Agent runs of minutes or more: run in the background, show a persistent, compact status (in a header or activity panel), notify on completion or when input is needed.
- When the agent needs a decision mid-run, the notification says what is needed and opens straight to the decision.
- On return, show a summary of what was done, what is pending, and anything that failed, with links to the log (see `agents.md`).
- Preemptive start: begin work on file select or as soon as intent is clear, where it is safe and cheap.

## 5. Stop, cancel, timeout and failure

- Stop and Cancel always available and immediate. Cancelling an agent mid-run states which steps already happened and offers to undo them where possible.
- Timeout converts to an error: what happened, whether anything was done, retry, input kept.
- Rate limits and quota: say when the user can try again or what they can do now; never a bare code.
- Network loss during generation: keep what arrived, mark it incomplete, offer retry when back online.
- Refusals: say plainly what cannot be done and, where possible, what can. No moralising.

## 6. States to specify

For every AI surface, specify:

| State | Content |
|---|---|
| Idle / empty | Starters, capability hint, scope controls |
| Submitting | Press state; input locked or queued |
| Waiting for first output | Named step |
| Streaming | Progressive output, Stop |
| Stopped by user | Partial output, marked stopped, Continue / Regenerate |
| Complete | Output, citations, follow-ups, feedback, copy |
| Low confidence | Caveat near the claim; review prompt |
| Nothing found | Plain statement, suggestions to widen scope |
| Refused / out of scope | What cannot be done, what can |
| Failed | Cause, retry, input kept |
| Timed out | Same as failed, plus whether anything was done |
| Offline | Input kept, queued if the product supports it, clear status |
| Background running | Compact status, notification on completion |
| Needs input mid-run | Decision prompt with options |

## 7. Copy patterns

| Moment | Example |
|---|---|
| Step narration | "Reading 4 invoices… Matching to purchase orders (2 of 4)…" |
| Long job | "This takes about 2 minutes. You can keep working; we'll notify you." |
| Stopped | "Stopped. Continue or regenerate?" |
| Timeout | "This took too long and was stopped. Nothing was sent. Try again?" |
| Quota | "You've reached today's limit. It resets at 00:00, or ask an admin to raise it." |
| Network loss | "Connection lost. The part above was received. Retry when you're back online." |

Avoid: "Thinking…" alone, "Please wait", fake percentages, countdowns that are not real.
