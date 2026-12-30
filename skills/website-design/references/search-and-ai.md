# Search and AI search

Last reviewed: 2026-12. Describes how a small or medium site gets found in Google, Bing and AI answer engines (Google AI Overviews and AI Mode, ChatGPT search, Claude, Perplexity, Copilot) as their own documentation stood in December 2026.

Read when planning, building or auditing any public site that should be found in search, when writing robots.txt, sitemaps, canonicals or structured data, when a site is built with client-side JavaScript, or when the owner asks about AI crawlers or "AI SEO". Multilingual signals (hreflang, language URLs) are in `multilingual.md`; Core Web Vitals budgets are in `performance.md`; alt-text writing is in `content-accessibility.md`.

## Contents
1. AI search is ordinary search
2. Crawling and indexing basics
3. JavaScript sites: what the server HTML must carry
4. Titles, meta descriptions and headings
5. URLs, internal links and anchor text
6. Images
7. Structured data that still earns rich results
8. Social sharing tags
9. Local search for service businesses
10. AI crawlers: the search-versus-training choice
11. Search Console and Bing Webmaster Tools
12. What not to do
13. What `seo_check.py` automates

## 1. AI search is ordinary search
- Google says AI Overviews and AI Mode run on its core ranking and quality systems, so normal SEO is the whole job; it treats "AEO" and "GEO" as the same work [V].
- No special markup, AI text files, Markdown copies or content "chunking" are needed for Google's AI features, and Search does not use them [V]. Structured data is not required for AI features either; it still matters for rich results (section 7) [V].
- To appear in AI features a page must be indexed, eligible for a snippet, crawlable, and the site must not have opted out in Search Console [V].
- What Google says it values: original first-hand content, accuracy and freshness, clear organisation, good images and video, sound technical basics [V].
- Microsoft's advice for Copilot answers: align title, meta description and H1; descriptive H2/H3s; direct questions with concise answers; lists and tables for steps and comparisons; specific facts over hype; key answers not hidden in tabs, PDFs or images [V, vendor blog].
- Formatting claims that "answer-first" paragraphs, question headings, FAQ blocks, freshness dates, third-party mentions or schema raise AI citation rates are unproven [U]. One peer-reviewed study (GEO, KDD 2024) found quotations, statistics and cited sources raised visibility on a test engine and keyword stuffing lowered it; whether that holds on 2026 production engines is unknown [U].
- **Reflex — house stance** [S]: write clear, specific, sourced, first-hand pages for people; descriptive headings; a one- or two-sentence summary near the top; facts and numbers in text, not only in images; everything in server HTML (section 3). Never build pages aimed only at winning AI answers (section 12).
- **llms.txt** [U]: a proposed Markdown index file. Google states Search does not use it (clarified 2026-06-15, guide updated 2026-12-02) [V]; no other engine's crawler docs say they read it [U]. This skill does not recommend adding one. If a site already has one, it must answer 200 or a clean 404, never a 5xx, because Lighthouse's agentic-browsing audit flags server errors [V].

## 2. Crawling and indexing basics
**Eligibility.** A page can be indexed only if Googlebot is not blocked, it returns HTTP 200, and it has indexable content in a supported format that obeys the spam policies; even then indexing is not guaranteed [V]. Pages behind a login are not crawled [V].

**robots.txt versus noindex**
| Goal | Use | Not |
|---|---|---|
| Stop crawling (save load, keep bots out of junk URL spaces) | robots.txt `Disallow` | — |
| Keep a page out of results | `<meta name="robots" content="noindex">` or `X-Robots-Tag: noindex`, page left crawlable | robots.txt (a blocked URL can still be indexed from links, and its noindex is never seen) [V] |
| Hide a staging site | password protection [S] | noindex or robots.txt alone [S] |
| Pick the canonical URL | redirect or `rel=canonical` | robots.txt, noindex or the removal tool [V] |

- Google does not support noindex inside robots.txt [V]. Never block CSS, JS or images a page needs to render [V]. When directives conflict, the most restrictive wins [V]; put robots meta in `<head>` [S].
- **Floor (SF2)**: no `noindex` or `Disallow: /` on production pages meant to rank; remove staging blocks at launch [S]. Check: `seo_check.py` (robots meta, robots.txt).

**Canonicals**
- Signals, strongest first: permanent server redirect, then `rel="canonical"` (link in `<head>` or HTTP `Link` header), then sitemap inclusion [V].
- **Reflex**: a self-referencing canonical on every indexable page, absolute https URL, one per page, the same URL in canonical, sitemap and internal links [V]. A canonical outside `<head>` is ignored; never send a header and a link that disagree [V]. Don't put `hreflang` on `rel=canonical` [V]. Check: `seo_check.py`.
- One canonical host: http→https and www/non-www folded to one host in a single 301/308 hop [V for http→https preference; S for one hop]. Check: inspect with `curl -I`.

**XML sitemaps**
- Per file: at most 50,000 URLs and 50 MB uncompressed; split with a sitemap index beyond that [V]. UTF-8, absolute canonical URLs only, no noindexed or redirecting URLs [V].
- `lastmod` is used only when consistently accurate; change it for real content changes, not a footer year [V]. Google ignores `priority` and `changefreq` — omit them [V].
- Root location; submit in Search Console and add a `Sitemap:` line to robots.txt [V]. Google's sitemap ping endpoint is retired [V].
- Small sites need no crawl-budget work: Google's guide targets roughly a million pages or 10,000 changing daily [V]. A current sitemap and an occasional look at Page Indexing is enough [V].

**Status codes and redirects**
- 4xx and 5xx pages are not indexed [V]. **Floor (SF3)**: a missing page returns a real 404 or 410; a "not found" page served with 200 is a soft 404 [S]. Don't redirect every dead URL to the home page — only to a genuine replacement [S]. Check: `seo_check.py` confirms a `404.html` exists; whether the host serves it with status 404 needs a live request for a made-up path (inspect).
- Permanent moves: 301 or 308; 302/303/307 are temporary and don't pass canonical preference [V]. Server-side redirects first; meta refresh only if the host can't redirect; JS redirects last [V]. No chains [S]; keep redirects a year or more after a move [U]. Redirect mechanics on the host: `launch.md`.

**Size limit.** Googlebot reads only the first 2 MB of an HTML file, uncompressed (PDFs 64 MB; CSS and JS fetched separately) [V]. Keep head metadata and main content early; never inline large base64 images or SVG sprites ahead of content [S]. Check: `seo_check.py` (HTML over 2 MB).

## 3. JavaScript sites: what the server HTML must carry
Google crawls, queues the page for rendering in headless Chromium, then indexes; rendering can be late or fail, and non-200 pages may skip it [V]. Not all bots run JavaScript [V]; assume most AI crawlers, social-card scrapers and Bing's grounding pipeline don't [U]. This matters most for vanilla-JS sites that build pages in the browser.

**Floor (SF1) — present in the HTML the server sends, before any script runs**:
- `<html lang>`, `<title>` and the main body text; an empty served page is a measured failure [V for title; S for the rest].
- Where the page has them, meta description, `<link rel=canonical>`, robots meta, hreflang links, Open Graph tags and the `<h1>` are in the served HTML, not added by script [V for canonical and robots; S for the rest]. Whether each one exists is Reflex (§4), except the canonical and hreflang rules under SF4 and SF6.
- Every navigation link as `<a href="real-url">`: header, footer, breadcrumbs, in-content [V].
- Never ship `noindex` in the initial HTML and remove it with JS; Google may never render the removal [V]. Never let JS change the canonical [V].
- Real URLs per page with History API routing, never `#/route` [V].

**Reflex**:
- JSON-LD in the static HTML: Google can read script-injected JSON-LD, but static is safer for every other consumer [V/S].
- Static, server-rendered or pre-rendered HTML; dynamic rendering (a separate version for bots) is a deprecated workaround [V].
- Fingerprinted (hashed) JS and CSS file names, because Google may render with stale cached assets [V]. Native `loading="lazy"`, never on the LCP image [V].
- Content in tabs or accordions is indexed by Google if it is in the DOM [V]; Microsoft warns AI systems may not open it, so keep key answers visible [V].

Check: `seo_check.py` flags a JS shell (thin body text in static HTML; under about 100 words is the heuristic [U]) and missing head tags. For a live check, view source (not the inspector) or `curl` the URL.

## 4. Titles, meta descriptions and headings
**Titles**
- **Floor (SF4)**: every page has one `<title>`, non-empty, unique to that page; never just "Home" or the brand alone on inner pages [V]. Check: `seo_check.py`.
- Google sets **no character limit**; it truncates to the device width [V]. House guidance: aim for 65 characters or fewer so the point survives truncation [S]. A warning, never a gate.
- Pattern: "Page topic – Brand"; the home page may be the site name alone [V]. Avoid near-identical boilerplate across pages and dates that don't match the visible page [V].
- Google builds the title link from `<title>`, the `<h1>`, other headings, `og:title`, anchor text and WebSite data; keep them consistent [V]. Write the title in the page's own language and script [V].

**Meta descriptions**
- **Reflex**: a unique, human summary on every key page, home page first [V]. No length limit from Google [V]; house guidance about 160 characters or fewer [S]. No keyword lists, no identical descriptions [V].
- Google often writes its own snippet from page text; the description is used when it describes the page better [V]. Snippet controls: `nosnippet`, `max-snippet:[n]`, and `data-nosnippet` on `span`, `div` or `section` [V].
- The meta keywords tag is ignored; don't emit it [V].

**Headings**
- **Reflex**: one visible `<h1>` that is plainly the main title; several equally prominent headings is a known cause of title rewrites [V].
- Heading order and count don't matter to Google [V], but screen readers depend on a logical order, so keep it (accessibility, [S]; see `content-accessibility.md`). There is no minimum word count [V].
- Descriptive H2/H3s ("Rooftop solar for factories"), not "Learn more" [V, Microsoft].

## 5. URLs, internal links and anchor text
- **Reflex**: lowercase, readable words joined by hyphens; no underscores or run-together words [V]. URLs are case-sensitive, so redirect stray casings [V]. No session IDs, minimal parameters, no endless URL spaces (calendars, combinable filters) [V]. Never change content with `#fragments` [V]. URL design for the whole site: `site-structure.md`.
- Keywords in the domain or path have little effect; the TLD matters mainly and only slightly for country targeting; subdomain versus subfolder is a business choice [V].
- **Floor (SF1)**: Google reliably follows only `<a href>`; a `button` or `span` with an onclick, `href="javascript:"` or `href="#"` used for navigation may never be crawled [V]. Check: `seo_check.py` (`javascript:` links are measured; `href="#"` with onclick is "to confirm").
- **Reflex**: every indexable page is linked from at least one other page — no orphans [V]; internal links point straight at the final URL (200, not 3xx) [S]. Check: `seo_check.py` (broken and redirecting internal links; orphans: built pages no other page links to).
- Descriptive anchor text, never "click here"; for an image link, the alt text is the anchor [V]. Writing link text: `content-accessibility.md`.
- Paid links `rel="sponsored"`, user-submitted `rel="ugc"`, untrusted `rel="nofollow"` [V].

## 6. Images
- Meaningful images go in `<img>` (or `<picture>` with an `<img>`); CSS background images are not indexed [V]. Reflex.
- **Floor (SF8)**: every `<img>` has an `alt` attribute; decorative images take `alt=""` [V for alt as the key metadata; S for empty alt]. Check: `seo_check.py`. Writing good alt text: `content-accessibility.md`.
- **Reflex**: short descriptive file names (`rooftop-solar-chennai.webp`, not `IMG_0042.jpg`) [V]; file extension matches the format (JPEG, PNG, WebP, AVIF, SVG, GIF, BMP supported) [V]; each image at one stable URL; images near related text [V]. Check: inspect.
- `width`/`height` or `aspect-ratio` on every image to prevent layout shift [S]; sizes and formats: `performance.md`.
- Image sitemaps are optional; they help when images sit on a CDN domain or are hard to discover [V]. Finish.

## 7. Structured data that still earns rich results
**Rules** [V]: JSON-LD; mark up only content that is visible and true; most specific type; all required properties for the feature; markup on the page it describes; marked-up pages and images crawlable. Valid markup makes a page eligible, never guaranteed; misleading markup can bring a manual action. Invented ratings, prices or reviews also break FL18.

| Type | Where | Notes |
|---|---|---|
| WebSite | Home page only | `name`, `url`, optional `alternateName`; main lever for the site name shown in results; one site name per domain or subdomain [V] |
| Organization | Home or About | Nothing required; recommended `name`, `url`, `logo` (≥112×112 px, crawlable, fine on white), `sameAs`, `address`, `telephone`, `contactPoint` [V] |
| LocalBusiness (most specific subtype) | Contact or location page | Requires `name`, `address`; recommended `geo` (≥5 decimals), `telephone` with country code, `openingHoursSpecification`, `url`, `priceRange` under 100 characters [V] |
| BreadcrumbList | Inner pages | ≥2 items with `name`, `item`, `position`; shown on desktop results only [V] |
| Article / BlogPosting | Posts | Recommended `headline`, `image` (16:9, 4:3, 1:1; each ≥50,000 px²), `datePublished`/`dateModified` ISO 8601 with timezone, `author` with `url` or `sameAs` [V] |
| Event | One page per event | Requires `name`, `startDate`, `location`; physical events only [V] |
| VideoObject | Page where the video plays | Requires `name`, `thumbnailUrl`, `uploadDate`; recommended `description`, `duration` (ISO 8601), `embedUrl` (the player URL), `contentUrl` if the file is self-hosted [V]. A click-to-load facade may delay or prevent Google seeing the player; keep the markup and a real thumbnail on the page [U] |
| Product/Offer, Review | Real products, genuine reviews | Fake or undisclosed incentivised reviews barred since 2026-07-24 [V]. Reviews a business shows about itself (`aggregateRating` on its own LocalBusiness or Organization) earn no review stars; leave that markup out [V] |

- **Gone from Google**: FAQ rich results stopped appearing on 2026-05-07 (docs removed 2026-06-15) [V]; HowTo is absent from the gallery [V]; several others (course info, estimated salary, learning video, vehicle listing, practice problem) were removed in 2025–26 [V]. Existing markup is harmless [V]; adding FAQPage for other consumers has unproven benefit [U] and is acceptable only for a visible on-page FAQ. Don't add new FAQPage or HowTo for Google. Reflex.
- Favicon: `<link rel="icon">` in the home-page head, square, larger than 48×48 recommended, crawlable [V]. Reflex.
- **Validate**: Google's Rich Results Test for feature eligibility (one page per template), validator.schema.org for schema.org validity, then URL Inspection and Search Console enhancement reports after launch [V/S]. Check: `seo_check.py` parses JSON-LD and confirms `@context`/`@type`; eligibility needs the Rich Results Test (inspect).

## 8. Social sharing tags
- Required Open Graph: `og:title`, `og:type` (`website`, or `article` for posts), `og:image`, `og:url` (= canonical) [V]. Recommended: `og:description`, `og:site_name`, `og:locale`, `og:image:alt`, `og:image:width`/`height` [V].
- Image about 1200×630 (≈1.91:1) [V, Meta]; a changed image needs a new URL because scrapers cache by URL [V]. One 1200×630 JPG or PNG under 1 MB works across most apps including WhatsApp [U].
- `twitter:card` = `summary_large_image`; X falls back to OG tags; X's current card limits are undocumented [U].
- Scrapers don't run JS, so these tags live in server HTML [S]. Reflex. Check: `seo_check.py`.

## 9. Local search for service businesses
- **Google Business Profile**: eligible only if the business meets customers in person, at its premises or theirs; virtual offices are excluded [V]. Real-world business name with no keywords or taglines; precise address, never a PO box; service-area businesses hide the address and set a service area; a local phone number; as few, as specific, categories as possible; one profile per location [V].
- Local ranking rests on relevance, distance and prominence (links, review count and quality); you can't pay to rank [V]. Keep hours, special hours, photos current and reply to reviews [V]. Profile operations are the owner's; the site supplies consistent facts.
- **Reflex — NAP consistency**: identical name, address and phone in the footer or contact page, LocalBusiness JSON-LD, the profile and major directories [S]; Google does use address, phone and profile data as locale signals [V]. Citation-volume claims are [U].
- One location page per real location, with unique content, map, hours and LocalBusiness markup [S]. Near-duplicate "city pages" for places with no presence are doorway pages [V]. Floor (FL18) where a page claims a presence that does not exist; otherwise Reflex under the spam policy.
- WhatsApp, call and map links: `enquiries-consent.md`.

## 10. AI crawlers: the search-versus-training choice
Two kinds of crawler: **search/answer** crawlers that decide whether a site can be cited in an answer, and **training** crawlers that collect content for model training. Blocking a search crawler costs visibility; blocking a training crawler does not affect search inclusion [V per vendor docs below].

| Vendor | Search / answer | Training | User-initiated fetch |
|---|---|---|---|
| Google | Googlebot (also feeds AI Overviews, AI Mode) | `Google-Extended` (robots.txt token only; Gemini apps and other gen-AI products; no effect on Search or AI Overviews) | — |
| OpenAI | OAI-SearchBot | GPTBot | ChatGPT-User (may not follow robots.txt) |
| Anthropic | Claude-SearchBot | ClaudeBot | Claude-User |
| Perplexity | PerplexityBot (not used for training) | — | Perplexity-User (generally ignores robots.txt) |
| Microsoft | Bingbot | `__usage_ai-training` group, honoured from 2027-02-01 | — |

All rows [V] from each vendor's own page, read 2026-12. Anthropic's three bots honour robots.txt including `Crawl-delay`; Anthropic advises against IP blocking [V]. OpenAI and Perplexity say robots.txt changes take about 24 hours [V].

- **Reflex**: allow the search crawlers (Googlebot, Bingbot, OAI-SearchBot, Claude-SearchBot, PerplexityBot); always include the `Sitemap:` line [S].
- **The training choice belongs to the site owner** [S]. Never decide it. Ask, in plain words: "Do you want your pages used to train AI models? Allowing it may spread your reach; blocking it keeps your content out of future training but does not change search or AI-answer visibility." Record the answer in PRODUCT.md and write robots.txt to match.
- Opting out of Google's AI answers is a different control: the Search Console "Search generative AI features" setting (default: included), or `nosnippet`/`max-snippet`; `data-nosnippet` excludes a passage; `noindex` removes the page from everything [V]. `Google-Extended` does not do this [V].
- Bing AI grounding can be refused per page only (`ai-grounding:disallow`), and doing so sharply cuts AI-answer visibility [V]. Re-check Bing's and Google's AI-preference support after 2027-03-01 (Google plans IETF `__usage_ai-training` support in early 2027) [V].
- Pattern (training group shown both ways; the owner picks one):
```
# Search and answer crawlers: allowed
User-agent: *
Allow: /

# Training crawlers — OWNER'S CHOICE, recorded in PRODUCT.md
# Option A (allow): leave this block out.
# Option B (block):
User-agent: GPTBot
User-agent: ClaudeBot
User-agent: Google-Extended
User-agent: CCBot
User-agent: Applebot-Extended
User-agent: Meta-ExternalAgent
User-agent: Bytespider
Disallow: /

Sitemap: https://example.com/sitemap.xml
```
- **"Block all AI bots"**: confirm what the owner means before writing anything, because blocking the search and answer crawlers removes the site from AI answers and, for Googlebot or Bingbot, from search itself. Offer three levels: training only (the block above), training plus answer crawlers (add OAI-SearchBot, Claude-SearchBot, PerplexityBot), or everything except Googlebot and Bingbot. Say plainly that user-initiated fetchers (ChatGPT-User, Perplexity-User) may ignore robots.txt, and that robots.txt is a request, not a lock [V per vendor docs]. On Cloudflare the owner can also turn on its AI crawler controls in the dashboard (owner action; it can block more than robots.txt lists) [S].

Check: `seo_check.py` reports the robots.txt policy for each crawler in its own list (the names in the table plus the extra training bots above) so the owner sees it; it never judges the training choice.

## 11. Search Console and Bing Webmaster Tools
**Google Search Console** (at launch; details in `launch.md`):
1. Verify a Domain property by DNS — it covers http, https and all subdomains [V/S].
2. Submit the sitemap; check Page Indexing; run URL Inspection with a live test on key pages [V].
3. Watch Performance, including the generative-AI report (AI Mode traffic is counted in totals) [V]; check Core Web Vitals, Manual Actions and Security Issues; leave email alerts on [V].
4. Confirm the "Search generative AI features" setting matches the owner's choice [V].

**Bing Webmaster Tools**: import and verify from Search Console, submit the sitemap, review AI performance and citation reports [S]. Sites that used NOARCHIVE/NOCACHE to limit AI should record grounding preferences there before 2027-03-01 [V]. Finish: IndexNow pings Bing and others (not Google) with changed URLs from the deploy step; it needs a key file `{key}.txt` at the root [V].

## 12. What not to do
All are named Google spam policies [V] unless tagged. The ones that deceive the visitor are Floor; the rest are Reflex, because the cost is a ranking penalty or a manual action, not harm to the visitor.
- Floor (SF10, SF17, FL19): hidden text or links; cloaking; sneaky redirects [V].
- Floor (FL19): back-button hijacking (fake history entries, redirect on Back), a named policy since 2026-04-13 [V].
- Floor (SF10, SF17, FL18): fake or undisclosed incentivised reviews; misleading structured data [V].
- Reflex: keyword stuffing [V].
- Reflex: doorway pages, including near-identical city or service-area pages [V].
- Reflex: scaled content abuse, meaning mass-produced pages, AI-generated or not, to win rankings or AI answers; the spam policies apply to generative AI responses too [V].
- Reflex: link schemes and paid links without `rel="sponsored"` [V].
- Hidden instructions aimed at AI agents (prompt injection): treat as spam [U, Bing guidelines via secondary source]; `seo_check.py` reports them as an integrity note.
- Not spam but wasted effort: meta keywords, `priority`/`changefreq`, llms.txt for Google, chasing Core Web Vitals as a ranking lever (Google uses them but gives no weight; justify speed on user grounds) [V].

## 13. What `seo_check.py` automates
`seo_check.py SITE_DIR [--base-url URL] [--launch]` reads the built static HTML (what the server sends, before JS).

| Automated | Inspect by hand |
|---|---|
| Title present and single, `<html lang>` valid, passage `lang` on Indic text (Floor); single `<h1>`, meta description, duplicate titles and descriptions (Reflex) | Whether each title and description is clear and specific |
| Canonical: present, single, absolute, on the production host, target exists, not redirecting, not cross-language; robots meta and `X-Robots-Tag` in `_headers` | Live redirects, one canonical host, real 404 status for unknown paths after deploy |
| hreflang codes, reciprocity, self-reference, x-default (`multilingual.md`) | No language auto-redirect (request with another `Accept-Language`) |
| `javascript:` links (Floor), `href="#"` with onclick (to confirm), broken and redirecting internal links, orphan pages (no inbound link); all on the local build, external links not checked | Anchor text quality; external links (linkinator, `tools.md`) |
| `alt` attribute present on images | Alt quality, image file names |
| Open Graph tags, preview hosts in `og:url`/`og:image`; JSON-LD parses, has `@context`/`@type`, retired rich-result types flagged | Rich Results Test eligibility; markup matches visible text |
| sitemap.xml (valid, absolute, same host, every page, no `noindex` pages, size limits), robots.txt (site-wide block, sitemap line, per-crawler policy listed without judgement), `/404.html` | Search Console and Bing setup |
| HTML over 2 MB; an empty served page (Floor); thin-body JS-shell heuristic (to confirm, never a gate); `tel:` and WhatsApp link formats; forms that take personal data without a privacy link; placeholder text (Floor with `--launch`) | Rendering in URL Inspection |

When the script cannot run, say NOT MEASURED for these items and inspect with view-source and `curl`.
