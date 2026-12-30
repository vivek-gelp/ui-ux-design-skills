# Web content

Last reviewed: 2026-12. Describes how to write and set informational pages on a website (service and about pages, articles, blogs and documentation) so that people can scan them, trust them and keep them current.

Read when writing or editing a site's informational copy, structuring an article, blog post or docs page, setting long-form type, or planning how content is owned and kept up to date.

## Contents
1. Where this file stops
2. How people read on screens
3. Front-load and structure
4. Headings
5. Plain language and reading age
6. Chunking, lists and tables
7. Page titles and summaries
8. Articles, blog posts and docs pages
9. Dates, authorship and sources
10. Read-mode typography
11. Content inventory and upkeep
12. Real content only
13. What the scripts check

## 1. Where this file stops
- Persuasive copy for landing, marketing, pricing and investor pages is design-directions' (`references/persuade-pages.md`). [S]
- Button labels, form errors, empty states, the 404 message and all other microcopy are app-design's (`references/microcopy.md`). [S]
- Link text, alt text, captions and accessible tables are in `content-accessibility.md`; search snippets and structured data in `search-and-ai.md`; translation workflow in `multilingual.md`.

## 2. How people read on screens
- Most visitors scan. Without cues they fall into an F-shaped path: the top line, a shorter second line, then down the left edge. Other habits: reading only headings, hunting for one word or number, keeping the eyes fixed while scrolling (common on phones), and skipping lists that start the same way. Reading every word is rare; do not design for it. [V]
- What helps: the main point in the first two paragraphs; headings whose first two words carry the meaning; lists; sparing bold; descriptive links; less text. **Reflex** [V]
- Concise, scannable and neutral (non-promotional) text tested far better than promotional copy in NN/g's 1997 study (small, old, but consistent with later work). Informational pages state facts; they do not sell. [V]

## 3. Front-load and structure
- Inverted pyramid: the answer first, then supporting detail in falling order of importance. Apply it to the page, each section, each paragraph and each sentence. **Reflex** [V]
- A short summary at the top; do not repeat it in the first paragraph. [V]
- One H1, the page title, then H2 to H4 in order: a Reflex rule owned by `content-accessibility.md` §7. [V]
- The page should still make sense if the headings were removed: headings guide, they do not carry content. [V]
- Paragraphs of five sentences or fewer; split sentences over about 25 words. Warn, do not fail. [V]
- No minimum or maximum page length exists; cut whatever the visitor does not need. [V] Working ranges: service page 300–800 words, case study 400–900, article 800–2,000. [U]

## 4. Headings
- Descriptive and front-loaded ("Costs and subsidies", not "Introduction" or "Overview"). **Reflex** [V]
- Statements by default; a question only where it matches what visitors actually search or ask. GOV.UK advises against question headings because they are hard to front-load; other content teams use them for help content (`content-accessibility.md` §7). [U]
- Task headings for how-to content start with a verb ("Apply for net metering"). [S]
- No FAQ page as a dumping ground: put each answer where it belongs in the content, because a separate FAQ duplicates and drifts. A visible FAQ section is fine where visitors really arrive with those questions; it gives no Google rich result since 2026-05-07 (`search-and-ai.md`). [S; rich result V]

## 5. Plain language and reading age
- Short common words: buy, not purchase; help, not assist; about, not approximately; use, not utilise or leverage. Active voice. Explain a specialist term the first time it appears. **Reflex** [V]
- One term per concept throughout the site; no synonyms for variety. Cut intensifiers ("very", "really") and doubled phrases ("cease and desist" becomes "stop"). [V]
- Reading age: GOV.UK publishes literacy figures but no numeric target. Advisory target for general public pages: about 9–11 years, Flesch–Kincaid grade 6–8. B2B, lender and investor pages may run higher but keep sentences short. Never a gate. [V no target on the page; U the number]
- Use the words visitors search for in titles, summaries and headings. [V]
- Writing that translates well (and reads well for second-language readers): short sentences, no idioms or culture-bound jokes, keep "that", "who" and articles, avoid stacked modifiers, prefer lists and tables to long compound sentences. [V]
- For Indian audiences, write the English source in Indian English with Indian examples: ₹, lakh and crore with numerals, dates as 13 December 2026. Have a human with subject knowledge check machine translation into Hindi or Tamil, especially Sanskrit and devotional terms. [U] Formats: app-design `references/localisation-india.md` §5.
- Never put text in images; it cannot be translated, read aloud, searched or reflowed. **Reflex** [V] (exceptions such as logos: `content-accessibility.md`)

## 6. Chunking, lists and tables
- Break any wall of text into sections with headings, short paragraphs and lists. [V]
- Bulleted lists for unordered items, numbered lists for steps or ranked items; keep list items parallel and start each with a different word so scanners do not skip them. [V skipping; S parallel]
- Bold for a few key phrases only; never bold and italic together; no underline except links. [V]
- Tables for anything compared across two or more attributes (tariffs by capacity, plans by feature); left-align text, right-align numbers with tabular figures. [S] Captions, header cells and narrow screens: `content-accessibility.md` §9.
- No footnotes on service and guidance pages: fold what matters into the text and delete the rest [V]. Essays and learning pages that need citations use numbered notes with links back, or side notes on wide screens. [S]
- Prefer an HTML page to a PDF; file links and documents: `content-accessibility.md` §8 and §10. [V]

## 7. Page titles and summaries
Google sets no character limit for titles or descriptions and cuts them to fit the device [V]. Use GOV.UK's limits as working guidance, never as a gate.
- `<title>` about 65 characters or fewer, unique across the site, clear on its own in a results list, no content-type words ("Page about …"). [S] `seo_check.py` warns above 65
- Brand pattern, language of the title and consistency with the `<h1>`: `search-and-ai.md` §4. [V]
- Summary (meta description, and the standfirst where one is shown) about 160 characters or fewer, ending with a full stop, containing a verb, adding words that are not in the title, without "This page is about". Unique per page. [S for the length; V for the other rules] `seo_check.py`
- No date in the title unless it matches the visible page. [V]

## 8. Articles, blog posts and docs pages
Article and blog post
- Blocks in order: H1; summary; author with a link to their profile; published date and, if changed, updated date; the body; related links placed in the text; one action at the end. **Reflex** [S; dates V]
- An "On this page" contents list near the top of long, chunked pages, styled as links and visibly different from links to other pages. [V] Trigger: four or more H2s or more than about 1,200 words. [U]
- A sticky side contents list with the current section highlighted is common on wide screens. [S]
- Reading time is optional. [S]

Docs page
- One task or one reference item per page, with a title that names it. [S]
- Task pages: what you need first, numbered steps with one action each, what you should see at the end, what to do if it fails. [S]
- Reference pages: a table or definition list per setting or field, with type, default and an example. [S]
- Code in monospace at about 0.9 em, scrolling sideways rather than wrapping, with enough contrast for syntax colours. [S]
- Show the updated date and, for versioned products, which version the page describes. [S]

## 9. Dates, authorship and sources
- Show "Published", "Updated" or "Reviewed" with a date in one consistent place per template. Required for news, data, figures that change every year, policies and legal pages, and health content. **Reflex**, and on legal and policy pages too [V, draft US federal standard]
- Write dates with the month in full, day first: "Updated 13 December 2026". [V month in full; S day first]
- Change "Updated" only for a real change of substance; use "Reviewed" when the page was checked and left as it is. Never bump dates to look fresh. [V] FL19
- Dates in Article structured data (`datePublished`, `dateModified`) match the visible dates (`search-and-ai.md`). [V]
- Name the author on articles and say who they are in one line; link to a profile page. [S] Google says E-E-A-T is not itself a ranking factor [V]: author details are for readers' trust, not a ranking trick.
- Every figure that matters carries its source and date in the text (for example "Source: [publisher], March 2026"), linked where the source is public. [S]
- Mark sponsored or paid content as such. [S]

## 10. Read-mode typography
The look (typeface, scale, colour) is design-directions'. These are the reading rules for long-form pages.
- Body text at least 16 px (FL3); 15–25 px is the usable web range [V]. Use `rem` so the reader's own font-size setting still scales the text. [S]
- Measure: 45–75 characters (app-design `references/numbers.md`); aim for about 60–70 on reading pages [V range; S target]. Set it in `ch` or `em` as a maximum inline size on text elements, not as a pixel width on containers, so it holds under zoom. [V]
- Line height: Latin body 1.5–1.6 [S]. Typographic sources allow 1.2–1.45 [V], but text must survive the WCAG text-spacing overrides (line height 1.5, paragraph spacing 2, letter 0.12, word 0.16 em) without clipping, so never fix the height of a text container (FL4). [V]
- Headings: tighter line height (1.1–1.3) and more space above than below, so each heading binds to its own section. [S]
- Paragraphs separated by space (about 0.5–0.75 em) or a first-line indent, never both; on the web use space. [V rule; S value]
- Real punctuation: curly quotes and apostrophes, en and em dashes, a true ellipsis, one space after a full stop. [V] All caps only for short labels, with slight letter-spacing. Centred text not for body. [V]
- A fluid type scale with `clamp()` between a small-screen and a large-screen size, built on `rem`. [V method; S rem]
- Figures: `figure` and `figcaption`; images no wider than the measure unless deliberately set wide; width and height set to avoid layout shift (`performance.md`). [S]
- Pull quotes are decoration; use them rarely and hide the repeated text from screen readers. [S]
- Devanagari (Hindi, Marathi, Sanskrit): body line height about 1.75–1.8. India's UX4G design system uses 1.8, and Google Fonts' guidance notes tall scripts may need more than 130%. [V] Tamil about 1.7. [U] Set it per language with `:lang()` selectors and test with conjuncts and stacked vowel signs.
- Mark every run of another language with `lang` so the right font and screen-reader voice are used. [S]
- No letter-spacing on Indic text; Indic scripts often look smaller at the same pixel size, so a small size bump or `size-adjust` on the fallback may be needed. [S; size U] A danda (।) must not start a line. [V]
- Font stacks, glyph coverage and the Noto fallback per script: app-design `references/localisation-india.md` §3–4; font loading: `performance.md`.

## 11. Content inventory and upkeep
- The page inventory (`templates/page-inventory.csv`, see `site-structure.md` §3) is also the content register: every live page has a named owner (a role or person) and a review date. **Reflex** [V owner; S review date] `page_inventory.py validate` flags empty owners and past review dates.
- Audit on two axes: quality (plain language, headings, link text, chunking, no text in images) and fit (does it serve a real visitor task, is it accurate). Decide per page: keep, update, merge, redirect or remove. [V; S merge and redirect]
- Start small and timebox the audit; do the top-task and most-visited pages first; collect data by crawler or CMS export, judge by hand. [V]
- Review cadence: services, prices, team and contact every six months; articles yearly; legal pages on any change and at least yearly; events archived after they end. [U]
- Retire, do not silently delete. Outdated but once-valid content: keep the URL, add a notice that it is no longer current, remove it from listings and search. Unpublish only for errors, personal data or legal reasons, and redirect to the current page. Test: would leaving it confuse a non-specialist visitor? [V]
- Record a short change note for substantive changes to policies and reference pages. [S]
- Each translated page records which source page and version it came from; flag it when the source is newer. [S]
- Keep the style sheet and preferred-terms list in the repo beside the inventory. [S]

## 12. Real content only
- No lorem ipsum, invented statistics, testimonials, reviews, client names, team members, awards or addresses in anything shipped or shown as real (FL18). **Floor (FL18)** [S]
- Where real content is missing, leave a clearly labelled slot ("[Project photo to be supplied]") and list it for the owner; never a convincing stand-in. [S]
- Numbers come from material the owner supplied, with period and source; estimates are labelled as estimates. [S]
- Client names and quotes only with permission; record when it was given. [S]
- Fake or undisclosed incentivised reviews breach Google's policies (rule added 2026-07-24). [V]
- Mass-producing near-identical pages, by AI or otherwise, breaches Google's scaled-content policy; this includes pages made to win AI answers. [V]
- Google's own AI guidance (2026-12-02) says no special formatting or chunking is needed for AI features: write for people, with clear headings and a short summary. [V] Detail: `search-and-ai.md`.

## 13. What the scripts check
| Check | Tool |
|---|---|
| One `<title>`, unique, length warning above 65; description present, unique, length warning; one `<h1>`; `<html lang>` | `seo_check.py` |
| Heading order, link purpose, table headers | design-review `axe_run.py` |
| Owner, review date, status and translation source in the inventory | `page_inventory.py validate` |
| Body size, measure (characters per line), Latin body line height, 320 px reflow | design-review `shoot.py` |
| Devanagari and Tamil line height, text-spacing overrides | inspect |
| Sentence and paragraph length, plain-language word list, curly quotes, reading level, dates shown, real content | inspect |
