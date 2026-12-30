# Site performance

Last reviewed: 2026-12. Describes Core Web Vitals, page budgets and the techniques that keep a static or mostly static multi-page site fast on mid-range and budget Android phones over Indian mobile networks.

Read when setting budgets for a new site, choosing hero media, fonts (above all Indic web fonts), embeds or third-party scripts, writing `_headers` for Cloudflare Pages, or measuring and reporting speed. The look itself belongs to design-directions; web-app performance belongs to app-design.

## Contents
1. Core Web Vitals
2. Budgets for Indian mobile
3. The LCP element
4. Images
5. Fonts, including Indic scripts
6. JavaScript and third parties
7. Embeds and video
8. CSS
9. Caching and hosting on Cloudflare Pages
10. Measuring and reporting
11. What perf_check.py automates

## 1. Core Web Vitals
| Metric | Measures | Good | Needs improvement | Poor |
|---|---|---|---|---|
| LCP, Largest Contentful Paint | loading | ≤ 2.5 s | 2.5–4.0 s | > 4.0 s |
| INP, Interaction to Next Paint | responsiveness | ≤ 200 ms | 200–500 ms | > 500 ms |
| CLS, Cumulative Layout Shift | visual stability | ≤ 0.1 | 0.1–0.25 | > 0.25 |

All thresholds [V].
- **Judged at the 75th percentile** of real page loads, mobile and desktop separately. A page passes only when all three are good at p75 [V].
- **INP replaced FID on 12 March 2024** [V]. Do not report FID; the current `web-vitals` library has no FID function [V].
- INP counts taps, clicks and key presses over the whole visit, not scrolling or hover [V]. CLS takes the worst burst of shifts (shifts under 1 s apart, burst capped at 5 s); shifts within 500 ms of a tap or key press do not count [V].
- **Field beats lab.** Field data (CrUX: real Chrome users over a rolling 28 days) is what counts; lab data (Lighthouse, one device, one network) is for finding causes [V]. Never present a lab number as the site's Core Web Vitals.
- **Ranking:** Google says Core Web Vitals feed its ranking systems, but there is no single page-experience signal and relevance comes first [V]. Justify speed work on visitors and enquiries, not as an SEO lever [S].
- Where brochure sites fail: LCP is the metric most sites miss [V]. For these sites, LCP and CLS are set by design choices (hero media, fonts, banners); INP is mostly put at risk by third-party scripts and heavy widgets [S].

## 2. Budgets for Indian mobile
Design for the p75 visitor, not the developer's phone on office Wi-Fi [S]. In India, round-trip time, network variability and budget Android CPUs usually bind harder than raw bandwidth [U]. Lighthouse's default mobile profile (150 ms RTT, 1.6 Mbps down, 750 Kbps up, 4× CPU slowdown) [V] is a reasonable pessimistic stand-in for that visitor [S]. One public 2026 baseline (a Galaxy A24-class phone on 9 Mbps / 100 ms) is known only from secondary summaries [U].

**Reflex budgets**, compressed transfer on first view. These are derived so that LCP ≤ 2.5 s is reachable on the baseline above [S]; they are starting points, never gates on their own. Revisit once field data arrives [S].

| Item | Service or nonprofit page | Article or docs page | Home page |
|---|---|---|---|
| HTML | ≤ 50 KB | ≤ 80 KB | ≤ 60 KB |
| CSS, all | ≤ 50 KB (inline critical ≤ 14 KB) | ≤ 50 KB | ≤ 60 KB |
| First-party JS | ≤ 50 KB | ≤ 50 KB | ≤ 100 KB |
| Third-party JS before interaction | ≤ 50 KB | ≤ 50 KB | ≤ 75 KB |
| Fonts, Latin only | ≤ 100 KB, ≤ 3 files | same | same |
| Fonts, bilingual with an Indic script | ≤ 200 KB, ≤ 4 files | same | same |
| LCP image, mobile variant | ≤ 100 KB | ≤ 100 KB | ≤ 150 KB |
| Everything above the fold | ≤ 400 KB | ≤ 400 KB | ≤ 500 KB |
| Whole page, lazy images included | ≤ 1 MB | ≤ 1.5 MB | ≤ 1.5 MB |
| Third-party origins at load | ≤ 3 | ≤ 3 | ≤ 4 |
| Requests at load | ≤ 30 | ≤ 40 | ≤ 40 |

All budget figures [S]. For scale: the median mobile page in 2025 weighed about 2.1 MB over 72 requests, with about 911 KB of images, 646 KB of JS and 122 KB of fonts [V]. A brochure site should sit far below that.
- The 14 KB inline-CSS figure follows the first-round-trip rule of thumb [S].
- If the site already has good p75 LCP with margin, stop squeezing [S].

## 3. The LCP element
- **Floor (SF11): never lazy-load the LCP image**, natively or with a script [V]. About one page in six still does [V]. `perf_check.py`
- **Reflex:** give the likely LCP image `fetchpriority="high"`; no more than one or two per page, or the hint stops helping [V]. Supported in current Chrome, Firefox and Safari [V]. `perf_check.py`
- **Reflex:** use `fetchpriority="low"` on early images that start hidden, such as later carousel slides [V].
- **Reflex:** make the hero discoverable in the HTML. Prefer a real `<img>` to a CSS background [S]; if the hero must live in CSS or be added by JS, preload it with high priority [V]. `perf_check.py` flags a CSS-only hero.
- **Reflex:** size the hero for the slot: rendered CSS width × device pixel ratio, capped near 2× [V], with `srcset`/`sizes` so phones never fetch the desktop file [V].
- **Finish:** a large headline is a cheaper LCP than a photo [S]. Letting the H1 be the mobile LCP element is a legitimate design choice to raise with design-directions.
- If a video is the LCP element, give it a poster, preload the poster with high priority and do not lazy-load the video [V].
- LCP time splits into server response, load delay, load time and render delay; both delays should be near zero [V]. Cut render delay by keeping synchronous scripts out of `<head>` and serving pre-built HTML [V]; cut server time with a CDN, few redirects and no cache-busting query strings [V].

```html
<img src="/img/hero-800.avif" srcset="/img/hero-480.avif 480w, /img/hero-800.avif 800w, /img/hero-1600.avif 1600w"
     sizes="(min-width: 60rem) 50vw, 100vw" width="1600" height="900" alt="…" fetchpriority="high">
```

## 4. Images
- **Floor (SF12): every `<img>`, `<video>` and `<iframe>` has `width` and `height`** (or CSS `aspect-ratio` reserving the space), with `width:100%; height:auto` in fluid layouts [V]. Unsized images cause CLS and can make lazy-loading fetch everything [V]. Most mobile pages still have one [V]. `perf_check.py`
- Keep one aspect ratio across `srcset` candidates; with art direction, put dimensions on each `<source>` [V].
- **Reflex:** `loading="lazy"` only below the first screen [V]. Lazy `<iframe>` works in all current engines [V].
- **Reflex:** `srcset` with `w` descriptors always comes with `sizes` [V]; without it the browser assumes full viewport width and over-downloads [S]. `perf_check.py`
- **Reflex: modern formats with a fallback.** `<picture>` with an AVIF `<source>`, then WebP, then a JPEG or PNG `<img>` [S]. AVIF is supported in all current major browsers, about 97% of global usage [V].
- Lossy for photos, lossless for line art and text; SVG for logos and icons [V][S]. Check quality by eye after compressing [V].
- Starting quality: AVIF about 50–60, WebP 75–80, JPEG 70–80, then tune by eye [U].
- Replace animated GIFs with `<video autoplay muted loop playsinline>` [V].
- `decoding="async"` matters only for very large images [V].
- Strip location data from photos before publishing [S].
- **Tooling, optional:** sharp (Node) or Pillow (Python) can resize, convert and strip metadata at build time [S]; see `tools.md`. Without either, report image sizes as found and list the conversions needed.

## 5. Fonts, including Indic scripts
Getting fonts: install with Fontsource (`npm install @fontsource/…`) and self-host the woff2 files; for glyph coverage and the Noto per-script fallback see app-design `references/localisation-india.md`.
- **Reflex: self-host on the site's own origin.** Since Chrome 86 the browser cache is partitioned per site, so a shared font CDN gives no head start [V]; self-hosting saves a connection [S]. Check the licence allows self-hosting and subsetting [V].
- **Reflex: woff2 only** [V]. `perf_check.py`
- **Reflex: declare `font-display` on every `@font-face`.** `optional` for body text (no swap shift; the font is skipped if late); `swap` for brand or display type, which must then arrive early [V]. Never `block` [S]. `perf_check.py`
- Put `@font-face` rules in inline CSS in `<head>` so fonts are found early; never inline the font files [V]. No `@import` for fonts [V].
- **Reflex: preload only the one or two critical files**, with `as="font"`, `type="font/woff2"` and `crossorigin` [V][S]. Preload ignores `unicode-range` and competes for bandwidth, so a preloaded file the page does not use is pure waste [V]. `perf_check.py`
- **Reflex: subset Latin** with `unicode-range` so a file loads only when its characters appear [V]. Glyph subsetting tools (glyphhanger, subfont) are optional [S].
- **Floor (SF13): never split one Indic script across several `unicode-range` files.** Splitting characters of one Indic script between subsets breaks syllable shaping [V]. Splitting by script (one Latin file plus one whole-Devanagari or whole-Tamil file) is fine [V]. `perf_check.py`
- **Indic weights are heavy.** Per weight, woff2, measured from Google Fonts on 2026-12-13 [V]:

| Face | Script file | Latin file |
|---|---|---|
| Noto Sans Tamil 400 | 14.6 KB | 10.7 KB |
| Noto Sans Devanagari 400 | 49.8 KB | 10.1 KB |
| Noto Sans Devanagari variable 100–900 | 120 KB | 25 KB |
| Mukta 400 | 99.4 KB | 20.5 KB |
| Tiro Devanagari Sanskrit 400 | 183.9 KB | 26.9 KB |
| Inter 400, for contrast | — | 23.7 KB |

  Other sources (Fontsource) may package these differently; check the actual files [S].
- **Reflex:** budget one or two weights per Indic face, and prefer static weights to a variable font unless several weights are used [V].
- A Sanskrit-oriented face with many conjuncts alone overruns the font budget. Use it for headings only with `swap`, over a Noto Devanagari 400 body [S]. Subsetting such a face is risky: keep whole conjunct sets and test shaping on real words before shipping [S].
- **Reflex: a system fallback in every stack**, and `system-ui` for body text where the brand allows [V]. Replace icon fonts with inline SVG [V].
- To cut swap shift for Latin text, a metric-matched fallback (`size-adjust`, `ascent-override`, `descent-override`, `line-gap-override`) works well [V]. For Indic text, system fonts differ widely by OS, so matching is approximate; `optional` plus reserved line heights is the safer route [U].

## 6. JavaScript and third parties
- **Reflex: ship less.** Most brochure sites need a small fraction of the median page's JS [S]. Core content, navigation and the enquiry form work without JS [S].
- **Reflex: no render-blocking scripts in `<head>`.** A `<script src>` there without `defer`, `async` or `type="module"` blocks rendering [V][S]. Default to `defer` for site scripts and `async` for independent third-party tags [V]. `perf_check.py`
- **Reflex: every third-party script earns its place**; remove before optimising [V]. Tag managers, chat widgets, consent managers, carousel libraries and heavy animation are the usual INP risks on these sites [S].
- `preconnect` only to one or two critical third-party origins (unused connections close after about 10 s); `dns-prefetch` for the rest [V].
- Long tasks over 50 ms that run during an interaction cause poor INP [V]; break them up with `scheduler.yield()` where supported, with a timeout fallback [V].
- **Reflex: keep the back/forward cache working.** No `unload` listeners (use `pagehide`), no `Cache-Control: no-store` on ordinary HTML, `beforeunload` only while a form holds unsaved input [V]. `perf_check.py` checks `_headers` and shipped JS.
- **Finish:** Speculation Rules can make the next page near-instant on Chromium; limit them to likely next pages, and keep analytics from counting a prerender [V]. On data-sensitive Indian audiences, prefer `prefetch` with `moderate` eagerness over `prerender` [U].

## 7. Embeds and video
- **Reflex: YouTube, Vimeo, maps and chat widgets load behind a facade**: a static look-alike that loads the real embed on tap [V][S]. A YouTube embed can add about 500 KB before anyone presses play [V]. The facade keeps its accessible name and reserves the embed's space [V].
- **Lighthouse 13 removed its facade audit with no replacement** [V], so this skill enforces it. `perf_check.py` flags live YouTube or Vimeo iframes.
- A facade that loads youtube-nocookie.com also avoids cookies before a tap [V][S]; consent detail is in `enquiries-consent.md`.
- At minimum, lazy-load any embed iframe below the first screen [V].
- Self-hosted video that does not autoplay: `poster` plus `preload="none"` [V]. Background video: `autoplay muted loop playsinline`, dimensions and a poster [V][S]. Captions belong in `content-accessibility.md`.
- `loading="lazy"` on `<video>` shipped in Chrome 148 only; harmless elsewhere, but do not rely on it [V].
- Long videos go on YouTube or a streaming host, not the static-site CDN [S].

## 8. CSS
- **Reflex: inline the critical CSS** for the first screen and load the rest without blocking [V]. Keep blocking stylesheets to two at most and about 50 KB compressed in total [S]. `perf_check.py`
- A stylesheet blocks rendering whenever its `media` matches; split print and wide-screen rules by media query [V].
- **Reflex: no whole framework for a handful of classes.** Ship only the CSS the site uses [S].
- Minify CSS and JS at build time [V].

## 9. Caching and hosting on Cloudflare Pages
What Pages already does, nothing to configure [V]: edge caching, ETag with 304 responses, compression (Zstandard on the Free plan, Brotli on Pro and Business, subject to the browser), `/page.html` redirected to `/page`, and HTML sent with `Cache-Control: public, max-age=0, must-revalidate`.
- **Reflex: hashed asset files cache for a year** with `public, max-age=31536000, immutable`; HTML stays short or `no-cache` so a deploy shows at once [V]. Unhashed assets must not get `immutable` [S].
- `_headers` limits: 100 rules, 2,000 characters a line [V]. All matching rules apply and duplicate headers are joined with commas, which corrupts `Cache-Control`; detach with `! Cache-Control` before setting it again [V]. `_headers` does not reach Pages Functions responses [V].
- Do not add aggressive Cache Rules for HTML on a proxied custom domain; they can serve stale pages after a deploy and interfere with Pages redirects [V]. Cache Rules for hashed assets are fine [V].
- Fonts and first-party scripts on the site's own origin avoid extra connection set-up [S].
- Whether new static projects should start on Workers static assets instead of Pages is open [U]; check Cloudflare's docs when setting up.

```text
/*
  Cache-Control: no-cache
/assets/*
  ! Cache-Control
  Cache-Control: public, max-age=31536000, immutable
```

## 10. Measuring and reporting
**Static checks first:** `perf_check.py SITE_DIR` reads the built files and needs no browser.

**Lab runs**, when a browser is available [S]:
- Lighthouse CLI (pin major version 13: its audit IDs changed) against the built site served locally, mobile form factor, default throttling [V]. Read the v13 insight audits (for example LCP phases, CLS culprits) for causes; do not cite pre-13 audit names [V].
- Or `perf_check.py --url` with Playwright: mobile viewport, throttled to the Lighthouse profile, observers registered before page scripts, no interaction before reading LCP [V][S]. CLS from the browser is Chromium-only [V].
- Run each page at least three times and take the median [S].
- Lab targets: LCP ≤ 2.5 s, CLS ≤ 0.05 (headroom), Total Blocking Time ≤ 200 ms as a stand-in for INP; LCP element is the intended hero or H1 [S].
- The Chrome DevTools MCP's Lighthouse audit has no performance category; use its traces for speed [V]. Its usage statistics are on by default, and its performance tools can send the URL to CrUX; turn both off for unlaunched or private sites [V].

**Field data**, for a deployed public URL:
- PageSpeed Insights API (runs Lighthouse 13 and returns CrUX data) and the CrUX API, each with a free Google API key [V]. Keyless PSI calls have failed from cloud machines, so treat a key as needed [S]. CrUX allows 150 queries a minute, covers 28 days and runs about two days behind [V].
- Small sites often have no CrUX data [S]; report "no field data yet", not a failure.

**Reporting rules**
- **Floor (FL18): if nothing could run, write NOT MEASURED** with the reason (no browser, no key, site not deployed, no field data). Never estimate or invent a number (FL18) [S].
- A rate-limit or network error is NOT MEASURED, never "slow" [S].
- Label every number lab or field, with device profile, tool version and date [S].

## 11. What perf_check.py automates
Static, from `SITE_DIR`: image bytes, dimensions and format; missing `width`/`height`; lazy-loading or missing `fetchpriority` on the first image; `srcset` without `sizes`; font files, sizes, format, `font-display` and preloads; Indic same-script `unicode-range` splits and partial coverage of a script; sound that plays by itself (video, audio, embeds); `_headers` limits and overlapping cache rules; render-blocking head scripts; third-party script and origin counts; live YouTube iframes without a facade; total page weight against section 2.
Live, optional with `--url`: lab LCP and CLS through Playwright or the PSI API; NOT MEASURED when neither is available.
Not automated, so "inspect": whether the LCP element is the intended one without a browser run, image quality by eye, Indic shaping on real words, and whether each third-party script is worth its cost.
