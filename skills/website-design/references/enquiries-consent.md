# Enquiries and consent

Last reviewed: 2026-12. Describes how a service, project or giving site turns visitors into enquiries honestly, and how it handles analytics, cookie consent and privacy notices, with India's DPDP Act and the EU's rules as pointers.

Read when adding a contact page, enquiry form, call or WhatsApp button, map, analytics, a cookie banner or a privacy notice, or before launching any site that collects personal data.

## Contents
1. Scope, hand-offs and legal caution
2. Where contact options go
3. Phone, WhatsApp and email links
4. Maps
5. The enquiry form
6. After submit: thank-you page and response promises
7. Spam protection without puzzles
8. Trust and proof
9. Analytics: the owner's choice
10. Cookie and tracker consent
11. Privacy notice
12. India: DPDP Act and Rules
13. EU visitors: GDPR and ePrivacy
14. Keeping and deleting enquiries
15. Checks

Tags: [V] verified against a primary source in the research digest; [S] standard practice or synthesis; [U] unverified, single-source or secondary legal commentary, advisory only. Tiers: **Floor**, **Reflex**, **Finish**. Site Floor numbers live only in `site-floor.md`.

## 1. Scope, hand-offs and legal caution

| Topic | Owner |
|---|---|
| Form behaviour: labels, input types, validation timing, error messages, button labels, success wording | app-design `forms.md`, `microcopy.md` |
| Sign-up, checkout, payments, donations taken online, UPI, receipts | consumer-app-ux |
| Deceptive-pattern blocklist and fairness tests | consumer-app-ux `deceptive-patterns.md` (FL19) |
| Contrast, focus, keyboard access to banners and forms | design-review (FL1, FL7) |
| Persuasive landing-page structure and copy | design-directions |
| Embed weight, facades, third-party script budget | `performance.md` |

- This file is not legal advice. Law items are pointers to verify at the time of launch. **Floor (SF18).** Have the privacy notice, consent wording and any claim about legal compliance checked by someone qualified before a site that collects personal data goes live [S].
- **Owner decision.** The owner chooses the analytics tool and the consent provider. Present the options in sections 9 and 10 with their trade-offs; do not pick silently [S].

## 2. Where contact options go

- **Reflex.** A "Contact" link sits in the main or utility navigation and in the footer of every page, labelled "Contact", not buried under About [V].
- **Floor (SF9).** A form is never the only way to reach the business: show at least a phone number and an email address beside it [V]. Chat or WhatsApp is never the only route either [V].
- **Reflex.** Phone, email, WhatsApp and address appear in the same position and order on every page where they repeat (WCAG 3.2.6) [V]. See `content-accessibility.md` section 12.
- **Reflex.** On phones, keep the one or two most-used routes (Call, WhatsApp, or Enquire) visible outside the menu [S].
- **Reflex.** The contact page answers "how do I reach a person, and how fast?": main number first, then labelled department numbers; email; full postal address with state and PIN, linked to a map; hours with time zone (IST); expected reply time [V].
- **Reflex.** International offices use numbers with country codes [V]. If the audience is multilingual, the contact details and hours are given in those languages too [V].
- **Reflex.** If a chat widget is offered, say whether a person or a bot answers [V].
- **Reflex.** List social channels only if someone answers them [V].
- **Reflex.** Footer carries the legal entity name, registered address and registration numbers where relevant (CIN or LLPIN, GSTIN; 12A/80G for charities) [S; Indian specifics U].

## 3. Phone, WhatsApp and email links

| Link | Format | Tag |
|---|---|---|
| Phone | `tel:+91-44-XXXX-XXXX`: `+` and country code; hyphens, dots or brackets allowed as separators; no spaces | [V, RFC 3966] |
| WhatsApp chat | `https://wa.me/919XXXXXXXXX`: full international number, digits only; no `+`, spaces, dashes, brackets or leading zeros | [V, WhatsApp help] |
| WhatsApp with message | `https://wa.me/919XXXXXXXXX?text=…` with the message URL-encoded | [V] |
| Email | `mailto:enquiries@example.in` | [S] |

- **Floor (SF9).** Every `tel:` and `wa.me` link is in the formats above. A malformed link fails silently on the visitor's phone [V for the formats]. Check: `seo_check.py` (link formats).
- **Floor (SF9).** The same number is used in every link and in the visible text across the site [S].
- **Reflex.** Visible text can use the local style ("044 XXXX XXXX"); the `href` carries the canonical international form [S].
- **Reflex.** A pre-filled WhatsApp message is optional. If used, keep it neutral, editable and naming the page ("Hi, I'm asking about rooftop solar for a factory (from your website)") [S]. Never pre-fill anything that commits the visitor to a purchase, booking or consent [S].
- **Reflex.** `https://wa.me/?text=…` without a number opens a contact picker; use it only for "share this page", never as a contact button [V for the behaviour].
- **Reflex.** WhatsApp as the leading call to action suits India-facing service pages, but keep phone, email and form beside it for people who do not use WhatsApp [S; multi-channel principle V].
- **Reflex.** The button label says what happens ("Chat on WhatsApp", "Call 044 XXXX XXXX"); wording rules belong to app-design [S].
- **Reflex.** Publish a role address (enquiries@, info@) rather than a person's own address, so it survives staff changes [S].

## 4. Maps

- **Reflex.** For a contact or location page, prefer a static map image (or none) plus a text address and a "Open in Google Maps" or similar link, over a live embedded map [S]. A live map iframe is a heavy third-party embed that loads on every visit (see `performance.md` for third-party budgets).
- **Reflex.** If an interactive map is needed, load it only when the visitor clicks, behind a facade that shows the static image [S; facade pattern V in `performance.md`].
- **Reflex.** A map provider's embed may read or store data on the visitor's device; under the EU's rules that can need consent (section 10) [V for the scope of the rule; whether a given embed needs consent U]. Click-to-load avoids loading it before a choice [S].
- **Reflex.** The address is also plain, copyable text; a map is never the only place it appears [S]. The map image's alt says what it shows (section 2 of `content-accessibility.md`).
- **Finish.** Add directions in words: landmark, parking, nearest bus or metro stop, step-free access [S].

## 5. The enquiry form

- **Reflex.** Three to five fields, asking only what is needed to reply; mark which are required [V].
- **Reflex.** Typical service-site fields: name; phone or email, letting the visitor choose; organisation (optional); what they need (a short select such as rooftop / ground-mount / O&M / finance / other); message; optional city or state [S].
- **Reflex.** Details that only matter for a quote (monthly bill, sanctioned load, roof area) come later, in a call or an optional second step the visitor chooses [S]. Every field you will not use now costs effort and trust [V for checkout forms; applying it to lead forms S].
- **Reflex.** Say why you ask for anything not obvious ("Phone: so the site engineer can call you") [V].
- **Reflex.** No account or sign-up to make contact [V].
- **Reflex.** Do not gate case studies, FAQs, specifications or prices behind a form; gate only genuinely high-value items, and show plenty of open content first [V].
- **Reflex.** An estimate calculator shows its result before asking for contact details, labels it "estimate, not a quote", shows the assumptions and the date of tariff or subsidy data, and gives a range rather than one precise figure [S]. Gating the result is bait (FL19).
- **Reflex.** Indian phone input accepts spaces, `+91` and a leading 0 and is normalised on the server [S]. Input types, autocomplete and validation: app-design `forms.md`.
- **Floor (FL19).** Any marketing opt-in (newsletter, WhatsApp updates) is a separate, unticked choice, never bundled with sending the enquiry [V for EU consent; S elsewhere]. FL19.
- **Floor (SF18).** A short notice sits next to the submit button: what the data is used for, and a link to the full privacy notice (section 11) [S; DPDP basis in section 12].
- **Reflex.** Prevent double submission on the server; client-side prevention is only an extra [V].

**Where a static site's form goes** (owner decision; present the options, never pick silently) [S]:
- A serverless function on the same host (Cloudflare Pages Functions or a Worker) that validates, checks the spam field and emails or stores the enquiry: no extra company sees the data; needs someone to maintain it.
- A hosted form service (for example Formspree, Basin, Web3Forms or Netlify Forms on Netlify): quickest to set up; the service becomes a data processor, so the privacy notice names it and says where data is stored.
- A Google Form or similar embed: free, but it looks foreign, may set cookies (consent, section 10) and sends data to that company.
- `mailto:` links only: no processor at all, but no confirmation page and many phones have no mail app set up; never the only route (SF9).
Whatever is chosen: the form's `action` must point at a working endpoint before launch (a test message arrives, `launch.md`), the endpoint's processor is named in the privacy notice (section 11), and mail sent from the site's domain needs SPF, DKIM and DMARC records so it is not marked as spam [V for the records; owner sets them in DNS].

## 6. After submit: thank-you page and response promises

- **Reflex.** Send the visitor to a confirmation page (its own URL) that says: the enquiry was received, what happens next and by when, a reference number if one exists, other ways to reach you, and a useful next link (projects, FAQs) [V, GOV.UK confirmation pattern]. Wording belongs to app-design.
- **Floor (FL18).** Promise only a response time you actually meet, with hours and time zone ("We reply within one working day, Mon–Sat, 9:30–18:30 IST") [V]. Use the same promise on the contact and confirmation pages. If no one has agreed a time, promise none (FL18).
- **Reflex.** Email a copy of the enquiry only when the visitor gave an email address; never sign them up to anything by doing so [S].
- **Reflex.** Keep links and buttons out of a coloured success panel unless their contrast has been checked [V].
- **Reflex.** Test the whole route before launch: the form reaches a monitored inbox or CRM, the auto-reply arrives, the confirmation page loads [S]. See `launch.md`.

## 7. Spam protection without puzzles

- **Reflex.** Avoid image or audio CAPTCHAs. W3C's note on CAPTCHA concludes they are largely inaccessible and increasingly easy for bots to beat, with no single ideal fix [V, W3C Group Draft Note, Dec 2021]. Accessible authentication is FL17.
- **Reflex.** Start with methods the visitor never sees: a hidden honeypot field, server-side filtering of submissions, rate limits per address, and a minimum time between page load and submit [V for honeypots, heuristics and spam filtering as listed alternatives; specific mix S].
- **Reflex.** If spam continues, add a non-interactive challenge service; check its own privacy terms, because some send device data to a third party and may need disclosure or consent (sections 10–11) [S].
- **Floor (FL7, FL17).** Whatever is used, a person using a screen reader or keyboard can still send the form; check with design-review (FL7, FL17) [S].

## 8. Trust and proof

- **Floor (FL18).** Only real projects, real numbers, real people and real reviews (FL18). No placeholder testimonials, stock "team" photos or rounded-up totals [S].
- **Floor (FL19).** No fake urgency or scarcity: no countdowns or "only 3 slots left" without a real limit (FL19) [S].
- **Reflex.** Each project page gives client type (name only with permission), district and state, capacity, scope, year, the problem, what was done, a measured outcome with its period and source, and photos of the real site [S]. Show the process and the people, not only finished results [V].
- **Reflex.** Show work from several sectors so more buyers see themselves in it [V].
- **Reflex.** Testimonials carry name, job title and organisation [V]. Ones that start with a doubt and then resolve it read as more credible [V].
- **Reflex.** Link out to independent presence (reviews, press, registries, LinkedIn); visitors trust outside sources more than claims on the site [V].
- **Reflex.** Client logos only with written permission; record the date and remove the logo when permission lapses [S].
- **Reflex.** Certifications: current ones only, with issuer, number and validity date, linked to the issuer's verification page where one exists [S].
- **Reflex.** Give a price level or typical-project ranges with what changes them; B2B buyers want pricing most, and hiding it sends them away [V]. Have published prices and returns checked before publishing [V].
- **Reflex.** Pages with figures that change (tariffs, subsidies, scheme amounts) show a "last reviewed" date and link to the official source; check current amounts before publishing [S; amounts U].

## 9. Analytics: the owner's choice

Collect only what someone will look at and act on [S]. Present these options:

| Option | What it gives | Consent position | Tag |
|---|---|---|---|
| None, or server logs only | Rough traffic | Usually nothing on the device | [S] |
| Cookieless hosted tool (Plausible, Cloudflare Web Analytics) | Page views, referrers, custom events | Vendors say no cookies or local storage and no banner needed for their analytics | [U, vendor claims] |
| Self-hosted cookieless (Plausible CE, Umami, Matomo without cookies) | As above, data kept in-house | As above; hosting and upkeep fall on the owner | [S] |
| GA4 (with Google Ads if campaigns run) | Ad attribution, audiences, remarketing | Needs a consent banner where consent is required (section 10) | [S] |

- **Reflex.** Default proposal: start with a cookieless tool; add GA4 or ad pixels only when paid campaigns need attribution, and add a proper consent banner at the same time [S].
- "Cookieless" does not by itself mean "no consent needed" for EU visitors: the EU rule covers any reading or storing on the device, including local storage, pixels and some IP-based tracking [V for scope; outcome for a given tool U]. Under DPDP it is unsettled whether analytics identifiers need consent [U].
- If GA4 is chosen: Google Consent Mode v2 has consent types `ad_storage`, `ad_user_data`, `ad_personalization`, `analytics_storage` and others; it supplies no banner [V]. Basic mode blocks Google tags until the visitor chooses; Advanced mode sends cookieless pings while consent is denied [V]. **Reflex.** Prefer Basic mode for EU traffic, since Advanced mode's denied-state pings are contested [S; legal view U].

Measuring enquiries:
- **Reflex.** Count outcomes: successful form submissions (fire on the confirmation page or server response, not the button click), `tel:` clicks, `wa.me` clicks, `mailto:` clicks, brochure downloads, media plays [S]. GA4's recommended lead event is `generate_lead` [V].
- **Reflex.** GA4's automatic form and outbound-click events are coarse and are not documented to capture `tel:` or `wa.me` clicks; add explicit events and test them [V].
- **Reflex.** A click shows intent, not contact; reconcile with WhatsApp and CRM counts monthly [S].
- **Reflex.** No UTM parameters on internal links; they overwrite the visit's real source [S]. Inspect; candidate check in `seo_check.py`.
- **Reflex.** Campaign links always carry `utm_source`, `utm_medium` and `utm_campaign` in one lowercase convention, because values are case-sensitive [V]. QR codes on print get their own source [S].

## 10. Cookie and tracker consent

When it is needed:
- EU visitors: anything not strictly needed for the service the visitor asked for (analytics, ads, many embeds) needs consent before it reads or stores anything on the device; this covers cookies, local storage, pixels, URL identifiers and fingerprinting [V, EDPB]. Strictly necessary items need no consent, but an "essential" label must be documented and justified [V]. Typical examples: a session for a form, the stored consent choice itself [S].
- India: the DPDP Act does not name cookies; whether analytics needs consent is not settled [U]. If no non-essential trackers run, a banner is usually unnecessary [S]; confirm with a qualified person.

Banner rules where consent is required:
- **Floor (SF15).** Nothing non-essential loads before the visitor chooses: no analytics, ad or social scripts, no live third-party embeds [V for the requirement]. Check with a headless browser and network capture (design-review `shoot.py` renders; reading the network log is inspect).
- **Floor (FL19).** "Reject all" is offered on the first layer as a button of the same size, weight and prominence as "Accept all" [V, EDPB taskforce: most authorities treat accept without reject on any layer as an infringement, and a weak or low-contrast reject link can mislead; equal first-layer buttons are S]. FL19 symmetry test; `deceptive_scan.py` measures it.
- **Floor (SF15).** No pre-ticked boxes for any optional purpose; a ticked box is not consent [V].
- **Floor (SF15).** Withdrawing is as easy as consenting: a "Cookie settings" link in the footer on every page reopens the choices [V].
- **Reflex.** First layer: "Accept all", "Reject all", "Settings"; settings list each purpose with its own toggle, off by default [S].
- **Reflex.** No consent wall: reading the content never depends on accepting [S].
- **Reflex.** The banner is reachable by keyboard, does not trap focus and does not cover focused elements (FL7) [S].
- **Reflex.** "Legitimate interest" is not a basis for placing cookies [V].
- The EDPB taskforce report (Jan 2023) is a common minimum agreed by EU authorities, not binding law [V]. Rules differ by country; verify for the countries targeted.

Choosing a consent tool (owner decides): a small self-built banner suits a site with one analytics tool and few embeds; a hosted consent management platform suits sites running several ad and analytics tags [S]. Whatever is chosen must meet the Floor rules above; many default templates do not, so check the rendered banner [S].

## 11. Privacy notice

- **Floor (SF18).** A site that collects personal data (any form, newsletter, chat, analytics that identifies visitors) has a privacy notice linked from the footer of every page and from next to every form [S].
- **Reflex.** Minimum content, in plain language [S]:
  - who you are and how to contact you, including a grievance contact;
  - what each form or tool collects, and why;
  - analytics and other third-party tools used, and what they collect;
  - who it is shared with (payment gateway, CRM, email or WhatsApp provider, hosting);
  - how long it is kept (section 14);
  - the visitor's rights, how to use them, and how to withdraw consent;
  - how to complain: the Data Protection Board of India for Indian users, the national authority for EU users;
  - date of last update.
- **Reflex.** Put a short summary at the top, and keep it dated [S].
- **Floor (FL18).** The notice states only what is true of the site as built; never paste a generic template naming tools you do not use or omitting ones you do (FL18) [S].
- **Floor (SF18).** Have it checked by someone qualified before launch (section 1) [S].

## 12. India: DPDP Act and Rules

Pointers only. Verify each before relying on it.

- The Digital Personal Data Protection Act was enacted in August 2023 [V].
- The DPDP Rules 2025 were notified in November 2025 with a phased start [V for the notification, PIB]. Reported dates: gazette 13 November 2025; consent-manager rule from 13 November 2026; notice, consent and most other duties from 13 May 2027 [U: from an unofficial reproduction of Rule 1 and legal commentary, not checked against the gazette; verify before relying on it]. A January 2026 consultation on shortening the window had not led to a change in late-2026 commentary [U].
- A notice must accompany or come before a request for consent and state the personal data and purpose, how to exercise rights, and how to complain to the Board [V, Act s.5(1)].
- The visitor must be able to read the notice in English or any language in the Eighth Schedule of the Constitution [V, Act s.5(3)]. Whether English alone is enough for a Tamil-speaking audience is open; offering the site's main Indian language is the safer course [U].
- Consent can be withdrawn at any time [V, PIB]. The Rules reportedly require withdrawal to be about as easy as giving consent, an itemised list of data and a specific purpose [U, secondary summary of Rule 3].
- Children's data needs verifiable parental consent [V, PIB]. Relevant for learning sites where minors may sign up [S].
- Breaches must be told to affected people promptly in plain language [V, PIB].

What this means on the site [S; legal detail U]:
- **Floor (SF18).** A link to the privacy notice beside every form that collects personal data [S]; `seo_check.py` measures it. **Reflex:** a short line there with the purpose [S].
- **Floor (FL19).** Marketing consent as a separate, unticked choice [S].
- **Reflex.** A visible "Privacy choices" or "Withdraw consent" route in the footer [S].
- **Reflex.** The notice in English and the site's main Indian language where the audience warrants [U].
- **Reflex.** A named grievance contact [S].

## 13. EU visitors: GDPR and ePrivacy

- GDPR can apply to a business outside the EU when it offers goods or services to people in the EU or monitors their behaviour there [V, GDPR Recitals 23–24]. A site merely being reachable from the EU, or having an EU contact address, is not enough; signs of targeting include an EU language or currency with the option to order, or mentioning EU customers [V, Recital 23].
- **Reflex.** Ask the owner whether the site targets EU visitors (an investor or fundraising site for European projects may). If yes, apply section 10 in full and have the notice reviewed for GDPR [S].
- The cookie rule (ePrivacy Art. 5(3)) covers device access whatever the data, and is separate from GDPR [V, EDPB guidelines]. National implementations differ [S].

## 14. Keeping and deleting enquiries

- **Reflex.** Decide and write down how long enquiries are kept: for example, delete or anonymise enquiries that did not become work after a set period, and keep client records as long as contracts and tax rules require [S]. Specific DPDP retention periods were not researched here [U]; take advice.
- **Reflex.** Store enquiries in one place (CRM or a protected sheet), not scattered across personal inboxes and phones; restrict who can see them [S].
- **Reflex.** Do not ask for sensitive data (health, finances, ID numbers) on a contact form at all; if a later step truly needs it, collect it through a protected channel, not plain email [S].
- **Reflex.** Follow-up by SMS or WhatsApp after an enquiry may fall under India's commercial-communication rules; check before running campaigns [U].

## 15. Checks

| Check | How |
|---|---|
| Contact link in header and footer of every page | inspect templates |
| `tel:` and `wa.me` formats; same number everywhere | `seo_check.py` (formats measured; lists every number found to confirm) |
| Help items in the same order on every page | inspect templates |
| Map not a live iframe on load | `perf_check.py` (third-party origins, live embeds) |
| Privacy link next to each form that collects data | `seo_check.py` (form-no-privacy-link) |
| Marketing checkbox not pre-ticked | design-review `deceptive_scan.py` (preselection) |
| Tracker scripts in static HTML without consent gating | inspect source; `perf_check.py` counts third-party scripts |
| Reject as prominent as accept | design-review `deceptive_scan.py` (symmetry), plus person |
| What loads before consent; focus in banner | headless render with network log, plus person |
| UTMs on internal links | inspect (candidate for `seo_check.py`) |
| Form reaches inbox; confirmation page loads; response promise kept | person, before and after launch |
| Privacy notice matches tools actually used | person; qualified review |
