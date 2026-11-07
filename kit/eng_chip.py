"""Builds out/eng_chip.json: the pull request chip and its popover in the thread header (Phase 2b).

The side panel has no PRs tab; the thread's linked pull requests live here, on the chip, and inline in the details card's
Pull requests row. Assumptions are stated in each frame note and in the PR body for Orbyn Engineering 2 to correct.
"""
import json
import re
from eng_more_lib import *
from eng_details import CARD, DROW
from eng_settings_lib import DETAIL_DEFAULT

CSS = EXTRA + """
.prchip{display:inline-flex;align-items:center;gap:6px;height:26px;padding:0 9px;border-radius:8px;background:var(--raise);font-size:12px;color:var(--t1);font-variant-numeric:tabular-nums;white-space:nowrap;flex:none}
.prchip .ic{color:var(--t3)}
.prchip.on{background:var(--sel)}
.prchip.foc{outline:2px solid var(--t1);outline-offset:1px}
.prchip .d{width:6px;height:6px;border-radius:50%;background:var(--blue-solid);flex:none}
.prchip .d.red{background:var(--red-solid)}
.prchip .d.ok{background:var(--t3)}
.prchip .d.mute{background:var(--line2)}
.prpop{position:absolute;z-index:40;width:392px;background:var(--main);border-radius:12px;padding:6px;box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);display:flex;flex-direction:column}
.app[data-th="dark"] .prpop,.app[data-th="dim"] .prpop{box-shadow:0 10px 30px rgba(0,0,0,.6),0 0 0 1px var(--line2)}
.prpop .ph0{display:flex;align-items:center;gap:8px;padding:6px 10px 8px;font-size:12px;color:var(--t3)}
.prr{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:2px 12px;padding:8px 10px;border-radius:8px}
.prr+.prr{margin-top:2px}
.prr.foc{outline:2px solid var(--t1);outline-offset:-2px}
.prr .tt{display:flex;align-items:center;gap:8px;min-width:0;font-size:13px;color:var(--t1)}
.prr .tt .n{font-family:var(--mono);font-size:11.5px;color:var(--t3);flex:none}
.prr .tt b{font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.prr .mt{display:flex;align-items:center;flex-wrap:wrap;gap:4px 10px;font-size:11.5px;color:var(--t3);grid-column:1}
.prr .mt .mono{font-size:11px}
.prr .wt{grid-column:2;grid-row:1 / span 2;display:flex;align-items:center;gap:8px;font-size:11.5px;color:var(--t3)}
.prr .wt.dis{opacity:.45}
.prr.sk .skel{display:block}
.cks{display:inline-flex;align-items:center;gap:5px}
.cks.red{color:var(--red)}
.cks.blue{color:var(--blue)}
.cks.ok{color:var(--t2)}
.prpop .ft{display:flex;align-items:center;gap:8px;padding:6px 6px 2px;margin-top:4px;border-top:1px solid var(--line);font-size:11.5px;color:var(--t4)}
.prpop .ft .r{margin-left:auto}
.prpop .nb{display:flex;align-items:center;gap:8px;margin:2px 4px 6px;padding:7px 10px;border-radius:8px;background:var(--raise);font-size:12px;color:var(--t2)}
.prpop .nb .ic{color:var(--t3);flex:none}
.prpop .nb .ghost{margin-left:auto}
.dpr{margin:0 8px 4px 8px;display:flex;flex-direction:column}
.phone .bsheet .ft{display:flex;align-items:center;gap:8px;font-size:11.5px;color:var(--t4)}
.phone .bsheet .ft .r{margin-left:auto}
.dpr .ft{display:flex;align-items:center;gap:8px;padding:6px 6px 2px;margin-top:4px;border-top:1px solid var(--line);font-size:11.5px;color:var(--t4)}
.dpr .ft .r{margin-left:auto}
.dpr .prr .tt{align-items:flex-start}
.dpr .prr .tt b{white-space:normal;overflow:visible}
"""

T = []
def add(id, title, desc, stage):
    T.append((id, title, desc, stage))

# ---------- data (sample values; assumptions in the notes) ----------
P142 = dict(n="#142", t="Return to the page people came from", repo="orbyn-engineering", br="fix/login", state="Open")
P3 = dict(n="#3", t="Calendar feed token", repo="orbyn-planner", br="feat/calendar", state="Open")
P57 = dict(n="#57", t="Footer links", repo="orbyn-engine", br="fix/footer", state="Draft")

def CKS(kind):
    if kind == "run":
        return '<span class="cks blue">' + SP + "2 of 4 checks done</span>"
    if kind == "fail":
        return '<span class="cks red">' + ic("x") + "1 of 4 checks failed</span>"
    if kind == "pass":
        return '<span class="cks ok">' + ic("check") + "4 of 4 checks passed</span>"
    return '<span class="cks">No checks</span>'

def STATE(p, extra=""):
    if p["state"] == "Draft":
        return '<span class="t3">Draft</span>'
    return '<span class="pillx">Open</span>' + extra

WATCH_TIP = "Tells you when a check fails, all checks pass, the branch conflicts with its base, or there are new comments or reviews. Yours are skipped."

def WATCH(on=False, dis=False):
    return '<span class="wt%s" title="%s"><span>Watch</span><span class="tgl%s" role="switch" aria-checked="%s" aria-label="Watch"></span></span>' % (
        " dis" if dis else "", WATCH_TIP, " on" if on else "", "true" if on else "false")

def ROW(p, ck, watch=False, review="", foc=False, dis=False):
    st = STATE(p)
    if review:
        st += ' <span class="%s">%s</span>' % ("t2" if review == "Ready to merge" else "t3", review)
    return ('<div class="prr%s" role="link" tabindex="0" aria-label="%s %s">'
            '<span class="tt"><span class="n">%s</span><b>%s</b></span>%s'
            '<span class="mt">%s %s<span class="mono">%s · %s</span></span></div>') % (
        " foc" if foc else "", p["n"], p["t"], p["n"], p["t"], WATCH(watch, dis), st, ck, p["repo"], p["br"])

def ROW_SK():
    return ('<div class="prr sk" aria-busy="true"><span class="tt"><span class="skel" style="width:220px;height:12px"></span></span>'
            '<span class="wt"><span class="skel" style="width:30px;height:18px;border-radius:9px"></span></span>'
            '<span class="mt"><span class="skel" style="width:170px;height:10px"></span></span></div>')

def FOOT(txt="Updated 2 min ago", dis=False, spin=False):
    rb = ghost("Refresh", "refresh", "opacity:.45" if dis else "", "ghost sm")
    return '<div class="ft">%s<span class="r">%s</span></div>' % (rb, txt)

def POP(rows, foot=None, head="", banner="", pos="right:470px;top:54px"):
    return '<div class="prpop" role="dialog" aria-label="Pull requests" style="%s">%s%s%s%s</div>' % (
        pos, head, banner, rows, foot if foot is not None else FOOT())

def CHIP(label="#142", dot="", open_=False, foc=False, mute=False, kind=None):
    d = '<span class="d%s"></span>' % ((" " + dot) if dot else "")
    return '<span class="prchip%s%s" role="button" aria-haspopup="dialog" aria-expanded="%s" aria-label="Pull requests">%s%s%s</span>' % (
        " on" if open_ else "", " foc" if foc else "", "true" if open_ else "false", ic("pr"), label, d)

def THREAD_WITH(chip, panel_open=True, status=None):
    hdr = HDR(status=status or (ic("check") + "Done"), acts=chip + HACTS(panel_open), title='<span style="white-space:nowrap">Fix login redirect</span>')
    return COL(hdr + TL(YOU(Q1), BASE_STEPS, SAY("The redirect ignored <code>next</code>. I changed it and the tests now expect the original page.")) + COMP())

def SCREEN(chip, over="", card=None, panel_open=True, slim=False):
    panel = PANEL("Diff", PB(FILE("auth/redirect.ts", num(2, 1), on=True) + FILE("auth/redirect.test.ts", num(2, 2)) + ("" if slim else HUNK())),
                  tabs=["Diff", "Files", "Browser", "Activity", "Side chat"], pre=card or "") if panel_open else ""
    return APP(THREAD_WITH(chip, panel_open), panel, over)

NOTE_COMMON = (" Build note: the popover replaces the old Pull requests panel tab; values shown (numbers, titles, repositories, counts) are samples, "
               "and the status labels are the ones the Pull requests page uses.")

THREE = (ROW(P3, CKS("pass"), review="Ready to merge") + ROW(P57, CKS("none")) + ROW(P142, CKS("fail"), review="Review requested"))

add("thread-prs-one", "Pull request chip, one linked pull request",
    "The thread header carries a chip: the pull request icon, the number and a small dot for the checks (blue while they run). One linked pull request reads “#142”. Clicking the chip opens a popover with that pull request: title, status label, checks summary, a Watch switch, and the repository and branch. Clicking the row opens the pull request page." + NOTE_COMMON,
    SCREEN(CHIP("#142", "", open_=True), POP(ROW(P142, CKS("run"), review="Review requested"))))

add("thread-prs-three", "Pull request chip, three linked pull requests",
    "With more than one pull request linked the chip reads “PRs 3”. The popover lists each one. A failing check leads in red and is the first thing in its row; a pull request that is approved with passing checks says “Ready to merge” in quiet ink; a draft is muted and has no review asked. The rows follow the order the service returns them: by pull request number, ascending." + NOTE_COMMON,
    SCREEN(CHIP("PRs 3", "red", open_=True), POP(THREE, head='<div class="ph0">3 linked pull requests</div>')))

add("thread-prs-watch", "Pull request popover, watching",
    "Watch is a switch on each row. Turned on, the app tells the person when a check fails, all checks pass, the branch conflicts with its base, or there are new comments or reviews. Their own are skipped. It does not merge anything. The switch changes at once and the row keeps its place. The same text is the tooltip on the switch.",
    SCREEN(CHIP("PRs 3", "red", open_=True),
           POP(ROW(P3, CKS("pass"), watch=True, review="Ready to merge") + ROW(P57, CKS("none")) + ROW(P142, CKS("fail"), watch=True, review="Review requested"),
               head='<div class="ph0">3 linked pull requests</div>')))

add("thread-prs-loading", "Pull request popover, loading",
    "For the first 400 ms the popover shows nothing new. After that each row is a still grey skeleton and the footer says Updating. No shimmer; with reduced motion nothing changes.",
    SCREEN(CHIP("PRs 3", "mute", open_=True),
           POP(ROW_SK() + ROW_SK() + ROW_SK(), FOOT("Updating…", dis=True), head='<div class="ph0">Linked pull requests</div>')))

NB_FAIL = '<div class="nb" role="status">' + ic("alert") + "<span>GitHub didn’t answer. Showing what was loaded 2 min ago.</span>" + ghost("Try again", None, "", "ghost sm") + "</div>"
add("thread-prs-refresh-failed", "Pull request popover, refresh failed",
    "If a refresh fails because GitHub doesn’t answer, the list stays exactly as it was and a quiet line says so with Try again. Nothing is lost, so it is neutral, not red. The footer keeps the old “Updated 2 min ago”.",
    SCREEN(CHIP("PRs 3", "red", open_=True), POP(THREE, head='<div class="ph0">3 linked pull requests</div>', banner=NB_FAIL)))

NB_OFF = '<div class="nb" role="status">' + ic("cloudoff") + "<span>You’re offline. Showing what was loaded 4 min ago.</span></div>"
add("thread-prs-offline", "Pull request popover, offline",
    "With no network the list stays as it was loaded and says so, with no button, because trying again can’t help yet. Refresh and the Watch switches are muted; the rows still open the cached page. It recovers by itself when the connection returns. “Offline” here means this device has no network.",
    SCREEN(CHIP("PRs 3", "red", open_=True),
           POP(ROW(P3, CKS("pass"), dis=True, review="Ready to merge") + ROW(P57, CKS("none"), dis=True) + ROW(P142, CKS("fail"), dis=True, review="Review requested"),
               FOOT("Updated 4 min ago", dis=True), head='<div class="ph0">3 linked pull requests</div>', banner=NB_OFF)))

EMPTY_PR = DROW("pr", "Pull requests", '<span class="t3">No pull request yet</span>', extra=ghost("Open a pull request", None, "margin-left:8px", "ghost sm"))
add("thread-prs-empty", "Pull request chip, none linked",
    "A thread with no pull request has no chip at all, so the header stays quiet. The only place to start one is the details card: its Pull requests row says “No pull request yet” and offers Open a pull request. The same action is in the Git menu.",
    APP(COL(HDR(status=ic("clock") + "Ready", acts=HACTS(True), title='<span style="white-space:nowrap">Fix login redirect</span>') + TL(YOU(Q1), BASE_STEPS) + COMP()),
        PANEL("Diff", PB(FILE("auth/redirect.ts", num(2, 1), on=True) + HUNK()), tabs=["Diff", "Files", "Browser", "Activity", "Side chat"],
              pre=CARD(over={"Pull requests": EMPTY_PR}))))

add("thread-prs-focus", "Pull request popover, keyboard focus",
    "Enter or Space on the chip opens the popover and puts focus on the first row. Arrow keys move between rows; Tab reaches each row’s Watch switch, then Refresh. Escape closes the popover and returns focus to the chip, as for every menu. The focus ring is 2px in --t1.",
    SCREEN(CHIP("PRs 3", "red", open_=True), POP(ROW(P3, CKS("pass"), foc=True, review="Ready to merge") + ROW(P57, CKS("none")) + ROW(P142, CKS("fail"), review="Review requested"),
                                              head='<div class="ph0">3 linked pull requests</div>')))

add("thread-prs-focus-closed", "Pull request chip, focus after closing",
    "After Escape or a click outside, the popover closes and focus is back on the chip, which shows the 2px ring. The chip is closed again (not pressed).",
    SCREEN(CHIP("PRs 3", "red", foc=True)))

INL = ('<div class="dpr">' + ROW(P3, CKS("pass"), review="Ready to merge") + ROW(P57, CKS("none")) + ROW(P142, CKS("fail"), review="Review requested") +
       '<div class="ft"><span>' + ghost("Refresh", "refresh", "", "ghost sm") + '</span><span class="r">Updated 2 min ago</span></div></div>')
add("thread-prs-inline", "Pull requests row in the details card, listed inline",
    "In the details card the Pull requests row opens in place and shows the same list as the popover, with the same rows, Watch switches and footer. The row’s summary reads “3 pull requests”. Rows are the same component, so a change to one is a change to both. The card is shown with only Branch and Pull requests turned on, so the list has room.",
    SCREEN(CHIP("PRs 3", "red"), card=CARD(on=["Branch", "Pull requests"], over={"Pull requests": DROW("pr", "Pull requests", '<span class="t2">3 pull requests</span>', extra=ic("down")) + INL}), slim=True))

# ---------- phone ----------
def PTHREAD(sheet=False):
    body = ('<div class="list" style="gap:12px;padding:0 16px">' + YOU(Q1) + SAY("The redirect ignored <code>next</code>. I changed it and the tests now expect the original page.") + "</div>")
    chip = '<div style="padding:0 20px 8px;display:flex;gap:8px">' + CHIP("PRs 3", "red", open_=sheet) + "</div>"
    scrim = '<div style="position:absolute;inset:0;background:rgba(0,0,0,.32);z-index:4"></div>' if sheet else ""
    shr = ""
    if sheet:
        rows = "".join(ROW(p, c, review=r) for p, c, r in [(P3, CKS("pass"), "Ready to merge"), (P57, CKS("none"), ""), (P142, CKS("fail"), "Review requested")])
        rows = rows.replace('class="prr', 'style="" class="prr')
        shr = ('<div class="bsheet" style="height:560px" role="dialog" aria-label="Pull requests"><div class="grab"></div>'
               '<div class="sh"><b style="font-weight:500">3 linked pull requests</b><span style="margin-left:auto">' + B("x", "Close") + "</span></div>"
               '<div class="sbody" style="padding:8px 8px 0;overflow:hidden">' + rows + "</div>"
               '<div class="ft" style="padding:8px 16px 18px;border-top:1px solid var(--line);margin:0">' + ghost("Refresh", "refresh", "", "ghost sm") + '<span class="r">Updated 2 min ago</span></div></div>')
    return PHONE(chip + body + scrim + shr, "Fix login redirect", "fix/login · Done")

add("thread-prs-phone", "Pull request chip on a phone",
    "On a phone the chip sits under the thread title. It opens the same list as a bottom sheet, with rows tall enough for a thumb, the Watch switch at the right and Refresh in the footer. Dragging the sheet down or tapping the scrim closes it, and focus returns to the chip.",
    '<div class="phonepair">' + PTHREAD(False) + PTHREAD(True) + "</div>")

ids = [s[0] for s in T]
assert len(ids) == len(set(ids)), "duplicate ids"
_src_ids = set(re.findall(r'<section id="([^"]*)"', open(ROOT + "/pub/orbyn-engineer-designs.src.html").read()))
assert not (set(ids) & _src_ids), set(ids) & _src_ids
body = '<p class="group-h">Pull request chip</p>' + "".join(section(*s) for s in T)
toc = "".join('<a href="#%s">%s</a>' % (s[0], s[1]) for s in T)
json.dump({"body": body, "toc": toc, "count": len(ids), "css": CSS, "ids": ids}, open(ROOT + "/out/eng_chip.json", "w"))
print("ok", len(ids))
for s in T:
    print(s[0], "|", s[1])
