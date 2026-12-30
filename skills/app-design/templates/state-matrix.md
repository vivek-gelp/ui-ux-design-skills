# State matrix

Every cell is either a short description of what that state shows, or `n/a: <reason>`.
Never leave a cell blank. Validate with `python3 scripts/state_matrix.py validate state-matrix.md`.

| Screen | Archetype | Empty: first use | Empty: no results | Empty: cleared | Empty: no permission | Loading | Partial | Error | Success | Offline | Dense | Worst-case content |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| <Screen name> | <archetype> | TODO | TODO | TODO | TODO | TODO | TODO | TODO | TODO | TODO | TODO | TODO |

## What each state must show
| State | Contents |
|---|---|
| Empty: first use | What will appear, why it is empty, the one action that fills it |
| Empty: no results | The query echoed; clear filters; spelling help |
| Empty: cleared | Confirmation; how to get items back if possible |
| Empty: no permission | What is restricted; who can grant access |
| Loading | Skeleton mirroring the layout, or a module spinner; never "No items" |
| Partial | What loaded, what failed, retry for the missing part |
| Error | What happened, why, how to fix; input kept; retry |
| Success | Confirmation in the same verb; next step |
| Offline | Neutral notice; what still works; queued changes |
| Dense | Many items: grouping, pagination or virtualisation, sticky headers |
| Worst-case content | Longest strings, every script, 200% text, missing images |
