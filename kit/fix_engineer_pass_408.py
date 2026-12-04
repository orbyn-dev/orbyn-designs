#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 408: frames show what the app on main draws (tool trail on a phone, approval card on a phone, pull request checks,
phone pull request, project model defaults, skills pages, About, chat links). Idempotent; --dry-run."""
import hashlib, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 408 (app origin/main c4feaa1be).'
def arg(n): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
DRY = '--dry-run' in sys.argv
P1 = os.path.abspath(arg('--out-page1') or os.path.join(ART, 'engineer-designs.html'))
P2 = os.path.abspath(arg('--out-page2') or os.path.join(ART, 'engineer-designs-2.html'))

def rd(p):
    with open(p, encoding='utf-8', newline='') as f: return f.read()
class Bal(HTMLParser):
    V = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(s): super().__init__(convert_charrefs=False); s.st=[]; s.bad=[]
    def handle_starttag(s,t,a):
        if t not in s.V: s.st.append(t)
    def handle_endtag(s,t):
        if t in s.V: return
        if s.st and s.st[-1]==t: s.st.pop()
        else: s.bad.append(t)
def bad(x): b=Bal(); b.feed(x); return len(b.bad)+len(b.st)
def dups(x):
    ids=re.findall(r'\sid="([^"]+)"',x); return {i for i in ids if ids.count(i)>1}
def fail(m): print('Pass 408: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)

def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
def cut(sec, a, b, new, sha, fid):
    """Replace the region from a up to (not including) b, or to the section end if b is None, after checking its hash."""
    if sec.count(a) != 1: fail('%s: start marker %r found %d times' % (fid, a[:60], sec.count(a)))
    x = sec.index(a)
    y = len(sec) - len('</section>') if b is None else sec.index(b, x)
    if hashlib.sha256(sec[x:y].encode()).hexdigest()[:16] != sha: fail('%s: region %r changed' % (fid, a[:60]))
    return sec[:x] + new + sec[y:]
def caption(sec, old_p, new_p, fid):
    """Swap the whole caption paragraph for new text and add the pin."""
    return rep(sec, old_p, '<p>' + new_p + ' ' + PIN + '</p>', fid)
def addcap(sec, text, fid):
    """Append text and the pin at the end of the caption."""
    i = sec.index('</h2>'); a = sec.index('<p>', i); e = sec.index('</p>', a)
    return sec[:e] + text + ' ' + PIN + sec[e:]

SVG = lambda i: '<svg class="ic sm" aria-hidden="true"><use href="#%s"/></svg>' % i

# ---- 1 tc-phone-list
def f_tc_phone_list(s, f, tc_denied):
    s = caption(s, '<p>On a phone the trail is full width and each row is 44 px high for a thumb. Groups open in place with the same indent. Commands do not expand inline; they open a sheet.</p>',
        'On a phone the trail is full width. A group opens in place with the same indent, and its commands expand inline in the trail (ToolTrail.tsx, Collapsible), not in a sheet. The second phone shows the commands group open. The search row reads “Searched for “AGENTS.md” · 18 results” (toolCalls.ts).', f)
    s = rep(s, 'aria-label="Searched for “AGENTS.md” · 18 0.3s"', 'aria-label="Searched for “AGENTS.md” · 18 results 0.3s"', f)
    s = rep(s, '<span class="tln">· 18</span>', '<span class="tln">· 18 results</span>', f)
    return s

# ---- 2 tc-phone-needs-you
def card_of(tc_denied):
    a = tc_denied.index('<div class="ask apr"'); tail = '<span class="btn" role="button">Allow</span></div></div>'
    e = tc_denied.index(tail, a) + len(tail)
    return tc_denied[a:e]
def f_tc_phone_needs_you(s, f, tc_denied):
    card = card_of(tc_denied)
    stage = ('<div class="stage"><div class="phonepair"><div class="phone app"><div class="top"><span>9:41</span><span>●●●</span></div>'
        '<div class="ttl" style="font-size:19px">Fix login redirect</div><div class="sub">orbyn-engineering · needs you</div>'
        '<div class="list" style="gap:12px;overflow:hidden"><div class="you">Push this branch.</div>' + card + '</div>'
        '<div class="ecomp" style="margin:0 12px 22px"><span class="phd">Type a reply to decline with feedback</span></div></div></div></div>')
    s = cut(s, '<div class="stage">', None, stage, '2afcad0507b41dad', f)
    i = s.index('</h2>') + 5; e = s.index('</p>', i) + 4
    new = ('<p>Planned until the app’s card tests merge. On a phone the build draws the same inline approval card as on the desktop, in the thread, '
        'with no sheet and no scrim (ApprovalCard.tsx). The card says “Needs you · command” and “Waiting for approval”, then the command, a Why line, '
        '“Reaches” and “Runs in”, then More, Always allow this command, Deny and Allow in one flex row that wraps when the width runs out (thread-ask.css, as drawn), Allow the primary. At 640 px or less, or with a coarse pointer, '
        'the four buttons get a min-height of 44 px (thread-ask.css, var(--hit)). Not for the beta: the bottom sheet with large Allow and Deny buttons and Always allow below them, '
        'the scrim, the Supervised label and the $ before the command (Lead ruling, pass 358). Not checked in the app: the word “needs you” in the line under the title. '
        'Pass 352 (app origin/main e306c7492). Pass 358 (app origin/main e306c7492). ' + PIN + '</p>')
    return s[:i] + new + s[e:]

# ---- 3 pr-detail-checks
def mark(ok):
    return (SVG('i-check2') if ok else '<span style="color:var(--red);display:inline-flex">' + SVG('i-x') + '</span>')
def row_check(name, state, desc=None):
    ok = state == 'pass'
    col = '' if ok else ';color:var(--red)'
    left = '<span style="display:inline-flex;gap:6px;align-items:center%s">%s%s</span>' % (col, mark(ok), name)
    if desc: left = '<span style="display:inline-flex;gap:8px;align-items:center;min-width:0">' + left + '<span class="t3">' + desc + '</span></span>'
    link = '<span class="icb" role="link" aria-label="Open %s">%s</span>' % (name, SVG('i-share'))
    return '<div class="kv">' + left + link + '</div>'
def row_side(name, state, desc=None):
    ok = state == 'pass'
    col = '' if ok else ';color:var(--red)'
    return '<div class="kv"><span style="display:inline-flex;gap:6px;align-items:center%s">%s%s</span>%s</div>' % (
        col, mark(ok), name, '<b class="t3">Passed</b>' if ok else '<b style="color:var(--red)">Failed</b>')
JOBS = [('lint', 'pass', None), ('unit', 'pass', None), ('e2e (macOS)', 'fail', '1 test failed'), ('e2e (Linux)', 'pass', None)]
def f_pr_detail_checks(s, f, tc_denied):
    cols = ('<div class="cols"><div class="blk" style="gap:12px"><div class="card" style="gap:2px"><div class="bh"><b>Checks</b></div>'
        + ''.join(row_check(*j) for j in JOBS) + '</div></div>'
        '<div class="blk"><div class="card" style="gap:2px"><div class="kv"><span>Checks</span><b style="color:var(--red)">1 failed</b></div>'
        + ''.join(row_side(*j) for j in JOBS) + '</div>'
        '<div style="display:flex;gap:6px"><span class="sel">Squash and merge' + SVG('i-down') + '</span><span class="btn" aria-disabled="true" style="opacity:.45">Merge</span></div></div></div></div>')
    s = cut(s, '<div class="cols">', '</main>', cols, 'c9aa4e6373035210', f)
    i = s.index('</h2>') + 5; e = s.index('</p>', i) + 4
    new = ('<p>Planned: the check log pane and Re-run wait on an app PR (parity rows F (pull requests) and R12 (checks)). The label stays Planned. '
        'What the build draws on the Checks tab (PullDetail.tsx, PullSummaryCards.tsx, PullDetailBlocks.tsx): the banner “1 check failed”, the tab “Checks · N”, '
        'every job with a mark for its state, its description when it has one (here “1 test failed”, an example: the text is whatever the forge sends) and an “Open &lt;name&gt;” link to the forge. '
        'Beside it the card shows “1 failed”, each job with Passed or Failed, and Merge is disabled. No duration is shown. The Status, Branch, Review and Conflicts card above the checks card is not drawn in this stage. '
        'Planned: waits on an app PR: the log pane (with Copy log) and Re-run. Not for the beta: Fix in a thread. The Crew run marker and More actions stay in the header: the build draws the marker beside the title when a crew run made the pull request (PullDetail.tsx, useRunTab), only on the device that ran the crew, and it draws More actions. '
        + PIN + '</p>')
    return s[:i] + new + s[e:]

# ---- 4 pr-phone-detail
def f_pr_phone_detail(s, f, tc_denied):
    s = caption(s, '<p>Tabs become a row of chips. A failed check leads and names only the check, as on desktop: the service sends no check durations and no error text. Fix in a thread and View log are Planned. A ready pull request ends in the merge row.</p>',
        'Tabs become a row of chips: Summary, Guide, Conversation · N, Files changed · N and Checks · N (PullDetailParts.tsx). A failed check leads with “e2e (macOS) failed” and the check’s description when it has one (here “1 test failed”, an example: the text is whatever the forge sends), and View log, a link to the check on the forge (PullDetailBlocks.tsx). A ready pull request reads “1 approval. Checks passed and there are no conflicts.” and ends in the merge row. Not for the beta: Fix in a thread.', f)
    s = rep(s, '<span class="pill on">Summary</span><span class="pill">Conversation</span><span class="pill">Files</span><span class="pill">Checks</span>',
        '<span class="pill on">Summary</span><span class="pill">Guide</span><span class="pill">Conversation · 3</span><span class="pill">Files changed · 2</span><span class="pill">Checks · 4</span>', f, 2)
    s = rep(s, '<div style="display:flex;gap:6px;padding:0 16px 8px;overflow:hidden"><span class="pill on">Summary</span>', '<div style="display:flex;gap:6px;padding:0 16px 8px;flex-wrap:wrap"><span class="pill on">Summary</span>', f, 2)
    old = ('<b style="font-weight:500">e2e (macOS) failed</b></span><span style="display:flex;gap:6px;flex-wrap:wrap;align-items:center"><span style="display:inline-flex;align-items:center">'
        '<span class="btn"><svg class="ic sm" aria-hidden="true"><use href="#i-chat"/></svg>Fix in a thread</span><span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span></span>'
        '<span style="display:inline-flex;align-items:center"><span class="ghost">View log</span><span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span></span></span>')
    new = ('<span><b style="font-weight:500">e2e (macOS) failed</b><span style="font-weight:400">: 1 test failed</span></span></span>'
        '<span style="display:flex;gap:6px;flex-wrap:wrap;align-items:center"><span class="ghost">View log</span></span>')
    s = rep(s, old, new, f)
    s = rep(s, '<span>Approved by @sam. Checks passed.</span>', '<span>1 approval. Checks passed and there are no conflicts.</span>', f)
    return s

# ---- 5 s-x-projects-general
def inh(): return '<span class="inh" title="Set for this project" aria-label="Set for this project">' + SVG('i-layers') + '</span>'
def sel(t): return '<span class="sel">' + t + SVG('i-down') + '</span>'
def f_projects_general(s, f, tc_denied):
    new = ('<div class="srow"><div class="lab2"><b>Default model</b><small>Overrides General</small></div>'
        '<span style="display:inline-flex;align-items:center;gap:10px">' + inh() + inh() + '<span class="ghost">Inherit</span>' + sel('Opus 5.5') + '<span class="ghost">Automatic</span></span></div>'
        '<div class="srow"><div class="lab2"><b>Effort and options</b><small>Saved with the default model.</small></div>'
        '<span style="display:inline-flex;align-items:center;gap:10px">' + inh() + inh() + sel('Effort: High') + '</span></div>'
        '<div class="srow"><div class="lab2"><b>Fallback model</b><small>Used when the default model is unavailable</small></div>'
        '<span style="display:inline-flex;align-items:center;gap:10px">' + inh() + sel('Sonnet 5.5') + '</span></div>')
    s = cut(s, '<div class="grp" style="padding:18px 0 4px">Default model', '<div class="grp" style="padding:18px 0 4px">Danger</div>', new, '6005cf1f39832c69', f)
    s = rep(s, 'Full page order: Project icon, Name, Checkouts, Actions, Default model (provider, model, effort, options), Fallback model, then the Danger group with Remove project.',
        'Full page order: Project icon, Name, Checkouts, Actions, Default model, Effort and options, Fallback model, then the Danger group with Remove project.', f)
    return addcap(s, ' As built (ProjectModelDefaults.tsx, Projects.tsx): one “Default model” row (“Overrides General”) with a model picker and Inherit and Automatic buttons, one “Effort and options” row with a select for each option the model offers (“Effort: High” here), and the Fallback model select, whose list ends with “Other…” (it opens a Model id field). The layers mark “Set for this project” sits only on the rows that carry their own value. There are no separate Provider, Model, Effort or Options rows and no group heading over them.', f)

# ---- 6 skills
NOTE_UPD = ' Not for the beta: Check for updates.'
ACTS = '<div class="acts"><span class="ghost"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Check for updates</span></div>'
def f_t_skills(s, f, tc_denied):
    s = rep(s, ACTS, '', f)
    s = caption(s, '<p>The 37 built-in skills and this project’s own, with no setup. Filters are the six categories the skills library itself defines; project skills have no category and show under All. Descriptions stop at two lines; the full text is on the skill’s own page.</p>',
        'The built-in skills, with no setup; the header counts them (“37 built in” in this sample). Filters are the categories the skills library defines in its catalog, listed in its order, and a skill with no category shows only under All. Descriptions stop at two lines; the full text is on the skill’s own page. Not for the beta: Check for updates, the Project tag on a card and the Update ready tag.', f)
    s = rep(s, '<span class="sub">37 built in · 2 from this project</span>', '<span class="sub">37 built in</span>', f)
    s = rep(s, '<div class="skc"><b>planner-release</b><span class="skd">This project’s release checklist: version bump, changelog, tag and the checks to run before publishing.</span><div style="margin-top:auto;display:flex;gap:6px;align-items:center"><span class="st beta">Project</span></div></div>', '', f)
    s = rep(s, '<span class="st info"><i class="sd"></i>Update ready</span>', '<span class="st neutral">Built in</span>', f)
    return s
def f_t_skills_empty(s, f, tc_denied):
    s = rep(s, ACTS, '', f)
    return addcap(s, NOTE_UPD, f)
def f_t_skills_no_match(s, f, tc_denied):
    s = rep(s, ACTS, '', f)
    return addcap(s, ' The header reads “0 of 41” (SkillsPage.tsx).' + NOTE_UPD, f)

# ---- 7 t-skill
def f_t_skill(s, f, tc_denied):
    s = rep(s, '<span class="sub">Built in · Engineering practice · v2026.11 · MIT</span>', '<span class="sub">Built in · Engineering practice</span>', f)
    s = rep(s, '<span class="ghost">Open folder</span>', '', f)
    s = cut(s, '<div class="bh" style="padding-top:16px">', '</main>', '</div></div>', '066ada011602b1af', f)
    return caption(s, '<p>The full description, never clamped. What it does, where it was used, and its files.</p>',
        'The skill’s page: its name, the subtitle “Built in · Engineering practice” (no version or licence), “Use in a new thread” (drawn only when the skill is enabled) and “What it does” with the whole description, never clamped (SkillsPage.tsx). Not for the beta: Open folder, the Used in block and the Files list.', f)

# ---- 8 about
def f_about(s, f, tc_denied):
    s = rep(s, '<div class="srow"><div class="lab2"><b>Third-party notices</b><span class="st"><i class="sd"></i>Not for the beta</span><small>Terminal completions use open command specs (MIT).</small></div><span class="ghost">View</span></div>', '', f)
    s = rep(s, 'The app has no such row (see s-about-notices); the stage keeps it so the design is not lost, and tags it.', 'The app has no such row (see s-about-notices), so the stage no longer draws it.', f)
    return addcap(s, '', f)
# ---- 9 triage error
def f_triage(s, f, tc_denied):
    s = rep(s, '<div class="kv"><span>Version</span><b>0.42.1</b></div>', '<b>Orbyn Engineering 0.42.1</b>', f)
    return addcap(s, ' The card title reads “Orbyn Engineering 0.42.1”, as on About (AboutSection.tsx).', f)
# ---- 10 chat links
def f_chat_links(s, f, tc_denied):
    s = rep(s, '<span>System browser</span><span class="on">Browser panel</span>', '<span class="on">System browser</span><span>Browser panel</span>', f)
    return addcap(s, ' Open links in starts on System browser (ChatSection.tsx).', f)

FRAMES = [('tc-phone-list', f_tc_phone_list), ('tc-phone-needs-you', f_tc_phone_needs_you), ('pr-detail-checks', f_pr_detail_checks),
    ('pr-phone-detail', f_pr_phone_detail), ('s-x-projects-general', f_projects_general), ('t-skills', f_t_skills),
    ('t-skills-empty', f_t_skills_empty), ('t-skills-no-match', f_t_skills_no_match), ('t-skill', f_t_skill),
    ('s-x-about', f_about), ('s-x-about-triage-error', f_triage), ('s-x-chat-links', f_chat_links)]

def main():
    pages = {P: rd(P) for P in (P1, P2)}; orig = dict(pages)
    tc_denied = find(pages, 'tc-denied')[1].group(0)
    done = 0
    for fid, fn in FRAMES:
        p, m = find(pages, fid); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = fn(sec, fid, tc_denied)
        if PIN not in sec: fail(fid + ': pin missing')
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(FRAMES): print('Pass 408: already applied'); return
    if done: fail('partly applied')
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids')
    if len(pages[P1].encode()) > 16600000: fail('page 1 too large')
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
