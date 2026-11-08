# Changing a design

Every design change goes through a pull request that the owner reviews. Nobody commits to `main`.

## When an app's UI changes

1. The engineer asks the designer for the screen or state (the "ask a designer" rule). Nobody draws a new screen in the app first.
2. The designer changes the artifact in `artifacts/` on a branch (`feat/`, `fix/` or `docs/` plus a purpose).
3. The designer opens a pull request here using the template.
4. The owner reviews and merges. A bot posts a **Design preview** comment on the pull request within a few minutes: screenshots of every changed frame, before and after, in Light, Dark and Dim, with the changed pages as a download. The owner reviews from that comment and the template's "Review in one minute" section; the designer does not paste HTML or screenshots by hand unless the comment is missing.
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

## Reviewing a design pull request

1. Read **Decision needed** and **Look at first** at the top of the description.
2. Open the **Design preview** comment. "After" is shown first and "Before" is folded under it; Dark and Dim are folded under each frame. Frames beyond the first twelve are listed by id and are in the download.
3. For a click-through, download the workflow run's artifact from the link at the end of the comment, unzip it and open the page in a browser.
4. Merge when the look is right. Publishing the artifact is the designer's next step.

The preview covers frames in `artifacts/` and pages in `previews/`. It needs no setup: it runs on every pull request that changes them (`.github/workflows/design-preview.yml`, `tools/pr-preview/`). Screenshots live on the `pr-previews` branch, one folder per open pull request, and are removed when it closes. If that branch ever grows large, delete it; the next run recreates it.
