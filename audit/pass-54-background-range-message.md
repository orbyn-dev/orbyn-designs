# Pass 54: the background create form says why Create is off (Beta, proposed wording)

Built on origin/main 640599d0 by `kit/fix_crew_background_range_message.py` (run by `kit/crew.py` after `fix_crew_background_daily_budget.py`). Idempotent: a second run is byte-identical. Crew page 495 to 500 screens.

## What the code says (orbyn-engineering origin/main 640599d0, BackgroundCreate.tsx)
- `whole()` returns null for an empty value, a non-integer or a value outside 1..max, and `ready` then keeps Create off. The form says nothing: only the hints name the ranges.
- Fields that can turn Create off: Name (1 to 80), Label (1 to 100, issue label trigger), Every N hours (1 to 720, schedule trigger), Turns (1 to 1000), Minutes (1 to 1440), Runs a day (1 to 1000), Turns a day (1 to 10000). CI workflow and Branch are optional and never turn it off.
- No "Use 1 to N" wording exists in the crew app code; the app's range hints read "1 to N" (+ unit). The wording here is the lead's ruling.

## Frames (Beta; the message is proposed, no app change exists yet)
- Changed in place (fully re-viewed): `background-create-daily-invalid` (1001 runs, 0 turns: "Use 1 to 1000 runs a day", "Use 1 to 10000 turns a day").
- New: `background-create-daily-range-per-run` (0 and 1441: "Use 1 to 1000 turns", "Use 1 to 1440 minutes"), `-empty` (empty and 1.5, issue label trigger), `-hours` ("Use 1 to 720 hours" replaces the field's hint), `-name-label` ("Use 1 to 80 characters", "Use 1 to 100 characters" replace their hints), `-narrow` (520 px window, all four budget numbers out of range).
- Rules drawn: the sentence sits under the field in the field-error style, shows while the value is empty, not whole or outside the range; fields with their own hint (Name, Label, hours) swap it for the sentence as a refusal does; the budgets' shared hints stay; Create stays off; the service's refusal frames are unchanged.

## Proposed (the code does not decide)
All of it: the sentences, their position, the swap of own hints, showing on an empty field from the start (a frame that opens with an empty name would show the sentence at once; the lead may want it only after the first edit or blur). Frame height 1010 px for the narrow frame.

## Checks
- Rebuild: second run byte-identical; bytes outside the 6 sections, their TOC links and the screen count identical to origin/main; html.parser unclosed 0 and mismatched 4, as on origin/main.
- By eye: 6 frames x Light, Dark, Dim = 18 images, one at a time. Defect found and fixed: the narrow dialog's top covered the toolbar row (frame made taller). The five frames not touched after their first view were not re-rendered differently.
- Scripted (not a substitute): contrast from rendered pixels, min 5.61 Light, 5.69 Dark, 6.18 Dim over 199 text rects per theme (5 disabled Create buttons skipped, 259 covered by the scrim skipped); 0 below 4.5, 0 clip, 0 outside. Overlap hits (3, 3, 7, 3, 6 and 0) are all page text behind the scrim against dialog text, none between two dialog texts. Injected overlap flagged (3 without, 6 with).
- CI off (temporary): no CI ran; these are the local checks.

## Open questions
- Show the sentence from the first render (an empty Name when the form opens with a template name is not empty, so it does not arise) or only after the field was touched? Drawn as: while invalid.
- Should the Label hint's second sentence stay beside the range sentence while the label is empty? Drawn: replaced.
