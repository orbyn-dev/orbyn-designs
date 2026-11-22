# Pass 64: the Snap Shot frames follow docs/snapshots.md

Built on origin/main fbdce10f by `kit/fix_engineer_snapshots.py` (one new script). Idempotent: a second run prints "already applied", bytes identical. 20 new ids, 14 rebuilt in place (ids stable), 1403 screens. Read against app origin/main 8c916add0 (read only): `docs/snapshots.md` (#1143, #1144), `docs/parity.md` H33, H34, K49, `web/src/features/settings/sections/DesktopApp.tsx`, `desktop/src-tauri/src/system.rs`, `crates/orbyn-contracts/src/shell.rs`.

## What the code says (code decides)
- No Snap Shot code exists in web, desktop or crates (only the Accessibility and Screen Recording rows in General > Desktop app). Every Snap Shot frame is therefore Planned (heading label, in-frame pill); no Beta. Windows stays Planned until it has run on a Windows machine (doc).
- Contract: capture the frontmost window of another app from the shortcut or the composer button (no picker, no region); off by default; accessibility text off by default; default chord Cmd+Shift+9 (Ctrl+Shift+9 on Windows), both-Shift and modifier pair Planned; draft chip never auto-sent; Orbyn's own windows and password managers never captured; failures permission, no_window, too_large, capture_error, timeout (10 s); Linux supported=false hides every control.

## Frames
Settings: snapshot-settings-off (new, default), snapshot-settings (on), -shortcut, -conflict, -excluded (new), -accessibility (new), -windows (new), -linux (now shows no Snap Shot control), -off-narrow, -narrow, -excluded-narrow (new).
Thread: snapshot-composer-button, -narrow (new), snapshot-draft, -details, -capturing (was a window picker, now a capturing chip), -captured, -no-thread, snapshot-excluded, -narrow (new), snapshot-failed (permission), -failed-no-window, -too-large, -timeout, -error, -failed-narrow (new), snapshot-setup-mac, -asked (new), -denied, -accessibility (new), -granted (new), -setup-windows, -setup-narrow (new), snapshot-narrow.
Removed from the drawn design (disagreed with the doc): both-Shift default, window picker and region mode, Shutter, accessibility on by default, Undo and Open draft on toasts, Linux "not available" row, Sound row in setup.

## Checks (CI off, temporary: these are the local checks)
- Rebuilt on fbdce10f after #408; bytes outside the 34 sections identical except the table-of-contents links and the screen count. Second run a no-op.
- html.parser: 34 of 34 sections balanced, div counts equal.
- By eye: 34 frames x Light, Dark, Dim = 102 images, one at a time from a fresh headless Chrome profile per theme, after the final edit (the only late change, the capturing spinner colour, was re-viewed in all three themes). Wide thread frames were viewed cropped to the composer or toast, dialogs to the dialog, settings to the page; narrow and details frames mostly whole.
- Scripted: contrast from rendered pixels over 1850 text rects per theme, min 5.22 Light, 5.69 Dark, 6.13 Dim (43 disabled and 624 covered rects skipped); clip, outside and overlap scans 0 flags (one 2 px clip in snapshot-settings-accessibility fixed by height); an injected overlap was flagged in each theme. The scan tool fails on `color(srgb ...)`, so a patched scratch copy was used.

## Changed, not re-viewed
- The paragraph under each heading and the Planned label next to it are not in the screenshots; proofread in the script only.

## Not verified
- No Windows machine: Windows rows are marked Not verified or Planned. The Windows chrome (#391) is not drawn here; Windows frames use the macOS window frame.
- Toast timings (120 ms flash, 6 s) and the 14 px toast margin come from the earlier design, not the doc.
