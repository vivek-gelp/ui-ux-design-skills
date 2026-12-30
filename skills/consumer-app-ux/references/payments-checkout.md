# Payments, checkout, subscriptions and receipts

Last reviewed: 2026-12. Regulatory notes are pointers to verify, not legal advice.

Contents
1. Review before commit
2. Payment states
3. Money formatting
4. Authentication and security
5. UPI flow
6. Checkout (commerce)
7. Subscriptions, trials and paywalls
8. Cancellation and refunds
9. Receipts
10. Copy patterns
11. States to specify

Sources of ideas: UX4G payment-transaction pattern (Government of India), Baymard checkout research [V for figures, e-commerce only], Paytm guidance on the confirm-name step [V], NPCI UPI brand guidelines (pointer), web.dev OTP article [V], WCAG 2.2 SC 3.3.4 and 3.3.8.

---

## 1. Review before commit

**Floor.** Before the user confirms any payment, show on one screen:
- Amount, large, with currency symbol.
- Payee name (verified where the rail provides it) and identifier (masked where appropriate).
- Fees, taxes and the total; currency and exchange rate if converting.
- When it arrives, or when it renews and at what price for recurring charges.
- The payment method being used.

This review step also meets WCAG 2.2's error-prevention requirement for financial transactions. Confirm with a PIN or biometric step proportional to the risk and amount.

## 2. Payment states

**Floor:** the user is never unsure whether money moved.

| State | Show |
|---|---|
| Processing | Screen locked against double submission; text plus icon "Processing payment. Don't close the app."; polite announcement for screen readers |
| Pending | "We're confirming with your bank. Don't pay again: your money is safe. We'll update you by [time]." Status page and notification when resolved |
| Success | "Paid ₹1,200 to R. Kumar", time, reference ID (copyable), receipt actions, next step |
| Failed | Reason in plain words, whether money left the account, a safe retry or another method |
| Reversed / refunded | Amount, when it returns, to which account, reference ID |

- Every state has a timestamp, a copyable reference ID and a next step.
- Retries are idempotent (one payment per intent, enforced server-side); the UI never invites a second payment while one is pending.
- Status in words, never colour alone.
- Pending is a first-class state, not an error: some rails, UPI included, often leave payments pending for a while.

## 3. Money formatting

- Locale-aware formatting through `Intl.NumberFormat`; Indian grouping (₹1,23,456.00) with `en-IN` where users expect it.
- Tabular numerals in lists and summaries; right-align amounts in tables.
- One decimal convention per context: 0 or 2 decimals, never mixed.
- Debits and credits by sign **and** colour **and** label.
- **Never truncate an amount.** Wrap or shrink the container, not the number.
- Show the currency symbol or code on every amount where more than one currency is possible.
- Non-breaking space between number and unit where the format uses one.

## 4. Authentication and security

- Prefer passkeys and biometrics over SMS OTP where available; keep OTP as a fallback.
- OTP fields: `type="text" inputmode="numeric" autocomplete="one-time-code"`, paste and autofill always allowed (**Floor**, accessible authentication). See `onboarding-activation.md` section 5.
- Session timeouts warn before expiry and allow extending; entered data survives re-authentication.
- Sensitive values (account numbers, card numbers, balances on shared screens) masked with a reveal control.
- Regulators may require specific factors; in India, RBI authentication directions for digital payments apply **[U: verify the current direction before designing around specific factors]**.

## 5. UPI flow

Sequence (UX4G pattern, rewritten): summary → choose method → confirm payee → PIN → processing → success, failure or pending → receipt.

- **Floor:** show the payee's verified name before the PIN, with the amount large. This is the last defence against paying the wrong person [V: Paytm guidance]; make it readable, not small print.
- Show the UPI ID or the last digits of the account under the name.
- Apps that launch UPI apps by intent: show the amount and payee before handing off, and handle every return outcome (success, failure, pending, and user cancelled).
- QR payments: show the decoded payee name and let the user enter or confirm the amount before proceeding.
- Collect requests: show who is requesting, the amount, and that approving sends money; never phrase a collect request as receiving money.
- Follow the NPCI and UPI app brand rules for marks and logos on the method picker (pointer; check the current guideline).
- Lock the screen during processing with a text and icon message; announce status politely.

## 6. Checkout (commerce)

Baymard figures apply to e-commerce checkout only; do not transfer them to other flows [V]: average cart abandonment about 70% across studies; among fixable reasons, extra costs (about 40%), forced account creation (about 18%) and long or complicated checkout (about 17%) lead.

Rules that follow:
- Guest checkout prominent; offer account creation after the order.
- Total cost (shipping, tax, fees) visible early, before the payment step.
- Delivery dates, not speeds ("Arrives Thu 12 Dec").
- Quantity changed with +/− buttons.
- Wallets and UPI intent offered on mobile.
- Trust signals near the payment fields (security note, accepted methods, support contact).
- Keep everything the user entered after an error.
- Cash on delivery visible where it is a trust signal (see `trust-india.md`).
- A cutoff countdown ("Order in 2 h 14 m for delivery Thursday") only when the cutoff is real.

## 7. Subscriptions, trials and paywalls

- Before purchase: full price, billing period, renewal date, what happens at trial end, and how to cancel, all on the purchase screen.
- Show the price per billing period as charged; a per-week or per-day breakdown can be secondary, never the only figure.
- Free trials: state the date the first charge happens and the amount; offer a reminder before the trial ends (and send it).
- Plans compared on the same terms (same billing period, same units); no plan made hard to compare.
- The free or decline option is visible and has the same weight as the paid option ("Continue with free plan" as a real button, not a faint link).
- No paywall before the user has seen any value, unless the product is paid-only and says so up front.
- Price changes: announced in advance, with the option to cancel before the new price applies.

## 8. Cancellation and refunds

- **Floor (symmetry):** cancelling takes no more steps than subscribing, and is available in the same channel (if you can subscribe in the app, you can cancel in the app).
- One optional question about why; one optional retention offer, shown once, with a neutral decline.
- Confirm cancellation with the end date of access and what happens to the user's data.
- Refunds: say how much, by when, to which method, with a reference ID and a status the user can check.

## 9. Receipts

- Every payment path, including failed and refunded, ends in a record the user can find later.
- Receipt contains: amount, payee, date and time, method, reference ID, fees, tax details where required.
- Copy reference, download (PDF), and share (including to messaging apps users already use).
- Payment history searchable by payee, amount and date.

## 10. Copy patterns

| Moment | Example |
|---|---|
| Review | "Pay ₹1,200 to R. Kumar (rkumar@bank) · Fee ₹0 · Total ₹1,200" |
| Confirm button | "Pay ₹1,200" |
| Processing | "Processing payment. Don't close the app." |
| Pending | "We're confirming with your bank. Don't pay again: your money is safe. We'll update you by 10:55." |
| Failed, money not taken | "Payment failed: your bank declined it. No money was taken. Try another method?" |
| Failed, money taken | "Payment didn't go through, but your bank debited ₹1,200. It will be returned within [period]. Reference 4821…" |
| Trial | "Free until 20 Dec, then ₹499 a month. We'll remind you on 17 Dec. Cancel anytime in Settings." |
| Cancel confirmed | "Cancelled. You have Premium until 31 Dec. Your notes stay saved." |

Avoid: "Transaction failed" with no reason, "Error 502", "Please retry" while a payment is pending.

## 11. States to specify

Review, authenticating, processing, pending, success, failed (money taken / not taken), reversed, refunded, timed out, network lost during payment, app closed during payment and reopened, duplicate attempt blocked, trial active, trial ending, renewed, price changed, cancelled with access remaining, expired.
