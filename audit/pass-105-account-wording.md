# Pass 105: Account wording (lead rulings)

Account is a held area: only these wording edits. No relabel; the Planned pills and "Target design: the account is off in this beta build." stay. Script: `kit/fix_engineer_account_wording.py` (5 edits in 5 sections; second run prints "already applied: nothing to do"; bytes outside the 5 sections, section ids, TOC and screen count asserted unchanged; the `.stage` of the 4 caption-only sections asserted byte-identical). Based on origin/main 52523eda. App read only through `git show` / `git grep` on `origin/main` (e934c72e) of `repo/orbyn-engineering`; HEAD never moved.

## Before and after, per id

**acct-signup-invite** (caption). docs/account.md: `check_invite` "spends nothing"; a pending sign-up "is not live until the emailed code". The stage says nothing about when the invite is used, so the picture is unchanged.
- Before: "The code is checked here without being spent; it is used when the account is created."
- After: "The code is checked here without being spent; it is used when the emailed code is verified."
- acct-signup-email-code already says "the invite is spent only when the code is verified": agrees, not changed.

**acct-signup-code-resent** (caption), design intent.
- Before: "The field is empty and the old code no longer works. Resend is available again after a minute, so no one can send codes in a stream."
- After: "The field is empty, and the old code is meant to stop working. Resend is meant to be available again only after a minute, so no one can send codes in a stream."

**acct-connect-progress** (caption). "Nothing on this computer is deleted." is only in the picture, and it is the app's own string (`ConnectDialogs.tsx:102`); the caption never said it. I did not rewrite the dialog line to "is meant to be deleted" (bad interface copy, and the frame would stop matching the app); the caption now says what the line is.
- Before: "... There is no Cancel."
- After: "... There is no Cancel. The dialog line "Nothing on this computer is deleted." is the design's intent, not a guarantee checked against the code."

**account** (PICTURE changed). The hint under Use a passkey is in the stage, not a caption.
- Before: "Optional. Engineering works fully without an account."
- After: "Optional. Engineering is meant to work without an account." (wraps to two lines, card 14 px taller; nothing clipped)
- Same string in the app: `AccountCard.tsx:32` ("Engineering works fully without an account."), `platform` feature. Not touched here (app).

**acct-signin-network** (caption), the same claim in other words, softened with (3).
- Before: "Engineering stays fully usable without an account."
- After: "Engineering is meant to stay usable without an account."

Other uses of the exact phrase in the Engineer page: none (grep of "works fully" gives 1 hit, the `account` picture). "Engineering works without an account." (acct-settings-signed-out, signout-everywhere-done, signout-done) and "keeps working without an account" (signout-confirm, signout-other-device-removed, signout-everywhere) are different, shorter claims matching the app (`SignedOutPage.tsx`, `SignOutDialogs.tsx`); not in the ruling, not changed.

## "Your password never leaves this device."

Not in the Engineer page at all (grep: 0 hits), so nothing to keep or soften in the design. The app writes it: `web/src/features/account/SignUpCard.tsx:239` ("Your password never leaves this device. Orbyn checks it without ever seeing it."). docs/account.md D3 says the password leaves the web page once, in a request to `orbynd` on loopback, and never reaches the Engine (OPAQUE); "this device" holds in that sense. Left as is; the frame acct-signup-password does not draw it.

## Checks

- Caption-only frames (acct-signup-invite, acct-signup-code-resent, acct-connect-progress, acct-signin-network): stage HTML asserted identical in the script and by DOM hash in headless Chrome in Light, Dark and Dim (before and after, fresh Chrome per run, page copy with `<meta charset="utf-8">`); proofread as text. acct-connect-progress pixels differ by caption wrap only (stage DOM and text hashes identical).
- Changed picture (account): rendered after the final edit in Light, Dark and Dim, each image opened alone; layout intact, text readable, Planned pill unchanged.
- html.parser balance on the whole page: 0 unbalanced.
- Contrast scan: not run. The one changed picture line keeps the same colour token (`t3`) at the same size and sits on the same surface; no new colour, no semi-transparent surface. Lowest ratios from batch 3 stay the reference.

## Not verified

- Nothing was run in the app; text checks are `git show` / `git grep` hits.
- Engine behaviour (old code after resend, invite spending on the server) is not in this repository; the wording is now design intent for that reason.
