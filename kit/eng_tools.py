"""Builds out/eng_tools.json and out/eng_tools.html: how tool calls look inside a thread, in every state.

Language: extends the step trail (.steps / .step). One icon gutter, one text start, one chevron at the far right.
Detail blocks (.cb) share one edge, one radius and one fill, like .term and .hunk.
"""
import json
import re
from eng_more_lib import *
from eng_tools_css import TOOLCSS

CSS = EXTRA + TOOLCSS
CWD = "~/orbyn-engineering"
TABS5 = ["Diff", "Files", "Browser", "Activity", "Side chat"]
T = []


def add(id, title, desc, stage):
    T.append((id, title, desc, stage))


def plain(h):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]*>", "", h)).strip()


AMB = '<span class="am" style="color:var(--amber)">Needs you</span>'


def FAILDU(d):
    return '<span class="er">exit 1</span> · ' + d


# ---------------- rows ----------------
def ROW(icon, a="", b="", n="", du="", st="", chev=True, open_=False, foc=False, hov=False, fill=False):
    cls = "tcr" + ((" s-" + st) if st else "") + (" is-open" if open_ else "") + (" is-foc" if foc else "") + (" is-hov" if hov else "")
    glyph = {"run": SP, "fail": ic("x"), "warn": ic("lock"), "stop": ic("stop"), "wait": ic("clock")}.get(st) or ic(icon)
    lb = ""
    if a:
        lb += '<span class="tla">%s</span>' % a
    if b:
        lb += '<span class="tlb%s">%s</span>' % (" tlfill" if fill else "", b)
    if n:
        lb += '<span class="tln">%s</span>' % n
    lab = plain(a + " " + b + " " + n + " " + du).replace('"', "&quot;")
    if chev:
        attrs = ' role="button" tabindex="0" aria-expanded="%s"' % ("true" if open_ else "false")
        c = '<span class="chev">%s</span>' % ic("right")
    else:
        attrs = ""
        c = '<span class="chev"></span>'
    return '<div class="%s"%s aria-label="%s"><span class="tic">%s</span><span class="lb">%s</span><span class="du">%s</span>%s</div>' % (cls, attrs, lab, glyph, lb, du, c)


def NUMS(a, r):
    return '<span class="num">+%s <span class="r">−%s</span></span>' % (a, r)


def DOT(t):
    return '<span class="t4">· %s</span>' % t


def GROUP(head, kids=""):
    return '<div class="tg">%s%s</div>' % (head, ('<div class="tk">%s</div>' % kids) if kids else "")


def TRAIL(*a):
    return '<div class="steps tc">%s</div>' % "".join(a)


# ---------------- blocks ----------------
def CMD(cmd, copied=False, lead="$", nocopy=False, extra=""):
    ex = ('<span class="ex">%s</span>' % extra) if extra else ""
    if copied:
        cp = '<span class="ex">Copied</span>' + B("check2", "Copied")
    elif nocopy:
        cp = ""
    else:
        cp = B("copy", "Copy command")
    return '<div class="cm"><span class="pr">%s</span><span class="cx">%s</span>%s%s</div>' % (lead, cmd, ex, cp)


def OUT(text, cls=""):
    return '<div class="co%s">%s</div>' % ((" " + cls) if cls else "", text)


def MORE(label, right=""):
    return '<div class="mo" role="button" tabindex="0">%s%s<span class="sp"></span>%s</div>' % (ic("down"), label, right)


def BT(label, icon, on=False, compact=False, aria=None):
    t = "" if compact else '<span class="t">%s</span>' % label
    return '<span class="bt%s" role="button" aria-label="%s">%s%s</span>' % (" on" if on else "", aria or label, ic(icon), t)


def FOOT(meta, *acts):
    return '<div class="cf"><span class="tfm">%s</span>%s</div>' % (meta, "".join(acts))


def TERMBT(on=False, compact=False):
    return BT("Open in terminal", "term", on, compact)


def CB(*parts, cls=""):
    return '<div class="cb%s">%s</div>' % ((" " + cls) if cls else "", "".join(parts))


def SEP():
    return ' <span class="t4">·</span> '


def ST(exitcode, dur, cwd=CWD, red=False):
    code = ('<span class="er">exit %s</span>' % exitcode) if red else "exit %s" % exitcode
    return code + SEP() + dur + (SEP() + cwd if cwd else "")


# ---------------- sample output ----------------
OUT_FAIL = ('<span class="p">&gt; orbyn-engineering@0.4.1 test</span>\n<span class="p">&gt; vitest run --reporter=dot</span>\n\n'
            ' <span class="ok">✓</span> auth/redirect.test.ts (6)\n <span class="ok">✓</span> auth/session.test.ts (11)\n'
            ' <span class="er">✗</span> e2e/login.spec.ts › returns to the page after sign-in\n'
            '<span class="er">   AssertionError: expected "/home" to equal "/settings"\n    at e2e/login.spec.ts:31:24\n'
            '    at runTest (node_modules/vitest/dist/runner.js:412:9)</span>\n'
            ' <span class="ok">✓</span> e2e/signup.spec.ts (4)\n\n Tests  <span class="er">1 failed</span> | <span class="ok">47 passed</span> (48)\n  Time  3.91s')


def LINES(n, start=1):
    return "\n".join('<span class="p">%03d</span>  ✓ e2e/case-%02d.spec.ts <span class="p">%dms</span>' % (i, i, 40 + (i * 7) % 90) for i in range(start, start + n))


# ---------------- windows ----------------
def PNL(on="Diff", body=None):
    if body is None:
        body = PB(FILE("auth/redirect.ts", num(2, 1), on=True) + FILE("auth/redirect.test.ts", num(2, 2)) + HUNK())
    return PANEL(on, body, tabs=TABS5)


STATUS_DONE = ic("check") + "Done · 1m 16s"
STATUS_WAIT = '<span class="dot amber"></span>Needs you'


def WIN(trail, pre="", post="", panel=None, status=None, run=False, comp=None):
    if status is None:
        status = (SP + "Working · 42s") if run else STATUS_DONE
    if comp is None:
        comp = COMP(stop=True) if run else COMP()
    col = COL(HDR(status=status) + TL(pre + trail + post) + comp)
    return APP(col, panel if panel is not None else PNL())


Y1 = YOU("Run the tests and check the redirect still works.")

# ---------------- collapsed ----------------
C_CMDS = ROW("term", "Ran 3 commands", du="4.2s")
C_READ = ROW("eye", "Read 4 files", du="0.4s")
C_EDIT = ROW("edit", "Edited 2 files", n=DOT(num(12, 3)), du="0.1s")
C_SRCH = ROW("search", "Searched for “AGENTS.md”", n="· 18 results", du="0.3s")

add("tc-collapsed", "Collapsed groups",
    "Each group is one line: icon, plain summary, duration, and a chevron at the far right. Every row keeps the same icon column and the same text start, so a trail reads as one list. Row height never changes when collapsed.",
    WIN(TRAIL(GROUP(C_CMDS), GROUP(C_READ), GROUP(C_EDIT), GROUP(C_SRCH)), pre=Y1, post=SAY("The redirect ignored <code>next</code>. I changed it and the tests now expect the original page.")))

C_LIST = ROW("folder", "Listed", "auth/", "· 12 entries", "0.1s")
C_FETCH = ROW("globe", "Fetched", "cheatsheetseries.owasp.org", "· “Unvalidated redirects and forwards”", "1.1s")
C_MCP = ROW("plug", "orbyn-memory", "find", "· “login redirect”", "0.4s")
C_SUB = ROW("fork", "Subagent", "Explore", "<a>Open thread</a>", "41s")
C_PLAN = ROW("list", "Updated plan", n="· 2 of 5 done", du="0.0s")
C_IMG = ROW("image", "Viewed", "login-error.png", du="0.1s")
C_NEW = ROW("doc", "Created", "auth/next.ts", '<span class="num">+24</span>', "0.1s")
C_READ1 = ROW("eye", "Read", "auth/redirect.ts", "· lines 12–29", "0.1s")
C_EDIT1 = ROW("edit", "Edited", "auth/redirect.ts", NUMS(2, 1), "0.1s")

add("tc-rows", "Every kind of row, collapsed",
    "Commands, reads, edits, searches, listings, web fetches, MCP calls, subagents, plan updates and images share one row. Only the icon and the words change. Paths and commands are mono and cut with an ellipsis.",
    WIN(TRAIL(GROUP(C_CMDS), GROUP(C_READ1), GROUP(C_EDIT1), GROUP(C_NEW), GROUP(C_SRCH), GROUP(C_LIST), GROUP(C_FETCH), GROUP(C_MCP), GROUP(C_SUB), GROUP(C_PLAN), GROUP(C_IMG)), pre=Y1))

# ---------------- expanded group ----------------
K1 = ROW("term", b="git status --short", du="0.1s", fill=True)
K2 = ROW("term", b='rg -n "next" auth/redirect.ts auth/session.ts', du="0.2s", fill=True)
K3 = ROW("term", b="npm test -- --reporter=dot", du="3.9s", fill=True)
H3 = ROW("term", "Ran 3 commands", du="4.2s", open_=True)

add("tc-group-open", "Group expanded",
    "Child rows indent by one icon column and stay on a single line. The chevron stays at the far right and turns down. The next group moves down; nothing is covered.",
    WIN(TRAIL(GROUP(H3, K1 + K2 + K3), GROUP(C_READ), GROUP(C_EDIT), GROUP(C_SRCH)), pre=Y1))

# ---------------- command expanded ----------------
BLK_ST = CB(CMD("git status --short"), OUT(" M auth/redirect.ts\n M auth/redirect.test.ts\n?? auth/next.ts"), FOOT(ST(0, "0.1s"), TERMBT()))
add("tc-command-open", "Command expanded",
    "One block with shared edges. The command is on top and wraps, with a copy button. The output sits under a divider. A quiet footer holds exit code, duration and working directory, and Open in terminal.",
    WIN(TRAIL(GROUP(H3, ROW("term", b="git status --short", du="0.1s", open_=True, fill=True) + BLK_ST + K2 + K3), GROUP(C_READ)), pre=Y1))

CMD_UT = "python3 -m unittest discover -s tests -v"
ROW_UT = ROW("term", b=CMD_UT, du="18.6s", open_=True, fill=True)
BLK_CAP = CB(CMD(CMD_UT, copied=True), OUT(LINES(24), "cap"), MORE("Show all 214 lines", '<span class="t4">Fades after 12 lines</span>'), FOOT(ST(0, "18.6s"), TERMBT()))
add("tc-output-capped", "Output capped at 12 lines",
    "Long output stops at about 12 lines with a fade. Show all 214 lines opens the rest inside the same block. The copy button shows Copied for a moment.",
    WIN(TRAIL(GROUP(ROW("term", "Ran 1 command", du="18.6s", open_=True), ROW_UT + BLK_CAP)), pre=Y1))

BLK_ALL = CB(CMD(CMD_UT), OUT(LINES(40), "scr"), MORE("Show less", '<span class="t4">214 lines · scrolls here</span>'), FOOT(ST(0, "18.6s"), TERMBT()))
add("tc-output-all", "All output, scrolling inside the block",
    "After Show all, the output keeps a fixed height and scrolls inside the block. The thread does not jump, and the rows below stay where they are.",
    WIN(TRAIL(GROUP(ROW("term", "Ran 1 command", du="18.6s", open_=True), ROW_UT + BLK_ALL), GROUP(C_READ)), pre=Y1))

# ---------------- running ----------------
STREAM = OUT(LINES(7) + '\n<span class="p">008</span>  … e2e/case-08.spec.ts' + CARET, "tail")
BLK_RUN = CB(CMD(CMD_UT), STREAM, FOOT(SP + " Running · 14s" + SEP() + CWD, BT("Stop", "stop", aria="Stop command"), TERMBT(compact=True)))
add("tc-running", "Running, output streaming",
    "A spinner replaces the icon and the current command is brighter. Output streams into the block and stays pinned to its end. Stop sits in the footer. The header says Working and the composer shows Stop.",
    WIN(TRAIL(GROUP(ROW("term", "Running command", du="14s", st="run", open_=True), ROW("term", b=CMD_UT, du="14s", st="run", open_=True, fill=True) + BLK_RUN)), pre=Y1, run=True))

add("tc-running-group", "Running group, collapsed and open",
    "While a group runs, the collapsed row shows a spinner and the current item instead of a count. Open, it lists finished items, the running one and what is still queued. Queued rows have no chevron because there is nothing to show yet.",
    WIN(TRAIL(GROUP(ROW("term", "Running", "npm test -- --reporter=dot", "", "6s", st="run", fill=True)),
              GROUP(ROW("term", "Running 3 commands", du="6s", st="run", open_=True),
                    K1 + ROW("term", b="npm test -- --reporter=dot", du="6s", st="run", fill=True) + ROW("term", b="npm run lint", du="queued", st="wait", chev=False, fill=True)),
              GROUP(ROW("term", "Running", 'rg -n "next" auth/', "", "1s", st="run", fill=True))), pre=Y1, run=True))

# ---------------- failed ----------------
BLK_FAIL = CB(CMD("npm test -- --reporter=dot"), OUT(OUT_FAIL), FOOT(ST(1, "3.9s", red=True), TERMBT(compact=True), BT("Send to the agent", "chat")))
ROW_NT = ROW("term", b="npm test -- --reporter=dot", du=FAILDU("3.9s"), st="fail", open_=True, fill=True)
add("tc-failed", "Failed, with stderr in red",
    "Red appears only on what failed: the icon, the item and the exit code. The block keeps its one fill. Error lines are red in the output. Send to the agent adds the output to your next message.",
    WIN(TRAIL(GROUP(ROW("term", "Ran 3 commands", du="4.2s", open_=True), K1 + K2 + ROW_NT + BLK_FAIL)), pre=Y1))

add("tc-failed-collapsed", "Failed, collapsed",
    "A failed group stays collapsed but says why: the failing item in red and its exit code, in the place of the duration. Nothing else on the row changes colour.",
    WIN(TRAIL(GROUP(ROW("term", "Ran 3 commands", "npm test -- --reporter=dot", "", FAILDU("4.2s"), st="fail", fill=True)),
              GROUP(C_READ), GROUP(ROW("term", "Ran 2 commands", du="2.0s")), GROUP(C_EDIT)),
        pre=Y1, post=SAY("One end-to-end test still expects the old page. Updating it now.")))

OUT_TO = ('<span class="p">&gt; playwright test --project=chromium</span>\n\nRunning 12 tests using 4 workers\n  ✓  1 login.spec.ts:8 returns to the page (1.2s)\n  ✓  2 login.spec.ts:19 rejects other hosts (0.9s)\n'
          '  <span class="p">…</span>  3 oauth-callback.spec.ts:7 waiting for http://localhost:5173/callback\n<span class="er">Timed out after 120s. Sent SIGTERM.</span>')
PW = "npx playwright test --project=chromium"
add("tc-timeout", "Timed out",
    "A command that hits its time limit is a failure. The footer says it was stopped after 2 minutes and keeps the output so far.",
    WIN(TRAIL(GROUP(ROW("term", "Ran 1 command", du="2m 00s", open_=True),
                    ROW("term", b=PW, du='<span class="er">timed out</span> · 2m 00s', st="fail", open_=True, fill=True) +
                    CB(CMD(PW), OUT(OUT_TO), FOOT(ST(124, "2m 00s", red=True), TERMBT(compact=True), BT("Run again", "refresh"))))), pre=Y1))


# ---------------- needs you ----------------
def WARN(cmd, why, reach, tail="Supervised · waiting 1m"):
    return CB(CMD(cmd, nocopy=True),
              '<div class="wn"><span class="lab"><span class="dot amber"></span>Needs you · command</span><span>' + why + '</span>'
              '<div class="kv" style="height:auto;min-height:26px"><span>Reaches</span><b class="mono">' + reach + '</b></div>'
              '<div class="ac"><span class="ghost sm" role="button" aria-label="Always allow this command">Always allow</span><span class="sp"></span>'
              '<span class="ghost sm" role="button" aria-label="Deny">Deny</span><span class="btn sm" role="button" aria-label="Allow once">Allow once</span></div></div>',
              FOOT(tail + SEP() + CWD), cls="warn")


PUSH = "git push origin fix/login"
add("tc-denied", "Blocked by the access mode, needs you",
    "A command the current mode will not run on its own turns amber. It is the only amber in the trail. Allow once runs it now. Always allow sits apart. Deny tells the agent no.",
    WIN(TRAIL(GROUP(ROW("term", "Ran 1 command", du="0.2s")),
              GROUP(ROW("term", "Waiting for you", du=AMB, st="warn", open_=True, fill=True),
                    ROW("term", b=PUSH, du=AMB, st="warn", open_=True, fill=True) + WARN(PUSH, "Supervised mode asks before a command that reaches the network.", "github.com"))),
        pre=Y1, status=STATUS_WAIT, run=True))

add("tc-denied-resolved", "After the choice",
    "Each answer leaves a quiet trace. Denied reads as stopped, with the time. Allowed once ran. Always allowed adds a rule you can undo in Settings. The last row is the command running after you allowed it.",
    WIN(TRAIL(GROUP(ROW("term", "Denied", PUSH, "", "14:02", st="stop", fill=True)),
              GROUP(ROW("term", "Allowed once", PUSH, "", "2.4s", fill=True)),
              GROUP(ROW("term", "Always allowed", PUSH, "", "1.9s", fill=True)),
              GROUP(ROW("term", "Running", PUSH, "", "2s", st="run", fill=True))),
        pre=Y1, post='<div class="tchint"><span>Always-allow rules are in Settings, Chat. They apply to this engine in every project.</span></div>', run=True))

# ---------------- cancelled ----------------
OUT_CANC = LINES(5) + '\n<span class="p">006</span>  … e2e/case-06.spec.ts\n<span class="p">^C</span>'
add("tc-cancelled", "Cancelled",
    "Stopping keeps what the command printed. The row is muted with a stop icon, not red, because nothing failed. The footer says who stopped it.",
    WIN(TRAIL(GROUP(ROW("term", "Stopped", du="9s", st="stop", open_=True),
                    ROW("term", b=CMD_UT, du="9s", st="stop", open_=True, fill=True) +
                    CB(CMD(CMD_UT), OUT(OUT_CANC), FOOT("Stopped by you" + SEP() + "9s" + SEP() + CWD, TERMBT(compact=True), BT("Run again", "refresh")))),
              GROUP(C_READ)),
        pre=Y1, post=DIV(ic("stop") + "Stopped by you · 14:02")))

# ---------------- odd outputs ----------------
FIND = 'find . -type f -name "*.log" -exec cat {} +'
BLK_BIG = CB(CMD(FIND), OUT(LINES(5) + '\n<span class="p">…</span>\n<span class="p">918,402</span>  ✓ e2e/case-99.spec.ts <span class="p">61ms</span>', "tail"),
             '<div class="mo" role="button" tabindex="0" style="color:var(--t1)">' + ic("doc") + 'Output saved to a file<span class="sp"></span><span class="t2">Open</span></div>',
             FOOT(ST(0, "2.1s") + SEP() + "48 MB", TERMBT(compact=True)))
add("tc-output-file", "Output too large, saved to a file",
    "Output past 5 MB is not held in the thread. The block shows the first and last lines, says it was saved, and offers Open. The agent reads the file, not the thread.",
    WIN(TRAIL(GROUP(ROW("term", "Ran 1 command", du="2.1s", open_=True), ROW("term", b=FIND, du="2.1s", open_=True, fill=True) + BLK_BIG), GROUP(C_READ)), pre=Y1))

add("tc-binary", "Binary output",
    "Binary data is never printed as text. The block says what it is and how big, and offers a save.",
    WIN(TRAIL(GROUP(ROW("term", "Ran 1 command", du="0.1s", open_=True),
                    ROW("term", b="cat dist/logo.png", du="0.1s", open_=True, fill=True) +
                    CB(CMD("cat dist/logo.png"), OUT("Binary output · 18 kB · not shown", "mute"), FOOT(ST(0, "0.1s"), BT("Save as…", "download"), TERMBT(compact=True)))), GROUP(C_READ)), pre=Y1))

add("tc-empty", "Empty output",
    "A command that prints nothing says so in the block. It does not collapse to a bare command line, so the footer still has a place to sit.",
    WIN(TRAIL(GROUP(ROW("term", "Ran 1 command", du="0.1s", open_=True),
                    ROW("term", b="git diff --exit-code auth/", du="0.1s", open_=True, fill=True) +
                    CB(CMD("git diff --exit-code auth/"), OUT("No output", "mute"), FOOT(ST(0, "0.1s"), TERMBT()))), GROUP(C_READ)), pre=Y1))

# ---------------- long command ----------------
LONG = ('npx playwright test e2e/login.spec.ts e2e/signup.spec.ts e2e/oauth-callback.spec.ts --project=chromium --project=webkit '
        '--reporter=list,html --retries=2 --workers=4 --grep "redirect|next param|callback" --output=.orbyn/output/playwright')
add("tc-long-hover", "Very long command, collapsed",
    "A long command stays on one line and ends in an ellipsis. Hover or focus shows the full text in a small tip under the row. The tip is the only thing that overlays, and it leaves when the pointer does.",
    WIN(TRAIL(GROUP(ROW("term", "Ran 3 commands", du="1m 04s", open_=True),
                    K1 + K2 + '<div class="tg">' + ROW("term", b=LONG, du="1m 02s", hov=True, fill=True) + '<div class="tctip">' + LONG + '</div></div>')), pre=Y1))

OUT_LONG = '<span class="p">Running 12 tests using 4 workers</span>\n  ✓  1 login.spec.ts:8 returns to the page (1.2s)\n  ✓  2 login.spec.ts:19 rejects other hosts (0.9s)\n  ✓  3 signup.spec.ts:6 keeps the invite code (1.4s)\n\n  12 passed (1.0m)'
add("tc-long-open", "Very long command, expanded",
    "Expanded, the whole command wraps inside the block at any width. It never runs past the right edge, and the copy button stays put.",
    WIN(TRAIL(GROUP(ROW("term", "Ran 1 command", du="1m 02s", open_=True),
                    ROW("term", b=LONG, du="1m 02s", open_=True, fill=True) + CB(CMD(LONG), OUT(OUT_LONG, "tail"), FOOT(ST(0, "1m 02s"), TERMBT())))), pre=Y1))

WIDE = ('<span class="p">file</span>                                      <span class="p">size</span>      <span class="p">sha256</span>\n'
        'dist/assets/login-7c1b2e4f9a0d.js           48213     3f1c9a77d0b24e6a8b52c9d1e0f47a3b9c2d8e51f6a04b7c3d9e8f2a1b6c5d40\n'
        'dist/assets/vendor-91ae03bc77de.js          312908    a09bc4e2d71f3a5c8e6b0d92f1c47a3e5b8d6c0f2a91e4b7d3c5a8f0e6b2d19c')
add("tc-long-lines", "Very long lines in output",
    "Output wraps by default. Wide tables scroll sideways inside the block only, with a Wrap lines switch in the bar. The block, the row and the page never grow wider.",
    WIN(TRAIL(GROUP(ROW("term", "Ran 1 command", du="0.3s", open_=True),
                    ROW("term", b="shasum -a 256 dist/assets/*.js", du="0.3s", open_=True, fill=True) +
                    CB(CMD("shasum -a 256 dist/assets/*.js"), OUT(WIDE, "nowrap"),
                       '<div class="mo" role="button" tabindex="0">' + ic("text") + 'Wrap lines<span class="sp"></span><span class="t4">Scrolls sideways</span></div>', FOOT(ST(0, "0.3s"), TERMBT()))),
              GROUP(C_READ)), pre=Y1))


# ---------------- many groups ----------------
def MANY():
    labs = [("term", "Ran 2 commands", "0.6s"), ("eye", "Read 3 files", "0.3s"), ("search", "Searched for “redirect” · 9 results", "0.2s"), ("edit", "Edited 1 file", "0.1s"),
            ("term", "Ran 4 commands", "11.8s"), ("eye", "Read 2 files", "0.2s"), ("edit", "Edited 2 files", "0.2s"), ("term", "Ran 3 commands", "4.2s")]
    g = []
    for i, (icn, t, d) in enumerate(labs):
        if i == 4:
            g.append(GROUP(ROW(icn, t, du=d, open_=True),
                           ROW("term", b="npm run lint", du="2.9s", fill=True) + ROW("term", b="npm run typecheck", du="3.4s", fill=True) +
                           ROW("term", b="npm test -- --reporter=dot", du="4.8s", fill=True) + ROW("term", b="npm run build", du="0.7s", fill=True)))
        else:
            g.append(GROUP(ROW(icn, t, du=d)))
    return "".join(g)


MINI = ('<div class="tcmini"><span class="cnt">28 tool calls in 8 groups</span><span class="lk" role="button" tabindex="0" aria-label="Expand all groups">Expand all</span>'
        '<span class="sep"></span><span class="lk" role="button" tabindex="0" aria-label="Collapse all groups">Collapse all</span></div>')
add("tc-many", "Many groups, Expand all and Collapse all",
    "A long turn gets a line above its trail with the count and two links. Collapse all folds every group to one row; Expand all opens them all. One group can stay open by itself. Groups sit in a single column so a long turn is easy to scan.",
    WIN(MINI + TRAIL(MANY()), pre=Y1, post=SAY("All 48 tests pass now.")))

# ---------------- keyboard ----------------
add("tc-focus", "Keyboard focus on a row",
    "A row takes focus with Tab or the arrow keys and shows a 2px ring. Right opens, Left closes, C copies the command and T opens it in the terminal. The hint line appears while a row has focus.",
    WIN(TRAIL(GROUP(H3, K1 + ROW("term", b='rg -n "next" auth/redirect.ts auth/session.ts', du="0.2s", foc=True, fill=True) + K3), GROUP(C_READ), GROUP(C_EDIT)), pre=Y1,
        post='<div class="tchint"><span><kbd>↑</kbd><kbd>↓</kbd>Move</span><span><kbd>→</kbd>Open</span><span><kbd>←</kbd>Close</span><span><kbd>C</kbd>Copy command</span><span><kbd>T</kbd>Open in terminal</span></div>'))

# ---------------- open in terminal ----------------
OF = OUT_FAIL.split("\n")
BLK_TERM = CB(CMD("npm test -- --reporter=dot"), OUT("\n".join(OF[3:6]) + "\n<span class=\"p\">…</span>", "tail"), FOOT(ST(1, "3.9s", cwd="", red=True), TERMBT(on=True), BT("Send to the agent", "chat", compact=True)))
TERM_OUT = ('<div class="term">' + PROMPT + ' npm test -- --reporter=dot\n\n <span class="ok">✓</span> auth/redirect.test.ts (6)\n <span class="ok">✓</span> auth/session.test.ts (11)\n'
            ' <span class="er">✗</span> e2e/login.spec.ts › returns to the page after sign-in\n   <span class="er">Expected "/settings", received "/home"</span>\n\n Tests  <span class="er">1 failed</span> | <span class="ok">47 passed</span> (48)\n' + PROMPT + ' ' + CUR + '</div>')
add("tc-terminal", "Open in terminal",
    "Open in terminal starts a shell tab in the same folder and runs the command again there, so you can poke at it. The button stays pressed while the tab is open. The thread keeps its own record.",
    APP(COL(HDR(status=STATUS_DONE) + TL(TRAIL(GROUP(ROW("term", "Ran 1 command", du="3.9s", open_=True), ROW_NT + BLK_TERM))) +
            DRAWER(TT("zsh") + TT("npm test", on=True, extra='<span class="pillx" style="margin-left:4px">From thread</span>') + B("plus", "New terminal"), TERM_OUT,
                   dock='<div class="dock">' + ic("term") + 'Opened in ' + CWD + '<span style="margin-left:auto;display:flex;gap:6px">' + G("Run again", "refresh", kind="ghost sm") + '</span></div>', h=250)),
        PNL()))

# ---------------- other tools ----------------
SRC = ('<div class="src"><i>12</i><span class="k">export function</span> after(req) {\n<i>13</i>  const next = req.query.next\n<i>14</i>  <span class="k">if</span> (!next) <span class="k">return</span> <span class="s">"/"</span>\n'
       '<i>15</i>  <span class="k">const</span> url = <span class="k">new</span> URL(next, req.origin)\n<i>16</i>  <span class="k">if</span> (url.host !== req.host) <span class="k">return</span> <span class="s">"/"</span>\n<i>17</i>  <span class="k">return</span> url.pathname + url.search\n<i>18</i>}</div>')
add("tc-read", "Read file, with a line range",
    "A read shows the path, the range and a short preview with line numbers. Open file jumps to the same lines in Files.",
    WIN(TRAIL(GROUP(ROW("eye", "Read 4 files", du="0.4s", open_=True),
                    ROW("eye", "Read", "auth/redirect.ts", "· lines 12–18", "0.1s", open_=True, fill=True) +
                    CB(CMD("auth/redirect.ts", lead=ic("doc"), nocopy=True, extra="lines 12–18 of 118"), SRC, FOOT("7 of 118 lines" + SEP() + "0.1s", BT("Open file", "files"))) +
                    ROW("eye", "Read", "auth/session.ts", "· lines 1–60", "0.1s", fill=True) + ROW("eye", "Read", "auth/redirect.test.ts", du="0.1s", fill=True) + ROW("eye", "Read", "e2e/login.spec.ts", du="0.1s", fill=True)),
              GROUP(C_EDIT)), pre=Y1))

DIFFROWS = [("", 14, "", "export function after(req) {"), ("del", 15, "−", '  return "/home"'),
            ("add", 15, "+", "  const next = req.query.next"), ("add", 16, "+", '  return inside(next) ? next : "/"'), ("", 17, "", "}")]
add("tc-edit", "Edit file, with a mini diff",
    "An edit shows the changed hunk in the same block, using the diff colours of the Diff tab. Open in Diff selects this file there. The row carries +2 −1.",
    WIN(TRAIL(GROUP(ROW("edit", "Edited 2 files", n=DOT(num(4, 3)), du="0.2s", open_=True),
                    ROW("edit", "Edited", "auth/redirect.ts", NUMS(2, 1), "0.1s", open_=True, fill=True) +
                    CB(CMD("auth/redirect.ts", lead=ic("edit"), nocopy=True), HUNK(DIFFROWS, "@@ after(req) @@"), FOOT("+2 −1" + SEP() + "0.1s", BT("Open in Diff", "diff"))) +
                    ROW("edit", "Edited", "auth/redirect.test.ts", NUMS(2, 2), "0.1s", fill=True))), pre=Y1))

NEWSRC = ('<div class="src"><i>1</i><span class="k">export function</span> inside(next) {\n<i>2</i>  <span class="k">if</span> (!next) <span class="k">return</span> <span class="k">false</span>\n<i>3</i>  <span class="k">if</span> (!next.startsWith(<span class="s">"/"</span>)) <span class="k">return</span> <span class="k">false</span>\n'
          '<i>4</i>  <span class="k">return</span> !next.startsWith(<span class="s">"//"</span>)\n<i>5</i>}\n<i>6</i>\n<i>7</i><span class="k">export const</span> NEXT_PARAM = <span class="s">"next"</span></div>')
add("tc-create", "Create file",
    "A new file shows its first lines and the total. Long files stop with a fade and a Show all control, like command output.",
    WIN(TRAIL(GROUP(ROW("doc", "Created", "auth/next.ts", '<span class="num">+24</span>', "0.1s", open_=True, fill=True) +
                    CB(CMD("auth/next.ts", lead=ic("doc"), nocopy=True), '<div class="co cap" style="padding:0">' + NEWSRC + '</div>', MORE("Show all 24 lines"),
                       FOOT("New file · 24 lines" + SEP() + "0.1s", BT("Open file", "files"))))), pre=Y1))

RES = [("AGENTS.md:1", "# Orbyn Engineering library instructions"), ("CLAUDE.md:3", "@AGENTS.md"), ("docs/agents/roles.md:14", "Read AGENTS.md before you edit"),
       ("docs/agents/coordination.md:6", "Follow AGENTS.md and the harness"), ("skills/orbyn-setup/SKILL.md:21", "Inspect AGENTS.md in place"),
       ("skills/orbyn-workflow/SKILL.md:9", "Read the project’s AGENTS.md"), ("CONTRIBUTING.md:40", "Do not copy AGENTS.md into targets")]
RS = '<div class="rs">' + "".join('<div class="r1"><span>%s</span><span>%s</span></div>' % (p, e(t)) for p, t in RES) + "</div>"
add("tc-search", "Search, with a result list",
    "A search lists path, line and the matching text, one line each. The list stops at seven rows with Show all 18 results. The query is in the header and in the row.",
    WIN(TRAIL(GROUP(ROW("search", "Searched for “AGENTS.md”", n="· 18 results", du="0.3s", open_=True) +
                    CB(CMD("AGENTS.md", lead=ic("search"), nocopy=True, extra="in repo · 18 results"), RS, MORE("Show all 18 results"),
                       FOOT("rg -n AGENTS.md" + SEP() + "0.3s" + SEP() + CWD, TERMBT(compact=True))))), pre=Y1))

LS = [("folder", "auth/", "3 items"), ("doc", "redirect.ts", "1.4 kB"), ("doc", "redirect.test.ts", "2.2 kB"), ("doc", "session.ts", "3.9 kB"), ("doc", "session.test.ts", "5.1 kB"), ("doc", "next.ts", "0.7 kB")]
LSH = '<div class="rs">' + "".join('<div class="r1 one">%s<span>%s</span><span class="t3">%s</span></div>' % (ic(i), n, s) for i, n, s in LS) + "</div>"
add("tc-list", "List files",
    "A listing is a short tree of names and sizes. It reads like the Files tab, with the same icons.",
    WIN(TRAIL(GROUP(ROW("folder", "Listed", "auth/", "· 12 entries", "0.1s", open_=True) +
                    CB(CMD("auth/", lead=ic("folder"), nocopy=True), LSH, MORE("Show all 12 entries"), FOOT("12 entries" + SEP() + "0.1s", BT("Open in Files", "files"))))), pre=Y1))

URL = "https://cheatsheetseries.owasp.org/cheatsheets/Unvalidated_Redirects_and_Forwards_Cheat_Sheet.html"
add("tc-fetch", "Web fetch, with the page title",
    "A fetch leads with the page title, then the address, status and size. Only a short excerpt is kept in the thread. Open in Browser shows the page in the Browser tab.",
    WIN(TRAIL(GROUP(ROW("globe", "Fetched", "cheatsheetseries.owasp.org", "· “Unvalidated redirects and forwards”", "1.1s", open_=True) +
                    CB('<div class="cm"><span class="pr">' + ic("globe") + '</span><span class="cx sans"><b style="font-weight:500">Unvalidated redirects and forwards cheat sheet</b></span></div>',
                       '<div class="kvs"><b>URL</b><span>' + URL + '</span><b>Status</b><span>200 OK</span><b>Size</b><span>48 kB · text/html</span></div>',
                       '<div class="co" style="font-family:var(--sans);font-size:12.5px;color:var(--t2)">Redirects and forwards are common. If the destination comes from user input, check it against an allowlist, or refuse anything that points off-site…</div>',
                       FOOT("GET" + SEP() + "1.1s", BT("Open in Browser", "globe"), BT("Copy link", "link"))))), pre=Y1))

add("tc-mcp", "MCP tool, with server and arguments",
    "An MCP call names the server first, then the tool. Arguments are key–value pairs, not JSON. The result shows a count and the first entries. Raw result opens the full response.",
    WIN(TRAIL(GROUP(ROW("plug", "orbyn-memory", "find", "· “login redirect”", "0.4s", open_=True) +
                    CB('<div class="cm"><span class="pr">' + ic("plug") + '</span><span class="cx"><span class="t3">orbyn-memory</span> · find</span></div>',
                       '<div class="kvs"><b>query</b><span>login redirect</span><b>scope</b><span>project</span><b>limit</b><span>5</span></div>',
                       '<div class="co" style="font-family:var(--sans);font-size:12.5px"><span class="t4" style="font-size:11.5px">2 entries</span>\n<span class="ok">Redirects must stay on the app’s own host</span>\n<span>Use <code class="code">next</code> only when it starts with one slash</span></div>',
                       FOOT("Read-only tool" + SEP() + "0.4s", BT("Raw result", "doc"))))), pre=Y1))

add("tc-subagent", "Subagent, with a link to its thread",
    "A subagent is one row with its name and an Open thread link. Opened, the block shows its task, result and how much it used. Its own tool calls live in its thread, not here.",
    WIN(TRAIL(GROUP(ROW("fork", "Subagent", "Explore", "<a>Open thread</a>", "41s", open_=True) +
                    CB('<div class="cm"><span class="pr">' + ic("fork") + '</span><span class="cx sans"><b style="font-weight:500">Explore</b> <span class="t3">· Haiku 4.5 · done</span></span></div>',
                       '<div class="kvs"><b>Task</b><span>Find every place that reads the next parameter</span><b>Result</b><span>4 files, 2 need changes</span><b>Used</b><span>9 tool calls · 41s</span></div>',
                       FOOT("Finished 14:01", BT("Open thread", "right")))),
              GROUP(ROW("fork", "Subagent", "Test runner", "<a>Open thread</a>", "6s", st="run"))), pre=Y1, run=True))

TODO = ('<div class="td"><div class="t1r tdone"><span class="bx">' + ic("check2") + '</span>Read the auth code</div><div class="t1r tdone"><span class="bx">' + ic("check2") + '</span>Change the redirect to use next</div>'
        '<div class="t1r tnow"><span class="bx">' + SP + '</span>Update the two tests</div><div class="t1r"><span class="bx"></span>Run the full suite</div><div class="t1r"><span class="bx"></span>Open a pull request</div></div>')
add("tc-plan", "Plan or to-do update",
    "A plan update lists the steps. Finished steps are muted, the current one is bright with a spinner, and the rest wait.",
    WIN(TRAIL(GROUP(ROW("list", "Updated plan", n="· 2 of 5 done", du="0.0s", open_=True) +
                    CB(CMD("Plan", lead=ic("list"), nocopy=True), TODO, FOOT("5 steps" + SEP() + "updated 14:01")))), pre=Y1, run=True))

add("tc-image", "Image viewed",
    "When the agent looks at an image, the row names the file and the block shows a small preview with its size. Open image shows it at full size.",
    WIN(TRAIL(GROUP(ROW("image", "Viewed", "login-error.png", du="0.1s", open_=True) +
                    CB('<div class="cm"><span class="pr">' + ic("image") + '</span><span class="cx">e2e/screens/login-error.png</span></div>',
                       '<div class="imgrow"><div class="thumb2">' + ic("image", False) + '</div><div class="mt"><span>Sign-in page, error banner</span><span class="t3">1280 × 720 · PNG · 84 kB</span></div></div>',
                       FOOT("Viewed" + SEP() + "0.1s", BT("Open image", "image"))))), pre=Y1))


# ---------------- side chat ----------------
def SIDECHAT(inner, run=False):
    send = '<span class="send" role="button" aria-label="%s">%s</span>' % (("Stop", ic("stop", False)) if run else ("Send message", ic("up", False)))
    comp = '<div class="ecomp" style="margin:0 12px 12px"><span class="phd">Ask on the side</span><div class="r">' + B("clip", "Attach files", sm=False) + '<span class="pick">Opus 5.5' + ic("down") + '</span>' + send + '</div></div>'
    body = '<div class="tl" style="padding:12px 14px"><div class="col" style="gap:12px">' + inner + '</div></div>' + comp
    return PANEL("Side chat", body, tabs=TABS5)


RG = 'rg -n "inside(" auth/ e2e/'
SC_BLK = CB(CMD(RG), OUT('auth/redirect.ts:16:  return inside(next) ? next : "/"\nauth/next.ts:1:export function inside(next) {\ne2e/login.spec.ts:24:  expect(inside(page.url()))', "tail"),
            FOOT(ST(0, "0.2s", cwd=""), TERMBT(compact=True)))
SC_TRAIL = TRAIL(GROUP(ROW("search", "Searched for “inside(”", n="· 3", du="0.2s")),
                 GROUP(ROW("term", "Ran 1 command", du="0.2s", open_=True), ROW("term", b=RG, du="0.2s", open_=True, fill=True) + SC_BLK))
add("tc-side-chat", "Side chat",
    "The side chat uses the same rows and blocks at panel width. The block is narrower, the command wraps, and the footer drops the folder and shows an icon for Open in terminal. Nothing else changes.",
    APP(COL(HDR(status=STATUS_DONE) + TL(Y1, TRAIL(GROUP(C_CMDS), GROUP(C_EDIT))) + COMP()), SIDECHAT(YOU("Where is inside() used?") + SC_TRAIL + SAY("In three places: the redirect, the new helper and one test."))))

SC_WARN = CB(CMD(PUSH, nocopy=True),
             '<div class="wn"><span class="lab"><span class="dot amber"></span>Needs you · command</span><span>Supervised mode asks before a command that reaches the network.</span>'
             '<div class="ac"><span class="ghost sm" role="button" aria-label="Always allow this command">Always allow</span><span class="sp"></span><span class="ghost sm" role="button" aria-label="Deny">Deny</span><span class="btn sm" role="button" aria-label="Allow once">Allow once</span></div></div>',
             FOOT("Waiting 1m"), cls="warn")
add("tc-side-needs-you", "Side chat, needs you",
    "A command that needs approval in the side chat uses the same amber block. The side chat answers itself; the main turn is not affected.",
    APP(COL(HDR(status=STATUS_DONE) + TL(Y1, TRAIL(GROUP(C_CMDS), GROUP(C_EDIT))) + COMP()),
        SIDECHAT(YOU("Push this branch.") + TRAIL(GROUP(ROW("term", "Waiting for you", du=AMB, st="warn", open_=True), ROW("term", b=PUSH, du=AMB, st="warn", open_=True, fill=True) + SC_WARN)), run=True)))


# ---------------- phone ----------------
def PH_LIST(inner, comp=True):
    c = '<div class="ecomp" style="margin:0 12px 22px"><span class="phd">Reply</span></div>' if comp else ""
    return '<div class="list" style="gap:12px;overflow:hidden">' + inner + "</div>" + c


PH_Y = YOU("Run the tests and check the redirect.")
PH_TRAIL = TRAIL(GROUP(ROW("term", "Ran 3 commands", du="4.2s")), GROUP(ROW("eye", "Read 4 files", du="0.4s")), GROUP(ROW("edit", "Edited 2 files", n=DOT(num(12, 3)), du="0.1s")),
                 GROUP(ROW("search", "Searched for “AGENTS.md”", n="· 18", du="0.3s")))
PHSUB = "orbyn-engineering · done"
add("tc-phone-list", "Phone: groups and rows",
    "On a phone the trail is full width and each row is 44 px high for a thumb. Groups open in place with the same indent. Commands do not expand inline; they open a sheet.",
    '<div class="phonepair">' + PHONE(PH_LIST(PH_Y + PH_TRAIL + SAY("The tests pass now.")), "Fix login redirect", PHSUB)
    + PHONE(PH_LIST(PH_Y + TRAIL(GROUP(H3, K1 + K2 + K3), GROUP(ROW("eye", "Read 4 files", du="0.4s")), GROUP(ROW("edit", "Edited 2 files", n=DOT(num(12, 3)), du="0.1s")))), "Fix login redirect", PHSUB) + "</div>")

SHEET = ('<div class="pscrim"></div><div class="psheet"><span class="grab"></span><div class="sh1"><b>npm test</b><span class="t4">Failed</span><span style="margin-left:auto">' + B("x", "Close sheet") + '</span></div>' +
         CB(CMD("npm test -- --reporter=dot"), OUT(OUT_FAIL.replace("\n    at runTest (node_modules/vitest/dist/runner.js:412:9)", ""), "scr"), FOOT(ST(1, "3.9s", cwd="", red=True), TERMBT(compact=True))) +
         '<div class="pbar"><span class="ghost" role="button" aria-label="Copy output">' + ic("copy") + 'Copy output</span>'
         '<span class="ghost" role="button" aria-label="Send to the agent">' + ic("chat") + 'Send to the agent</span></div></div>')
add("tc-phone-sheet", "Phone: output in a sheet",
    "Tapping a command opens a sheet from the bottom with the same block: command, output, footer. Output scrolls inside the sheet. The thread behind it does not move. Swipe down or tap Close to return.",
    '<div class="phonepair">' + PHONE(PH_LIST(PH_Y + TRAIL(GROUP(ROW("term", "Ran 3 commands", du="4.2s", open_=True),
                                                                K1 + K2 + ROW("term", b="npm test -- --reporter=dot", du=FAILDU("3.9s"), st="fail", hov=True, fill=True)))), "Fix login redirect", PHSUB)
    + PHONE(PH_LIST(PH_Y + TRAIL(GROUP(ROW("term", "Ran 3 commands", "npm test -- --reporter=dot", "", FAILDU("4.2s"), st="fail", fill=True)))) + SHEET, "Fix login redirect", PHSUB) + "</div>")

PH_WARN = ('<div class="pscrim"></div><div class="psheet"><span class="grab"></span><div class="sh1"><span class="dot amber"></span><b>Needs you</b><span class="t4">Supervised</span></div>' +
           CB(CMD(PUSH, nocopy=True), '<div class="wn"><span>Supervised mode asks before a command that reaches the network.</span><div class="kv" style="height:auto;min-height:26px"><span>Reaches</span><b class="mono">github.com</b></div></div>', cls="warn") +
           '<div class="pbar"><span class="ghost" role="button" aria-label="Deny">Deny</span><span class="btn" role="button" aria-label="Allow once">Allow once</span></div>'
           '<div class="pbar"><span class="ghost" role="button" aria-label="Always allow this command">Always allow this command</span></div></div>')
PH_PUSH = PH_LIST(YOU("Push this branch.") + TRAIL(GROUP(ROW("term", "Waiting for you", du=AMB, st="warn"))), comp=True)
add("tc-phone-needs-you", "Phone: needs you",
    "A command that needs approval shows an amber row in the thread and a sheet with large Allow once and Deny buttons. Always allow is a separate, quieter button below them, so it is never hit by accident.",
    '<div class="phonepair">' + PHONE(PH_PUSH, "Fix login redirect", "orbyn-engineering · needs you") + PHONE(PH_PUSH + PH_WARN, "Fix login redirect", "orbyn-engineering · needs you") + "</div>")

# ---------------- build ----------------
groups = [("Tool calls, every state", T)]
ids = [s[0] for _, ss in groups for s in ss]
assert len(ids) == len(set(ids)), "duplicate ids"
assert not (set(ids) & EXISTING_IDS), set(ids) & EXISTING_IDS
assert all(i.startswith("tc-") for i in ids)
for _, ss in groups:
    for s in ss:
        assert len(s[3]) > 200, s[0]

body = "".join('<p class="group-h">%s</p>' % g + "".join(section(*s) for s in ss) for g, ss in groups)
toc = "".join('<a href="#%s">%s</a>' % (s[0], s[1]) for g, ss in groups for s in ss)
count = len(ids)
json.dump({"body": body, "toc": toc, "count": count, "css": CSS}, open(ROOT + "/out/eng_tools.json", "w"))
open(ROOT + "/out/eng_tools.html", "w", encoding="utf-8").write("<!doctype html><meta charset=\"utf-8\">" + page("Engineering tool calls", "How the thread shows commands, reads, edits, searches and other tools: every state.", groups,
                                                                                                         "Preview only. Sample data.", extra_css=CSS))
print("ok", count)
for s in T:
    print(s[0], "|", s[1])
