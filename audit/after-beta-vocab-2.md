# After the beta becomes Planned, part 2: components, crew-motion, notify recovery

Lead ruling (2026-11-22), follow-up to `audit/after-beta-vocab.md`. Script: `kit/fix_after_beta_vocab_2.py` (in place, idempotent: a second run prints "already applied: nothing to do"). Built on main e3e8ef31 (#434). Classes as in part 1: a = pill / label, b = prose reworded so it promises no time, c = other (CSS comment, class names, caption added).

## Counts

| page | hits before | a | b | c | sections changed |
|---|---|---|---|---|---|
| components.html | 5 (3 "After the beta", 2 "after the beta") | 3 | 2 | 0 | status, terminal-input |
| crew-motion.html | 6 (5 "After the beta", 1 "comes after the beta") | 2 | 4 | 0 | map-live, flow-fanout, rules |
| engineer-designs.html | 1 left (the CSS comment, class c, untouched) | 0 | 0 | 4 caption edits | s-x-maint-updates-notify-edge, update-tracks-switch, -nightly, -back |

No heading ends with two identical Planned marks: no merge needed (terminal-input has one heading pill; the in-demo pill is a different element).

## Engineer: not built (Eng 3)

The notify download flow (#514: Download update, then Restart to update; POST /api/updates/app/download, /apply, web downloadAppUpdate) is built and reachable only in a build with a configured updater (ORBYN_UPDATE_PUBKEY / ORBYN_UPDATE_ENDPOINT); unsigned CI and test builds show "This build has no update channel." There is no edge or channel concept in the app: no setting chooses a channel and nothing handles an edge or channel boundary.

- `s-x-maint-updates-notify-edge` draws the notify recovery states. Eng 3's per-state answer (read from origin/main, not run; all of it needs a build with a configured updater): offline, active runs (desktop only), installing and install failed are built and drawn in Maintenance; a changed release is built but has no refresh control. Not built: any refresh action, a pill "Update failed" or dialog "Retry" for an app install failure (they follow only library and engine run failures), and an edge or channel boundary. The frame keeps the Planned pill and gets the caption pills "built, hidden" and "not built" and one sentence with that split. Its drawn strings match Eng 3's; `s-x-maint-updates-states` and `-notify` strings agree too, so they are unchanged.
- `update-tracks-switch`, `-nightly`, `-back` (the channel picker beyond today's dimmed Nightly row): caption pill "not built"; -nightly and -back also get the sentence "Not built: no setting chooses an update channel today. Today the Update track row lists Stable, with Nightly dimmed and Planned (update-tracks)." (-switch already said "it is not built").
- Left as they are: `update-tracks`, `update-tracks-narrow`, `s-x-maint-updates`, `-states`, `-notify` (they draw only today's dimmed, Planned Nightly row, or the built flow). No other Engineer frame draws a channel or edge picker (grep of "channel" and "edge" over every section: the other hits are layout words, "No update channel", ORBYN_CHANNEL in update-tracks prose, or the claude-path frames, which have none).

## Changes

| file | old | new | class |
| components.html | `(the sync words come after the beta).` | `(the sync words are Planned).` | b |
| components.html | `<h5>Sync · after the beta</h5>` | `<h5>Sync · Planned</h5>` | a |
| components.html | `<h2>Terminal input editor<span class="sbb-label">After the beta</span></h2>` | `<h2>Terminal input editor<span class="sbb-label">Planned</span></h2>` | a |
| components.html | `Used by the terminal frames in Engineer Designs. After the beta: terminal for commands you type.` | `Used by the terminal frames in Engineer Designs. Planned: terminal for commands you type.` | b |
| components.html | `border-color:var(--line2)">After the beta</span></span></div><div class="pe-ibody">` | `border-color:var(--line2)">Planned</span></span></div><div class="pe-ibody">` | a |
| crew-motion.html | `Cancel reads “Use the Board card” and Reassign is After the beta.` | `Cancel reads “Use the Board card” and Reassign is Planned.` | b |
| crew-motion.html | `Reassign engine comes after the beta).` | `Reassign engine is Planned).` | b |
| crew-motion.html | `<span class="cmpl">After the beta</span>` | `<span class="cmpl">Planned</span>` | a |
| crew-motion.html | `<span class="cmpl">After the beta</span>` | `<span class="cmpl">Planned</span>` | a |
| crew-motion.html | `it is marked After the beta, as in Flow.` | `it is marked Planned, as in Flow.` | b |
| crew-motion.html | `Reassign is After the beta. They do not drag` | `Reassign is Planned. They do not drag` | b |
| engineer-designs.html | `s-x-maint-updates-notify-edge: pill Planned` | `s-x-maint-updates-notify-edge: pill Planned + "built, hidden" + "not built" + sentence` | c |
| engineer-designs.html | `update-tracks-switch: pill Planned` | `update-tracks-switch: pill Planned + "not built"` | c |
| engineer-designs.html | `update-tracks-nightly: pill Planned` | `update-tracks-nightly: pill Planned + "not built" + sentence` | c |
| engineer-designs.html | `update-tracks-back: pill Planned` | `update-tracks-back: pill Planned + "not built" + sentence` | c |

## Verification

- Counts asserted in the script; a second run changes nothing. Bytes outside the changed sections identical (components 25 sections, crew-motion 24, Engineer 1580; TOC and section ids unchanged). The four Engineer stages (everything from the stage div on) are byte-identical; only captions changed.
- html.parser: 0 unbalanced before and after on all three pages.
- By eye (fresh headless Chrome per theme, copies with `<meta charset="utf-8">`, one image at a time, Light/Dark/Dim): components status and terminal-input; crew-motion map-live, rules and flow-fanout (the Add reviewer pill only exists after the animation, so flow-fanout was shot with animations on, 5 s); Engineer the four frames above. 27 views plus 3 animated. notify-edge was re-viewed in all three themes after its final edit (Eng 3's per-state answer); the other three Engineer sections are byte-identical to the ones viewed. Everything was viewed on main e6c817f6-era pages before the rebuild on e3e8ef31 (#434 only adds claude-path-* frames; the changed sections are byte-identical to the viewed ones).
- Contrast from pixels (darkest-to-background ratio of the changed text and pills): all at or above 6.28 except the crew-motion "Planned" pill in Light (4.42; 9.5 px text, antialiased). An untouched Planned pill on the same page measures 4.29 in Light the same way (class cmpl, token --planned-text): not from this change.
- Not done: the full contrast/overlap scan (`tools/frame-contrast-overlap.mjs`) was not run; pixel measures above cover the changed regions only. The per-state facts come from Eng 3 (read from main, not run); the app was not read here.
