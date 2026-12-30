# Trust, India and emerging markets

Last reviewed: 2026-12. Regulatory items are pointers to verify, not legal advice.

Contents
1. Evidence quality
2. Identity and channels
3. Language and vernacular
4. Indic type in consumer screens
5. Low-end devices and costly data
6. Shared phones and intermediaries
7. Voice and low-literacy patterns
8. Trust signals for new internet users
9. Regulation pointers
10. What needs a human

Sources of ideas: Lightspeed India essay on multilingual products, UX4G (Government of India design system), Microsoft Research study of novice smartphone users (N = 30), web.dev OTP article [V], Paytm confirm-name guidance [V], Meesho and voice-first case write-ups, India CCPA dark-pattern guidelines [V list].

---

## 1. Evidence quality

Directionally consistent, numerically thin: one VC essay, one government design system, one small qualitative study, vendor and case-study posts. Treat the rules below as strong defaults to test with real users, not as measured findings. Tamil-specific and other non-Hindi guidance is especially sparse; flag gaps instead of inventing rules.

## 2. Identity and channels

- Phone number plus OTP is the common default identity. Follow the OTP recipe in `onboarding-activation.md` (paste and autofill always work).
- Messaging apps (WhatsApp in particular) are where many users already live: make it easy to share receipts, catalogues and status cards there, and offer opt-in support and notifications through it.
- Offer a messaging-app or voice-call fallback when SMS OTP fails.
- Show a visible phone or chat support route; for new internet users, a reachable human is a trust signal.

## 3. Language and vernacular

- Launch one language well before adding more. One owner per language reviews all copy (product, notifications, support).
- Build so that adding a language needs no feature rework: no text in images, no fixed-width labels, `Intl` for numbers and dates.
- Avoid purist translation. Common English loanwords (OTP, recharge, shop, order) are often clearer than formal native terms; code-mixed copy is often what users actually read.
- Native language first on zero-tolerance screens: payment, errors, refunds, support.
- Choose the default language from device settings, not location. Allow switching anywhere; name each language in its own script (हिन्दी, தமிழ், English).
- Lean on icons, images, audio and video alongside text for transactions.
- Western numerals unless research with the audience says otherwise; lakh and crore grouping where expected.

## 4. Indic type in consumer screens

- Verify every brand font covers every target script before committing; a font without the script falls back glyph by glyph and breaks the look. Noto Sans families are the safe fallback (UX4G uses Noto Sans).
- **Floor (mechanical):** text containers use `min-height`, never fixed height, so marks above and below the line are not clipped; no `overflow: hidden` on single-line labels that may wrap.
- No emphasis by capitals or letter-spacing (Indic scripts have no case); use weight.
- Line height around 1.8 for Devanagari body text, and 30–40% extra width budget for Tamil and Malayalam labels, are practitioner rules without a single source **[U]**: start there and verify by rendering every string.
- Test every string in every script at the largest system text size.

## 5. Low-end devices and costly data

- Baseline: budget Android phone, little RAM and storage, older OS versions, patchy network.
- Small install size; compressed images; lazy loading; minimal background work.
- Queue actions offline and sync later where the product allows; say clearly what is saved on the phone.
- Data-saver option; show data cost before large downloads; Wi-Fi-only option for media.
- Never tell users to just "check your internet"; say what happens next.
- Test on real budget devices.

## 6. Shared phones and intermediaries

A small Microsoft Research study of novice users (N = 30) found most shared phones and most relied on family or friends to get started **[qualitative; small sample]**. Design implications:
- Quick account or profile switching; an obvious indicator of who is signed in.
- Private data hidden behind a re-check (PIN, biometric) on shared devices, especially payments and messages.
- Flows easy to explain aloud: few steps, stable labels, landmarks a helper can describe ("tap the green Pay button at the bottom").
- Assisted setup: a helper can set up on the user's behalf, then hand over.

## 7. Voice and low-literacy patterns

- Voice input is often preferred but fails on slow networks; pair it with autocomplete and typed fallback, and confirm what was heard.
- Spoken guidance in the local language for key steps.
- Low-literacy pattern: one large microphone button, a visible listening state, a play-audio control on every text block, plain colloquial speech, fixed colour meanings that never change, consent in two taps.

## 8. Trust signals for new internet users

- Cash on delivery shown prominently where offered.
- Short forms; explain why each sensitive field is needed.
- Visible support by phone or chat.
- Verified seller or payee badges, backed by real verification.
- A short legal and privacy line near sign-up and payment.
- Social proof only if real (reviews from actual buyers, friends' activity with their consent). No invented counts or testimonials (**Floor**).
- Clear refund and return terms before purchase.
- UPI: verified payee name before PIN (see `payments-checkout.md`).

## 9. Regulation pointers

Verify current status before relying on any of these:
- **Dark patterns:** the Guidelines for Prevention and Regulation of Dark Patterns, 2023 (Central Consumer Protection Authority, notified 30 Nov 2023) list 13 specified patterns and apply to platforms, advertisers and sellers offering goods or services in India [V list via a law-firm summary]. See `deceptive-patterns.md` for the list.
- **Accessibility:** the RPwD Act 2016 with GIGW 3.0 and IS 17802 applies to government ICT. A draft amendment to the RPwD Rules (2026) would extend binding duties to private and foreign establishments **[U: draft, secondary sources]**. SEBI-regulated entities faced an accessibility audit deadline in 2026 **[U: check the circular]**. Practical target: WCAG 2.2 AA, an accessibility statement with a grievance contact, Indic text that survives large sizes, TalkBack tested in regional languages.
- **Payments:** RBI authentication directions and NPCI UPI guidelines govern payment flows **[U: check current texts]**.

## 10. What needs a human

- Copy review by a native speaker of each language (the language owner).
- Testing with real target users, including first-time smartphone users and helpers.
- Rendering on real budget devices at large text sizes in every script.
- Behaviour on real slow and interrupted networks.
