# orbyn-designs

Private home of the Orbyn design artifacts: the source files behind the pages published to the Artifact server.

- `artifacts/` the published pages, one HTML file each (see `artifacts.json` for the URL of each).
- `previews/` iframe previews used by the orbyn.dev Designs page.
- `tools/pr-preview/` renders the frames a pull request changes (before and after, Light, Dark and Dim) for the owner's review; see [CONTRIBUTING.md](CONTRIBUTING.md).
- `kit/` the Python generators that build these pages (`kit.py`, `fix_chrome.py`, `site.py`, `account.py`, `build_eng.py`, and the rest). Run a generator, then copy its output into `artifacts/`.

## Always work from here

This repo is the one place for the design files and the briefs that go with them (`briefs/`). Never read designs or briefs from a temp or scratchpad folder: those copies go stale. Local clone: `/Users/anhdang/Documents/Github/orbyn-designs`. Pull before you read.

## Edit and publish

Changes go through a pull request the owner reviews; see [CONTRIBUTING.md](CONTRIBUTING.md). The steps below are what the designer does on that branch.

1. Edit the file in `artifacts/` (or regenerate it from `kit/`).
2. Commit, push the branch and open a pull request.
3. After the owner merges, publish the same file path to its URL in `artifacts.json`. Publishing the same path creates a new version at the same URL.

Keep both in step: this repo and the Artifact server should show the same version.

## Not here

Three plan pages are Claude Docs documents, so their content lives in the Docs service, not in a file: Product Line Plan, Monetization Plan, Domains and Hosting Plan. They are listed under `not_here` in `artifacts.json`.

## Briefs

- `briefs/engineering-design-match/BRIEF.md`: shared rules for every Orbyn Engineering design-match worker.
