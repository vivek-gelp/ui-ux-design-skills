# Review checklist: consumer apps

Last reviewed: 2026-12

Contents
1. How to use
2. Floor checks
3. Activation and onboarding
4. Sign-in and OTP
5. Permissions and notifications
6. Habits and retention
7. Payments, subscriptions, receipts
8. India and emerging markets
9. Needs a human

Use this as the domain lens in `design-review`, or on its own after building. Each item: pass / fail / not assessable, with evidence (screenshot, selector or file:line). Label each result as measured, inspected or not measured.

---

## 1. How to use

- Run section 2 on every flow; the other sections where they apply.
- Severity: Floor = must fix; P1 major; P2 minor; P3 finish.
- Do not pass an item that was not checked.

## 2. Floor checks

- [ ] None of the 18 deceptive pattern types appear (see `deceptive-patterns.md`); for India-facing products, none of the 13 CCPA patterns.
- [ ] Symmetry: declining is as visible as accepting; cancelling takes no more steps than subscribing, in the same channel.
- [ ] Transparency: full price including fees from the first price shown; recurring terms before purchase.
- [ ] Consent: no pre-ticked boxes benefiting the business; neutral decline copy.
- [ ] Truth: no countdown without a real deadline; no unbacked scarcity or popularity; no invented reviews, numbers or testimonials.
- [ ] Payments: review step shows amount, payee, fees, total, timing before confirmation.
- [ ] UPI or similar: verified payee name shown before PIN or final confirmation.
- [ ] Payment states (pending, processing, success, failed, reversed) each have time, copyable reference and next step; pending tells users not to pay again.
- [ ] OTP accepts paste and autofill; not `type="number"`.
- [ ] Habit mechanics serve a habit the user said they want; no variable rewards or engagement-for-revenue loops.
- [ ] No fake "working" sequences or fabricated progress.
- [ ] Shared Floor rules (contrast, focus, targets, not colour alone, states, no lost input) hold.

## 3. Activation and onboarding

- [ ] Value moment written down; path from install counted; non-essential steps deferred.
- [ ] No forced tour; tips appear in context; skipped intro does not reappear but is findable.
- [ ] Account creation deferred where possible.
- [ ] Setup questions change the experience immediately; each skippable.
- [ ] Activation checklist (if any) is optional, dismissible, credits only real steps.
- [ ] Empty screens say what will appear, why empty, and the action that fills them.
- [ ] First-success moment and flow endings are designed (confirmation, summary, next step).
- [ ] Rating requests only after success, never mid-task or after an error.

## 4. Sign-in and OTP

- [ ] `inputmode="numeric"` and `autocomplete="one-time-code"` on the OTP field; real form; manual entry works.
- [ ] Number shown with "Edit number"; resend after about 30 s; alternative channel after failure.
- [ ] Error copy tells the user what to do; no "Invalid OTP".
- [ ] Password managers and passkeys supported where passwords exist; no cognitive tests without alternative.
- [ ] Sensitive fields explain why they are needed.

## 5. Permissions and notifications

- [ ] Each permission requested in context at first use, not at launch (unless essential and explained).
- [ ] Pre-permission screens never imitate system dialogs and lead to the real prompt.
- [ ] Purpose strings are one specific active sentence.
- [ ] Denial degrades gracefully with a manual alternative; re-ask only on strong intent with a link to settings.
- [ ] Users choose notification categories and timing; marketing separate and off unless opted in.
- [ ] Each push is specific, timely, actionable, deep-linked; low-priority items batched.
- [ ] Quiet hours and frequency caps respected; no guilt or fake urgency.
- [ ] Lowest effective tier on the notification ladder used.

## 6. Habits and retention

- [ ] Slack (freezes, rest days, weekly targets) and repair exist; breaks are never punished.
- [ ] Early milestones celebrated proportionately.
- [ ] Streaks, reminders, leaderboards and celebrations can be turned off without losing progress.
- [ ] Sessions have natural stopping points and summaries.
- [ ] Reminders are opt-in, user-timed, pausable, and back off when ignored.
- [ ] Real-money price shown beside any virtual currency.
- [ ] Progress shown is real.
- [ ] Offboarding is easy; pause, downgrade and export offered as options, not obstacles.

## 7. Payments, subscriptions, receipts

- [ ] Amounts never truncated; locale formatting; currency on every amount where ambiguous.
- [ ] Debit and credit shown by sign, colour and label.
- [ ] Processing locks against double submission; retries idempotent.
- [ ] Failure says whether money left the account and offers a safe next step.
- [ ] Every path ends in a findable receipt that can be copied, downloaded, shared.
- [ ] Subscription purchase screen shows price, period, renewal date, trial end and how to cancel.
- [ ] Free or decline option has equal visual weight to paid options.
- [ ] Trial reminder offered and sent before the first charge.
- [ ] Checkout (commerce): guest checkout, total cost early, delivery dates, input kept after error.

## 8. India and emerging markets

- [ ] Default language from device settings; switcher in each language's own script; reachable anywhere.
- [ ] Payment, error, refund and support screens available in the user's language.
- [ ] Indic text never clipped (min-height, not fixed height); every string rendered in every script.
- [ ] Brand fonts verified to cover target scripts, or a named fallback used.
- [ ] Lakh/crore grouping where expected.
- [ ] Data-saver and Wi-Fi-only options for heavy media; data cost shown before large downloads.
- [ ] Shared-phone support: visible active account, quick switching, re-check before payments.
- [ ] Support reachable by phone or chat; COD and verification badges real and visible where relevant.

## 9. Needs a human

List as open items unless evidence from a real test is provided:
- System permission dialogs and notification delivery on real iOS and Android devices.
- Real payment-provider behaviour, including pending and reversed states.
- Native-speaker review of every language.
- Testing with first-time smartphone users and helpers.
- Rendering on budget devices at the largest text size.
- Users' perception of pressure in paywalls and cancellation flows.
