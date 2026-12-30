# Onboarding and activation

Last reviewed: 2026-12

Contents
1. Activation and the value moment
2. First run
3. Setup questions
4. Account creation and sign-in
5. OTP login
6. Activation checklists
7. Empty first-run states
8. Peaks and endings
9. Ratings, upsells and other asks
10. States to specify

Sources of ideas: Apple HIG onboarding guidance, NN/g on the paradox of the active user, growth.design case studies, Baymard guest-first finding, web.dev SMS OTP form article [V], endowed-progress research [V].

---

## 1. Activation and the value moment

- Activation means the user received real value for the first time, not that they finished sign-up.
- Write the value moment down and count the steps from install to it. Every step that does not contribute is a candidate for deferral or removal.
- Gradual engagement: let people use the product before asking for anything. Ask for an account, details and permissions when there is something to save or a feature that needs them.
- Measure activation by the value moment reached, not by screens completed.

## 2. First run

- **Reflex: no forced tour.** Users skip instructions and start doing (the paradox of the active user). Carousels before use teach little and delay value.
- Teach by doing: contextual tips near the relevant control, at the moment it becomes relevant, dismissible, shown once.
- If an introduction exists, it is short, skippable on every screen, shown after launch rather than blocking it, and findable later in Help. A skipped introduction never reappears on its own.
- No legal text in onboarding beyond a short terms and privacy line where sign-up happens.
- Do not block first use on a large download; fetch in the background and say so.
- Sample or demo content is a strong option when the product is empty until the user adds things.

## 3. Setup questions

- Ask only if the answer changes the experience immediately and visibly ("Which language do you want to learn?" changes the first lesson).
- Each question skippable with a sensible default.
- Show progress if there are several, and keep them to the minimum.
- Never ask for data "for later" during setup; ask when it is used, and say why.

## 4. Account creation and sign-in

- Defer account creation until the user has something worth keeping, where the product allows.
- Prefer passkeys, platform sign-in and biometrics; support password managers (correct `autocomplete` values) and paste.
- No cognitive tests (puzzles, memorising) without an alternative.
- Explain why a sensitive field is needed when asking for it ("We use your phone number to send login codes, nothing else").
- Keep sign-in and sign-up on the same screen where possible: enter phone or email, then the system works out which path applies.
- Shared phones: quick account switching and an obvious indicator of who is signed in (see `trust-india.md`).

## 5. OTP login

Field recipe [V web.dev]:
- `type="text"`, `inputmode="numeric"`, `autocomplete="one-time-code"`. **Never `type="number"`**: it adds steppers and can drop leading zeros.
- Optional `pattern` for the expected length, and `required`.
- **Floor:** paste and system autofill always work. If the design shows separate boxes per digit, it must still accept a pasted or autofilled full code and allow editing; one real input styled as boxes is the safer build.
- Wrap it in a real form with an action, so manual entry and submission always work even when automatic reading fails.
- Web: the WebOTP API can read the code from an SMS whose last line is `@your-domain #123456` (domain must match the site; message at most 140 characters). Android apps can use the SMS Retriever or User Consent APIs.
- Reflex: show the number the code was sent to, with an "Edit number" link.
- Reflex: resend available after a visible countdown of about 30 s; offer another channel (voice call or a messaging app the user already uses) after a failed resend.
- Errors say what to do: "That code didn't match. Check the latest SMS or request a new code." Not "Invalid OTP".
- Auto-submit when the full code arrives is fine, as long as the user can still see and correct what was entered.

## 6. Activation checklists

- Optional and dismissible; never a blocking tour.
- 3–5 tasks, each tied to reaching the value moment.
- Credit a step only if the user really did it. Showing progress already started increases completion [V: endowed-progress study, 34% vs 19%], which is exactly why a fake head start is deceptive.
- Remove the checklist when complete; celebrate modestly.

## 7. Empty first-run states

- Every empty screen says what will appear here, why it is empty now, and the one action that fills it.
- Illustration only if it carries meaning; the action matters more.
- Offer a second path when useful (import, sample content, a short example).

## 8. Peaks and endings

- People judge an experience largely by its most intense moment and its end (peak-end).
- Invest in the first-success moment: make it clear, specific and a little celebratory, proportionate to the achievement.
- Fix negative peaks first: lost progress, failed payment, a confusing error. They dominate memory.
- End flows with a confirmation, a summary and the next step.

## 9. Ratings, upsells and other asks

- Ask for a rating only after the user has had real success, never during a task or right after an error, and not repeatedly.
- Upsells appear when a limit is actually reached or a premium feature is actually tried, with a clear way back.
- Never interrupt the first session with a paywall before the user has seen any value, unless the product is paid-only and says so before install.

## 10. States to specify

| Flow | States |
|---|---|
| First run | Fresh install, returning after skip, returning mid-setup, offline at first launch |
| Sign-in | Entering, code sent, code autofilled, wrong code, expired code, resend available, too many attempts, number changed |
| Setup | Answered, skipped, partially done |
| Checklist | Not started, in progress, complete, dismissed |
| Empty screens | First use, cleared, no results, offline |
