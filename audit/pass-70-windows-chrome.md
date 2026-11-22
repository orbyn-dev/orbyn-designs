# Pass 70: Windows chrome and folder browsing, redrawn from the code (replaces #391)

Built on origin/main 128143ab by `kit/fix_engineer_windows_chrome.py` (one new script). Idempotent: a second run prints "already applied". 17 frames added, none changed; bytes outside the new sections are identical except the 17 TOC links and the screen count (1414 to 1431), asserted by the script. Code read-only (app main 7d9e33752: chrome.rs, menu.rs, window_actions.rs, main.rs, folder_picker.rs, TitleBar.tsx, EnvironmentIdentity.tsx, AddProjectPalette.tsx, FolderBrowser.tsx, repos/Dialogs.tsx, Scan.tsx, folder.ts, Dialog.tsx, states.tsx, shell.css, base.css, pages.css, routes/projects.rs browse, util.rs canonicalize; muda 0.20 source for the Windows menu items).

## Frames
- Chrome: windows-native-frame (Beta, the window today), windows-integrated-toolbar, -compact, -menu (File), -menu-edit, -menu-view, -menu-window (all Planned).
- Folder (all Beta): win-folder-native-return, win-folder-native-failed, win-folder-web-fallback, win-folder-root, win-folder-unc, win-folder-loading, win-folder-error, win-folder-empty, win-folder-long, win-folder-narrow.

## Review defects of #391 and the fix
1. TOC: every frame has a link (script asserts it).
2. Integrated toolbar is Planned; the true state (Frame::Native) is drawn as windows-native-frame.
3. Bar content follows TitleBar.tsx (sidebar button, Back, Forward, pill, "N waiting on you" in Ledger only); no brand, no location text. The page is the existing shell-ledger frame (its unified bar and pill/waiting position reused).
4. Compact frame: Small layout (sidebar is a drawer), drawn at 880 px (a header with its actions does not fit between the bar's end block and the title at 720); nothing truncates in the bar because the code does not. Truncation drawn only on .browser-path (ellipsis at its end).
5. Menu contents from menu.rs; Edit, View, Window drawn; close-to-tray stated; no F10/Alt, no "native popup".
6. Folder browsing: palette always opens FolderBrowser; native dialog only behind Browse... (Add a folder), with the real failure sentences.
7. FolderBrowser states with Windows paths: Up, read-only path, Add this folder, loading, error with Retry, empty; no Cancel, no editable path, no chevrons.

## Checks (CI off, temporary: these are the local checks)
- Script: counts asserted, second run no-op, bytes outside the new frames identical to main.
- html.parser: the 17 new sections balanced (11 older runpage-* sections are unbalanced in the same rough check, not touched).
- By eye: all 17 frames x Light, Dark, Dim (51 images), one at a time, fresh headless Chrome per theme, after the last edit (a CSS fix for the red error line in win-folder-native-failed came last; that frame was re-rendered and re-viewed in all three themes). None left "changed, not re-viewed".
- Scripted (tools/frame-contrast-overlap.mjs): contrast min 5.03 Light, 5.69 Dark, 6.18 Dim, nothing below 4.5; 15 disabled texts skipped, 425 covered texts (page under the scrim) skipped. Overlap flags only in the four Menu frames (popup over page text, expected). Clip flags only the ellipsis on the long path (intended). Injected overlap flagged in each theme (4).

## Findings for the lead (not changed here)
- devices-list-windows and acct-settings-signed-in-windows say the Windows build has no traffic lights and Minimize/Maximize/Close at the title bar's right end; the code keeps the native frame. Another agent owns wording sweeps; flagging.
- After a failed folder read in FolderBrowser, Up is disabled (data is dropped when the key changes): Retry or Close is the only way out.
- FolderBrowser lists no drives, so another drive is reached by typing a path or via Browse... in Add a folder.

## Not verified
- Nothing ran on Windows. The menu items come from menu.rs and the muda source: Toggle Full Screen is unsupported on Windows in muda, drawn dimmed on that reading only; the accelerator texts of the predefined items are from muda, not seen on screen.
- UNC behaviour is read from std::path and util::canonicalize, not run against a share.
- Environment pill tooltip text (environment_label) is not drawn.
