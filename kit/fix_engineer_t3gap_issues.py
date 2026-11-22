#!/usr/bin/env python3
"""Engineer page: the t3gap-issues-* / t3gap-issue-* frames and the issues-* frames of pass 75 corrected against the app code (read only, app main f8ca450e4).

Rule (lead ruling): nothing is deleted that the code lacks; what the code does not do carries a Planned pill and the target stays visible; frames for what the code really draws are Beta.

What the code draws (web features/issues/*, docs/issues.md, orbyn-contracts issues.rs, orbyn-core issues/*):
- The list is ONE flat list: columns Title and tracker, Labels, State, Assignees, Updated. The tracker sits in the second line of the row (#412 · GitHub · opened by riley, + closed N days ago).
  No section per tracker, no comment-count column. State is Open, Closed or Closed as not planned (GitHub reports the reason); the tracker's own state name is not drawn (only the state menu would). Sort is Planned.
  One Load more row after the last issue of the whole list. When the whole read fails: "Can’t reach {the tracker | name}" / "{...} did not answer." (nothing per tracker).
- The service answers IssueList.failed = [{tracker, message}] (service's own words, e.g. "GitHub did not answer.", "GitHub asked us to slow down. Try again in a minute."); the page ignores it: Planned.
- Scope: for GitHub from the projects' remotes (built). For GitLab, Forgejo, Azure DevOps docs/issues.md says the same when the remote host matches the connection; Linear has no remote, so a team key is stored (connect body
  {host?, scope?, token?}). The connect dialog in the app has no scope field: the team key field is Planned. Reading the four other trackers is not merged: Planned.
- Detail page: description, Linked pull requests card (always, with "No pull request is linked to this issue." when empty), the comments as plain entries (first 50, oldest first), Facts (State with a Planned note, Tracker, Author,
  Assignees and Labels with Planned editors, Opened, Closed, Updated), Linked threads. No activity events, no comment box, no comment count.

Idempotent: a second run prints "already applied". `--out PATH` writes to PATH and leaves the artifact alone. Counts are asserted; bytes outside the changed sections, TOC links and the screen count are asserted identical."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

NEW_BETA = ['issues-list-built', 'issues-list-built-more', 'issues-detail-built']
NEW_PLANNED = ['issues-linear-connect-team-key', 'issues-list-failed-github', 'issues-list-failed-gitlab', 'issues-list-failed-azure', 'issues-list-failed-forgejo', 'issues-list-failed-linear',
               'issues-list-add-project']
NEW = NEW_BETA + NEW_PLANNED
assert len(NEW) == 10

if 'id="issues-list-built"' in out:
    assert all(('id="%s"' % n) in out for n in NEW)
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('id="%s"' % n) in out for n in NEW)

# frames rebuilt in place under their own ids (pass 75 generators, now with state names and the corrected facts)
REBUILD = ['issues-gitlab-list', 'issues-gitlab-detail', 'issues-azure-list', 'issues-azure-detail', 'issues-forgejo-list', 'issues-forgejo-detail', 'issues-linear-list', 'issues-linear-detail',
           'issues-linear-list-narrow', 'issues-gitlab-not-readable']
# list frames with a section per tracker and the comment-count column: relabelled Planned
LIST_PLANNED = ['t3gap-issues-list', 't3gap-issues-list-all', 't3gap-issues-paging-more', 't3gap-issues-paging-loading', 't3gap-issues-paging-last', 't3gap-issues-paging-error',
                't3gap-issues-list-tracker-menu', 't3gap-issues-list-filters', 't3gap-issues-list-filtered', 't3gap-issues-empty', 't3gap-issues-no-match', 't3gap-issue-closed-date']
# those with the comment-count header cell (grid of 7 columns)
COUNT_COL = ['t3gap-issues-list', 't3gap-issues-list-all', 't3gap-issues-paging-more', 't3gap-issues-paging-loading', 't3gap-issues-paging-last', 't3gap-issues-paging-error',
             't3gap-issues-list-tracker-menu', 't3gap-issues-list-filters', 't3gap-issues-list-filtered', 't3gap-issues-loading', 't3gap-issue-closed-date']
# detail frames with the activity feed (and, in seven of them, the comment box)
ACTIVITY = ['t3gap-issue-detail', 't3gap-issue-detail-closed', 't3gap-issue-detail-no-thread', 't3gap-issue-detail-state-menu', 't3gap-issue-start-thread', 't3gap-issue-chip-link',
            't3gap-issue-chip-link-error', 't3gap-issue-closed-date-detail', 't3gap-issue-closed-date-not-planned']
COMMENT_BOX = ['t3gap-issue-detail', 't3gap-issue-detail-closed', 't3gap-issue-detail-no-thread', 't3gap-issue-detail-state-menu', 't3gap-issue-start-thread', 't3gap-issue-chip-link',
               't3gap-issue-chip-link-error']
# small frames that draw a comment count in rows: caption only
COUNT_ONLY = ['t3gap-issues-paging-phone', 't3gap-issues-phone', 't3gap-issue-closed-date-phone', 't3gap-issue-chip-one', 't3gap-issue-chip-multiple', 't3gap-issue-chip-phone',
              't3gap-thread-link-issue-picker', 't3gap-thread-link-issue-narrow']
CONNECT_OTHER = ['issues-gitlab-connect-replace', 'issues-gitlab-connect-refused-address', 'issues-azure-connect-address-required', 'issues-azure-connect-narrow',
                 'issues-forgejo-connect-keychain-unavailable', 'issues-forgejo-connect-remove']
HOST_WORDS = ['t3gap-issues-not-connected', 't3gap-tracker-token-enter', 't3gap-tracker-token-enter-forgejo', 't3gap-tracker-token-enter-azure', 't3gap-tracker-token-rejected',
              't3gap-tracker-host-unreachable']


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:90], text.count(old))
    return text.replace(old, new)


def balanced_div(t, start):
    assert t.startswith('<div', start), t[start:start + 40]
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


def stage_of(sid):
    s = sec(src, sid).group(0)
    a = s.index('<div class="stage">') + len('<div class="stage">')
    return s[a:balanced_div(s, a)]


n_before = len(re.findall(r'<section id=', src))


def svg(i, extra=''):
    return '<svg class="ic sm" aria-hidden="true"%s><use href="#%s"/></svg>' % (extra, i)


def frame(sid, title, label, caption, body):
    return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p><div class="stage">%s</div></section>' % (sid, title, label, caption, body)


def pill(extra=''):
    return '<span class="st planned"%s><i class="sd"></i>Planned</span>' % extra


SAMPLE = ' Every name, number and label in the frame is a sample.'
CODE = ' Read against the app code (read only, app main f8ca450e4): web features/issues, docs/issues.md, orbyn-contracts issues.rs, orbyn-core issues.'
NAMES = {'GL': 'GitLab', 'AZ': 'Azure DevOps', 'FJ': 'Forgejo', 'LN': 'Linear', 'GH': 'GitHub'}
SIDS = {'GL': 'gitlab', 'AZ': 'azure', 'FJ': 'forgejo', 'LN': 'linear'}

# ---------------------------------------------------------------- list pieces (from t3gap-issues-list)
LIST = stage_of('t3gap-issues-list')
LA = LIST.index('<div class="ph bar">')
LB = LIST.index('<div class="pad"')
LEND = LIST.index('</main>')
assert LIST.count('<div class="ph bar">') == 1 and LIST.count('<div class="pad"') == 1 and LIST.count('</main>') == 1
HEAD0 = LIST[LA:LB]
TABS0 = '<span class="pill on">Open · 6</span><span class="pill">Closed · 14</span><span class="pill">All</span>'
SEL0 = '<span class="pl" style="background:var(--sel);color:var(--t1)">·</span>&nbsp;All trackers'
once(HEAD0, TABS0, '')
once(HEAD0, SEL0, '')


def head(planned, tabs, upd=True):
    """The page bar and toolbar of the list. planned: the frame is Planned (Planned pill in the bar, no 'Updated' line)."""
    h = HEAD0
    if planned:
        h = once(h, '<span class="st beta"><i class="sd"></i>Beta</span>', '<span class="st planned"><i class="sd"></i>Planned</span>')
    if planned or not upd:
        h = once(h, '<span class="upd">Updated 2 min ago</span>', '')
    o, c, a = tabs
    h = once(h, TABS0, '<span class="pill%s">Open · %s</span><span class="pill%s">Closed · %s</span><span class="pill%s">All</span>' % (
        ' on' if a == 'open' else '', o, ' on' if a == 'closed' else '', c, ' on' if a == 'all' else ''))
    return h


def dot(n):
    return 'var(--c%d)' % n


def lab(name, c):
    return '<span class="pillx" style="height:20px;padding:0 8px;gap:5px"><i style="width:7px;height:7px;border-radius:50%%;background:%s;flex:none"></i>%s</span>' % (dot(c), name)


NP_GLYPH = '<svg class="ic sm" aria-hidden="true" style="color:var(--t3)" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M6.5 17.5l11-11"/></svg>'


def state(kind, name=''):
    """kind: open | closed | np (closed as not planned). name: the tracker's own state name, drawn as plain text after the word (Planned)."""
    if kind == 'open':
        ic, word, col = svg('i-rec'), 'Open', ''
    elif kind == 'closed':
        ic, word, col = svg('i-ok', ' style="color:var(--t3)"'), 'Closed', 'color:var(--t2);'
    else:
        ic, word, col = NP_GLYPH, 'Closed as not planned', 'color:var(--t2);'
    nm = ' <span class="t3">· %s</span>' % name if name else ''
    return '<span style="display:inline-flex;align-items:center;gap:6px;%swhite-space:nowrap">%s %s%s</span>' % (col, ic, word, nm)


def people(*ps):
    if not ps:
        return '<span class="t3" style="font-size:12px">None</span>'
    return '<span class="avs">%s</span>' % ''.join('<span class="av2" style="background:var(--c%d)">%s</span>' % (c, i) for i, c in ps)


COLS = 'grid-template-columns:minmax(0,1fr) 150px 190px 72px 48px'


def irow(name, key, title, by, labels, kind, ppl, age, closed_words='', sname=''):
    sub = '%s · %s · opened by %s%s' % (key, name, by, (' · ' + closed_words) if closed_words else '')
    return ('<div class="tr" style="%s"><span style="display:block;min-width:0"><b style="font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;display:block%s">%s</b>'
            '<span class="t3" style="font-size:12px;display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">%s</span></span>'
            '<span style="display:flex;gap:4px;align-items:center;min-width:0;overflow:hidden">%s</span><span>%s</span><span>%s</span><span><span class="t3">%s</span></span></div>'
            % (COLS, ';color:var(--t3)' if kind != 'open' else '', title, sub, ''.join(lab(n, c) for n, c in labels), state(kind, sname), ppl, age))


def table(rows, extra_top='', extra_bottom=''):
    th = '<div class="tbl"><div class="tr h" style="%s"><span>Title and tracker</span><span>Labels</span><span>State</span><span>Assignees</span><span>Updated</span></div>%s</div>' % (COLS, ''.join(rows))
    return '<div class="pad" style="padding-top:0">' + extra_top + th + extra_bottom + '</div>'


def list_page(hd, body, tail=''):
    return LIST[:LA] + hd + body + tail + '</div>' + LIST[LEND:]


def note_row(icon, who, text, extra=''):
    return ('<div class="banner" style="margin:10px 0 4px;border-radius:10px" role="status">%s<div style="flex:1;min-width:0"><b style="font-weight:500">%s</b> %s</div>%s</div>' % (icon, who, text, extra))


# ---------------------------------------------------------------- Beta: the list as built (GitHub)
GH_ROWS = [
    ('#412', 'Login sends people back to /home', 'riley', [('bug', 4), ('auth', 1)], 'open', people(('RC', 1)), '4m', ''),
    ('#409', 'Project icon picker is not reachable by keyboard', 'mika', [('a11y', 3), ('design', 2)], 'open', people(('MK', 2)), '2h', ''),
    ('#405', 'Usage cost filters reset on reload', 'sam', [('bug', 4)], 'open', people(), '1d', ''),
    ('#391', 'Settings rows jump when a scope changes', 'mika', [('bug', 4)], 'closed', people(('RC', 1)), '5d', 'closed 5 days ago'),
    ('#388', 'Build for Windows on ARM', 'sam', [('feature', 3)], 'np', people(), '9d', 'closed 9 days ago'),
]
new_html = {}
rows = [irow('GitHub', k, t, b, lb, kd, pp, ag, cw) for k, t, b, lb, kd, pp, ag, cw in GH_ROWS]
BUILT_TAIL = ' Every name, number and label in the frame is a sample. Sort is Planned in the app (the pill after it); the list is newest update first.'
new_html['issues-list-built'] = frame(
    'issues-list-built', 'Issues: the list as the app draws it', 'Beta',
    'Beta. One flat list for every connected tracker: columns Title and tracker, Labels, State, Assignees, Updated. The tracker is the second line of the row (#412 · GitHub · opened by riley, plus “closed 5 days ago” on a closed issue); '
    'there is no section per tracker and no comment-count column. The state is a shape and a word: Open, Closed, or Closed as not planned (GitHub reports the reason). The tracker’s own state name is not drawn (Planned, see the Linear and Azure DevOps list frames). '
    'Opening a row opens Issue detail.' + CODE + BUILT_TAIL,
    list_page(head(False, (3, 2, 'all'), upd=True), table(rows)))
new_html['issues-list-built-more'] = frame(
    'issues-list-built-more', 'Issues: Load more as the app draws it', 'Beta',
    'Beta. When any tracker has more, one Load more row follows the last issue of the whole list (not one per tracker). One click asks for the next page; while it loads the button is busy and a second click does nothing. '
    'When a page fails, the service’s words sit beside the button and the button is the retry.' + CODE + BUILT_TAIL,
    list_page(head(False, (3, 12, 'open')), table(rows[:3], '', '<div style="display:flex;align-items:center;gap:12px;padding:10px 4px"><span class="ghost sm" role="button">Load more</span>'
              '<span class="t3" style="font-size:12.5px" role="alert">Couldn’t load more. GitHub did not answer.</span></div>')))

# ---------------------------------------------------------------- Planned: a tracker that fails in the list's failed entry, and one with no scope
FAIL_ROWS = [  # (code, service message). GitHub's words are the app's own (orbyn-core issues/github.rs); the other four are samples of the same shape.
    ('GH', 'GitHub asked us to slow down. Try again in a minute.', 'A rate-limited tracker is not a screen of its own: its failed row carries the retry time in the sentence, as the service gives it (GitHub’s own words).'),
    ('GL', 'GitLab did not answer.', 'GitLab’s reader is not merged, so the words are a sample of the shape (the service writes “X did not answer.”).'),
    ('AZ', 'Azure DevOps refused access to this project.', 'Azure DevOps’s reader is not merged, so the words are a sample of the shape (the service writes “X refused access to this repository.” for GitHub).'),
    ('FJ', 'Forgejo did not answer.', 'Forgejo’s reader is not merged, so the words are a sample of the shape.'),
    ('LN', 'Linear asked us to slow down. Try again in 4 minutes.', 'Linear’s reader is not merged: the retry time in the sentence is a sample of a rate-limited failure.'),
]
OTHER_ROWS = {  # rows still listed from the tracker that answered
    'GH': ('Linear', 'ORB-87', 'Show Issues next to Pull requests', 'riley', [('design', 2)], people(('MK', 2)), '3h', 'In Progress'),
    'GL': ('GitHub', '#412', 'Login sends people back to /home', 'riley', [('bug', 4), ('auth', 1)], people(('RC', 1)), '4m', ''),
    'AZ': ('GitHub', '#409', 'Project icon picker is not reachable by keyboard', 'mika', [('a11y', 3), ('design', 2)], people(('MK', 2)), '2h', ''),
    'FJ': ('GitHub', '#405', 'Usage cost filters reset on reload', 'sam', [('bug', 4)], people(), '1d', ''),
    'LN': ('GitHub', '#398', 'Calendar feed token should expire', 'sam', [('security', 1)], people(('SR', 2), ('RC', 1)), '2d', ''),
}
for code, msg, why in FAIL_ROWS:
    n = NAMES[code]
    nm, k, t, b, lb, pp, ag, sn = OTHER_ROWS[code]
    sid = 'issues-list-failed-%s' % (SIDS.get(code) or 'github')
    banner = note_row(svg('i-alert', ' style="color:var(--red)"'), '%s can’t be reached:' % n, msg, pill(' style="margin-left:0"'))
    new_html[sid] = frame(
        sid, '%s: can’t be reached, in the list' % n, 'Planned',
        'Planned. The service answers the list with IssueList.failed = [{tracker, message}] when one tracker fails while others answer, with its own message. The app ignores it and draws only the trackers that answered; '
        'this is the row it should draw: “%s can’t be reached: followed by the service’s message”, above the issues the other tracker returned, instead of a list that is silently short. %s '
        'The page’s whole-read failure (nothing answered) is the existing Can’t reach block (t3gap-issues-error).' % (n, why) + CODE + SAMPLE,
        list_page(head(True, (2, 1, 'open')), table([irow(nm, k, t, b, lb, 'open', pp, ag, '', sn)], banner)))

NO_SCOPE = [note_row(svg('i-plug'), 'GitLab:', 'Add the project to read its issues.', pill(' style="margin-left:0"')),
            note_row(svg('i-plug'), 'Linear:', 'Add the project to read its issues.', pill(' style="margin-left:0"'))]
new_html['issues-list-add-project'] = frame(
    'issues-list-add-project', 'Issues: a tracker with nothing to read', 'Planned',
    'Planned. The scope a tracker is read in comes from the project’s git remote when the remote’s host matches the connection (GitLab, Forgejo, Azure DevOps), or from a scope stored with the connection (Linear has no remote: its team key). '
    'With no remote and no scope the tracker reads nothing and the page says “Add the project to read its issues.” on that tracker’s row. The app has only GitHub’s remote scope today and draws nothing for this case.' + CODE + SAMPLE,
    list_page(head(True, (2, 1, 'open')), table([irow('GitHub', '#412', 'Login sends people back to /home', 'riley', [('bug', 4), ('auth', 1)], 'open', people(('RC', 1)), '4m'),
                                                   irow('GitHub', '#409', 'Project icon picker is not reachable by keyboard', 'mika', [('a11y', 3), ('design', 2)], 'open', people(('MK', 2)), '2h')],
                                                  ''.join(NO_SCOPE))))

# ---------------------------------------------------------------- Planned reading frames of pass 75, rebuilt in place with state names
DATA = {
    'GL': dict(name='GitLab', scope='orbyn/web', rows=[
        ('#31', 'Search box loses focus after a filter', 'riley', [('bug', 4), ('ux', 2)], 'open', people(('RC', 1)), '4m', '', ''),
        ('#29', 'Diff gutter is too dim in the dark theme', 'mika', [('a11y', 3)], 'open', people(), '2h', '', ''),
        ('#24', 'Export the usage table as CSV', 'sam', [('feature', 1)], 'closed', people(('SR', 2), ('RC', 1)), '3d', 'closed 3 days ago', '')]),
    'AZ': dict(name='Azure DevOps', scope='Platform', rows=[
        ('#2041', 'Build agent loses its workspace on restart', 'jo', [('infra', 3)], 'open', people(('JO', 2)), '1h', '', 'Active'),
        ('#2038', 'Sign-in returns 500 for single sign-on users', 'riley', [('bug', 4), ('auth', 1)], 'open', people(), '5h', '', 'New'),
        ('#2012', 'Rename the release pipeline', 'sam', [('chore', 2)], 'closed', people(('SR', 2)), '6d', 'closed 6 days ago', 'Resolved')]),
    'FJ': dict(name='Forgejo', scope='orbyn/orbyn-docs', rows=[
        ('#58', 'Typo on the install page', 'mika', [('docs', 2)], 'open', people(), '30m', '', ''),
        ('#55', 'Add a page about keychain tokens', 'sam', [('docs', 2), ('newcomer', 3)], 'open', people(('MK', 2)), '1d', '', ''),
        ('#50', 'Broken link in the changelog', 'riley', [('docs', 2)], 'closed', people(('RC', 1)), '4d', 'closed 4 days ago', '')]),
    'LN': dict(name='Linear', scope='ORB', rows=[
        ('ORB-87', 'Show Issues next to Pull requests', 'riley', [('design', 2)], 'open', people(('MK', 2)), '3h', '', 'In Progress'),
        ('ORB-91', 'Icon picker search is slow', 'mika', [('perf', 3)], 'open', people(), '2d', '', 'Todo'),
        ('ORB-80', 'Retire the old planner export', 'sam', [('cleanup', 1)], 'closed', people(('SR', 2)), '5d', 'closed 5 days ago', 'Done')]),
}
SCOPE_WORDS = {
    'GL': 'The scope is the project path (orbyn/web), taken from the project’s git remote when its host matches the connection (gitlab.com); the app has no scope field in the connect dialog.',
    'AZ': 'The scope is the project inside the organisation (Platform), taken from the project’s git remote when its host matches the connection; the app has no scope field in the connect dialog.',
    'FJ': 'The scope is owner/repo, taken from the project’s git remote when its host matches the connection; the app has no scope field in the connect dialog.',
    'LN': 'Linear has no git remote, so its connection stores a team key (ORB) as the scope; the connect dialog has no field for it yet (issues-linear-connect-enter draws it, Planned).'}
STATE_WORDS = {'GL': ' GitLab’s states are Open and Closed, so the row says only that.', 'FJ': ' Forgejo’s states are Open and Closed, so the row says only that.',
               'AZ': ' Azure DevOps’s own state name (Active, New, Resolved) follows the word Open or Closed as plain text.', 'LN': ' Linear’s own state name (In Progress, Todo, Done) follows the word Open or Closed as plain text.'}


def list_note(name):
    return ('Planned. Reading %s issues is not built: the service answers “Reading %s issues arrives in a later update.” (issue_source), so the list is drawn from the contract (docs/issues.md, issues.rs) with the GitHub list’s rows. ' % (name, name))


ROW_WORDS = (' A row has the title, the key and tracker with who opened it (and “closed N days ago” on a closed issue), up to three labels, the state as a shape and a word (Open or Closed; the tracker’s own state name after it is Planned: '
             'the app shows Open or Closed only), the assignees and the age. No comment count and no section per tracker, as in the app.')

for code in ['GL', 'AZ', 'FJ', 'LN']:
    d = DATA[code]
    rows = [irow(d['name'], k, t, b, lb, kd, pp, ag, cw, sn) for k, t, b, lb, kd, pp, ag, cw, sn in d['rows']]
    hd = head(True, (2, 1, 'all')).replace(SEL0, '')  # placeholder, replaced below
    hd = head(True, (2, 1, 'all'))
    hd = once(hd, '<span class="pl" style="background:var(--sel);color:var(--t1)">·</span>&nbsp;All trackers', '<span class="pl" style="background:var(--sel);color:var(--t1)">%s</span>&nbsp;%s' % (code, d['name']))
    hd = once(hd, 'aria-label="Filter by tracker"', 'aria-label="Tracker: %s"' % d['name'])
    sid = 'issues-%s-list' % SIDS[code]
    new_html[sid] = frame(sid, '%s: issues list' % d['name'], 'Planned',
                          list_note(d['name']) + SCOPE_WORDS[code] + ROW_WORDS + STATE_WORDS.get(code, '') + (' GitLab, Azure DevOps, Forgejo and Linear report no “not planned” close reason in the contract, so a closed issue is plain Closed.' if code != 'GL' else ' GitLab reports no “not planned” close reason, so a closed issue is plain Closed.') + CODE + SAMPLE,
                          list_page(hd, table(rows)))

BLOCK = ('<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 28px 80px"><span style="color:var(--t3)">%s</span>'
         '<b style="font-weight:500;font-size:15px;color:var(--t1)">GitLab issues are not available yet</b><span class="t3" style="max-width:460px">Reading GitLab issues arrives in a later update. Your token is saved and is not used for anything else.</span>'
         '<div style="display:flex;gap:6px;margin-top:6px"><span class="ghost">Manage trackers in Settings</span></div></div>' % svg('i-plug'))
HEAD_NR = head(True, ('–', '–', 'all'))
HEAD_NR = once(HEAD_NR, '<span class="pl" style="background:var(--sel);color:var(--t1)">·</span>&nbsp;All trackers', '<span class="pl" style="background:var(--sel);color:var(--t1)">GL</span>&nbsp;GitLab')
HEAD_NR = once(HEAD_NR, 'aria-label="Filter by tracker"', 'aria-label="Tracker: GitLab"')
old_nr = sec(src, 'issues-gitlab-not-readable').group(0)
cap_nr = re.search(r'<p>(.*?)</p>', old_nr, re.S).group(1)
new_html['issues-gitlab-not-readable'] = frame(
    'issues-gitlab-not-readable', 'GitLab: connected, issues cannot be read yet', 'Planned',
    cap_nr + ' The service puts this sentence in the list’s failed entry; the row it should draw is the one in issues-list-failed-gitlab (“GitLab can’t be reached:” followed by the service’s message), and with nothing else to show this block stays.',
    LIST[:LA] + HEAD_NR + BLOCK + '</div>' + LIST[LEND:])

# detail
DET = stage_of('t3gap-issue-detail')
DA = DET.index('<div class="ph bar">')
DEND = DET.index('</main>')
assert DET.count('<div class="ph bar">') == 1 and DET.count('</main>') == 1

DD = {
    'GL': dict(key='#31', title='Search box loses focus after a filter', scope='orbyn/web', by=('riley', 'RC', 1), labels=[('bug', 4), ('ux', 2)], assign=[('RC', 1)], opened='2 days ago', updated='4 min ago', sname='',
               body=['Type in the search box, then open Filters and press Apply: focus lands on the page, not on the box.', 'Expected: the box keeps focus.'],
               comments=[('sam', 'SR', 2, '1 day ago', 'Reproduced on 1.4. The filter panel returns focus to the body.')],
               pr=('Keep focus in the search box after Apply', '#57', 'orbyn/web')),
    'AZ': dict(key='#2041', title='Build agent loses its workspace on restart', scope='Platform', by=('jo', 'JO', 2), labels=[('infra', 3)], assign=[('JO', 2)], opened='1 day ago', updated='1 hour ago', sname='Active',
               body=['After the agent service restarts, the first job starts with an empty workspace and re-clones the repository.', 'Expected: the workspace is kept.'],
               comments=[('riley', 'RC', 1, '3 hours ago', 'The cleanup task runs before the service reports ready.')],
               pr=('Run the workspace cleanup after the agent is ready', '#318', 'Platform/agent')),
    'FJ': dict(key='#55', title='Add a page about keychain tokens', scope='orbyn/orbyn-docs', by=('sam', 'SR', 2), labels=[('docs', 2), ('newcomer', 3)], assign=[('MK', 2)], opened='3 days ago', updated='1 day ago', sname='',
               body=['The docs say tokens are kept in the keychain but not which ones or how to replace one.', 'A short page with the steps would help.'],
               comments=[('mika', 'MK', 2, '1 day ago', 'I can take this one.')], pr=None),
    'LN': dict(key='ORB-87', title='Show Issues next to Pull requests', scope='ORB', by=('riley', 'RC', 1), labels=[('design', 2)], assign=[('MK', 2)], opened='2 days ago', updated='3 hours ago', sname='In Progress',
               body=['Issues sit in their own page. People move between Pull requests and Issues all day, so the two should be neighbours in the bar.', 'Expected: Issues directly under Pull requests.'],
               comments=[('mika', 'MK', 2, '3 hours ago', 'Agreed. Draft is in the design file.')], pr=None),
}


def entry_head(c, ini, who, when, extra=''):
    return '<div style="display:flex;align-items:center;gap:8px"><span class="av2" style="background:var(--c%d)">%s</span><b style="font-weight:500">%s</b><span class="t3" style="font-size:12px">%s</span>%s</div>' % (c, ini, who, when, extra)


def detail_body(name, d, planned, edit_pills, pr_html, thread_html):
    ph = '<div class="ph bar"><h3>%s</h3><span class="sub">%s · %s · %s</span><div class="acts">%s</div></div>' % (
        d['title'], d['key'], name, d['scope'], pill() if planned else '')
    ent = ('<div class="card" style="gap:8px">%s%s</div>' % (entry_head(d['by'][2], d['by'][1], d['by'][0], 'opened ' + d['opened'], ('<span style="margin-left:auto">%s</span>' % pill()) if edit_pills else ''),
                                                            ''.join('<span class="t2">%s</span>' % t for t in d['body'])))
    cm = ''.join('<div class="card" style="gap:6px">%s<span class="t2">%s</span></div>' % (entry_head(c, i, w, t), x) for w, i, c, t, x in d['comments'])
    acts = '<div style="display:flex;gap:8px;align-items:center"><span class="ghost" role="button">%s Open on %s</span><span class="btn" role="button">Start a thread</span></div>' % (svg('i-share'), name)
    left = '<div class="blk" style="gap:12px">%s%s%s%s</div>' % (acts, ent, pr_html, cm)
    nm = (' <span class="t3">· %s</span>' % d['sname']) if d['sname'] else ''
    ep = pill() if edit_pills else ''
    facts = ('<div class="card" style="gap:2px"><div class="kv"><span>State</span><b><span style="display:inline-flex;align-items:center;gap:8px" aria-label="Issue state, Open">%s Open%s%s</span></b></div>'
             '<div class="kv"><span>Tracker</span><b>%s</b></div><div class="kv"><span>Author</span><b>%s</b></div>'
             '<div class="kv"><span>Assignees</span><b style="display:flex;gap:6px;align-items:center">%s%s</b></div><div class="kv"><span>Labels</span><b style="display:flex;gap:4px;align-items:center">%s%s</b></div>'
             '<div class="kv"><span>Opened</span><b>%s</b></div><div class="kv"><span>Updated</span><b>%s</b></div></div>'
             % (svg('i-rec'), nm, pill(), name, d['by'][0], people(*d['assign']), ep, ''.join(lab(a, b) for a, b in d['labels']), ep, d['opened'], d['updated']))
    right = '<div class="blk" style="gap:10px">%s%s</div>' % (facts, thread_html)
    return DET[:DA] + ph + '<div class="cols">' + left + right + '</div></div>' + DET[DEND:]


def pr_card(pr, planned):
    if not pr:
        return ''
    return ('<div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked pull requests · 1</b>%s</div>'
            '<div style="display:flex;gap:8px;align-items:center;font-size:12.5px">%s<span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span>'
            '<span class="t3" style="font-size:12px">Closes this issue</span><span class="t3" style="font-size:12px;font-variant-numeric:tabular-nums">%s</span></div></div>'
            % (pill() if planned else '', svg('i-git') if False else svg('i-pr'), pr[0], pr[1]))


NO_THREAD = ('<div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b></div>'
             '<span class="t3" style="font-size:12.5px">No thread is linked to this issue yet.</span><span class="ghost sm" role="button" style="align-self:flex-start;margin-top:4px">%s Start a thread from this issue</span></div>' % svg('i-plus'))
for code in ['GL', 'AZ', 'FJ', 'LN']:
    d = DD[code]
    n = NAMES[code]
    sid = 'issues-%s-detail' % SIDS[code]
    pr_w = (' The Linked pull requests card is drawn here only because %s reports one (Planned: the app draws the card on every issue page, saying “No pull request is linked to this issue.” when empty).' % n) if d['pr'] else \
        ' No pull request is reported, so no Linked pull requests card is drawn here (Planned; the app draws the card on every issue page, saying “No pull request is linked to this issue.” when empty).'
    new_html[sid] = frame(sid, '%s: issue detail' % n, 'Planned',
                          list_note(n) + SCOPE_WORDS[code] + ' The page is the GitHub detail (issues-detail-built) with this tracker’s name: Open on %s, Start a thread, the description, the comments as plain entries, Facts and Linked threads.' % n
                          + (' The State row says Open and, after it, the tracker’s own name (%s) as plain text (Planned).' % d['sname'] if d['sname'] else ' The State row says Open (this tracker has no other state name).')
                          + pr_w + ' No comment box and no activity events: the app draws neither. “Closed as not planned” stays GitHub’s own state.' + CODE + SAMPLE,
                          detail_body(n, d, True, False, pr_card(d['pr'], True), NO_THREAD))

# Beta: the detail as built (GitHub)
GHD = dict(key='#412', title='Login sends people back to /home', scope='orbyn-dev/orbyn-engineering', by=('riley', 'RC', 1), labels=[('bug', 4), ('auth', 1)], assign=[('RC', 1)], opened='2 days ago', updated='4 min ago', sname='',
           body=['After sign-in the app opens /home even when next names another page. Steps: open /settings signed out, sign in, and watch the address.', 'Expected: the page that asked for sign-in.'],
           comments=[('sam', 'SR', 2, '1 day ago', 'Reproduced. The redirect reads next but never uses it.'), ('mika', 'MK', 2, '4 hours ago', 'The picker has the same problem when it is opened from a link.')])
THREADS = ('<div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b></div>'
           '<div style="display:flex;justify-content:space-between;align-items:baseline"><b style="font-weight:500">Fix login redirect</b><span class="t3" style="font-size:12px">Running</span></div>'
           '<span class="t3" style="font-size:12px">Claude Code · fix/login</span>'
           '<span class="ghost sm" role="button" style="align-self:flex-start;margin-top:4px">%s Start a thread from this issue</span></div>' % svg('i-plus'))
new_html['issues-detail-built'] = frame(
    'issues-detail-built', 'Issue: the page as the app draws it', 'Beta',
    'Beta. The header is the title with “#412 · GitHub · owner/repo”; Open on GitHub and Start a thread; the description (its pencil is Planned); the Linked pull requests card, which the page draws on every issue (“No pull request is linked to this issue.” when empty); '
    'then the comments as plain entries, oldest first (the first 50). There are no activity events, no box to comment and no comment count. Facts: State with a Planned note (changing the state is not offered yet), Tracker, Author, Assignees and Labels with Planned editors, Opened, Updated. '
    'Linked threads has the thread list and Start a thread from this issue.' + CODE + SAMPLE,
    detail_body('GitHub', GHD, False, True, pr_card(('Return to the page people came from', '#142', ''), False), THREADS))

# narrow list (Linear)
PH = stage_of('t3gap-issues-phone')
pa = PH.index('<div class="phone app">')
pb = PH.index('<div class="phone app">', pa + 10)
first_phone = PH[pa:pb]
pl = ('<div class="prow"><b style="font-weight:500"><span class="t3" style="font-weight:400;margin-right:6px">%s</span>%s</b><span class="t3" style="font-size:12px;display:block;max-width:100%%;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">Linear · opened by %s%s</span>'
      '<span style="display:flex;gap:6px;align-items:center">%s%s<span class="t3" style="font-size:12px;margin-left:auto">%s</span></span></div>')
prows = ''.join(pl % (k, t, by, (' · ' + cw) if cw else '', '<span class="pillx">%s%s</span>' % ('Open' if kd == 'open' else 'Closed', (' · ' + sn) if sn else ''), lab(lb[0][0], lb[0][1]), age)
                for k, t, by, lb, kd, _p, age, cw, sn in DATA['LN']['rows'])
head_phone = first_phone[:first_phone.index('<div class="list">')]
head_phone = once(head_phone, '<span class="pill on">Open · 6</span><span class="pill">Closed · 14</span><span class="pill">All</span>', '<span class="pill">Open · 2</span><span class="pill">Closed · 1</span><span class="pill on">All</span>')
new_html['issues-linear-list-narrow'] = frame(
    'issues-linear-list-narrow', 'Linear: issues list on a phone', 'Planned',
    list_note('Linear') + 'On a phone the tracker joins the filters in one sheet. Each row is the title, the key and tracker with who opened it, the state (the word and, after it, Linear’s own state name: Planned) and the first label and the age.' + CODE + SAMPLE,
    '<div class="phonepair">%s<div class="list">%s</div></div></div>' % (head_phone, prows))

# ---------------------------------------------------------------- Linear connect: the team key (Planned) on the dialog
TK_FIELD = ('<div class="fld"><label>Team key%s</label><div class="inp"><span class="v mono"%s>%s</span></div>'
            '<small class="hint">The key of the Linear team to read, for example ORB. Linear has no git remote to take it from.</small></div>')
ENTER = sec(src, 'issues-linear-connect-enter').group(0)
TAIL_DLG = '<div class="acts"><span class="ghost" role="button">Cancel</span><span class="btn" role="button">Save token</span></div></div></div></div></div></section>'
assert ENTER.endswith(TAIL_DLG)
EMPTY_TK = TK_FIELD % (' ' + pill(), ' style="color:var(--t3)"', '&nbsp;')
FILLED_TK = TK_FIELD % (' ' + pill(), '', 'ORB')
enter_new = ENTER[:-len(TAIL_DLG)] + EMPTY_TK + TAIL_DLG
enter_new = once(enter_new, '<p>Beta. Linear has one host (api.linear.app), so its dialog is the token field alone, titled “Linear API token”: no address. ',
                 '<p>Beta. Linear has one host (api.linear.app), so there is no address field; the dialog is titled “Linear API token”. The Team key field is Planned: Linear has no git remote to take a scope from, so its connection stores a team key '
                 '(ConnectTracker.scope), and the app’s dialog has no such field yet. ')
tk_stage = ENTER[ENTER.index('<div class="stage">') + len('<div class="stage">'):]
tk_stage = (tk_stage[:-len(TAIL_DLG)] + FILLED_TK + TAIL_DLG)[:-len('</div></section>')]
new_html['issues-linear-connect-team-key'] = frame(
    'issues-linear-connect-team-key', 'Linear: API token and team key', 'Planned',
    'Planned. Linear has no git remote, so the team key (ORB) is the scope the connection stores and the only way to say which team’s issues to read; with the token pasted and the key typed, Save token stores both (POST connect {host?, scope?, token?}). '
    'The app’s dialog takes the token alone today. After saving, the row would read “Saved in your keychain · https://api.linear.app”. Reading Linear issues is not merged.' + CODE + SAMPLE,
    tk_stage)

# ================================================================ edits to existing frames
out = src
EDITED = set()


def edit(sid, fn):
    global out
    m = sec(out, sid)
    new = fn(m.group(0))
    assert new != m.group(0), sid
    out = out[:m.start()] + new + out[m.end():]
    EDITED.add(sid)


def add_caption(t, sentence):
    return once(t, '</p><div class="stage">', sentence + '</p><div class="stage">')


def to_planned(t):
    t = once(t, '<span class="sbb-label">Beta</span></h2><p>Beta. ', '<span class="sbb-label">Planned</span></h2><p>Planned in part (the app draws the target shape; sections per tracker, the comment count and the other trackers are Planned). ')
    return t


for sid, new in new_html.items():
    pass

LIST_SENT = (' App check (app f8ca450e4): the app draws one flat list with the tracker in the row’s second line, no section per tracker and no comment-count column; both are kept here as the target and marked Planned. See issues-list-built.')
PAGING_SENT = ' The app has one Load more row after the last issue of the whole list, not one per section (see issues-list-built-more).'
DET_SENT = (' App check (app f8ca450e4): the page draws no activity events and no box to comment; they are kept here as the target and marked Planned. The comments themselves are built, as plain entries after the description. See issues-detail-built.')
CNT_SENT = ' App check (app f8ca450e4): the service carries the comment count but the page draws none in a row; the count here is Planned.'
CONN_SENT = (' The app’s dialog has no scope field: the scope comes from the project’s git remote when its host matches the connection (Planned for this tracker; only GitHub’s is built), '
             'and with no remote and no scope the tracker reads nothing (issues-list-add-project).')

SPAN_HDR = re.compile('(' + re.escape('<div style="display:flex;align-items:center;gap:8px;padding:16px 4px 6px;font-size:12px;color:var(--t2)">') + ')((?:(?!</div>).)*)(</div>)', re.S)
HDR_CELL = '<span>Assignees</span><span></span><span>Updated</span>'
GRID_OLD = 'grid-template-columns:22px minmax(0,1fr) 128px 148px 64px 40px 40px'
GRID_NEW = 'grid-template-columns:22px minmax(0,1fr) 128px 140px 56px 76px 40px'
CNT_PILL = pill(' style="margin-left:0" aria-label="Comment count, Planned"')


def edit_list(sid):
    def fn(t):
        if sid in COUNT_COL:
            t = once(t, HDR_CELL, '<span>Assignees</span><span>%s</span><span>Updated</span>' % CNT_PILL)
            assert t.count(GRID_OLD) >= 2, (sid, t.count(GRID_OLD))
            t = t.replace(GRID_OLD, GRID_NEW)
            # the count header needs the room: the long sample title is shortened in these frames so its row does not clip
            t = t.replace('Project icon picker is not reachable by keyboard</b>', 'Project icon picker is unreachable by keyboard</b>')
        t, k = SPAN_HDR.subn(lambda m: m.group(1) + m.group(2) + pill(' style="margin-left:auto" aria-label="Section per tracker, Planned"') + m.group(3), t)
        assert k >= 1 or sid in ('t3gap-issues-loading',), (sid, k)
        if sid in LIST_PLANNED:
            t = to_planned(t)
            t = add_caption(t, LIST_SENT + (PAGING_SENT if 'paging' in sid else ''))
        else:
            t = add_caption(t, LIST_SENT)
        return t
    return fn


for sid in COUNT_COL:
    if sid not in LIST_PLANNED:
        pass
for sid in sorted(set(LIST_PLANNED) | set(COUNT_COL)):
    edit(sid, edit_list(sid))

ACT_RE = re.compile(r'(<div class="kv" style="height:auto"><b style="font-weight:500;color:var\(--t1\)">Activity · \d+</b>)(</div>)')
BOX_OLD = '<div style="display:flex;justify-content:flex-end"><span class="btn sm" style="opacity:.55">Comment</span></div>'
BOX_NEW = '<div style="display:flex;justify-content:space-between;align-items:center">%s<span class="btn sm" style="opacity:.55">Comment</span></div>' % pill(' style="margin-left:0" aria-label="Comment box, Planned"')


def edit_detail(sid):
    def fn(t):
        t, k = ACT_RE.subn(lambda m: m.group(1) + pill(' aria-label="Activity events, Planned"') + m.group(2), t)
        assert k == 1, (sid, 'activity', k)
        if sid in COMMENT_BOX:
            t = once(t, BOX_OLD, BOX_NEW)
        return add_caption(t, DET_SENT)
    return fn


for sid in ACTIVITY:
    edit(sid, edit_detail(sid))
for sid in COUNT_ONLY:
    edit(sid, lambda t: add_caption(t, CNT_SENT))
for sid in CONNECT_OTHER:
    edit(sid, lambda t: add_caption(t, CONN_SENT))
edit('issues-linear-connect-enter', lambda t: enter_new)
edit('issues-linear-connect-needs-attention', lambda t: add_caption(t, ' The Linear connection also stores a team key as its scope (Planned: the app’s dialog has no field for it yet; see issues-linear-connect-team-key).'))
for sid in HOST_WORDS:
    edit(sid, lambda t: t.replace('Address and API token, kept in your keychain', 'Host and API token, kept in your keychain').replace(
        'GitLab</b><br><small class="t3" style="font-size:12px">API token, kept in your keychain', 'GitLab</b><br><small class="t3" style="font-size:12px">Host and API token, kept in your keychain'))  # GitLab has a host field in the app (default gitlab.com)

# whole-read failure frame: the app's own words
def fix_error(t):
    t = once(t, 'Can’t reach your trackers', 'Can’t reach the tracker')
    t = once(t, 'GitHub and Linear did not answer. Your issues are not changed.', 'The tracker did not answer. Your issues are not changed.')
    t = once(t, 'When only one tracker fails, the others still list and that tracker’s section carries the message (see the five-trackers frame).',
             'When one tracker fails and others answer, the service lists it in failed with its own message; the app does not draw it yet (Planned: see issues-list-failed-github and the other issues-list-failed-* frames). '
             'With several trackers connected and none chosen the app says “the tracker”; with one chosen, or one connected, it says that tracker’s name.')
    return t


edit('t3gap-issues-error', fix_error)

# the rebuilt pass 75 frames
for sid in REBUILD:
    edit(sid, lambda t, sid=sid: new_html[sid])

# ---------------------------------------------------------------- place the new frames and update the TOC
def place(after_sid, sids):
    global out
    m = sec(out, after_sid)
    out = out[:m.end()] + ''.join('\n' + new_html[s] for s in sids) + out[m.end():]


PLACE = [('t3gap-issues-list', ['issues-list-built', 'issues-list-built-more']), ('t3gap-issue-detail', ['issues-detail-built']),
         ('issues-linear-list-narrow', ['issues-list-failed-github', 'issues-list-failed-gitlab', 'issues-list-failed-azure', 'issues-list-failed-forgejo', 'issues-list-failed-linear', 'issues-list-add-project']),
         ('issues-linear-connect-needs-attention', ['issues-linear-connect-team-key'])]
assert sorted(s for _, ss in PLACE for s in ss) == sorted(NEW)
for after, sids in PLACE:
    place(after, sids)
TOC = {'issues-list-built': 'Issues: the list as the app draws it', 'issues-list-built-more': 'Issues: Load more as the app draws it', 'issues-detail-built': 'Issue: the page as the app draws it',
       'issues-linear-connect-team-key': 'Linear: API token and team key (Planned)', 'issues-list-failed-github': 'Issues: GitHub can’t be reached, in the list (Planned)',
       'issues-list-failed-gitlab': 'Issues: GitLab can’t be reached, in the list (Planned)', 'issues-list-failed-azure': 'Issues: Azure DevOps can’t be reached, in the list (Planned)',
       'issues-list-failed-forgejo': 'Issues: Forgejo can’t be reached, in the list (Planned)', 'issues-list-failed-linear': 'Issues: Linear can’t be reached, in the list (Planned)',
       'issues-list-add-project': 'Issues: a tracker with nothing to read (Planned)'}
assert set(TOC) == set(NEW)
link = lambda s: '<a href="#%s">%s</a>' % (s, TOC[s])
for after, sids in PLACE:
    anchor = re.search(r'<a href="#%s">[^<]*</a>' % after, out)
    assert anchor and len(re.findall(r'<a href="#%s">' % after, out)) == 1
    out = out[:anchor.end()] + ''.join(link(s) for s in sids) + out[anchor.end():]
# relabelled frames: TOC says Planned
RELABELLED = [s for s in LIST_PLANNED]
for sid in RELABELLED:
    m = re.search(r'<a href="#%s">([^<]*)</a>' % sid, out)
    assert m and len(re.findall(r'<a href="#%s">' % sid, out)) == 1, sid
    out = out[:m.start()] + '<a href="#%s">%s (Planned)</a>' % (sid, m.group(1)) + out[m.end():]
out = once(out, 'Sample data, not a real workspace. %d screens' % n_before, 'Sample data, not a real workspace. %d screens' % (n_before + len(NEW)))

# ================================================================ checks and write
assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
for sid in NEW:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert ('href="#%s"' % sid) in out, sid
    assert '@@' not in s, sid
    assert ('sbb-label">Beta</span>' in s) == (sid in NEW_BETA), sid
    assert ('sbb-label">Planned</span>' in s) == (sid in NEW_PLANNED), sid
for sid in sorted(EDITED):
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert s.count('<span') == s.count('</span>'), sid
for sid in LIST_PLANNED:
    assert 'sbb-label">Planned</span>' in sec(out, sid).group(0), sid
for sid in COUNT_COL:
    s = sec(out, sid).group(0)
    assert 'Comment count, Planned' in s and GRID_OLD not in s, sid
assert 'Address and API token' not in ''.join(sec(out, s).group(0) for s in HOST_WORDS)
# bytes outside the new sections, the edited sections, the TOC links and the count are identical
check = out
for sid in NEW:
    check = check.replace('\n' + sec(check, sid).group(0), '', 1).replace(link(sid), '', 1)
for sid in RELABELLED:
    check = once(check, '<a href="#%s">' % sid, '<a href="#%s">' % sid)
    check = re.sub(r'(<a href="#%s">[^<]*?) \(Planned\)</a>' % re.escape(sid), r'\1</a>', check, count=1)
check = check.replace('%d screens' % (n_before + len(NEW)), '%d screens' % n_before, 1)
for sid in sorted(EDITED):
    assert sec(check, sid).group(0) != sec(src, sid).group(0), sid
    a, b = sec(check, sid), sec(src, sid)
    check = check[:a.start()] + b.group(0) + check[a.end():]
assert check == src, 'bytes outside the changed frames changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames added, %d changed' % (OUT, len(NEW), len(EDITED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames added, %d changed' % (len(NEW), len(EDITED)))
