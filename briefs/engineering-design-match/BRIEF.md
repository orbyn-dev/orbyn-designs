> Moved into orbyn-designs. The design source is now `artifacts/engineer-designs.html` in this repo (local clone: /Users/anhdang/Documents/Github/orbyn-designs). `section.py` and `ids.txt` sit beside this file; `section.py` already reads it from there. Always work from the repo, never from a temp folder. Re-read the file after any new version is pushed.

# Shared rules for every Orbyn Engineering design-match worker

## Where things are
- App repo worktree: /Users/anhdang/Documents/Github/orbyn-engineering/repo/orbyn-engineering-wt/design-shell (branch feat/design-shell). Web UI is in web/.
- Design source (the current Engineer Designs page): engineer-designs.html in this folder.
  - Get one screen's exact HTML with `python3 section.py <screen-id>`.
  - The CSS classes the frames use are in the page's `<style>` blocks. Search engineer-designs.html for a class name to find its values.
- The screen list with ids is in ids.txt here. The old inventory (component paths and status per screen) is ../design-match/screens-final.json.
- Motion spec rows: ../design-match/motion-final.json.
- Designer answers given in chat so far: ../design-match/pr-row-answers.md.
- App tokens: web/src/styles/tokens.css. Map design variables to them: --t1..t4 text, --raise, --sel, --line, --line2, --amber-text means --color-warnText, and the motion tokens --m-fast, --m-base, --m-slow, --m-io, --m-out. Use the exact radius and text tokens. Never round a design value to a nearby token. If a design value has no token, add one in tokens.css with the design's exact value.

## Hard rules
1. **Build only what the design shows.** That covers every screen, state, control, copy string, layout, size, colour, motion and behaviour.
   - If something you need isn't in the design source, the motion rows or the designer answers, STOP on that piece. List it under "Needs the designer" in your report.
   - Don't invent anything, don't borrow from another app, and don't add finished-looking placeholders.
   - Anything else you can finish, finish.
2. **Copy is exact.** Use the strings the design shows, with the same capitalisation and punctuation.
3. **Check all three themes.** Every screen must work in Light, Dark and Dim.
   - The design defines `[data-th=dark]` and `[data-th=dim]`. The app's themes are in tokens.css.
   - Reduced motion: fades only, at --m-fast, with no loops.
4. **Data-gated rule.** An option whose data doesn't exist yet is hidden, and appears in its drawn place later.
5. **Loading.** Show nothing for 400ms, then a static skeleton with no shimmer.
6. **Focus.** Use the shared rule in web/src/ui/focusReturn.ts and usePopover.ts. Never write per-component focus code.
7. **Tests.** Write one test per behaviour (vitest and testing-library). Don't test the same contract at both unit and e2e level. Visual matching is proven with screenshots, not snapshot tests.
8. **Checks before committing.** From web/, run `npm run -s check` and `npx vitest run --testTimeout=30000`. Both must pass.
9. **Commits.** Commit on the branch with no AI attribution: no Co-Authored-By, no "generated", no model names. Don't push; the lead pushes.
10. **Stay in your files.** Another worker may be editing other files in the same worktree. Never stage files you didn't change (`git add <your paths>` only). Never use git stash, reset or checkout on other files.
11. **Disk space is tight.** Delete your own test-results/ and screenshot scratch files when done. Don't run cargo builds unless the brief says to.

## Screenshot proof
- Start the dev server on a free port, e.g. `npx vite --port 53xx --strictPort` from web/, using a port nobody else holds. Check with `lsof -nP -iTCP:<port> -sTCP:LISTEN`. Stop it when done.
- The mock API in dev serves deterministic data. Use the app's existing dev fixtures and preview routes (grep web/src for "preview" and "fixture") to reach each state.
- Capture each screen in Light, Dark and Dim at 1160x700, the design's frame size, with Playwright from web/node_modules.
  - Use `PLAYWRIGHT_BROWSERS_PATH=/Users/anhdang/Documents/Github/orbyn-engineering/repo/orbyn-engineering-wt/preview-bridge/web/node_modules/playwright-core/.local-browsers` so nothing is downloaded.
  - Save the shots under the screenshot folder the brief names.
- Compare each one side by side with the design frame. To render the frame, open engineer-designs.html in the same headless browser and screenshot the `#<id> .app` element. Its theme buttons set `data-th`.
- List every remaining mismatch you couldn't fix, and say why.

## Report
Keep it short:
- the commit SHA
- the files you changed
- test counts
- the screens matched, with their screenshot paths
- remaining mismatches
- "Needs the designer" items, each phrased as a question
