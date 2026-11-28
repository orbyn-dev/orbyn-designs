# Pass 218: Browser design gaps (H37, H8, H17, H5)

Engineer designs only (`artifacts/engineer-designs.html`, built by `kit/fix_engineer_pass_218.py`). App read from `origin/main` `7d73663d9` with `git show` only; the app was not run, so every claim rests on source and on the tests named. Gap list: `audit/lowest-parity-families-2026-11-30.md`.

Label rule used: Beta only where the web draws it and a named web test covers it; otherwise Planned, with the caption saying "built in the web, no test names it". Words are the app's (the audit's "key and mouse overlays" are **Show navigation keys** and **Show clicks**).

## New frames (18)

| Id | Label | Draws | App file | Evidence |
|---|---|---|---|---|
| x-browser-start | Beta | No preview yet + sentence, nothing else | StartView.tsx | PanelHost.tabs.test.tsx "tells each tab what is waiting while the service is away, and leaves the Browser usable"; e2e browser.spec.ts "a page opens, streams, takes input under control, and tabs close". Sentence itself not asserted. |
| x-browser-start-recent | Beta | Recent pages list | StartView.tsx, browserModel.ts | e2e browser.spec.ts (same test, list "Recent pages"); BrowserPanel.test.ts "keeps recent pages newest first and each once" |
| x-browser-start-servers | Beta | Local servers, Stop only in-checkout | StartView.tsx | e2e workflows.spec.ts "a server from this checkout is listed and can be stopped". No Stop for out-of-checkout and the failure toast are not asserted. Layout unverified (see below). |
| x-browser-start-profile | Planned | Profile select, "None, ends with the tab", in-use choice disabled | StartView.tsx | No test names it. |
| x-browser-start-private | Planned | "This tab is private: its pages stay out of your history." | StartView.tsx, BrowserPanel.tsx | No test asserts the line; SiteIcon.test.tsx "never remembers private icons or restores a public icon into a private tab" covers icons only. |
| x-browser-recording | Beta | Start recording, Max FPS (1/2/5/10, 5), Show clicks, Show navigation keys (tooltip) | BrowserRecording.tsx | BrowserRecording.test.tsx "starts with click and navigation key overlays off" |
| x-browser-recording-active | Beta | Stop recording + "Recording…" with red dot, options hidden | BrowserRecording.tsx | BrowserPanel.recording.test.tsx "a committed start retains Stop and exposes the actual GET failure despite stale false tab data"; dot and words not asserted |
| x-browser-recording-stopping | Beta | Stop recording busy and disabled | BrowserRecording.tsx | BrowserRecording.test.tsx "a late stop receipt never appears beneath a replacement tab" (disabled); busy mark not asserted |
| x-browser-recording-saved | Beta | "Saved 4 frames." + read-only Recording folder; Start returns | BrowserRecording.tsx | BrowserPanel.recording.test.tsx "a committed stop retains its receipt and Start despite stale true tab data and a failed GET"; BrowserRecording.test.tsx "reports the server's successful count and retained quota error on finish". Singular not asserted. |
| x-browser-recording-limit | Beta | Service stopped it: Finish recording + red line "Recording byte limit reached." | BrowserRecording.tsx, recording.rs | BrowserRecording.test.tsx "reports the server's successful count and retained quota error on finish" (alert asserted after Finish; before Finish is by the code) |
| x-browser-recording-limit-saved | Beta | After Finish: saved count, folder, red line, Start with options | BrowserRecording.tsx | same test |
| x-browser-chooser-one | Beta | "The page asks for a file." Choose file, Cancel | PageBridge.tsx | PageBridge.test.tsx "uploads the chosen file and answers the page's chooser with it", "cancels the chooser with no files". Button text not asserted. |
| x-browser-chooser-many | Beta | "The page asks for files." Choose files, Cancel | PageBridge.tsx | "cancels the chooser with no files" (a many chooser). Multi-file upload not asserted. |
| x-browser-downloads | Beta | Downloads list: size + Save, Downloading..., Stopped | PageBridge.tsx | "lists downloads and offers to save only finished ones". Stopped not asserted. |
| x-browser-bridge-failed | Planned | Three failure toasts (copy, give file, save download); caption says success draws nothing | PageView.tsx, PageBridge.tsx | Toast lines not asserted. Working path: "types pasted text into a held page, and copies its selection out", "leaves a watched page's clipboard alone". |
| browser-float | Beta | Mini player: title, Open in Browser panel, Close floating page, read-only page | PreviewFloat.tsx | BrowserPanel.resize.test.tsx "draws the floating page as it is, with nothing to drag"; menu.test.tsx "offers popout only with an attached shell and keeps the requested tab in a dedicated viewer" (Float over chat absent in a dedicated viewer). Buttons' effects not asserted. |
| browser-float-agent | Planned | Same float, opened by an agent with Float pages agents open on; agent cursor | PreviewFloat.tsx, ChatSection.tsx | No test covers newAgentTab or the setting. |
| browser-float-connecting | Planned | Float before first picture: "Connecting..." | PageView.tsx | Not asserted. |

Placement (TOC entry after the closest sibling): start frames after x-browser-empty; recording and bridge frames after x-browser-pick; float frames after preview-more-window.

## Existing frames touched (caption sentence only, no redraw)

- x-browser-empty: says it is a design the app does not draw (globe, "No page open", Start npm run dev card are not in the app) and points to x-browser-start.
- panel-browser: says the app's recording cue is a strip with a red dot beside "Recording…" (not a dock) and points to the new frames.

## Differences between the audit's wording and the app

- H8: the options are Max FPS, Show clicks, Show navigation keys (keys are navigation keys only, on focused buttons and links). There is no Open or Show in folder after saving; only a read-only path field. Drawn as Planned in the caption, not as a frame.
- H17: copy and paste draw no state on success. Only failures speak (toasts). No frame draws a "clipboard state"; the caption of x-browser-bridge-failed says so.
- H5: Float over chat exists in the More page actions menu (preview-more-menu already draws it). The Float pages agents open row (H43) has no frame; not added.
- H37: every start-page frame carries "Copy under review: the list is read once on open (R13)" in its caption, and draws the current sentence.

## Checks run

- Script: second run prints "already applied", counts asserted, bytes outside changed and new sections identical (whitespace-normalised, TOC removed), existing section ids and order unchanged, TOC only gained 18 entries, html.parser balance (0 bad, 0 open) for the file and each new section, one label per new section, each new id appears once.
- All 18 quoted test titles and the Recent pages role name were found in the app's tests (`git show origin/main:<file> | grep -F`).
- Viewed Light, Dark and Dim with tools/frame-pixels.mjs on a scratch copy with `<meta charset="utf-8">` (54 images, scratch only, deleted).
- Contrast (tools/contrast-measure.py on a scratch file with only these 20 sections): lowest text ratio 5.48 Light, 5.69 Dark, 6.18 Dim; nothing under 4.5. The shared composer pickers (opacity .6 in the borrowed chat column) fell under 4.5, so the new frames draw them undimmed. Dimmed icons (Back, Forward, Reload off) are icons, not text.
- Overflow scan at a 3400 px viewport: nothing outside any stage; no element wider than its box.

## Unverified

- The app was not run: layout is read from `web/src/styles/browser.css` and the components. In particular `.browser-start button { width: 100% }` may stretch the Stop button too; the frame puts Stop beside its row.
- Whether the Profile select's open list looks like the drawn menu (it is the browser's native select).
- The recording folder path (`~/…/browser-artifacts/4f2a9c`), ports, process names, file names and sizes are samples. "Couldn't give the page that file. The server answered 500." is a sample reason.
- "The list is read once on open (R13)" is taken from the brief; Eng 4 is deciding new copy, so the sentence drawn is the current one.
- Toast placement follows the design's `toasts` frame; the app's own CSS for `.toast` was not read.
- Whether Open in Browser panel lands on the right tab in all cases (read: `showInBrowser("")` sets the Browser tab and opens the panel).
