"""Builds out/eng_prs.json and out/eng_prs.html: Pull requests page and pull request detail page, every state.
The side panel PRs tab is retired; these pages carry its content in the main area."""
import json
from eng_more_lib import *

PS = re.search(r'<section id="pulls".*?</section>', PUB, re.S).group(0)
SIDE_PR = re.search(r'<aside class="side">.*?</aside>', PS, re.S).group(0)
assert 'nav on"><svg class="ic"><use href="#i-pr"' in SIDE_PR
# The published page now has converted title bars; keep the pre-conversion markup the later script expects.
TBAR = ('<div class="tb"><div class="lights"><i></i><i></i><i></i></div><b>Orbyn</b><span>Pull requests</span>'
        '<span style="margin-left:auto;display:flex;align-items:center;gap:8px"></span></div>')
TABS5 = ["Diff", "Files", "Browser", "Activity", "Side chat"]

CSS = EXTRA + """
.res.blue{color:var(--blue)}
.res.blue .spin{color:var(--blue)}
.res.ok{color:var(--t2)}
.pillx.blue{background:var(--blue-bg);color:var(--blue)}
.plog{font-family:var(--mono);font-size:11.5px;line-height:1.7;color:var(--t2);background:var(--main);box-shadow:inset 0 0 0 1px var(--line);border-radius:10px;padding:10px 12px;white-space:pre;overflow:hidden}
.plog .f{color:var(--red)}
.plog .d{color:var(--t3)}
.phone .prow{display:flex;flex-direction:column;gap:3px;padding:12px 0;border-top:1px solid var(--line)}
.phone .prow:first-child{border-top:0}
"""

S = []  # (id, title, desc, stage)


def add(id, title, desc, stage):
    S.append((id, title, desc, stage))


# ---------- shared pieces ----------
def WIN(ecol, crumb="Pull requests", side=None, panel="", over=""):
    tb = TBAR.replace("<span>Pull requests</span>", "<span>%s</span>" % crumb, 1)
    return ('<div class="app">%s<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">%s<main class="emain ">%s%s%s</main></div></div>'
            ) % (tb, side or SIDE_PR, '<div class="ecol">%s</div>' % ecol, panel, over)


def PH(title, sub="", acts=""):
    return '<div class="ph"><h3>%s</h3><span class="sub">%s</span><div class="acts">%s</div></div>' % (title, sub, acts)


def CK(kind, extra=""):
    if kind == "run":
        return '<span class="res blue">' + SP + "Running" + extra + "</span>"
    if kind == "fail":
        return '<span class="res red">' + ic("x") + "Failing" + extra + "</span>"
    if kind == "pass":
        return '<span class="res">' + ic("check") + "Passing</span>"
    return '<span class="t3">No checks</span>'


def RV(kind):
    m = {"wait": '<span class="t3">Review requested</span>', "you": '<span class="pillx amber">Your review</span>',
         "changes": '<span class="pillx amber">Changes requested</span>', "ok": '<span class="t3">Approved</span>',
         "conflict": '<span class="pillx amber">Merge conflict</span>', "merged": '<span class="t3">Merged</span>',
         "closed": '<span class="t3">Closed</span>', "draft": '<span class="t3">Draft</span>'}
    return m[kind]


GRID = "24px minmax(0,1fr) 170px 150px 70px"


def ROW(title, meta, ck, rv, up, draft=False):
    t = '<b style="font-weight:500"%s>%s</b>' % (' class="t3"' if draft else "", title)
    return ('<div class="tr" style="grid-template-columns:%s"><span>%s</span><span>%s<br><span class="t3" style="font-size:12px">%s</span></span>'
            '<span>%s</span><span>%s</span><span><span class="t3">%s</span></span></div>') % (GRID, ic("pr"), t, meta, ck, rv, up)


def TABLE(rows):
    return ('<div class="pad" style="padding-top:0"><div class="tbl"><div class="tr h" style="grid-template-columns:%s"><span></span><span>Pull request</span>'
            '<span>Checks</span><span>Review</span><span>Updated</span></div>%s</div></div>') % (GRID, "".join(rows))


M142 = "#142 · fix/login · orbyn-engineering"
R139 = ROW("Project icon picker", "#139 · feat/icon-picker · orbyn-engineering", CK("fail"), RV("changes"), "2h")
R3 = ROW("Calendar feed token", "#3 · feat/calendar · orbyn-planner", CK("pass"), RV("ok"), "1d")
R57 = ROW("Footer links", "#57 · fix/footer · orbyn-engine", CK("none"), RV("draft"), "3d", draft=True)
T142 = "Return to the page people came from"


def PILLS(on=0, open_n=4, drafts_n=1, extra=""):
    labs = ["Open · %s" % open_n, "Drafts · %s" % drafts_n, "Merged", "Closed"]
    return '<div class="filters">%s%s</div>' % ("".join('<span class="pill%s">%s</span>' % (" on" if i == on else "", l) for i, l in enumerate(labs)), extra)


def SRCHR(txt="", ph="Filter pull requests"):
    return '<span style="margin-left:auto;display:flex;width:230px">%s</span>' % SRCH(txt, ph, st="width:100%;height:28px")


LACTS = B("refresh", "Refresh pull requests")


def LIST(rows, pills=None, banner="", acts=LACTS, sub="", body=None):
    return WIN(PH("Pull requests", sub, acts) + banner + (pills or PILLS(0, extra=SRCHR())) + (body if body is not None else TABLE(rows)))


def NOTE(icon, t, acts="", kind=""):
    return '<div style="padding:0 28px 10px">%s</div>' % ('<div class="banner %s">%s<span>%s</span><span style="margin-left:auto;display:flex;gap:6px">%s</span></div>' % (kind, ic(icon), t, acts))


def CENTER(icon, title, text, acts="", red=False):
    i = ('<span style="color:var(--red)">%s</span>' if red else '<span style="color:var(--t3)">%s</span>') % ic(icon, False)
    return ('<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 28px 80px">'
            '%s<b style="font-weight:500;font-size:15px;color:var(--t1)">%s</b><span class="t3" style="max-width:460px">%s</span>'
            '<div style="display:flex;gap:6px;margin-top:6px">%s</div></div>') % (i, title, text, acts)


# ---------- list page states ----------
def L(id, title, desc, stage):
    add("pr-list-" + id, "List: " + title, desc, stage)


L("none", "no pull requests", "Nothing open anywhere. One action starts a pull request from a thread with changes.",
  WIN(PH("Pull requests", "", LACTS) + PILLS(0, 0, 0) + CENTER("pr", "No pull requests", "Pull requests from your projects show up here, with checks and review state. Open one from a thread when its changes are ready.", BT("Open a pull request", "pr"))))

L("loading", "loading", "Header and filters stay. Rows are quiet skeletons while GitHub answers.",
  WIN(PH("Pull requests", "", LACTS) + PILLS(0, "…", "…") + '<div class="pad" style="padding-top:0">' + "".join(
      '<div class="skelrow"><span class="skel" style="width:%s"></span><span class="skel" style="width:%s"></span></div>' % (a, b)
      for a, b in [("38%", "22%"), ("46%", "26%"), ("30%", "20%"), ("42%", "24%")]) + "</div>"))

L("error", "GitHub unreachable", "The error says what failed and that nothing was changed. Retry is the main action.",
  WIN(PH("Pull requests", "", LACTS) + PILLS(0, "–", "–") + CENTER("x", "Can’t reach GitHub", "GitHub did not answer. Your pull requests are not changed. Orbyn tries again when you press Retry.", BT("Retry", "refresh") + G("Copy details", "copy"), red=True)))

L("offline", "offline", "The last loaded list stays readable and dimmed. It refreshes by itself when the connection returns.",
  LIST([ROW("Return to the page people came from", M142, CK("run", " · 2 of 4"), RV("wait"), "4m"), R139, R3, R57],
       banner=NOTE("cloudoff", "You’re offline. Showing what was loaded 4 min ago.", G("Retry", "refresh", "ghost sm"))))

L("signedout", "signed out of GitHub", "Without a GitHub sign-in there is no list. The page says why and offers the one step.",
  WIN(PH("Pull requests", "", "") + CENTER("lock", "Sign in to GitHub", "Orbyn needs your GitHub account to list pull requests, checks and reviews. Nothing is posted without you.", BT("Sign in to GitHub", "git") + G("Not now"))))

L("filtered", "filtered with no results", "A filter that matches nothing says which filters are on and clears them in one click.",
  WIN(PH("Pull requests", "", LACTS) + PILLS(0, 4, 1, '<span class="pill on">Checks: failing' + ic("x") + "</span>" + SRCHR("calendar")) +
      CENTER("search", "No pull requests match", "Nothing matches “calendar” with failing checks in Open.", G("Clear filters", "x"))))

L("running", "checks running", "Blue for what is running. Nothing needs you yet.",
  LIST([ROW(T142, M142, CK("run", " · 2 of 4"), RV("wait"), "4m"), R139, R3, R57]))

L("failed", "checks failed", "Red names the failing check, only because it failed.",
  LIST([ROW(T142, M142, CK("fail", " · e2e (macOS)"), RV("wait"), "4m"), R139, R3, R57]))

L("review", "review requested", "A review asked of you is amber, because it needs you. A request waiting on someone else stays ink.",
  LIST([ROW(T142, "#142 · fix/login · orbyn-engineering · riley", CK("pass"), RV("you"), "4m"), R139, R3, R57]))

L("changes", "changes requested", "Changes requested on your pull request need you, so they are amber.",
  LIST([ROW(T142, M142, CK("pass"), RV("changes"), "4m"), R139, R3, R57]))

L("approved", "approved and ready to merge", "Approved with passing checks. Quiet ink; the merge happens in the detail page.",
  LIST([ROW(T142, M142, CK("pass"), '<span class="res">' + ic("check") + "Approved · ready</span>", "4m"), R139, R3, R57]))

L("conflict", "merge conflict", "A conflict with main needs a decision, so it is amber.",
  LIST([ROW(T142, M142, CK("pass"), RV("conflict"), "4m"), R139, R3, R57]))

L("merged", "merged", "Merged pull requests have their own filter. Done is quiet.",
  LIST([ROW(T142, M142, CK("pass"), RV("merged"), "2m"),
        ROW("Usage cost filters", "#138 · feat/usage-filters · orbyn-engineering", CK("pass"), RV("merged"), "1d"),
        ROW("Settings scoped rows", "#137 · fix/settings-rows · orbyn-engineering", CK("pass"), RV("merged"), "2d")], pills=PILLS(2, extra=SRCHR())))

L("closed", "closed", "Closed without merging. Muted, with reopen in the detail page.",
  LIST([ROW(T142, M142, CK("pass"), RV("closed"), "1d"),
        ROW("Rename workspace", "#131 · chore/rename · orbyn-engineering", CK("none"), RV("closed"), "6d")], pills=PILLS(3, extra=SRCHR())))

L("draft", "draft", "Drafts sit under their own filter, muted, with no review asked.",
  LIST([ROW("Draft · " + T142, M142, CK("none"), RV("draft"), "4m", draft=True), R57], pills=PILLS(1, extra=SRCHR())))

# ---------- detail page ----------
TABS_D = ["Summary", "Guide", "Conversation · 3", "Files changed · 2", "Checks · 4"]


def TABSD(on):
    return '<div class="tabs2">%s</div>' % "".join('<span class="tab2%s">%s</span>' % (" on" if i == on else "", t) for i, t in enumerate(TABS_D))


DACTS = G("Open on GitHub") + B("more", "More actions")


def PRPILL(label="Open", kind=""):
    return '<span class="pillx %s">%s</span>' % (kind, label)


def DHEAD(pill="Open", kind="", acts=DACTS, title=T142):
    return PH(title, "#142 · orbyn-engineering " + PRPILL(pill, kind), acts)


def PIN(icon, t, sub="", acts=""):
    return ('<div class="pin" style="margin:0 28px 10px;max-width:none"><span class="lab">%s%s</span><span>%s</span><span style="margin-left:auto;display:flex;gap:6px">%s</span></div>'
            ) % (ic(icon), t, sub, acts)


def PLAIN(icon, t, acts="", color=None):
    i = ('<span style="color:var(--%s);display:inline-flex">%s</span>' % (color, ic(icon))) if color else ic(icon)
    return '<div style="padding:0 28px 10px"><div class="banner">%s<span>%s</span><span style="margin-left:auto;display:flex;gap:6px">%s</span></div></div>' % (i, t, acts)


def REDNOTE(t, acts):
    return ('<div style="padding:0 28px 10px"><div class="banner err"><span style="color:var(--red);display:inline-flex">%s</span><span>%s</span>'
            '<span style="margin-left:auto;display:flex;gap:6px">%s</span></div></div>') % (ic("x"), t, acts)


CHK_RUN = [("lint", "ok", "12s"), ("unit", "ok", "41s"), ("e2e (macOS)", "run", "running"), ("e2e (Linux)", "queue", "queued")]
CHK_FAIL = [("lint", "ok", "12s"), ("unit", "ok", "41s"), ("e2e (macOS)", "fail", "failed · 2m 4s"), ("e2e (Linux)", "ok", "1m 52s")]
CHK_OK = [("lint", "ok", "12s"), ("unit", "ok", "41s"), ("e2e (macOS)", "ok", "2m 4s"), ("e2e (Linux)", "ok", "1m 52s")]


def KV(k, v, c=None):
    return '<div class="kv"><span>%s</span><b%s>%s</b></div>' % (k, (' style="color:var(--%s)"' % c) if c else "", v)


def CHKCARD(head, rows, headc=None, bar=None):
    o = '<div class="card" style="gap:2px">' + KV("Checks", head, headc)
    for n, s, t in rows:
        lead = {"ok": ic("check2"), "run": SP, "queue": SP, "fail": '<span style="color:var(--red);display:inline-flex">%s</span>' % ic("x")}[s]
        c = {"fail": "red", "run": "blue"}.get(s)
        o += ('<div class="kv"><span style="display:inline-flex;gap:6px;align-items:center%s">%s%s</span><b%s>%s</b></div>'
              ) % (";color:var(--%s)" % c if s == "fail" else "", lead, n, (' style="color:var(--%s)"' % c) if c else ' class="t3"', t)
    if bar:
        o += '<span class="xbar blue" style="margin-top:6px"><i style="width:%s"></i></span>' % bar
    return o + "</div>"


SELM = '<span class="sel">Squash and merge' + ic("down") + "</span>"


def MERGE_OK(note="No conflicts · 1 approval"):
    return '<div style="display:flex;gap:6px;margin-top:10px">%s%s</div><span class="t3" style="font-size:12px;margin-top:6px">%s</span>' % (SELM, BT("Merge"), note)


def MERGE_OFF(note):
    return '<div style="display:flex;gap:6px;margin-top:10px;opacity:.4">%s%s</div><span class="t3" style="font-size:12px;margin-top:6px">%s</span>' % (SELM, BT("Merge"), note)


def RIGHT(status, checks, review, merge, branch="fix/login → main", thread="Fix login redirect", conflicts="None", cc=None, rc=None):
    kv = KV("Status", status) + KV("Branch", '<span class="mono">%s</span>' % branch) + KV("Review", review, rc) + KV("Conflicts", conflicts, "amber" if conflicts != "None" else None) + KV("Thread", thread)
    return '<div class="blk"><div class="card" style="gap:2px">%s</div><div style="height:10px"></div>%s%s</div>' % (kv, checks, merge)


SUMM = ('<div class="card"><b style="font-weight:500">Summary</b><span class="t2">Login now returns people to the page they came from when <span class="code">next</span> '
        'points inside the app, and to <span class="code">/</span> otherwise.</span></div>')
FILESCARD = ('<div class="card" style="gap:0"><div class="kv"><b style="font-weight:500;color:var(--t1)">Files changed</b><span>+4 <span class="r" style="color:var(--t3)">−3</span></span></div>'
             + FILE("auth/redirect.ts", num(2, 1)) + FILE("auth/redirect.test.ts", num(2, 2)) + "</div>")
COMMENT = ('<div class="card"><b style="font-weight:500;font-size:12.5px">sam reviewed · auth/redirect.ts:16</b><span class="t2">Should this reject <span class="code">//evil.com</span>?</span>'
           '<div style="display:flex;gap:6px">' + BT("Send to a new thread", "chat") + G("Reply") + G("Resolve") + "</div></div>")


def COLS(left, right):
    return '<div class="cols"><div class="blk" style="gap:12px">%s</div>%s</div>' % (left, right)


def DET(head, banner, left, right, tab=0, crumb=T142, over="", side=None):
    return WIN(head + banner + TABSD(tab) + COLS(left, right), crumb=crumb, over=over, side=side)


def D(id, title, desc, stage):
    add("pr-detail-" + id, "Detail: " + title, desc, stage)


D("none", "no pull request", "The branch has no pull request yet. The title is drafted; one action opens it.",
  WIN(PH("No pull request for fix/login", "orbyn-engineering", G("Open on GitHub")) +
      '<div class="pad"><span class="t3">2 files changed, +4 −3, not pushed.</span><div class="fld" style="width:420px"><label>Title</label><div class="inp"><span class="v">' + T142 + '</span></div></div>'
      '<div style="display:flex;gap:6px">' + BT("Open a pull request", "pr") + G("Push only") + "</div></div>", crumb="fix/login"))

D("loading", "loading", "Header and tabs keep their place while the pull request loads.",
  WIN(PH('<span class="skel" style="width:360px;height:20px"></span>', "#142 · orbyn-engineering", "") + TABSD(0) +
      '<div class="cols"><div class="blk" style="gap:12px"><div class="card">' + "".join('<span class="skel" style="width:%s"></span>' % w for w in ["40%", "100%", "82%"]) + '</div><div class="card">' +
      "".join('<span class="skel" style="width:%s"></span>' % w for w in ["30%", "90%", "64%"]) + '</div></div><div class="blk"><div class="card">' +
      "".join('<span class="skel" style="width:%s"></span>' % w for w in ["100%", "100%", "100%", "100%"]) + "</div></div></div>", crumb="Pull request #142"))

D("error", "GitHub unreachable", "The pull request could not load. Nothing changed; Retry is the main action.",
  WIN(PH(T142, "#142 · orbyn-engineering", "") + CENTER("x", "Can’t reach GitHub", "Pull request #142 did not load. Nothing was changed on GitHub or in your thread.", BT("Retry", "refresh") + G("Copy details", "copy"), red=True)))

D("offline", "offline", "The cached pull request stays readable. Actions that need GitHub are dimmed.",
  DET(DHEAD(acts=G("Open on GitHub", st="opacity:.4") + B("more", "More actions")),
      NOTE("cloudoff", "You’re offline. Showing what was loaded 4 min ago.", G("Retry", "refresh", "ghost sm")),
      SUMM + FILESCARD, RIGHT("Open", CHKCARD("2 of 4 done", CHK_RUN), "Requested from @sam", MERGE_OFF("Merge needs a connection.")), 0))

D("signedout", "signed out of GitHub", "The sign-in lapsed. The page explains and offers the one step.",
  WIN(PH(T142, "#142 · orbyn-engineering", "") + CENTER("lock", "Sign in to GitHub", "Your GitHub sign-in ended, so Orbyn can’t load pull request #142. Nothing is posted without you.", BT("Sign in to GitHub", "git") + G("Not now"))))

D("filtered", "files filter with no results", "On Files changed, a filter that matches no file says so and clears in one click.",
  DET(DHEAD(), "", '<div style="display:flex;align-items:center;gap:8px">' + SRCH("migrations", st="width:260px;height:28px") + SEG("Unified", "Split") +
      '<span class="t3" style="margin-left:auto">0 of 2 files</span></div>' +
      '<div style="display:flex;flex-direction:column;align-items:flex-start;gap:8px;padding:40px 0"><span style="color:var(--t3)">' + ic("search", False) + '</span><b style="font-weight:500;font-size:15px">No files match “migrations”</b><span class="t3">This pull request changes auth/redirect.ts and auth/redirect.test.ts.</span>' + G("Clear filter", "x") + "</div>",
      RIGHT("Open", CHKCARD("2 of 4 done", CHK_RUN), "Requested from @sam", MERGE_OFF("Merge unlocks when checks pass.")), 3))

D("running", "checks running", "Blue for what is running, ink for what passed. Merge stays off until checks pass.",
  DET(DHEAD(), "", SUMM + FILESCARD,
      RIGHT("Open", CHKCARD("2 of 4 done", CHK_RUN, "blue", "50%"), "Requested from @sam", MERGE_OFF("Merge unlocks when checks pass.")), 0))

D("failed", "checks failed", "Red only for the failed check. It names the check and the error, and Fix in a thread hands it to the agent.",
  DET(DHEAD(), REDNOTE("<b style=\"font-weight:500\">e2e (macOS) failed</b> after 2m 4s: <span class=\"code\">login ignores unsafe next values</span>", G("View log") + BT("Fix in a thread", "chat")),
      SUMM + FILESCARD, RIGHT("Open", CHKCARD("1 failed", CHK_FAIL, "red"), "Requested from @sam", MERGE_OFF("Merge is blocked by a failing check.")), 0))

D("review", "review requested", "Your review was asked for, so the banner is amber. Approve and request changes sit right there.",
  DET(DHEAD(), PIN("alert", "Your review is requested", "@riley asked for it 4m ago", BT("Approve", "check") + G("Request changes")),
      SUMM + FILESCARD, RIGHT("Open", CHKCARD("Passed", CHK_OK), "Requested from you", MERGE_OFF("Merge needs an approval."), rc="amber"), 0))

D("changes", "changes requested", "Changes requested need you, so amber. The comment can go straight to an agent as a thread.",
  DET(DHEAD(), PIN("alert", "Changes requested", "by @sam · 1 comment open", BT("Fix in a thread", "chat")),
      SUMM + COMMENT + FILESCARD, RIGHT("Open", CHKCARD("Passed", CHK_OK), "1 changes requested", MERGE_OFF("Merge needs an approval."), rc="amber"), 0))

D("approved", "approved and ready to merge", "Quiet ink: nothing is wrong. The merge method is one click away.",
  DET(DHEAD(), PLAIN("check", "Approved by @sam. Checks passed and there are no conflicts.", ""),
      SUMM + FILESCARD, RIGHT("Open", CHKCARD("Passed", CHK_OK), "Approved by @sam", MERGE_OK()), 0))

D("conflict", "merge conflict", "A conflict with main needs a decision, so amber. The agent can resolve it in a thread and you review.",
  DET(DHEAD(), PIN("alert", "Conflicts with main", "1 file · auth/redirect.ts", BT("Resolve in a thread", "chat") + G("Open the file")),
      SUMM + FILESCARD, RIGHT("Open", CHKCARD("Passed", CHK_OK), "Approved by @sam", MERGE_OFF("Resolve the conflict to merge."), conflicts="1 file"), 0))

D("merged", "merged", "Done is quiet. The branch and the thread can be tidied in one step.",
  DET(DHEAD("Merged"), PLAIN("check", "Merged into main 2 min ago by you · squash · <span class=\"mono\">a91c4e2</span>", G("Delete branch", "trash") + G("Archive thread", "archive")),
      SUMM + FILESCARD, RIGHT("Merged", CHKCARD("Passed", CHK_OK), "Approved by @sam", '<span class="t3" style="font-size:12px;margin-top:10px">Nothing left to do on GitHub.</span>', branch="fix/login → main"), 0))

D("closed", "closed", "Closed without merging. Muted, with Reopen as the only action.",
  DET(DHEAD("Closed"), PLAIN("x", "Closed 1d ago without merging.", BT("Reopen", "refresh")),
      SUMM + FILESCARD, RIGHT("Closed", CHKCARD("Passed", CHK_OK), "Approved by @sam", '<span class="t3" style="font-size:12px;margin-top:10px">Reopen to merge it.</span>'), 0))

D("draft", "draft", "A draft asks no one for review and checks do not block it. Ready for review is the next step.",
  DET(DHEAD("Draft"), PLAIN("pr", "Draft. Nobody is asked to review it yet.", BT("Ready for review", "check")),
      SUMM + FILESCARD, RIGHT("Draft", CHKCARD("Running", CHK_RUN[:3] + [("e2e (Linux)", "ok", "1m 52s")], "blue"), "Not requested", MERGE_OFF("Mark it ready for review to merge.")), 0))

# conversation
def EV(t, when):
    return '<div class="step" style="gap:8px">%s%s<span class="t4" style="margin-left:auto">%s</span></div>' % (ic("pr"), t, when)


CONV = (EV("riley opened this pull request", "4m ago") +
        '<div class="card"><b style="font-weight:500;font-size:12.5px">sam · auth/redirect.ts:16 <span class="t4" style="font-weight:400">3m ago</span></b><span class="t2">Should this reject <span class="code">//evil.com</span>?</span>'
        '<div style="display:flex;gap:6px">' + BT("Send to a new thread", "chat") + G("Reply") + G("Resolve") + "</div></div>" +
        '<div class="card"><b style="font-weight:500;font-size:12.5px">riley <span class="t4" style="font-weight:400">2m ago</span></b><span class="t2">Good catch. Checking <span class="code">//</span> prefixes now.</span></div>' +
        EV("riley pushed 1 commit: Reject protocol-relative next", "1m ago") +
        '<div class="card" style="gap:8px"><div class="fld"><label>Reply</label><div class="inp" style="height:56px;align-items:flex-start"><span class="ph">Write a reply</span></div></div><div style="display:flex;gap:6px">' + BT("Comment") + "</div></div>")
D("conversation", "conversation with comments", "Comments and events in one timeline. A review comment can be sent to a new thread without leaving the page.",
  DET(DHEAD(), "", CONV, RIGHT("Open", CHKCARD("2 of 4 done", CHK_RUN, "blue"), "Requested from @sam", MERGE_OFF("Merge unlocks when checks pass.")), 2))

# files changed
D("files", "Files changed", "Two files, one diff each. A review comment sits under the line it is about.",
  DET(DHEAD(), "", '<div style="display:flex;align-items:center;gap:8px">' + SRCH("", "Filter files", st="width:220px;height:28px") + SEG("Unified", "Split") +
      '<span class="t3" style="margin-left:auto">Viewed 1 of 2</span></div>' +
      FILE("auth/redirect.ts", num(2, 1), on=True) + HUNK() +
      '<div class="card" style="margin:0"><b style="font-weight:500;font-size:12.5px">sam · line 16</b><span class="t2">Should this reject <span class="code">//evil.com</span>?</span><div style="display:flex;gap:6px">' + G("Reply") + G("Resolve") + "</div></div>" +
      FILE("auth/redirect.test.ts", num(2, 2) + '<span class="t3" style="margin-left:8px">Viewed</span>', icon="check2"),
      RIGHT("Open", CHKCARD("2 of 4 done", CHK_RUN), "Requested from @sam", MERGE_OFF("Merge unlocks when checks pass.")), 3))

# checks with log
LOG = ('<div class="plog"><span class="d">$ pnpm test:e2e --project=macos</span>\n  PASS  login returns to the page people came from  1.2s\n'
       '  <span class="f">FAIL  login ignores unsafe next values</span>\n<span class="f">    Expected: "/"</span>\n<span class="f">    Received: "//evil.com"</span>\n<span class="d">    at auth/redirect.test.ts:22</span>\n\n  1 passed, 1 failed</div>')
D("checks", "Checks with a log", "The failing check is open with its log. Fix in a thread gives the agent this exact output.",
  DET(DHEAD(), REDNOTE("<b style=\"font-weight:500\">1 check failed</b>", ""),
      '<div style="display:flex;align-items:center;gap:8px"><b style="font-weight:500">e2e (macOS)</b><span class="t3">failed · 2m 4s</span><span style="margin-left:auto;display:flex;gap:6px">' +
      B("copy", "Copy log") + G("Re-run", "refresh") + BT("Fix in a thread", "chat") + "</div>" + LOG,
      '<div class="blk">' + CHKCARD("1 failed", CHK_FAIL, "red") + "</div>", 4))

# merge menu
MM = MENU(["Merge method", ("Squash and merge", "check", "", ""), ("Create a merge commit", None, "", ""), ("Rebase and merge", None, "", ""), "-",
           ("Merge when checks pass", "clock", "", ""), ("Delete branch after merge", "trash", "", "")], pos="right:96px;top:392px", w=250)
D("merge-menu", "merge options menu", "The project’s merge method is the default. Other methods and auto-merge sit one step away.",
  DET(DHEAD(), PLAIN("check", "Approved by @sam. Checks passed and there are no conflicts.", ""), SUMM + FILESCARD,
      RIGHT("Open", "", "Approved by @sam", MERGE_OK()), 0, over=MM))

# thread linked to PR
THEAD = HDR(SP + "Working · 42s", acts=G("#142 · Running", "pr", "ghost sm"))
PRCARD = ('<div class="card" style="flex-direction:row;align-items:center;gap:12px">' + ic("pr") + '<span style="display:flex;flex-direction:column"><b style="font-weight:500">#142 ' + T142 + '</b>'
          '<span class="t3" style="font-size:12px"><span style="color:var(--blue)">Checks running</span> · Review requested from @sam</span></span><span style="margin-left:auto">' + G("Open pull request") + "</span></div>")
add("pr-detail-thread", "Detail: thread linked to the pull request",
    "The side panel has no PRs tab. The thread carries a pull request chip and a card, and both open the page.",
    APP(THREAD(STEP("pr", "Opened pull request #142") + PRCARD, hdr=THEAD), PANEL("Diff", PB(FILE("auth/redirect.ts", num(2, 1), on=True) + FILE("auth/redirect.test.ts", num(2, 2)) + HUNK(st="margin:8px 0")), tabs=TABS5)))

# ---------- phone ----------
def PRROW(t, meta, st):
    return '<div class="prow"><b style="font-weight:500">%s</b><span class="t3" style="font-size:12px">%s</span>%s</div>' % (t, meta, st)


def PPILLS(on, labs):
    return '<div style="display:flex;gap:6px;padding:0 16px 8px;overflow:hidden">%s</div>' % "".join('<span class="pill%s">%s</span>' % (" on" if i == on else "", l) for i, l in enumerate(labs))


PL = PHONE(PPILLS(0, ["Open · 4", "Drafts · 1", "Merged", "Closed"]) + '<div class="list">' +
           PRROW(T142, "#142 · fix/login", CK("run", " · 2 of 4")) + PRROW("Project icon picker", "#139 · feat/icon-picker", CK("fail", " · e2e") + ' <span class="pillx amber" style="margin-left:6px">Changes requested</span>') +
           PRROW("Calendar feed token", "#3 · feat/calendar · orbyn-planner", CK("pass")) + PRROW('<span class="t3">Draft · Footer links</span>', "#57 · fix/footer · orbyn-engine", CK("none")) + "</div>", "Pull requests")
PLE = PHONE(PPILLS(0, ["Open · 0", "Drafts · 0", "Merged", "Closed"]) + CENTER("pr", "No pull requests", "Open one from a thread when its changes are ready.", BT("Open a pull request", "pr")), "Pull requests")
add("pr-phone-list", "Phone: Pull requests list", "One column of rows with the same states. The empty state keeps the one action.", '<div class="phonepair">' + PL + PLE + "</div>")

PD = PHONE(PPILLS(0, ["Summary", "Conversation", "Files", "Checks"]) + '<div class="list" style="gap:10px">' +
           '<div class="banner err" style="flex-direction:column;align-items:flex-start;gap:8px"><span style="color:var(--red);display:inline-flex;gap:6px">' + ic("x") + '<b style="font-weight:500">e2e (macOS) failed</b></span>'
           '<span class="t2">login ignores unsafe next values</span><span style="display:flex;gap:6px">' + BT("Fix in a thread", "chat") + G("View log") + "</span></div>" +
           '<div class="card" style="gap:2px">' + KV("Review", "Requested from @sam") + KV("Conflicts", "None") + KV("Branch", '<span class="mono">fix/login → main</span>') + "</div>" +
           CHKCARD("1 failed", CHK_FAIL, "red") + "</div>", T142, "#142 · orbyn-engineering")
PDM = PHONE(PPILLS(0, ["Summary", "Conversation", "Files", "Checks"]) + '<div class="list" style="gap:10px">' + PLAIN("check", "Approved by @sam. Checks passed.").replace("padding:0 28px 10px", "padding:0") +
            '<div class="card"><b style="font-weight:500">Summary</b><span class="t2">Login now returns people to the page they came from when <span class="code">next</span> points inside the app.</span></div>' +
            CHKCARD("Passed", CHK_OK) + '<div style="display:flex;gap:6px">' + SELM + BT("Merge") + "</div></div>", T142, "#142 · orbyn-engineering")
add("pr-phone-detail", "Phone: pull request detail", "Tabs become a row of chips. A failed check leads, with Fix in a thread; a ready pull request ends in the merge row.", '<div class="phonepair">' + PD + PDM + "</div>")

# ---------- build ----------
groups = [("Pull requests, every state", S)]
ids = [s[0] for s in S]
assert len(ids) == len(set(ids)), "duplicate ids"
pass  # ids may already be merged into the published page
assert all(i.startswith("pr-") for i in ids)
for s in S:
    assert len(s[3]) > 200, s[0]
    assert "!" not in re.sub(r"<[^>]*>", "", s[3]) and "!" not in s[2], s[0]
    assert ">PRs<" not in s[3], s[0]

body = "".join('<p class="group-h">%s</p>' % g + "".join(section(*s) for s in ss) for g, ss in groups)
toc = "".join('<a href="#%s">%s</a>' % (s[0], s[1]) for g, ss in groups for s in ss)
json.dump({"body": body, "toc": toc, "count": len(ids), "css": CSS}, open(ROOT + "/out/eng_prs.json", "w"))
open(ROOT + "/out/eng_prs.html", "w", encoding="utf-8").write("<!doctype html><meta charset=\"utf-8\">" + page(
    "Pull requests, every state", "The Pull requests page and the pull request detail page, in every state.", groups, "Preview only. Sample data.", extra_css=CSS))
print("ok", len(ids))
for s in S:
    print(s[0], "|", s[1])
