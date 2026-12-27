# Orbyn product marks

One family. Every mark is a ring (radius 124.5, stroke 29 on the 512 grid) with a dot (radius 31) centred on the ring
and, for most apps, a glyph inside. What changes from app to app: the glyph, the dot's position round the ring and the dot's accent.
All six are shown in Components › `logo-family`, and in `family-sheet.svg` / `family-sheet.png` here (light and dark).

| Folder | Mark | Dot | Accent (light / dark) | Glyph |
| --- | --- | --- | --- | --- |
| `planner-logo/` | Orbyn Planner | 12 o'clock | ink | none |
| `engineering-logo/` | Orbyn Engineering | 1:30 | `c1` blue `#3b82f6` / `#60a5fa` | prompt (chevron, underscore) |
| `notes-logo/` | Orbyn Notes (and Study) | 12 o'clock | ink, matching Planner | two lines of text, second shorter |
| `studio-logo/` | Orbyn Studio | 7:30 | `c3` purple `#a855f7` / `#c084fc` | play triangle |
| `account-logo/` | Orbyn Account | 10:30 | `c4` orange `#f97316` / `#fb923c` | person |
| `compute-logo/` | Orbyn Compute | 4:30 | `c2` green `#16a34a` / `#4ade80` | 2×2 compute cores |
| `orbyn-logo/` | Orbyn (umbrella: orbyn.dev, sign-in, account menu) | none | none | none (the ring alone) |

Study has no mark of its own; it lives inside Notes.

## Files in every folder

Same file set as `engineering-logo/` (its README describes each file in full). `<Name>` is `Orbyn-Planner`, `Orbyn-Notes`,
`Orbyn-Studio`, `Orbyn-Account`, `Orbyn-Compute` or `Orbyn`. `compute-logo/tauri/` also contains the ready-to-copy Tauri bundle files (`32x32.png`, `128x128.png`, `128x128@2x.png`, `icon.png`, `icon.icns`, `icon.ico`, `tray.png`).

| File | Use |
| --- | --- |
| `symbol.svg`, `symbol-dark.svg`, `symbol-mono.svg`, `symbol-512.png` | The mark alone: full colour for light, for dark, one colour (`currentColor`, dot knocked out of the ring), and a transparent PNG |
| `symbol-16.svg`, `symbol-20.svg`, `symbol-24.svg` | Rows, headers, tabs, the OS window icon. Hand-set on the pixel grid; ring and glyph take `currentColor`, the dot takes `--logo-accent`. Not the title bar |
| `tray-template.svg`, `.png`, `@2x.png` | Menu bar and tray, black on transparent (18 and 36 px) |
| `tray-template-white.svg`, `.png`, `@2x.png` | The same in white, for dark taskbars (Windows picks by the taskbar theme; macOS tints the black template itself) |
| `app-icon-1024-light.*`, `app-icon-1024-dark.*` | macOS app icon on the Apple template (824 px tile, radius 184, 100 px clear, no shadow) |
| `<Name>.icns`, `<Name>.ico` | macOS icon set; Windows icon (16 to 256 px) |
| `tile-16-*.svg`, `tile-32-*.svg`, `tile-512-*.svg` | Full-bleed tiles (small sizes have a heavier ring) |
| `favicon.svg`, `favicon-16.png`, `favicon-32.png`, `favicon.ico`, `apple-touch-icon-180.png` | Web favicon set |

## Rules

- Clear space is the dot's diameter (12% of the mark) on every side. Smallest size is 16 px.
- One app mark per place. The unified 44 px title bar carries no mark, except in Orbyn Notes and Orbyn Planner as house rules section 3 allows. No attribution line is added to pull requests.
- Planner and Notes share the ink dot at 12 o'clock; Notes adds two text lines. Other apps use their own glyph, a free dot position (eight, 45° apart; five are taken) and an accent from `c1` to `c4`. Never grey, red or amber.
- Never recolour the dot, stretch the mark, or add a shadow, outline or gradient.
- Copyright line in About panels: "© 2026 Anh Dang".

## Rebuilding

`python3 kit/logo_family.py` writes every folder except `engineering-logo/` (that one is `python3 kit/logo_engineering.py`),
and `family-sheet.*`. Tools: `rsvg-convert`, `iconutil` (macOS), ImageMagick `magick`. Edit the scripts, not the files.
The frames are written by `kit/fix_logo_family.py`.

For the approved Notes mark only: `python kit/logo_family.py --product notes`, then
`python kit/fix_logo_family.py --refresh-notes`. On hosts without the native tools, install
`resvg-py==0.5.0` and Pillow for SVG-to-PNG and icon-container export.
