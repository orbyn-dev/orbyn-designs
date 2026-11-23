# Pass 131: connect-agent frames are not the Providers table; nothing redrawn

No kit script and no HTML change in this pass. Read only the app (`git show origin/main:<path>`, clone HEAD never moved), origin/main 2d2bca827.

## What the code draws (it decides)
- "Connect an agent" is step 2 of the first-run wizard: `web/src/features/onboarding/WelcomeWizard.tsx`, `AgentsStep`, styled by `onboarding.css` (`.welcome-agents`). It does not use `ProviderTable.tsx` or `ClaudePathRows.tsx` (grep of `web/src/features/onboarding` finds neither).
- It lists the service's engines directly (`listedEngines`: every managed engine, an ACP one once installed): one row per engine, `engine.name` ("Claude Code"), the line `version · installed`, the next command (`code.welcome-agent-next`), and the action: the Ready check, or Copy for a sign-in command; then a fixed "ACP registry" row with an Open link to Settings · Providers. Check again shows only while some agent is not Ready (`missing`); Back and Continue are the actions.
- A newly connected agent appears here only through `refreshEngines` (Check again): its row turns from Copy to the Ready check. There is no Claude (SDK) / Claude (CLI) split, no host chip, no Not selected pill in this step.

## Ids found (grep of every id starting `connect-agent`)
connect-agent, connect-agent-ready. There is no narrow variant. Both draw the wizard step with one "Claude Code" row (2.1.318 · installed, Ready), Codex (Copy `codex login` in connect-agent; Ready in connect-agent-ready) and the ACP registry row, Check again present or absent as `missing` says. They match `AgentsStep` and `WelcomeWizard`.

## Decision
Both frames are unchanged. Drawing the two Claude rows there would show something the app does not draw in this step, so the old-layout premise of pass 110's "Open" list does not hold for these two: the one-row wizard list is the current layout. Captions say nothing of the Open-button table; unchanged. Ids, TOC and screen count untouched (no edit).

## Not verified
The app was not run. The remaining items of pass 110's list (updateall-*, enginehost-gaps-*) are other groups.
