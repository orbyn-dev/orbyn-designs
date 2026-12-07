# Contributing to orbyn-designs

Thank you for contributing to Orbyn's public design library (`designs.orbyn.dev`). All changes go through pull requests reviewed by maintainers; nobody commits directly to `main`.

> **Scope:** `orbyn-designs` and `designs.orbyn.dev` exist **for engineers and contributors working on Orbyn products only** — not for third-party or unrelated products. Pull requests must serve an Orbyn product repository or shared Orbyn design spec, and Orbyn brand/logo marks remain protected by the Trademark Notice in [LICENSE](LICENSE).

For broader Orbyn documentation and project guides, see [orbyn-doc](https://github.com/orbyn-dev/orbyn-doc).

## When an app's UI changes

1. Check `artifacts/` first. If the frames you need are already drawn, you do not need a design PR here—implement the frames in the target app repo and cite the artifact file and frame ids in your app PR.
2. If the designs do not show a needed state, row, or layout, propose the design change here first:
   - Fork or create a branch (`feat/`, `fix/`, or `docs/` plus a short purpose).
   - Update the relevant file in `artifacts/` (or its generator in `kit/`).
   - Open a pull request using `.github/pull_request_template.md`.
3. For same-repository branches, GitHub Actions posts a **Design preview** comment within a few minutes with screenshots of every changed frame (before and after, in Light, Dark, and Dim) plus a downloadable bundle of changed pages. For external fork PRs (or if the preview comment is missing), attach before/after screenshots under **Preview** in the PR description.
4. Once reviewed and merged, maintainers sync any published Artifact server URLs listed in `artifacts.json`.
5. Link the merged design PR in the corresponding app pull request.

## Guidelines

- `main` is the source of truth for all Orbyn design specs.
- Keep pull requests focused: one design change or closely related screen family per PR, noting which app change or issue it serves.
- Pull `main` before inspecting or branching so you are working against current frames.
- Test and verify Light, Dark, and Dim themes (and narrow/phone widths where applicable).
- Update `briefs/` via pull requests using the same review process.
- Never commit secrets, API tokens, credentials, local machine paths, or personal data. All example users, keys, and URLs in mockups must be clearly fictional placeholders.
- Run `npm test` inside `tools/pr-preview/` when changing preview tooling or `artifacts/planner-designs.html` / `kit/build_planner.py`.

## Reviewing a design pull request

1. Read **Decision needed** and **Look at first** at the top of the PR description.
2. Check the **Design preview** comment (or attached screenshots). "After" is shown first and "Before" is folded under it; Dark and Dim are folded under each frame. Frames beyond the first twelve are listed by id and included in the workflow artifact download.
3. For interactive click-throughs, download the workflow run artifact from the link at the end of the comment, unzip it, and open the page in a browser.
4. Confirm the checklist items (theme contrast, exact copy, placeholder hygiene) before approving and merging.

The preview workflow covers frames in `artifacts/` and pages in `previews/` (`.github/workflows/design-preview.yml`, `tools/pr-preview/`). Screenshots for same-repository PRs are stored temporarily on the `pr-previews` branch and cleaned up when the PR closes (`.github/workflows/design-preview-cleanup.yml`).

## License

By contributing to this repository, you agree that your contributions will be licensed under the MIT License in [LICENSE](LICENSE) (subject to the Trademark Notice for Orbyn brand marks).
