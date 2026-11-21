# Pass 47: parity frames to Beta, and Engineering 1's answers on batch 2 (rebuilt on main ccf00c37)

Script: `kit/fix_engineer_parity_beta.py` (frame sources `kit/pb_frames_a.py`, `pb_frames_b.py`, revised). Idempotent, a pure function of the page and the kit; a second run says nothing to do. It regenerates the 58 `pb-*` sections in place (same ids and order), relabels 10 `device-fold-*` and 12 `pc-*` sections, and changes the `pb-*` group header and TOC titles. Nothing else in the page changes (no section added or removed, screen count unchanged).

## Rule applied
Every frame of an in-scope parity row is Beta (the owner wants it all done; Engineering 1 builds it this sprint). Planned stays only for excluded rows (A54, P20, H35, I24, the H24 3D model) and rows the lead kept out (Crew Review queue, worker tools in Code Mode). None of the frames below falls in those groups, so none stays Planned.
- 33 `pb-*` frames: Planned to Beta (pill, section label, opening word, source note, inner pills). `pb-h10-rename` is Beta too (the Rename column pill is gone; the note says the service gets a rename call with the page). Notes that said "not in the app" now say "Beta" and that Engineering 1 builds it this sprint, in the words of the other Beta frames. Text that describes today's behaviour is kept.
- `device-fold-*` (10, H24 2D hinge and H25 fold): title suffix "(Planned)" removed, "Beta." opening, the Device tab pill is Beta, and the Device tab sentence says Engineering 1 builds it this sprint. TOC titles lose "(Planned)".
- `pc-b8-*` (4), `pc-b43-*` (5), `pc-k36-*` (2), `pc-d27-save-file`: Planned pill to the Beta label, "Planned:" sentence to "Beta, built this sprint:". `pc-b61-*` and `pc-c19-*` were Beta already.
- Group header: "Parity batch 2: browser, devices and settings (Beta)".

## Engineering 1's answers
1. Welcome opens only on the first run (no project, setup not done: `WelcomeWizard.tsx`), with no palette path. The three `pb-k59-*` frames and the narrow one no longer say it opens from the palette (that sentence was mine, from the palette's own command list, not from the code); the left bar is now the empty one, the note says it goes away once a project exists, and the ids are unchanged (`pb-k59-reopened` is titled "first run with recent projects"). Recent projects there are the ones found on this computer.
2. The Welcome heading is "Agents" (already so in the frames; "Engine for new threads" stays the Settings label only).
3. Browser profiles page after Worktrees: unchanged.
4. K15 inspector does not close Settings: it hides Settings' modal layer and dims the app (a 14 % scrim under the bar and the outlines); Esc or Cancel brings Settings back as it was. `pb-k15-picking`, `-unmapped` (dim added, notes), `-selected`, `-cancelled` (notes). The theme editor frames now use the breadcrumb Settings › Appearance › Theme editor instead of the back link.
5. Breadcrumb replaces the back link on a wide window, the back link stays on a narrow one: `pb-k55-page`, `-sub-page`, `-deep-link`, `-unknown` have the breadcrumb and no back link; `pb-k55-narrow` has "Back to Appearance". Notes say so.
6. H16 pointer and footer wording: kept as drawn. The pointer is a blue ring now (the white ring was lost on the white button in Dark and Dim).

## Changed frames
Pixels changed (43 frames, each viewed by eye in Light, Dark and Dim, 129 images, one at a time): `device-fold-` picker, unfolded, working, folded, unfolded-again, none, error, narrow, hinge, hinge-narrow; `pb-h10-` list, create, create-invalid, rename, clear-confirm, cleared, in-use, delete-confirm; `pb-h2-` invalid-token, address-bar; `pb-h16-agent-active-narrow`; `pb-h36-narrow`; `pb-k15-` start, picking, selected, shared, unmapped, cancelled; `pb-k26-` cadence, pause-rules, paused, unavailable; `pb-k55-` page, sub-page, deep-link, unknown, narrow; `pb-k59-` reopened, engine-chosen, engine-failed, narrow; `pc-b8-converting`, `pc-b43-rejected`. Of these, `pb-h2-*`, `pb-h16-agent-active-narrow`, `pb-h36-narrow` and the two `pc-` frames differ only in a spinner or caret phase, not in content.
Text only (page text, section label, pills outside the frame; pixels identical): the other 37 `pb-*`, `device-fold-*` and `pc-*` sections of the three groups, 58 + 10 + 12 = 80 touched in all.

## Scans (80 frames x 3 themes, 4570 text rects each)
Contrast from rendered pixels: 0 below 4.5 (min 4.89 Light, 4.83 Dark, 5.08 Dim; disabled controls and text under a scrim, a dialog or the inspector's dim are skipped and counted: 60 and 279). 0 clipped, 0 outside the frame. Overlap scan proven by an injected overlap; its 2 hits per theme are the device menu over the device screen in `device-fold-picker`, a popover by design, unchanged from main.
Rendering note: the page has no `<meta charset>`, and headless Chrome sometimes guesses the encoding wrong on the 11 MB file (mojibake in `·` and `…`); all renders and scans here were of a copy with `<meta charset="utf-8">` in front, which is how a served page is read.

## Open questions
- `device-agent-driving` and the other device frames outside this change still carry a Planned Device tab pill; the lead may want them Beta too.
- Where the Welcome Recent projects come from on a first run (the agents' history, as in the merged Welcome frames).
