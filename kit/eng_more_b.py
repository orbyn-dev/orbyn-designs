"""Threads, terminal and phone."""
from eng_more_lib import *

T = []  # threads
X = []  # terminal
P = []  # phone


def addt(id, title, desc, stage):
    T.append((id, title, desc, stage))


def addx(id, title, desc, stage):
    X.append((id, title, desc, stage))


def addp(id, title, desc, stage):
    P.append((id, title, desc, stage))


def PLAIN(inner, comp=None, hdr=None, between=""):
    """Thread column without the default history; inner is the content of .col."""
    return COL((hdr or HDR()) + TL(inner, gap=16) + between + (comp if comp is not None else COMP()))


def PANEL_DIFF():
    return PANEL("Diff", PB(FILE("auth/redirect.ts", num(2, 1), on=True) + FILE("auth/redirect.test.ts", num(2, 2)) + HUNK()))


def TA(*a):
    return APP(*a)


SAY1 = SAY("The redirect ignores the <code>next</code> parameter, so everyone lands on /home. I changed it to use <code>next</code> when it points inside the app, and <code>/</code> otherwise.")
HDR_IDLE = HDR(status=ic("check") + "Done · 1m 16s")

# ---------- streaming and interruption ----------
addt("x-chat-streaming", "Reply streaming, with stop",
     "The reply writes itself in. The send button becomes Stop, and Esc does the same. Steps appear as they happen.",
     APP(PLAIN(YOU(Q1) + STEPS(STEP("eye", "Read 4 files"), STEP("", SP + 'Editing <span class="t2">auth/redirect.ts</span>')) +
               SAY("The redirect ignores the <code>next</code> parameter, so everyone lands on /home. I’m changing it to use <code>next</code> when it points inside the app" + CARET),
               comp=COMP(stop=True, top='<span class="t3" style="font-size:11.5px;position:absolute;right:56px;bottom:14px">Esc to stop</span>')), PANEL_DIFF()))

addt("x-chat-interrupted", "Interrupted, then resumed",
     "Stopping keeps everything written so far. A marker shows where, and the next message picks up from there.",
     APP(PLAIN(YOU(Q1) + STEPS(STEP("eye", "Read 4 files")) + SAY("The redirect ignores the <code>next</code> parameter, so everyone lands on /home. I’m changing it to use") +
               DIV(ic("stop") + "Stopped by you · 14:02") + YOU("Keep going, but don’t touch the tests.") +
               SAY("Resuming from the redirect. I’ll leave the tests as they are.") + STEPS(STEP("edit", 'Edited <span class="t2">auth/redirect.ts</span>', num(2, 1)), STEP("", SP + "Running npm run lint")), comp=COMP(stop=True)), PANEL_DIFF()))

# ---------- content ----------
CODE = ('<div class="src"><i>1</i><span class="k">export function</span> after(req) {\n<i>2</i>  const next = req.query.next\n<i>3</i>  <span class="k">if</span> (!next) <span class="k">return</span> <span class="s">"/"</span>\n<i>4</i>  <span class="k">const</span> url = <span class="k">new</span> URL(next, <span class="s">"http://app"</span>)\n'
        '<i>5</i>  <span class="k">if</span> (url.host !== <span class="s">"app"</span>) <span class="k">return</span> <span class="s">"/"</span>\n<i>6</i>  <span class="k">return</span> url.pathname + url.search\n<i>7</i>}</div>')
addt("x-chat-code", "Long code block with copy",
     "A code block has its file name, a copy button and a fold for long code. Copying confirms in place.",
     APP(PLAIN(YOU("Show me the safer version.") + SAY("Here is the version that checks the host before it redirects:") +
               '<div class="card" style="padding:0;overflow:hidden;gap:0;background:var(--main);box-shadow:0 0 0 1px var(--line2)"><div style="display:flex;align-items:center;gap:8px;padding:6px 8px 6px 12px;border-bottom:1px solid var(--line);background:var(--raise)"><span class="mono t2">auth/redirect.ts</span><span class="t4" style="font-size:11.5px">TypeScript · 38 lines</span><span style="margin-left:auto;display:flex;align-items:center;gap:4px"><span class="pillx">' + ic("check2") + 'Copied</span>' + B("copy", "Copy code") + B("edit", "Apply to file") + '</span></div>' +
               CODE + '<div style="border-top:1px solid var(--line);padding:6px 12px;display:flex;align-items:center;gap:8px" class="t3">' + ic("down") + 'Show 31 more lines</div></div>' +
               SAY("It rejects any host other than the app’s own. Want me to apply it?")), PANEL_DIFF()))

addt("x-chat-attach", "Attached files and images",
     "Files and images sit above the composer as chips and in the sent message as thumbnails. An upload shows progress.",
     APP(PLAIN(YOU("Here is the broken sign-in screen and the log.") +
               '<div style="align-self:flex-end;display:flex;gap:8px"><div style="width:132px;height:84px;border-radius:10px;background:var(--raise);box-shadow:inset 0 0 0 1px var(--line);display:grid;place-items:center;color:var(--t3)">' + ic("image", False) + '</div>' +
               '<div class="card" style="width:132px;height:84px;justify-content:center"><span class="mono">login-error.log</span><span class="t3" style="font-size:12px">412 lines · 18 kB</span></div></div>' +
               SAY("I can see the screen redirects to /home. The log shows the same request twice. Looking at the second one now.") + STEPS(STEP("eye", "Read login-error.log")),
          comp=COMP(top='<div class="chips"><span class="fchip">' + ic("image") + 'signin-2.png' + B("x", "Remove signin-2.png", st="width:16px;height:16px") + '</span><span class="fchip">' + ic("doc") + 'login-error.log' + B("x", "Remove login-error.log", st="width:16px;height:16px") + '</span><span class="fchip">' + SP + 'trace.zip · 62%' + B("x", "Cancel upload", st="width:16px;height:16px") + '</span></div>',
                    hint="Add a note, or send as it is", clipon=True), hdr=HDR_IDLE), PANEL_DIFF()))

addt("x-chat-tool", "Tool call expanded",
     "A step opens to show what went in and what came out. Long output is cut with a link to the full log.",
     APP(PLAIN(YOU(Q1) + STEPS(STEP("eye", "Read 4 files"), STEP("term", '<span class="t2">npm test</span>', '<span class="fail" style="font-weight:400">2 of 48 failed</span><a>Collapse</a>', st="color:var(--t1)")) +
               '<div class="card" style="margin-left:21px;gap:8px;background:var(--main);box-shadow:0 0 0 1px var(--line2)"><div class="bh" style="padding:0"><b style="font-size:12px">Input</b><span>bash · 38s</span></div><span class="mono t2" style="white-space:normal">npm test -- --reporter=dot</span>' +
               '<div class="bh" style="padding:6px 0 0"><b style="font-size:12px">Output</b><span>exit 1</span></div><div class="term" style="padding:0;line-height:1.6;white-space:pre-wrap"><span class="ok">✓</span> auth/redirect.test.ts (6)\n<span class="er">✗</span> e2e/login.spec.ts\n   <span class="er">Expected "/settings", received "/home"</span>\n<span class="p">… 24 more lines</span></div><div style="display:flex;gap:6px">' + G("Open full log", kind="ghost sm") + G("Copy", "copy", kind="ghost sm") + '</div></div>' +
               SAY("Two tests still expect the old page. Updating them now.")), PANEL_DIFF()))

# ---------- errors and limits ----------
addt("x-chat-error", "Error with retry",
     "Red says what stopped and keeps the partial work. Retry resumes; the other choice tries another model.",
     APP(PLAIN(YOU(Q1) + BASE_STEPS + SAY("The redirect ignores the <code>next</code> parameter, so") +
               XCARD('<span class="fail">' + ic("x") + 'The provider stopped</span><span class="t2">Claude Code exited with code 1 · <span class="mono">ECONNRESET</span></span><span style="margin-left:auto;display:flex;gap:6px">' + G("Details") + G("Use Sonnet 5.5") + BT("Retry") + '</span>', "background:var(--red-bg)") +
               '<span class="t3" style="font-size:12px">Your work so far is saved: 1 file edited, not lost.</span>', hdr=HDR(status='<span class="fail">' + ic("x") + 'Stopped</span>')), PANEL_DIFF()))

addt("x-chat-ratelimit", "Rate limited, with time to wait",
     "Amber because the person chooses: wait, or switch. The countdown is exact, and retry can be automatic.",
     APP(PLAIN(YOU(Q1) + BASE_STEPS +
               '<div class="ask" style="flex-direction:column;align-items:stretch;gap:10px"><div style="display:flex;align-items:center;gap:14px"><div style="display:flex;flex-direction:column;gap:3px"><span class="lab"><span class="dot amber"></span>Rate limited</span><span class="q">Claude Code is busy. Try again in <b style="font-weight:500">2m 14s</b>.</span><span class="why">Your message is kept. Nothing is lost.</span></div>'
               '<div class="acts" style="margin-left:auto;display:flex;gap:6px">' + G("Cancel") + BT("Use Sonnet 5.5") + '</div></div><span class="xbar"><i style="width:34%;background:var(--amber)"></i></span>'
               '<div style="display:flex;align-items:center;gap:8px;color:var(--t2);font-size:12.5px">' + tgl(True) + 'Retry automatically when the wait is over</div></div>', hdr=HDR(status='<span style="color:var(--amber)">Waiting · 2m 14s</span>')), PANEL_DIFF()))

addt("x-chat-context", "Context nearly full",
     "A meter appears in the composer from 80 percent. Past 90 a line offers Compact. It stays ink, since nothing has broken.",
     APP(PLAIN(YOU(Q1) + BASE_STEPS + SAY("Updated the redirect and the tests. All 48 pass.") +
               XCARD(ic("info") + '<span class="t2">Context is 92% full. Compact to keep going without losing the thread.</span><span style="margin-left:auto;display:flex;gap:6px">' + G("Not now") + G("Compact now") + '</span>'),
               comp=COMP(top='<div style="display:flex;align-items:center;gap:10px;color:var(--t3);font-size:11.5px"><span style="flex:1;height:3px;border-radius:2px;background:var(--raise);overflow:hidden"><i style="display:block;width:92%;height:100%;background:var(--t2)"></i></span>184k of 200k tokens</div>'), hdr=HDR_IDLE), PANEL_DIFF()))

addt("x-chat-compacting", "Compacting the thread",
     "Compact is a step with a spinner, a before and after size, and a composer that waits.",
     APP(PLAIN(YOU(Q1) + BASE_STEPS + STEPS(STEP("", SP + "Compacting · 184k to about 30k tokens")) +
               '<span class="t3" style="font-size:12px">Files, the plan and your messages are kept. Older tool output is summarised.</span>',
               comp=COMP(hint="Waiting for compact to finish", dis=True), hdr=HDR(status=SP + "Compacting")), PANEL_DIFF()))

addt("x-chat-model-switch", "Model switched mid-thread",
     "Switching shows a divider with the time. Earlier turns stay as they were, and the new model reads the thread.",
     APP(PLAIN(YOU(Q1) + BASE_STEPS + SAY("Updated the redirect. Two tests still expect the old page.") +
               DIV(ic("sparkle") + "Switched from Opus 5.5 to Sonnet 5.5 · 14:08") +
               '<span class="t3" style="font-size:12px;align-self:center;margin-top:-6px">Sonnet 5.5 has read the 41k tokens above.</span>' + YOU("Update those two tests.") +
               STEPS(STEP("edit", 'Edited <span class="t2">auth/redirect.test.ts</span>', num(2, 2))) +
               '<div class="say"><span class="t4" style="font-size:11.5px">Sonnet 5.5</span><br>Both tests now expect the page people came from.</div>',
               comp=COMP(model="Sonnet 5.5"), hdr=HDR_IDLE), PANEL_DIFF()))

# ---------- edit, branch, long ----------
addt("x-chat-edit", "Edit a message and branch",
     "Edit an earlier message and send it as a new branch. The old branch stays, and a switcher moves between them.",
     APP(PLAIN('<div style="align-self:flex-end;max-width:86%;width:86%;display:flex;flex-direction:column;gap:8px"><div class="field" style="height:auto;min-height:64px;align-items:flex-start;padding:10px 12px;color:var(--t1);box-shadow:0 0 0 2px var(--t1) inset;border-color:transparent">Find out why login sends people back to /home, and check the OAuth callback too.' + CARET + '</div>'
               '<div style="display:flex;gap:6px;justify-content:flex-end;align-items:center"><span class="t3" style="font-size:12px;margin-right:auto">The old answer stays on branch 1.</span>' + G("Cancel") + BT("Send as new branch") + '</div></div>' +
               '<div style="opacity:.45;display:flex;flex-direction:column;gap:12px;pointer-events:none">' + SAY("The redirect ignores the <code>next</code> parameter, so everyone lands on /home.") + STEPS(STEP("edit", 'Edited <span class="t2">auth/redirect.ts</span>', num(2, 1))) + '</div>' +
               '<div style="display:flex;align-items:center;gap:6px;color:var(--t3);font-size:12px">' + B("left", "Previous branch") + '2 of 2' + B("right", "Next branch") + '<span>· edited 14:06</span></div>',
               hdr=HDR_IDLE, comp=COMP(hint="Finish the edit above to continue", dis=True)), PANEL_DIFF()))

addt("x-chat-message-menu", "Message actions",
     "Hover a message for the few actions that matter. Restore puts files back to how they were at that turn.",
     APP(PLAIN(YOU(Q1) + BASE_STEPS + SAY("Updated the redirect and the tests. All 48 pass."), hdr=HDR_IDLE), PANEL_DIFF(),
         MENU([("Copy message", "copy"), ("Edit and branch", "edit", "E"), ("Retry", "refresh", "R"), ("Fork to a new thread", "fork"), "-", ("Restore files to this turn", "refresh"), ("Copy link to message", "link")], pos="left:260px;top:100px", w=250)
         + '<div style="position:absolute;left:600px;top:88px;display:flex;gap:2px;background:var(--main);border-radius:9px;padding:2px;box-shadow:0 0 0 1px var(--line2)">' + B("copy", "Copy message") + B("edit", "Edit message") + B("more", "More message actions", True) + '</div>'))

LONG_ROWS = "".join(YOU(q) + STEPS(STEP("eye", "Read %d files" % n), STEP("edit", "Edited <span class='t2'>%s</span>" % f, num(a, b))) for q, n, f, a, b in
                    [("Also check the signup redirect", 3, "auth/signup.ts", 4, 1), ("Add a test for relative paths", 2, "auth/redirect.test.ts", 9, 0), ("Why does the e2e shard flake?", 6, "e2e/login.spec.ts", 3, 3)])
addt("x-chat-long", "Very long thread, jump to latest",
     "Older messages load on demand. When you've scrolled up, a pill brings you back to the latest, and says how many are new.",
     APP(COL(HDR(status=SP + "Working · 12m") +
             '<div style="position:relative;flex:1;min-height:0;display:flex;flex-direction:column"><div class="tl"><div class="col" style="gap:16px"><div style="align-self:center">' + G("Load 126 earlier messages", "up", kind="ghost sm") + '</div>' + LONG_ROWS + SAY("Added the test. It fails first, then passes with the change.") + '</div></div>'
             '<div class="xtrack"><i style="top:34%;height:14%"></i></div><div style="position:absolute;left:50%;bottom:10px;transform:translateX(-50%)"><span class="btn" style="box-shadow:0 4px 14px rgba(0,0,0,.18)">' + ic("down") + 'Jump to latest · 3 new</span></div></div>' + COMP()), PANEL_DIFF()))

# ---------- composer states ----------
addt("x-chat-offline", "Offline composer, queued message",
     "Offline never loses a message. It is queued, shown as queued, and sent when the connection returns.",
     APP(PLAIN(YOU(Q1) + BASE_STEPS + SAY("Updated the redirect and the tests.") + YOU("Now do the same for signup.") +
               '<div class="card" style="flex-direction:row;align-items:center;gap:10px"><span class="t3" style="font-size:12px">Queued · sends when you’re online</span><span style="flex:1"></span>' + B("edit", "Edit queued message") + B("x", "Remove queued message") + '</div>',
               comp=COMP(top='<div class="banner" style="margin:-4px 0 0">' + ic("cloudoff") + '<span>Offline. You can keep writing; messages send later.</span></div>', hint="Write a message", dis=True),
               hdr=HDR(status=ic("cloudoff") + "Offline")), PANEL_DIFF()))

addt("x-chat-slash", "Slash command results",
     "Typing filters commands and project actions together. The match is marked, and the first result is ready for Enter.",
     APP(PLAIN(YOU(Q1) + BASE_STEPS, hdr=HDR_IDLE, comp=COMP(txt="/re" + CARET)), PANEL_DIFF(),
         MENU(["Commands", ("/review", "gate", "Review the changes", "on"), ("/resume", "play", "Pick up an earlier thread"), ("/rename", "edit", "Rename this thread"), "Project actions", ("Rerun tests", "play", "⌘⇧T")], pos="left:22px;bottom:62px", w=330).replace('class="mi on"', 'class="mi on"')))

addt("x-chat-slash-none", "Slash command with no match",
     "No match says so, and offers to send it as plain text.",
     APP(PLAIN(YOU(Q1) + BASE_STEPS, hdr=HDR_IDLE, comp=COMP(txt="/deploy" + CARET)), PANEL_DIFF(),
         '<div class="menu" style="left:22px;bottom:62px;width:330px"><div class="mh2">Commands</div><div class="mi" style="color:var(--t3);height:auto;padding:8px 9px;flex-direction:column;align-items:flex-start;gap:2px"><span>No command called /deploy</span><span class="t4" style="font-size:11.5px">Press Enter to send it as text.</span></div></div>'))

addt("x-chat-mention", "@-mention file picker",
     "Type @ to add a file, folder or thread. Recent and changed files come first; the match is marked.",
     APP(PLAIN(YOU(Q1) + BASE_STEPS, hdr=HDR_IDLE, comp=COMP(txt="Also check @redir" + CARET)), PANEL_DIFF(),
         '<div class="menu" style="left:22px;bottom:62px;width:360px"><div class="mh2">Files</div>'
         '<div class="mi on">' + ic("files") + '<span class="xhl" style="background:transparent">auth/<b style="font-weight:500">redir</b>ect.ts</span><span class="k">changed</span></div>'
         '<div class="mi">' + ic("files") + 'auth/<b style="font-weight:500">redir</b>ect.test.ts<span class="k">changed</span></div>'
         '<div class="mi">' + ic("files") + 'web/src/<b style="font-weight:500">redir</b>ect-notice.svelte</div><div class="mh2">Threads</div>'
         '<div class="mi">' + ic("chat") + 'Calendar feed token<span class="k">3h</span></div></div>'))

addt("x-chat-voice", "Voice dictation",
     "The composer becomes a level meter and live text. Done adds the text; Cancel throws it away. Nothing is sent until you send.",
     APP(PLAIN(YOU(Q1) + BASE_STEPS, hdr=HDR_IDLE,
               comp='<div class="ecomp"><div style="display:flex;align-items:center;gap:12px"><span class="xwave">' + "".join('<i style="height:%dpx"></i>' % h for h in [6, 12, 18, 9, 20, 14, 7, 16, 22, 11, 6, 15, 19, 8]) + '</span><span class="t3" style="font-size:12px">Listening · 0:07</span></div>'
                    '<span class="txt">Also make sure the signup page does the same thing, and add a test' + CARET + '</span><div class="r"><span class="t3" style="font-size:11.5px">Audio stays on this device</span><span style="margin-left:auto;display:flex;gap:6px">' + B("x", "Cancel dictation") + '<span class="send" role="button" aria-label="Finish dictation">' + ic("check2", False) + '</span></span></div></div>'), PANEL_DIFF()))

addt("x-chat-suggest", "Empty thread, ready to start",
     "A thread in a fresh worktree before the first message. It says where the agent will work and offers starting points from the project.",
     APP(COL(HDR(status="Draft", branch="fix/login-2") +
             '<div class="empty" style="gap:12px"><h4>What should we do in orbyn-engineering?</h4><p>Working in a new worktree from main. Nothing changes your checkout.</p>'
             '<div style="display:flex;gap:8px"><span class="sel">' + ic("branch") + 'fix/login-2 from main' + ic("down") + '</span><span class="sel">' + ic("folder") + 'New worktree' + ic("down") + '</span></div>'
             '<div class="sugg" style="margin-top:6px"><span>' + ic("bug") + 'Fix the flaky E2E shard</span><span>' + ic("pr") + 'Review the open pull request</span><span>' + ic("flask") + 'Add tests for auth/redirect</span><span>' + ic("brain") + 'What did we decide about sessions?</span></div></div>' + COMP())))

addt("x-chat-archived", "Archived thread, read-only",
     "An archived thread can be read and searched but not continued. Two ways back: unarchive it, or fork from the end.",
     APP(COL(HDR(status=ic("archive") + "Archived 3 Nov", acts=B("more", "Thread options")) + TL(YOU(Q1), BASE_STEPS, SAY("Updated the redirect and the tests. All 48 pass. PR #142 is merged.")) +
             '<div class="banner" style="margin:0 28px 20px;max-width:660px">' + ic("archive") + '<span>This thread is archived and read-only.</span><span style="margin-left:auto;display:flex;gap:6px">' + G("Fork to new thread", "fork") + BT("Unarchive") + '</span></div>'),
         PANEL_DIFF()))

# ---------- terminal ----------
def TERM_COL(drawer, hdr=None, comp=None, between=""):
    return COL((hdr or HDR_IDLE) + TL(YOU(Q1), BASE_STEPS) + (comp if comp is not None else COMP()) + drawer)


OUT_TEST = (PROMPT + ' npm test\n\n <span class="ok">✓</span> auth/redirect.test.ts (6)\n <span class="ok">✓</span> auth/session.test.ts (11)\n <span class="er">✗</span> e2e/login.spec.ts › returns to the page after sign-in\n   <span class="er">Expected "/settings", received "/home"</span>\n\n Tests  <span class="er">1 failed</span> | <span class="ok">47 passed</span> (48)\n' + PROMPT + ' ' + CUR)

addx("x-term-tabs", "Terminal: several tabs",
     "Each shell is a tab. A spinner means a process is running, red marks a tab whose last command failed, and + opens another.",
     APP(TERM_COL(DRAWER(TT("zsh", on=True) + TT("npm run dev", spin=True) + TT("build", extra=ic("check2")) + TT("tests", red=True) + B("plus", "New terminal"), '<div class="term">' + OUT_TEST + '</div>')), PANEL_DIFF()))

addx("x-term-running", "Terminal: a running process",
     "A dev server keeps running. Output streams, the tab spins, and Stop sends Ctrl-C. Clear leaves the process alone.",
     APP(TERM_COL(DRAWER(TT("zsh") + TT("npm run dev", on=True, spin=True) + B("plus", "New terminal"),
                         '<div class="term">' + PROMPT + ' npm run dev\n\n  VITE v6.0.3  ready in 412 ms\n\n  ➜  Local:   <span class="ok">http://localhost:5173/</span>\n  ➜  Network: use --host to expose\n<span class="p">14:02:11</span> [vite] page reload auth/redirect.ts\n<span class="p">14:02:19</span> [vite] hmr update /src/routes/login.svelte' + CARET + '</div>',
                         dock='<div class="dock">' + SP + 'Running · 14m 02s<span style="margin-left:auto;display:flex;gap:6px">' + G("Clear", kind="ghost sm") + G("Stop", "stop", kind="ghost sm") + '</span></div>')), PANEL_DIFF()))

addx("x-term-failed", "Terminal: a failed command",
     "Red is for the failure only. The exit code and time are on the bar, and the agent can read the output.",
     APP(TERM_COL(DRAWER(TT("zsh", on=True, red=True) + TT("npm run dev", spin=True) + B("plus", "New terminal"), '<div class="term">' + OUT_TEST.replace(PROMPT + ' ' + CUR, "").rstrip() + '</div>',
                         dock='<div class="dock" style="background:var(--red-bg);color:var(--t1)"><span class="fail">' + ic("x") + 'Exited with code 1</span><span class="t3">npm test · 38s</span><span style="margin-left:auto;display:flex;gap:6px">' + G("Send to the agent", "chat", kind="ghost sm") + G("Run again", "refresh", kind="ghost sm") + '</span></div>')), PANEL_DIFF()))

addx("x-term-search", "Terminal: search in output",
     "Search the scrollback. Matches are marked, the current one is outlined, and the count says where you are.",
     APP(TERM_COL(DRAWER(TT("zsh", on=True) + TT("npm run dev", spin=True) + B("plus", "New terminal"),
                         '<div style="display:flex;align-items:center;gap:6px;padding:6px 14px 0">' + SRCH("Expected", right="2 of 3", st="flex:1;height:28px") + B("up", "Previous match") + B("down", "Next match") + B("x", "Close search") + '</div>' +
                         '<div class="term"> <span class="ok">✓</span> auth/redirect.test.ts (6)\n <span class="er">✗</span> e2e/login.spec.ts › returns to the page after sign-in\n   <span class="er"><span class="xhl">Expected</span> "/settings", received "/home"</span>\n   <span class="er"><span class="xhl cur">Expected</span> 1 call, received 2</span>\n\n Tests  <span class="er">1 failed</span> | <span class="ok">47 passed</span> (48)</div>')), PANEL_DIFF()))

addx("x-term-split", "Terminal: split panes",
     "Two shells side by side in one tab. Each has its own title, and the focused one has an outline.",
     APP(TERM_COL(DRAWER(TT("zsh · dev + tests", on=True) + B("plus", "New terminal"),
                         '<div style="display:grid;grid-template-columns:1fr 1fr;flex:1;min-height:0"><div style="border-right:1px solid var(--line);min-width:0"><div style="padding:4px 14px 0;display:flex;align-items:center;gap:6px" class="t3">' + SP + '<span class="mono">npm run dev</span></div><div class="term"> VITE v6.0.3  ready\n ➜  <span class="ok">localhost:5173</span>\n<span class="p">14:02:19</span> hmr update\n<span class="p">14:02:41</span> hmr update' + CARET + '</div></div>'
                         '<div style="min-width:0;box-shadow:inset 0 0 0 1px var(--line2)"><div style="padding:4px 14px 0" class="t3"><span class="mono">zsh</span></div><div class="term">' + PROMPT + ' npm test\n <span class="ok">✓</span> redirect (6)\n <span class="ok">✓</span> session (11)\n <span class="er">✗</span> e2e login (1)\n' + PROMPT + ' ' + CUR + '</div></div></div>',
                         extra_head=B("layers", "Split pane") + B("down", "Collapse terminal") + B("x", "Close terminal"))), PANEL_DIFF()))

addx("x-term-menu", "Terminal: tab menu",
     "Right-click a tab to rename, split, clear or end it. Ending a running process is red.",
     APP(TERM_COL(DRAWER(TT("zsh", on=True) + TT("npm run dev", spin=True) + B("plus", "New terminal"), '<div class="term">' + OUT_TEST + '</div>')), PANEL_DIFF(),
         MENU([("Rename", "edit", "F2"), ("Split right", "layers"), ("Clear output", "trash", "⌘K"), ("Copy all output", "copy"), "-", ("Move to window", "app"), "-", ("End process", "stop", None, "red")], pos="left:110px;bottom:196px", w=230)))

addx("x-term-agent", "Terminal: started by the agent",
     "A tab the agent runs is read-only and labelled. You can watch it, take over, or stop it.",
     APP(TERM_COL(DRAWER(TT("zsh") + TT("npm test", spin=True, on=True, extra='<span class="pillx" style="margin-left:4px">Agent</span>') + B("plus", "New terminal"),
                         '<div class="term">' + PROMPT + ' npm test\n\n <span class="ok">✓</span> auth/redirect.test.ts (6)\n <span class="ok">✓</span> auth/session.test.ts (11)\n <span class="p">…</span> e2e/login.spec.ts' + CARET + '</div>',
                         dock='<div class="dock">' + ic("lock") + 'Started by the agent · read-only<span style="margin-left:auto;display:flex;gap:6px">' + G("Take over", kind="ghost sm") + G("Stop", "stop", kind="ghost sm") + '</span></div>')), PANEL_DIFF()))

addx("x-term-ended", "Terminal: process ended",
     "When a shell or process ends, the tab keeps its output and offers a restart. Nothing closes by itself.",
     APP(TERM_COL(DRAWER(TT("zsh", on=True) + TT("npm run dev", icon="stop") + B("plus", "New terminal"),
                         '<div class="term">' + PROMPT + ' exit\n\n<span class="p">[Process completed, exit code 0]</span>\n<span class="p">Press any key to restart this shell.</span></div>',
                         dock='<div class="dock">Ended · 14:21<span style="margin-left:auto;display:flex;gap:6px">' + G("Restart", "refresh", kind="ghost sm") + G("Close tab", kind="ghost sm") + '</span></div>')), PANEL_DIFF()))

addx("x-term-maximised", "Terminal: maximised",
     "The drawer can take the whole column for a long log. The thread and composer wait above it.",
     APP(COL(DRAWER(TT("zsh", on=True) + TT("npm run dev", spin=True) + B("plus", "New terminal"), '<div class="term" style="flex:1">' + OUT_TEST + '</div>', h=660, st="border-top:0", extra_head=B("down", "Restore terminal size") + B("x", "Close terminal"))), PANEL_DIFF()))

addx("x-term-closed", "Terminal: closed",
     "With the drawer closed, a slim bar keeps the count of running processes and opens it in one click.",
     APP(COL(HDR_IDLE + TL(YOU(Q1), BASE_STEPS, SAY("Updated the redirect and the tests. The dev server is still running.")) + COMP() +
             '<div class="dock" style="border-top:1px solid var(--line)">' + ic("term") + 'Terminal<span class="t4">·</span>' + SP + '1 process running<span style="margin-left:auto">' + B("up", "Open terminal") + '</span></div>'), PANEL_DIFF()))

# ---------- phone ----------
PCOMP = '<div class="ecomp" style="margin:0 12px 22px"><span class="phd">Reply</span></div>'
addp("x-phone-stream", "Phone: streaming and offline",
     "A reply streams with a Stop button. Offline keeps the message queued and says so.",
     '<div class="phonepair">' + PHONE('<div class="list" style="gap:12px">' + YOU("Find out why login sends people back to /home.") + STEPS(STEP("eye", "Read 4 files"), STEP("", SP + "Editing auth/redirect.ts")) +
                                      SAY("The redirect ignores the <code>next</code> parameter, so everyone lands on /home. I’m changing it" + CARET) + '</div>'
                                      '<div class="ecomp" style="margin:0 12px 22px"><span class="phd">Reply</span><div class="r"><span class="pick">Opus 5.5' + ic("down") + '</span><span class="send" role="button" aria-label="Stop">' + ic("stop", False) + '</span></div></div>',
                                      "Fix login redirect", "orbyn-engineering · working")
     + PHONE('<div class="list" style="gap:12px">' + YOU("Now do the same for signup.") + '<div class="card" style="flex-direction:row;align-items:center;gap:10px"><span class="t3" style="font-size:12px">Queued · sends when you’re online</span><span style="margin-left:auto">' + B("x", "Remove queued message") + '</span></div></div>'
             '<div class="banner" style="margin:0 12px 8px">' + ic("cloudoff") + '<span>Offline. Messages send later.</span></div><div class="ecomp" style="margin:0 12px 22px"><span class="phd">Write a message</span></div>',
             "Fix login redirect", "orbyn-engineering · offline") + '</div>')

def PTABS(on):
    return '<div style="display:flex;gap:6px;padding:0 16px 8px;overflow:hidden;-webkit-mask-image:linear-gradient(90deg,#000 86%,transparent);mask-image:linear-gradient(90deg,#000 86%,transparent)">' + "".join('<span class="pill%s">%s</span>' % (" on" if t == on else "", t) for t in ["Thread", "Diff", "Files", "Browser", "Activity", "Side chat"]) + '</div>'


def PRHEAD_P():
    return ('<div style="display:flex;align-items:center;gap:8px">' + ic("pr") + '<b style="font-weight:500">#142 Return to the page people came from</b></div><span class="t3" style="font-size:12px">fix/login to main · opened 4m ago</span>'
            '<div class="card" style="gap:2px"><div class="kv"><span>Checks</span><b>2 of 4 done</b></div><div class="kv"><span style="display:inline-flex;gap:6px;align-items:center">' + ic("check2") + 'lint</span><b class="t3">12s</b></div>'
            '<div class="kv"><span style="display:inline-flex;gap:6px;align-items:center">' + ic("check2") + 'unit</span><b class="t3">41s</b></div><div class="kv"><span style="display:inline-flex;gap:6px;align-items:center">' + SP + 'e2e (macOS)</span><b class="t3">running</b></div>'
            '<div class="kv"><span style="display:inline-flex;gap:6px;align-items:center">' + SP + 'e2e (Linux)</span><b class="t3">queued</b></div></div>'
            '<div style="display:flex;gap:6px">' + G("Open on GitHub") + '</div>')


addp("x-phone-panel", "Phone: Diff and checks",
     "On a phone the side panel becomes tabs under the title. Diff reads one file at a time. The tabs scroll sideways with a fade. There is no pull request tab: the pull request chip in the thread header opens a sheet with the checks (see thread-prs-phone).",
     '<div class="phonepair">' + PHONE(PTABS("Diff") + '<div class="list" style="gap:0">' + FILE("auth/redirect.ts", num(2, 1), on=True) + FILE("auth/redirect.test.ts", num(2, 2)) + HUNK(st="margin:8px 0") +
                                      '<div style="display:flex;gap:6px;padding:4px 0">' + G("Discard") + G("Open pull request", "pr") + '</div></div>', "Fix login redirect", "2 files changed")
     + PHONE(PTABS("Files") + '<div class="list" style="gap:0">' + FILE("auth/redirect.ts", num(2, 1), on=True) + FILE("auth/redirect.test.ts", num(2, 2)) + FILE("auth/session.ts", num(0, 0)) + '</div>', "Fix login redirect", "orbyn-engineering · 3 files") + '</div>')
