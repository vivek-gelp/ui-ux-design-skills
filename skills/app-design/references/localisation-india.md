# Localisation, Indian languages and budget devices

Last reviewed: 2026-12

Read before supporting any Indian language, any non-Latin script, Latin with diacritics (for example transliteration), or a user base on budget Android phones and patchy networks. Evidence here is directionally consistent but numerically thin: a government design system, one small Microsoft Research study, web.dev, practitioner posts. Numbers tagged [U] are starting points to test, not gates.

## Contents
1. Language strategy
2. Copy
3. Script and typography
4. Fonts and glyph coverage
5. Numbers, dates, currency
6. Budget devices and networks
7. Identity, channels, shared phones
8. Voice and low literacy
9. Accessibility and law pointers
10. Testing

## 1. Language strategy
- **One language done well before more.** Pick by user base and team fluency, not by size alone.
- **One owner per language** reviews all product, support and marketing copy before release.
- Build so that adding a language needs no feature rework: externalised strings, no text in images, layouts that grow.
- Choose the language from device or browser settings, not IP location. Allow switching from anywhere, with each language named in its own script ("हिन्दी", "தமிழ்", "English").

## 2. Copy
- **No purist translation.** Keep common English loanwords users actually say (OTP, recharge, shop, app). Code-mixed copy is often clearer than formal vocabulary.
- **Native language first on zero-tolerance screens**: payment, errors, refunds, support. People who browse in English often want their own language when something goes wrong.
- Lean on icons, images, audio and video alongside text for transactions, with fixed colour meanings.
- Short text; simple sentences. Localise only after the core experience works.
- Add translator notes per string (purpose, length limit, placeholders), as in `microcopy.md`.

## 3. Script and typography
Mechanical rules (safe to enforce):
- **`min-height`, never fixed height** on buttons, chips, inputs, table rows and tabs. Fixed heights, `overflow: hidden` and tight line height clip the marks above and below the line in Indic scripts (FL4).
- **No emphasis by capitals or letter-spacing.** Indic scripts have no case; tracking breaks conjuncts. Emphasise with weight.
- **Test every string in every script** at the largest text size, on the target device.
- Body at least 16 px; nothing below 12 px (FL3). Use rem.

Sizing rules [U: practitioner rules without a single source]:
- Devanagari body line height about **1.8** (Latin 1.5).
- Budget **30–40% more width** than English for Tamil and Malayalam labels; design labels to wrap to two lines rather than truncate.
- Tamil and Malayalam words are long: avoid fixed-width tabs and segmented controls that cannot grow.

## 4. Fonts and glyph coverage
- **Verify glyph coverage of every brand font for every target script before committing.** A display font without Tamil or Devanagari falls back glyph by glyph to a system font and breaks the look mid-word. If the directions skill is installed, its `glyph_coverage.py` checks a font file against a script; otherwise inspect the font's character map.
- Noto Sans (and its per-script families, such as Noto Sans Devanagari and Noto Sans Tamil) is the government design system's choice and the safe fallback. Name the fallback for each script explicitly in the font stack, in DESIGN.md, with its own line height if needed.
- Getting the files: install from npm with Fontsource by default (`npm install @fontsource/noto-sans-tamil`, `@fontsource/noto-sans-devanagari`, and so on); Google Fonts is often blocked in sandboxes and on some networks. Self-host the woff2 files rather than linking a font API.
- Coverage of characters is not the same as correct shaping: conjuncts and vowel signs need the font's shaping tables. Render real words and look.
- Transliterated text (for example Sanskrit in Latin script) needs the combining and precomposed diacritics (ā, ī, ū, ṛ, ṅ, ñ, ṭ, ḍ, ṇ, ś, ṣ, ḥ, ṃ); many display fonts lack them.

## 5. Numbers, dates, currency
- Locale-aware formatting through `Intl` (Reflex). Indian grouping: `new Intl.NumberFormat('en-IN', {style: 'currency', currency: 'INR'})` → ₹1,23,456.00; lakh and crore where users expect them.
- **Western numerals** unless research with the users says otherwise.
- Dates in the user's locale; avoid ambiguous numeric dates (03/04) in records: use "3 Apr 2026".

## 6. Budget devices and networks
Low-end Android and patchy networks are the baseline, not an edge case:
- Small app size; assume little RAM; minimal background work; support older OS versions.
- Compressed images; a data-saver setting; "download on Wi-Fi only"; show data cost before heavy downloads.
- Queue requests and sync in the background; core functions work offline (FL21 for field use).
- Every record shows its sync state; never tell users to "check your internet"; say what will happen ("Photo saved. It will upload when you're back online.").
- Test on a real budget device with throttled network; an emulator on a fast laptop hides the problems.

## 7. Identity, channels, shared phones
- **Phone number plus OTP** is the default identity. OTP field recipe: `forms.md` §8.
- **WhatsApp is the default channel** for many users: make sharing receipts, catalogues and status easy; offer opt-in WhatsApp support and notifications.
- **Shared phones and helpers** [V small study, N = 30, treat as qualitative]: most novice users in one study shared phones, and most relied on family or friends to get started. Support quick account switching or profiles, assisted setup, and flows simple enough to explain aloud. Rethink privacy on shared devices (what shows on lock screens and notifications).
- Trust for new internet users: visible phone or WhatsApp support, short forms, verification badges, a legal line near sign-up, cash on delivery where it applies. Payment specifics belong to the consumer skill if installed.

## 8. Voice and low literacy
- Voice input is preferred by many but fails on slow networks: pair it with typed input, autocomplete and validation.
- Spoken guidance in the local language helps first-time users.
- Low-literacy pattern: one large microphone button (about 80 px), a live waveform while recording, a play-audio button on every text block, plain colloquial speech, colours with fixed meanings, consent in two taps.
- Audio-first learning products have little established UX guidance; treat designs as hypotheses and test with users.

## 9. Accessibility and law pointers
Pointers only, not legal advice; verify current status before relying on any of them.
- Target WCAG 2.2 AA; it satisfies the web requirements of GIGW 3.0 and IS 17802 for government ICT under the RPwD Act 2016.
- Draft RPwD amendment rules (2026) would extend duties to private establishments [U: draft, secondary sources].
- Financial-sector regulators have issued accessibility directions for regulated entities [U: verify the current circulars].
- Practical floor: WCAG 2.2 AA, an accessibility statement with a grievance contact, Indic text at comfortable sizes, and TalkBack tested in each supported regional language.

## 10. Testing
Mark each as measured or "needs a human":
- Every screen in every script at the largest OS text size: no clipping, no truncation of decision-critical text.
- Fallback rendering: no mixed-font words.
- Budget device, throttled network, offline then online again.
- Screen reader in each language.
- A native speaker read-through of every string.
