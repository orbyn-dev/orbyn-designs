# Pass 48: gated settings addresses, the row ring, and the engine host states the code now reads

Rebuilt on origin/main 40f92ad2 (after #388; first built on f91c68ad, #389 closed as DIRTY) by `kit/fix_engineer_settings_gating_enginehost.py` (idempotent: second run is a no-op; 26 new ids asserted). Frame sources: `kit/sg_frames.py`. Screens 1248 to 1274. Nothing existing is edited; the Welcome wizard frames are untouched.

Read first: the app's #956 (settings addresses, K55) and #957 (GET /api/engine-host). The code decides.

## Matched to the code
- Gated page (#956): an address naming a page that is off on this device (Account, Crew) resolves to General with a dismissable note. Name as plain text, cut at 40 characters, same note as `pb-k55-unknown`. Wording is new (see open questions).
- Row ring (#956): a row opened from search is scrolled into view and focused; the ring is the focus ring (blue, as the H16 pointer ring). Address row anchors (`#/settings/<page>/<row>`) are not built.
- Engine host status (#957): the route is real. Unknown status is a chip. The stderr tail is cut at 1024 characters in a pre-wrap monospace block with no inner scroll. Exit lines: "Exited with code N" and "Stopped by signal N". Crash kinds are read today. Restart count reads "Restarted N times since Orbyn started".
- Action buttons exist in the code but stay hidden: the service has no stop, restart or retry routes, so `writable` is false. Absent, not disabled. Maintenance > Processes rows show status only until the routes exist.
- Run error kinds (auth, rate_limit, network, invalid_request, unsupported, engine, host, session_lost) are not read by the app yet: that table carries a Planned pill. Wording is Eng 3's.

## Proposed (the code does not decide)
- Ring duration and dismissal: the draft keeps the ring while the row has focus (until the next click or key), no timer. Reduced-motion variant is a static ring.
- Gated-note wording "That page is off on this device".
- Keychain frames are labelled "Behind a setting" to match their enginehost-keychain siblings.

## Checks
- Rebuild: all 26 sections are byte-identical to the build viewed on f91c68ad, so no frame was viewed again; scans rerun on the new artifact give the same result (min contrast 4.83, 0 clip, 0 outside).
- By eye: 26 frames x Light, Dark, Dim (78 images), one at a time after the build. One defect found and fixed (`enginehost-maint-processes-readonly` was 700 high and clipped the nav at Archive; now 900 like its siblings); re-rendered and viewed in all three themes.
- Scripted (not a substitute): 26 frames x 3 themes, contrast from rendered pixels 0 below 4.5 (min 4.83 Dark, 5.04 Light, 5.08 Dim); 0 clip, 0 outside; the one overlap hit per theme is text behind the restart dialog in `enginehost-actions-restart-ask`; injected overlap flagged (0 without, 1 with). Ring line against its surround, from pixels: 3.68 Light, 7.79 Dark, 10.04 Dim (needs 3).
- html.parser balance equals origin/main (0 and 0). Outside the 26 added sections only the TOC links and the screen count differ from main.
