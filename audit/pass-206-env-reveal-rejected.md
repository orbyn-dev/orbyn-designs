# Pass 206: Reveal here on an env set's keychain value is rejected (reverses pass 205)

Built by `kit/fix_engineer_pass_206.py` (standalone like pass 205: edits the three artifacts in place, idempotent, second run prints "already applied", asserted counts, bytes outside the changed sections identical, section ids and order stable, `html.parser` balance not worse; `engineer-designs.html` balanced).

## Ruling

Lead: Reveal here for an env set's keychain values is rejected, and pass 205's "kept, Planned" is reversed. The app tells the person "Orbyn never shows it again" and draws one fixed mask by design, with no read route. A Reveal would contradict that promise and add a secret-read route. A secret kept in the keychain is write-only to the screen: the same reason family as the rejected Reveal on a block's output (`redact-revealed`, pass 203).

## Changes (captions and notes only)

| frame | file | change |
|---|---|---|
| `workflow-env` | engineer-designs | "Reveal here ... kept and stays Planned", the "different feature" sentence, the never-in-context sentence and "that hint changes with it" replaced by: Reveal here is rejected, not Planned, with the reason; nothing replaces it (Replace value changes a value). Frame stays Beta; id, label and table-of-contents entry unchanged (the frame is not rejected, one control is) |
| `library-rows` | components | Secret value note: "Reveal here (Planned, not built)" replaced by "Reveal here is rejected" and the reason |
| `crew-ledger-masked` | crew-designs | back to "The app has no Reveal control anywhere." (true again) |

No picture draws a Reveal control in any of the three frames (checked by searching every "reveal" in the three artifacts), so no picture changed and no Light, Dark or Dim pass was needed.

Checked and left alone: `redact-*` (block output, rejected in pass 203), `english-redacted`, `crew-ledger-redaction-locked`, Reveal in Finder frames, other "reveal" words.

## App check (origin/main 9938b23bb, git fetch and git show only)

- `ValueForm.tsx`: hint "Kept in this computer's keychain. Orbyn never shows it again, and it is not saved anywhere else."
- `Pages.tsx` (EnvSetPage) and `LibraryPanel.tsx`: "Not drawn (the contract has no route): Reveal here, ...". `LibraryPanel.test.tsx:261` asserts no button named Reveal.
- So the app has no Reveal on an env value, and the frames now say it will not get one.

## For the app's owner

The doc comments in `Pages.tsx` and `LibraryPanel.tsx` list "Reveal here" among things "not drawn (the contract has no route)", which reads as pending; it is now rejected. `docs/crew.md` line 1764 ("A reveal hides after 2 minutes ...") is still stale from pass 203.

## Not verified

No picture changed, so nothing was viewed in Light, Dark or Dim. The rendered captions were not looked at in a browser; only the assertions above.
