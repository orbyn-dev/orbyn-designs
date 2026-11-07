"""Engineer Designs: tool-call rows and blocks and the thread details card (Orbyn Engineering 2, 2026-11-08).
1. Wrap lines bar shows only when a line is wider than the block (tc-long-lines).
2. Details card: Scripts row expands to a list with Run buttons (thread-details-scripts).
3. Several local servers: 'N servers' with addresses underneath (thread-details-servers).
4. Pull requests error row names the forge: '<Forge> didn't answer'.
5. The card holds only its nine rows; Rename / Copy folder path / Archive / Delete thread live in the thread header menu (thread-header-menu).
6. Automations error state and a 'Manage scheduled tasks' link row.
7. Tool-call block footer: 'Raw result' on every kind that has one (not plan updates); 'Open in terminal' is Planned and hidden except in tc-terminal.
8. Rows menu keeps 'Reset to default' at the bottom.
9. Expand all / Collapse all sit at the end of the group list and show from 4 groups.
10. Groups of searches, MCP calls and fetches read as one row with a count (tc-group-counts).
11. Planned marks for frames and footer buttons that need data or features that do not exist yet; first-beta thread states noted.
Runs after fix_term, on the final HTML. Idempotent: every step checks for its own marker first."""
import re

from fix_dialogs import _ic, _p_append, _sec, _after
from fix_gaps import _clone, _match_end
from fix_term import PLANNED, PLANNED_H2, QL, _h2_append, _swap, _toc

BT_PLANNED = '<span class="st planned" style="vertical-align:middle;margin-left:4px;font-size:10.5px"><i class="sd"></i>Planned</span>'
NEEDS_NOTE = "Needs data or a feature that doesn’t exist yet, so it is not in the first beta."
PLANNED_NOTE = "Planned: " + NEEDS_NOTE
RAW_BT = ('<span class="bt" role="button" aria-label="Raw result"><svg class="ic sm" aria-hidden="true"><use href="#i-doc"/></svg>'
          '<span class="t">Raw result</span></span>')
RAW_FRAMES = ("tc-command-open", "tc-output-capped", "tc-output-all", "tc-failed", "tc-timeout", "tc-cancelled", "tc-output-file", "tc-binary",
              "tc-empty", "tc-long-open", "tc-long-lines", "tc-terminal", "tc-read", "tc-edit", "tc-create", "tc-search", "tc-list", "tc-fetch",
              "tc-subagent", "tc-image", "tc-side-chat", "tc-phone-sheet", "x-chat-tool")
PLANNED_FRAMES = ("tc-denied", "tc-denied-resolved", "tc-side-needs-you", "tc-phone-needs-you", "tc-timeout", "tc-output-file", "tc-binary", "tc-fetch", "tc-image",
                  "x-chat-code", "x-chat-context", "x-chat-model-switch", "x-chat-edit", "x-chat-long", "x-chat-offline", "x-chat-slash-none", "x-chat-voice")
BETA_FRAMES = ("x-chat-interrupted", "x-chat-ratelimit", "x-chat-compacting", "x-chat-archived")
OPEN_TERM_RE = re.compile(r'<span class="bt( on)?" role="button" aria-label="Open in terminal"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg>(<span class="t">Open in terminal</span>)?</span>')


def _menu_reset(s):
    if "Reset to default" in s:
        return s
    k = s.index('role="menu" aria-label="Rows"')
    d0 = s.rindex("<div", 0, k)
    d1 = _match_end(s, d0)
    reset = ('<div style="height:1px;background:var(--line);margin:6px 4px"></div>'
             '<div class="nav" role="menuitem" style="height:32px;justify-content:space-between;color:var(--t2)">Reset to default<span class="t3" style="font-size:11.5px">8 of 9</span></div>')
    return s[:d1 - len("</div>")] + reset + s[d1 - len("</div>"):]


def fix(e):
    # ---------- the automation / script rows in the details card are rows, not columns (the generic .tk rule made them stack) ----------
    if ".dauto .tk{text-align:left;display:flex;flex-direction:row;" not in e:
        e = e.replace(".dauto .tk{text-align:left;display:flex;", ".dauto .tk{text-align:left;display:flex;flex-direction:row;", 1)
    # ---------- 1. Wrap lines bar ----------
    e = _p_append(e, "tc-long-lines",
                  "The Wrap lines bar shows only when a line is wider than the block, because it would scroll sideways; output that fits has no bar. It is not tied to a character count.")

    # ---------- 4. forge name in the details card error ----------
    e = _swap(e, "thread-details-error", lambda s: s.replace("GitHub unreachable", "GitHub didn’t answer"))
    e = e.replace('<a href="#thread-details-error">Thread details card, GitHub unreachable</a>', '<a href="#thread-details-error">Thread details card, GitHub didn’t answer</a>')
    e = _p_append(e, "thread-details-error",
                  "The row names the forge from the pull request address, like the chip popover: GitHub, GitLab, Azure DevOps or Forgejo; when the host can’t be told it says “The host didn’t answer.”")

    # ---------- 6. automations: link row + error state ----------
    link = ('<div class="tk" style="justify-content:flex-start;background:transparent"><span role="button" tabindex="0" aria-label="Manage scheduled tasks" '
            + QL + '>Manage scheduled tasks</span></div>')

    def add_link(s):
        if "Manage scheduled tasks" in s:
            return s
        k = s.index('<div class="dauto">')
        end = _match_end(s, k)
        return s[:end - len("</div>")] + link + s[end - len("</div>"):]
    e = _swap(e, "thread-details-automations", add_link)
    e = _p_append(e, "thread-details-automations", "The list ends with a quiet Manage scheduled tasks link that opens Settings › Scheduled tasks; the gear button on the old card is gone.")

    if 'id="thread-details-automations-error"' not in e:
        s = _clone(e, "thread-details-automations", "thread-details-automations-error", "Thread details card, Automations couldn’t load",
                   "If the thread’s scheduled tasks can’t be loaded the row says so and offers Retry. The rest of the card is unaffected. Manage scheduled tasks stays available.")
        k = s.index('<div class="drow" role="button" tabindex="0" aria-label="Automations">')
        k1 = s.index('<div class="dauto">', k)
        d_end = _match_end(s, k1)
        row_end = s.index("</div>", k)
        row = s[k:k1]
        row = re.sub(r'<span class="dv">.*?</small></span>', '<span class="dv"><span class="row1"><span class="t3">Couldn’t load automations.</span></span></span><span class="ghost sm" role="button" style="margin-left:8px">Retry</span>', row, count=1, flags=re.S)
        row = re.sub(r'<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></div>$', "</div>", row)
        s = s[:k] + row + link.replace('<div class="tk"', '<div class="dauto"><div class="tk"', 1) + "</div>" + s[d_end:]
        e = _after(e, "thread-details-automations", s)
        e = _toc(e, "thread-details-automations", "thread-details-automations-error", "Thread details card, Automations couldn’t load")

    # ---------- 2. Scripts row open ----------
    if 'id="thread-details-scripts"' not in e:
        s = _clone(e, "thread-details-automations", "thread-details-scripts", "Thread details card, Scripts open",
                   "Enter or a click on the Scripts row expands it to the project’s scripts, each with a Run button, so running from the card still works. Run starts the script in a terminal tab. The card is shown with three rows turned on so the open list has room.")
        k = s.index('<div class="drow" role="button" tabindex="0" aria-label="Automations">')
        k1 = s.index('<div class="dauto">', k)
        d_end = _match_end(s, k1)
        row = ('<div class="drow" role="button" tabindex="0" aria-label="Scripts" aria-expanded="true">' + _ic("term") + '<span class="dl">Scripts</span><span class="dv"><span class="row1"><span class="t2">4 scripts</span></span>'
               '<small>dev · typecheck · lint · build</small></span>' + _ic("down") + '</div>')

        def tk(name, cmd):
            return ('<div class="tk"><span style="display:flex;flex-direction:column;align-items:flex-start;min-width:0;flex:1"><b>%s</b><small style="font-family:var(--mono);font-size:11px">%s</small></span>'
                    '<span class="end"><span class="icb" role="button" aria-label="Run %s">%s</span></span></div>' % (name, cmd, name, _ic("play")))
        lst = '<div class="dauto">' + tk("dev", "vite --port 5173") + tk("typecheck", "tsc --noEmit") + tk("lint", "eslint .") + tk("build", "vite build") + "</div>"
        s = s[:k] + row + lst + s[d_end:]
        e = _after(e, "thread-details-automations-error", s)
        e = _toc(e, "thread-details-automations-error", "thread-details-scripts", "Thread details card, Scripts open")

    # ---------- 3. several local servers ----------
    if 'id="thread-details-servers"' not in e:
        s = _clone(e, "thread-details", "thread-details-servers", "Thread details card, several local servers",
                   "With more than one server running the Local servers row reads “N servers” with the addresses underneath; clicking an address opens it in the Browser panel. With one server the row shows its address, as in the default card.")
        k = s.index('aria-label="Local servers"')
        k0 = s.index('<span class="dv">', k)
        k1 = re.compile(r'<span class="dv">.*?</span></span></span>', re.S).match(s, k0).end()
        new = ('<span class="dv"><span class="row1"><span class="t2">2 servers</span></span>'
               '<small style="font-family:var(--mono);font-size:11px;text-decoration:underline;text-underline-offset:2px;color:var(--t2)">localhost:5173</small>'
               '<small style="font-family:var(--mono);font-size:11px;text-decoration:underline;text-underline-offset:2px;color:var(--t2)">localhost:6006</small></span>')
        s = s[:k0] + new + s[k1:]
        e = _after(e, "thread-details-scripts", s)
        e = _toc(e, "thread-details-scripts", "thread-details-servers", "Thread details card, several local servers")

    # ---------- 8. Reset item in the Rows menu ----------
    for sid in ("thread-details-menu", "s-x-general-rows"):
        e = _swap(e, sid, _menu_reset)
    e = _p_append(e, "thread-details-menu", "Reset to default sits at the bottom of the menu: it turns the rows back to the default eight of nine.")
    e = _p_append(e, "s-x-general-rows", "Reset to default sits at the bottom of the menu and restores eight of nine rows on.")

    # ---------- 5. thread header menu ----------
    if 'id="thread-header-menu"' not in e:
        s = _clone(e, "thread-details-collapsed", "thread-header-menu", "Thread header menu",
                   "The … button at the right of the thread header opens the thread’s own menu: Rename, Copy folder path, Archive and Delete thread (the only red item, which asks first). "
                   "The details card holds only its nine rows; the engine is shown in the composer’s model pill, side chats live in the Side chat tab and “This run” lives in the Activity tab.")
        a0 = s.index('<div class="acts">')
        a1 = s.index("</div>", a0)
        s = s[:a1] + '<span class="icb on" role="button" aria-haspopup="menu" aria-expanded="true" aria-label="Thread menu">' + _ic("more") + "</span>" + s[a1:]
        menu = ('<div class="menu" role="menu" aria-label="Thread menu" style="left:520px;top:92px;width:230px">'
                '<div class="mi" role="menuitem">' + _ic("edit") + 'Rename<span class="k">F2</span></div>'
                '<div class="mi" role="menuitem">' + _ic("copy") + 'Copy folder path<span class="k"></span></div>'
                '<div class="mi" role="menuitem">' + _ic("archive") + 'Archive<span class="k">⌘⌫</span></div>'
                '<div class="msep"></div>'
                '<div class="mi red" role="menuitem">' + _ic("x") + 'Delete thread<span class="k"></span></div></div>')
        k = s.index("</main></div>") + len("</main></div>")
        s = s[:k] + menu + s[k:]
        e = _after(e, "thread-details-servers", s)
        e = _toc(e, "thread-details-servers", "thread-header-menu", "Thread header menu")
    e = _p_append(e, "thread-menu", "The same actions, plus Copy folder path, are in the … menu in the thread header (thread-header-menu).")

    # ---------- 7 + 11. footers: Raw result, Open in terminal is Planned ----------
    def footer(sid):
        def f(s):
            if sid != "tc-terminal":
                s = OPEN_TERM_RE.sub("", s)
            if sid in RAW_FRAMES and 'aria-label="Raw result"' not in s:
                s = re.sub(r'(<div class="cf">.*?)(</div>)(?=</div>)', lambda k: k.group(1) + RAW_BT + k.group(2), s, count=1, flags=re.S)
            return s
        return f
    for sid in re.findall(r'<section id="([^"]+)">', e):
        if sid.startswith("tc-") or sid in ("x-chat-tool", "tc-side-chat"):
            e = _swap(e, sid, footer(sid))
    e = _swap(e, "tc-command-open", lambda s: s.replace("working directory, and Open in terminal.", "working directory, and Raw result."))
    e = _swap(e, "tc-side-chat", lambda s: s.replace("the footer drops the folder and shows an icon for Open in terminal.", "the footer drops the folder and keeps Raw result."))
    e = _p_append(e, "tc-rows",
                  "Every kind of block ends in the same quiet footer, and every kind except a plan update has a Raw result button that opens the full tool result in a dialog. Open in terminal, Run again, Send to the agent and Stop are Planned (see the notes on tc-terminal, tc-failed, tc-running and tc-timeout).")
    # Planned footer buttons: marked in the notes (the footers are too narrow for a tag beside each button)
    for sid, note in (("tc-failed", "Send to the agent " + PLANNED + " is not in the first beta: the footer button needs a new thread action."),
                      ("tc-running", "Stop " + PLANNED + " on a tool-call block is not in the first beta; the thread’s own Stop ends the turn."),
                      ("tc-cancelled", "Run again " + PLANNED + " is not in the first beta."),
                      ("tc-timeout", "Run again " + PLANNED + " is not in the first beta.")):
        e = _p_append(e, sid, note)
    e = _p_append(e, "tc-terminal", "Open in terminal needs an initial-command option on the terminal contract, so it is Planned and the button is hidden in the other frames. Send to the agent is Planned too.")
    e = _h2_append(e, "tc-terminal", PLANNED_H2)
    e = _p_append(e, "tc-running-group", "Queued rows are Planned: no data says a call is queued, so today a group shows the finished items and the one running.")
    e = _p_append(e, "tc-subagent", "Planned: the subagent’s model and its tool-call count are not in the data yet, so they are not shown today.")

    # ---------- 9. Expand all / Collapse all at the end ----------
    def many(s):
        if 'data-pos="end"' in s:
            return s
        k = s.index('<div class="tcmini">')
        k1 = _match_end(s, k)
        mini = s[k:k1]
        mini = mini.replace('<div class="tcmini">', '<div class="tcmini" data-pos="end" style="margin:6px 0 0">', 1)
        s = s[:k] + s[k1:]
        st = s.index('<div class="steps tc">')
        st1 = _match_end(s, st)
        return s[:st1] + mini + s[st1:]
    e = _swap(e, "tc-many", many)
    e = _p_append(e, "tc-many", "The two buttons sit at the end of the group list and show once a turn has four or more tool groups; with fewer groups there is nothing to bulk-open and they are not drawn.")

    # ---------- 10. group counts ----------
    if 'id="tc-group-counts"' not in e:
        s = _clone(e, "tc-many", "tc-group-counts", "Groups of searches, MCP calls and fetches",
                   "Two or more searches, MCP calls or fetches in a row read as one group row with the count (“Searched the code 3 times”, “2 MCP calls”, “Fetched 2 pages”), with a chevron to open the single rows. The count is the only thing a collapsed row says; the single rows keep their own detail.")

        def icon_of(sid):
            m = re.search(r'<span class="tic">(.*?)</span>', _sec(e, sid).group(0), re.S)
            return m.group(1)
        chev = re.search(r'<span class="chev">(.*?)</span>', s, re.S).group(1)

        def grp(ic, label, du, kids=None, open_=False):
            head = ('<div class="tcr%s" role="button" tabindex="0" aria-expanded="%s" aria-label="%s %s"><span class="tic">%s</span><span class="lb"><span class="tla">%s</span></span>'
                    '<span class="du">%s</span><span class="chev">%s</span></div>' % (" is-open" if open_ else "", "true" if open_ else "false", label, du, ic, label, du, chev))
            body = ""
            if kids:
                body = '<div class="tk">' + "".join(
                    '<div class="tcr" role="button" tabindex="0" aria-expanded="false" aria-label="%s %s"><span class="tic">%s</span><span class="lb"><span class="tlb tlfill">%s</span></span>'
                    '<span class="du">%s</span><span class="chev">%s</span></div>' % (n, d, ic, n, d, chev) for n, d in kids) + "</div>"
            return '<div class="tg">' + head + body + "</div>"
        steps = ('<div class="steps tc">'
                 + grp(icon_of("tc-search"), "Searched the code 3 times", "0.9s")
                 + grp(icon_of("tc-mcp"), "2 MCP calls", "1.1s")
                 + grp(icon_of("tc-fetch"), "Fetched 2 pages", "2.3s",
                       [("example.com/docs/redirects", "1.2s"), ("example.com/docs/sessions", "1.1s")], True)
                 + grp(icon_of("tc-read"), "Read 3 files", "0.3s") + "</div>")
        st = s.index('<div class="steps tc">')
        st1 = _match_end(s, st)
        s = s[:st] + steps + s[st1:]
        s = re.sub(r'<span class="cnt">[^<]*</span>', '<span class="cnt">9 tool calls in 4 groups</span>', s, count=1)
        e = _after(e, "tc-many", s)
        e = _toc(e, "tc-many", "tc-group-counts", "Groups of searches, MCP calls and fetches")

    # ---------- 12. Planned marks and first-beta states ----------
    for sid in PLANNED_FRAMES:
        e = _p_append(e, sid, PLANNED_NOTE)
        e = _h2_append(e, sid, PLANNED_H2)
    for sid in BETA_FRAMES:
        e = _p_append(e, sid, "First beta: this state is needed.")

    cnt = e.count("<section id=")
    e = re.sub(r"\b\d+ screens, each drawn", "%d screens, each drawn" % cnt, e)
    return e
