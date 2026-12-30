# Subject grounding

Last reviewed: 2026-12

Read at gate D1, before dealing or planning any direction. Grounding is the main defence against generic output: a ban list only pushes the model to the next default, while choices drawn from the product's own world cannot belong to another product.

## Contents
1. The grounding notes (required)
2. Finding the colour world
3. The signature element
4. Defaults to avoid
5. The remove-the-name test
6. Declare before building
7. Two-pass plan
8. Operational adjectives
9. Restraint
10. Worked shape (generic)

## 1. The grounding notes (required)
Write these down before any visual work. They are required text, not optional reflection. Put them in the working notes and later in DESIGN.md under Feel and Signature.

| Item | Minimum | What good looks like |
|---|---|---|
| Domain concepts | 5 | Concrete nouns and situations from the users' world ("monsoon sowing calendar", "seed packet", "mud on the phone screen"), not adjectives |
| Colours found in that world | 5 | Colours that physically occur there, each named by its source ("turmeric", "wet laterite", "tarpaulin blue"), sampled as hex |
| Signature element | 1 | One device only this product would have (section 3) |
| Defaults to avoid | 3 | Named defaults this category usually falls into (section 4) |
| Who, where, when | 1 line | Persona, place, light conditions, device, time pressure (from PRODUCT.md) |

## 2. Finding the colour world
- Look at the physical and cultural world of the subject: materials, tools, places, printed matter, uniforms, packaging, landscapes, the incumbent tool's own colours.
- Sample real hexes (from photographs if you can see them, otherwise reasoned estimates labelled as such).
- Include at least one colour that is **not** the category's cliché. For example, a night-themed product has more in its world than navy and gold: dawn greys, lamp-oil amber, chalk, slate, ink.
- Pass the sampled colours to `scripts/deal.py --subject-colours`. Low-chroma samples inform neutrals; saturated ones can become accents.
- The colour world is a source, not a palette. Colours still need roles, ramps and contrast (`colour-type-space.md`).

## 3. The signature element
One element that ties the interface to its subject, used in a few deliberate places (aim for about five, and be able to point to them):
- A shape (the profile of a tool, a seal, a tile edge) used for one container type.
- A typographic habit (numerals set like a ledger; a label style borrowed from field forms).
- A data mark (a progress shape derived from the domain).
- A texture or rule line drawn from a material, used sparingly.
- A motion that echoes a physical action, only on rare moments.
Never decorative noise across every surface. One signature, spent where it carries meaning.

## 4. Defaults to avoid
For each product, name three defaults its category usually produces, in its own terms. Examples of category clichés:
- Night, spiritual, luxury or finance → dark surface with a gold or amber accent.
- Heritage, learning, wellness, craft → cream or parchment with a serif and terracotta.
- AI, developer, crypto → purple-to-blue gradients, near-black with acid accents, glowing cards.
- Any product → a three-up card grid with icon tiles, centred everything, a default UI font chosen by nobody.
These are on top of the generic banned clusters in `data/default-clusters.json`.

## 5. The remove-the-name test
Remove the product name and logo from the planned screen. Can someone still tell what the product is for, and roughly for whom? If not, the direction is generic: return to the concepts and colour world. Run it again on the rendered directions before showing them.

## 6. Declare before building
Before rendering each direction, write the declare-before-build block defined once in design-md-format.md (section "Declare before build"), including its visual lines. Trace every palette and type line to the grounding notes above.

## 7. Two-pass plan
1. Write a compact plan per direction: 4–6 named colours with roles, type roles, shape and density, one-line rationale tied to the subject, and a rough text wireframe of the key screen.
2. Ask: "Would this come out for any similar prompt?" If yes, change the part that is generic (usually palette or type) using the grounding notes.
3. Only then render.

## 8. Operational adjectives
Translate vague requests into concrete moves:
| Request | Means | Does not mean |
|---|---|---|
| Bolder | Stronger hierarchy, decisive type size and weight contrast, one confident colour | Gradients, more colours, glow |
| Premium | Consistency, precise spacing, responsive feedback, careful finish, restraint | Dark with gold, serif everywhere |
| Modern | Current platform behaviour, clear type, generous space | Glassmorphism, purple gradients |
| Friendly | Plain language, softer shapes, warmth in neutrals, humane copy | Cartoon illustrations everywhere, bounce |
| Clean | Fewer elements, clear grouping, fewer borders | Grey on grey, low contrast |
| Calm | Low chroma, steady rhythm, little motion | Washed-out text that fails contrast |

## 9. Restraint
- Spend boldness in one place per screen.
- Before showing, remove one accessory (an extra border, a badge, a second accent, an ornament).
- Operate surfaces stay precise and quiet; Persuade surfaces may be bold in one place.

## 10. Worked shape (generic)
For a hypothetical app that helps smallholder farmers log fieldwork:
- Concepts: sowing calendar, seed packet, irrigation channel, weather board, mud-smudged screen.
- Colours: young paddy green, red soil, canal-water grey-blue, sacking beige, turmeric yellow.
- Signature: a row-and-furrow rule pattern used only as list separators and the progress bar.
- Avoid: generic agritech leaf-green on white; cream with serif; stock farmer photos.
- Remove-the-name: the furrow rules and soil-and-water palette still say "fieldwork".
