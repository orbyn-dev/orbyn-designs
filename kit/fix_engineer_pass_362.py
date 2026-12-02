#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 362: closed-issue detail redrawn to the real run (Eng 4, app #2375, open) and the GitLab, Azure DevOps and Forgejo issue pages redrawn to what the build draws, with the real specs of app #2272. Idempotent; --dry-run; --out-page1/--out-page2."""
import hashlib, os, re, sys
from html.parser import HTMLParser
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')
PIN = 'Pass 362 (app origin/main 29ee4c845).'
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
def fail(m): print('Pass 362: '+m); sys.exit(1)
def find(pages, i):
    for p,t in pages.items():
        for m in re.finditer(r'<section id="%s">((?:(?!</section>).)*)</section>' % i, t, re.S):
            if 'Moved to <a' not in m.group(0): return p, m
    fail('missing section '+i)
def rep(sec, old, new, fid, count=1):
    if sec.count(old) != count: fail('%s: expected %d of %r, found %d' % (fid, count, old[:80], sec.count(old)))
    return sec.replace(old, new)
def sha(x): return hashlib.sha1(x.encode('utf-8')).hexdigest()

# ---- markup pieces (the built page: PageBar, Body, Facts, LinkedThreads) ----
IC = lambda n: '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>' % n
NOTPLANNED = '<svg class="ic sm" aria-hidden="true" style="color:var(--t3)" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M6.5 17.5l11-11"/></svg>'
OPEN = IC('rec')
def hdr(title, sub, glyph, word):
    return ('<div class="ph bar"><h3>%s<span class="icb" role="button" aria-label="Edit title" title="Edit title" style="width:20px;height:20px;margin-left:8px;vertical-align:middle">%s</span></h3>'
            '<span class="sub">%s<span style="display:inline-flex;align-items:center;gap:5px;margin-left:12px">%s%s</span></span></div>') % (title, IC('edit'), sub, glyph, word)
def head(color, ini, who, when, tail=''):
    return ('<div style="display:flex;align-items:center;gap:8px"><span class="av2" style="background:var(--%s)">%s</span><b style="font-weight:500">%s</b>'
            '<span class="t3" style="font-size:12px">%s</span>%s</div>') % (color, ini, who, when, tail)
PENCIL = '<span style="margin-left:auto"><span class="icb" role="button" aria-label="Edit description" title="Edit description">%s</span></span>' % IC('edit')
def comment(color, ini, who, when, text):
    return '<div class="card" style="gap:6px">%s<span class="t2">%s</span></div>' % (head(color, ini, who, when), text)
COMMENTBOX = ('<div class="card" style="gap:8px" role="group" aria-label="Comment"><span class="t3" style="font-size:12px">Comment</span>'
    '<div class="field" style="height:auto;min-height:84px;align-items:flex-start;padding:10px 12px;color:var(--t1);line-height:1.5;white-space:pre-wrap"></div>'
    '<div style="display:flex;align-items:center;justify-content:flex-end;gap:8px"><span class="t3" style="font-size:12px;margin-right:auto">0 of 64 KiB</span><span class="btn sm dis">Comment</span></div></div>')
def actions(name):
    return ('<div style="display:flex;gap:8px;align-items:center"><span class="ghost" role="button">%s Open on %s</span><span class="btn" role="button">Start a thread</span></div>') % (IC('share'), name)
def statebtn(glyph, word):
    return ('<div class="kv"><span>State</span><b><span style="display:inline-flex;align-items:center"><span class="sel" style="flex:none" aria-haspopup="menu" aria-label="State: %s">%s&nbsp;%s%s</span></span></b></div>') % (word, glyph, word, IC('down'))
def kv(k, v, style=''): return '<div class="kv"><span>%s</span><b%s>%s</b></div>' % (k, style, v)
def plus(label): return '<span class="icb" role="button" aria-label="%s" style="width:20px;height:20px">%s</span>' % (label, IC('plus'))
def pill(color, name): return '<span class="pillx" style="height:20px;padding:0 8px;gap:5px"><i style="width:7px;height:7px;border-radius:50%%;background:var(--%s);flex:none"></i>%s</span>' % (color, name)
def person(color, ini, extra=''): return '<span class="avs"><span class="av2" style="background:var(--%s)">%s</span></span>%s' % (color, ini, extra)
LINKED = ('<div class="card" style="gap:8px" role="group" aria-label="Linked threads"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b></div>'
    '<span class="t3" style="font-size:12.5px">No thread is linked to this issue yet.</span><div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:4px"><span class="ghost sm" role="button">%s Start a thread from this issue</span><span class="ghost sm" role="button">Link to a thread…</span></div></div>') % IC('plus')
def page(header, left, facts):
    return ('<main class="emain "><div class="ecol">%s<div class="cols"><div class="blk" style="gap:12px">%s</div><div class="blk" style="gap:10px"><div class="card" style="gap:2px">%s</div>%s</div></div></div></main>') % (header, left, facts, LINKED)

def tracker_main(name, title, sub, who, desc, cmt, state_word, tracker_facts):
    left = (actions(name)
        + '<div class="card" style="gap:8px">%s%s</div>' % (head(who[0], who[1], who[2], 'opened ' + who[3], PENCIL), ''.join('<span class="t2">%s</span>' % d for d in desc))
        + comment(*cmt) + COMMENTBOX)
    return page(hdr(title, sub, OPEN, 'Open'), left, statebtn(OPEN, state_word) + tracker_facts)

GL_FACTS = (kv('Tracker', 'GitLab') + kv('Author', 'riley')
    + kv('Assignees', person('c1', 'RC') + plus('Change assignees'), ' style="display:flex;gap:6px;align-items:center"')
    + kv('Labels', pill('c4', 'bug') + pill('c2', 'ux') + plus('Change labels'), ' style="display:flex;gap:4px;align-items:center"')
    + kv('Opened', '2 days ago') + kv('Updated', '4 min ago'))
FJ_FACTS = (kv('Tracker', 'Forgejo') + kv('Author', 'sam')
    + kv('Assignees', person('c2', 'MK') + plus('Change assignees'), ' style="display:flex;gap:6px;align-items:center"')
    + kv('Labels', pill('c2', 'docs') + pill('c3', 'newcomer') + plus('Change labels'), ' style="display:flex;gap:4px;align-items:center"')
    + kv('Opened', '3 days ago') + kv('Updated', '1 day ago'))
AZ_FACTS = (kv('Tracker', 'Azure DevOps') + kv('Author', 'jo')
    + kv('Assignees', person('c2', 'JO') + plus('Change assignees'), ' style="display:flex;gap:6px;align-items:center"')
    + kv('Labels', pill('c3', 'infra') + plus('Change labels'), ' style="display:flex;gap:4px;align-items:center"')
    + kv('Opened', '1 day ago') + kv('Updated', '1 hour ago'))

GL_MAIN = tracker_main('GitLab', 'Search box loses focus after a filter', '#31 · GitLab · orbyn/web', ('c1', 'RC', 'riley', '2 days ago'),
    ['Type in the search box, then open Filters and press Apply: focus lands on the page, not on the box.', 'Expected: the box keeps focus.'],
    ('c2', 'SR', 'sam', '1 day ago', 'Reproduced on 1.4. The filter panel returns focus to the body.'), 'Open', GL_FACTS)
FJ_MAIN = tracker_main('Forgejo', 'Add a page about keychain tokens', '#55 · Forgejo · orbyn/orbyn-docs', ('c2', 'SR', 'sam', '3 days ago'),
    ['The docs say tokens are kept in the keychain but not which ones or how to replace one.', 'A short page with the steps would help.'],
    ('c2', 'MK', 'mika', '1 day ago', 'I can take this one.'), 'Open', FJ_FACTS)
AZ_MAIN = tracker_main('Azure DevOps', 'Build agent loses its workspace on restart', '#2041 · Azure DevOps · Platform', ('c2', 'JO', 'jo', '1 day ago'),
    ['After the agent service restarts, the first job starts with an empty workspace and re-clones the repository.', 'Expected: the workspace is kept.'],
    ('c1', 'RC', 'riley', '3 hours ago', 'The cleanup task runs before the service reports ready.'), 'Active', AZ_FACTS)

# closed issue, as the real run draws it (evidence picture t3gap-issue-detail-closed.png)
CL_LEFT = (actions('GitHub')
    + '<div class="card" style="gap:8px">%s<span class="t2">The queue stalls when the worker restarts.</span><div style="display:flex;border-top:1px solid var(--line);padding-top:8px"><span class="ghost sm" role="button">%s Add reaction</span></div></div>' % (head('c1', 'GR', 'grace', 'opened 62 days ago', PENCIL), IC('plus'))
    + '<ul class="iss-activity" aria-label="Activity" style="list-style:none;margin:0;padding:0"><li class="iss-activity-row t3" style="font-size:12.5px;display:flex;gap:8px;align-items:center;padding:0 4px"><svg class="ic sm" aria-hidden="true" style="width:8px;height:8px"><use href="#i-rec"/></svg><span class="iss-activity-words">sam closed this as not planned</span><span class="iss-activity-age" style="margin-left:auto;font-size:12px">3 hr. ago</span></li></ul>'
    + comment('c2', 'AD', 'ada', '62 days ago', 'I can reproduce it.') + COMMENTBOX)
CL_FACTS = (statebtn(NOTPLANNED, 'Closed as not planned') + kv('Tracker', 'GitHub') + kv('Author', 'grace')
    + kv('Assignees', person('c1', 'ME', ' me') + plus('Change assignees'), ' style="display:flex;gap:6px;align-items:center"')
    + kv('Labels', pill('c4', 'bug') + plus('Change labels'), ' style="display:flex;gap:4px;align-items:center"')
    + kv('Opened', '62 days ago') + kv('Closed', '3 hr. ago') + kv('Updated', '61 days ago'))
CL_MAIN = page(hdr('Retry the queue', '#7 · GitHub · o/r', NOTPLANNED, 'Closed as not planned'), CL_LEFT, CL_FACTS)

# ---- captions ----
CL_CAP = ('Beta. A closed GitHub issue, which reports how it closed, as the app draws it. The header line under the title reads “#7 · GitHub · o/r” and the state word with its glyph, “Closed as not planned”, with no close time. The time sits in the Facts card, a Closed row (“3 hr. ago”, the app’s short relative form) between Opened and Updated, and on the Issues list row, “· closed 3 hr. ago”. The state button in Facts reads “Closed as not planned” with its glyph and chevron. '
 'The activity row “sam closed this as not planned”, time on the right, is drawn when the tracker reports events. Every other tracker’s closed issue reads plain Closed (see t3gap-issue-detail-state-menu). '
 'Run for real by Engineering 4: web/e2e/real/issues-closed-detail.spec.ts, app pull request #2375, still open and not merged at app origin/main 29ee4c845, so the spec is not on main yet. A real orbynd with ORBYN_ISSUES=1 and a stand-in gh; issue 7 stored CLOSED with reason NOT_PLANNED, closed three hours ago, read through the real GET /api/issues/item; evidence picture output/frame-evidence/t3gap-issue-detail-closed.png, which this stage follows. '
 'The spec covers the Closed row and its time in Facts, the button name “State: Closed as not planned”, the header line holding the state word and no “ago”, the list row’s closed line, and a closed issue with no close date drawing neither the Closed row nor the closed line. '
 'Stand-in: gh; no real GitHub was contacted. Not covered by the spec: other trackers’ closed states, the glyph’s pixels (only the button’s name), a close date in another time zone, and the activity row (the stand-in answers no events, so the picture has none). '
 'jsdom, IssueDetail.test.tsx: ‘keeps a closed issue’s page and says how it closed’ (a closed GitHub issue keeps its page, shows “Closed as not planned” and Start a thread); ‘draws a not planned close as a row, with its time on the right’ (the row “sam closed this as not planned” and its age); and the pass 237 Facts tests (a Closed row with its date only for a closed issue that has one). '
 'TrackerRows.test.tsx ‘a closed issue says Closed and the tracker’s own name for how it closed’ checks the list row’s state text for an Azure DevOps issue (“Closed · Resolved”), not GitHub’s. '
 'Withdrawn: “the header meta line adds closed 3 hours ago”, which the app never drew; the Planned pills on the activity events, the comment box and the pickers, which the app now draws; and the Repository and Linked pull requests rows. Names, numbers and labels are the run’s sample data. '
 'Pass 237 (app origin/main bf6c67c97). Pass 346 (app origin/main ac3edfd37). Pass 351 (app origin/main e306c7492).')
OLD_PINS = 'Pass 347 (app origin/main ac3edfd37). Pass 351 (app origin/main e306c7492). Pass 353 (app origin/main e306c7492).'
STANDIN_NOTE = 'Not covered by this spec: edit title on this tracker (the title editor is covered for GitHub only, issues-title.spec.ts, so its pencil is drawn as the app draws it and is not verified here), reactions on the page (not drawn here), a failing tracker, the list page’s filters and a real keychain. '
GL_CAP = ('Beta. The issue page on GitLab as the app draws it: the title with its Edit title pencil and “#31 · GitLab · orbyn/web” with the state word Open beside it; Open on GitLab and Start a thread; the description with its Edit pencil; the comments as plain entries; the comment box; Facts with the State button (“State: Open”) and + pickers on Assignees and Labels; Linked threads. The State menu, “Change the state”, lists Open and Closed, GitLab’s two states; closing is one write of state_event close, and GitLab stores no reason, so there is no “Closed as not planned”. '
 'Real-browser spec: web/e2e/real/gitlab-issue-page.spec.ts, app pull request #2272 (merged): a real orbynd with ORBYN_ISSUES=1 against a stand-in GitLab (gitlab-standin.ts, reached through the debug-only ORBYN_E2E_TRACKER_ORIGIN_GITLAB override, tokens in memory). Covered, each as its own test: the page (title, body, labels, assignee, comment, the line “#1 · GitLab · acme/widgets” and the button “State: Open”); the label picker’s real candidates and one update of the whole set; the assignee picker (one update of the member ids); the State menu closing and reopening, one write each way (state_event close, then reopen); the description pencil; the comment box; New issue. '
 'Stand-in, not real: no real GitLab was contacted and the stand-in’s field names and write answers stay unverified against one. ' + STANDIN_NOTE +
 'jsdom, TrackerRows.test.tsx: ‘opens a GitLab issue’s page: its title, the link Open on GitLab to the tracker’s own address, and the open state’ (one test run for each of GitLab, Azure DevOps and Forgejo; it finds the key, tracker and scope line with Open in it) and ‘opens a GitLab issue’s page: the key, tracker and scope’. Service tests (crates/orbyn-core/src/issues/gitlab_tests.rs): a_detail_offers_both_states_and_a_closed_issue_names_the_one_it_is_in, a_state_write_closes_and_reopens_and_answers_the_issue_read_back, an_edit_writes_only_the_fields_present_and_answers_the_issue_read_back, candidates_are_the_projects_labels_and_members_with_the_ids_a_write_takes, a_comment_sends_the_body_and_answers_the_stored_note. '
 'Not for the beta: the Linked pull requests card and activity rows, which GitLab does not report (docs/issues.md, “GitLab as built”); the app hides the card when there is none. The scope is the project path, taken from the project’s git remotes whose host matches the connection’s address. Names, numbers and labels are samples. ' + OLD_PINS)
FJ_CAP = ('Beta. The issue page on Forgejo as the app draws it: the title with its Edit title pencil and “#55 · Forgejo · orbyn/orbyn-docs” with the state word Open beside it; Open on Forgejo and Start a thread; the description with its Edit pencil; the comments as plain entries; the comment box; Facts with the State button (“State: Open”) and + pickers on Assignees (logins) and Labels; Linked threads. The State menu lists Open and Closed; closing is one PATCH of state closed, and Forgejo stores no reason, so there is no “Closed as not planned”. '
 'Real-browser spec: web/e2e/real/forgejo-issue-page.spec.ts, app pull request #2272 (merged): a real orbynd with ORBYN_ISSUES=1 against a stand-in Forgejo (forgejo-standin.ts, reached through the debug-only ORBYN_E2E_TRACKER_ORIGIN_FORGEJO override, tokens in memory). Covered, each as its own test: the page (title, body, labels, assignee, comment, the line “#1 · Forgejo · acme/widgets” and “State: Open”); the label picker and one update of the whole set; the assignee picker (logins, one update); the State menu closing and reopening, one write each way (PATCH state closed, then open); the description pencil; the comment box; New issue. '
 'Stand-in, not real: no real Forgejo or Codeberg was contacted and the stand-in’s field names and write answers stay unverified against one. ' + STANDIN_NOTE +
 'jsdom, TrackerRows.test.tsx: ‘opens a Forgejo issue’s page: its title, the link Open on Forgejo to the tracker’s own address, and the open state’ (the same parametrized test as GitLab and Azure DevOps). Service tests: forgejo_tests.rs a_detail_carries_the_body_the_comments_and_no_linked_pulls; forgejo_write_tests.rs a_comment_sends_the_body_and_answers_the_stored_comment. '
 'Not for the beta: the Linked pull requests card and activity rows, which Forgejo does not report here (docs/issues.md, “Forgejo as built”); the app hides the card when there is none. The scope is owner/repo, taken from the project’s git remotes whose host matches the connection’s address. Names, numbers and labels are samples. ' + OLD_PINS)
AZ_CAP = ('Beta. The issue page on Azure DevOps as the app draws it: the title with its Edit title pencil and “#2041 · Azure DevOps · Platform” with the state word Open beside it; Open on Azure DevOps and Start a thread; the description with its Edit pencil; the comments as plain entries; the comment box; Facts with the State button and + pickers on Assignees and Labels (tags); Linked threads. The State button names the work item type’s own state, “State: Active” here (its category is open, so the header says Open); its menu lists the type’s own states in the type’s order (New, Active, Resolved, Closed in the stand-in) with the current one marked, and a choice is one PATCH of System.State. Azure DevOps stores no close reason, so there is no “Closed as not planned”. The assignee picker is “Assign one person”: one radio row each, an Unassign row when someone is assigned, and choosing a person replaces the current one. '
 'Real-browser spec: web/e2e/real/azure-issue-page.spec.ts, app pull request #2272 (merged, then adjusted in f69a8e9a6 for the one-assignee picker): a real orbynd with ORBYN_ISSUES=1 against the Azure DevOps stand-in (tracker-standin.ts, behind the debug-only ORBYN_E2E_TRACKER_ORIGIN_AZURE, PAT in the in-memory store). Covered, each as its own test: the page of one work item (title, description, labels, assignee, comment, the line holding “Azure DevOps · acme/Orbyn” and “State: Active”); the label picker and one update of the whole set; the assignee picker moving the one assignee, and Unassign clearing it, one write each; the State menu moving the item through its own states, one write each way; the description pencil; the comment box; New issue. '
 'Stand-in, not real: no real Azure DevOps was contacted. ' + STANDIN_NOTE.replace('the list page’s filters and a real keychain', 'a template (Azure DevOps answers none), phone width') +
 'jsdom, TrackerRows.test.tsx: ‘opens a Azure DevOps issue’s page: its title, the link Open on Azure DevOps to the tracker’s own address, and the open state’ (the same parametrized test as GitLab and Forgejo). Service tests: azure_read_tests.rs a_detail_carries_the_body_the_comments_and_no_linked_pulls; azure_write_tests.rs a_comment_sends_markdown_and_answers_the_stored_comment. '
 'Not for the beta: the Linked pull requests card and activity rows, which Azure DevOps does not report here (docs/issues.md, “Azure DevOps as built”); the app hides the card when there is none. The scope in the frame (Platform) is a sample; the spec’s is acme/Orbyn. Names, numbers and labels are samples. ' + OLD_PINS)

FRAMES = [
 ('t3gap-issue-detail-closed', CL_MAIN, CL_CAP, '8538dbd135d2d1ceb08443a04e6d4139c4314943', 'c174eb17ba345983ca49663908f84d37b6765208'),
 ('issues-gitlab-detail', GL_MAIN, GL_CAP, 'edeb6d68fd4803c9a2aff5c16a7baf7b7adeee84', '98ecca02b60e4d9e6e7ee32e0a615c2645701ac8'),
 ('issues-azure-detail', AZ_MAIN, AZ_CAP, 'd4b7d1e67744275c3604b6990cc2bba4f24b7ef8', 'fb9bcbd6585ff74e0038bfeb81b34c6f11f1f339'),
 ('issues-forgejo-detail', FJ_MAIN, FJ_CAP, '465eeb4e079e866ecdc20a59cff7c3aa5b0b0cbd', 'b5678cc17b85f8a0731fbf934aaf3359b6985c92'),
]
IDS = [f[0] for f in FRAMES]

def edit(sec, f):
    fid, main, cap, hmain, hcap = f
    a = sec.index('<main class="emain "'); b = sec.index('</main>') + len('</main>')
    if sha(sec[a:b]) != hmain: fail('%s: stage differs from the one this pass was written for' % fid)
    sec = sec[:a] + main + sec[b:]
    h = sec.index('</h2>'); pa = sec.index('<p>', h); pe = sec.index('</p>', pa) + 4
    if sha(sec[pa:pe]) != hcap: fail('%s: caption differs from the one this pass was written for' % fid)
    if re.search(r'<[a-zA-Z/]', cap): fail('%s: markup in caption' % fid)
    sec = sec[:pa] + '<p>' + cap + ' ' + PIN + '</p>' + sec[pe:]
    return rep(sec, '<span class="sbb-label">Planned</span></h2>', '<span class="sbb-label">Beta</span></h2>', fid)

def main():
    pages = {P1: rd(P1), P2: rd(P2)}; orig = dict(pages)
    done = 0
    for f in FRAMES:
        p, m = find(pages, f[0]); sec = m.group(0)
        if PIN in sec: done += 1; continue
        sec = edit(sec, f)
        pages[p] = pages[p][:m.start()] + sec + pages[p][m.end():]
    if done == len(IDS): print('Pass 362: already applied'); return
    if done: fail('partly applied')
    for q in pages:
        if bad(pages[q]) != bad(orig[q]): fail('HTML balance changed')
        if dups(pages[q]) - dups(orig[q]): fail('new duplicate ids')
    if len(pages[P1].encode()) >= 16600000: fail('size guard')
    for q in pages: print(os.path.basename(q), len(orig[q].encode()), '->', len(pages[q].encode()))
    if DRY: print('dry run: nothing written'); return
    for q in pages:
        if pages[q] != orig[q]:
            with open(q, 'w', encoding='utf-8', newline='') as fh: fh.write(pages[q])
main()
