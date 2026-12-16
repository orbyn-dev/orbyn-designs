# Account journey v2

Open [Interactive journey](../artifacts/account-designs.html#account-journey). Start on the returning browser or choose a scenario. Use Tab and Enter to follow the actions. The scenario menu belongs to the review page only. It resets the fictional staging account. The prototype accepts no credentials, stores no personal information and makes no account requests.

## Implementation map

The stable review frame is `account-journey`. Each screen sets `data-frame` to `account-` plus its name below. Keep existing standalone references for form details, QR setup, approval comparison and Compute consent.

| Surface | Screens |
| --- | --- |
| Entry and invitation | entry, invite, signup, verify, login, mfa, recovery, help |
| Session checks | loading, offline, expired, denied, wrong |
| Confirmation | pending, email, link, compare, mismatch, paired, sync, missing |
| Account and sessions | home, devices, remove, removeDone, signout, all |
| Linked apps | apps, grant, revoke, revokeDone |
| Protection | security, setup, codes, enabled, protection |
| Deletion | delete, reauth, scheduled, restore, restored |

Use the configured environment and the matching origin for every link. Show staging consistently. Sample values and simulated completions must be replaced by labelled controls, real cooldowns, and authenticated server reads. Display only actions the current app and Engine support. Keep recovery codes separate from device email confirmation. Reauthentication precedes sensitive changes. Never infer key receipt from enrollment or a grant from a browser session.

Preserve the current screen through an interruption. On success move focus to the new heading. On validation errors keep input and focus the error. Cancelling a dialog returns focus to the invoking control. Use the established Account theme, mark, icons and text roles. Below 720 CSS pixels of available space, wrap navigation and stack actions. Respect reduced motion and scroll long content vertically.


The interactive journey above is the current Account portal design after the native redesign (semantic tokens, native dialogs and buttons, a 224 px sidebar with the account identity, and Delete account in the navigation). The older standalone portal frames — old Overview, Devices, Remove a device, re-auth and Two-factor standalone states, Connected apps, Plan and billing, Family and account-states — are retired. Data protection and Turn on Advanced protection remain because the orbyn.dev previews are built from them.
