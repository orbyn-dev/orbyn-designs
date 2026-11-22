# Pass 107: Providers Version from 800 px (app #1231), password sentence on the held pages

Scripts: `kit/fix_engineer_provider_version_1231.py` (15 edits in 14 sections of `artifacts/engineer-designs.html`) and `kit/fix_password_stays_sentence.py` (6 pictures, `account-designs.html` and `planner-designs.html`). Both idempotent (second run prints "already applied: nothing to do", sha1 equal), exact counts asserted, bytes outside the changed sections identical, ids, section counts and TOC stable, stage of every Engineer section asserted byte-identical. App read only with `git show` on `origin/main` of `repo/orbyn-engineering` (HEAD never moved).

## Job 1: Version column from 800 px of table width (orbyn-engineering #1231, 48bc9228a)
CSS (`settingsDesign.css`): `@container (max-width: 799px)` drops Version (grid `28px minmax(120px,1fr) minmax(130px,auto) 60px 72px`); above it `28px minmax(120px,1fr) 90px minmax(130px,auto) 60px 72px`. Settings body at most 864 px of table (920 less 28 + 28). Verified arithmetic: 28+90+60+72 = 250, Status min 130, five 12 px gaps = 60, 8 px row padding = 448, name = 800 - 448 = 352 px at 800 px. Pass 106's "Version at no window width" is obsolete; its frames stay Beta.

Measured on the wide frame itself (headless Chrome, window 1160, sidebar closed): table 843 px (260 px nav, 899 px body, 28 px padding each side), columns 28 / 395 / 90 / 130 / 60 / 72, 12 px gaps, 4 px row padding. The app's tracks give name 844 - 8 - 250 - 60 - 130 = 396: within 1 px, so no picture changed. Note: the coordinator's "852 px" is not the frame's table; it is 843 px (a window of 1160 px; 852 would be a 1168 px window). Version shows from a window of about 1116 px with the sidebar closed (260 + 56 + 800); the 864 px cap is reached at 1180 px.

Wide frames (9, caption only): provider-list, provider-list-more, provider-extras, engine-acp-list-ready, engine-acp-list-only-ready, engine-acp-list-signed-out, engine-acp-list-not-installed, engine-acp-list-failed, acp-status-list-mixed.
- Before: "The six columns, Version included, are the wide arrangement of the table: the app hides Version when the table is 900 px wide or less (#1222) ... As built, the app shows Version at no window width: this frame draws the six columns the app does not show today, ..."
- After: "The six columns, Version included, are what the app draws from 800 px of table width: Version is hidden at 799 px and less (orbyn-engineering #1231, settingsDesign.css). The frame is the 1160 px window with the sidebar closed ... the table is about 844 px (843 px measured in the frame) ... never wider than 864 px (a window of 1180 px or more ...), and Version shows from a window of about 1116 px. The tracks are the app's: ... the name 395 px here (352 px at exactly 800 px). provider-list-narrow draws the table below 800 px."

Narrow frames (5, caption only): provider-list-narrow, engine-acp-list-ready-narrow, engine-acp-list-failed-narrow, acp-status-list-not-installed-narrow, acp-status-list-signed-out-narrow.
- Before: "at 900 px or less of its own width the Version column is hidden ..." After: "at 799 px or less of its own width the Version column is hidden ... (it shows again from 800 px; orbyn-engineering #1231)". Their 527 px table (measured) is below 800 px, so they stay without Version.
- engine-acp-list-failed-narrow lead: "drawn as the app draws it below 900 px" -> "below 800 px".

## Job 2: "Your password never leaves this device." -> "Your password stays on this computer."
App: `SignUpCard.tsx:239` (#1225), text `account.test.tsx:223`. The sentence is in the PICTURE (sign-up card hint) of each frame, never in a caption; only that sentence changed, the rest of the hint ("Orbyn checks it without ever seeing it. We email a code to confirm your address.") is untouched (the app's own "to {email} next to confirm" wording is a separate difference, not changed here).
- `account-designs.html`: su-invite-email.
- `planner-designs.html`: sign-up, p-signup-check-start, p-signup-check-failed, p-signup-check-too-many, p-signup-invite-email.
No other frame of the held pages changed (asserted). The generators `kit/account.py:1259` and `kit/acct_frames.py:205` still hold the old sentence (not edited: the pages are changed by fix scripts); regenerating the pages from them would bring it back.

## Checks (CI off, temporary)
- Script assertions above; html.parser: unbalanced counts equal before and after on all three pages (55855 / 1877 / 3239 as parsed; 0 open at EOF).
- By eye: all 6 changed pictures after the final edit, Light, Dark and Dim, each as a single image (fresh headless Chrome per theme, from a copy with `<meta charset="utf-8">`): the hint wraps in 2 lines (3 lines on the planner sign-up frame, 2 elsewhere; the sentence is 2 characters shorter than before), no clip, no overlap with the passkey row or the button.
- Wide and narrow provider captions: caption-only, stage asserted identical; text proofread; not looked at in Chrome (no picture change).
- Not verified: the app was not run live; the 843 px figure is the frame measured in headless Chrome and the 1116 / 1180 px windows are arithmetic from the CSS. Contrast not scanned (no colour change).
