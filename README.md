# orbyn-designs

Private home of the Orbyn design artifacts: the source files behind the pages published to the Artifact server.

- `artifacts/` the published pages, one HTML file each (see `artifacts.json` for the URL of each).
- `previews/` iframe previews used by the orbyn.dev Designs page.
- `kit/` the Python generators that build these pages (`kit.py`, `fix_chrome.py`, `site.py`, `account.py`, `build_eng.py`, and the rest). Run a generator, then copy its output into `artifacts/`.

## Edit and publish

1. Edit the file in `artifacts/` (or regenerate it from `kit/`).
2. Publish the same file path to its URL in `artifacts.json`. Publishing the same path creates a new version at the same URL.
3. Commit and push.

Keep both in step: this repo and the Artifact server should show the same version.

## Not here

Three plan pages are Claude Docs documents, so their content lives in the Docs service, not in a file: Product Line Plan, Monetization Plan, Domains and Hosting Plan. They are listed under `not_here` in `artifacts.json`.
