# Pass 106: small fixes 6

Script: `kit/fix_engineer_small_fixes_6.py` (13 edits in 11 sections of `artifacts/engineer-designs.html`; second run prints "already applied: nothing to do", sha1 equal; bytes outside the changed sections identical except the one TOC line of item 4; section ids, TOC and the screen count stable; the stage of the 10 caption-only sections asserted byte-identical). Based on designs origin/main 807c3131. App read only through `git show` / `git grep` on `origin/main` (75737ed27) of `repo/orbyn-engineering`; HEAD never moved (fetch only).

## (1) "Your password never leaves this device." -> "Your password stays on this computer."
App: `SignUpCard.tsx:239`, "Your password stays on this computer. Orbyn checks it without ever seeing it. We email a code to {email} next to confirm your address." (test `account.test.tsx:223`, which also asserts the old text is gone).
- Engineer page: 0 frames draw the old sentence (nor the "Orbyn checks it without ever seeing it" line); acct-signup-password does not draw the hint. Nothing edited. Not added either: drawing the hint would add a design element no one asked for.
- Held pages, not touched: `account-designs.html` 1 frame (su-invite-email); `planner-designs.html` 5 frames (sign-up, p-signup-check-start, p-signup-check-failed, p-signup-check-too-many, p-signup-invite-email). All six read "Your password never leaves this device. Orbyn checks it without ever seeing it. We email a code to confirm your address."

## (2) `account` (PICTURE)
App: `SignedOutPage.tsx:12`, "Engineering works without an account." (tested, `account.test.tsx:51`).
- Before: "Optional. Engineering is meant to work without an account."
- After: "Optional. Engineering works without an account." (one line again; the card is back to its earlier height, nothing clipped)

## (3) Wide provider frames: the 1240 px figure is wrong, there is no such window
Frames (9, caption only, stage identical): provider-list, provider-list-more, provider-extras, engine-acp-list-ready, engine-acp-list-only-ready, engine-acp-list-signed-out, engine-acp-list-not-installed, engine-acp-list-failed, acp-status-list-mixed. (The engine-acp-list-* frames that draw six columns are these; the narrow ones are not touched.)

Computation from the app's CSS: Version is hidden when the table's own width is 900 px or less (`settingsDesign.css`, `@container (max-width: 900px)`, #1222). The table is the content of `.settings-body`, which has `max-width: 920px` and `padding: 6px 28px 48px` (`pages.css:125-131`, border-box from `base.css`), so the table is at most 920 - 56 = 864 px, whatever the window. The settings page is `260px minmax(0,1fr)` (`pages.css:3`), so the cap is reached at a window of 260 + 920 = 1180 px with the sidebar closed (1404 px open). Measured: the app's tokens, base, pages and settingsDesign CSS in headless Chrome with `.settings-page > main > .settings-scroll > .settings-body > .set-tbl.prov`: table 864 px and Version `display:none` at windows of 1240, 1600 and 2400 px.
So 1240 px does not keep Version (table 864 px); neither does any width. The earlier wording ("a window of about 1210 px or more", "about 50 px wider") ignored the 920 px cap; it was wrong in pass 104. As built, the app draws the six columns at no window width; the frames draw a table the app does not show today.
- Before (all nine, identical): "The app keeps all six columns only while the table is wider than 900 px, which takes a window of about 1210 px or more with the sidebar closed: at 1160 px the table is about 850 px (measured with the app's CSS), so at exactly this width the app already hides the Version column, as it does at 560 px and with the sidebar open (orbyn-engineering #1222, settingsDesign.css; provider-list-narrow draws that arrangement). This frame shows the six-column table of a window about 50 px wider than drawn."
- After: "The six columns, Version included, are the wide arrangement of the table: the app hides Version when the table is 900 px wide or less (orbyn-engineering #1222, settingsDesign.css). The table is the settings body less 28 px of padding on each side, and the settings body is capped at 920 px (pages.css), so the table is never wider than 864 px, at a window of 1240 px, 1600 px or 2400 px alike (computed from the CSS and measured with it in headless Chrome). As built, the app shows Version at no window width: this frame draws the six columns the app does not show today, and provider-list-narrow draws the table as the app draws it."
- Not relabeled (Beta stays): that is the lead's call. Open question for the lead: drop Version from the wide frames (the app never shows it), or ask the app to lift the 920 px cap on the Providers page.

## (4) engine-acp-list-failed-narrow -> Beta
Label Planned -> Beta, TOC suffix " (Planned)" removed (the only TOC change). Stage identical. Only the Engine host group is Planned, as in the wide twin engine-acp-list-failed (its chip is in the picture).
- Before: "Planned, for the Engine host group only: its ACP-family rows are Planned (the host runs no ACP family yet; see enginehost-list), and the Providers table above it is built and drawn as the app draws it below 900 px." ... later: "The Engine host group under the rows is Planned, as its chip says (the host runs no ACP family yet; see enginehost-list)."
- After: "Beta. The Providers table is built and drawn as the app draws it below 900 px. The Engine host group below it is Planned (its ACP-family rows are not run by the host yet; see enginehost-list): its chip says so, and the rest of the frame is built." The later duplicate sentence is removed.

## Checks (CI off, temporary)
- Script assertions above; html.parser: 122 unbalanced before and after (the page's void and svg tags), 146 open at EOF in both.
- By eye: `account` (the only changed picture) after the final edit, Light, Dark, Dim, one image at a time (fresh headless Chrome per theme, from a copy with `<meta charset="utf-8">`): one-line hint, centred, readable, card and Planned pill intact.
- Caption-only frames: stage asserted identical in the script; text proofread (diff of the captions).
- Not verified: the app was not run live; the 864 px figure is the CSS rendered in a scratch page with the app's own stylesheets, not a live window. Contrast scan not run (no colour or surface change).
