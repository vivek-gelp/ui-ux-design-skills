# Chat versus embedded AI

Last reviewed: 2026-12

Contents
1. The decision
2. Embedded patterns
3. When chat is right, and how to scaffold it
4. Structured output as components
5. Input modes: text, voice, image, files
6. Placement and identity
7. Common mistakes

Sources of ideas: NN/g prompt-controls and AI articles, Smashing Magazine "Design Patterns for AI Interfaces" (Friedman, 2025), Shape of AI pattern names, Microsoft HAX guidelines.

---

## 1. The decision

Start from the task, not from "add a chatbot". Add AI where it creates value inside work that already happens ("AI second").

| Signal | Lean towards |
|---|---|
| The user's intent is narrow and predictable (rewrite, summarise, translate, classify, extract, fill) | Embedded control |
| The output lands in a specific place (a field, a row, a document) | Embedded control |
| The same request recurs | Button, preset or template |
| The user explores, asks follow-ups, or does not know what is possible | Chat with scaffolding |
| The answer draws on many sources and needs dialogue to narrow | Chat |
| The user must compare options or choose | Components (cards, table, choices), inside or outside chat |
| Low literacy, low typing ability, or field use | Embedded, tap-based, with voice as an option |

A product can have both: embedded actions for the common cases and a chat panel for open questions. If both exist, the chat can invoke the same actions, and embedded actions can open the chat with context already loaded.

## 2. Embedded patterns

Use the plainest one that fits:

| Pattern | Use for | Rules |
|---|---|---|
| Inline action on selection | Rewrite, explain, translate a selected passage or rows | Acts on the selection only; preview the change; accept / discard / retry |
| Smart default / autofill | Prefilling fields from context or a document | Mark AI-filled fields until the user confirms; easy to clear |
| Suggestion chip / ghost text | Next words, tags, categories | One key or tap to accept; ignoring it costs nothing |
| Summarise button | Long threads, documents, records | States what was summarised and when; links to the source passages |
| Transform with presets | Tone, length, format | Presets and sliders instead of typed instructions |
| Draft for review | Replies, reports, descriptions | Lands as an editable draft, never sent automatically |
| Classify / extract in bulk | Rows, receipts, documents | Show per-item confidence where it changes review effort; review queue for low confidence |

- Reflex: AI output that lands in user content is visibly pending until accepted (diff, highlight or draft state).
- Reflex: one action to dismiss, one to undo.
- Feature names are plain and descriptive ("Summarise", "Suggest reply"), not branded modes; in testing, branded names confused users [S, NN/g].

## 3. When chat is right, and how to scaffold it

An empty prompt box makes users guess what to type. Scaffold it:
- **Starters**: 3–4 example requests specific to this product and the user's current context.
- **Capability hints**: what it can read (file types, sources), what it cannot do.
- **Scope controls**: which sources, which project, web on or off, visible as chips near the input.
- **One-click follow-ups** after each answer: shorter, more detail, turn into a table, draft an email, regenerate.
- **Edit and resubmit** the user's previous message; keep versions of regenerated answers comparable.
- **Context made visible**: what the assistant currently knows about the task (open document, selected records). Users rarely curate context themselves, so supply good defaults and show them.
- Standard, labelled icons; group controls by function.

Chat layout:
- Messages readable at body size, with a comfortable line length; code and tables scroll horizontally inside their block, not the page.
- The input stays reachable (sticky at the bottom), grows with content to a limit, and keeps its draft if the user scrolls or navigates away.
- Enter sends on desktop; Shift+Enter or a newline key for new lines; on phones the send button is explicit.
- Stop replaces Send while generating.
- Copy, feedback (thumbs plus optional reason), and regenerate per answer.

## 4. Structured output as components

When the answer has structure, render it as UI:
- Comparisons → table with sortable columns.
- Options → cards or choice buttons the user can tap ("Which site did you mean?").
- Records → links or previews of the real records in the product.
- Data entry → a pre-filled form the user confirms.
- Locations → map with the points.
- Next steps → action buttons that perform them (subject to the preview rules in `agents.md`).

Tappable choices beat asking the user to type a reply. Components must remain accessible (real buttons, table semantics, labels).

## 5. Input modes: text, voice, image, files

- Voice: show listening state, live transcript, and an easy correction path before sending. Voice fails on slow networks; offer typed fallback and autocomplete.
- Images and files: show what was attached with thumbnails and names; state supported types and limits before upload, not after failure.
- Mixed input: let users point at things (select rows, highlight text, tap a region) instead of describing them.
- Low-literacy contexts: large mic button, audio playback of responses, plain spoken language, fixed colour meanings.

## 6. Placement and identity

- Put the AI entry point where the work is: beside the field, in the selection menu, in the record header. A global assistant panel is for cross-cutting questions.
- Keep identity consistent: one name (or none), one icon, one colour role for AI across the product. Sparkle icons on everything stop meaning anything.
- AI suggestions must never look like confirmed system data.
- UI text is now read by agents as well as people: clear labels and semantic markup help both.

## 7. Common mistakes

- A chat box bolted on where three buttons would do.
- Paragraph answers to questions that want a table.
- Branded, vague mode names.
- No way to see or change what the assistant is using as context.
- Silent automatic application of AI output to user content.
- Generic "Thinking…" with no information.
