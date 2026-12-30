# Site floor and defaults

Last reviewed: 2026-12. Lists the website rules that never ship broken (SF1–SF21) and the Reflex defaults that apply unless PRODUCT.md or DESIGN.md records a deliberate exception.

Read when starting a site, before launch, and when a check script reports a Floor failure. The shared floor FL1–FL24 (in app-design and design-review `references/floor.md`) still applies; these rules add what is specific to multi-page websites.

## Contents
1. How the tiers work here
2. Site Floor (SF1–SF21)
3. Reflex defaults
4. When a rule conflicts with a request

## 1. How the tiers work here
- **Floor**: must be fixed before launch; never traded for looks or speed of delivery. Floor rules win over DESIGN.md and over a client's preference. Where a Floor rule rests on an [U] fact it is not a gate; there are none below.
- **Reflex**: do it by default; skip only when PRODUCT.md or DESIGN.md records why.
- **Finish**: polish once Floor and Reflex are clean.
- A Floor marker in any other reference file is the detail of one rule here or of FL1–FL24, and names it, such as "Floor (SF8)". Anything a file marks Floor without naming an SF or FL rule is Reflex. Wider WCAG 2.2 AA conformance is judged by design-review's accessibility checklist, not gated here.
- Script exit codes follow the same rule: `seo_check.py`, `perf_check.py` and `page_inventory.py validate` exit 1 only on a measured Floor failure. A heuristic marked "to confirm" never fails a build.

## 2. Site Floor (SF1–SF21)
| ID | Rule | Tag | Check | Detail |
|---|---|---|---|---|
| SF1 | The HTML the server sends, before any script runs, holds `<html lang>`, `<title>`, the main body text and navigation as `<a href>` links to real URLs (never `javascript:`), and stays under 2 MB. Meta description, canonical, hreflang and the `<h1>`, where the page has them, are in that served HTML too, not added by script | [V] | `seo_check.py` (lang, title, empty page, `javascript:` links and page size are measured; a thin page or a missing description or h1 is Reflex or "to confirm"); view source on live pages | `search-and-ai.md` §3 |
| SF2 | Production is indexable and points only at production: no site-wide `noindex` (meta or `X-Robots-Tag`), the home page never `noindex`, no `Disallow: /` for `*` or Googlebot, no preview host (`*.pages.dev` and similar) in canonical, hreflang, `og:url`, `og:image`, robots.txt or the sitemap. The sitemap parses, stays within 50,000 URLs and 50 MB, and lists only built, indexable, non-redirecting production URLs | [V] | `seo_check.py` | `search-and-ai.md` §2, `launch.md` |
| SF3 | Unknown URLs return a real 404 (or 410), never a 200 "not found" page or the home page. On Cloudflare Pages a top-level `/404.html` must exist | [V] | `seo_check.py` (file); after deploy request a made-up path and read the status | `site-structure.md` §11, `launch.md` |
| SF4 | Each indexable page has exactly one non-empty `<title>` and at most one canonical, absolute, on the production host, pointing at a page that exists | [V] | `seo_check.py` | `search-and-ai.md` §2, §4 |
| SF5 | No broken internal links or resources in the build | [V] | `seo_check.py`; optional linkinator (`tools.md`) | `site-structure.md` §9 |
| SF6 | Multilingual: every language version has its own URL; no redirect by IP, cookie or `Accept-Language`; hreflang codes valid, reciprocal and self-referencing; canonical never points to another language | [V] | `seo_check.py` (hreflang, canonical); `curl` with another `Accept-Language` for redirects | `multilingual.md` |
| SF7 | `<html lang>` on every page, and `lang` on passages in another language or script (Sanskrit in Devanagari or IAST included) | [V] WCAG 3.1.1, 3.1.2 | `seo_check.py` (page tag valid; Indic passages measured); romanised passages inspected | `content-accessibility.md` §6 |
| SF8 | Every `<img>` has an `alt` attribute: meaningful for informative images, empty for decorative ones, naming the destination when it is a link's only content | [V] WCAG 1.1.1 | `seo_check.py` (presence); quality inspected | `content-accessibility.md` §2 |
| SF9 | Every enquiry route works: `tel:` with `+` and country code; WhatsApp `https://wa.me/` plus digits only, or a `wa.me/message/` or `wa.me/c/` link from WhatsApp Business; the same number site-wide; a form is never the only way to reach a person | [V] | `seo_check.py` (link formats; lists every number found so you can confirm one is used); inspect templates | `enquiries-consent.md` §2–3 |
| SF10 | Structured data parses, and says only what is visible on the page and true | [V] | `seo_check.py` (parsing); inspect content; Rich Results Test by hand | `search-and-ai.md` §7 |
| SF11 | The LCP (first content) image is never lazy-loaded | [V] | `perf_check.py` | `performance.md` §3 |
| SF12 | Every `<img>`, `<video>` and `<iframe>` reserves its space (width and height, or CSS `aspect-ratio`) | [V] | `perf_check.py` | `performance.md` §4 |
| SF13 | One Indic script is never split across several `unicode-range` font files, and a font that covers a script covers all of its core letters, never a partial subset | [V] | `perf_check.py` | `performance.md` §5, `multilingual.md` |
| SF14 | Nothing plays sound by itself: no `autoplay` without `muted` on video or audio, and no embed with `autoplay=1` unless it is also muted. Stricter than WCAG 1.4.2, which allows sound under 3 seconds or with a stop control; browsers block sound autoplay anyway, so it fails silently as well | [S] | `perf_check.py` (video, audio, embed URLs) | `content-accessibility.md` §5 |
| SF15 | Where consent is required, nothing non-essential (analytics, ads, embeds that set cookies) loads before the visitor chooses; reject is as easy as accept; no pre-ticked boxes; a footer link reopens the choice | [V] | design-review `deceptive_scan.py` (preselection, symmetry); a headless network check | `enquiries-consent.md` §9–10 |
| SF16 | A URL that changes or is retired gets one permanent redirect (301/308) to its closest live page; no chains; no blanket redirect to home | [V] permanent, [S] no chains | `page_inventory.py validate --site` (redirect targets, live rows with no built page); inspect `_redirects`; request each old URL | `launch.md` §10 |
| SF17 | Trust facts are real: addresses, registration numbers, team, clients, logos, project figures and reviews appear only when true and permitted. In drafts, a missing fact is a clearly labelled empty slot, never invented stand-in text; every slot is filled or removed before launch (FL18 applied to sites) | [S] | `seo_check.py --launch` (placeholder text); inspect | `site-structure.md` §12, `enquiries-consent.md` §8 |
| SF18 | A site that collects any personal data (forms, analytics, cookies) has a privacy notice that matches the tools actually used, linked from every footer and beside every form, and checked by someone qualified. A site that collects nothing needs no privacy notice | [S] | `seo_check.py` (a form that takes personal data with no privacy link is measured); `page_inventory.py validate` (page listed, Reflex); inspect content | `enquiries-consent.md` §11–12 |
| SF19 | Prerecorded video with speech has accurate captions; prerecorded audio has a transcript | [V] WCAG 1.2.1, 1.2.2 | inspect, plus a person | `content-accessibility.md` §4 |
| SF20 | Performance and search results are reported honestly: lab and field labelled, tool and date given, and anything that could not run written as NOT MEASURED with the reason (FL18) | [S] | inspect the report | `performance.md` §10 |
| SF21 | The page inventory is complete for every live page: unique ids and URLs, a valid status, template and parent, a purpose, a primary action, an owner, a title and a language; a home, contact and 404 page exist; every live row is built | [S] | `page_inventory.py validate --site` | `site-structure.md` §3 |

## 3. Reflex defaults
The short list; each file has the detail.
- Subfolder per language (`/ta/`, `/hi/`) with language names in their own script in the switcher, not flags (`multilingual.md`).
- Lowercase, hyphenated, extensionless URLs (native-script words are fine); one parent per page; depth three or less (`site-structure.md`).
- A page inventory with purpose, primary action, owner and review date for every page (`page_inventory.py`).
- Self-referencing canonical, unique title and description, Open Graph tags, sitemap listed in robots.txt (`search-and-ai.md`).
- Budgets from `performance.md` §2; `fetchpriority="high"` on the hero; AVIF or WebP with fallback; self-hosted woff2 with `font-display`; no render-blocking head scripts; facades for YouTube and maps.
- Front-loaded, plain-language content with real dates and authors where they matter (`web-content.md`).
- Contact routes in the header or footer of every page; short enquiry forms; a thank-you page that says what happens next (`enquiries-consent.md`).
- Hashed assets cached a year as immutable; HTML `no-cache` (`performance.md` §9).

## 4. When a rule conflicts with a request
- If asked to break a Floor rule (hide a broken page behind a 200, add a fake review, autoplay a video with sound), decline that element in one line, offer the compliant version, and carry on with the rest.
- AI crawler access, analytics provider, consent tool and whether to translate are the owner's decisions. Present the options with their trade-offs; never choose silently.
- Deploying, DNS changes, Search Console verification and anything published are the owner's actions. Prepare and check; do not publish.
