# Pass 82: attention-* frames (W10) after app PR #1188 (the service detects a waiting terminal)

Built on origin/main 338d2a1b by `kit/fix_engineer_w10_detection.py` (one new script). Idempotent: a second run prints "already applied" and the file is byte-identical. 16 frames changed (captions on all, picture only on attention-settings), none added, none renamed. Bytes outside those 16 sections are identical, the TOC and the screen count (1536) are untouched, and the script asserts all of it, including that every stage except attention-settings is byte-identical to before.

Code read-only, app origin/main 4beb2589f: #1188 (service detection), #1174 (secret toast and notification text), docs/cli-agent-attention.md, `crates/orbyn-core/src/agents/attention/{mod,heuristic,excerpt}.rs`, `crates/orbyn-contracts/src/{terminal,shell}.rs`, `crates/orbyn-core/src/settings/preferences.rs`, `web/src/features/panels/terminal/attention/*` (unchanged by #1188; only `text.ts` changed, by #1174), `web/src/app/shell/Shell.tsx`, `web/src/features/thread/ThreadView.tsx`, `web/src/features/settings/sections/GeneralSection.tsx`.

## What #1188 adds
- Service detection for an engine console: quiet time (10 to 120 s, 20 by default) plus a last line that reads like a question or choice, or the pty's no-echo mode (`secret`, unix only). Kinds question, yes_no, secret. The event is `CUSTOM orbyn.terminal_attention` on the thread log (`waiting` and `clear` with reasons input, output, closed), redacted before the append, plus a payload-free `ShellEvent::ThreadEvent { thread_id, seq }`.
- Two device settings, never synced: `terminal_attention_enabled` (bool, default true) and `terminal_attention_quiet_seconds` (10 to 120, default 20, validated). No environment flag.
- No web change. In the web `attentionApi()` answers null in production, nothing outside tests and the dev-only preview calls `setAttentionApi`, no Settings row reads the two settings, and the terminal tab dot and the sidebar mark are not built.

## Pill rule applied
Nothing becomes Beta. Everything the frames draw is in the app, and the app shows none of it, so every frame stays Planned; each caption now says why in one of three ways:
- "service detects (built, on by default); the app does not show it yet: client not wired": thread, password, hostile, cleared, cleared-more, many, many-narrow, toast, toast-password, notification, notification-password, narrow.
- "not built (no answer route in the service, and the web field/buttons are not built)": answer, answer-yesno.
- "not built (the service sends the event that would drive the dot and the sidebar mark; the web draws neither)": badge.
- attention-settings: "not built in the app; the service already has both settings".
No frame draws only what the service sends (the event, the Open terminal focus), so no Beta frame was invented.

## Drift fixed
- attention-toast-password and attention-notification-password matched the Planned wording; #1174 made the code say it ("<Engine> is waiting for a password", no terminal name, no prompt). Captions no longer say "the code differs today"; the pictures were already right.
- The three secret frames (password, toast-password, notification-password) say Windows never reports a secret (ConPTY has no no-echo mode).
- attention-thread says when the item appears: after the quiet time (20 s by default, a device setting).
- attention-settings: the quiet-time row drops the "Proposed" tag and "Proposed: 20 seconds until it is measured" (the service sets 20 s and accepts 10 to 120); both rows say what the service does; the first says "On by default"; the dot on the terminal is no longer promised in the first row (not built); the caption names the two keys and says they are for this computer and never synced.
- Item text, buttons, cleared lines, toast and notification copy, narrow rule and many-row layout were re-read against `text.ts`, `TerminalAttention.tsx`, `useAttention.ts`: no change since pass 71.

## Questions for the app side (trusting the code, nothing drawn from them)
1. On Windows a "Password:" prompt reads as kind `question` by the heuristic (a trailing colon after a prompt word), so a Needs you item with the redacted last lines would show there, not the secret item. Intended? The secret frames say only that secret is never reported on Windows.
2. `contract.ts` still says "The service does not detect a waiting engine console yet" (stale comment), and `crew.md` W10 / `parity.md` G19 say "the service does not detect" while the doc says built.
3. The service sends `since` as RFC 3339; `contract.ts` types it as epoch milliseconds. Where is it parsed in production?

## Checks (CI off, temporary: these are the local checks)
- Script: counts asserted, second run no-op, bytes outside the 16 sections identical, stage of the 15 caption-only frames byte-identical.
- html.parser: the 16 sections balanced (script asserts div balance; parser run separately).
- Scripted (tools/frame-contrast-overlap.mjs, ran without a crash, 16 frames, fresh headless Chrome per theme): contrast min 5.26 Light, 5.20 Dark, 5.51 Dim, nothing below 4.5; 3 disabled texts and 154 covered texts skipped. Clip and outside: none. Overlap only in the two system-notification frames (the card over the page, intended). Injected overlap flagged in each theme (2).
- By eye: see the PR body for exactly which images were viewed.

## Not verified
- Nothing ran against a real engine console, the real service or the packaged app.
- The packaged build (ff5e31cf7) predates #1188 so it has no detection at all; not checked by running it.
