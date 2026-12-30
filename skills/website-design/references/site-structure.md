# Site structure

Last reviewed: 2026-12. Describes how to decide which pages a multi-page website needs, how they are grouped, named, linked and addressed, and what each page type must contain.

Read when planning a new site, restructuring an existing one, adding a section or page type, or checking navigation, URLs, breadcrumbs, search, the 404 page or the footer.

## Contents
1. Where this file stops
2. Decide which pages the site needs
3. The page inventory
4. Grouping and labelling
5. Navigation
6. URL design
7. Page templates by type
8. Breadcrumbs
9. Internal linking and orphan pages
10. Site search
11. The 404 page and moved pages
12. Trust pages and footer facts
13. What the scripts check

## 1. Where this file stops
- A single landing, marketing, pricing or investor page is design-directions' job end to end (look, structure and copy; see its `references/persuade-pages.md`). When the home page is such a page, design-directions writes it and this file only fits it into the site: its inventory row, its place in the nav and footer, links out to every hub, and the tags and launch steps in `search-and-ai.md` and `launch.md`. [S]
- Web apps, dashboards and signed-in screens are app-design's (`references/platform-web-shell.md`). Microcopy, including the 404 page's wording, is app-design's too. [S]
- Language prefixes, hreflang and the language switcher are in `multilingual.md`; enquiry forms, WhatsApp, call and map links in `enquiries-consent.md`; reading copy in `web-content.md`.

## 2. Decide which pages the site needs
Start from what visitors come to do, not from a competitor's menu. Each page must answer one visitor question and offer one next step; if two pages answer the same question, merge them. [S]

| Site type | Usual pages | Notes |
|---|---|---|
| Services or company (often under ~30 pages) | Home; Services hub plus one page per service; Projects hub plus one page per case study; About; Team (optional); Contact; Privacy; Terms if anything is sold or booked; 404 | One location page per real office or site only; near-duplicate "city pages" for places with no presence are doorway spam [V] |
| Project or product site (several pages) | Home (often a Persuade page: design-directions); How it works or Features; one page per use case; Pricing (design-directions); Help or Docs; News or Changelog; About; Contact; legal pages | Keep the product's own app out of this tree; link to its sign-in from utility nav [S] |
| Content site or blog | Home; article template; topic or category hubs; author pages; archive listing; About; Contact; legal; search once the archive is large (section 10) | Topics are the primary grouping, not dates [S] |
| Documentation | Docs home; Getting started; task guides; reference pages; Changelog; search | One task or one reference topic per page; every page dated (see `web-content.md` §8) [S] |
| Multilingual | The same tree per language, but only pages that really exist in that language | Translate on evidence of need, such as enquiries or searches in that language [V]; patterns in `multilingual.md` |
| Nonprofit or giving | Home stating the mission; programme pages; Donate; how funds are used; About with registration details; Contact | In NN/g's 2009 donation study only 4% of sites said how donations are used and 17% of users could not find where to give [V] |

- Skip formal card sorting when the site is a handful of conventional sections (Services, Work, About, Contact). [S]
- Draw the sitemap and agree it before any visual design; structure is cheap to change only on paper. [S]

## 3. The page inventory
One row per page in `templates/page-inventory.csv`; `scripts/page_inventory.py scaffold` starts it and `page_inventory.py validate` checks it. The template's header row is authoritative; the columns below are the ones that carry rules. [S]

| Column | What it holds | Rule |
|---|---|---|
| `id` | Stable key, such as `svc-rooftop` | Survives URL changes [S] |
| `url` | `/services/rooftop-solar` | Section 6 rules [V] |
| `title` | Page title | Unique site-wide; about 65 characters as guidance [S] |
| `purpose` | The visitor question the page answers | Empty is a fail: a page with no question has no job [S] |
| `audience` | Who it is for | Informs copy; never the primary nav (section 4) [V] |
| `primary_action` | The one next step | Must map to a real link or form [S] |
| `template` | One of the types in section 7 | Drives the required blocks [S] |
| `parent_id` | One canonical parent | Feeds breadcrumbs, URL and orphan checks [V] |
| `nav_location` | header, footer, hub, none | `none` with no inbound links is an orphan [S] |
| `owner`, `review_by` | Named role or person; ISO date | Required on live pages; see `web-content.md` §11 [S] |
| `status`, `redirect_to` | planned, draft, live, withdrawn, redirected | `planned` rows are intentions, not pages, and are never built or linked; `redirected` needs a target [S] |
| `lang` | `en`, `ta`, `hi` … | Must match the page's `<html lang>` [S] |

- On a rebuild, add an audit decision per row: keep, update or remove (NN/g), plus merge and redirect as explicit outcomes. [V keep/update/remove; S merge/redirect]
- A one-off landing or campaign page still gets a row and a parent, even when design-directions builds it. [S]

## 4. Grouping and labelling
- Every page has exactly one place in the hierarchy, however many pages link to it. **Reflex** [V]
- Primary grouping by topic or task. Audience sections ("For homeowners") fail as primary nav: people fit several groups or none and cannot tell whether a section is about them or for them. Use them only as secondary entry points that link to shared pages rather than copy them. **Reflex** [V]
- Exact schemes (A–Z, by date, by place) suit lookups of known items, such as events by date. [S]
- Neither very flat nor very deep: group long flat lists visually instead of adding levels, and give deep sections an intermediate hub page. There is no universal items-per-level number. [V]
- Labels in the visitor's own words, taken from searches, enquiries and calls; most informative word first; sibling labels clearly distinct. Keep a short list of preferred terms and words not to use. **Reflex** [V labels; U controlled vocabulary]
- Avoid vague labels such as "Resources", "Solutions", "Explore". [V for "Resources"; S others]
- When a top-level label is unusual or the team keeps arguing about where something lives, run a short remote tree test (text-only tree, tasks worded without the labels, measure success and first click) with 5–8 people. [V method; S group size for small sites]

## 5. Navigation
Header
- On desktop, show the nav links; do not hide them behind a menu icon. Hidden nav is used less and found more slowly. **Reflex** [V]
- No fixed item count exists ("7±2" is not a navigation rule) [V]. Working default: 4–7 top-level items that fit on one line at desktop width without wrapping. [U]
- The site's main call to action (Contact, Book a visit, Donate) sits in the header styled as a button, separate from the nav items. [S]
- Utility links (language, search, phone, sign-in to a product) sit top right, lighter than the main nav, and repeat in the footer. [S; footer repeat V]

Phones
- A labelled "Menu" button at the top is accepted; keep the one or two top tasks (call, WhatsApp, Donate) visible outside it. [V labelled button; S top tasks]
- Bottom tab bars are an app pattern (app-design); a content site uses the header menu. [S]

Mega menus and sticky headers
- Most sites under about 40 pages need a simple dropdown or a hub page, not a mega menu. [S] When one is justified: labelled groups, everything visible without scrolling, each link once, no search hidden inside, hover with a short intent delay, and every top-level item also linking to a plain page that lists its children. [V]
- Sticky header only if visitors need nav or search often mid-page; keep it short and opaque; hiding on scroll down and showing on scroll up is acceptable on phones. Avoid it on long reading pages. [V]
- With a sticky header, set `scroll-padding-top` so anchors and focused elements are not covered (FL7). **Floor (FL7)** [V]

Footer as second navigation
- Minimum: a contact link (SF9), a privacy link wherever personal data is collected (SF18), and a terms link only where something is sold, booked or subscribed to. **Reflex** for the layout [V]
- On long pages add a doormat: the main sections and their first-level children, grouped under headings. List every page only when the site has about 25 pages or fewer. [V]
- No tiny or low-contrast footer text (FL1, FL3); no collapsed accordions on desktop. [V]
- Legal entity name, address and registration details belong here (section 12). [S]

Trunk test
- Dropped on any page, a visitor can tell which site it is, what the page is, the main sections, where this page sits and how to search. Check a sample of deep pages, not only the home page. **Reflex** [S]

In-page contents lists and the language switcher are covered in `web-content.md` §8 and `multilingual.md`.

## 6. URL design
- Lowercase words separated by hyphens; no underscores, run-together words, IDs, file extensions (`.html`, `.php`), technology names, author names or status words ("new", "draft", "old"). **Reflex** for all of these: they help people read and share URLs, but a capital letter or underscore breaks nothing. Native-script words (Tamil, Devanagari) are fine as slugs; percent-encoding happens on the wire. A space, `?` or `#` in a path is a real fault. [S] `page_inventory.py`, `seo_check.py`
- URLs are case-sensitive; if the server accepts other casings, redirect them to the lowercase one. [V]
- Name the URL after what the visitor wants, not the current programme or product name, and keep it shallow (one or two segments) so a reorganisation does not break it. [V naming; S depth]
- Slug from the page's short title, about 3–5 words, not the full H1. [U]
- No dates in evergreen pages (services, guides); a year only to tell recurring items apart (`/annual-report-2026`); dates acceptable in news archives. Sources disagree here: the W3C favours dates because they never change. [U]
- Few query parameters, no session IDs, and never change page content through `#fragments` or `#!` routing. [V]
- Localised words, including Tamil or Devanagari, are allowed if UTF-8 and percent-encoded in links; choose one convention per site. [V; convention S] Language prefixes: `multilingual.md`.
- Internal links are root-relative (`/services/solar`), not `../solar`. [V]
- Use the same URL form (host, slash, case) in internal links, canonical tags and the sitemap (`search-and-ai.md`). [V]
- Every URL change ships with a permanent (301 or 308) redirect from the old address, kept in a redirect map in the repo; no chains. **Floor (SF16)** for redirecting live URLs that change [V permanence; S map and chains]

## 7. Page templates by type
Each template states the visitor's question and its required blocks. Copy for informational blocks follows `web-content.md`; persuasive sections follow design-directions.

| Template | Visitor question | Required blocks | Tag |
|---|---|---|---|
| Home (when not a Persuade page) | What is this, for whom, what can I do here? | Logo top left; one line saying what is offered; real examples of the work; top tasks prominent; descriptive links to every hub; no autoplay carousel | [V] |
| Section hub | What is in here? | Short intro; each child as a described link or card; no "coming soon" dead ends | [V hub; S rest] |
| Service detail | What exactly is it, for whom, what does it cost, how does it work? | Plain description; who it suits and who it does not; price level or what drives cost; steps; real proof linked to case studies; one next step | [V price; S rest] |
| Project or case study | Did they solve a problem like mine? | Client or context (named only with permission); problem; what was done; result with period and source; real photos; link to the related service | [S] |
| About | Can I trust them? | What they do in plain words; history; leadership; location and contact; registration details | [V] |
| Team | Who will I deal with? | Real photos, names, roles, one line of relevance each; consistent crop; no stock photos | [S] |
| Contact | How do I reach a person and how fast? | Several channels; hours with time zone; expected reply time; address and map for physical places (`enquiries-consent.md`) | [V channels; S rest] |
| Location | Can I get there and when is it open? | Copyable address; map link; hours including holidays; phone; access notes | [S] |
| Article or blog post | Is this worth my time, current, and who wrote it? | H1; summary; author; published and updated dates; contents list when long; related links in the text; one end action | [S; dates V] |
| Docs page | How do I do this, or what does this setting do? | Title naming the task or item; prerequisites; numbered steps or reference table; expected result; updated date; previous and next links in docs order | [S] |
| Category or listing | Which of these do I want? | Intro; items with title, summary and date or type; pagination with real URLs; empty state copy from app-design | [S] |
| Resource or download | What is it, how big, how current? | Description page; file type and size in the link text; date or version; an HTML version where possible | [V] |
| Event | What, when, where, how do I register? | Date, start and end time with time zone; address and map or online details; cost; registration and deadline; past events marked as past, not deleted | [S] |
| Donate | What will my money do, is it safe, how do I give? | Mission; how funds are used; tax receipt details where the organisation really holds them (80G in India) [U]; the form itself is consumer-app-ux's | [V mission; S rest] |
| Legal (privacy, terms, refunds) | What are my rights and their obligations? | Privacy only when personal data is collected; terms only when something is sold, booked or subscribed to; linked from every footer; dated; plain summary at the top (privacy content: `enquiries-consent.md`) | [S] |
| Search results | Did the site find what I meant? | Editable box holding the query; result count; title, snippet and type or date per result; useful zero-results state | [S] |
| 404 | Where do I go now? | Section 11 | [V] |
| Landing (Persuade page) | Is this for me, and what do I do next? | Structure, copy and look come from design-directions; this skill adds it to the inventory, nav, sitemap, tags and budgets | [S] |
| Lesson or course page | What will I learn, how long, and what comes next? | H1 naming the lesson; level and length; the lesson itself (video or audio with captions and transcript, SF19); previous and next lesson links; course outline link; any practice material | [S] |
| Course hub | What does the course cover and where do I start? | Who it is for; outline of lessons in order with length; start link; how lessons are added | [S] |
| Thanks (after an enquiry) | Did it work, and what happens now? | What was received; who replies and by when; another way to reach a person; `noindex` (`enquiries-consent.md` §6); wording from app-design | [S] |

## 8. Breadcrumbs
- Use them when the site is three or more levels deep; skip them on one- or two-level sites and on linear flows. [V]
- They show the hierarchy, not the visitor's history, and follow the page's one canonical parent chain (`parent_id`). [V]
- Start with Home; link only real pages; current page last and not linked; ">" or "/" separator; place below the global nav. On phones do not wrap or shrink the text; showing only the parent is acceptable. [V]
- Markup: `nav` with `aria-label="Breadcrumb"`, an ordered list, `aria-current="page"` on the last item, and BreadcrumbList structured data matching the visible trail (`search-and-ai.md`). [S markup; V structured data]

## 9. Internal linking and orphan pages
- Every published page is linked from the nav, a hub or at least one related page with a real `<a href>`. Search engines reliably follow only real links, and pages nobody links to are rarely found. **Reflex** [V] `seo_check.py` (built pages no other page links to); `page_inventory.py validate` (nav location and parent)
- Link in context, to the specific page, rather than in a "Further reading" heap at the end. [V]
- Same destination, same link text; different destination, different text (link text rules: `content-accessibility.md`). [V]
- Each hub links to all its children, and each child links back to its hub. [S]

## 10. Site search
- No page-count threshold exists [V]. A site under about 50 pages with clear nav rarely needs search [U]; a content site with an archive of articles, videos or episodes does. [S]
- When present: a visible input box (not only an icon) on every page, top right, wide enough for a typical query, searching the whole site by default; no advanced search on the home page. Tune results for the commonest queries from the logs. **Reflex** [V]
- On a static host, a build-time index (Pagefind or similar) avoids a server; treat any specific tool as optional. [U]
- Results page blocks are in section 7.

## 11. The 404 page and moved pages
- Unknown URLs return HTTP 404 (or 410 for deliberately removed content), never a 200 "not found" page, which search engines treat as a soft 404. **Floor (SF3)** [S, supported by Google's JavaScript SEO page] `seo_check.py` (checks `404.html` exists); after deploy, request a made-up path with `curl -I` and read the status
- Keep the normal header and footer; say plainly that the page was not found; offer next steps (check the address, the home page, search, the top hubs); make the main link keyboard reachable. Do not reuse the page for maintenance or form errors. [V] Wording: a heading such as "Page not found", one sentence saying the address may be mistyped or the page may have moved, then the links above; no jokes that hide the message. Tone and error-message style: app-design `references/microcopy.md`.
- Do not redirect every dead URL to the home page; redirect only to a genuine replacement. [S]
- Watch 404s after launch and add redirects for pages that moved (`launch.md`). [S]

## 12. Trust pages and footer facts
- Offer "about" information at four depths: a line on the home page, an About summary, sub-pages, and footer links. Visitors also check outside sources, so link to real third-party profiles. [V]
- Footer or About page carries the legal entity name, physical address and, for Indian businesses, the registration numbers that really apply (CIN or LLPIN, GSTIN; 80G and 12A for charities). Show only numbers the business actually holds; never invent or guess one (FL18). [S; India specifics U]
- Name, address and phone are identical on the website, in LocalBusiness markup and in the Google Business Profile (`search-and-ai.md`). [V locale signals; S consistency]
- Keep phone, email, WhatsApp and address in the same place and order on every page. [S] Channel details: `enquiries-consent.md`.
- Team photos, client names, logos, awards and addresses appear only when real and permitted; until supplied, leave a clearly marked empty slot in drafts, never stand-in text, and fill or remove every slot before launch. **Floor (SF17, FL18)** [S]

## 13. What the scripts check
| Check | Tool |
|---|---|
| Inventory columns filled on live pages; one parent; redirect targets; orphans by `nav_location` | `page_inventory.py validate` |
| URL shape (case, `.html`), broken internal links, `<a href>` links, orphans with no inbound link, pages missing from the sitemap, `404.html` present | `seo_check.py` |
| Real 404 status for an unknown path after deploy | live `curl -I` (soft 404 cannot be seen in files) |
| Breadcrumb markup and keyboard path through menus | design-review `axe_run.py`, `review.py` |
| Desktop header shows nav links; header fits one line; phone menu labelled | design-review `shoot.py`, then inspect |
| Template blocks present; labels in visitors' words; trunk test | inspect |
