# NOTICE

This skill was written from scratch. No third-party SKILL.md, rule file or script was copied, vendored or executed. The projects below were read for ideas; every rule here is in our own words, and facts (thresholds, limits, dates) are cited to their primary sources where possible, with the date they were read (December 2026). Entries marked "unconfirmed" were used for ideas only, with no text taken.

If a passage or code is ever carried over substantially, add that project's licence text below and a change note (Apache-2.0 §4, MIT notice). None is at the time of writing.

`references/floor.md` is the shared floor of this skill family, the same file in every skill of the set.

## Skills and tools read for ideas

| Source | Licence | Ideas taken (re-expressed) |
|---|---|---|
| web-quality-skills, github.com/addyosmani/web-quality-skills | MIT | Keeping measured findings apart from hypotheses; grouping AI crawlers by job (search, training, user fetch). Stale points in it were not carried over. |
| WordPress.com connector skills (site SEO and AI search audit, page SEO, launch check, accessibility, images), read through the connector's docs tool | Not stated (service content) | "Not checked" as an honest state, never a pass or zero; evidence levels; launch checklist structure; image weight thresholds as a starting point. Used as-is on WordPress.com sites, not copied. |
| Chrome DevTools MCP agent guidance, chromium.googlesource.com devtools-frontend `for_agents` | Apache-2.0 (MCP repo); skills page unconfirmed | The LCP sub-part way of diagnosing a slow first paint. |
| Anthropic `webapp-testing` skill, github.com/anthropics/skills | Unconfirmed | Serving a build folder locally before automated checks. |
| claude-seo, github.com/AgricIDaniel/claude-seo; marketingskills, github.com/coreyhaines31/marketingskills | MIT | Read critically for coverage only (site architecture, local search, re-check over time). Nothing installed or run. |

## Standards, platform documentation and law (facts, not licensed text)
- Google Search Central (developers.google.com/search): crawling and indexing, robots.txt, sitemaps, canonicals, hreflang, JavaScript SEO, structured data and rich results (including the end of FAQ rich results), AI features and AI Overviews, Indexing API scope, Search Console API limits.
- web.dev and developer.chrome.com: Core Web Vitals thresholds and INP, LCP optimisation, image and font loading, Lighthouse 13 changes, PageSpeed Insights v5 and CrUX API.
- W3C: WCAG 2.2 and the WAI tutorials (images, tables, multimedia, language of parts), Internationalization guidance on language tags.
- Cloudflare Pages documentation: `_headers`, `_redirects`, serving and 404 behaviour, preview `noindex`, Web Analytics.
- GOV.UK Service Manual and style guide: titles, summaries, plain language and content upkeep.
- Nielsen Norman Group articles on reading on the web, navigation, about-us pages and site search.
- European Data Protection Board guidance on consent and cookie banners; the GDPR and ePrivacy Directive.
- India: Digital Personal Data Protection Act, 2023 and the DPDP Rules. Dates and duties are tagged unverified where only secondary sources were read; a qualified person checks any privacy notice.
- Crawler operators' own documentation (OpenAI, Anthropic, Google, Perplexity, Common Crawl and others) for user-agent names and purposes.
- npm and PyPI registry pages for tool versions and licences.

## Books (ideas, in our own words)
- Steve Krug, *Don't Make Me Think, Revisited*: the trunk test, scanning, navigation that answers "where am I".
- Jeremy Keith, *Resilient Web Design*: content and HTML first, the enquiry form working without JavaScript.
- Janice Redish, *Letting Go of the Words*: front-loading, conversations with the visitor, headings as questions.
- Louis Rosenfeld, Peter Morville and Jorge Arango, *Information Architecture*: organisation and labelling systems, inventories.
- Sara Wachter-Boettcher, *Content Everywhere*: content types with defined fields.
- Heydon Pickering, *Inclusive Components*, and Laura Kalbag, *Accessibility for Everyone*: content-level accessibility.
- Brad Frost, *Atomic Design*: templates versus pages.
