# Changing a design

Every design change goes through a pull request that the owner reviews. Nobody commits to `main`.

## When an app's UI changes

1. The engineer asks the designer for the screen or state (the "ask a designer" rule). Nobody draws a new screen in the app first.
2. The designer changes the artifact in `artifacts/` on a branch (`feat/`, `fix/` or `docs/` plus a purpose).
3. The designer opens a pull request here using the template.
4. The owner reviews and merges.
5. After the merge, the designer publishes the same file path to its URL in `artifacts.json`, tells the requesting engineer the URL, version and frame ids, and sends Products Research the one-line version note.
6. The app pull request links the design pull request. A UI change in the app with no design pull request here does not merge.

## Building frames that are already drawn

An app PR that only builds frames already in the published designs needs no design PR. It cites the artifact version and the frame ids it builds. Anything the designs do not show (a missing state, an undesigned row, a changed layout) is new design work: ask the designer and it goes through a design PR first.

## Rules

- `main` is the source of truth. Published versions follow `main`, not the other way round.
- One design change per pull request, with the app change it serves named in the description.
- Engineers read from a current clone (`git pull` first) and do not edit `artifacts/` themselves. Ask the designer.
- Briefs in `briefs/` change the same way.
- Never put secrets, tokens or personal data in this repo.
