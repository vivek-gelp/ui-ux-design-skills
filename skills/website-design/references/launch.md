# Launch

Last reviewed: 2026-12. Describes the launch checklist for a static or mostly static multi-page site, with Cloudflare Pages specifics, redirects from an old site, search-engine set-up and monitoring after launch.

Read when a site is close to going live, when moving an existing site to new URLs or a new host, or when setting up checks after launch. WordPress.com sites use that connector's own launch skill for platform steps; this file still supplies the plan.

## Contents
1. Who does what
2. How to use the checklist
3. Content
4. Search
5. Performance
6. Accessibility
7. Legal and consent
8. Analytics
9. Hosting and domain on Cloudflare Pages
10. Redirects from an old site
11. Launch-day order
12. After launch

## 1. Who does what
- **The owner publishes.** Deploying to production, changing DNS, adding a custom domain, verifying Search Console or Bing ownership and submitting sitemaps are the owner's actions, or steps they approve one by one [S]. The skill prepares files, runs checks and hands over a list.
- Never deploy, change DNS or submit to a search engine as a side effect of a check [S].
- The skill reports each item as PASS, FAIL or NOT CHECKED with the reason. An item that could not be checked is never shown as passed (FL18) [S].

## 2. How to use the checklist
- Each row has a tier (**Floor** blocks launch; **Reflex** is done unless PRODUCT.md or DESIGN.md records otherwise; **Finish** is polish) and a check: a script, "inspect" (read the files or the live response), or "needs a human".
- "Live" checks run against the deployed production URL after the owner has deployed, for example with `curl -I` [S].
- Run the static scripts on the built output folder before deploy: `seo_check.py`, `perf_check.py`, `page_inventory.py validate`, then design-review's `review.py`, `axe_run.py` and `shoot.py`.

## 3. Content
| Item | Tier | Check |
|---|---|---|
| No placeholder text (lorem ipsum, "Coming soon", sample names) on any page, legal pages included [S] | Floor (SF17) | `seo_check.py --launch` (bracketed and TODO-style placeholders); inspect for sample names |
| Facts are the owner's: prices, phone numbers, addresses, hours, team names, client names, certifications (FL18) [S] | Floor (FL18) | needs a human |
| Every live row in the page inventory is built [S] | Floor (SF21) | `page_inventory.py validate --site dist/` |
| Nothing built is missing from the inventory [S] | Reflex | `page_inventory.py validate --site dist/` |
| Navigation and footer link only to live pages; no drafts or deleted pages [S] | Floor (SF5) | `seo_check.py` (broken internal links) |
| Name, address and phone match across the footer, contact page, structured data and Google Business Profile [S] | Reflex | `seo_check.py` (lists every number found); inspect |
| Enquiry form delivers to the right inbox: the owner sends a real test message and confirms it arrived [S] | Floor (SF9) | needs a human |
| Dates, prices and "last updated" lines are current [S] | Reflex | needs a human |
| A top-level `/404.html` exists [V] | Floor (SF3) | `seo_check.py` |
| The 404 page offers a way back to the main sections (wording: `site-structure.md` §11) [S] | Reflex | inspect |
| Every photo, illustration, icon set and font is owned, licensed or free to use, with any required credit shown [S] | Reflex | needs a human |

## 4. Search
Detail and reasons are in `search-and-ai.md`.

| Item | Tier | Check |
|---|---|---|
| No site-wide `noindex` and no `Disallow: /` for all agents or Googlebot in production [V] | Floor (SF2) | `seo_check.py` |
| `noindex` is not added in the HTML and removed later by JS; Google may never see the removal [V] | Floor (SF2) | `seo_check.py`, inspect |
| `robots.txt` has an absolute `Sitemap:` line on the production host and does not block CSS, JS or images [V] | Reflex | `seo_check.py` (Sitemap line); inspect (blocked assets) |
| `sitemap.xml` lists only absolute, canonical, extensionless https URLs that return 200 [V] | Floor (SF2) | `seo_check.py` |
| One absolute self-referencing canonical per indexable page, in `<head>` [V] | Reflex | `seo_check.py` |
| No preview or `*.pages.dev` URL in any canonical, sitemap, hreflang or Open Graph tag [V][S] | Floor (SF2) | `seo_check.py`, inspect |
| Unique title, description and one H1 per page [S] | Reflex | `seo_check.py` |
| Open Graph image on every template: `og:title`, `og:type`, `og:image`, `og:url`; image about 1200×630 [V] | Reflex | `seo_check.py` (title, description, image); inspect (type, url, image size) |
| Favicon linked from the home page, square, larger than 48 px recommended [V] | Reflex | inspect |
| Web app manifest only if the site is meant to be installable; otherwise a favicon and touch icon are enough [S] | Finish | inspect |
| Structured data parses; one page per template run through Google's Rich Results Test (no public API) [S] | Reflex | `seo_check.py`, needs a human for the test |
| HTML under 2 MB per page; Googlebot reads only the first 2 MB [V] | Floor (SF1) | `seo_check.py` |
| Main content present in the HTML before JS runs [V][S] | Floor (SF1) | `seo_check.py` (an empty served page is measured; a thin one is "to confirm") |
| AI crawler policy (training crawlers allowed or blocked) recorded as the owner's choice, never decided by the skill [S] | Reflex | inspect `robots.txt`, needs a human |

## 5. Performance
Detail is in `performance.md`.

| Item | Tier | Check |
|---|---|---|
| Hero image not lazy-loaded; all images, videos and iframes sized [V] | Floor (SF11, SF12) | `perf_check.py` |
| No Indic script split across `unicode-range` files or only partly covered [V] | Floor (SF13) | `perf_check.py` |
| Budgets met or exceptions recorded [S] | Reflex | `perf_check.py` |
| YouTube, maps and chat behind a facade [V][S] | Reflex | `perf_check.py` (YouTube and maps); inspect (chat widgets) |
| Hashed assets cached a year; HTML short or `no-cache`; no `no-store` on HTML [V] | Reflex | inspect `_headers`, live `curl -I` |
| Lab LCP ≤ 2.5 s and CLS ≤ 0.05 on mobile profile, or NOT MEASURED with reason [S] | Reflex | `perf_check.py --url` or Lighthouse CLI |

## 6. Accessibility
Detail is in `content-accessibility.md`; the shared floor applies throughout.

| Item | Tier | Check |
|---|---|---|
| axe finds no serious or critical issues on one page of each template [S] | Floor (FL1–FL12) | `axe_run.py` |
| Keyboard reaches every link, menu and form control with a visible focus ring (FL7) [S] | Floor (FL7) | `review.py`, needs a human for a full pass |
| `lang` on `<html>`, and on parts in another language [S] | Floor (SF7) | `seo_check.py`, inspect |
| Every `<img>` has an `alt` attribute, written for its purpose [S] | Floor (SF8) | `seo_check.py` (presence); inspect (quality) |
| Pages reflow at 320 px and survive 200% text [S] | Reflex | `shoot.py` |
| Videos with speech have captions; audio has a transcript that covers all the narration [V] | Floor (SF19) | inspect, plus a person |

## 7. Legal and consent
Detail, including India's DPDP Act and EU rules, is in `enquiries-consent.md`.

| Item | Tier | Check |
|---|---|---|
| A privacy notice exists if any personal data is collected, and every form that collects data links to it [S] | Floor (SF18) | `seo_check.py` (forms); inspect (notice content) |
| Nothing non-essential (analytics with identifiers, ad pixels, live YouTube) loads before consent where consent is needed [S] | Floor (SF15) | inspect, live browser run |
| If a banner is used, Accept and Reject are equally easy, and a footer link reopens the choice [S] | Floor (SF15) | design-review `deceptive_scan.py` (symmetry), inspect |
| Legal pages carry the owner's real entity name and contact; no template placeholders [S] | Floor (SF17) | needs a human |

## 8. Analytics
| Item | Tier | Check |
|---|---|---|
| Analytics loads on the production host only, not on previews or local builds [S] | Reflex | inspect, live check |
| The consent wiring actually blocks or allows tags as the banner says [S] | Floor (SF15, when consent is needed) | live browser run, needs a human |
| Lead events fire on a successful submit or a `tel:`/WhatsApp tap, not on a button press [S] | Reflex | live check, needs a human |
| If Speculation Rules prerender pages, analytics does not count a prerender as a visit [V] | Reflex | inspect |
| Cloudflare Web Analytics, if chosen: turned on in the Pages project; the script is injected at the next deploy and needs valid HTML [V] | Reflex | needs a human |
| Cloudflare Web Analytics is described as cookieless; confirm its consent position before relying on that [U] | Reflex | needs a human |

## 9. Hosting and domain on Cloudflare Pages
Pages behaviour below is from Cloudflare's own docs [V] unless tagged otherwise.

| Item | Tier | Check |
|---|---|---|
| **A top-level `/404.html` exists.** Without it, Pages serves the home page with status 200 for every unknown URL: site-wide soft 404s [V] | Floor (SF3) | `seo_check.py`; live: a random path returns 404 |
| Canonicals and sitemap URLs use the final, extensionless form; Pages redirects `/page.html` to `/page` and `/about/index.html` to `/about/` [V] | Floor (SF4, SF2) | `seo_check.py` |
| Internal links point at the final form too, not at a redirect [S] | Reflex | `seo_check.py` (link-redirects) |
| `_redirects` within limits: 2,000 static and 100 dynamic rules, 1,000 characters a line; the first matching rule wins [V]. Beyond that, use Bulk Redirects [V] | Floor (SF16) | inspect |
| `_headers` within limits: 100 rules, 2,000 characters a line; duplicate headers join with commas, so detach with `!` before resetting [V] | Reflex | inspect |
| If the site adds Pages Functions, set headers and redirects in code; `_headers` and `_redirects` do not apply to Functions responses [V] | Reflex | inspect |
| Custom domain attached and serving HTTPS (owner action) [S] | Floor (SF2) | needs a human; live `curl -I` |
| Basic security headers in `_headers` for `/*`: `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, and `Strict-Transport-Security` once HTTPS is settled on every host [S] | Reflex | live `curl -I` |
| One canonical host: `http://` to `https://`, and `www` to apex or the reverse, each in one 301 or 308 hop [V] | Floor (SF4) | live `curl -I` |
| The production `*.pages.dev` hostname does not compete with the custom domain; how best to redirect it is unconfirmed [U] | Reflex | live check |
| Preview deployments carry `X-Robots-Tag: noindex` automatically [V]; never link to them publicly | Reflex | live `curl -I` on a preview URL |
| A staging site that must stay private is password-protected, not just `noindex` [S] | Reflex | needs a human |
| No aggressive Cache Rules on HTML for a proxied custom domain; they can serve stale pages after a deploy [V] | Reflex | needs a human (dashboard) |
| Default security headers kept (`X-Content-Type-Options: nosniff`, a strict referrer policy) [V] | Reflex | live `curl -I` |

## 10. Redirects from an old site
Skip only for a brand-new domain.
- **Floor (SF16): map every old URL.** Collect them from the old sitemap, the old site's crawl, Search Console's pages report and analytics landing pages [S]. Record each in a two-column map with its new home.
- **Floor (SF16): permanent server redirects**, 301 or 308, to the most relevant new page [V]. Temporary codes (302, 303, 307) do not pass the canonical choice [V].
- **Floor (SF16): no blanket redirect to the home page.** A dead URL with no real replacement returns 404 or 410; redirecting everything home is treated as a soft 404 [S].
- **Floor (SF16): no chains**; each old URL goes straight to its final address [S]. **Reflex:** update internal links so they never point at a redirect [S].
- **Reflex:** prefer `_redirects` over meta refresh or JS redirects; a JS redirect works only if the page renders [V].
- **Reflex:** keep redirects in place for the long term, at least a year by practitioner advice [U].
- Check after deploy: request every old URL and confirm one hop to a 200 page [S]. A local crawl with linkinator is optional; see `tools.md`.

## 11. Launch-day order
1. Run all static checks on the final build; fix every Floor failure [S].
2. Remove staging `noindex` and any `Disallow: /`; rebuild and recheck [S].
3. **Owner** deploys to production and attaches the domain, or approves each step [S].
4. Live checks: random-path 404, host redirects in one hop, `robots.txt`, `sitemap.xml`, cache and security headers, an old-URL sample [S].
5. **Owner** verifies Google Search Console, preferably as a Domain property through a DNS record, which covers http, https and all subdomains [V][S]. Submit the sitemap; run URL Inspection with a live test on the key pages [V].
6. **Owner** checks the Search Console "Search generative AI features" setting matches their choice; the default is included [V].
7. **Owner** adds the site to Bing Webmaster Tools, which can import a verified Search Console site, and submits the sitemap there [S].
8. **Finish:** IndexNow notifies Bing and some other engines of changed URLs; it needs a key file at the root and does not reach Google [V]. Never use Google's Indexing API for ordinary pages; it is only for job postings and livestreams [V].
9. If the site ever used NOARCHIVE or NOCACHE, record Bing's new grounding preferences before 2027-03-01 [V].
10. Give the owner the list of items marked NOT CHECKED or needs a human [S].

## 12. After launch
| When | Item | Check |
|---|---|---|
| First week | Page indexing report and URL Inspection show key pages indexed; Search Console email alerts left on [V] | needs a human |
| First week | Enquiries arriving; analytics events recording [S] | needs a human |
| Monthly | Broken links rechecked: internal on the build, external on the live site [S] | `seo_check.py` (internal, on the deployed folder); linkinator for external links (`tools.md`) |
| Monthly | Re-run of the static checks on the deployed build [S] | `seo_check.py`, `perf_check.py` (local files; live checks by `curl` or Lighthouse) |
| Continuous | Uptime monitoring by a service the owner chooses [S] | needs a human |
| After about 28 days of traffic | CrUX field data and the Search Console Core Web Vitals report, if the site has enough visitors [V][S] | PSI or CrUX API with a key; else NOT MEASURED |
| After field data | Revisit budgets; stop optimising if p75 is good with margin [S] | inspect |
| Ongoing | Manual Actions and Security Issues reports clear [V] | needs a human |
| Ongoing | Redirect map kept; new moves added to it [S] | inspect |
