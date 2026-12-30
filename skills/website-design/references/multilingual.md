# Multilingual sites

Last reviewed: 2026-12. Describes how to structure, signal, switch, translate and serve fonts for a site published in more than one language, with English, Tamil, Hindi and Sanskrit as the worked case.

Read when a site will carry, or might later carry, pages in more than one language or script; when adding hreflang or a language switcher; or when Sanskrit or other foreign-language passages appear inside pages. Script typography (line height, sizing, no letter-spacing), glyph coverage and number formatting are in app-design's `references/localisation-india.md`; this file does not repeat them. General search setup is in `search-and-ai.md`.

## Contents
1. Decide whether to translate
2. URL patterns
3. hreflang
4. Canonicals and sitemaps per language
5. Language switcher
6. Per-language titles, descriptions and slugs
7. `lang` on the page and on parts
8. Translation quality and upkeep
9. Indic web fonts on multilingual pages
10. Search for each language
11. Checks

## 1. Decide whether to translate
- **Translate on evidence of need**: searches in that language, enquiries arriving in it, an audience that reads it [V, GOV.UK].
- **Whole pages, not boilerplate.** Translating only the navigation and footer while the body stays English makes pages look like duplicates [V]. Each language version carries its content and navigation in that language [V].
- **Selected content is fine**: translate the pages that matter for that audience (services, contact, a key article series) and say so in the switcher rather than faking full coverage [V, USWDS].
- One language done well before more; one owner per language — see `localisation-india.md` §1. That section's advice to pick the language from browser settings is for apps; on a website the language comes from the URL, and a browser setting may only drive a dismissible suggestion (SF6, §5).
- **A language that is coming**: do not publish an empty or "coming soon" page for it, and do not list it in the switcher or hreflang until real pages exist. Mark the rows `planned` in the page inventory, and if visitors ask, one plain sentence on the About or Contact page can say the language is planned [S]. Record which pages exist in which language in the page inventory (`page_inventory.py`) [S].
- Write the English source for translation: short sentences, no idioms, one term per concept, lists and tables over dense prose [V, Microsoft style guide]. No text inside images, because it can't be translated or read aloud [V]. Allow for longer labels in navigation and buttons; design for the longest language [S].

## 2. URL patterns
Every language gets its own URL. Never switch language on one URL by cookie, `Accept-Language` or IP: Googlebot mostly crawls from the US without an `Accept-Language` header and would see one language only [V]. **Floor (SF6).**

| Pattern | Example | Use when | Trade-offs |
|---|---|---|---|
| **Subfolder** (Reflex for small sites) | `example.com/ta/`, `/hi/`, `/sa/` | One organisation, one brand, a small team | One domain and one deployment; simplest to maintain [V]; one site name in results for the whole domain — subfolders can't have their own [V] |
| Subdomain | `ta.example.com` | A language edition run as a separate site or team | Its own site name is possible [V]; more setup (DNS, verification, deploys) [S]; subdomain vs subfolder is a business choice for Google [V] |
| Country domain (ccTLD) | `example.lk` | A genuinely separate business per country | Domain only helps country targeting, and only slightly [V]; separate domains to buy, renew and build reputation for [S] |
| Parameter | `?lang=ta` | Never | Not recommended by Google [V] |

- **Reflex**: subfolders, with English at the root or under `/en/` — pick one and keep it [S]. Codes in the path are lowercase ISO 639-1 codes (`/ta/`, `/hi/`, `/sa/`) [S].
- Region only when content really differs by country (`/en-in/` vs `/en-gb/` with different prices or laws) [S]; language and country are separate choices [V, design-system guidance].

## 3. hreflang
hreflang tells Google which URL to show a searcher in each language. Google detects a page's language from its visible text, not from `lang` or hreflang, so hreflang only links equivalents; it cannot fix a page written in the wrong language [V].

**Floor (SF6) — a broken hreflang set is ignored wholesale** [V]:
- **Reciprocal**: every version lists every other version; a missing return link voids the pair. [V]
- **Self-reference**: each version lists itself too. The set is identical on every page of the cluster. [V]
- **Absolute URLs**, fully qualified, each returning 200. [V]
- **One place, by Reflex**: `<link rel="alternate" hreflang>` in `<head>`, HTTP `Link` headers, or the XML sitemap. Google accepts any of them; choose one so they cannot disagree [V for the methods; S for one place]. Links outside a valid `<head>` are ignored [V]. For a static site, head links are simplest to check [S].
- **Valid codes**: ISO 639-1 language (`en`, `ta`, `hi`, `sa`), optionally plus an ISO 3166-1 region (`en-IN`, `ta-IN`, `ta-LK`, `ta-SG`). A region alone is invalid; Britain is `GB`, never `UK` [V].
- **x-default**: one fallback, usually the English page or a language picker [V]. Reflex; two x-default links on one page is a Floor fault under SF6 (seo_check reports hreflang-duplicate-code).

```html
<!-- identical block on /, /ta/ and /hi/ of the same page -->
<link rel="alternate" hreflang="en" href="https://example.com/services/rooftop/">
<link rel="alternate" hreflang="ta" href="https://example.com/ta/services/rooftop/">
<link rel="alternate" hreflang="hi" href="https://example.com/hi/services/rooftop/">
<link rel="alternate" hreflang="x-default" href="https://example.com/services/rooftop/">
```
- Only list pages that exist in that language; a page with no Tamil version has no `ta` line [S].
- **Script variants**: Google documents script subtags only for Chinese (`zh-Hans`, `zh-Hant`). `sa-Latn` (Sanskrit in Latin transliteration) or `sa-Taml` (Sanskrit in Tamil script) are well-formed tags but untested in Google's docs [U]. Safer: give the Devanagari edition `sa`; treat a transliterated or Tamil-script edition as its own page with the right `lang`, cross-linked visibly, rather than relying on hreflang to separate scripts [U]. Reflex until tested.
- hreflang must be in the server HTML, not added by JS [S]; see `search-and-ai.md` §3.

## 4. Canonicals and sitemaps per language
- **Floor (SF6)**: each language version's canonical points to itself, never to the English page [V]. Pair hreflang only with same-language canonicals [V]. A cross-language canonical tells Google the translation is a duplicate of the English page [S].
- One XML sitemap may list all languages; if hreflang goes in the sitemap instead of the head, each `<url>` lists every alternate including itself [V for the rule; S for the layout]. Sitemap limits and `lastmod`: `search-and-ai.md` §2.
- Never auto-redirect a language URL. Requesting `/ta/` with any `Accept-Language`, or none, returns the same Tamil page with 200 [V]. **Floor (SF6).** Check: inspect with `curl -H "Accept-Language: en" https://…/ta/`.

## 5. Language switcher
**Reflex** unless noted; sources are the USWDS language-selector pattern and Smashing's selector research [V].
- **Names in their own language and script**: English, தமிழ், हिन्दी, संस्कृतम् — not "Tamil" on an English page, and not codes like "TA" [V].
- **No flags.** Flags are countries; Tamil, Hindi and English cross borders [V].
- **Same page, other language**: each option links to the equivalent page, not the home page [V]. Offer only languages the content exists in; where a page has no translation, either omit that option or link to the language's home page with a clear note (the "selected content" pattern) [V].
- **Plain links**: each option is an `<a href>` so crawlers can follow it [V, Google]; mark it up as `<a href="/ta/…" hreflang="ta" lang="ta">தமிழ்</a>` so screen readers pronounce the name correctly [V for `lang`; S for `hreflang` on the link].
- **Where**: top right (top left for right-to-left scripts), as its own element beside or above the main nav, repeated in the footer [V]. A visible label such as "Language" or a translate icon helps people who can't read the current script [V].
- **No IP or browser-locale redirect.** At most a dismissible suggestion that a version in another language exists [V]; its wording belongs to app-design microcopy. Floor for the redirect (SF6, §2).
- **Remember the choice** for later visits — for example to preselect the switcher or show the suggestion — but never to change what a URL serves [S]. A stored preference is a functional cookie or local storage item; consent rules: `enquiries-consent.md`.
- Announce language changes in link text inside content: "Read this guide (in Tamil)" [V, GOV.UK].
- Keyboard and focus behaviour of a dropdown switcher follow FL7; for two or three languages, plain inline links are simpler than a dropdown [S].

## 6. Per-language titles, descriptions and slugs
- **Reflex**: the `<title>` and meta description are written in the page's own language and script. An English title on a Tamil page is a listed cause of Google rewriting it [V]. Check: inspect (the script can't judge language).
- Each language gets its own unique title and description, written for how people search in that language, not a literal translation [S]. Length guidance from `search-and-ai.md` §4 applies; front-load the point [S].
- **Slugs**: localised words in Tamil or Devanagari are allowed in URLs if UTF-8 and percent-encoded in links [V]. Trade-off [S]: native-script slugs read naturally in results; when copied into WhatsApp or email they may show as long `%E0%AE…` strings. Transliterated or English slugs (`/ta/services/rooftop/`) are easier to share and keep the URL tree parallel across languages. Pick one rule per site and record it in PRODUCT.md. Reflex: parallel slugs under the language folder.
- `og:locale` per page in underscore form (`ta_IN`, `hi_IN`, `en_IN`), with `og:locale:alternate` for the other languages [V]. Finish.
- WebSite structured data on the home page may carry an `alternateName` in another script if the brand is known by a Tamil or Hindi name [V for alternateName; U for multi-script use]. Finish.

## 7. `lang` on the page and on parts
- **Floor (SF7)**: `<html lang="…">` on every page, matching its language (`en`, `ta`, `hi`, `sa`) — WCAG 3.1.1, Level A [V]. Screen readers choose voice and browsers choose fonts from it [V]. Check: `seo_check.py`.
- **Floor (SF7)**: `lang` on any passage in another language — WCAG 3.1.2, Level AA [V]. Mixed-script pages mark each run [S].

| Content | Markup | Tag |
|---|---|---|
| Sanskrit verse in Devanagari on an English page | `<p lang="sa">कर्मण्येवाधिकारस्ते…</p>` | [V] (`sa` is ISO 639-1; language of parts required) |
| Same verse in IAST transliteration | `<p lang="sa-Latn">karmaṇy-evādhikāras te…</p>` | [U] well-formed BCP 47; screen-reader handling untested |
| Tamil word in Tamil script inside an English sentence | `<span lang="ta">…</span>` | [V] (language of parts) |
| English loanword inside a Tamil page | no `lang` needed when it is written in Tamil script | [S] |

- Translations shown beside the original on the same page (a verse and its English meaning) are fine as content; whole-page side-by-side translations are not, because one URL should be one language [V].
- Transliterated text needs fonts with the full diacritic set (ā, ṛ, ṅ, ś, ṣ, ṃ…): see `localisation-india.md` §4.

## 8. Translation quality and upkeep
- **Machine translation is a draft.** Human translators with domain knowledge review Hindi and Tamil output, especially Sanskrit, devotional and technical terms [U, GIGW-based practice not read at source]. Reflex: no unreviewed machine translation ships under a language label.
- Never publish thin, auto-translated copies of every page at scale to capture searches; that is scaled content abuse [V] (`search-and-ai.md` §12).
- Keep a short glossary per language (brand terms, service names, whether loanwords stay in English) beside the page inventory [S]. Code-mixed copy and loanwords: `localisation-india.md` §2.
- **Keep translations in sync**: each translated page records the source page and the source date it was translated from; flag it when the source is newer [S]. A stale translation that contradicts the English page (prices, hours, offers) breaks FL18. Reflex.
- Date, number and currency formats per language: `localisation-india.md` §5.

## 9. Indic web fonts on multilingual pages
Font installation (Fontsource, self-hosted WOFF2) and coverage are in `localisation-india.md` §4; budgets and loading techniques in general are in `performance.md`. Multilingual-specific rules:
- **Sizes differ a lot** between faces, from about 15 KB for a Tamil subset to over 180 KB for a Sanskrit display face; the measured table is in `performance.md` §5.

- **Reflex budget**: about 200 KB of fonts and at most four files on a bilingual Indic page, preferring one Indic weight [S]. Static weights beat a variable font when only one or two weights are used [V].
- A Sanskrit-oriented display face can exceed the budget alone: use it for headings only, with a lighter Devanagari body face [S].
- **Floor (SF13): never split one Indic script across several `unicode-range` files.** Splitting shared characters breaks syllable clustering and shaping [V, W3C]. Split by script instead — one Latin file plus one whole-Devanagari or whole-Tamil file [V]. A face that touches a script also covers its core letters, never a partial subset [S]. Check: `perf_check.py` flags same-script splits and partial coverage.
- **Load per language** [S, built on V facts]: declare each script's `@font-face` with a `unicode-range` covering the whole script, so a browser fetches the Tamil file only on pages that contain Tamil characters [V]. `preload` ignores `unicode-range` [V], so preload only the font for the page's own language — the Tamil body face on `/ta/` pages, not on English pages.
- An English page with one Devanagari verse still downloads the Devanagari file; that is the right cost for correct shaping — budget for it [S].
- `font-display: optional` for Indic body text with reserved line height is the safer route, because system Indic fallbacks vary widely by OS and metric matching is approximate [U].

## 10. Search for each language
- One Search Console Domain property (DNS-verified) covers every subdomain as well as every subfolder [V]; filter the Performance report by page path (`/ta/`, `/hi/`) to watch each language [S].
- Check that Google shows each language version for searches in that language; mismatches usually mean broken hreflang reciprocity or a cross-language canonical [S].
- Write each language's pages for that language's searchers; Google decides the language from the visible text [V].
- Local search (Business Profile, NAP) is language-independent; keep name, address and phone identical across language versions [S].

## 11. Checks
| Rule | Tier | Check |
|---|---|---|
| Every language on its own URL; no cookie, header or IP switching | Floor (SF6) | inspect (`curl` with different `Accept-Language`) |
| hreflang reciprocal, self-referencing, absolute, valid codes | Floor (SF6) | `seo_check.py` |
| One x-default per cluster | Reflex | `seo_check.py` |
| hreflang in one place only (head, header or sitemap) | Reflex | inspect |
| Same-language self canonical on each version | Floor (SF6) | `seo_check.py` |
| `<html lang>` valid and matches the page; `lang` on foreign passages | Floor (SF7) | `seo_check.py` (page tag; Indic passages); inspect (romanised passages) |
| Title and description in the page's language | Reflex | inspect |
| Switcher: native names, no flags, links to equivalent page | Reflex | inspect |
| Translations reviewed by a person; source date recorded | Reflex | inspect inventory |
| No same-script `unicode-range` split; Indic font budget | Floor (SF13) / Reflex | `perf_check.py` |

When a script cannot run, mark the item NOT MEASURED and inspect by hand.
