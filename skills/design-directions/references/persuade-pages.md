# Persuade-mode pages

Last reviewed: 2026-12

Read before designing a landing page, pricing page, product or app-store page, marketing site, or investor-facing page. Persuade mode allows more visual ambition than Operate, spent in one place, and has stricter honesty rules because it makes claims.

## Contents
1. What Persuade mode is
2. The one bold move
3. Real content only
4. Investor-facing and formal material
5. Structure
6. References and galleries
7. Web essentials that matter most here
8. Directions for Persuade pages

## 1. What Persuade mode is
| Mode | Surfaces | Ambition |
|---|---|---|
| Operate | Apps, dashboards, admin | Precision and restraint |
| **Persuade** | Landing, pricing, investor pages, store listings | **Bold in one place; subject-specific identity** |
| Read | Docs, articles, learning | Typography first |
| Experience | Celebrations, hero moments | Expressive motion and shape |
A product's marketing site is Persuade even when the product itself is Operate. Keep the two visually related (shared tokens, signature element) without forcing app density onto the page or page drama onto the app.

## 2. The one bold move
- Choose one place to be bold: a typographic statement, a product-led hero showing the real product, an unexpected but grounded colour, a striking real photograph, or a signature shape at scale.
- Everything else supports it: quiet type, restrained colour, generous space.
- Motion: if used, one hero moment (bounce 0.1–0.3 allowed there); reduced-motion variant required (FL10).
- Run the remove-the-name test: the bold move should only make sense for this subject.

## 3. Real content only
Floor (FL18):
- No invented metrics ("10,000+ users"), testimonials, reviews, ratings, customer logos, press quotes, team members or addresses.
- If real proof does not exist yet, design the page without a proof section, or with a clearly marked slot ("[Customer quote to be supplied]") that the user must fill before publishing.
- No fake urgency or scarcity (FL19): no countdowns without a real deadline, no "only 3 left" without real stock.
- Pricing shows the full price including fees from the first price shown; the free-trial end and renewal price are stated plainly.

## 4. Investor-facing and formal material
- Formal, professional register. Headings are descriptive and general ("Market", "Business model", "Use of funds", "Conditions precedent"), never rhetorical or colloquial ("What has to be true", "Why now?!").
- Headings name the topic, not one figure ("Revenue" rather than "Revenue grows to 40 crore").
- Every number is sourced from material the user supplied; nothing estimated is shown as fact. Projections are labelled as projections.
- Charts: action titles that state the finding, direct labels, honest axes (bars start at zero). Use a chart skill for construction if one is installed.
- A slide deck is a different artifact: if a deck is wanted, this skill supplies the direction and tokens; the deck itself is built with the environment's slides tooling.

## 5. Structure
- Lead with what it is and who it is for in one sentence, then the primary call to action, named with a verb ("Book a site survey", "Download the app").
- One primary action per section; the same primary action throughout the page.
- Sections in the order a sceptical reader asks questions: what, for whom, how it works, proof (real), price, what happens next, contact.
- Body text 600–800 px wide; line length 45–75 characters.
- Avoid the template trim: a tracked all-caps eyebrow, a middle-dot meta line and an arrow-suffixed button together; identical three-up icon cards; everything centred.

## 6. References and galleries
- Galleries of visual work (portfolio and landing-page showcases) are for mood only. Many entries are unshippable concepts and a source of the generic look. Never take patterns from them, and never copy a page.
- For structure and conventions, look at shipped pages in the same market.
- Never clone a real brand's look or design file (trade-dress and impersonation risk).

## 7. Web essentials that matter most here
- Performance: LCP ≤ 2.5 s and CLS ≤ 0.1 at p75; explicit image dimensions; fonts subset and preloaded; video instead of animated GIF.
- Real links (`<a href>`), visible focus, keyboard path through every call to action.
- Contrast on every text-over-image (FL1): use a scrim or solid panel.
- `translate="no"` on brand names; Open Graph title, description and image set.
- Check at 390, 768 and 1440 px, and at 320 px reflow (FL4, FL5).

## 8. Directions for Persuade pages
- Deal with `--mode Persuade` so layouts come from the Persuade set (split hero, editorial column, product-led, statement).
- Render all directions on the same hero plus the first section below it, with the same real copy, at phone width first.
- The page footer of the directions page states what was checked and what was not.
