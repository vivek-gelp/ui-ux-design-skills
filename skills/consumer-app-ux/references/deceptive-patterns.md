# Deceptive patterns: blocklist, fairness tests and honest alternatives

Last reviewed: 2026-12. Legal items are pointers to verify, not legal advice.

Contents
1. The rule
2. The 18 types, with honest alternatives
3. India's 13 specified patterns (CCPA 2023)
4. Fairness tests
5. Defaults, nudges and sludge
6. Habituation and warnings
7. Fabricated progress and working states
8. When asked to build a deceptive element
9. Legal pointers

Sources of ideas: deceptive.design type list (Harry Brignull) [V: 18 types, Dec 2026], India's Guidelines for Prevention and Regulation of Dark Patterns 2023 [V list via a law-firm summary], FTC "Bringing Dark Patterns to Light" (2022), Thaler and Sunstein on defaults and sludge. Descriptions are our own words.

---

## 1. The rule

**Floor.** No element of the product uses any pattern below, whoever asks for it. "Who benefits?" is the test for every persuasive technique: if the business benefits at the user's expense through confusion, pressure or concealment, it is out.

## 2. The 18 types, with honest alternatives

| # | Type | What it looks like | Honest alternative |
|---|---|---|---|
| 1 | Sneaking | Information that would change the decision is hidden or delayed; items added without asking | Show all terms and items before commitment |
| 2 | Obstruction | A task the business dislikes is made deliberately hard | Same effort for both directions |
| 3 | Forced action | An unrelated action is required to get what was wanted (sign up to see prices, share contacts to continue) | Ask separately, optional, after value |
| 4 | Comparison prevention | Plans or products made hard to compare (different units, periods) | Same terms, side by side |
| 5 | Hidden costs | Fees appear late in checkout | Full price including fees from the first price shown |
| 6 | Hidden subscription | A one-off purchase silently becomes recurring | Explicit recurring terms and consent |
| 7 | Preselection | Defaults that favour the business (pre-ticked add-ons, marketing opt-ins) | Unticked by default; defaults an informed user would choose |
| 8 | Hard to cancel | Easy to join, maze to leave | Cancel in the same channel, same or fewer steps |
| 9 | Visual interference | The user-favourable option is faded, tiny or hidden; important text is low contrast | Equal visual weight for accept and decline; readable terms |
| 10 | Fake social proof | Invented reviews, activity or popularity | Real reviews and counts only, with source |
| 11 | Trick wording | Double negatives, confusing opt-outs | Plain, positive wording; one meaning |
| 12 | Fake urgency | Countdowns or "offer ends soon" without a real deadline | Real deadlines only, stated plainly |
| 13 | Disguised ads | Ads styled as content, results or controls | Clearly labelled ads, visually distinct |
| 14 | Fake scarcity | "Only 2 left" without real stock data | Real stock levels or nothing |
| 15 | Addictive design | Variable rewards, infinite feeds, loss anxiety to drive compulsive use | User-chosen goals, stopping points, off-switches (see `habits-retention.md`) |
| 16 | Nagging | Repeated prompts to wear the user down | Ask once; re-ask only on strong intent; remember "no" |
| 17 | Confirmshaming | Guilt-tripping decline copy ("No thanks, I like paying more") | Neutral decline: "No thanks", "Not now" |
| 18 | Currency confusion | Virtual currencies that obscure real cost | Show real money prices beside any virtual currency |

## 3. India's 13 specified patterns (CCPA 2023)

Names as listed in the guidelines' annexure [V], with our one-line reading [U: paraphrased from secondary summaries; read the annexure for the legal definitions]. Several overlap with section 2. The authority can add patterns over time; check the current text before quoting it.

| Pattern | Our reading |
|---|---|
| False urgency | Claimed or implied urgency or scarcity that is not real |
| Basket sneaking | Items, donations or charges added at checkout without consent |
| Confirm shaming | Guilt, fear or ridicule used to steer a choice |
| Forced action | Requiring an unrelated purchase, sign-up or data sharing |
| Subscription trap | Hard or hidden cancellation; payment details demanded for "free" trials without clarity; unclear auto-renewal |
| Interface interference | Design that highlights some information and hides or obscures other relevant information |
| Bait and switch | Advertising one outcome and delivering another |
| Drip pricing | Price elements revealed gradually, or a price higher than first shown |
| Disguised advertisement | Ads posing as user content, news or other non-ad material |
| Nagging | Repeated requests or interruptions unrelated to the user's goal |
| Trick question | Confusing or misleading wording to steer a choice |
| SaaS billing | Recurring charges on software subscriptions collected through obscured or silent methods |
| Rogue malware | Malicious software (for example ransomware or scareware) used to deceive or extort users |

## 4. Fairness tests

**Floor**, testable, apply to every paywall, consent, cancellation, pricing, urgency, scarcity, social-proof and notification element:

| Test | Passes when |
|---|---|
| Symmetry | Declining has the same size, weight and position class as accepting ("Reject all" next to "Accept all"); cancelling takes no more steps than signing up and is available in the same channel |
| Transparency | The full price, including fees, is shown from the first screen that shows a price; recurring terms are stated before purchase |
| Consent | No pre-ticked boxes that benefit the business; consent is specific (one purpose per checkbox); decline copy is neutral |
| Truth | Every countdown has a real deadline; every stock, demand or popularity claim is backed by real data; every review is real |
| Reversibility | Users can change their mind: unsubscribe, withdraw consent, undo an add-on, as easily as they did it |

How to run them: count steps for sign-up versus cancel; compare the rendered size and contrast of accept and decline; trace every number on screen to a real data source; check every checkbox's default.

## 5. Defaults, nudges and sludge

- Defaults are the strongest nudge. Set them to what an informed user would choose; privacy-protective by default.
- Remove sludge: friction added to actions that benefit the user (cancelling, claiming a refund, opting out, exporting data).
- Loss framing only for honest consequences ("You'll lose unsaved edits"), never to manufacture fear.
- Anchors only with real reference prices ("Was ₹999" only if it really was, recently).

## 6. Habituation and warnings

- Confirmations and warnings only where they matter; every unnecessary one trains users to click through.
- Vary the form of rare, critical warnings so they are noticed.
- Never use warning styling to scare users into a purchase.

## 7. Fabricated progress and working states

- No fake "Analysing your answers…" sequences to build anticipation before a paywall or result. Narrate real work only; the only padding allowed is the short minimum display that stops an indicator flickering.
- No fake head starts on progress bars.
- Quiz-then-paywall flows must not imply a personalised result that is not actually computed from the answers.

## 8. When asked to build a deceptive element

1. Build the rest of the request.
2. Decline the specific element in one or two plain sentences: what it is, why it is out (it misleads users, and it is regulated in several markets).
3. Offer the honest alternative that serves the same business goal where possible:

| Request | Alternative |
|---|---|
| Countdown timer on a standing offer | A real deadline, or none; highlight the offer's actual value |
| "Only 3 left!" badge without stock data | Real stock if available; otherwise delivery date or popularity from real data |
| Pre-ticked add-on or donation | Unticked option with a clear benefit line |
| "No, I don't want to save money" decline | "No thanks" |
| Cancel flow with five screens | One optional reason, one optional offer, then confirm |
| Fake reviews or testimonial placeholders | Ask real users; until then, no testimonials section |
| Trial that silently converts | Trial with the charge date stated and a reminder before it |

4. Record the decision in DESIGN.md (decision log) so it is not re-litigated each session.

## 9. Legal pointers

Deceptive patterns are increasingly unlawful, not just unethical. Verify current status before relying on any of these:
- EU: Digital Services Act Article 25 (interface design), GDPR consent rules, consumer protection directives.
- US: the FTC's 2022 staff report on dark patterns and subsequent enforcement; state privacy laws.
- India: CCPA Guidelines for Prevention and Regulation of Dark Patterns, 2023 (section 3).
- UK: CMA guidance on online choice architecture.
