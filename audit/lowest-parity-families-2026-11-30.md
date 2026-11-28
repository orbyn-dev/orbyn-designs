# Lowest-parity families, row by row (2026-11-30)

For the Orbyn Product UI/UX Designer and the lead. Read-only research; no artifact changed. Parity read from the app `origin/main` `a744c7b50` (`docs/parity.md`, 882 lines, `git show` only). Frames read from `artifacts/engineer-designs.html`, `crew-designs.html` and `components.html` at design `main` `d340a79c` (after #580). No test or app run: every app claim rests on reading a file or a parity line, and what I could not confirm is marked **unverified**.

## What the lead needs first

- **The counts overstate the gap.** "11 of 61" divides by every row, including excluded ones. In scope, Providers is 11 of 43, Remote access 1 of 1, Mobile 0 of 0, Desktop shell 10 of 28, Browser and devices 17 of 36, CLI 11 of 20 (table below).
- **No row is NEEDS FRAME under the lead's rule** (no merged frame and no gate). Every in-scope row that lacks a frame is either done, has no screen, or also waits on a gate. The design work that exists is a list of built or gated behaviors with no frame; it is in "Frames to draw", Providers first.
- **Only 3 rows are BUILDABLE NOW** (I53 paperwork, H10, P34) and 1 more is unverified (H16). Almost everything left is GATED: a Windows machine, a packaged app run, Apple signing, a device, an engine install or an account.
- **Two parity rows look stale.** H10 says Rename has no service call, but `crates/orbyn-core/src/browser/preview/profiles.rs:89` has `rename_browser_profile`. I39 and the Update all frames are titled Planned although the row says web done.
- Section L and Q are scope decisions, not backlog: 54 of L and all of Q are excluded (parity.md, "Scope and counting").

## True totals

Counted with the app's own `scripts/count-parity.py` rules (re-implemented from `origin/main`; the whole file gives 743 rows, 559 in scope, 397 checked, 101 partial, 56 open, 5 not doable, 184 excluded).

| Family | Rows | Declared checked | Partial | Open | Not doable | Excluded | In scope | Checked of in scope |
|---|---|---|---|---|---|---|---|---|
| I Providers | 61 | 11 | 8 | 23 | 1 | 18 | 43 | 11 of 43 |
| L Remote access and auth | 55 | 1 | 0 | 0 | 0 | 54 | 1 | 1 of 1 |
| Q Mobile | 40 | 0 | 0 | 0 | 0 | 40 | 0 | 0 of 0 |
| P Desktop shell | 35 | 10 | 8 | 9 | 1 | 7 | 28 | 10 of 28 |
| H Browser and devices | 45 | 17 | 14 | 4 | 1 | 9 | 36 | 17 of 36 |
| O CLI | 27 | 11 | 6 | 3 | 0 | 7 | 20 | 11 of 20 |

The lead's "N of M" figures match "Declared checked of Rows" for all six families. Ticked boxes are 19, 1, 0, 14, 24 and 17 for I, L, Q, P, H and O: the counter moves a ticked row to partial when it carries `status: partial` or is a service-only client row (I53), so ticked is higher than declared checked.

## Verdict counts

| Family | DONE (declared) | EXCLUDED | BUILDABLE NOW | BUILDABLE (unverified) | GATED | NEEDS DECISION | NOT DOABLE | NEEDS FRAME |
|---|---|---|---|---|---|---|---|---|
| I Providers | 11 | 18 | 1 | 0 | 28 | 2 | 1 | 0 |
| L Remote access and auth | 1 | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| Q Mobile | 0 | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| P Desktop shell | 10 | 7 | 1 | 0 | 16 | 0 | 1 | 0 |
| H Browser and devices | 17 | 9 | 1 | 1 | 16 | 0 | 1 | 0 |
| O CLI | 11 | 7 | 0 | 0 | 8 | 1 | 0 | 0 |

## How to read the tables

- **Status** is the app's own count state (`checked`, `partial`, `open`, `not doable`, `excluded`), with `[x]` when the checkbox is ticked. **Row** gives the parity line number (`ln ###`, to keep it apart from row ids such as L27).
- **Frames**: `E:` engineer-designs, `C:` crew-designs, `K:` components; `prefix* (n)` is n frames with that id prefix, all checked to exist. "none" means I searched ids, titles, captions and the frame text for the row's terms; "none (no screen)" is a service, CLI or CI row. A text-only match is marked so. A frame that is titled Planned is merged and counts as a frame.
- **Gate** is what the person or owner must supply before the row can be ticked: account/sign-in; own install of the engine/app; Windows machine; packaged app try-out; Apple signing/release; owner signing key; real device/emulator; macOS Screen Recording + Accessibility; OS service manager; live evals budget; owner's decision; macOS machine; hosted/paid service.
- **Verdict**: BUILDABLE NOW (all remaining work is ungated and a frame exists or none is needed; size S under a day, M 1-3 days, L more); GATED (some remaining work needs a gate; any ungated slice is named in Notes); NEEDS FRAME; NEEDS DECISION; plus DONE (declared), EXCLUDED (scope) and NOT DOABLE, which the parity file already decides.
- Sizes are my estimate from the files named, not from the app's owners.

## I. Providers: 11 of 61 (43 in scope)

| Row | Title | Status | Frames | Gate | Verdict | Notes |
|---|---|---|---|---|---|---|
| I1 (ln 468) | Codex CLI login: existing install and login | excluded | E:engine-acp-codex-signed-out, E:enginehost-signin-codex, E:enginehost-signin-states, E:s-x-provider-detail-update | account/sign-in | EXCLUDED | Scope: engine login (hard rule 1). The frames draw the run-this-command and waiting-for-browser states. |
| I2 (ln 469) | Connect ChatGPT: managed sign-in with sharing | excluded | none (searched chatgpt, broker, shadow, switch account, sharing/credits) | account/sign-in | EXCLUDED | Scope excluded: managed sign-in and sharing. |
| I3 (ln 470) | Managed token broker: brokers ChatGPT tokens to Codex | excluded | none (searched chatgpt, broker, shadow, switch account, sharing/credits) | account/sign-in | EXCLUDED | Scope excluded: token broker. |
| I4 (ln 471) | ChatGPT account picker: multiple accounts, reconnect, disconnect | excluded | none (searched chatgpt, broker, shadow, switch account, sharing/credits) | account/sign-in | EXCLUDED | Scope excluded: account picker. |
| I5 (ln 472) | ChatGPT profile handoff: import and reconnect profile | excluded | none (searched chatgpt, broker, shadow, switch account, sharing/credits) | account/sign-in | EXCLUDED | Scope excluded: profile handoff. |
| I6 (ln 473) | Shared usage control: manage sharing and credits link | excluded | none (searched chatgpt, broker, shadow, switch account, sharing/credits) | account/sign-in | EXCLUDED | Scope excluded: sharing control. |
| I7 (ln 474) | Codex shadow homes: per-account auth over shared state | excluded | none (searched chatgpt, broker, shadow, switch account, sharing/credits) | account/sign-in | EXCLUDED | Scope excluded: shadow homes. |
| I8 (ln 475) | Account switch in thread: compatible Codex instances | excluded | none (searched chatgpt, broker, shadow, switch account, sharing/credits) | account/sign-in | EXCLUDED | Scope excluded: account switch in thread. |
| I9 (ln 476) | Codex feedback: send feedback upstream | open | E:s-x-provider-detail (a Send feedback row only; no form) | account/sign-in | GATED | Server and web done (parity ln 476; web/e2e/real/provider-feedback.spec.ts). Open only for the person's own Codex account. Design gap: the form is undrawn. |
| I10 (ln 477) | App access approvals: MCP elicitation handling | open | E:mcpaccess-* (10) | account/sign-in | GATED | Server done; no real Codex connector prompt observed (ln 477). The frames cite I10. |
| I11 (ln 478) | Claude provider: uses Claude Code login and config | open | E:claude-path-settings-sdk, E:claude-path-settings-cli, E:claude-path-providers-list, E:claude-path-picker-* (14) | account/sign-in, Windows machine | GATED | Mixed scope. Build host Claude is signed out (ln 478); Windows unobserved. |
| I13 (ln 479) | Claude auto-compact window: threshold from 100k to 1M | [x] checked | E:s-x-instance-editor, E:s-x-instance-editor-args | - | DONE (declared) | Auto-compact window field is drawn (caption). |
| I14 (ln 480) | Idle compaction: on return, before cache expiry, never | open | E:s-x-chat-links (the setting only) | owner's decision | NEEDS DECISION | Planned by decision 2026-11-23 (ln 480): when it runs, what it compacts and how the person sees it are open. Today the two preferences are stored and nothing reads them. |
| I15 (ln 481) | Claude skills: config, project and plugin sources | open | none (no $ skills menu; the composer shows only the "$ skills" hint) | account/sign-in | GATED | Server and web done; needs the person's authenticated Claude (ln 481). Design gap: the $ menu with plugin:skill names. |
| I16 (ln 482) | Router presets: OpenRouter via instance env variables | excluded | none (searched openrouter, router) | - | EXCLUDED | Refused #174: an API key in the environment breaks hard rule 1 (ln 482). |
| I17 (ln 483) | Cursor provider: official SDK local agent runtime | open | E:provider-cursor, E:provider-cursor-signout, E:host-cursor-built-hidden, E:enginehost-signin-cursor | own install of the engine/app, account/sign-in | GATED | cursor-agent not installed on the build host; the SDK runtime is not built, Cursor stays the ACP engine (#174, ln 483). |
| I18 (ln 484) | Cursor browser sign-in: per-instance saved credential | excluded | E:provider-cursor-signout, E:enginehost-keychain-* (14), E:enginehost-signin-cursor | account/sign-in | EXCLUDED | Excluded; the opt-in key UI is built, stubbed-fetch tests only (ln 484). The scope question is the lead's. |
| I19 (ln 485) | Cursor Keychain usage: reads CLI login for usage | excluded | E:usage-providers (Cursor row: No supported route yet) | account/sign-in | EXCLUDED | Excluded; usage reader built against a fake server (ln 485). A real account run is owner work. |
| I20 (ln 486) | Grok provider: ACP adapter with xAI extension | open | E:provider-grok, E:provider-list-more | own install of the engine/app, account/sign-in | GATED | Mixed scope; xAI Grok Build is not installed, and the grok on the build host is another CLI (ln 486). |
| I21 (ln 487) | OpenCode provider: local or external server, 1.x and 2.x | open | E:provider-opencode, E:engine-new-opencode-serve, E:engine-new-opencode-serve-stopped | Windows machine, account/sign-in | GATED | Observed on macOS with OpenCode 2.2.5; OpenCode 1.x and Windows unobserved; default model needs a sign-in (ln 487). |
| I22 (ln 488) | Antigravity provider: Google ACP agent | open | E:provider-antigravity, E:enginehost-signin-antigravity | own install of the engine/app, account/sign-in | GATED | Antigravity 2.29.0 bundle has no agy_acp_server (ln 488); Google account needed. |
| I23 (ln 489) | Antigravity sign-in: Google, Enterprise, API key, Vertex, remote ... | excluded | E:enginehost-signin-antigravity, E:enginehost-signin-states | account/sign-in | EXCLUDED | Excluded: engine sign-in. |
| I24 (ln 490) | Antigravity runtime: managed install and removal | not doable | E:install-remove, E:install-vendor | - | NOT DOABLE | Not doable by rule 9: Orbyn never installs or removes an engine itself (ln 490). Remove is drawn; managed install is not. |
| I25 (ln 491) | Pi provider: RPC integration with MCP injection | open | E:provider-pi, E:engine-new-pi | own install of the engine/app, account/sign-in | GATED | Pi speaks its own RPC protocol, so it needs its own driver; no pi program installed (ln 491). |
| I26 (ln 492) | Muse Code provider: opt-in, Supervised and Full access | open | E:provider-muse, E:engine-new-muse, E:engine-new-muse-signed-out | own install of the engine/app, account/sign-in | GATED | Host family built and replay-tested but not wired into the core (ln 492). Ungated slice: wire it (M-L); unverified that wiring before a real run is wanted. |
| I27 (ln 493) | fx provider: Supervised and Auto with effort | open | E:provider-fx | own install of the engine/app, account/sign-in | GATED | fx is a known engine, listed only when found; unobserved (ln 493). |
| I28 (ln 494) | ACP Registry search: find and add agents | [x] checked | E:s-x-acp-registry, E:s-x-acp-states, E:install-registry | - | DONE (declared) |  |
| I29 (ln 495) | ACP install: checksummed binaries, npx/uvx prefixes | [x] checked | E:install-registry | - | DONE (declared) |  |
| I30 (ln 496) | Local ACP command: executable with literal arguments | [x] checked | E:s-x-instance-editor-args, E:s-x-instance-editor, E:s-x-instance-editor-error | - | DONE (declared) |  |
| I31 (ln 497) | ACP v1/v2 negotiation: preview protocol with fallback | partial | E:acp-fallback, E:acp-label, E:acp-refused, E:acp-detail, E:acp-details-popover | own install of the engine/app, Windows machine | GATED | No agent on the build host speaks ACP 2, so neither path is observed (ln 497). |
| I32 (ln 498) | ACP sign-in: browser or terminal methods, sign out | excluded | E:engine-acp-list-signed-out, E:engine-acp-codex-signed-out, E:acp-status-list-signed-out-narrow | account/sign-in | EXCLUDED | Excluded; partial behavior built: the card shows the command to copy (ln 498). |
| I33 (ln 499) | ACP native sessions: list, import, delete | [x] checked | E:s-x-history-import, E:welcome-history* (3) | - | DONE (declared) |  |
| I34 (ln 500) | Named ACP agents: Claude, Copilot, Devin, Droid adapters | open | E:engine-new-droid, E:engine-new-droid-error, E:engine-acp-droid-states, E:engine-acp-list-not-installed (Copilot in text of the last; Devin: none) | own install of the engine/app, account/sign-in | GATED | The three CLIs are not installed (ln 500). |
| I35 (ln 501) | Provider instances: multiple per driver, accent color, enable | [x] checked | E:s-x-instance-editor, E:s-x-instance-editor-args, E:s-x-provider-add | - | DONE (declared) |  |
| I36 (ln 502) | Instance environment: variables with sensitive marking | excluded | none (enginehost-keychain-* is the opt-in key, a different thing) | account/sign-in | EXCLUDED | Refused #176: a sensitive variable is a stored key (rule 1). |
| I37 (ln 503) | Provider credential store: server-side secret storage | excluded | none | account/sign-in | EXCLUDED | Refused #176: a credential store is Orbyn keeping logins. |
| I38 (ln 504) | Provider install flow: start, cancel, subscribe, remove | open | E:install-vendor, E:install-registry, E:install-running, E:install-done, E:install-failed, E:install-remove, E:install-remove-blocked | Windows machine | GATED | Observed on macOS with a task-owned npm prefix; Windows unobserved (ln 504). |
| I39 (ln 505) | Provider updates: per-provider and update-all | open | E:updateall-* (6) (all titled Planned) | Windows machine | GATED | Observed on macOS; Windows unobserved (ln 505). The app row says web done, so the Planned labels are stale: re-judge. |
| I40 (ln 506) | Model catalog: refreshed discovery with manifest | [x] partial | none dedicated; "Refresh models" occurs in the text of E:provider-cursor, E:provider-opencode (text match, unverified) | packaged app try-out, Windows machine | GATED | Partial: Claude discovery on Windows and in the packaged app unobserved (ln 506). |
| I41 (ln 507) | Status banners: provider health in composer | [x] partial | none dedicated; related: E:claude-path-picker-signed-out, E:claude-path-picker-not-found, E:enginehost-thread-send-disabled, E:banners | packaged app try-out | GATED | Partial: the banner in the packaged webview is not driven (ln 507). Design gap: a composer provider-status banner. |
| I42 (ln 508) | Per-project provider toggle: enable or disable per project | [x] checked | none (searched per-project, enable/disable; engine-picker-project-default is the default engine, not a toggle) | - | DONE (declared) | Declared done; the toggle is undrawn (design gap). |
| I43 (ln 509) | Fallback model: alternate on unavailable default | [x] checked | E:s-x-projects-fallback, E:s-x-projects-fallback-other | - | DONE (declared) |  |
| I44 (ln 510) | Text generation model: titles and branch names | [x] partial | E:textgen-* (15) (all Planned) | account/sign-in | GATED | Partial: only the fake engine's one-shot has run for branch names (ln 510). |
| I45 (ln 511) | Permission-mode matrix per provider: fx Supervised and Auto; Muse ... | open | E:composer-menus-engine, E:composer-menus | own install of the engine/app, account/sign-in | GATED | fx, Muse and Pi not installed; no signed-in OpenCode (ln 511). Ungated slice: run the composer modes against real orbynd (web/e2e/real, S). |
| I46 (ln 512) | fx behavior: shared machine login, Default model from fx status, Medium ... | open | E:provider-fx | own install of the engine/app, account/sign-in | GATED | Depends on I27 (ln 512). |
| I47 (ln 513) | Muse behavior: host key from login, server-inherited key ignored, ... | open | E:provider-muse, E:engine-new-muse | own install of the engine/app, account/sign-in | GATED | Depends on I26 (ln 513). |
| I48 (ln 514) | Pi behavior: 0.80.5 minimum, launch-argument validation, remote login ... | open | E:provider-pi, E:engine-new-pi | own install of the engine/app, account/sign-in | GATED | Depends on I25 (ln 514). |
| I49 (ln 515) | OpenCode behavior: 1.14.19 minimum, 2.x detection, Limited support ... | open | E:provider-opencode | owner signing key, Windows machine | GATED | The 1.14.19 minimum needs the owner-signed manifest (ln 515). |
| I50 (ln 516) | Cursor behavior: per-instance sign-in, API key override, Change account ... | open | E:provider-cursor, E:provider-cursor-signout, E:enginehost-keychain-* (14), E:host-cursor-built-hidden | own install of the engine/app, account/sign-in | GATED | Depends on I17 (ln 516). |
| I51 (ln 517) | Version compatibility warning: provider card flags versions with known ... | [x] partial | E:s-x-provider-detail-update, E:provider-opencode | owner signing key | GATED | Partial: OpenCode has no tested-versions entry (#762); only the owner key signs one (ln 517). |
| I52 (ln 518) | Update route by installer: Homebrew, npm, pnpm, Yarn, Bun, Volta, Vite+ ... | open | E:install-vendor, E:install-running, E:install-done, E:install-failed | own install of the engine/app | GATED | Cursor and Antigravity app-bundled updates cannot be observed (ln 518). |
| I53 (ln 519) | Provider discovery: server-host PATH lookup, binary path override, ... | [x] partial | E:install-vendor, E:provider-list | - | BUILDABLE NOW | Counted partial only by the service-only rule: ticked, `s w`, server done, no `web done` mark (ln 519). Its evidence is a web e2e run (web/e2e/real/provider-discovery.spec.ts). Paperwork, S: add the mark if that spec drives the page (unverified). |
| I54 (ln 520) | Child environment hygiene: remove AppImage variables, the ... | [x] checked | none (no screen) | - | DONE (declared) |  |
| I55 (ln 521) | Prefer saved login: scrub inherited credential and endpoint variables ... | [x] excluded | none (no screen) | - | EXCLUDED | Excluded (beyond T3, ln 521). |
| I56 (ln 522) | Login probe without secrets: run the engine's own status command with ... | [x] partial | E:claude-path-picker-signed-out, E:claude-path-picker-not-found | own install of the engine/app, account/sign-in | GATED | Partial: no real installed claude was run through the probe (ln 522); build host Claude 2.1.318 is signed out (ln 478). Unverified whether a signed-out real run counts. |
| I57 (ln 523) | Agent telemetry switch: one setting applies each engine's own telemetry ... | excluded | none (s-x-maint-otel is another setting) | - | EXCLUDED | Excluded, decision #177 (ln 523). |
| I58 (ln 524) | Codex fast tier from catalog: offered only when the model list names ... | [x] checked | none (no frame names the Fast tier; unverified in composer traits) | - | DONE (declared) | Declared done (ln 524). |
| I59 (ln 525) | Discovery without leftovers: engines that report per-model options only ... | [x] checked | none (no screen) | - | DONE (declared) |  |
| I60 (ln 526) | Model health pauses: a failing model is paused with a cooldown that ... | excluded | none | - | EXCLUDED | Excluded, decision #177 (ln 526). |
| I61 (ln 527) | Warm next turn: start the next Claude process in the background and ... | [x] partial | none (no screen) (warm_next_turn has no UI control) | account/sign-in, owner's decision | NEEDS DECISION | Partial: default-on is the owner's call; Claude is signed out so no warm adoption ran (ln 527). |
| I62 (ln 528) | Extra engines: Kimi Code, DeepSeek, Command Code, Cline, Kilo Code, ... | open | E:provider-extras, E:provider-list-more, E:engine-acp-kimi-states | own install of the engine/app, account/sign-in | GATED | Seven engines, none installed. Cline effort flag not built; ZCode has no launch (ln 528). |

## L. Remote access and auth: 1 of 55 (1 in scope)

Section L is excluded as a whole except L27 (parity.md, "Scope and counting"). L52 to L55 are Orbyn screens built behind a flag.

| Row | Title | Status | Frames | Gate | Verdict | Notes |
|---|---|---|---|---|---|---|
| L1 (ln 622) | T3 Connect tunnel: reach host without port forwarding | excluded | none (the crew join-remote frame is another thing: it opens no tunnel) | hosted/paid service, owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L2 (ln 623) | Connect sign-in: Clerk-based account, CLI code flow | excluded | E:account, E:acct-signin (Orbyn account counterpart, not Clerk/CLI code flow) | account/sign-in, hosted/paid service | EXCLUDED | Section L is outside local scope except L27. |
| L3 (ln 624) | Machine limit: 3 machines, more with T3 Chat | excluded | none (searched title terms) | hosted/paid service, owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L4 (ln 625) | Link T3 Chat: raises machine limit | excluded | none (searched title terms) | hosted/paid service, owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L5 (ln 626) | Deregister environment: frees host space | excluded | none (searched title terms) | hosted/paid service, owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L6 (ln 627) | Idle tunnel cleanup: tunnel recreated on host wake | excluded | none (searched title terms) | hosted/paid service, owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L7 (ln 628) | Hosted web app: app.t3.codes as remote client | excluded | none (searched title terms) | hosted/paid service, owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L8 (ln 629) | Relay client install: installer dialog and status | excluded | none (searched title terms) | hosted/paid service, owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L9 (ln 630) | Connect onboarding: dialog and environment connect list | excluded | none (searched title terms) | hosted/paid service, owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L10 (ln 631) | LAN pairing: network access toggle, one-time links | excluded | E:pair-phone (counterpart: pairing a phone; no LAN toggle) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L11 (ln 632) | Pairing route: claim page plus QR | excluded | E:pair-phone | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L12 (ln 633) | Pairing deep link: t3code://pair with confirmation | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L13 (ln 634) | Custom CA on Android: trusts user-installed CA | excluded | none (searched title terms) | real device/emulator | EXCLUDED | Mobile client only. |
| L14 (ln 635) | Multi-route environments: LAN, Tailscale, VPN, URL, SSH, Connect | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L15 (ln 636) | Add/reorder routes: speed-ordered, drag, remove | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L16 (ln 637) | Learned routes: LAN and Tailscale auto-added | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L17 (ln 638) | Failover and recovery: moves back to earlier route | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L18 (ln 639) | Permissions view: scopes for in-use route | excluded | E:scopes-* (7) | owner's decision | EXCLUDED | Section L is outside local scope except L27. The scope frames are drawn (Planned: remote access). |
| L19 (ln 640) | Connection diagnosis: failure details and trace ID | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L20 (ln 641) | Auto balance: machine weights for new threads | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L21 (ln 642) | Host resource checks: CPU and memory feed balancing | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L22 (ln 643) | Tailscale HTTPS: serve mapping and endpoint | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L23 (ln 644) | Desktop-managed SSH: starts or reuses remote server, forwards port | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L24 (ln 645) | SSH password prompt: in-app secure entry | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L25 (ln 646) | WSL backend: runs agents and projects inside distro | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L26 (ln 647) | Remote-only desktop: disables local environment | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L27 (ln 648) | Scoped access: 16 permission scopes, guarded RPCs | [x] checked | E:scopes-local, E:scopes-refused, E:scopes-narrow | - | DONE (declared) | Mixed scope: local route, launch token, Host and Origin checks, observed by web/e2e/real/local-access.spec.ts (parity ln 648). The scopes-narrow caption says the page is Planned and the app does not have it yet: re-judge. |
| L28 (ln 649) | Client sessions: list, issue, revoke | excluded | E:scopes-list, E:scopes-revoked, E:devices-list | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L29 (ln 650) | Pairing links management: create, list, revoke | excluded | E:pair-phone | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L30 (ln 651) | Outside agents: OAuth MCP sign-in with mode choice | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L31 (ln 652) | Copy MCP URL: per-route address | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L32 (ln 653) | Linked environments: beta, agents act across machines | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L33 (ln 654) | Link access rules: capped by mode, 30-day expiry, From marker | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L34 (ln 655) | Remote delegation: delegate_task across link | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L35 (ln 656) | Guest links: browser follows one thread, 24-hour link | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L36 (ln 657) | Guest requests: send or dismiss in sidebar and mobile | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L37 (ln 658) | Guest attachments: 4 files, 10 MB per message | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L38 (ln 659) | Prompt links: draft from URL, never auto-runs | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L39 (ln 660) | Prompt link landing: destination choice with remember | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L40 (ln 661) | Hidden character stripping: warns on invisible text | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L41 (ln 662) | Protocol version gate: refuses mismatched client and server | excluded | E:enginehost-detail-mismatch (the engine-host version mismatch, not the client/server gate) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L42 (ln 663) | Agent activity publishing: mobile push and Live Activity | excluded | none (searched title terms) | real device/emulator, owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L43 (ln 664) | Connect troubleshooting guide: device, relay, host tunnel, host app ... | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L44 (ln 665) | Host-side check: t3 connect status and Settings, Sharing and access ... | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L45 (ln 666) | Blocked tunnel hints: outbound port 7844, Tailscale exit node, VPN and ... | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L46 (ln 667) | Clock skew detection: reports a device or host clock that breaks signed ... | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L47 (ln 668) | Account pages: Connect profile, mobile clients and T3 Chat profile ... | excluded | E:acct-settings-* (9), E:devices-* (12) (Orbyn account pages) | account/sign-in | EXCLUDED | Section L is outside local scope except L27. |
| L48 (ln 669) | Hosted channel switch: setting moves the hosted web app between release ... | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L49 (ln 670) | Connection status dot: per-environment health indicator | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L50 (ln 671) | Mobile app promo row: store links and QR in Settings, About | excluded | none (searched title terms) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L51 (ln 672) | Revoke other clients: one action revokes all sessions except the ... | excluded | E:acct-reauth-before-signout-everywhere (counterpart: sign out everywhere) | owner's decision | EXCLUDED | Section L is outside local scope except L27. |
| L52 (ln 673) | Sign in to Orbyn screen (design section account): sign in to an Orbyn ... | excluded | E:account, E:acct-signin, E:acct-signup-* (15), E:acct-settings-* (9) | account/sign-in, owner's decision | EXCLUDED | Built behind a flag; wiring planned with the Orbyn platform (parity ln 673). Frames are Planned. |
| L53 (ln 674) | Connect Orbyn Planner screen (design section connect-planner): grant ... | excluded | E:connect-planner | account/sign-in, owner's decision | EXCLUDED | Built behind a flag (ln 674). Frame is Planned. |
| L54 (ln 675) | Remote access and pairing screen (design section pair-phone): pair a ... | excluded | E:pair-phone, E:conn-remote | real device/emulator, owner's decision | EXCLUDED | Built behind a flag; needs a remote-access relay (ln 675). Frames are Planned. |
| L55 (ln 676) | On a phone screen (design section phone): the paired phone view of ... | excluded | E:phone, E:t-phone, E:conn-remote | real device/emulator, owner's decision | EXCLUDED | Built behind a flag (ln 676). Frames are Planned. |

## Q. Mobile: 0 of 40 (0 in scope)

All of section Q is excluded: mobile client only. No mobile-app frame exists in any of the three artifacts; the web's phone layouts (`E:layout-phone`, `E:phone`) are a different surface.

| Row | Title | Status | Frames | Gate | Verdict | Notes |
|---|---|---|---|---|---|---|
| Q1 (ln 804) | Adaptive workspace: phone tabs, tablet panes, inspector | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q2 (ln 805) | Native navigation: iOS glass and Android bars | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q3 (ln 806) | Home thread list: filters, search, swipe actions | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q4 (ln 807) | New task flow: project, branch, model pickers | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q5 (ln 808) | Thread screen: feed, composer, header | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q6 (ln 809) | Native composer editor: custom module | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q7 (ln 810) | Native highlighter: code module | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q8 (ln 811) | Git sheets: overview, branches, commit, confirm | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q9 (ln 812) | Agents sheet: subagent list and stop | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q10 (ln 813) | Guest bar: send or dismiss guest messages | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q11 (ln 814) | Connections: environments list, routes, pairing | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q12 (ln 815) | QR pairing: scan pairing link | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q13 (ln 816) | Connect profile: account and deregister | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q14 (ln 817) | Connect onboarding: first-run sign-in path with opt-out | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q15 (ln 818) | Push notifications: finish, fail, approval, input alerts | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q16 (ln 819) | Live Activities: iOS ongoing agent state | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q17 (ln 820) | Android ongoing cards: Live Update where supported | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q18 (ln 821) | Mobile palette: iPad keyboard Cmd+K | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q19 (ln 822) | Hardware keyboard: thread shortcuts | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q20 (ln 823) | App shortcuts: launcher quick actions | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q21 (ln 824) | Over-the-air updates: background download, apply on leave | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q22 (ln 825) | Crash reports: relay to Axiom, toggle | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q23 (ln 826) | Client storage page: local data view | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q24 (ln 827) | Server controls: maintenance per environment | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q25 (ln 828) | Provider accounts: mobile sign-in | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q26 (ln 829) | Mobile scheduled tasks: full task editor | excluded | none (E:s-tasks, E:task-new are the desktop scheduled-tasks editor, not a mobile one) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q27 (ln 830) | Mobile PR guide: next/back stop reader | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q28 (ln 831) | Android FAB: home new-thread action | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q29 (ln 832) | Mobile HTML/MCP renders: webviews with sizing | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q30 (ln 833) | Mobile add project: local, repository, new routes | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q31 (ln 834) | Navigation tabs setting: reorder, hide and reset phone tabs | excluded | none (E:panel-tabs-drag is desktop panel tabs, not phone tabs) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q32 (ln 835) | Return key setting: Return sends or inserts a new line on hardware ... | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q33 (ln 836) | Mobile appearance: text scale per role, code surface, terminal text, ... | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q34 (ln 837) | Project grouping setting: mobile grouping choice | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q35 (ln 838) | Floating working status: pill shows working, syncing, compacting, child ... | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q36 (ln 839) | Undo notice and git progress: undo bar on the thread list; progress ... | excluded | none (E:thread-menu undo is the desktop row) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q37 (ln 840) | Mobile review sheet: review sections menu, file visibility, line ... | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q38 (ln 841) | Mobile PR screens: discussion, inline comment, labels, edit, filter ... | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q39 (ln 842) | Startup crash log: Settings, Diagnostics lists last 7 days with error ... | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |
| Q40 (ln 843) | Legal documents: terms and privacy pages in settings | excluded | none (searched title terms; no mobile-app frames exist) | real device/emulator, owner's decision | EXCLUDED | Mobile client only; out of local scope. |

## P. Desktop shell: 10 of 35 (28 in scope)

| Row | Title | Status | Frames | Gate | Verdict | Notes |
|---|---|---|---|---|---|---|
| P1 (ln 767) | Bundled backend: pool of managed local servers | [x] checked | none (no screen) | - | DONE (declared) | Mixed scope: one bundled local backend. |
| P2 (ln 768) | Shell environment: loads profile PATH and variables | [x] checked | none (no screen) | - | DONE (declared) | Replaced by P31. |
| P3 (ln 769) | Auto updater: state machine with release notes | partial | E:s-x-maint-updates, E:s-x-maint-updates-states, E:s-x-maint-updates-notify, E:s-x-maint-updates-notify-edge, E:updater-signed-* (4), E:s-x-about-update-downloaded | Apple signing/release | GATED | Partial: no signed release or update endpoint (ln 769). |
| P4 (ln 770) | Update everything: providers, servers, desktop in order | [x] partial | E:update, E:update-notes, E:update-sources, E:updateall-* (6) (text match on "Update everything") | Apple signing/release | GATED | Partial: the desktop step has not run through a release (ln 770). |
| P5 (ln 771) | Remote updates: desktop relaunch for remote hosts | excluded | none | - | EXCLUDED | Excluded: remote hosts. |
| P6 (ln 772) | Update tracks: Stable and Nightly switching | open | E:update-tracks, E:update-tracks-switch, E:update-tracks-nightly, E:update-tracks-back, E:update-tracks-narrow | Apple signing/release | GATED | No Nightly build or endpoint is published (ln 772). Frames are Planned, not built. |
| P7 (ln 773) | Update sidebar pill: progress and retry | [x] checked | E:update-sources, E:s-x-maint-updates-notify (the pill is only named in captions; no dialog-with-Retry frame found) | - | DONE (declared) | Design gap: the Update everything dialog with step progress and Retry (unverified). |
| P8 (ln 774) | Startup recovery: failure window with update or last-good version | [x] checked | E:startup-starting, E:startup-restarting, E:startup-failed, E:startup-failed-other | - | DONE (declared) | Last-good version is N/A (Tauri). |
| P9 (ln 775) | Deep links: protocol and Linux URL handler | open | none (searched deep link) | Windows machine | GATED | Mixed scope; Windows opening not observed (ln 775). |
| P10 (ln 776) | Web link coordinator: routes opened links | [x] checked | none (no screen) | - | DONE (declared) |  |
| P11 (ln 777) | App activation broker: single instance handoff | [x] checked | none (no screen) | - | DONE (declared) | Seen on a packaged macOS app. |
| P12 (ln 778) | CLI shim: installs t3 from app | open | E:s-x-general-desktop | Windows machine | GATED | The Windows .cmd shim has unit tests only (ln 778). |
| P13 (ln 779) | Application menu: native menus | open | E:spec-native-menus, E:windows-integrated-toolbar-menu* (4) | Windows machine | GATED | Windows menu untested (ln 779). |
| P14 (ln 780) | Context menus: native including images | excluded | none | - | EXCLUDED | Excluded: the app draws its own menus. |
| P15 (ln 781) | Running-thread keep-alive: blocks sleep during work | open | none (no screen) | Windows machine | GATED | Windows keep-awake not observed (ln 781). |
| P16 (ln 782) | Saved environments catalog: local secure store | excluded | none | - | EXCLUDED | Excluded: remote environment catalog. |
| P17 (ln 783) | Mac permissions helper: checklist with settings window | [x] checked | E:s-x-general-desktop | - | DONE (declared) | macOS only. |
| P18 (ln 784) | Provider auth callback: Codex sign-in return | excluded | none | account/sign-in | EXCLUDED | Excluded: engine sign-in callback. |
| P19 (ln 785) | Local environment auth: tokens for bundled server | [x] checked | E:scopes-local | - | DONE (declared) | Frame is the read-only local access page (caption: Planned). |
| P20 (ln 786) | V1 local storage merge: drafts, stash, layout, theme | not doable | none (no screen) | - | NOT DOABLE | Not doable: no predecessor format to merge (ln 786). |
| P21 (ln 787) | Linux secret storage: keyring integration | excluded | none | - | EXCLUDED | Excluded: Linux. |
| P22 (ln 788) | Windows foreground: focus handling | open | none (no screen) | Windows machine | GATED | No code owed; no Windows run shows focus (ln 788). |
| P23 (ln 789) | View menu: reload, force reload, DevTools, actual size, zoom in and out ... | open | E:spec-native-menus, E:windows-integrated-toolbar-menu-view | packaged app try-out | GATED | Reload and Force Reload not pressed on a real app (ln 789). |
| P24 (ln 790) | Edit and Window menus: paste as plain text, macOS Speech, minimize, ... | open | E:spec-native-menus, E:windows-integrated-toolbar-menu-edit, E:windows-integrated-toolbar-menu-window | packaged app try-out | GATED | Paste as Text and Speech not pressed (ln 790). |
| P25 (ln 791) | Desktop packaging channels: winget, Homebrew cask, deb (self-updating ... | partial | none (no screen) | Apple signing/release | GATED | Mixed scope; no public signed release for winget or cask (ln 791). |
| P26 (ln 792) | CLI install scripts: shell and PowerShell installers to ~/.local/bin, ... | partial | none (no screen) | Apple signing/release | GATED | No release has published the archives; install.ps1 ran only in CI (ln 792). |
| P27 (ln 793) | System theme following: reads Linux color scheme and OS theme | [x] checked | none (no screen) | - | DONE (declared) | Mixed scope. |
| P28 (ln 794) | Menu-bar popover: icon with running count; popover lists running, needs ... | excluded | E:logo-mono-tray (the mark only; no popover frame) | - | EXCLUDED | Excluded (beyond T3, ln 794): the tray shows the count; the popover is not built. |
| P29 (ln 795) | Quick launcher: global shortcut opens a small window for new and ... | excluded | none | - | EXCLUDED | Excluded (beyond T3, ln 795). |
| P30 (ln 796) | Idle-gated update install: install and restart only with no run active ... | [x] partial | E:s-x-maint-updates-notify, E:s-x-maint-updates-states | packaged app try-out | GATED | Partial: shell-side behavior needs native evidence (ln 796). |
| P31 (ln 797) | Deterministic tool search path: ordered install folders, ... | [x] partial | none (no screen) | packaged app try-out | GATED | Partial: shell-side search path needs native evidence (ln 797). |
| P32 (ln 798) | Windows installer settings: per-user install, silent WebView2 ... | open | E:windows-native-frame, E:windows-integrated-toolbar (window chrome only; no installer screen) | Windows machine | GATED | arm64 package built, not run (ln 798). |
| P33 (ln 799) | Packaged-app startup smoke: install the built package on a disposable ... | [x] checked | none (no screen) | - | DONE (declared) |  |
| P34 (ln 800) | Release evidence: per-asset checksums, installer and lockfile SBOMs, ... | [x] partial | none (no screen) | - | BUILDABLE NOW | Partial: installer contents are not in the recorded SBOM scan (ln 800). Files: scripts/release-evidence.mjs and scripts/release-evidence.test.mjs. M. Unverified: whether an installer exists to scan before a signed release (P3/P25). |
| P35 (ln 801) | Notarization check: require credentials for Developer ID builds, verify ... | partial | none (no screen) | Apple signing/release | GATED | No Developer ID build has met Apple's notary (ln 801). |

## H. Browser and devices: 17 of 45 (36 in scope)

| Row | Title | Status | Frames | Gate | Verdict | Notes |
|---|---|---|---|---|---|---|
| H1 (ln 411) | Browser panel: embedded tabs per thread | [x] checked | E:panel-browser, E:x-browser-empty, E:x-browser-loading, E:x-browser-error, E:x-browser-offline, E:x-browser-console | - | DONE (declared) | The console strip is Planned in its caption. |
| H2 (ln 412) | Address bar and search engines: six engines plus custom template | [x] partial | E:pb-h2-* (6) | packaged app try-out | GATED | Partial: no observed run in the real app (ln 412). |
| H3 (ln 413) | Zoom, viewport, appearance defaults: per-browser preferences | [x] checked | E:preview-more-zoom, E:preview-more-appearance, E:x-browser-device | - | DONE (declared) |  |
| H4 (ln 414) | Local server discovery: lists ports from thread processes | [x] checked | E:thread-details-servers, E:details-popover-many-servers | - | DONE (declared) | Details popover list; the start-page server cards are undrawn. |
| H5 (ln 415) | Mini player: floating preview over chat | [x] checked | none dedicated; the float is named in E:panel-browser, E:preview-more-menu (Float over chat) | - | DONE (declared) | Design gap: a browser mini-player frame (E:device-float is the Devices float). |
| H6 (ln 416) | Agent cursor: visual trace of agent input | [x] partial | E:pb-h16-agent-active; the cursor appears only in the caption of E:panel-browser | packaged app try-out | GATED | Partial: packaged macOS and Windows qualification (ln 416). |
| H7 (ln 417) | Picked element and annotation: page element to composer chip | [x] checked | E:x-browser-pick | - | DONE (declared) |  |
| H8 (ln 418) | Recording: frame rate, key and mouse press overlays | [x] partial | none dedicated; the red recording dot is only in the caption of E:panel-browser | packaged app try-out | GATED | Partial: packaged desktop qualification (ln 418). Design gap: frame-rate, key and mouse overlay options. |
| H9 (ln 419) | Passkeys: bridge for sites in preview | excluded | none (searched passkey: only Orbyn account frames) | - | EXCLUDED | Excluded: credential bridge (ln 419). |
| H10 (ln 420) | Browser profiles: named profiles, clear profile | [x] partial | E:pb-h10-* (11) | - | BUILDABLE NOW | Partial. Parity says Rename is Planned (no service call), but crates/orbyn-core/src/browser/preview/profiles.rs:89 has rename_browser_profile and web/src/features/settings/browser/BrowserProfiles.tsx imports renameBrowserProfile: the row text is stale. Remaining: a real-orbynd run (new web/e2e/real spec) plus the Browser panel Profile choice (web/src/features/panels/browser/BrowserPanel.tsx). S. |
| H11 (ln 421) | Browser import: cookies from other browsers, one time | excluded | none | - | EXCLUDED | Excluded: reads another browser's keychain secrets. |
| H12 (ln 422) | Safari import permission: Full Disk Access guidance | excluded | none | - | EXCLUDED | Excluded: follows H11. |
| H13 (ln 423) | Default browser: macOS links open in T3 | [x] checked | E:s-x-chat-links (Open links from other apps here, in its text) | - | DONE (declared) | Mixed scope; Windows refused. |
| H14 (ln 424) | Link target: system or in-app | [x] checked | E:s-x-chat-links | - | DONE (declared) |  |
| H15 (ln 425) | Remote browser tabs: headless Chrome on host, streamed | [x] checked | E:panel-browser | - | DONE (declared) | Mixed scope; the streamed preview is the Browser panel itself. |
| H16 (ln 426) | Take control: agent/human handover, read-only watch | [x] partial | E:pb-h16-* (7) | - | BUILDABLE NOW (unverified) | Partial. Parity remaining (ln 426) says agent control and the agent-active/paused states are missing, yet the pb-h16 captions say built this sprint and H6 says agent clicks run through real orbynd. App evidence found: PreviewControl route (crates/orbynd/src/routes/preview.rs:244), BrowserPanel.control.test.tsx. Whether an agent-held state exists is unverified. M. |
| H17 (ln 427) | Remote clipboard, file picker, downloads: bridged to device | [x] partial | none (searched clipboard, file chooser, download) | packaged app try-out | GATED | Partial: not observed in the packaged app (ln 427). Design gap: clipboard, file-picker and download states. |
| H18 (ln 428) | Picture-in-picture: phone preview floats over apps | excluded | none | - | EXCLUDED | Excluded: mobile client only. |
| H19 (ln 429) | Browser host setup: sandbox and library guidance | [x] checked | none (no screen) | - | DONE (declared) | Mixed scope: `orbyn browser setup` (CLI). |
| H20 (ln 430) | Device panel: live iOS Simulator or Android Emulator | partial | E:device-launcher, E:device-none, E:device-panel-list, E:device-picker, E:device-running, E:device-shutdown, E:device-gone, E:device-action-* (4), E:device-platform-unavailable* (3), E:device-reading-* (3), E:device-narrow-* (2), E:device-tabs | real device/emulator | GATED | Built hidden/Beta against a mock; the service is tested against fake adb/simctl; nothing ran on a real device (ln 430). Planned frames: device-booting, device-frozen, device-crashed. |
| H21 (ln 431) | Device setup: three-step hub, platform, agent access | partial | E:device-setup-* (10) | real device/emulator, own install of the engine/app | GATED | Service side of tool inspection, the one install and agent access is not built (ln 431). Ungated slice: those routes against fakes, L (crates/orbyn-core/src/devices/tools.rs, crates/orbynd/src/routes/devices.rs). |
| H22 (ln 432) | Device tabs and float: multiple tabs, rename, float over chat | partial | E:device-tabs, E:device-tab-rename, E:device-float, E:device-float-docked-hint | real device/emulator | GATED | Built against the mock; frames stay hidden until a real service reports devices (ln 432). |
| H23 (ln 433) | Device input: touch, type, Home, Back, Recents, rotate, power | partial | E:device-input-touch, E:device-input-text, E:device-input-android, E:device-rotate-landscape | real device/emulator | GATED | Live stream, pointer and typing routes not built (ln 433). Ungated slice: those routes against fakes, L. |
| H24 (ln 434) | Device hinge controls: fold, pose and hinge angle (no 3D model) | open | E:device-fold-* (11) | real device/emulator | GATED | Built hidden against the mock; unconfirmed against adb or simctl (ln 434). 3D model excluded by owner. |
| H25 (ln 435) | Android fold controls: fold or unfold | open | E:device-fold-* (11) | real device/emulator | GATED | Same as H24 (ln 435). |
| H26 (ln 436) | Device tools drawer: appearance, text, accessibility, location, ... | partial | E:device-tools-* (10) | real device/emulator | GATED | Partial: needs its own service contract; nothing ran against simctl or adb (ln 436). Ungated slice: contract and route, L. |
| H27 (ln 437) | Agent devices: agent-device CLI, permission toggle | partial | E:device-agent-* (8) | real device/emulator, own install of the engine/app | GATED | Partial: the agent-device CLI and the service permission route are missing (ln 437). The frames cite H27 and H42. |
| H28 (ln 438) | SSH device hosts: test connection, pinned tools | excluded | none | - | EXCLUDED | Excluded: SSH device hosts. |
| H29 (ln 439) | EAS device hosts: EAS simulator source | excluded | none | hosted/paid service | EXCLUDED | Excluded: hosted EAS. |
| H30 (ln 440) | Simlock hosts: alpha leased device pool | excluded | none | hosted/paid service | EXCLUDED | Excluded: hosted leased pool. |
| H31 (ln 441) | Device tool versions: check and auto install | partial | E:device-tool-versions* (5) | real device/emulator | GATED | Partial: the service has no version check (ln 441). Ungated slice: the check route, M. |
| H32 (ln 442) | Mobile device viewer: stream and control in app, shake detection | excluded | none (no mobile client frames exist) | - | EXCLUDED | Excluded: mobile client only. |
| H33 (ln 443) | SnapShots: window capture to draft with app metadata | open | E:snapshot-* (34) | macOS Screen Recording + Accessibility | GATED | Service built; shell half built on macOS 14+; no real capture or grant can run here (ln 443, docs/snapshots.md). All frames Planned. |
| H34 (ln 444) | SnapShot setup by platform: accessibility data, GNOME, KDE, Hyprland, ... | open | E:snapshot-setup-* (7), E:snapshot-settings-linux, E:snapshot-settings-windows | macOS Screen Recording + Accessibility, Windows machine | GATED | Windows setup is not built (ln 444). |
| H35 (ln 445) | Preview more menu: hard reload, DevTools, separate preview window, move ... | not doable | E:preview-more-* (8) | - | NOT DOABLE | Not doable as written: DevTools cannot inspect a streamed page (ln 445). The rest of the menu is built; native window focus/close/restart and Windows are unobserved. |
| H36 (ln 446) | Device toolbar: responsive mode, viewport presets, rotate, drag handles ... | [x] checked | E:pb-h36-* (6) | - | DONE (declared) | Observed against real orbynd 27 Nov 2026 (ln 446). |
| H37 (ln 447) | Preview start page: recent URL cards, discovered local server cards, ... | [x] checked | E:x-browser-empty, E:x-browser-error | - | DONE (declared) | Design gap: recent-URL cards and discovered-server cards (x-browser-empty shows Start and Type an address only). |
| H38 (ln 448) | Browser history and favicons: address bar suggestions from visited ... | [x] checked | none (searched favicon, suggestion, visited) | - | DONE (declared) | Design gap: address-bar suggestions and remembered tab icons. |
| H39 (ln 449) | Webview crash recovery: reloads a crashed page up to 3 times within 30 ... | [x] checked | none (the enginehost-*crash* frames are the engine host, not a webview) | - | DONE (declared) |  |
| H40 (ln 450) | Incognito tabs: private tabs reopen only until reload or quit and ... | [x] checked | none (searched private, incognito) | - | DONE (declared) |  |
| H41 (ln 451) | Open file in preview: workspace files and terminal links open as ... | [x] checked | E:pc-d27-header, E:thread-details-servers | - | DONE (declared) |  |
| H42 (ln 452) | Agent browser access: global switch, per-project override, and device ... | [x] partial | E:device-agent-off, E:device-agent-permission | real device/emulator | GATED | Partial: the setting fails closed; agent device access is unbuilt (H27) (ln 452). |
| H43 (ln 453) | Auto-show floating preview: setting opens the mini player when an agent ... | [x] checked | none (searched auto-show) | - | DONE (declared) | Design gap: the setting row. |
| H44 (ln 454) | Mobile browser preview: streamed page, tab menu, thread float; shake ... | excluded | none | - | EXCLUDED | Excluded: mobile client only. |
| H45 (ln 455) | Windows listener list: loopback listeners with process names from a ... | [x] checked | none (no screen) | - | DONE (declared) | Windows listener query; CI matrix. |

## O. CLI: 11 of 27 (20 in scope)

| Row | Title | Status | Frames | Gate | Verdict | Notes |
|---|---|---|---|---|---|---|
| O1 (ln 738) | t3 / t3 start: starts server and opens browser | [x] partial | none (no screen: command line) | macOS machine | GATED | Partial: the macOS CLI-launched browser has not been run (ln 738). |
| O2 (ln 739) | t3 serve: headless server with host, LAN, Tailscale options | [x] checked | none (no screen: command line) | - | DONE (declared) | Mixed scope: headless local service. |
| O3 (ln 740) | t3 app: opens project in desktop app | [x] partial | none (no screen: command line) (deep link orbyn:// only) | packaged app try-out | GATED | Partial (ln 740). Ungated slice, S: with no path open_app opens orbyn:// and does not pick the current directory (crates/orbynd/src/bin/orbyn.rs:1027-1034). The packaged project-opening proof needs the app. |
| O4 (ln 741) | t3 up: prompted or flag-driven access setup | excluded | none | hosted/paid service | EXCLUDED | Excluded: remote access setup. |
| O5 (ln 742) | t3 status: current access settings, JSON | [x] checked | none (no screen: command line) | - | DONE (declared) |  |
| O6 (ln 743) | t3 connect and subcommands: login, link, status, publish, unlink, logout | excluded | none | hosted/paid service | EXCLUDED | Excluded: hosted connection. |
| O7 (ln 744) | t3 pair: pairing link with scopes and Tailscale | excluded | none | - | EXCLUDED | Excluded: Tailscale pairing. |
| O8 (ln 745) | t3 auth pairing: create, list, revoke | excluded | none | - | EXCLUDED | Excluded: pairing management. |
| O9 (ln 746) | t3 auth session: issue, list, revoke | excluded | none | - | EXCLUDED | Excluded: remote sessions. |
| O10 (ln 747) | t3 service: install, update, restart, status, uninstall | open | none (no screen: command line) | OS service manager | GATED | Real launchd/systemd exercise not run; Windows reports unsupported (ln 747). |
| O11 (ln 748) | t3 service protect: memory and OOM protection, undo | excluded | none | - | EXCLUDED | Excluded: Linux systemd only. |
| O12 (ln 749) | service.env: literal environment file | [x] checked | none (no screen: command line) | - | DONE (declared) |  |
| O13 (ln 750) | t3 update: exact version, channel, downgrade | [x] partial | E:s-x-maint-updates, E:s-x-maint-updates-states (the app-side update screens) | Apple signing/release | GATED | Mixed, partial: no signed release endpoint, so a release build only checks (ln 750). |
| O14 (ln 751) | t3 uninstall: removes launcher, service, versions | open | none (no screen: command line) | OS service manager | GATED | Mixed scope; real launchd removal not run (ln 751). |
| O15 (ln 752) | t3 doctor: database repair, dry run, fix | [x] checked | E:s-x-maint-repair-confirm, E:s-x-maint-diagnostics | - | DONE (declared) | The Maintenance repair dialog is the app-side counterpart. |
| O16 (ln 753) | t3 thread: list, start, send, show with wait and JSON | [x] checked | none (no screen: command line) | - | DONE (declared) |  |
| O17 (ln 754) | t3 project: add, remove, rename | [x] checked | none (no screen: command line) | - | DONE (declared) |  |
| O18 (ln 755) | t3 environment: link, list, unlink | excluded | none | - | EXCLUDED | Excluded: linked environments. |
| O19 (ln 756) | t3 theme: set, clear, show | [x] partial | none (no screen: command line) | macOS machine, packaged app try-out | GATED | Partial: native focus and macOS unverified; theme set/clear need the desktop person key (ln 756). |
| O20 (ln 757) | t3 browser setup: host sandbox and libraries | [x] checked | none (no screen: command line) | - | DONE (declared) | Mixed scope. |
| O21 (ln 758) | t3 trace summary: trace reporting | [x] checked | none (no screen: command line) | - | DONE (declared) |  |
| O22 (ln 759) | t3 triage: starts Claude or Codex in terminal | open | E:s-x-about-triage-error, E:s-x-about (the About triage entry) | macOS machine, Windows machine | GATED | Real terminal and Ctrl-C observations need those platforms (ln 759). |
| O23 (ln 760) | Config inputs: flags, environment, home directory | [x] checked | none (no screen: command line) | - | DONE (declared) |  |
| O24 (ln 761) | Hidden helpers: ACP MCP bridge and call, SSH helper, service launcher, ... | [x] checked | none (no screen: command line) | - | DONE (declared) | Mixed scope. |
| O25 (ln 762) | Start in directory: t3 <path> starts there, bare names only if the ... | [x] checked | none (no screen: command line) | - | DONE (declared) |  |
| O26 (ln 763) | Try without install: npx t3@latest; t3 help full reference | [x] partial | none (no screen: command line) | owner's decision | NEEDS DECISION | Partial: no npm launcher or npx distribution (ln 763). Publishing a package is the owner's call. |
| O27 (ln 764) | Render benchmark: replay a seeded 50 KB reply in fixed deltas into this ... | [x] partial | none (no screen: command line) | live evals budget | GATED | Mixed, partial: no quiet-machine baseline or reference build (ln 764). |

## Ungated slices inside GATED rows

The row waits on a gate, but this part can be built now against fakes or in code. Sizes are mine.

| Row | Ungated slice | Files (all read at app `origin/main`) | Size |
|---|---|---|---|
| O3 | `orbyn app` with no path opens `orbyn://` and does not pick the current directory | `crates/orbynd/src/bin/orbyn.rs:1027-1034` | S |
| I45 | Run the composer permission modes against real orbynd | `web/e2e/real/` (new spec), `ComposerTraits.test.tsx` named in parity ln 511 | S |
| I26 | Wire the Muse host family into the core (replay-tested, not wired) | not located; parity ln 492 only. Unverified that wiring before a real `muse` run is wanted | M-L |
| H21, H23, H26, H31 | Service routes: tool inspection and install, live screen stream, pointer and typing, the tools drawer contract, version check; the web is built against a mock | `crates/orbyn-core/src/devices/` (`tools.rs`, `mod.rs`), `crates/orbynd/src/routes/devices.rs`, `crates/orbynd/tests/devices.rs`, `docs/devices.md`; the tick needs a device | L each |

## Frames to draw, in priority order, Providers first

**No row is NEEDS FRAME** under the lead's rule. Each item below is a built or Planned behavior with no merged frame (or a frame the app has outgrown) on a row that is done or gated, so drawing it unblocks nothing today, but it is the design debt on these six families. Order: Providers by how close the app is to ticking the row, then Browser, then Desktop shell. I did not check any item against the app's own screen; states come from the parity row, and the file named is where to look.

| # | Row | What to draw (states) | App or service evidence | Built or Planned | Also gated by |
|---|---|---|---|---|---|
| 1 | I9 Codex feedback | On the Codex provider page only: the Send feedback entry opens a form: optional reason, Include logs (off by default), Send; sending; sent with the returned report id; refused as `unsupported` for any other engine; failed; narrow window. `E:s-x-provider-detail` draws only the row. | `POST /api/engines/{id}/feedback` (`crates/orbynd/src/routes/engines.rs:43`); `web/src/features/settings/providers/ProviderDetail.tsx`, `ProviderFeedback.test.tsx`; `web/e2e/real/provider-feedback.spec.ts`; states from parity ln 476 (the test files were not read) | Built (server and web done). Nothing Planned; the row stays open for the owner's own Codex run | account (own Codex) |
| 2 | I41 Composer provider-status banner | The banner above the composer for problem, missing, signed out, updating, recovered and unknown authentication, with Check again and the unsent draft kept; narrow window. Related frames (`E:claude-path-picker-signed-out`, `E:enginehost-thread-send-disabled`) cover other places. | `web/src/features/thread/composer/ComposerHealth.test.tsx`; `web/e2e/real/provider-health.spec.ts`; parity ln 507 | Built (web done). Not driven in the packaged webview | packaged app try-out |
| 3 | I15 `$` skill menu | The `$` menu in the composer for Claude only: config, checkout and plugin sources, `plugin:skill` names, an empty state, and no menu on other engines. The composer frames show only the "$ skills" hint. | `web/e2e/real/claude-skills.spec.ts`; `crates/orbynd/tests/composer.rs`; parity ln 481 | Built (server and web done) | account (own Claude) |
| 4 | I42 Per-project provider toggle | Settings > Projects: each engine on or off for this project, and what a project-disabled engine looks like in the engine picker. `E:engine-picker-project-default` is the default engine, a different control. | Parity ln 508 says server and web done; I did not locate the web component (**unverified**) | Built per the row | none (row is done) |
| 5 | I40 Forced model refresh | The provider card's refresh: refreshing with the last list kept, a failed refresh that keeps the last good list and says so, the engine moved away, recovered. "Refresh models" occurs in the text of `E:provider-cursor` and `E:provider-opencode`, so check those first (**unverified** that they draw the failure states). | `web/e2e/real/provider-model-refresh.spec.ts`; `ProviderDetail.tsx:119` (`api.refreshEngines`); parity ln 506 | Built (partial) | packaged app, Windows |
| 6 | I39 and I38 Update all | Re-judge, not new frames: `E:updateall-*` (6) are titled Planned while parity ln 505 says web done, with the confirm dialog listing each installer command and failures by name. `E:install-running` should show the installer's latest line (ln 504). | app component not located; parity ln 504-ln 505 (it names `ProviderUpdateProgress.test.tsx`) | Built per the rows | Windows |
| 7 | H37 Browser start page | Recent pages list, discovered local-server cards and the unreachable page with mapped error messages. `E:x-browser-empty` shows only Start and Type an address. | `web/src/features/panels/browser/StartView.tsx:27,71-72` (Recent pages list); discovered-server cards **unverified** | Built (row ticked) | none |
| 8 | H8 Recording options | Max FPS, mouse-press and key-press overlays before Start; recording (red dot); finishing; saved; the privacy suppression note. | `web/src/features/panels/browser/BrowserRecording.tsx:13,28-32`; `previewRecording.ts`; parity ln 418 | Built; no video encoder (Planned) | packaged app |
| 9 | H17 Page bridges | Copy a selection, paste, a file chooser waiting for files, a download saved to the tab folder. | `web/src/features/panels/browser/PageBridge.tsx`; `web/e2e/real/browser-bridge.spec.ts`; parity ln 427 | Built (partial) | packaged app |
| 10 | H5 Browser mini player | The read-only floating preview over chat (`PreviewFloat`), with its move, close and bring-back controls. `E:device-float` is the Devices float, not this. | `web/src/features/panels/preview/PreviewFloat.tsx`; parity ln 415 | Built | none |
| 11 | H38, H43, H40 | Address-bar suggestions and remembered tab icons (`browserHistory.ts`, `SiteIcon.tsx`, `web/e2e/real/browser-icons.spec.ts`); the Auto-show floating preview setting row (parity ln 453); the private tab marker (ln 450). | as named | Built | none |
| 12 | P7 and P4 Update dialog | The Update everything dialog with step progress and Retry. Only the Updates popover and Maintenance rows are drawn (`E:update`, `E:s-x-maint-updates-notify`). **Unverified** that no frame draws it. | parity ln 770, ln 773 | Built; the desktop step needs a release (Planned) | Apple signing/release |

Not drawn and not needed: rows with no screen (service, CLI, CI), excluded rows, and section Q. Rows whose frames are marked Planned and whose app is unbuilt (devices H20-H27, H31; Snap Shot H33-H34; update tracks P6; scopes L18, L28) already have frames; they wait on gates, not on design.

## Unverified

- No test or app run. App claims come from `git show origin/main:` of `docs/parity.md` and file listings or single-line greps; whether a component draws a state is read from a line or a test name, never run.
- The parity file is a checklist of declarations (its own note). H10 and I39 contradict the code or the frames, so other rows may be stale too.
- Frame matching: ids and titles are exact. Captions and frame text are searched by words, and several frames contain a whole sample app shell, so a word hit in text alone is not evidence; I marked text-only matches and kept to head matches for the rest. A frame in an artifact other than the three named (`account-designs.html`, `planner-designs.html`, `studio-designs.html`, `notes-designs.html`) was not searched.
- H16: whether an agent-held page state exists. The parity remaining text, the pb-h16 captions and H6 disagree.
- I53: whether `web/e2e/real/provider-discovery.spec.ts` drives the web page, which would let the row carry `web done`.
- I56: whether a signed-out real probe run (build host Claude 2.1.318, parity ln 478) satisfies "no real installed claude was run".
- I26: that wiring the Muse host family before a real `muse` exists is wanted. I42 and I40 components not located. H4 and H37 discovered-server cards not located. P7 dialog frame not found.
- P34: whether an installer exists to scan before a signed release (P3, P25).
- Sizes (S, M, L) are estimates; owners are not assigned here.