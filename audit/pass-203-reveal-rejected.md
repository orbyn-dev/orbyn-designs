# Pass 203: Reveal here / Hide again on a block is rejected

Built by `kit/fix_engineer_pass_203.py` (standalone like pass 202: edits the two artifacts in place, idempotent, second run prints "already applied", asserted counts, bytes outside the changed sections and the one table-of-contents entry identical, section ids and order stable, `html.parser` balance checked; `crew-designs.html` was already unbalanced for `html.parser` before this pass, so only "not worse" is asserted there).

## Ruling

Lead: Reveal here is rejected. The service redacts a block's command, working directory and output before it stores them and again before it answers (`docs/command-blocks.md`, Security and Decisions 5), so the original is never kept. A reveal would need stored secrets: a security regression. It is not Planned and needs no further decision.

## App check (origin/main 9938b23bb, git fetch and git show only)

- A search of `web/src`, `crates` and `docs` finds no Reveal or Hide again on a block (only Reveal in Finder, and an unrelated "reveal" in other words).
- Two notes, unchanged by this pass: `web/src/features/library/LibraryPanel.tsx` and `Pages.tsx` list "Reveal here" as not drawn for an env set (a keychain value the person typed: another feature, left alone). `docs/crew.md` line 1764 still says "A reveal hides after 2 minutes or when the person leaves the thread" under Redaction: stale against the ruling, for the app's owner to fix.

## Changes

| frame | file | change |
|---|---|---|
| `redact-revealed` | engineer-designs | label Planned to **Rejected**; caption gives the reason and drops "needs Engineering and security to decide"; the picture that proposed the reveal is replaced by a dashed "Rejected." note (the idiom of `editor-tab-menu`, "Removed"); id kept; table-of-contents entry now ends "(rejected)" |
| `redact-block` | engineer-designs | Reveal here button removed from the "2 values hidden" line (the line itself stays Planned); caption no longer promises Reveal and says it is rejected |
| `redact-chip` | engineer-designs | Reveal here button removed from the "2 hidden" line; caption says it is rejected |
| `crew-ledger-redaction-locked` | crew-designs | the sentence "Reveal exists where a value was shown on your own computer, in the terminal block, and it stays local." removed from the footer line (it promised a reveal that is rejected) |

Left alone on purpose: `english-redacted` ("There is no Reveal in the input", true), `crew-ledger-masked` ("The app has no Reveal control anywhere", true), `workflow-env` and `components.html` (library-rows) where Reveal here is about an env set's keychain values, not redacted block output. Settings › Secrets frames never drew or promised a Reveal.

## By eye

`redact-block`, `redact-chip` and `redact-revealed` in Light, Dark and Dim (`tools/frame-pixels.mjs`, scratch copy with a utf-8 meta). `tools/frame-contrast-overlap.mjs` on the three frames: minimum contrast 5.45 (Light), 5.2 (Dark), 5.51 (Dim), no text below 4.5, no overlap, clip or overflow. The new Rejected note sits outside the tool's `.app` scope, so its contrast was read from the pixels: 6.28 (Light), 7.78 (Dark and Dim). Not looked at: a phone width (these frames have none).
