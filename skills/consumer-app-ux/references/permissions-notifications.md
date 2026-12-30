# Permissions and notifications

Last reviewed: 2026-12. Platform notes describe iOS 26 and Android 13+ behaviour as documented at this date; re-check platform docs before relying on a specific API level.

Contents
1. Permission timing
2. Pre-permission screens
3. Purpose strings
4. After a denial
5. Notification ladder
6. Push notifications
7. Preferences and channels
8. Badges and in-app inbox
9. Copy patterns
10. States to specify

Sources of ideas: Apple HIG privacy and onboarding pages, Android notification-permission documentation [V], Airship 2026 opt-in benchmarks (vendor), Hopper-style permission priming (growth.design.

---

## 1. Permission timing

- **Reflex: ask in context, at the first use of the feature that needs the permission**, right after the user has asked for that feature (tapped "Scan", "Find near me", "Remind me").
- Ask at launch only when the app cannot function at all without it, and say why on the same screen.
- Never batch several permission prompts together.
- Android 13 (API 33) and later make notification permission a runtime request [V]. Platform guidance is to avoid asking at launch and to trigger it from a user action or after the user has seen the value [V].
- Use one-off or limited options where the platform offers them (approximate location, selected photos, one-time location) and design for them being chosen.

## 2. Pre-permission screens

A short screen before the system prompt can explain the benefit. Rules:
- One sentence of benefit in the user's terms, optionally a small illustration of the result (not of the system dialog).
- Apple guidance for such a screen: a single button that proceeds to the system prompt, labelled as continuing ("Continue"), not "Allow". Do not add a decline button that pretends to be the system's.
- Never imitate the system dialog's appearance, point arrows at "Allow", or offer rewards for granting tracking permission; app review rejects these on iOS and they are deceptive anywhere.
- On Android, show a rationale screen when the platform indicates the user has declined before.
- Let users choose what they want before asking: "Remind me about: lessons / streak / new content", then request permission.

## 3. Purpose strings

The text inside the system prompt (where the platform lets you set it):
- One specific, active sentence saying what the app does with the access: "Uses your location to show solar installers within 10 km."
- Not vague ("for a better experience") and not an instruction without a reason.
- Match the language of the app.

## 4. After a denial

- The feature degrades gracefully: offer the manual alternative (type an address instead of location, pick a photo instead of camera).
- Do not re-prompt on every launch. Re-ask only at a moment of strong intent (the user taps the feature again), with a short explanation and a button to system settings.
- Show the current permission state in the app's settings with a link to change it.
- Never block unrelated features because one permission was refused.

## 5. Notification ladder

Pick the lowest tier that does the job:
1. Inline status in context.
2. Toast or snackbar (transient, non-critical, with Undo where relevant).
3. Banner (persistent, page or app level).
4. Modal (blocking; only for decisions needed now).
5. In-app inbox or activity feed.
6. Push, email, SMS or messaging app (outside the app).

## 6. Push notifications

- Every push is something the user would want: specific, timely, actionable, deep-linked to the exact item.
- Write it as information, not bait: "Your order has shipped. Arrives Thu 12 Dec" rather than "You won't believe what's waiting for you!".
- Batch low-priority events into a digest at a time the user chose.
- Respect quiet hours and the user's time zone.
- Use the platform's urgency levels honestly (time-sensitive only for things that are).
- Frequency caps per user; back off when notifications are ignored rather than sending more.
- No guilt, fake urgency or streak-loss threats (see `habits-retention.md` and `deceptive-patterns.md`).
- Marketing pushes are a separate category the user can switch off without losing transactional ones.

Benchmarks for orientation only: one vendor's 2026 data puts median push opt-in at roughly 53% on Android and 49% on iOS, and claims pre-permission messaging can lift opt-in by up to 40% **[U, vendor claim]**. Do not set targets from these.

## 7. Preferences and channels

- Users control categories (transactional, reminders, social, marketing) and channels (push, email, SMS, messaging apps) separately.
- Map categories to Android notification channels so system settings match the app's.
- Preferences are reachable from every notification ("Manage notifications") and from settings.
- Defaults: transactional on; reminders on only if the user asked for them; marketing off unless the user opted in.
- Turning a category off takes effect immediately and is confirmed.

## 8. Badges and in-app inbox

- Badges only for new or important items; cleared when seen.
- The in-app inbox keeps a history of what was sent, so missed pushes are recoverable.
- Do not inflate badge counts to pull users back.

## 9. Copy patterns

| Moment | Example |
|---|---|
| Benefit before camera | "Scan the receipt to fill in the amount automatically." [Continue] |
| Purpose string, location | "Uses your location to find centres near you." |
| Choosing reminders | "When should we remind you to practise?" [Morning] [Evening] [No reminders] |
| Denied, re-ask on intent | "Camera access is off. Turn it on in Settings to scan, or pick a photo instead." |
| Good push | "Payment of ₹1,200 to R. Kumar received at 10:42. View receipt" |
| Digest | "3 updates today: 2 replies, 1 new lesson" |

## 10. States to specify

- Permission: not asked, pre-screen shown, granted, granted limited (approximate, selected photos), denied once, denied permanently, revoked in system settings.
- Notifications: off at system level, on with all categories, on with some categories, quiet hours active.
