# Pass 205: Reveal here on an env set's saved value is kept (Planned, with a condition)

Built by `kit/fix_engineer_pass_205.py` (standalone like pass 203: edits the three artifacts in place, idempotent, second run prints "already applied", asserted counts, bytes outside the changed sections identical, section ids and order stable, `html.parser` balance not worse; `engineer-designs.html` is balanced).

## Ruling

Lead: Reveal here for an environment set's keychain values stays. It is a different feature from the rejected Reveal on a block's output (pass 203): the person reads their own saved value, on their own device, at their own click; they stored it in the keychain themselves, and it is not redacted command output. It stays Planned. The frame must say the value is never in agent context, logs, audit rows or the thread.

## Changes (captions and notes only, no picture changes)

| frame | file | change |
|---|---|---|
| `workflow-env` | engineer-designs | caption: Reveal here is kept and stays Planned (not built), one clause on how it differs from the rejected block reveal (`redact-revealed`), and the sentence "The value is never in agent context, logs, audit rows or the thread."; notes the app's value-form hint ("Orbyn never shows it again") changes when it is built; label stays Beta (the frame is mostly built) |
| `library-rows` | components | Secret value note: Reveal here marked Planned, for the person who saved it, not the rejected block reveal, plus the same sentence |
| `crew-ledger-masked` | crew-designs | "The app has no Reveal control anywhere" narrowed to the ledger and pointing at `workflow-env`, so it no longer contradicts the Planned env reveal |

Checked and left alone: `redact-block`, `redact-chip`, `redact-revealed` (about block output, rejected), `english-redacted` ("no Reveal in the input", true), `crew-ledger-redaction-locked` and `crew-ledger-*` footers ("nothing to reveal here", ledger only).

## App check (origin/main 9938b23bb, git fetch and git show only)

- The app draws no Reveal on an env value: `web/src/features/library/Pages.tsx` (EnvSetPage doc comment) and `LibraryPanel.tsx` list "Reveal here" as not drawn, "the contract has no route". So the frame is right to call it Planned.
- Values are kept in the OS keychain (`docs/crew.md` W9; `ValueForm.tsx` hint). That matches the premise.
- Differs from the frame once built: `ValueForm.tsx` tells the person "Orbyn never shows it again", and the page draws one fixed mask by design. Building Reveal here means changing that hint and adding a read route; the frame's caption says so.
- Stale, for the app's owner: `docs/crew.md` line 1764 ("A reveal hides after 2 minutes ...") still describes the rejected block reveal.

## Not verified

- That a future read route would keep the value out of agent context, logs and audit rows: there is no route yet, so the condition is a requirement on the design, not a checked property.
- No picture changed, so no Light, Dark or Dim by-eye pass was run; only the assertions above.
