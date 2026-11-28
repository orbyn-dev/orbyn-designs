#!/usr/bin/env python3
"""Engineer, pass 208: sweep of the non-Crew "not built" / "Planned" / "not drawn" captions that no audit note judged yet.

33 frames were read claim by claim against the app (origin/main b253ab1e7, 29 Nov 2026, via git fetch and git show only); 23 are fixed here, 10 are kept
(see audit/pass-208-engineer-sweep.md for every verdict and its evidence). This script applies the fixes to artifacts/engineer-designs.html:

  issues-gitlab-list/-detail, issues-azure-list/-detail, issues-forgejo-list/-detail, issues-linear-list/-detail, issues-linear-list-narrow
      "Reading X issues is not built, the service answers 'arrives in a later update'" is false: the four readers are built and tested
      (gitlab.rs, azure.rs, forgejo.rs, linear.rs and their *_tests.rs). Linear list and detail flip Planned to Beta (a web test draws each);
      the other seven stay Planned for the reason named in the caption. The detail pictures gain the comment box the app draws on every tracker's page;
      the GitLab and Azure DevOps pictures lose the Linked pull requests card (those readers report none: linked_pull_requests stays empty).
      Linear's scope sentence is corrected (a dialog connection stores no scope; the service reads the key's teams).
  pb-h10-* (11 frames): the Settings > Browser page is built (BrowserProfiles.tsx) with rename in the service; Rename is a dialog, not an inline row
      (pb-h10-rename is redrawn), the button reads "Rename…". The narrow frame goes to Planned (no width test).
  x-term-ended: the lead sentence said the tab "offers a restart" while the same caption says Restart is not built; it offers Close tab.
  t3gap-issues-phone, t3gap-issue-closed-date-detail: stale "Engineering 4 builds ..." sentences replaced by the built state with its tests; the
      closed-date picture gains the comment box.

Idempotent: does nothing once the pin "Pass 208 (app origin/main b253ab1e7)" is in engineer-designs.html. --out PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the changed sections identical except the two table-of-contents status words; ids and order stable."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
P = os.path.join(ART, 'engineer-designs.html')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


src = open(P, encoding='utf-8').read()
PIN = 'Pass 208 (app origin/main b253ab1e7)'
if PIN in src:
    print('already applied: nothing to do')
    sys.exit(0)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def sub1(s, old, new):
    assert s.count(old) == 1, (old[:100], s.count(old))
    return s.replace(old, new)


def label(s, old, new):
    return sub1(s, '<span class="sbb-label">%s</span>' % old, '<span class="sbb-label">%s</span>' % new)


def caption(s, fn):
    m = re.search(r'<p>.*?</p>', s, re.S)
    return s[:m.start()] + fn(m.group(0)) + s[m.end():]


S = {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', src, re.S)}
CHANGED = {}

# ---------------------------------------------------------------------------------------------- pieces copied from the GitHub detail frame
gh = S['issues-detail-built']
a = gh.index('<div class="card" style="gap:8px" role="group" aria-label="Comment">')
b = gh.index('<span class="btn sm dis">Comment</span></div></div>', a) + len('<span class="btn sm dis">Comment</span></div></div>')
COMMENT_CARD = gh[a:b]
assert COMMENT_CARD.count('<div') == COMMENT_CARD.count('</div>') and 'Comment' in COMMENT_CARD

LEFT_END = '</div><div class="blk" style="gap:10px">'


def add_comment_card(s):
    assert s.count(LEFT_END) == 1 and 'aria-label="Comment"' not in s
    return s.replace(LEFT_END, COMMENT_CARD + LEFT_END)


def drop_linked_pr_card(s):
    m = re.search(r'<div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var\(--t1\)">Linked pull requests · \d+</b>.*?</span></div></div>', s, re.S)
    assert m and s.count('Linked pull requests ·') == 1, 'linked pr card'
    card = m.group(0)
    assert card.count('<div') == card.count('</div>'), 'card balanced'
    return s[:m.start()] + s[m.end():]


def pin_read(s):
    return sub1(s, '(read only, app main f8ca450e4)', '(read only, app main f8ca450e4; ' + PIN + ')')


# ---------------------------------------------------------------------------------------------- Issues trackers
SVC = {
    'GitLab': ('gitlab', 'GitLab', 'gitlab_tests.rs', 'a_list_maps_fields_states_and_totals', 'a_detail_carries_the_body_the_comments_and_no_linked_pulls', 'a_comment_sends_the_body_and_answers_the_stored_note'),
    'Azure DevOps': ('azure', 'Azure DevOps', 'azure_tests.rs', 'a_list_maps_fields_states_tags_and_assignee', 'a_detail_carries_the_body_the_comments_and_no_linked_pulls', 'a_comment_sends_markdown_and_answers_the_stored_comment'),
    'Forgejo': ('forgejo', 'Forgejo', 'forgejo_tests.rs', 'a_list_maps_fields_states_and_totals', 'a_detail_carries_the_body_the_comments_and_no_linked_pulls', 'a_comment_sends_the_body_and_answers_the_stored_comment'),
    'Linear': ('linear', 'Linear', 'linear_tests.rs', 'a_list_maps_fields_states_labels_and_assignee', 'a_detail_carries_the_description_the_comments_and_no_linked_pulls', 'a_comment_resolves_the_issue_id_and_answers_the_stored_comment'),
}


def old_read(T, lead):
    return (lead + '. Reading %s issues is not built: the service answers “Reading %s issues arrives in a later update.” (issue_source), '
            'so the list is drawn from the contract (docs/issues.md, issues.rs) with the GitHub list’s rows.') % (T, T)


def svc_text(T, kind):
    f, _, tests, tl, td, _ = SVC[T]
    fn = tl if kind == 'list' else td
    return ('Service built and tested (crates/orbyn-core/src/issues/%s.rs, %s: %s; docs/issues.md, “%s as built”) against a local fake server: no real %s was contacted.'
            % (f, tests, fn, T, T))


NO_WEB_TEST = ('The web draws every tracker’s rows and page with the same code, but no web test draws a %s row or page (the only web tests that draw another tracker’s list or detail use Linear), '
               'so this frame stays Planned.')
COMMENT_OLD = 'No comment box and no activity events: the app draws neither.'


def comment_new(T):
    return ('The comment box sits under the comments, as on the GitHub page: the app draws it on every tracker’s page (IssueDetail.tsx) and it sends nothing until Comment is pressed; '
            'the service writes the comment through the person’s own account (%s, %s). The picture was missing it and now draws it. No activity events: the app draws none.' % (SVC[T][2], SVC[T][5]))


def issues_frame(sid, T, kind, flip=False, narrow=False):
    s = S[sid]
    lead_old = 'Planned'
    lead_new = 'Beta' if flip else 'Planned'
    if flip:
        if kind == 'list':
            web = ('The web draws the rows with the GitHub list’s code, and IssuesPage.test.tsx “scopes the list to one tracker from the picker and says which are not connected” draws the Linear rows '
                   '(“ORB-87 · Linear · opened by mika”) against the web’s mock service; nothing has run the web against the real Linear reader. The tracker’s own state name after Open or Closed and the Sort control stay Planned.')
        else:
            web = ('IssueDetail.test.tsx “draws another tracker\'s host, between Tracker and Author” opens ORB-87 on Linear and draws its Facts, against the web’s mock service; nothing has run the web against the real Linear reader. '
                   'The tracker’s own state name stays Planned.')
    elif narrow:
        web = ('The phone layout of the issues list is tested in general (IssuesPage.test.tsx “keeps one column on a phone and moves the tracker and filters into one Filters sheet”, viewport 390 px), '
               'but no test draws Linear’s rows on a phone and the state name after the word is Planned, so this frame stays Planned.')
    else:
        web = NO_WEB_TEST % T
    new = lead_new + '. ' + svc_text(T, 'list' if kind == 'list' else 'detail') + ' ' + web

    def cap(p):
        p = sub1(p, old_read(T, lead_old), new)
        if T == 'Linear' and not narrow:
            p = sub1(p, 'Linear has no git remote, so its connection stores a team key (ORB) as the scope; the connect dialog has no field for it yet (issues-linear-connect-enter draws it, Planned).',
                     'Linear has no git remote, so a team key cannot be read from one: a connection made in the dialog stores no scope, and the service reads the key’s teams (the first 20) and lists those '
                     '(docs/issues.md, “Linear as built”); the connect dialog has no scope field (issues-linear-connect-enter draws one, Planned).')
        if kind == 'detail':
            p = sub1(p, COMMENT_OLD, comment_new(T))
            if T in ('GitLab', 'Azure DevOps'):
                old = ('The Linked pull requests card is drawn here only because %s reports one (the app hides the card when the tracker reports none, orbyn-engineering #1186; '
                       'linked pull requests are Planned for the beta).') % T
                f = SVC[T][2]
                p = sub1(p, old, ('No Linked pull requests card is drawn: %s reports no linked pull or merge request (linked_pull_requests stays empty, Planned in docs/issues.md, “%s as built”; %s %s), '
                                  'and the app hides the card when the tracker reports none (orbyn-engineering #1186). The picture drew one; it is removed.') % (T, T, f, SVC[T][4]))
        return pin_read(p)

    s = caption(s, cap)
    if flip:
        s = label(s, 'Planned', 'Beta')
        if kind == 'list':
            s = sub1(s, '<span class="sub"><span class="st planned"><i class="sd"></i>Planned</span></span>', '<span class="sub"><span class="st beta"><i class="sd"></i>Beta</span></span>')
        else:
            s = sub1(s, '<div class="acts"><span class="st planned"><i class="sd"></i>Planned</span></div></div><div class="cols">', '<div class="acts"><span class="st beta"><i class="sd"></i>Beta</span></div></div><div class="cols">')
    if kind == 'detail':
        s = add_comment_card(s)
        if T in ('GitLab', 'Azure DevOps'):
            s = drop_linked_pr_card(s)
    CHANGED[sid] = s


issues_frame('issues-gitlab-list', 'GitLab', 'list')
issues_frame('issues-gitlab-detail', 'GitLab', 'detail')
issues_frame('issues-azure-list', 'Azure DevOps', 'list')
issues_frame('issues-azure-detail', 'Azure DevOps', 'detail')
issues_frame('issues-forgejo-list', 'Forgejo', 'list')
issues_frame('issues-forgejo-detail', 'Forgejo', 'detail')
issues_frame('issues-linear-list', 'Linear', 'list', flip=True)
issues_frame('issues-linear-detail', 'Linear', 'detail', flip=True)
issues_frame('issues-linear-list-narrow', 'Linear', 'list', narrow=True)

# ---------------------------------------------------------------------------------------------- Settings > Browser profiles (pb-h10)
BP = 'BrowserProfiles.test.tsx'
OLD_A = ('Beta: the service lists, creates, clears and deletes named profiles (crates/orbyn-core browser profiles; the Browser panel’s start view already offers them on a new tab); '
         'the Settings page for them is not built yet (parity H10). Beta: Rename too; the service has no rename call yet and gets one with this page. Sample: names are examples.')
OLD_B = ('Beta: the service lists, creates, clears and deletes named profiles; the Settings page for them is not built yet (parity H10), and Engineering 1 builds it this sprint. Sample: names are examples.')
BUILT = ('Built (Beta): the page is web/src/features/settings/browser/BrowserProfiles.tsx, in the Code group after Worktrees (SettingsPage.tsx); the service lists, creates, renames, clears and deletes named profiles '
         '(crates/orbyn-core/src/browser/preview/profiles.rs; service tests rename_changes_the_stored_name_and_returns_it and a_profile_name_is_one_to_sixty_four_characters_for_create_and_rename; '
         'crates/orbynd/tests/preview.rs a_named_profile_outlives_its_tab_and_holds_one_at_a_time).')
PROFILE_CHOICE = ('The Profile choice on a new tab is drawn by the Browser panel’s start view (StartView.tsx: “None, ends with the tab”, shown only once the service lists a profile, a profile in use disabled); no web test asserts it.')

PB = {
    'pb-h10-list': ('“lists each profile with whether a tab has it open, and offers Rename, Clear and Delete”', ''),
    'pb-h10-create': ('“creates a profile with one write however fast Create is pressed, then lists it” and “cancels a new profile without a write”', PROFILE_CHOICE),
    'pb-h10-create-invalid': ('“shows the service\'s refusal of a bad name under the field, adds nothing and lets Create try again”', 'The field’s red outline is aria-invalid in the page’s stylesheet; no test checks the colour.'),
    'pb-h10-cleared': ('“asks before clearing, with Cancel as the safe default, then clears once and says so in a toast”', ''),
    'pb-h10-error': ('“says the list could not be read, never an empty list, and reads again on Try again”', ''),
    'pb-h10-clear-confirm': ('“asks before clearing, with Cancel as the safe default, then clears once and says so in a toast”', ''),
    'pb-h10-delete-confirm': ('“deletes only after confirming, and the profile leaves the list”', ''),
    'pb-h10-empty': ('“says there are no profiles yet, with New profile, rather than an empty table”', PROFILE_CHOICE),
    'pb-h10-in-use': ('“shows the service\'s answer for a profile open in a tab as a banner above the list and removes nothing”', 'The service’s sentence is in profiles.rs (“Close the tab using this profile first.”). ' + PROFILE_CHOICE),
    'pb-h10-rename': ('“renames a profile with one write on Save, then says so in a toast and the list”, “closes an unchanged name without a write or a toast, and treats extra spaces as unchanged” and '
                      '“shows the service’s refusal of a bad name in the dialog, keeps the old name and lets Save try again”', 'Service tests: orbynd tests/preview.rs a_browser_profile_rename_is_person_only_and_updates_the_stored_name; profiles.rs renaming_an_open_profile_keeps_it_in_use_and_the_folder_in_place.'),
}
for sid, (tests, extra) in PB.items():
    new = BUILT + ' Web test (' + BP + '): ' + tests + '. ' + (extra + ' ' if extra else '') + 'Sample: names are examples. ' + PIN + '.'
    s = S[sid]

    def cap(p, sid=sid, new=new):
        p = sub1(p, OLD_A, new)
        if sid == 'pb-h10-list':
            p = sub1(p, 'Rename (the service gets a rename call with this page)', 'Rename… (a dialog, pb-h10-rename)')
        if sid == 'pb-h10-rename':
            p = sub1(p, 'Rename turns the name into a field with Save and Cancel. The folder, cookies and history stay; only the name changes, and a profile that is open in a tab can be renamed because nothing on disk moves. '
                        'The service lists, creates, clears and deletes profiles today and gets a rename call with this page. The name rule is the same as for a new profile.',
                     'Rename… opens a dialog, “Rename the profile Work?”, with the name in a field (selected) and Cancel and Save; Enter saves and Escape cancels. The folder, cookies and history stay; only the name changes, '
                     'and a profile that is open in a tab can be renamed because nothing on disk moves. A name that is unchanged once trimmed closes the dialog without a write. After Save a toast says '
                     '“Renamed the profile Work to Work account.” The name rule is the same as for a new profile, and a refusal shows in the dialog.')
        return p
    s = caption(s, cap)
    n = s.count('<span class="ghost sm" role="button">Rename</span>')
    if sid not in ('pb-h10-error', 'pb-h10-empty'):
        assert n >= 1, (sid, n)
    s = s.replace('<span class="ghost sm" role="button">Rename</span>', '<span class="ghost sm" role="button">Rename…</span>')
    CHANGED[sid] = s

# the rename frame: a dialog on the list (the app's RenameDialog), not an inline row
cc = S['pb-h10-clear-confirm']
rn = CHANGED['pb-h10-rename']
SPLIT = '<div class="stage">'
assert cc.count(SPLIT) == 1 and rn.count(SPLIT) == 1
cc_stage, rn_stage = cc[cc.index(SPLIT):], rn[rn.index(SPLIT):]
assert cc_stage[:cc_stage.index('<div class="tbl">')] == rn_stage[:rn_stage.index('<div class="tbl">')], 'stage chrome differs'
DLG_OLD = ('<div class="scrim"><div class="dlg" style="width:460px"><h4>Clear the profile Work?</h4><p>Its cookies, storage and history are removed, so you will be signed out of the sites it kept. '
           'The profile and its name stay. This can’t be undone.</p><div class="acts"><span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="danger">Clear profile</span></div></div></div>')
DLG_NEW = ('<div class="scrim"><div class="dlg" style="width:460px"><h4>Rename the profile Work?</h4><div class="field" style="color:var(--t1);outline:2px solid var(--t1);outline-offset:1px">Work account</div>'
           '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Save</span></div></div></div>')
new_stage = sub1(cc_stage, DLG_OLD, DLG_NEW)
head = rn[:rn.index(SPLIT)]
CHANGED['pb-h10-rename'] = head + new_stage

s = S['pb-h10-list-narrow']


def cap_narrow(p):
    p = sub1(p, 'Beta. The Browser page in a 560 px window.', 'Planned for layout. The Browser page in a 560 px window.')
    p = sub1(p, OLD_B, BUILT + ' The one-row layout is the stylesheet’s container query (browserProfiles.css, max-width 520px); no test measures a width (jsdom), '
                       'so the layout is Planned; the list itself is tested (' + BP + ' “lists each profile with whether a tab has it open, and offers Rename, Clear and Delete”). Sample: names are examples. ' + PIN + '.')
    return p


s = caption(s, cap_narrow)
s = label(s, 'Beta', 'Planned')
assert s.count('<span class="ghost sm" role="button">Rename</span>') == 3
s = s.replace('<span class="ghost sm" role="button">Rename</span>', '<span class="ghost sm" role="button">Rename…</span>')
CHANGED['pb-h10-list-narrow'] = s

# ---------------------------------------------------------------------------------------------- terminal, phone list, closed date
s = S['x-term-ended']
s = caption(s, lambda p: sub1(p,
    'the tab keeps its output and offers a restart. Nothing closes by itself. No time is shown after Ended (the service gives none). Restart <span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span> is not built yet: today the tab keeps its output and Close tab ends it.</p>',
    'the tab keeps its output and offers Close tab (TerminalDrawerBody.test.tsx “keeps the output of a process that ended and offers Close tab”). Nothing closes by itself. No time is shown after Ended (the service gives none). '
    'Restart <span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span> is not built: the app draws no Restart, and the picture marks it. ' + PIN + '.</p>'))
CHANGED['x-term-ended'] = s

s = S['t3gap-issues-phone']
s = caption(s, lambda p: sub1(sub1(p, 'Beta: Engineering 4 builds the backend and Engineering 1 the interface this sprint.',
    'Built: IssuesPage.test.tsx “keeps one column on a phone and moves the tracker and filters into one Filters sheet” (viewport 390 px); the service reads the lists (docs/issues.md). ' + PIN + '.'),
    'App check (app f8ca450e4):', 'App check (app f8ca450e4, re-read at b253ab1e7: unchanged):'))
CHANGED['t3gap-issues-phone'] = s

s = S['t3gap-issue-closed-date-detail']
s = caption(s, lambda p: sub1(sub1(p, 'Beta: Engineering 4 builds the backend and Engineering 1 the interface.',
    'Built: the Closed row is drawn only for a closed issue that has a date (IssueDetail.test.tsx “shows Opened under the facts, and a Closed row with its date only for a closed issue that has one”, '
    '“draws no Closed row for a closed issue the tracker gives no date for”, “draws no Closed row for an open issue even when the tracker sends a date”). ' + PIN + '.'),
    'App check (app f8ca450e4): the page draws no activity events and no box to comment; they are kept here as the target and marked Planned. The comments themselves are built, as plain entries after the description.',
    'App check (app f8ca450e4, re-read at b253ab1e7): the page draws no activity events (kept here as the target and marked Planned) and draws a comment box under the comments (added to the picture; see issues-detail-built). '
    'The comments themselves are built, as plain entries after the description.'))
s = add_comment_card(s)
CHANGED['t3gap-issue-closed-date-detail'] = s

# ---------------------------------------------------------------------------------------------- assemble
out = src
for sid, new in CHANGED.items():
    m = sec(out, sid)
    out = out[:m.start()] + new + out[m.end():]
TOC = [('<a href="#issues-linear-list">Linear: issues list (Planned)</a>', '<a href="#issues-linear-list">Linear: issues list (Beta)</a>'),
       ('<a href="#issues-linear-detail">Linear: issue detail (Planned)</a>', '<a href="#issues-linear-detail">Linear: issue detail (Beta)</a>')]
for o, n in TOC:
    out = sub1(out, o, n)


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack, self.bad = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.bad.append(('extra', tag))
        elif self.stack[-1] != tag:
            self.bad.append(('mismatch', tag, self.stack[-1]))
        else:
            self.stack.pop()


def imbalance(text):
    p = Balance()
    p.feed(text)
    p.close()
    return len(p.bad), len(p.stack)


def sections(text):
    return {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', text, re.S)}


def outside(text):
    return re.sub(r'\s+', '', re.sub(r'<section id="[^"]+">.*?</section>', '', text, flags=re.S))


assert imbalance(out) == imbalance(src) == (0, 0), (imbalance(out), imbalance(src))
a, b = sections(src), sections(out)
assert list(a) == list(b)
assert sorted(i for i in a if a[i] != b[i]) == sorted(CHANGED), sorted(set(CHANGED) ^ {i for i in a if a[i] != b[i]})
assert len(CHANGED) == 23, len(CHANGED)
expect_outside = outside(src)
for o, n in TOC:
    expect_outside = expect_outside.replace(re.sub(r'\s+', '', o), re.sub(r'\s+', '', n))
assert outside(out) == expect_outside, 'bytes outside the changed sections differ'
for i in CHANGED:
    assert imbalance(b[i]) == (0, 0), i
# claim checks
for i in ('issues-gitlab-list', 'issues-gitlab-detail', 'issues-azure-list', 'issues-azure-detail', 'issues-forgejo-list', 'issues-forgejo-detail', 'issues-linear-list', 'issues-linear-detail', 'issues-linear-list-narrow'):
    cap = re.search(r'<p>.*?</p>', b[i], re.S).group(0)
    assert 'is not built' not in cap and 'arrives in a later update' not in cap and 'Service built and tested' in cap, i
for i in ('issues-gitlab-detail', 'issues-azure-detail'):
    assert 'Linked pull requests ·' not in b[i] and 'aria-label="Comment"' in b[i], i
for i in ('issues-forgejo-detail', 'issues-linear-detail', 'issues-gitlab-detail', 'issues-azure-detail', 't3gap-issue-closed-date-detail'):
    assert b[i].count('aria-label="Comment"') == 1 and 'No comment box' not in b[i], i
assert re.search(r'sbb-label">Beta', b['issues-linear-list']) and re.search(r'sbb-label">Beta', b['issues-linear-detail'])
assert re.search(r'sbb-label">Planned', b['issues-linear-list-narrow']) and re.search(r'sbb-label">Planned', b['pb-h10-list-narrow'])
for i in PB:
    cap = re.search(r'<p>.*?</p>', b[i], re.S).group(0)
    assert 'not built yet' not in cap and 'no rename call yet' not in cap and 'Built (Beta)' in cap, i
assert 'Rename the profile Work?' in b['pb-h10-rename'] and 'Work account</span><span' not in b['pb-h10-rename'][b['pb-h10-rename'].index('<div class="stage">'):]
assert 'offers a restart' not in b['x-term-ended']
assert 'Engineering 4 builds' not in b['t3gap-issues-phone'] and 'no box to comment' not in b['t3gap-issue-closed-date-detail']

open(arg('--out') or P, 'w', encoding='utf-8').write(out)
print('changed (%d): %s' % (len(CHANGED), ', '.join(CHANGED)))
