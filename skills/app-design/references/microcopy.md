# Microcopy

Last reviewed: 2026-12

Read before writing any button label, error, empty state, confirmation, notification, helper text or setting name.

## Contents
1. Voice
2. Buttons and actions
3. Errors
4. Empty, loading and success copy
5. Confirmations
6. Helper and legal text
7. Mechanics: case, punctuation, numbers
8. Honesty
9. Localisation notes in the output

## 1. Voice
- Define the voice once in DESIGN.md: 3–4 principles, then what they mean for vocabulary, length, punctuation and capitalisation. Apply it everywhere.
- Personality only where the moment allows (a first success); never in errors, money or loss.
- Use the users' words, checked against their own language and the incumbent tool. No internal jargon.
- **Omit needless words.** Cut happy talk, intro text that repeats the heading, and instructions nobody reads.

## 2. Buttons and actions
Reflex:
- A verb that names the action and outcome: "Send invoice", "Approve 3 requests", "Save draft". Never "Submit", "OK", "Yes", "Let's go".
- **Keep the same verb through the flow**: "Publish" → "Publishing…" → "Published". Do not switch to "Post" halfway.
- Items that open a further step end with an ellipsis: "Rename…", "Export…".
- Destructive buttons name what is destroyed: "Delete 12 photos".
- Link text says where it goes; never "Click here".

## 3. Errors
Floor (FL15): what happened, why if known, how to fix, in place.

Field errors (GOV.UK pattern):
| Situation | Pattern | Example |
|---|---|---|
| Missing | Instruction using the label's words | "Enter your phone number" |
| Wrong format | Describe the format | "Enter a phone number with 10 digits, like 98765 43210" |
| Out of range | State the limit | "Amount must be ₹50,000 or less" |
| Conflict | Say what conflicts and what to do | "This invoice number is already used by INV-2041. Use a different number." |

System errors: "We couldn't upload 2 photos because the connection dropped. They're saved on this phone and will upload when you're back online." plus Retry.

Banned in errors: "please", "sorry", "oops", "valid/invalid", "forbidden", "illegal", "This field is required", "An error occurred", "Something went wrong", a bare error code. Codes go in secondary text for support ("Reference: E-4021").

No blame ("You entered…"), no humour when something is lost.

## 4. Empty, loading and success copy
- Empty: what will appear + why it is empty + one action. "No invoices yet. Invoices you create or import appear here. Create invoice."
- No results: echo the query. "No results for 'pump 14'. Check the spelling or clear filters."
- Loading: name the real step with counts ("Uploading 3 of 8 photos"), not "Loading…" for long waits. Never invented steps (FL20).
- Success: past tense of the same verb plus the next step. "Report submitted. The site manager will review it today. View report."

## 5. Confirmations
- Title is a question naming the action and object: "Delete this inspection?"
- Body states the consequence: "Photos and notes will be removed. This can't be undone."
- Buttons are verbs: "Delete inspection" / "Keep inspection". Never OK / Cancel; never "Yes" / "No".
- Decline copy is neutral (FL19). Never confirmshaming ("No, I don't like saving money").
- Loss framing only for honest consequences ("You'll lose unsaved edits").

## 6. Helper and legal text
- Before a commitment, say what will happen and where data goes.
- Explain why a sensitive field is needed, in one line.
- A short terms and privacy line near sign-up and payment, linked; not a wall of text.
- Labels are a last resort: prefer self-explaining values ("12 left in stock").

## 7. Mechanics: case, punctuation, numbers
- **Sentence case** in product UI on web, Android and enterprise tools (Reflex). Native iOS section headers use Title Case from iOS 26; follow the platform when building natively. Pick one per product and stay consistent.
- Real ellipsis (…), curly quotes (" " ' '), en dash for ranges (10–20).
- Non-breaking space between a number and its unit (10 kg, 5 min).
- Numerals for counts ("3 items"), not words.
- Currency: 0 or 2 decimals, never mixed in one view. Locale grouping through `Intl.NumberFormat` (Indian grouping: ₹1,23,456.00 with `en-IN`).
- Dates and times through `Intl.DateTimeFormat` in the user's locale; relative times ("2 min ago") for freshness, absolute times for records.
- Never truncate text a user needs for a decision; any truncation has a way to see the full text.
- Mark brand names and code with `translate="no"` so browser translation leaves them alone.

## 8. Honesty
Floor (FL18): no invented facts in anything shipped or shown as real: no fake metrics, testimonials, review counts, addresses or customer logos. Sample data in mock-ups is realistic and labelled as sample. Charts and dashboards use action titles that state the finding ("Generation fell 12% after the inverter fault"), with direct labels rather than legends.

## 9. Localisation notes in the output
When writing copy that will be translated, add a short note per string where it helps a translator: the string's purpose, character limit, placeholders and what they hold, and any term that must stay in English (OTP, app names). Budget extra width for longer languages (see `localisation-india.md`).
