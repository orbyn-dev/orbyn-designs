# Pass 109: Account specifics (Engineer page, caption-only)

Script: `kit/fix_engineer_account_specifics.py` (42 edits in 28 sections of `artifacts/engineer-designs.html`, 4 TOC suffixes, 2 generator lines). Idempotent (second run prints "already applied: nothing to do"); counts asserted; bytes outside the changed sections identical; section ids, TOC (except the ` (Planned)` suffix of the four relabelled frames) and section count stable; the `.stage` of every edited section asserted byte-identical, so **no picture changed** and nothing needed a Chrome pass. App read only through `git show origin/main:<path>` on `repo/orbyn-engineering` (HEAD never moved; origin/main moved during the work, 43d4900d8 to 86e265f21, checked against the later one). `docs/account.md` cited by section name (lines in the file at 86e265f21: Sensitive account actions 520-540 and 555-571, New device approval 113-123, Sign-in approval 592-599, Unauthorized row 208).

Lead ruling applied: Account is held, its Engine facts are not ours to check. A specific stays only if `docs/account.md` or the app code states it (the caption now cites it); the rest is design intent ("is meant to") or loses the number. All 2FA, device, reauth, sync and sign-out frames stay Planned (no relabel).

## Findings the lead should know

- **Cancel focus is already built.** The brief said the code never sets Cancel as the default. It does: `SignOutDialogs.tsx` puts `data-dialog-focus` on Cancel in the sign-out dialog (line 167), the syncing and failed dialog (146) and Sign out everywhere (221), `ui/Dialog.tsx:34` focuses that element on open, and `devices.test.tsx:142-152` ("focuses Cancel in the sign-out dialogs, so Enter does not sign out") enforces it. So signout-confirm and signout-everywhere now state it as built with the citation, not as a design note (ruling 3 assumed it was not built; say if you still want "is meant to").
- "Ten recovery codes" stays: `docs/account.md` ("ten codes, shown once, plain base32") and `TwoFactorCard.tsx:70` ("one of the ten recovery codes you saved") and the picture already shows that app line.
- "7 days" between asking for deletion and deletion (signout-everywhere, signout-everywhere-blocked) is in neither `docs/account.md` nor the account code (the only 7 days in the app are Code Mode run records): removed.
- "In an hour" in acct-reauth-throttled: not in the app or docs: removed. The picture says "Try again in 12 minutes." (the app's `retryText`), unchanged.
- No Code Mode test enforces "nothing is written" on Open the run or "never asks" on search; `Approval.test.tsx` does enforce that the decision never carries `via`, `openRun.test.tsx` that the link is not drawn without via or with an unusable run id (kept, cited).

## Before and after, per id

### `acct-2fa-recovery`
- Before: A recovery code is XXXXX-XXXXX, ten plain letters and digits (A–Z and 2–7) with a hyphen after five. Ten are made when two-factor is set up, each works once and is shown once. The field takes upper or lower case and ignores the hyphen and spaces. After signing in with one, Orbyn says how many are left. 
- After: A recovery code is XXXXX-XXXXX, ten plain base32 letters and digits with a hyphen after five (docs/account.md, Sensitive account actions: “ten codes, shown once, plain base32”). The line in the picture, “one of the ten recovery codes you saved when you set up two-factor. Each code works once.”, is the app’s own text (TwoFactorCard.tsx). The field takes upper or lower case and ignores the hyphen and spaces (docs/account.md; codes.ts, stripCode). After signing in with one, the app is meant to say how many are left: that line is design intent, the app has no such text. 

### `acct-device-enter-digits`
- Before: Nothing is filled in for the person, there is no skip, and Continue turns on at six digits.
- After: Nothing is filled in for the person, there is no skip (docs/account.md, New device approval: “no skip”, and finish is never automatic), and Continue turns on at six digits.

### `acct-device-codes-mismatch`
- Before: The number of tries left is the Engine’s; the screen never says which digit was wrong.
- After: The rule is three tries, and the first wrong entry says “2 tries left” (docs/account.md, New device approval; the app counts its own tries too). The screen is not meant to say which digit was wrong.

### `acct-device-codes-mismatch`
- Before: The trusted device is not told which digits were typed.
- After: The trusted device is not meant to be told which digits were typed.

### `acct-device-digits-locked`
- Before: When the tries run out the request closes on both devices.
- After: When the three tries run out this device shows “Too many tries. This request is closed.” (docs/account.md, Sign-in approval) and the request is meant to close on both devices.

### `acct-device-digits-locked`
- Before: The trusted device’s dialog closes too.
- After: The trusted device’s dialog is meant to close too.

### `acct-reauth-throttled`
- Before: After too many tries in an hour the dialog says so with a retry time that counts down live (minutes, then “in under a minute”).
- After: After too many wrong passwords the dialog says “Too many attempts. Try again in 12 minutes.” with a retry time that counts down live (minutes, then “in under a minute”; ConfirmItsYou.tsx, codes.ts retryText). The wait comes from the server’s answer; no window such as “in an hour” is stated by the app or docs/account.md.

### `sync-paused-reason`
- Before: Deletion scheduled turns Resume sync off (the Engine refuses until the deletion period ends);
- After: Deletion scheduled turns Resume sync off (pauseCopy.ts: “Resume sync is not available while deletion is scheduled.”);

### `sync-paused-reason-deletion`
- Before: because the Engine refuses to resume until the deletion period ends.
- After: because the app says “Resume sync is not available while deletion is scheduled.” (pauseCopy.ts, devices.test.tsx). Whether the Engine also refuses a resume is not stated in docs/account.md, so that part is design intent.

### `signout-confirm`
- Before: The default button is Cancel.
- After: Cancel takes focus when the dialog opens, so Enter does not sign out (SignOutDialogs.tsx, data-dialog-focus; devices.test.tsx: “focuses Cancel in the sign-out dialogs”).

### `signout-everywhere`
- Before: The default button is Cancel.
- After: Cancel takes focus when the dialog opens, so Enter does not sign out (SignOutDialogs.tsx, data-dialog-focus; devices.test.tsx: “focuses Cancel in the sign-out dialogs”).

### `signout-everywhere`
- Before: that confirmation covers this one action and is used up by its first use.
- After: that confirmation covers this one action and is used up by its first use (docs/account.md, Sensitive account actions).

### `signout-everywhere`
- Before: A device that is still waiting for approval can’t use it. During the 7 days between asking for deletion and the deletion it is refused (signout-everywhere-blocked).
- After: A device that is still waiting for approval is not meant to be able to use it. While deletion is scheduled the dialog only explains and signs no one out (signout-everywhere-blocked; SignOutDialogs.tsx).

### `acct-reauth-before-signout-everywhere`
- Before: the confirmation is used up by its first use.
- After: the confirmation is used up by its first use (docs/account.md, Sensitive account actions).

### `signout-everywhere-blocked`
- Before: While an account is waiting to be deleted (the 7 days after deletion was asked for) the server refuses Sign out everywhere.
- After: While an account is waiting to be deleted the app does not sign everyone out: the dialog only explains (SignOutDialogs.tsx) and the row says “Off while your account is waiting to be deleted.” (SignedInPage.tsx). Whether the server also refuses is not stated in docs/account.md, so that part is design intent, and so is any length of the waiting period.

### `signout-everywhere-done`
- Before: the account refuses this device’s next request (a 401 the app doesn’t show),
- After: the account is meant to refuse this device’s next request with a 401, which the app answers the way it answers every 401 and does not show (docs/account.md, Unauthorized),

### `signout-other-device-removed`
- Before: with the same 401,
- After: with the same 401 (docs/account.md, the Unauthorized row and “Not in it”),

### `codemode-approval-script`
- Before: so a 64 KiB script never pushes Allow off the screen.
- After: so a long script is not meant to push Allow off the screen (Approval.test.tsx: “keeps the buttons where they were”).

### `codemode-approval-script-narrow`
- Before: scroll sideways inside the box, never the page.
- After: scroll sideways inside the box, not the page.

### `codemode-search`
- Before: Search has no effect of its own and never asks.
- After: Search is not meant to have an effect of its own or to ask.

### `codemode-describe`
- Before: is listed under Not available, never as an error.
- After: is listed under Not available (LookupBlocks.test.tsx), and is not meant to be an error.

### `codemode-run-error-syntax`
- Before: TypeScript type errors never stop a run; only code that does not parse does.
- After: TypeScript type errors are not meant to stop a run; only code that does not parse does (tests.rs: a_syntax_error_is_refused_before_any_run_exists).

### `codemode-approval`
- Before: one click, nothing is written, and the card’s buttons, decision and rules never read via.
- After: one click, and nothing is meant to be written. The decision never carries via (Approval.test.tsx, “the decision never carries via”); the card’s buttons and rules are not meant to read it.

### `codemode-approval`
- Before: The link is drawn only for a run id of letters, digits, _ and - (up to 64) and never for an approval with no via.
- After: The link is drawn only for a run id of letters, digits, _ and - and not for an approval with no via (openRun.test.tsx: “is not drawn for an approval without via, or an unusable run id”).

### `codemode-approval-script`
- Before: one click, nothing is written, and the card’s buttons, decision and rules never read via.
- After: one click, and nothing is meant to be written. The decision never carries via (Approval.test.tsx, “the decision never carries via”); the card’s buttons and rules are not meant to read it.

### `codemode-approval-script`
- Before: The link is drawn only for a run id of letters, digits, _ and - (up to 64) and never for an approval with no via.
- After: The link is drawn only for a run id of letters, digits, _ and - and not for an approval with no via (openRun.test.tsx: “is not drawn for an approval without via, or an unusable run id”).

### `codemode-approval-several`
- Before: one click, nothing is written, and the card’s buttons, decision and rules never read via.
- After: one click, and nothing is meant to be written. The decision never carries via (Approval.test.tsx, “the decision never carries via”); the card’s buttons and rules are not meant to read it.

### `codemode-approval-several`
- Before: The link is drawn only for a run id of letters, digits, _ and - (up to 64) and never for an approval with no via.
- After: The link is drawn only for a run id of letters, digits, _ and - and not for an approval with no via (openRun.test.tsx: “is not drawn for an approval without via, or an unusable run id”).

### `codemode-approval-expired`
- Before: one click, nothing is written, and the card’s buttons, decision and rules never read via.
- After: one click, and nothing is meant to be written. The decision never carries via (Approval.test.tsx, “the decision never carries via”); the card’s buttons and rules are not meant to read it.

### `codemode-approval-expired`
- Before: The link is drawn only for a run id of letters, digits, _ and - (up to 64) and never for an approval with no via.
- After: The link is drawn only for a run id of letters, digits, _ and - and not for an approval with no via (openRun.test.tsx: “is not drawn for an approval without via, or an unusable run id”).

### `codemode-approval-narrow`
- Before: one click, nothing is written, and the card’s buttons, decision and rules never read via.
- After: one click, and nothing is meant to be written. The decision never carries via (Approval.test.tsx, “the decision never carries via”); the card’s buttons and rules are not meant to read it.

### `codemode-approval-narrow`
- Before: The link is drawn only for a run id of letters, digits, _ and - (up to 64) and never for an approval with no via.
- After: The link is drawn only for a run id of letters, digits, _ and - and not for an approval with no via (openRun.test.tsx: “is not drawn for an approval without via, or an unusable run id”).

### `codemode-approval-script-narrow`
- Before: one click, nothing is written, and the card’s buttons, decision and rules never read via.
- After: one click, and nothing is meant to be written. The decision never carries via (Approval.test.tsx, “the decision never carries via”); the card’s buttons and rules are not meant to read it.

### `codemode-approval-script-narrow`
- Before: The link is drawn only for a run id of letters, digits, _ and - (up to 64) and never for an approval with no via.
- After: The link is drawn only for a run id of letters, digits, _ and - and not for an approval with no via (openRun.test.tsx: “is not drawn for an approval without via, or an unusable run id”).

### `codemode-paused`
- Before: one click, nothing is written, and the card’s buttons, decision and rules never read via.
- After: one click, and nothing is meant to be written. The decision never carries via (Approval.test.tsx, “the decision never carries via”); the card’s buttons and rules are not meant to read it.

### `codemode-paused`
- Before: The link is drawn only for a run id of letters, digits, _ and - (up to 64) and never for an approval with no via.
- After: The link is drawn only for a run id of letters, digits, _ and - and not for an approval with no via (openRun.test.tsx: “is not drawn for an approval without via, or an unusable run id”).

### `codemode-paused-narrow`
- Before: one click, nothing is written, and the card’s buttons, decision and rules never read via.
- After: one click, and nothing is meant to be written. The decision never carries via (Approval.test.tsx, “the decision never carries via”); the card’s buttons and rules are not meant to read it.

### `codemode-paused-narrow`
- Before: The link is drawn only for a run id of letters, digits, _ and - (up to 64) and never for an approval with no via.
- After: The link is drawn only for a run id of letters, digits, _ and - and not for an approval with no via (openRun.test.tsx: “is not drawn for an approval without via, or an unusable run id”).

### `pb-k26-cadence`
- Before: h2 label "Beta", caption starts "Beta. "
- After: h2 label "Planned", caption starts "Planned. "

### `pb-k26-pause-rules`
- Before: h2 label "Beta", caption starts "Beta. "
- After: h2 label "Planned", caption starts "Planned. "

### `pb-k26-paused`
- Before: h2 label "Beta", caption starts "Beta. "
- After: h2 label "Planned", caption starts "Planned. "

### `pb-k26-unavailable`
- Before: h2 label "Beta", caption starts "Beta. "
- After: h2 label "Planned", caption starts "Planned. "

### TOC and relabel
pb-k26-cadence, pb-k26-pause-rules, pb-k26-paused, pb-k26-unavailable: Beta to Planned (h2 label, lead word, TOC ` (Planned)`). Reason: no `crates/` or `web/src` code reads the screen lock, battery or low-power state, and the app stores one pair of intervals with nothing reading the profile (so the per-profile cadence table is unbuilt too; the lead named the pause rules, cadence is included because it is the same unbuilt work and the caption says so). pb-k26-profile stays Beta (the profile choice and two intervals are in the app: `GeneralSection.tsx:173`, `preferences.rs:126`).

### Generators
`kit/account.py:1259` (su_email) and `kit/acct_frames.py:205`: "Your password never leaves this device." to "Your password stays on this computer." (app `SignUpCard.tsx:239`). The hint in each generator now equals, byte for byte, the hint sentence in the pass 107 pages (checked by string comparison; the generators were not run, importing `kit/account.py` writes output files). The pages were not regenerated and `account-designs.html` / `planner-designs.html` are unchanged against main. Older fix scripts (`fix_signup_order_device_digits.py`, `fix_claims_sweep_a.py`, `fix_engineer_small_fixes_6.py`) still name the old sentence as their "old" text; they are idempotent history and are not touched.

## Code Mode ids softened (list for restoring if a test lands)
codemode-approval, -approval-script, -approval-several, -approval-expired, -approval-narrow, -approval-script-narrow, codemode-paused, codemode-paused-narrow ("nothing is written", "buttons and rules never read via"); codemode-approval-script ("never pushes Allow off"); codemode-approval-script-narrow ("never the page"); codemode-search ("never asks"); codemode-describe ("never as an error"); codemode-run-error-syntax ("type errors never stop a run"). Kept with a test cited: the Open the run link rule (all eight approval/paused frames), the decision never carries via, Not available (LookupBlocks.test.tsx), syntax error refused before a run exists (tests.rs).

## Checks (CI off, temporary)
- Script assertions above; second run no-op.
- html.parser: unbalanced and unclosed counts 0 / 0 before and after on `engineer-designs.html`.
- Proofread: all changed captions read in the built page (text only). Not looked at in Chrome: no picture changed (stage asserted identical per section).
- Not verified: the Engine's behaviour (held area); that `docs/account.md` line numbers survive later edits (cited by section name); the app was not run.
