# Sync states: [product name]

Copy this file into the project and adapt the copy to the product's voice and languages, following app-design's microcopy rules (app-design's microcopy reference owns tone, error-message structure and label wording; this template supplies only the sync meanings). Keep the meanings and colours. Every string here must also be written in each target language by that language's owner; budget extra width for longer scripts.

## Global indicator

| State | Colour / icon | Short label (status bar) | Longer text (sync page, tap on indicator) |
|---|---|---|---|
| Offline | Grey, cloud-off or similar neutral icon | Offline | You're offline. Your work is saved on this phone and will upload when you're back online. |
| Syncing | Neutral or calm blue, activity icon, % on key screens | Syncing… 40% | Uploading 3 reports and 12 photos. You can keep working. |
| Synced | Tick | Synced 10:42 | Everything on this phone is uploaded. Last synced at 10:42. |
| Failed | Amber, warning icon | Sync failed: tap to fix | 2 reports didn't upload: [cause]. [Fix action]. Your work is still saved on this phone. |

Rules:
- Offline is never red and never phrased as an error.
- If the only cause of failure is no connection, show Offline, not Failed.
- No retry countdowns. No "Check your internet connection".
- Show the indicator on screens where sync matters (job list, job detail, submit), not everywhere.

## Per-record state

| State | Marker on list item / record | Text |
|---|---|---|
| Synced | Small tick (optional on lists to reduce noise) | Uploaded 10:42 |
| Queued | Neutral clock or upload-pending icon | Waiting to upload |
| Failed | Amber warning icon | Didn't upload: [cause]. Tap to fix |
| Needs review (conflict) | Amber, distinct icon | Changed by [name] at [time]. Review before uploading |

## Failure causes and fixes (fill in for the product)

| Cause | Text | Fix action |
|---|---|---|
| File too large | Photo too large to upload (max [size]) | Retake or compress |
| Session expired | You've been signed out | Sign in (work stays on this phone) |
| Record changed on server | Someone else changed this job | Review changes |
| Server rejected a value | [Field] needs fixing: [reason] | Open and fix |
| Storage full | This phone is out of space; new photos can't be saved | Free up space or sync now |
| Server unavailable | Our server isn't responding. We'll try again automatically | Sync now (optional) |

## Moments

| Moment | Text |
|---|---|
| Submit while offline | Inspection submitted. It will upload when you're back online. |
| Submit while online | Inspection submitted and uploaded at 10:42. |
| Back online | Back online. Uploading 3 reports… |
| All uploaded after offline period | All work uploaded. |
| Initial sync | Download your jobs before going to site. Connect to Wi-Fi; this takes about [estimate]. Keep the app open. |
| Sign-out with queued items | 3 reports haven't uploaded yet. Sync now before signing out, or they'll be lost. [Sync now] [Sign out anyway] |
| Online-only feature while offline | Needs a connection. Your other work is available offline. |

## Sync page contents

- Last sync time and result.
- Next scheduled sync.
- Queued items (count, list).
- Failed items with cause and fix.
- "Sync now" button.
- Option: upload photos on Wi-Fi only.
- Storage used by offline data.
