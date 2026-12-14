# RETIRED (2026-11-15): do not run or import this file to rebuild artifacts/crew-motion.html.
# What happened: PR #270 fixed 22 Crew Motion demos directly in the published HTML with kit/fix_crew_motion_pass.py, and
# the Engineer head that kit/crew_motion.py reads has moved on, so a rebuild from these sources would lose those fixes.
# artifacts/crew-motion.html is now the source of truth. Edit the HTML, using an idempotent fix script in kit/ that
# replaces exact strings in the published file (see kit/fix_crew_motion_pass.py and kit/fix_crew_motion_cleanup.py).
# The helper files (crew_motion_lib.py, crew_motion_d1..d4.py, crew_motion_demos.py, crew_motion*.css and *.js) are kept
# only as history of how the first version was written; crew_motion.py is the only one that writes the page.
"""Crew Motion demos, set 4: the Engineering workspace shell (tabs, launcher, Details, explorer, Changes, comments, panel)."""
from crew_motion_lib import *


def tab(cls, icon, label, on=False):
    return ('<span class="cmtab %s%s" data-t="%s" style="--x:@@" title="%s">%s<span class="cmtx">%s</span></span>' %
            (cls, " on" if on else "", cls, label, ico(icon), ico("x", "ic xs")))


def strip(*tabs, plus_x=2):
    out = ""
    for i, t in enumerate(tabs):
        out += t.replace("@@", str(i), 1)
    return ('<div class="cmstrip">' + out + '<span class="cmplus" style="--x:%d">%s</span><span class="cmstrip-end">%s%s</span></div>' % (plus_x, ico("plus"), ico("max"), ico("x")))


def menu_item(icon, label, k="", cls=""):
    return '<div class="cmmi %s">%s%s%s</div>' % (cls, ico(icon), label, ('<span class="k">%s</span>' % k) if k else "")


# ------------------------------------------------------------------ 15. Tabs: open from + and close
def d_tabs():
    body_html = ('<div class="cmbody"><span class="cmx blk bd"><span class="on" data-s="0"><b>Changes</b> · +4 −3 · 2 files</span><span data-s="1"><b>Browser</b> · localhost:3000</span>'
                 '<span data-s="2"><b>Activity</b> · 14 events</span></span></div>')
    menu = ('<div class="cmpop cmmenu" style="left:106px;top:46px;width:200px">' + menu_item("diff", "Changes") + menu_item("globe", "Browser") + menu_item("activity", "Activity", cls="m-act") +
            menu_item("chat", "Side chat") + menu_item("tool", "Tools") if False else '')
    menu = ('<div class="cmpop cmmenu" style="left:92px;top:44px;width:190px;--o:0 0">' + menu_item("diff", "Changes") + menu_item("globe", "Browser") +
            menu_item("activity", "Activity", cls="m-act") + menu_item("chat", "Side chat") + menu_item("wrench", "Tools") + '</div>')
    panel = ('<div class="cmpanel" style="width:340px">' + strip(tab("t1", "diff", "Changes", True), tab("t2", "globe", "Browser"), tab("t3", "activity", "Activity"), plus_x=2) + body_html + menu + '</div>')
    # t3 starts hidden (cmin-like), the plus sits at x=2
    panel = panel.replace('class="cmtab t3"', 'class="cmtab t3 out"')
    seq = flat(
        A(300, ".cmplus", "act"), A(450, ".cmmenu", "in"), R(450, ".cmplus", "act"),
        A(1000, ".m-act", "on"),
        R(1300, ".cmmenu", "in"), R(1300, ".m-act", "on"),
        R(1350, ".t3", "out"), V(1350, ".cmplus", "--x", "3"), R(1350, ".cmtab", "on"), A(1350, ".t3", "on"), sw(1350, "bd", 2),
        A(1900, '.t2 .cmtx', "hov"),
        A(2100, ".t2", "out"), V(2100, ".t3", "--x", "1"), V(2100, ".cmplus", "--x", "2"),
    )
    sp = spec("Click + to open a tab; click × on a tab to close it.",
              "The launcher menu opens from the + button and closes a little faster. The new tab fades in at the end of the strip and the + steps one slot right; closing a tab fades it out and the tabs after it step one slot left.",
              "base+fast", "out",
              "tabs and the + jump to their slots; the menu and the tab fade",
              "Every slot is 32px and never changes width, so icons never shift under the pointer except when a tab is opened or closed. The body cross-fades to the active tab.")
    return pair("tab-open-close", win(panel_wrap(panel), 270, 460), sp, seq)


def panel_wrap(p):
    return '<div class="cmside">' + p + '</div>'


# ------------------------------------------------------------------ 16. Tabs: drag to reorder
def d_reorder():
    panel = ('<div class="cmpanel" style="width:340px">' + strip(tab("t1", "diff", "Changes", True), tab("t2", "globe", "Browser"), tab("t3", "activity", "Activity"), tab("t4", "wrench", "Tools"), plus_x=4) +
             '<div class="cmbody"><span class="cmx blk bd"><span class="on" data-s="0">Drag a tab to put it where you want it.</span></span></div>'
             '<div class="cmsaved cmin" style="--oy:4px">%s Order saved for this thread</div></div>' % ico("check"))
    seq = flat(
        A(300, ".t4", "lift"), V(300, ".t4", "--x", "1"), V(300, ".t2", "--x", "2"), V(300, ".t3", "--x", "3"),
        R(900, ".t4", "lift"), A(1000, ".cmsaved", "in"),
    )
    sp = spec("Drag a tab sideways: it lifts, the others step aside, and it drops into place.",
              "The dragged tab lifts 2px with a shadow and follows the pointer; the tabs it passes step one slot (fast). On drop the shadow fades and the order is saved for this thread.",
              "fast+base", "out",
              "tabs swap slots at once; the saved note fades in",
              "The order is remembered per thread, not per window. Keyboard: with a tab focused, ⌘⇧← and ⌘⇧→ move it one slot.")
    return pair("tab-reorder", win(panel_wrap(panel), 250, 460), sp, seq)


# ------------------------------------------------------------------ 17. Details popover
def d_details():
    acts = '<span class="dbtn cmdb">%sDetails</span><span class="icb">%s</span>' % (ico("info"), ico("more"))
    rows = [("branch", "Branch", "fix/login · ~/orbyn-engineering"), ("diff", "Changes", "+12 −4 in 3 files"), ("pr", "Pull request", "#330 · Open"),
            ("bolt", "Automations", "None on this thread"), ("wrench", "Tools", "10 ready · 1 needs sign-in"), ("term", "Local servers", "2 running"), ("play", "Scripts", "3")]
    pop = '<div class="cmpop cmdet" style="right:12px;top:6px;width:316px;--o:100% 0">' + "".join(
        '<div class="cmdr2 cmin" style="--n:%d;--oy:-3px">%s<span class="a">%s</span><span class="b cmmut">%s</span></div>' % (i + 1, ico(ic), a, b) for i, (ic, a, b) in enumerate(rows)) + '</div>'
    body = '<div class="cmthread"><div class="cmmut" style="margin:6px 0 10px">You asked: find out why login sends people back to /home.</div><div>The redirect ignores the <span class="cmmono">next</span> query parameter, so people always land on the home page.</div></div>' + pop
    seq = flat(
        A(300, ".cmdb", "act"), R(450, ".cmdb", "act"), A(450, ".cmdet", "in"), A(450, ".cmdr2", "in"),
        R(2200, ".cmdet", "in"), R(2200, ".cmdr2", "in"),
    )
    sp = spec("Details opens from the thread header and closes on Escape or a click outside.",
              "The popover grows from the Details button (a few pixels and a hair of scale, from its top-right corner); its rows fade in one after another with a 60ms stagger. It closes at the exit speed.",
              "base+stag", "out",
              "the popover and its rows fade in together; no scale",
              "Details lives here and nowhere else: branch and path, changes, the pull request, automations, tools, local servers and scripts. There is no Details card in the side panel.")
    return pair("details-popover", win(body, 340, 700, title="Fix login redirect", acts=acts), sp, seq)


# ------------------------------------------------------------------ 18. Explorer expand and collapse
def d_explorer():
    def row(icon, label, cls="", extra=""):
        return '<div class="cmex %s">%s<span class="nm">%s</span>%s</div>' % (cls, ico(icon), label, extra)
    chev = '<span class="cmchev">%s</span>' % ico("right", "ic xs")
    def grp(cls, head, kids, open_=False):
        return ('<div class="cmgrp %s%s"><div class="cmex hd">%s%s</div><div class="cmkids"><div class="cmki">%s</div></div></div>' % (cls, " open" if open_ else "", chev, head, kids))
    files = ('<div class="cmgrp gf"><div class="cmex hd" style="padding-left:34px">%s%s</div><div class="cmkids"><div class="cmki">'
             '<div class="cmex file f1" style="padding-left:62px">%s<span class="nm">redirect.ts</span><span class="xm">M</span></div>'
             '<div class="cmex file" style="padding-left:62px">%s<span class="nm">redirect.test.ts</span><span class="xm">M</span></div></div></div></div>' % (chev, ico("folder") + '<span class="nm">auth</span>', ico("doc"), ico("doc")))
    wt = ('<div class="cmgrp gw%s"><div class="cmex hd" style="padding-left:20px">%s<span class="nm">feat/crew-motion</span><span class="cmmut">this thread</span></div><div class="cmkids"><div class="cmki">%s</div></div></div>' % ("", chev, files))
    wt2 = '<div class="cmex" style="padding-left:34px">%s<span class="nm">fix/login</span></div>' % ico("branch")
    tree = ('<div class="cmex" style="color:var(--t1)">%s<span class="nm"><b style="font-weight:500">orbyn-engineering</b></span></div>' % ico("folder") +
            '<div class="cmex" style="padding-left:20px">%s%s<span class="nm">Threads</span></div>' % (chev, "") +
            '<div class="cmgrp gt"><div class="cmex hd" style="padding-left:20px">%s<span class="nm">Worktrees</span></div><div class="cmkids"><div class="cmki">%s%s</div></div></div>' % (chev, wt, wt2))
    side = '<div class="cmexp">%s</div>' % tree
    main = ('<div class="cmmaintabs"><span class="cmtab2 cmin ft" style="--ox:-4px">%s redirect.ts</span></div>'
            '<div class="cmcode cmin cd" style="--oy:4px"><div><i>14</i> export function after(req) {</div><div><i>15</i> <b class="add">+</b>  const next = req.query.next</div><div><i>16</i> <b class="add">+</b>  return inside(next) ? next : "/"</div><div><i>17</i> }</div></div>' % ico("doc"))
    seq = flat(
        A(300, ".gt", "open"), A(700, ".gw", "open"), A(1100, ".gf", "open"),
        A(1600, ".f1", "on"), A(1700, ".ft", "in"), A(1700, ".cd", "in"),
        R(2500, ".gt", "open"), R(2500, ".f1", "on"),
    )
    sp = spec("Expand a worktree, a folder or a project; open a file.",
              "A group opens by growing its children (a 0fr to 1fr row, base) while the chevron turns 90°; rows below are pushed, never overlapped. Opening a file adds a tab and fades the file in.",
              "base+fast", "out",
              "groups open and close with a fade; the chevron still turns",
              "The current project and its current worktree start expanded; other worktrees start collapsed and expand state is remembered per person. Other worktrees open read-only.")
    return pair("explorer-expand", winside(side, main, 330, 700, 232), sp, seq)


# ------------------------------------------------------------------ 19. Changes: scope switch
def d_scope():
    def frow(cls, label, num, i):
        return '<div class="cmfr %s" style="--n:%d"><span class="xm">M</span><span class="nm">%s</span><span class="num">%s</span></div>' % (cls, i, label, num)
    menu = ('<div class="cmpop cmmenu" style="left:14px;top:62px;width:190px;--o:0 0">' + menu_item("diff", "Working tree", cls="mi0") + menu_item("chat", "Turn", cls="mi1") + menu_item("layers", "Thread") + menu_item("branch", "Branch") +
            menu_item("git", "Commit…") + '</div>')
    head = ('<div class="cmsc"><span class="cmscope">%s %s</span><span class="num">%s</span></div>' % (xf("sc", "Working tree", "Turn"), ico("down", "ic xs"), xf("cn", "+4 −3", "+2 −1")) +
            '<div class="cmpair2"><span class="mono">main</span>%s<span class="mono">origin/main</span></div>' % ico("right", "ic xs"))
    files = ('<div class="cmfl2">' + frow("wa fo", "auth/redirect.ts", "+2 −1", 0) + frow("wa fo", "auth/redirect.test.ts", "+2 −2", 1) +
             frow("tb fi cmin", "auth/redirect.ts", "+2 −1", 0).replace('class="cmfr tb fi cmin"', 'class="cmfr tb cmin"') + '</div>')
    panel = '<div class="cmpanel" style="width:340px"><div class="cmstrip">' + tab("t1", "diff", "Changes", True).replace("@@", "0") + '</div>' + head + files + menu + '</div>'
    seq = flat(
        A(300, ".cmscope", "act"), A(450, ".cmmenu", "in"), R(450, ".cmscope", "act"),
        A(1000, ".mi1", "on"),
        R(1300, ".cmmenu", "in"), sw(1300, "sc", 1), sw(1300, "cn", 1), R(1300, ".mi1", "on"),
        A(1350, ".wa", "gone"), A(1450, ".tb", "in"),
    )
    sp = spec("Switch the scope of Changes: Working tree, Turn, Thread, Branch or Commit.",
              "The scope menu opens under its button; the label and the counts cross-fade; the old file rows fade out and the new rows fade in. The compare pair does not move.",
              "base+fast", "out",
              "the menu and the rows fade; nothing slides",
              "One header holds the scope menu and the compare pair. Changes is read-only: there are no stage buttons, and the staged and unstaged split shows when something is staged, and not otherwise.")
    return pair("changes-scope", win(panel_wrap(panel), 360, 460), sp, seq)


# ------------------------------------------------------------------ 20. A line comment from the gutter
def d_comment():
    def line(n, cls, code, hov=False):
        plus = '<i class="cmgp">+</i>' if hov else ""
        return '<div class="cmln2 %s"><span class="gn">%s</span>%s<code>%s</code></div>' % (cls, n, plus, code)
    diff = ('<div class="cmdiff">' + line(14, "", "export function after(req) {") + line(15, "del", "  return \"/home\"") + line(16, "add hv", "  const next = req.query.next", True) +
            '<div class="cmcomp"><div class="cmci"><div class="cmcb"><span class="cmmut cmtx2">&nbsp;</span>'
            '<div class="cmcrow"><span class="cmbtn pri cmsend">Comment</span><span class="cmbtn cmbrief">%s Brief a worker</span><span class="cmchip cmin cf" style="--ox:-4px">Finding · security lane</span></div></div></div></div>' % ico("flow") +
            line(17, "add", "  return inside(next) ? next : \"/\"") + line(18, "", "}") + '</div>')
    menu = ('<div class="cmpop cmmenu cmbm" style="left:150px;top:196px;width:230px;--o:0 0">' + menu_item("chat", "Comment", cls="mc0") + menu_item("flow", "Brief a worker") + menu_item("shield", "Finding for a reviewer lane", cls="mc2") + '</div>')
    body = '<div class="cmpanel" style="width:100%;border:0">' + diff + menu + '</div>'
    seq = flat(
        A(300, ".hv", "hov"),
        A(900, ".cmcomp", "open"), [900, "k", ".cmtx2", "Use inside(next) here, not a prefix check.", 22],
        A(1900, ".cmbrief", "act"), R(2050, ".cmbrief", "act"), A(2050, ".cmbm", "in"),
        A(2500, ".mc2", "on"),
        R(2800, ".cmbm", "in"), A(2800, ".cf", "in"), R(2800, ".mc2", "on"),
    )
    sp = spec("Hover a line number: a + appears. Click or drag across lines to comment.",
              "The + fades in at the fast token with no delay; the comment box opens under the line (a 0fr to 1fr row, base). In a crew, Brief a worker offers to send the comment as a brief or as a finding for a reviewer lane, and the result is a chip on the comment.",
              "fast+base", "out",
              "the + and the box fade in; the chip fades in",
              "There are no number pills on the diff. Comments turned into a crew brief or finding show their link but stay owned by Flow.")
    return pair("comment-plus", win(body, 330, 700), sp, seq)


# ------------------------------------------------------------------ 21. The side panel opening from empty
def d_panel():
    launcher = ('<div class="cmpop cmmenu cmlm" style="left:48px;top:96px;width:200px;--o:0 0">' + menu_item("diff", "Changes") + menu_item("globe", "Browser") + menu_item("activity", "Activity") +
                menu_item("chat", "Side chat") + menu_item("note", "Review and comments") + menu_item("wrench", "Tools") + menu_item("flow", "Crew views") + '</div>')
    empty = ('<div class="cmempty"><span class="cmmut">No tabs open</span><span class="cmbtn pri cmopen">%s Open a tab</span></div>' % ico("plus"))
    chg = '<div class="cmchg cmin" style="--oy:4px"><b>Changes</b> · +4 −3 · 2 files</div>'
    panel = ('<div class="cmslide"><div class="cmpanel" style="width:300px;height:100%%"><div class="cmstrip"><span class="cmtab t1 cmin" style="--x:0;--ox:-4px" title="Changes">%s<span class="cmtx">%s</span></span>'
             '<span class="cmplus" style="--x:1">%s</span><span class="cmstrip-end">%s</span></div>%s%s%s</div></div>' % (ico("diff"), ico("x", "ic xs"), ico("plus"), ico("x"), empty, chg, launcher))
    thread = '<div class="cmthread" style="width:340px"><div class="cmmut" style="margin:6px 0 10px">You asked: find out why login sends people back to /home.</div><div>The redirect ignores the <span class="cmmono">next</span> query parameter.</div></div>'
    acts = '<span class="dbtn">%sGit</span><span class="icb cmpb">%s</span><span class="icb">%s</span>' % (ico("git"), ico("panel"), ico("more"))
    body = thread + panel
    seq = flat(
        A(300, ".cmpb", "act"), A(450, ".cmslide", "in"),
        A(1100, ".cmopen", "act"), A(1250, ".cmlm", "in"), R(1250, ".cmopen", "act"),
        A(1800, ".cmlm .cmmi:first-child", "on"),
        R(2100, ".cmlm", "in"), A(2100, ".t1", "in"), A(2100, ".t1", "on"), A(2150, ".cmchg", "in"), A(2100, ".cmempty", "gone"),
    )
    sp = spec("Open the side panel: it starts with no tabs; the + launcher opens what you pick.",
              "The panel slides in from the right edge over the thread (slow, the thread does not move). The launcher opens under Open a tab; the new tab fades in and the empty state gives way to its content.",
              "slow+base", "out",
              "the panel fades in without sliding; the launcher and tab fade",
              "The launcher offers Changes, Browser, Activity, Side chat, Review and comments, Tools and the Crew views. Tabs are remembered per thread.")
    return pair("panel-from-empty", win(body, 380, 700, title="Fix login redirect", acts=acts), sp, seq)
