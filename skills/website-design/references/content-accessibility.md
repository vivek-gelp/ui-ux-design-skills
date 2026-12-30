# Content accessibility

Last reviewed: 2026-12. Describes how to make the content of a website accessible: image alternatives, audio and video alternatives, language marking, headings, link text, data tables and documents.

Read when writing or reviewing alt text, publishing audio or video, putting more than one language or script on a page, adding tables or downloadable documents, or when a content page goes to review.

## Contents
1. Scope and hand-offs
2. Alt text
3. Charts, diagrams and images of text
4. Audio and video alternatives (WCAG 1.2 at AA)
5. Media players and autoplay
6. Language of the page and its parts
7. Headings that outline the page
8. Link text
9. Data tables
10. PDFs and other documents
11. Plain language
12. Consistent help and the accessibility statement
13. What a script checks and what a person checks

Tags: [V] verified against a primary source in the research digest; [S] standard practice or synthesis; [U] unverified or single-source, advisory only. Tiers: **Floor** (never ships), **Reflex** (default unless DESIGN.md or PRODUCT.md records otherwise), **Finish** (polish). Site Floor rules are numbered only in `site-floor.md`.

## 1. Scope and hand-offs

This file covers what authors write and publish. Controls and rendering belong elsewhere:

| Topic | Owner |
|---|---|
| Contrast, focus, target size, reflow, keyboard, name/role/value, axe runs | design-review `references/accessibility.md` (shared floor FL1–FL17) |
| Form behaviour, labels, error wording, all microcopy | app-design `references/forms.md`, `references/microcopy.md` |
| Glyph coverage and Indic font fallback | app-design `references/localisation-india.md` |
| Video embed weight and facades | `performance.md` |
| Writing style, reading level, page length | `web-content.md` |
| Language URLs, hreflang, switcher | `multilingual.md` |

- **Reflex.** Target WCAG 2.2 AA for content, as design-review does for the interface [S].

## 2. Alt text

Work through the W3C decision order for every image, in this sequence [V]:

| Question | If yes |
|---|---|
| Does it contain text? | Same text already on the page, or decorative: `alt=""`. Otherwise the alt carries the text. |
| Is it the only content of a link or button? | Alt says where the link goes or what the button does, not what the picture shows ("Download brochure (PDF)"). |
| Does it add information? | Short description of that information. Charts and diagrams also need the full content in text (section 3). |
| Does nearby text already say the same thing? | `alt=""`. |
| Is it there for looks only? | `alt=""`. |

- **Floor (SF8).** Every `<img>` has an `alt` attribute; decorative images have it empty, never missing [V]. Checked by `seo_check.py` (presence) and axe via design-review's `axe_run.py`.
- **Floor (SF8).** An image that is the only thing inside a link has non-empty alt that names the destination [V]. `seo_check.py` flags missing alt; an empty alt inside a link needs inspection or axe.
- **Reflex.** Write for proof, not decoration. A project photo names what a buyer would want to know: capacity, site type, place, year ("40 kWp rooftop array on a spinning mill, Tiruppur, 2025") [S]. Never invent those details; use only what the owner confirms (FL18).
- **Reflex.** Do not open with "image of" or "photo of"; screen readers already announce an image [S].
- **Reflex.** Alt is never the file name, "image", "photo" or a string of keywords [S].
- **Reflex.** Team photos: name the person and role unless a visible caption already does, then use `alt=""` to avoid hearing it twice [S].
- **Reflex.** Icons that sit beside a text label are decorative (`alt=""` or `aria-hidden`); icons that stand alone as a control are named by their function [V for the principle].
- **Finish.** Keep alt to a sentence or so; put anything longer in a visible caption or the body text, where everyone benefits [S].

## 3. Charts, diagrams and images of text

- **Reflex.** A chart, diagram, map or infographic that carries information has a short alt plus the full information as page text: a data table, a list or a paragraph next to it [V].
- **Reflex.** For a chart, the short alt names the chart and its main finding ("Monthly generation 2025, peaking in April"); the table carries the numbers [S].
- **Reflex.** No body text as an image. Text in images cannot be resized, searched, translated or read reliably [V for the audit criterion]. Logos are the exception.
- **Reflex.** Devanagari or Tamil text (a chant verse, a poster title) is live Unicode text in a font that covers the script, never a picture of it [S]. Font coverage: app-design `localisation-india.md`. Vedic accent marks render differently by font: test the chosen font [U].
- **Reflex.** If a poster or scanned notice must appear as an image, give the same text on the page, marked with its `lang` (section 6) [S].

## 4. Audio and video alternatives (WCAG 1.2 at AA)

What each kind of media needs to meet Level AA [V, W3C WAI planning table and Understanding documents]:

| Media | Needs at AA | Criteria |
|---|---|---|
| Prerecorded audio only (talk, chant recording, podcast) | Transcript | 1.2.1 (A) |
| Prerecorded video only, no sound (silent animation) | Text description or an audio track describing it | 1.2.1 (A) |
| Prerecorded video with sound | Captions **and** audio description | 1.2.2 (A), 1.2.5 (AA) |
| Live video with sound (webinar, stream) | Captions | 1.2.4 (AA) |
| Live audio only | Nothing at AA (a transcript is AAA) | 1.2.9 (AAA) |

- **Floor (SF19).** Every prerecorded video with speech has accurate captions; every prerecorded audio file has a transcript [V]. A transcript covers everything said, narration and chanting included, not only the on-screen text or a summary [S].
- **Reflex.** Prerecorded video meets audio description at AA. A descriptive transcript alone is enough for Level A only, not AA [V].
- **Reflex.** Audio description is not needed when the soundtrack already conveys everything important on screen [V]. The cheapest route: script the narration so it reads out on-screen text and describes key actions, so no separate track is needed [S]. Explainer animations with silent visuals will need it [S].
- **Reflex.** Media that is clearly labelled as an alternative to text already on the page needs no further alternative [V].
- **Reflex.** Captions include who is speaking and sounds that matter (a bell, a conch, applause), not just words [V].
- **Reflex.** Self-hosted video: captions as a WebVTT file in `<track kind="captions" srclang="…" label="…">` [S]. Burned-in captions cannot be switched off or restyled [S].
- **Reflex.** YouTube or Vimeo: upload a caption file; do not rely on automatic captions, which are unreliable for Tamil and Sanskrit [S/U].
- **Reflex.** Place the transcript on the same page as the player, under a heading or link labelled "Transcript" [S].
- **Reflex.** For chant or recitation content, the transcript is three layers: the text in its own script, a transliteration (IAST or ISO 15919) and the meaning, each marked with its `lang` [S]. Offer captions in the original script, with a transliteration track as a second option [S].
- **Finish.** An interactive transcript (click a line to jump) and a speed control help learners [V for being useful player features].

## 5. Media players and autoplay

- **Floor (SF14).** No sound starts by itself, on video, audio or embeds [S]. This is stricter than WCAG 1.4.2, which allows sound under 3 seconds or with a pause or volume control, and where muting the device does not count [V for WCAG]; browsers block sound autoplay anyway.
- **Reflex.** Background video, if used at all, is `muted`, short, has a visible pause control and stops under reduced-motion (FL10) [S].
- **Reflex.** Use the browser's native `controls` or a player known to be keyboard and screen-reader operable [V for the requirement]. Testing the player's controls is design-review's job (FL7, FL12).
- **Reflex.** Third-party players set cookies and load heavy scripts when the page loads; use a click-to-load facade or a privacy-enhanced embed. See `performance.md` for the facade and `enquiries-consent.md` section 10 for consent [S].

## 6. Language of the page and its parts

- **Floor (SF7).** `<html lang="…">` is set to the page's main language with a valid BCP 47 tag [V, WCAG 3.1.1]. `seo_check.py` checks presence and that the tag is a valid BCP 47 code; axe also checks it.
- **Reflex.** Use a region subtag where it is meaningful, for example `en-IN` for Indian English [S].
- **Floor (SF7).** Every passage in another language carries its own `lang`: `<span lang="sa">…</span>`, `<p lang="ta">…</p>`, `<blockquote lang="hi">…</blockquote>` [V, WCAG 3.1.2]. Not needed for proper names, technical terms, words of unclear language, or words absorbed into the surrounding language [V].
- **Reflex.** Text in a non-native script gets a script subtag: Sanskrit in Roman letters `sa-Latn`, Tamil in Roman letters `ta-Latn` [V for the method of adding a script subtag when it distinguishes; keep tags short].
- **Finish.** The transliteration source can be recorded with the `-t-` extension (`sa-Latn-t-sa-deva`) [V for the mechanism], but screen-reader support for it is unknown and no IAST variant subtag was confirmed [U]. Plain `sa-Latn` is the safe default.
- **Reflex.** Tag Sanskrit as `sa` even though many screen readers have no Sanskrit voice and will fall back [U]. Do not tag it `hi` to borrow a voice: correct tags let future voices, fonts and translation tools do the right thing [S].
- **Reflex.** A link that leads to a page in another language says so in its text, for example "Installation guide (in Tamil)" [V].
- **Reflex.** Glosses and meanings are visible text, not tooltips only [S].
- Checks: `seo_check.py` measures Indic text (Devanagari, Tamil and other Indic blocks, Vedic marks included) sitting inside a Latin-script `lang`, no `lang`, or another script's `lang` (lang-part-missing). Romanised Sanskrit with diacritics (ā ī ū ṛ ṃ ḥ ś ṣ ṇ ṭ ḍ) cannot be detected reliably; flag it for a person [S].

## 7. Headings that outline the page

- **Reflex.** One `<h1>` per page, which matches the page's purpose; headings below it go in order without skipping levels [V, GOV.UK structure guidance]. One `<h1>` is part of SF1; skipped levels are Reflex. `seo_check.py` checks the `<h1>`; design-review's lint counts it; level skips: inspect or axe.
- **Reflex.** Read the headings alone: they should tell a visitor what the page covers and let them jump to their part [S]. Front-load the words that carry the meaning; avoid empty headings such as "Introduction" or "Overview" [V].
- **Reflex.** Headings are marked up as headings, never as bold paragraphs; text styled as a heading for looks only is not a heading [S]. Semantic structure is checked under design-review row 7.
- **Reflex.** No links inside headings [V].
- **Reflex.** Statement headings by default; question headings only where they match what visitors actually search for, such as help content [U, practice is contested].

## 8. Link text

- **Reflex.** Each link's purpose is clear from its text, or from its text plus the sentence, list item or table cell it sits in [V, WCAG 2.4.4, Level A]. Under WCAG 2.4.4 the heading that introduces a section also counts as context (technique H80), but write link text that stands alone wherever you can, because screen-reader link lists show the link without its heading [V].
- **Reflex.** No bare "click here", "here", "read more", "more" or "learn more" [V]. Write the destination: "Read the Tiruppur case study" [S].
- **Reflex.** When a card design needs a repeated "Read more", give each link an accessible name that includes the item's title, for example a visually hidden span [S].
- **Reflex.** Links to files say the format and size: "Annual report 2025 (PDF, 2.1 MB)" [V].
- **Reflex.** Put the descriptive words first and the link at the end of a sentence where possible [V].
- **Finish.** Avoid one-word links; if one is unavoidable, use a word of at least three syllables so it is easy to find and hit [V, GOV.UK link guidance].
- Checks: empty link names are flagged by axe; generic link wording and missing file type are inspect (no script in this set flags them yet).

## 9. Data tables

- **Reflex.** Tables hold data, never layout [V].
- **Reflex.** Data tables use `<th>` for headers; a simple two-axis table adds `scope="col"` or `scope="row"`; a table with more than one header level uses `id` and `headers` [V].
- **Reflex.** Give each table a `<caption>` naming what it shows ("Tariff comparison, 2026") [V].
- **Reflex.** On narrow screens, let the table scroll sideways inside a labelled, focusable region rather than restacking cells into an order that loses the headers [S]. Reflow rules: design-review (FL4).
- **Reflex.** Keep tables simple enough to read aloud: split a table with merged cells and several header rows into two plain tables where possible [S].
- Checks: axe reports some header misuse [S]; captions and header choice are inspect.

## 10. PDFs and other documents

- **Reflex.** Publish in HTML first. Add a PDF only for a specific need (print, a form a regulator demands) and keep an HTML version beside it [V, GOV.UK accessible documents guidance]. PDFs work poorly with screen readers and cannot be made accessible to every assistive technology [V].
- **Reflex.** Any PDF that is published is tagged: real headings, table headers, meaningful link text, correct reading order, no images of text, and OCR for scanned pages [V]. Inspect with a PDF checker; no script here tests it.
- **Reflex.** Each document gets an HTML landing or summary page: what it is, who it is for, date, the key points, then the download link with format and size [S].
- **Reflex.** Use a short, descriptive file name ("rooftop-solar-brochure-2026.pdf", not "Final_v3_new.pdf") [V].
- **Reflex.** Chant books, price lists, schedules and policies are HTML pages (searchable, reflowable, language-tagged); the PDF is an optional print copy [S].
- **Finish.** Word and spreadsheet downloads follow the same rules: headings as styles, header rows marked, alt text on images [S].

## 11. Plain language

- **Reflex.** Plain words, short sentences, one term per idea, specialist terms explained on first use [V]. Full guidance, reading-level targets and Indian-English register: `web-content.md`.
- **Reflex.** Write the English source so it translates cleanly: no idioms, no stacked modifiers [V]. Translation workflow: `multilingual.md`.
- **Reflex.** Do not put meaning only in colour, position or shape words ("the green button on the right"); name the thing [S]. Colour-only cues in the interface are FL2.

## 12. Consistent help and the accessibility statement

- **Reflex.** If help appears on several pages (phone, email, WhatsApp, contact form link, FAQ link, chat), it sits in the same relative order on each page [V, WCAG 3.2.6, Level A]. The criterion does not require help to exist [V]. Inspect across templates; `enquiries-consent.md` section 2 sets where it goes.
- **Reflex.** Every site carries a short accessibility statement linked from the footer [S]. Minimum content: the commitment, the standard targeted (WCAG 2.2 AA), and how to report a problem; better, also known gaps, what was tested and when [V, W3C WAI statement guidance; W3C offers a free generator].
- **Reflex.** Say plainly in the statement which media lack captions or transcripts and when they will be fixed, rather than hiding the gap [S].
- India: GIGW 3.0 maps its accessibility criteria to WCAG 2.1 and targets government bodies [V]. Whether it or the RPwD Act binds private or nonprofit sites is not settled here [U]. Law pointers: design-review `accessibility.md` section 6. Have a qualified person check any legal claim in the statement.

## 13. What a script checks and what a person checks

| Check | Covered by |
|---|---|
| `<img>` has an `alt` attribute | `seo_check.py`, `axe_run.py` |
| Empty name on a link or image link | `axe_run.py` |
| `<html lang>` present and valid | `seo_check.py`, `axe_run.py` |
| One `<h1>` | `seo_check.py`, design-review lint |
| Heading level skips, table header misuse | partly `axe_run.py`; inspect |
| Alt text is meaningful and not duplicated | person |
| Charts have a text equivalent | person |
| Captions exist (self-hosted `<track>`) | inspect source; YouTube captions need a person |
| Captions accurate, speakers and sounds included | person |
| Transcript present near each audio/video | inspect |
| Audio description needed or met by narration | person, per video |
| Autoplaying sound | `perf_check.py` (video, audio, embed URLs); listen |
| Other-language runs carry `lang` | `seo_check.py` (Indic scripts); romanised text: person |
| Generic link text, file type and size in links | inspect |
| PDF tagging and reading order | PDF checker plus person |
| Help in the same order across pages | inspect templates |
| Screen reader reads Tamil, Sanskrit, Hindi passages acceptably | person, on device, per language [U for voice support] |

A clean automated run never means the content is accessible; most of this file is human judgement (see design-review `accessibility.md` section 5).
