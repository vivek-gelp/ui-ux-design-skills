# Field and offline-first mobile

Last reviewed: 2026-12. Platform notes describe the web platform and Capacitor-style native shells as of this date; re-check browser support before relying on any API named here.

Contents
1. Principles
2. Sync states and copy
3. Initial sync and data scope
4. Manual sync and handoffs
5. Conflicts
6. Field home and job flow
7. Capture: scan, photo, voice, signature
8. Ergonomics: targets, type, gloves, sunlight
9. Dense data on a phone
10. Low-end devices and costly data
11. Shipping as PWA, then inside a native shell
12. What needs a human on site

Sources of ideas: Google Open Health Stack offline-sync guideline [V], Microsoft Dynamics 365 Field Service offline guidance, practitioner posts on field-workforce and construction apps [U for sizes], web.dev, W3C/MDN on device APIs.

---

## 1. Principles

- **Floor: the core workflow completes with no network.** Opening assigned jobs, completing checklists, capturing photos, signing off and submitting all work offline; submissions queue and upload later.
- Offline is a normal condition, not an error. The UI never blocks, scolds or nags because the network is absent.
- **Floor: nothing captured is lost**: not on app kill, not on low battery, not on a failed upload. Save each field locally within seconds of entry.
- Say how often a sync is needed (for example "Sync at least once a day").
- Online-only features (live search across all records, chat) are disabled with a reason while offline, or hidden on field screens if they would clutter them.

## 2. Sync states and copy

Use four global states, shown on the screens where sync matters (job list, job detail, submit), not on every screen [V Open Health Stack]:

| State | Visual | Meaning |
|---|---|---|
| Offline | **Grey**, neutral icon, the word "Offline" | No connection; work is saved on the device |
| Syncing | Calm blue or neutral with an activity icon and, on key screens, a percentage | Upload or download in progress |
| Synced | Tick with "Synced 10:42" | Everything on this device is on the server |
| Failed | **Amber**, warning icon, cause and fix | A sync attempt failed for a reason other than being offline |

- **Reflex: offline is never red.** Red is reserved for real errors. If a failure is caused only by being offline, show Offline, not Failed.
- Per-record state on every list item and record: synced, queued (waiting to upload), failed (with reason).
- "Last synced 10:42" on lists and records, never on every field. Past 24 hours, use coarse times ("Yesterday", "3 days ago").
- **No retry countdowns** ("Retrying in 3 min 22 s") and no endless spinners. Reassure instead.
- Copy: use `templates/sync-states.md`. Core lines: "Saved on this phone. Will upload when you're back online." Never "Check your internet connection".

## 3. Initial sync and data scope

- First sync is an explicit onboarding step: where to do it (on Wi-Fi), how long it takes (an honest estimate), whether the app must stay open, and a progress bar. Editing waits until it finishes.
- Download only what the user needs: their assigned jobs, their region, reference data for those jobs. Show the size before large downloads and offer "Wi-Fi only".
- Background sync intervals depend on context (frequent where connectivity is good, longer in remote areas), plus a daily clean-up sync. Keep background work battery-aware.
- Photos and attachments upload separately from form data so a slow photo does not hold back the report.

## 4. Manual sync and handoffs

- A sync page (reachable from the status indicator): last sync, next scheduled sync, items queued, items failed with reasons, and a "Sync now" button.
- Per-record "Sync now" for handoffs ("upload this report before I leave site").
- No field-level sync controls.
- Before sign-out or app removal, warn if queued items would be lost and offer to sync first.

## 5. Conflicts

- Last-writer-wins only for low-risk fields (a note, a non-critical tag).
- Otherwise show both versions and let the user choose or merge, with who, when and which device for each.
- Every change carries who / when / device in the audit trail, including offline edits with their original capture time.
- Resolve visibly: a queued item that conflicts becomes "Needs review", never silently overwritten.

## 6. Field home and job flow

- **Home = today's assigned work**, ordered by priority or route, each card with job ID, site, due time and sync state. One tap opens the active job.
- Header counts: today, overdue, waiting to upload.
- Job flow is a **linear step form**: identify (scan or pick the asset) → condition and readings → photos → issues → sign-off → submit. Clear Back and Next; a step list showing done and remaining.
- **Reflex: one topic per screen**; strip each screen to its task (a reading screen shows the value field, the unit, the expected range, and Next). Override when the topics are read together or compared on site (for example a short checklist of related pass/fail items, or readings the inspector enters as a set from one meter), when experienced daily users would page through many near-empty screens, or on tablets where a two-pane step still fits one task. Record the override and its reason in DESIGN.md; keep one primary action per screen either way.
- Autosave every field locally within seconds; the draft survives app kill.
- **Reflex: one explicit final submit** with a named verb ("Submit inspection"). Not a generic Save; no Save buttons per step.
- After submit: confirmation with what happens next ("Queued. Will upload when online" or "Uploaded 10:42"), plus haptic confirmation where available.
- Interruptions are normal: returning to a job resumes at the same step.

## 7. Capture: scan, photo, voice, signature

- **Minimal typing.** Prefer scan (barcode or QR), pickers, defaults, last-used values, and values inferred from the job.
- Scan opens instantly from the job step; manual entry is always available as fallback; a successful scan gives a haptic and visual confirmation.
- Camera: capture inside the flow, stamp time and location automatically (with the user's permission and a visible indicator), allow retake, show a thumbnail grid per step, compress before upload.
- Voice notes as an alternative to typed remarks; store locally and upload with the job.
- Signature: large canvas, clear and redo, signer name typed or picked, timestamp.
- Readings: numeric keypad (`inputmode="decimal"` or numeric), unit shown beside the field, expected range shown, out-of-range values flagged with a confirmation, not blocked.

## 8. Ergonomics: targets, type, gloves, sunlight

| Item | Value | Tag |
|---|---|---|
| Target size, cross-platform | ≥ 48 px with ≥ 8 px between targets | Reflex |
| Target size with gloves | about 56 px | [U] practitioner figure |
| Body text on field screens | ≥ 16 px Floor; about 18 px suggested | [U] for 18 |
| Key data (asset ID, status, due time) | about 22 px suggested | [U] |

- Primary gestures: tap and long-press. Swipes are unreliable with gloves and must never be the only path (**Floor:** every gesture has a visible single-tap alternative).
- No tiny toggles, compact dropdowns or inline edit-in-place on field screens.
- One-handed use: primary action in a bottom action bar in the thumb zone; destructive actions kept away from it.
- **Sunlight:** dark text on light surfaces with high contrast; mid-tone fills and pale status colours wash out. An "outdoor" high-contrast theme is legitimate. Never colour-only status (Floor).
- Haptic confirmation on scan and submit, because sound and toasts are missed on noisy sites. Haptics are never the only confirmation.
- State readable at a glance: big status word, not just an icon.

## 9. Dense data on a phone

- Table rows become cards: key value prominent, 2–3 attributes, status with text.
- If a table is unavoidable: sticky first column, tabular right-aligned numbers, horizontal scroll with a visible edge cue.
- Detail opens in a sheet; filters in a full-screen sheet with "Clear all".
- The 1–2 decision-critical fields on each card are never truncated.

## 10. Low-end devices and costly data

- Assume a budget Android phone, little RAM, older OS versions, and patchy 2G/3G/4G.
- Small install size, compressed images, lazy-loaded reference data, minimal background work.
- Data-saver option; show data cost before heavy downloads; Wi-Fi-only uploads for photos as an option.
- Test on a real budget device, not only an emulator on a fast laptop.

## 11. Shipping as PWA, then inside a native shell

Many small teams build one web codebase, ship it as a PWA, then wrap it (for example with Capacitor) for the app stores. `app-design` owns full platform behaviour (`platform-web-shell.md` there); this section covers what the field case adds.

- **Do not imitate native component kits in HTML.** Use the product's own design system; make the *behaviour* platform-correct.
- **Storage:** keep offline data in IndexedDB (or a native SQLite plugin once wrapped), not `localStorage`. Request persistent storage where supported so the browser does not evict queued work. Test what happens when storage is full.
- **Background sync:** browser background-sync support varies; never depend on it alone. Sync on app open, on regaining connectivity and on manual "Sync now". In the native shell, a native background task plugin can take over.
- **Camera, scanner, location, files:** in the browser use the standard capture inputs and media APIs; in the shell use native plugins for faster scanning and reliable file access. Keep one interface in the app code so both paths work.
- **Haptics [V]:** the web Vibration API is not available in Safari or any iOS browser, so a PWA cannot vibrate on iPhones. Use a native haptics plugin in the shell, and always pair haptics with a visual confirmation.
- **Back:** handle the Android system back at every level (close sheet → previous step → previous screen → exit), and never discard a draft on back; iOS edge-swipe back must not be blocked.
- **Safe areas:** respect insets for notches and gesture bars, especially for the bottom action bar.
- **Viewport:** use dynamic viewport units (`100dvh`), `touch-action: manipulation`, inputs at least 16 px to avoid iOS zoom, `overscroll-behavior: contain` in sheets.
- **Updates:** a new app version must not wipe the offline queue; migrate stored data and tell the user if a sync is needed before updating.
- **Permissions:** ask for camera and location at the first step that needs them, with a one-line reason, never at launch.

## 12. What needs a human on site

These cannot be simulated; list them as open items in every review, not as passes:
- Readability in direct sunlight on the actual device.
- Operation with the gloves workers really wear.
- A budget device under load, with low storage.
- Real network dropouts mid-upload and mid-sync, and recovery after a day offline.
- Noise (are confirmations noticed?) and one-handed use while holding equipment.
- Completing a full job flow while being interrupted.
