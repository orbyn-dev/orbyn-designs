# Pass 74: ACP engine status screens (Kiro, Factory Droid, Oh My Pi, Mistral Vibe, GLM, Kimi Code)

Built on origin/main 08debf74 by `kit/fix_engineer_acp_status.py` (one new script). Idempotent: a second run prints "already applied". 13 frames added, 12 existing frames corrected in place (text only); bytes outside those sections are identical except the 13 TOC links, one style block and the screen count (1463 to 1476), asserted by the script. Code read-only (app origin/main 06f1add46, orbyn-engineering #1166, #1170, #1171).

## What the code says (and the frames now follow)
- managed:false (Unmanaged, Reviewer only) is Kiro, Factory Droid, Oh My Pi, Mistral Vibe, GLM (known.rs asks:false). Kimi Code asks (asks:true): managed, no label, may write. The lead's list put Kimi with the six; the code decides.
- #1170 built the visible Unmanaged word (picker chips, headings, trigger, composer, draft). Crew tiers draw only the Reviewer only chip, reason as tooltip: "Orbyn cannot ask before it acts" (service and web fallback, no engine name, no full stop); button is Map it for every engine; no Unmanaged/Not verified beside the name (Planned).
- #1171: "Orbyn cannot ask before <Engine> acts." then a new sentence ("It can't run where approvals are required." / "This thread has one mode."); only Cursor keeps the comma clause.
- Provider list line for an ACP row is the program alone ("kiro-cli"). "Not seen asking before it acts." is not in the code: Planned. Signed out / Start failed for ACP engines and start_issue are not in the code: Planned.
- engine_mode_refused is raised only for engines whose modes include no_approvals (Cursor). For managed:false engines: Planned.
- Crew router already refuses a pinned writing pick of such an engine (RejectionWhy not_managed, "<Name> can't be gated by Orbyn, so it can't write.", never swapped). "Reassign engine" and "Add reviewer lane" are inert in the beta: every Crew picker is Planned.

## Drift fixed in existing frames
engine-acp-list-ready, -only-ready, -ready-narrow (captions: the row note is Planned; only-ready no longer claims "nothing the code does not build"); engine-picker-open-unmanaged (Planned to Beta for the word, rest Planned); engine-picker-crew-tiers and -narrow (reason line removed from the wide frame, tooltip only; "Map as reviewer" to "Map it"; caption: service reviewer_only is built); unmanaged-thread-open (+narrow) and unmanaged-thread-mode-refused (4 frames): #1171 sentences, caption says what is built.

## New frames (acp-status-*)
list-mixed, list-signed-out-narrow, list-not-installed-narrow, picker-states, picker-states-narrow, crew-tiers, crew-tiers-narrow, crew-writer-picker (+narrow), crew-reviewer-picker (+narrow), crew-start-refused (+narrow).
Detail pages for the six in Ready / Signed out / Start failed / Not installed already exist (engine-acp-*-states); audited, strings match, not redrawn.

## Checks (CI off, temporary: these are the local checks)
- Script: counts asserted, second run no-op, bytes outside new/changed sections identical, caption-only frames have identical stage HTML.
- html.parser: 13 new + 12 changed sections balanced.
- By eye: all 21 new or stage-changed frames x Light, Dark, Dim (63 images), one at a time, fresh headless Chrome per theme, after the last edit and on the final base. Two layout fixes during the pass (picker heights, writer dialog height) were re-rendered and re-viewed in all themes. Caption-only changes (4 frames) were proofread as text.
- Scripted (tools/frame-contrast-overlap.mjs): contrast min 5.05 Light, 5.31 Dark, 5.51 Dim, nothing below 4.5; 16 disabled texts and 152 covered texts skipped. Clip flag only the picker chip row, which scrolls sideways by design; one overlap flag is hidden thread text under the opaque narrow popover. Injected overlap flagged in each theme.

## Not verified
- Nothing ran against a real Kiro, Droid, OMP, Vibe, GLM or Kimi install; commands and sign-in lines are the code's and the vendors' guides.
- Sample paths, versions, models and the brief are examples.

## Questions for Eng 4
1. Kimi Code is managed in the code (asks:true). Should it stay unlabelled?
2. start_issue is not on EngineStatus in main; row note "Not seen asking before it acts." is not written by provider_list.rs. Confirm both are still intended.
3. Crew refusal reason says "can't be gated"; crew_role_reason says "Orbyn cannot ask before it acts". Intended two wordings?
4. Does the Crew tier save refuse mapping a reviewer-only engine as Builder, or only the router at pick time?
