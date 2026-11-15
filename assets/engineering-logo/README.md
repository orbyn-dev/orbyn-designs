# Orbyn Engineering mark

A ring with a dot on it, as in Orbyn Planner's mark, with a prompt (a chevron and an underscore) inside the ring.
The dot sits at 1:30 and is blue, the one point of colour. Frames: Engineer Designs, section "Brand"
(`logo-mark`, `logo-app-icon`, `logo-small-sizes`, `logo-mono-tray`, `logo-family`, `logo-about`,
`logo-settings-about`, `logo-blank-state`, `logo-cards`).

Everything here is built by `kit/logo_engineering.py` (run from the repo root; it rewrites the same files).
Tools used: `rsvg-convert` (SVG to PNG), `iconutil` (ICNS), ImageMagick `magick` (ICO). Edit the script, not the files.

## Colours

| Use | Value |
| --- | --- |
| Tile, light | `#F4F3EE` |
| Tile, dark | `#101010` |
| Ring and prompt, light | `#1A1A1A` |
| Ring and prompt, dark | `#F4F3EE` |
| Dot, light | `#3B82F6` |
| Dot, dark | `#60A5FA` |

In the app the dot takes `--logo-accent` (the blue `c1`), and ring and prompt take `currentColor`.

## Files

| File | Size | Use |
| --- | --- | --- |
| `symbol.svg` | 512 viewBox | The mark alone, full colour, for light backgrounds |
| `symbol-dark.svg` | 512 viewBox | The mark alone, for dark backgrounds |
| `symbol-mono.svg` | 512 viewBox | One colour (`currentColor`), dot knocked out of the ring |
| `symbol-512.png` | 512 px | The mark on a transparent background |
| `symbol-16.svg`, `symbol-20.svg`, `symbol-24.svg` | 16, 20, 24 | Sidebar, list and dialog rows, settings headers, the OS window icon. Not the title bar. Drawn on the pixel grid; ring and prompt take `currentColor`, the dot takes `--logo-accent` (blue by default). Do not scale the large file down |
| `tray-template.svg`, `tray-template.png`, `tray-template@2x.png` | 18 px, 36 px | Black on transparent, one colour. macOS menu bar template image (macOS tints it). Windows tray on a light taskbar |
| `tray-template-white.svg`, `tray-template-white.png`, `tray-template-white@2x.png` | 18 px, 36 px | White on transparent, for dark taskbars. Windows picks the black or the white file by the taskbar theme. The colour app icon is not used in the tray |
| `app-icon-1024-light.svg`, `.png` | 1024 | macOS app icon. 824 px tile (corner radius 184) centred, 100 px clear, no shadow baked in |
| `app-icon-1024-dark.svg`, `.png` | 1024 | The same, dark variant |
| `Orbyn-Engineering.icns` | 16 to 1024 | macOS icon set built from the above (16 and 32 use the tile drawings below) |
| `tile-16-*.svg`, `tile-32-*.svg` | 16, 32 | Small full-bleed tiles with a heavier ring, for list and Dock sizes and the Windows icon |
| `tile-512-light.svg`, `tile-512-dark.svg`, `tile-512-square-light.svg` | 512 | Full-bleed tile (rounded; the last one square) |
| `Orbyn-Engineering.ico` | 16, 24, 32, 48, 64, 128, 256 | Windows icon |
| `favicon.svg` | 32 viewBox | Web favicon, follows the browser's light or dark setting |
| `favicon-16.png`, `favicon-32.png`, `favicon.ico` | 16, 32, 16/32/48 | Fallback favicons |
| `apple-touch-icon-180.png` | 180 px | Square, full bleed (iOS rounds it) |

## Rules

- Clear space is the dot's diameter (12% of the mark) on every side. Smallest size is 16 px.
- One mark per place: About, the update rows and the blank states carry it; the thread list and the unified 44 px title bar do not.
- Next to Orbyn Planner's mark the two differ by the blue dot at 1:30 and the prompt inside the ring.
- Never recolour the dot, stretch the mark, or add a shadow, outline or gradient.
- The dark tile (`#101010`) on Dark and Dim backgrounds is 1.03 to 1.15:1 by design; its 1 px border carries the edge, as Apple's icons do.
