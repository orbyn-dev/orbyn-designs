# Orbyn Notes logo

Approved direction: Planner's ring and ink dot at 12 o'clock, with two round-ended
text lines inside the ring, the second shorter. No green accent or page outline.
Planner's geometry stays unchanged: ring radius 124.5, ring and text stroke 29,
dot radius 31, on a 512-unit grid. Light is near-black `#1A1A1A` on off-white
`#F4F3EE`; dark reverses the ink on `#101010`.

## SVG and PNG exports

| Files | Use |
| --- | --- |
| `app-icon-1024-light.svg`, `.png` | 1024 px app icon: off-white rounded tile, transparent outer padding |
| `app-icon-1024-dark.svg`, `.png` | Dark variant with the same geometry |
| `tile-512-light.svg`, `.png` | 512 px rounded tile, without outer padding |
| `tile-512-dark.svg`, `.png` | Dark rounded tile |
| `symbol.svg`, `symbol-512.png` | Mark only on a transparent background, 512 px |
| `symbol-dark.svg` | Off-white mark for dark backgrounds |
| `symbol-16.svg`, `symbol-20.svg`, `symbol-24.svg` | Hand-set small sizes |

The remaining files are the matching tray, favicon, Windows and macOS icon exports.
Use the hand-set small sizes at 16–24 px; do not scale the large symbol down.

## Source and rebuild

Edit the Notes definition in `kit/logo_family.py`; do not redraw individual exports.
From the repository root:

```sh
python kit/logo_family.py --product notes
python kit/fix_logo_family.py --refresh-notes
```

The Notes brand frames are in `artifacts/notes-designs.html` (`logo-mark`,
`logo-app-icon`, `logo-small-sizes`, `logo-mono-tray`, `logo-about`,
`logo-blank-state`). The family comparison is in Components › `logo-family`.
