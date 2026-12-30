# Forms

Last reviewed: 2026-12

Read before designing any form, input, validation, OTP field or multi-step flow.

## Contents
1. Layout
2. What to ask
3. Input mechanics
4. Validation and errors
5. Required and optional
6. Submitting
7. Multi-step flows
8. One-time codes
9. Choosing controls

## 1. Layout
Reflex:
- **Single column.** Multi-column forms get skipped and misread.
- **Labels above fields**, always visible. **Never a placeholder as the label** (it disappears on typing and usually fails contrast).
- Field width hints at the expected input (postcode short, address long).
- Rhythm: 24 between groups, 8 label to input, 4 input to help text. Group related fields under a short heading.
- Help text sits under the label or field, before the user types, not in a tooltip.
- Label and control share one hit target (clicking a label focuses its field or toggles its checkbox).

## 2. What to ask
- Ask only what is needed now. Hide rare optional fields behind a link ("Add a reference number").
- **Never ask for the same information twice in one process** (Floor, FL16; WCAG 3.3.7): prefill or offer "Same as billing".
- The system carries what it can infer: location, last-used values, lookups from a code.
- Explain why a sensitive field is needed ("We text the code to this number. We do not share it.").
- Before a commitment, say what will happen and where data goes; a short terms or privacy line near sign-up and payment.

## 3. Input mechanics
- Correct `type`, `inputmode` and `autocomplete` on every input (WCAG 1.3.5). Examples: `type="email" autocomplete="email"`; phone `type="tel" autocomplete="tel"`; postcode `inputmode="numeric" autocomplete="postal-code"`.
- **Never block paste**, including passwords and codes (FL17).
- Accept many formats and normalise (spaces in card numbers, dashes in phone numbers, +91 or 0 prefixes). Be liberal in what you accept.
- Inputs on mobile web at least 16 px so iOS does not zoom (FL3).
- Enter submits a single-line form; Cmd/Ctrl+Enter submits from a textarea.
- Text inputs use `min-height`, never a fixed height, so tall scripts and larger text fit (FL4).
- Do not use range sliders for precise values. Offer "I don't know" when that is a valid answer.

## 4. Validation and errors
- **Validate when the user leaves a field (on blur), not on every keystroke.** Exception: fields with strict rules the user is composing (password strength, username availability), with a short delay. [V for direction; the study is small, so cite no percentages]
- Messages are persistent and adjacent to the field: icon plus text, linked with `aria-describedby`.
- **Never clear the user's input on error** (FL16).
- **On submit with errors**: an error summary at the top listing each problem as a link to its field, and focus moved to the summary or the first error (FL16).
- Error copy (GOV.UK rules): reuse the label's words. For a missing value give an instruction ("Enter your first name"); for an invalid value describe the rule ("Name must be 35 characters or fewer"). More in `microcopy.md`.
- Prevent rather than catch: constrain inputs, show formats before typing, disable impossible dates in pickers.

## 5. Required and optional
Resolved conflict: marking only optional fields can cause people to miss required ones in long forms [V Baymard], while short public forms read better with only "(optional)" marked [S GOV.UK].
- **Short forms where nearly everything is required**: mark only the optional fields with "(optional)". No asterisks.
- **Long or mixed forms (enterprise, records)**: mark both, using the word "Required" rather than a lone asterisk.

## 6. Submitting
- **Do not disable the submit button in advance.** Let users press it and show what is missing.
- While submitting: disable to prevent double submission, keep the label, add a busy indicator ("Sending…"), and send an idempotency key so a retry cannot duplicate the action.
- The button names the outcome: "Send invoice", "Submit report", never "Submit" or "OK".
- After success: confirm in place or on a confirmation screen with the next step.
- Legal, financial or data-changing submissions are reversible, checked, or confirmed on a review step (FL24).

## 7. Multi-step flows
- One topic per step ("one thing per page" for public services).
- A visible step indicator with names, not just numbers, when there are more than three steps.
- Completed steps collapse to editable summaries.
- End with a review step ("Check your answers") before the commit.
- Long flows autosave drafts and can be resumed ("Continue where you left off").
- Warn before leaving with unsaved changes; better, save them as a draft so there is nothing to warn about.
- Use "Continue" rather than "Next" for public-facing step buttons (GOV.UK).

## 8. One-time codes
[V web.dev] The field is:
```html
<input type="text" inputmode="numeric" autocomplete="one-time-code" pattern="\d{6}" maxlength="6">
```
- **Not `type="number"`** (it drops leading zeros, shows spinners and blocks some autofill).
- A single field, not one box per digit (split boxes break paste and autofill; if a design requires them, they must still accept a pasted full code).
- Paste allowed; autofill from SMS works (the SMS ends with a line like `@example.com #123456` for the WebOTP API; on Android native, use the SMS Retriever or User Consent API).
- Wrap in a real `<form>` so autofill and Enter work.
- Resend available after about 30 s with a visible countdown; an "Edit number" link; a fallback channel (voice call or a messaging app) where the market expects it.
- Phone-plus-OTP and payment details are covered in depth by the consumer skill if installed.

## 9. Choosing controls
| Situation | Control |
|---|---|
| One optional yes/no | Checkbox, not a radio pair or dropdown |
| 2–5 exclusive options | Radio buttons, all visible |
| Many exclusive options | Select or searchable list |
| A setting that applies immediately | Toggle switch |
| Several non-exclusive options | Checkboxes |
| A date the user knows (birth date) | Three text fields or typed input, not a calendar |
| A date near today | Date picker |
| A quantity | Number stepper with +/− plus typed input |
