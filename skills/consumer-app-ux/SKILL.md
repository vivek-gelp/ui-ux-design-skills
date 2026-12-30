---
name: "consumer-app-ux"
description: Design rules for consumer-facing apps, covering first-run onboarding, activation, sign-up and OTP login, permission requests, push notifications, habits, streaks, progress and rewards, paywalls, subscriptions and cancellation, checkout, payments and UPI, receipts, and trust signals. Use when designing any of these, when asked how to improve retention or engagement, or when a flow might pressure or mislead users. Gives activation and permission-timing rules, ethical limits on habit mechanics, payment-state and money-formatting rules, and a blocklist of deceptive patterns with fairness tests for symmetry, transparency and consent. Works alongside app-design, which owns the overall workflow; for audits, design-review leads and this skill supplies the domain checklist. Not for internal business tools (use business-app-ux), AI features (use ai-feature-ux), or marketing-page visuals (use design-directions).
---

# Consumer app UX

Rules for apps people choose to use in their own time and with their own money. This skill supplies domain rules. It does not run the overall design workflow.

**Works alongside `app-design`.** If `app-design` is loaded, follow its gates and use this skill at Structure and Build for onboarding, permissions, notifications, habit, paywall and payment flows. If it is not loaded, still write a short brief (who, the value moment, the riskiest flow) before designing.

**Proportionality.** Changing one permission prompt needs only step 3 and the ethics gate. A new app's first-run experience, paywall or checkout needs every step.

## Tiers and tags used here

- **Floor**: never ships if violated. **Reflex**: default; override only with a reason recorded in DESIGN.md. **Finish**: craft, reported but never blocking.
- Rules are standard practice unless tagged. **[V]** = checked against a primary source. **[U]** = vendor figure, single company result or unverified: orientation only, never Floor.
- Shared Floor rules are in `references/floor.md` (synced from the repo's shared source). Read it once per session before building or reviewing.

## Step 1: Define the value moment

Write, in one sentence each, in PRODUCT.md:
- **Value moment**: the first time the user gets the thing they came for (first lesson completed, first payment received, first reminder that saved them).
- **Shortest path**: the screens between install and that moment. Count them.
- **What can wait**: account, profile, permissions, preferences, payment. Default answer: all of it, unless the value cannot exist without it.

Then shorten the path. Differentiation comes from the users' own words (reviews, interviews), not from copying the common growth playbook of quiz onboarding, projection charts and three-tier paywalls, which is now baseline.

## Step 2: Onboarding

Read `references/onboarding-activation.md` **before designing any first-run, sign-up or login flow**.

- Reflex: no forced tour or carousel. Teach in context, at the moment of need. A skipped introduction never reappears on its own but stays findable.
- Reflex: defer account creation until the user has something worth saving; let them try first where possible.
- Setup questions only if the answer changes what they see immediately.
- An activation checklist (3–5 steps tied to the value moment) is optional, dismissible, and only credits steps actually done.
- Phone number plus OTP is a common default identity in India and many emerging markets. **Floor (FL17):** OTP fields accept paste and system autofill (`type="text" inputmode="numeric" autocomplete="one-time-code"`, never `type="number"`) [V web.dev], inside a real form so manual entry always works. Reflex: an edit-number link and a resend timer of about 30 s.

## Step 3: Permissions and notifications

Read `references/permissions-notifications.md` **before adding any permission request or notification**.

- Reflex: ask in context, at the first use of the feature that needs it, after explaining the benefit in one line. Never at launch unless the app cannot work at all without it.
- A pre-permission screen, if used, leads to the real system prompt; it never imitates a system dialog.
- Users choose which notification types they get and when; low-priority items batch into digests.
- Every push is specific, timely, actionable and deep-linked to the exact item. No nagging.
- Re-ask only at a moment of strong intent, with a route to system settings.

## Step 4: Habit mechanics, ethically

Read `references/habits-retention.md` **before adding streaks, goals, points, badges, reminders or any retention mechanic**.

- **Floor (FL19, addictive design): allowed only for habits the user has said they want** (learning, practice, fitness, saving). Never variable rewards, infinite feeds or loss anxiety used to increase engagement for revenue.
- Reflex: build in slack (freezes, repair, rest days); celebrate early milestones; never punish a break or shame the user.
- Reflex: an off-switch for streaks and reminders, usage summaries, and natural stopping points.
- Progress shown is real progress. A fabricated head start is deceptive.
- Company-specific results (such as one language-learning app's streak figures) are **[U]** as general predictions; use the design lessons, not the percentages.

## Step 5: Money

Read `references/payments-checkout.md` **before designing any price display, paywall, checkout, payment, refund or receipt**. Read `references/trust-india.md` **when the product serves India or other emerging markets** (UPI, vernacular, shared phones, low-end devices, trust for new internet users).

- **Floor (FL22, FL24): review before commit.** Before the user confirms, show amount, payee, fees, total, currency and FX rate if any, and when it arrives or renews.
- **Floor (FL22): UPI and similar flows show the verified payee name before the PIN or final confirmation**, with the amount large.
- **Floor (FL22): payment states are unambiguous.** Pending, processing, success, failed, reversed: each with time, copyable reference ID and next step. The user is never unsure whether money moved. Retries are idempotent; pending copy tells them not to pay again.
- Reflex: status in words, not colour alone; amounts never truncated; locale formatting (Indian grouping where expected).
- Reflex: every payment path ends in a receipt that can be copied, downloaded and shared.
- Subscriptions: the full price, billing period, renewal date and how to cancel are visible before purchase. Cancelling takes no more steps than subscribing (Floor, symmetry test).

## Step 6: Ethics gate (Floor, FL18 and FL19)

Read `references/deceptive-patterns.md` **before finishing any paywall, cancellation, consent, pricing, urgency, scarcity, social-proof or notification element**.

Apply to every such element:
1. **Blocklist**: none of the 18 deceptive pattern types (deceptive.design taxonomy [V]); for India-facing products, none of the 13 patterns named in the 2023 CCPA dark-pattern guidelines [V list; verify current text before quoting legally].
2. **Symmetry**: declining is as easy and as visible as accepting; cancelling takes no more steps than signing up.
3. **Transparency**: the full price, fees included, from the first screen that shows a price.
4. **Consent**: nothing pre-ticked that benefits the business; decline copy is neutral.
5. **Truth**: no countdown without a real deadline, no stock or demand claims without real data, no invented reviews or numbers.

If asked to build an element that fails the gate, decline that element briefly, explain why in one or two lines, offer the honest alternative (for example a real deadline, a neutral "No thanks", a reminder before trial end), and continue with the rest of the work.

## Step 7: Review

Run `references/review-checklist.md` on every consumer flow. `design-review` uses it as its domain lens for consumer apps. Report Floor failures first, then other findings, and list what was not measured (real-device permission dialogs, real payment provider behaviour, notification delivery, users' reactions).

## Output

- Short summary first: value moment, path length before and after, the riskiest flow and how it was made fair.
- Then flow specs, copy and state sets (including payment pending and failed, permission denied, notifications off) as files or an artifact.
- End with one next-step offer.

## What this skill does not cover

- Visual identity and marketing pages: `design-directions`.
- AI assistants inside the app: `ai-feature-ux`.
- Internal tools and field apps: `business-app-ux`.
- Payment gateway integration, fraud systems and legal advice. Law is given as pointers to verify, never as advice.
