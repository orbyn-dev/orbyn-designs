# Orbyn Engineering · Counterexamples (v1)

Native Counterexamples inside the Crew conversation. Open [the gallery](../../artifacts/counterexamples-designs.html), pick a frame, and switch Light, Dark or Dim. Reduce motion previews the reduced replay in `cx-motion`.

These frames are illustrative states, not a release or verification record. Every number, run, bot and choice is invented. Choosing, deferring or dismissing in the gallery records nothing and sends nothing.

Regenerate with `python3 kit/build_counterexamples.py` from the repository root. Edit the generator, `kit/counterexamples/` or the tokens. The page reuses the Engineering Pass 617 stylesheet and tokens v2.0.0 and adds only the Counterexamples surfaces (`kit/counterexamples/cx.css`, `cx.js`, `cx_parts.py`).

## Where it lives

A finding is one card in the Chief of Staff reply, inside the existing thread: no new dashboard, no separate navigation and no extra permission surface. Replay expands in place in the app; the gallery links between the still and replay frames. Scenario history and an explicit run action belong beside the thread's existing Explore consequences action in the composer.

| Surface | App home (planned) | Design source |
| --- | --- | --- |
| Inline finding card | Persisted `crew.counterexample_finding` thread event in the Chief thread, projected in the timeline | `cx-finding`, `cx-replay`, `cx-cause` |
| Paired comparison | Same card, expanded to a synchronized two-fix replay with a text explanation | `cx-pair`, `cx-decided`, `cx-outcomes` |
| Repair ownership | Existing Crew bots/tasks; the card and thread show owner and independent verifier | `cx-repair`, `cx-loop-stopped` |
| Scenario history and runs | Composer action beside Explore consequences | `cx-probing`, `cx-empty` |
| Decision controls | Person-only choices on the finding; only a chosen behavior can save a project rule | `cx-outcomes`, `cx-decided` |

## Frame map

| Group | Frame id | State drawn |
| --- | --- | --- |
| Finding | `cx-finding` | One finding in the Chief reply: observed mismatch, still frame, rule, actions, evidence |
| Finding | `cx-replay` | Replay of A + B: one timeline drives frame, verdict and caption; text version |
| Finding | `cx-cause` | Four-version comparison: shared base, A, B and A + B; only A + B fails |
| Decision | `cx-pair` | Paired replay of two valid fixes, the question, text explanation and choices |
| Decision | `cx-decided` | After the person chooses: rule saved, what now fails and what still passes |
| Decision | `cx-outcomes` | What each answer saves: choose one, accept both, decide later, dismiss |
| Repair | `cx-repair` | One repair owner, an independent verifier and a recheck on the final revision |
| Repair | `cx-loop-stopped` | Two failed repairs stop automatic work and ask the person |
| States | `cx-probing` | Bounded run in progress: schedules, time limit, repeats and one stop control |
| States | `cx-empty` | No finding, with what was and was not covered (not a pass) |
| States | `cx-error` | Runner unavailable: no result recorded, retry only |
| States | `cx-cancelled` | Stopped: partial counts labelled as not a result |
| States | `cx-stale` | Needs replay: the revision changed; old replay kept and labelled |
| States | `cx-inconclusive` | Repeats disagreed: neither failure nor pass; repairs and rules unchanged |
| Narrow · 390 px | `cx-narrow` | Expanded finding and replay edge to edge in the transcript |
| Narrow · 390 px | `cx-narrow-pair` | Paired fixes stacked; one timeline moves both; choices full width |
| Keyboard & motion | `cx-keyboard` | Focus order, visible ring, frame stepping and decision controls |
| Keyboard & motion | `cx-motion` | Reduced motion: Play replaced by frame steps; frames switch immediately |

## Interaction contract

- **One timeline.** A replay moves the selected row, detail, body, actions, verdict, caption and text together. Play starts at 0.0 s, advances a frame every 0.5 s and stops on the last frame; it never starts by itself. Step controls and arrow keys move the same timeline.
- **Accessible equivalent.** Each screen is a labelled image; the caption, the text version and “The difference in words” carry the same facts, so the replay is never the only way to learn the difference.
- **Decision controls.** Choose fix 1, choose fix 2, accept both, decide later or dismiss. Only choosing a behavior records a project rule; accept both keeps both valid without merging or shipping; decide later keeps the question open; dismiss records no policy. Only the person can save or change a rule.
- **Authority.** No choice starts a merge, widens permissions or edits a checkout. The finding card never asks the person to repeat a question an existing rule already answers.
- **Stale evidence.** When the revision changes, choices wait for a current replay. Decide later and dismiss remain available and still record no rule. The old replay stays readable, labelled as stale.
- **Repair.** One owner and a different independent verifier. The verifier sees the unchanged case and one unseen variation. After two failed repairs on the same finding, automatic work stops and the person is asked. Nothing loops in the background.
- **Keyboard and focus.** Focus never moves on its own. After a choice the other controls become unavailable and a status message announces the saved result. Native controls and platform shortcuts are used; no extra shortcuts replace browser or operating-system ones.
- **Reduced motion.** Play is hidden and replaced by Step back and Step forward. Frames switch immediately; no cross-fade, slide, progress animation or face motion runs. Faces hold still; status is always written as a pill and a sentence.
- **Narrow windows.** At 390 px the finding and paired question run edge to edge in the transcript; the selected row sits above the detail; choices stay equal weight and full width.

## Evidence and copy facts

- The failure is shown as a sampled frame: row and header say #42 while the body and an enabled action belong to #41. The final screen is correct, which is why a final-state check would miss it.
- A legitimate loading frame is either a blank panel or the previous review clearly labelled with its own heading and no enabled actions.
- Evidence names the repository and revision, repeat count, fixture (`reviews.switch-identity.v1`) and runner. Synthetic item ids and labels only; no raw DOM, repository prose or model text is drawn as an instruction.

## Traceability

- **Artifact:** `artifacts/counterexamples-designs.html` · **version** `v1` · 16 December 2026 · built on Engineering Pass 617 and tokens v2.0.0.
- **Frame ids:** see [ids.txt](ids.txt) (18 frames).
- **App PR:** cite `artifacts/counterexamples-designs.html` and the frame ids built in the description's `Frames built:` line. Match Light, Dark and Dim and the copy above; any state not drawn here needs a design PR before it is built.
- **Contract:** `docs/counterexamples.md` and `docs/architecture.md` in the app repository describe the behaviour these frames draw.
