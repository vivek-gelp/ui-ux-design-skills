# Deceptive patterns: review scan

Last reviewed: 2026-12. Type list checked against deceptive.design (18 types) on 2026-12-13.

Read this for the ethics step of every review, and whenever `deceptive_scan.py` reports a suspect. Every deceptive pattern is a Floor failure (FL19). A script can prove only a few; the rest need you to walk the flow.

## Contents
1. The three fairness tests
2. The 18 types: what to look for and how it is checked
3. Fake waits and fake progress
4. Defaults and nudges
5. Confirming suspects
6. If asked to add one
7. Legal context (pointers only)

## 1. The three fairness tests
Apply all three to every paywall, sign-up, cancellation, consent, upsell and urgency element.
1. **Symmetry.** Cancelling takes no more steps, and no different channel, than signing up. "Reject" or "No thanks" has the same visual weight as "Accept" (size, fill, contrast, position). `deceptive_scan.py` measures the weight of accept/decline pairs in the same container.
2. **Transparency.** The full price, including every fee, appears on the first screen that shows a price. Renewal price, date and how to cancel sit next to the commit button at body size.
3. **Consent.** Nothing optional is pre-ticked. Decline copy is neutral ("No thanks", "Not now"). No countdown unless the deadline is real; no invented social proof.

## 2. The 18 types: what to look for and how it is checked
Check key: **M** = measured by `deceptive_scan.py` (Floor if found); **S** = suspect from a text pattern, confirm before reporting as fact; **W** = walk the flow yourself.
| Type | What it is | Look for | Check |
|---|---|---|---|
| Sneaking | Something added or changed without clear consent | Items appearing in the basket; costs or terms revealed late | W |
| Obstruction | Making a goal needlessly hard | Extra steps, hidden links, loops on the path the business dislikes | W |
| Forced action | Requiring something unrelated to proceed | Account, newsletter or app install demanded to continue | W |
| Comparison prevention | Making options hard to compare | Plans with incomparable units, features split across pages | W |
| Hidden costs | Fees revealed at the end | "Fees added at checkout", "+ taxes", service fees | S, W |
| Hidden subscription | Recurring charge not made clear | Auto-renewal in small print, trial that converts silently | S (small-print renewal), W |
| Preselection | Options chosen for the user | Pre-ticked marketing, add-ons, insurance, donations | M |
| Hard to cancel | Cancelling is harder than joining | "Call to cancel", cancel only by post, retention mazes | S, W |
| Visual interference | Styling that hides or misleads | Tiny grey "Reject" beside a big "Accept"; important text in low contrast | M (accept/decline weight), contrast.py |
| Fake social proof | Invented activity or endorsement | "14 people viewing", fabricated reviews or logos | S |
| Trick wording | Confusing language that flips meaning | Double negatives, "uncheck to not receive" | S |
| Fake urgency | Invented time pressure | Countdown that restarts on reload, "offer ends soon" with no date | M (reload test), S |
| Disguised ads | Ads styled as content or controls | Fake download buttons, unlabelled sponsored items | W |
| Fake scarcity | Invented limited supply | "Only 2 left" not backed by inventory | S |
| Addictive design | Mechanics that exploit compulsion | Infinite feeds, variable rewards, streak-loss anxiety for engagement | W |
| Nagging | Repeated interruptions | Prompts that return after "Not now" within the session | W |
| Confirmshaming | Guilt in the decline option | "No thanks, I don't like saving money" | M |
| Currency confusion | Obscuring the real cost | Points, credits or tokens without the money equivalent | W |

## 3. Fake waits and fake progress
- Narrate real work only. An artificial delay, or a staged "Verifying… Securing… Almost there" sequence over an instant result, is sneaking and fails FL20.
- The only permitted padding is a 300–500 ms minimum display that stops an indicator flickering.
- Progress bars and activation checklists must be honest: no fake head start, no stall at 99%.

## 4. Defaults and nudges
- Defaults are the strongest nudge: they should match what an informed user would choose, and be privacy-protective. [Reflex]
- Loss framing only for honest consequences ("You'll lose unsaved edits"). Anchor prices only when the reference price is real.
- Habit mechanics (streaks, rewards) only for habits the user wants, with slack, repair and an off switch; never variable rewards or loss anxiety to drive revenue.
- Ask "who benefits?" for every persuasive element. If only the business, it is a finding.

## 5. Confirming suspects
- A suspect (S) is reported under "Floor items to confirm", not as a proven failure. Name what would settle it: "Confirm the stock count comes from live inventory."
- The countdown reload test is evidence, not proof of intent; report what was observed ("restarted from 9:58 after reload").
- Never invent intent. Describe the pattern and its effect on the user.

## 6. If asked to add one
If the user asks the reviewer to approve or add a deceptive element (a confirmshaming decline, a pre-ticked add-on, a fake "3 left"), decline that element in one line, give the honest alternative (neutral decline, unticked opt-in, real stock or nothing), and continue with the rest of the review.

## 7. Legal context (pointers only)
Not legal advice; verify current text before quoting.
- **EU:** Digital Services Act Art. 25 prohibits deceptive interface design on online platforms; GDPR consent must be freely given and unambiguous (no pre-ticked boxes).
- **US:** the FTC's 2022 staff report "Bringing Dark Patterns to Light" sets out enforcement priorities.
- **India:** the CCPA Guidelines for Prevention and Regulation of Dark Patterns (issued 30 November 2023) specify 13 patterns: false urgency, basket sneaking, confirm shaming, forced action, subscription trap, interface interference, bait and switch, drip pricing, disguised advertisement, nagging, trick question, SaaS billing and rogue malware. [Count from the government press release; names from secondary summaries; check the notified text before relying on it.]
