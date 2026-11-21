# Pass 29: About card for a downloaded update (Engineering #514)

New frame `s-x-about-update-downloaded` (904 to 905 screens), cloned from `s-x-about` by `kit/fix_engineer_about_downloaded_update_514.py` (idempotent, counts asserted, second run a no-op, bytes outside the new section identical except one TOC link and the count).

Code (read only, orbyn-engineering origin/main): `AboutSection.tsx` `useDownloadedUpdate`: when the app phase is ready or installing the card adds "Update <latest> downloaded" and, at its end, Later (small, quiet) and Restart to update (small, primary); Later hides it until the page reopens; Restart is disabled while installing or without `can_apply`; a failed restart shows `field-error` under the card.

Planned or built: the coordinator asked for Planned, but the code already has the card, so it is drawn as built and labelled After the beta like every update frame (code decides). Say so if Planned is still wanted.

Also: s-x-about is unbalanced for html.parser by the usual one-div slip; the new section is written balanced.

Views: Light, Dark and Dim, seen whole after the last edit (fresh headless Chrome per image). Contrast (rendered): Update line 5.64 / 6.67 / 7.43, Later 9.59 / 10.16 / 10.37, Restart to update 18.88 / 21.00 / 17.00; lowest text in the frame is the unchanged sidebar hint at 4.17 / 5.34 / 6.09. Overflow, clip and overlap scan: none; an injected overlap over the heading was flagged in all 3 runs.
