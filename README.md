# orbyn-designs

Public design library for the Orbyn product line (`designs.orbyn.dev`): standalone HTML frame galleries, motion specs, shared design briefs, brand marks, and generator scripts.

> **Scope & intended use:** `orbyn-designs` and `designs.orbyn.dev` are maintained **for engineers and contributors working on Orbyn products only** — not as a design system, UI kit, or brand package for third-party or unrelated products. Orbyn names, product identities, and brand/logo marks remain reserved under the Trademark Notice in [LICENSE](LICENSE).

## Repository layout

- `tokens/` — single source of truth design tokens (`tokens/native-tokens.json`) driving the Pure Rust GPUI desktop app, Web/PWA, iOS SwiftUI, and Android Compose.
- `artifacts/` — standalone HTML design pages for each product and surface (listed with their reference URLs in `artifacts.json`). Primary Orbyn Engineering spec: `artifacts/native-gpui-designs.html`.
- `previews/` — iframe previews used by the `orbyn.dev` Designs page (`artifacts/orbyn-dev-designs.html`).
- `assets/` — Orbyn product marks and icon exports (`assets/README.md`).
- `briefs/` — shared design-match rules and feature briefs (`briefs/orbyn-house-rules.md`).
- `briefs/orbyn-house-rules.md` — shared Orbyn UI/UX house rules across all product repositories.
- `kit/` — Python generators and pass scripts that build or update pages in `artifacts/` (primary Orbyn Engineering generator: `kit/build_native_gpui_designs.py`).
- `studio/` — local Design Manager web app, Node server, and native macOS wrapper (`Orbyn Designs.app`).
- `tools/catalog/` — frame catalog extractor, builder, and verifier (`catalog/`, generated locally and gitignored).
- `tools/pr-preview/` — Playwright-based renderer and test suite that screenshots changed frames in Light, Dark, and Dim for pull request review; see [CONTRIBUTING.md](CONTRIBUTING.md).
- `audit/` — design parity and copy-audit notes.

## Quickstart & Orbyn Ecosystem

### Inspecting designs locally

Clone the repository and pull the latest `main` before reading or matching frames (avoid working from stale temporary copies):

```bash
git clone https://github.com/orbyn-dev/orbyn-designs.git
cd orbyn-designs
```

- **Browse a design page:** open any file under `artifacts/` directly in your browser (for example, `open artifacts/native-gpui-designs.html` on macOS or `xdg-open artifacts/native-gpui-designs.html` on Linux). Use the frame switcher and theme controls (`Light`, `Dark`, `Dim`) inside the page.
- **Regenerate / verify the Orbyn Engineering GPUI & Unified Web/Mobile gallery:**
  ```bash
  python3 kit/build_native_gpui_designs.py --dry-run
  ```
- **Run the PR preview tests:**
  ```bash
  cd tools/pr-preview
  npm test
  ```

### Matching designs when contributing to Orbyn repos

When implementing or updating UI in an Orbyn product repository:

1. Locate the target frame id in `artifacts/<product>-designs.html` (for Orbyn Engineering, use `artifacts/native-gpui-designs.html` and `tokens/native-tokens.json`).
2. Match the drawn layout, copy, tokens, and states across **Light**, **Dark**, and **Dim** themes (and both desktop and narrow/phone widths where shown).
3. Reference the artifact file and frame id(s) in your app pull request description. If a needed state or screen is not yet drawn, open a design PR here first; see [CONTRIBUTING.md](CONTRIBUTING.md).

### Orbyn Ecosystem

- **Documentation:** [orbyn-doc](https://github.com/orbyn-dev/orbyn-doc)
- **Product repositories:**
  - [orbyn-engineering](https://github.com/orbyn-dev/orbyn-engineering)
  - [orbyn-engine](https://github.com/orbyn-dev/orbyn-engine)
  - [orbyn-compute](https://github.com/orbyn-dev/orbyn-compute)
  - [orbyn-planner](https://github.com/orbyn-dev/orbyn-planner)
  - [orbyn-notes](https://github.com/orbyn-dev/orbyn-notes)
  - [orbyn-recap](https://github.com/orbyn-dev/orbyn-recap)

## Building Orbyn Designs.app

`studio/` provides a local Design Manager UI and native macOS wrapper (`Orbyn Designs.app`) backed by `tools/catalog/`.

1. **Install dependencies:**
   ```bash
   npm --prefix studio install
   ```
2. **Extract the local catalog** (generates the gitignored `catalog/` directory from `artifacts/*.html`):
   ```bash
   npm run catalog:extract
   ```
3. **Run in development mode** (Vite UI + local Node API server):
   ```bash
   npm run studio:dev
   ```
4. **Build and install `/Applications/Orbyn Designs.app` on macOS** (requires Node.js and Xcode Command Line Tools for `swiftc`):
   ```bash
   npm run studio:macos
   ```
   By default, the app maintains a shallow mirror of `main` under `~/Library/Application Support/Orbyn Designs/orbyn-designs-mirror/`. Use **File → Open Designs Folder…** to browse a local checkout after running `npm run catalog:extract`.

## Edit and publish workflow

Changes to `artifacts/`, `previews/`, `briefs/`, and `kit/` go through pull requests; see [CONTRIBUTING.md](CONTRIBUTING.md).

1. Edit the target page in `artifacts/` (or update/run the generator in `kit/` and write its output to `artifacts/`).
2. Run checks (`npm test` in `tools/pr-preview/`, plus HTML balance / duplicate-id checks on edited artifact files).
3. Commit on a branch, push, and open a pull request using the PR template.
4. Maintainers review the **Design preview** screenshots and merge. Maintainers also keep published Artifact server URLs in `artifacts.json` in sync with `main`.

## External planning documents

Three high-level planning documents live in the Docs service rather than as files in this repository (Product Line Plan, Monetization Plan, and Domains and Hosting Plan). They are listed under `not_here` in `artifacts.json`.

## License & Scope

`orbyn-designs` (`designs.orbyn.dev`) is published for engineers and contributors building Orbyn products, not for third-party or unrelated products. Code, design HTML/CSS galleries, briefs, and documentation in this repository are licensed under the **MIT License** with a **Trademark Notice** covering Orbyn names and brand/logo marks under `assets/*-logo/` and `assets/family-sheet.*`. See [LICENSE](LICENSE) for full terms.
