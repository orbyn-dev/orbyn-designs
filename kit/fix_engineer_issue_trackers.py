#!/usr/bin/env python3
"""Engineer page: the issue trackers other than GitHub (GitLab, Azure DevOps, Forgejo, Linear), drawn from the app code and docs/issues.md; win-folder-error redrawn.

Read against the app (read only), origin/main 14c65a6f3: docs/issues.md, crates/orbyn-contracts/src/issues.rs, crates/orbyn-core/src/issues/{mod,host,query}.rs,
web/src/features/issues/{TrackerTokens,WelcomeTrackers,IssueStates,IssuesPage,IssuesToolbar,IssueRows,IssueDetail,IssueStateMenu,Planned,model,contract}.ts(x), web/src/product/ui/FolderBrowser.tsx (#1175).

What the code says:
- Connecting is built for all four (Beta): Settings > Source control > Issue trackers. One row per tracker with a chip (Signed in, Saved, Needs attention, Not connected), a one-line status, and actions
  (Add token... / Retry, Replace..., Remove...). The token dialog has an address field only for GitLab (pre-filled gitlab.com), Forgejo (empty) and Azure DevOps (empty, "Organisation URL"); Linear has the token field alone
  (its host is fixed, https://api.linear.app). Save token stays off until the token (and the address, where there is one) is filled. A bare address is sent with https:// in front; the service refuses anything else
  ("That host is not allowed: it must start with https://."). The token goes to the keychain only; the row then shows "Saved in your keychain · <host as stored>".
- "Needs attention" is a stored connection whose keychain token is missing ("No token is saved") or whose keychain cannot be used ("There is no usable keychain here"): the banner carries the service's words and Try again.
  The service never asks the tracker whether a token is good when it builds the rows, so there is no "Rejected" or "Can't reach" chip in the code.
- Reading is built for GitHub only. issue_source() answers "Reading GitLab issues arrives in a later update." (the same for Azure DevOps, Forgejo, Linear) and a connection made in the UI has no scope,
  so the list and the detail of the four trackers are Planned. Docs/issues.md says what they will carry: key as the tracker writes it (#31, ORB-87), scope (project path, project in the organisation, owner/repo, team key),
  state Open or Closed (a "Closed as not planned" state only where the tracker says so: GitHub), labels, assignees, comment count, linked pull requests where the tracker reports them.
- The list rows and the detail draw the state as Open or Closed only (stateWord); the tracker's own state name (Linear's In Progress) is carried but only the Planned state menu would show it.

Changes: 18 frames added (ids issues-gitlab-*, issues-azure-*, issues-forgejo-*, issues-linear-*); the two existing frames t3gap-tracker-token-rejected and t3gap-tracker-host-unreachable relabelled Planned (the code has no such chip);
win-folder-error: Up is enabled (FolderBrowser.tsx, #1175). Idempotent. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

CONNECT = ['issues-gitlab-connect-replace', 'issues-gitlab-connect-refused-address', 'issues-azure-connect-address-required', 'issues-azure-connect-narrow',
           'issues-forgejo-connect-keychain-unavailable', 'issues-forgejo-connect-remove', 'issues-linear-connect-enter', 'issues-linear-connect-needs-attention']
READ = ['issues-gitlab-not-readable', 'issues-gitlab-list', 'issues-gitlab-detail', 'issues-azure-list', 'issues-azure-detail', 'issues-forgejo-list', 'issues-forgejo-detail',
        'issues-linear-list', 'issues-linear-detail', 'issues-linear-list-narrow']
NEW = CONNECT + READ
assert len(NEW) == 18
RELABEL = ['t3gap-tracker-token-rejected', 't3gap-tracker-host-unreachable']

if 'id="issues-gitlab-list"' in out:
    assert all(('id="%s"' % n) in out for n in NEW)
    assert 'class="ghost sm dis" role="button" aria-disabled="true"><svg class="ic sm" aria-hidden="true"><use href="#i-up"/></svg> Up</span><code class="mono">D:\\Backups' not in out
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('id="%s"' % n) in out for n in NEW)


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


SAMPLE = ' Every name, number and label in the frame is a sample.'
GH = 'Uses the gh sign-in on this computer · sam-arden'
LINE_OFF = {'GL': 'Host and API token, kept in your keychain', 'AZ': 'Host and API token, kept in your keychain', 'FJ': 'Host and API token, kept in your keychain', 'LN': 'API token, kept in your keychain'}
NAMES = {'GL': 'GitLab', 'AZ': 'Azure DevOps', 'FJ': 'Forgejo', 'LN': 'Linear'}
HOSTS = {'GL': 'https://gitlab.com', 'AZ': 'https://dev.azure.com/orbyn', 'FJ': 'https://git.orbyn.dev', 'LN': 'https://api.linear.app'}
TR = 'grid-template-columns:28px minmax(0,1fr) auto auto'


def chip(kind):
    return {'in': '<span class="st ok"><i class="sd"></i>Signed in</span>', 'saved': '<span class="st ok"><i class="sd"></i>Saved</span>',
            'attn': '<span class="st err"><i class="sd"></i>Needs attention</span>', 'off': '<span class="st "><i class="sd"></i>Not connected</span>'}[kind]


def row(code, name, line, kind, acts):
    a = ''.join('<span class="ghost sm" role="button">%s</span>' % x for x in acts)
    return ('<div class="tr" style="%s"><span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span><span><b style="font-weight:500;color:var(--t1)">%s</b><br>'
            '<small class="t3" style="font-size:12px">%s</small></span><span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">%s</span><span style="display:flex;gap:6px">%s</span></div>'
            % (TR, code, name, line, chip(kind), a))


def table(states):
    """states: code -> 'off' | 'saved' | 'attn' (plus the sentence the row says for attn)."""
    rows = row('GH', 'GitHub', GH, 'in', [])
    for code in ['GL', 'AZ', 'FJ', 'LN']:
        st = states.get(code, 'off')
        if st == 'off':
            rows += row(code, NAMES[code], LINE_OFF[code], 'off', ['Add token…'])
        elif st == 'saved':
            rows += row(code, NAMES[code], 'Saved in your keychain · ' + HOSTS[code], 'saved', ['Replace…', 'Remove…'])
        else:
            rows += row(code, NAMES[code], 'Saved in your keychain · ' + HOSTS[code], 'attn', ['Retry', 'Replace…', 'Remove…'])
    return '<div class="tbl">%s</div>' % rows


def banner(text):
    return ('<div class="banner err" style="margin:6px 0" role="alert">%s<div>%s</div><div class="end"><span class="ghost sm" role="button">Try again</span></div></div>' % (svg('i-alert'), text))


def settings(states, dlg='', banner_html=''):
    """The Settings > Source control page of t3gap-tracker-token-enter with its rows and dialog replaced."""
    st = stage_of('t3gap-tracker-token-enter')
    a = st.index('<div class="tbl">')
    b = balanced_div(st, a)
    st = st[:a] + table(states) + st[b:]
    s = st.index('<div class="scrim">')
    e = balanced_div(st, s)
    st = st[:s] + ('<div class="scrim">%s</div>' % dlg if dlg else '') + st[e:]
    if banner_html:
        h = '<div style="display:flex;align-items:center;gap:8px;padding:6px 0 8px"><b style="font-weight:500;flex:1;color:var(--t1)">Issue trackers'
        st = once(st, h, banner_html + h)
    return st


def dialog(title, sentence, address=None, token=True, error=None, save=True, width=480):
    fl = ''
    if address:
        label, value, hint = address
        v = ('<span class="v mono">%s</span>' % value) if value else '<span class="v mono" style="color:var(--t3)">&nbsp;</span>'
        fl += '<div class="fld"><label>%s</label><div class="inp">%s</div><small class="hint">%s</small></div>' % (label, v, hint)
    tok = '<span class="v mono">••••••••••••••••••••</span>' if token else '<span class="v mono" style="color:var(--t3)">&nbsp;</span>'
    fl += '<div class="fld"><label>API token</label><div class="inp">%s</div><small class="hint">Hidden while you type. Never written to a file or a log.</small></div>' % tok
    if error:
        fl += '<small class="hint" role="alert" style="color:var(--red)">%s</small>' % error
    btn = '<span class="btn" role="button">Save token</span>' if save else '<span class="btn dis" role="button" aria-disabled="true">Save token</span>'
    return ('<div class="dlg" style="width:%s"><h4>%s</h4><p>%s</p>%s<div class="acts"><span class="ghost" role="button">Cancel</span>%s</div></div>' % ('%dpx' % width if isinstance(width, int) else width, title, sentence, fl, btn))


NEW_SENTENCE = 'Paste the token. Orbyn saves it in your keychain and does not show it again.'
REPLACE_SENTENCE = 'Paste the new token. The saved token stays until the new one is saved.'
GL_ADDR = ('GitLab address', '', 'Leave gitlab.com, or enter your own server, for example gitlab.example.com.')
FJ_ADDR = ('Forgejo address', '', 'Your own Forgejo server, or codeberg.org.')
AZ_ADDR = ('Organisation URL', '', 'The address of your organisation, as dev.azure.com/name.')


def addr(t, value):
    return (t[0], value, t[2])


BETA_TAIL = ' Beta: connecting a tracker is built (Settings › Source control › Issue trackers); reading its issues is not, so the list is Planned.' + SAMPLE

new_html = {}
new_html['issues-gitlab-connect-replace'] = frame(
    'issues-gitlab-connect-replace', 'GitLab: replace the saved token', 'Beta',
    'Beta. Replace… on a saved GitLab row opens the same dialog with its own sentence: “Paste the new token. The saved token stays until the new one is saved.” The address field shows the host as it was stored, https://gitlab.com, and can be changed for a self-hosted server. '
    'Save token stays off until a token is pasted. Nothing of the saved token is shown. A bare name is sent with https:// in front.' + BETA_TAIL,
    settings({'GL': 'saved'}, dialog('GitLab API token', REPLACE_SENTENCE, addr(GL_ADDR, 'https://gitlab.com'), token=False, save=False)))
new_html['issues-gitlab-connect-refused-address'] = frame(
    'issues-gitlab-connect-refused-address', 'GitLab: the address is refused', 'Beta',
    'Beta. The service takes https:// hosts only, with no user name, query or odd characters. A self-hosted address typed with http:// is refused with its own sentence under the fields: “That host is not allowed: it must start with https://.” '
    'The token field is emptied the moment Save is pressed, so it is blank again and the token is pasted again; the address stays. Nothing is saved and the row stays Not connected.' + BETA_TAIL,
    settings({}, dialog('GitLab API token', NEW_SENTENCE, addr(GL_ADDR, 'http://gitlab.example.com'), token=False, save=False, error='That host is not allowed: it must start with https://.')))
new_html['issues-azure-connect-address-required'] = frame(
    'issues-azure-connect-address-required', 'Azure DevOps: organisation and token', 'Beta',
    'Beta. Azure DevOps has no default address: the Organisation URL starts empty (the hint says “The address of your organisation, as dev.azure.com/name.”) and Save token stays off until both the address and the token are filled. '
    'Here the token is pasted and the address is still empty. After saving, the row shows the address as stored, https://dev.azure.com/orbyn, never the token.' + BETA_TAIL,
    settings({}, dialog('Azure DevOps organisation and token', NEW_SENTENCE, AZ_ADDR, token=True, save=False)))
new_html['issues-forgejo-connect-keychain-unavailable'] = frame(
    'issues-forgejo-connect-keychain-unavailable', 'Forgejo: the keychain cannot keep the token', 'Beta',
    'Beta. When the operating system’s keychain cannot be used the token is not saved, and the dialog says so under the fields: “There is no usable keychain here, so a token cannot be saved.” '
    'A locked keychain says “The keychain refused for now. Unlock it and try again.” and a token with a space or line break says “The token is empty, too long or has a space or line break.” The address stays as typed; nothing is stored.' + BETA_TAIL,
    settings({}, dialog('Forgejo address and token', NEW_SENTENCE, addr(FJ_ADDR, 'git.orbyn.dev'), token=False, save=False, error='There is no usable keychain here, so a token cannot be saved.')))
new_html['issues-forgejo-connect-remove'] = frame(
    'issues-forgejo-connect-remove', 'Forgejo: remove the saved token', 'Beta',
    'Beta. Remove… asks first. “Orbyn deletes the token it saved. Issues from Forgejo stop showing until you add one again. Linked threads keep their links.” The default focus is Cancel. '
    'Removing deletes the keychain token and the stored address; the row goes back to Not connected.' + BETA_TAIL,
    settings({'FJ': 'saved'}, '<div class="dlg" style="width:440px"><h4>Remove Forgejo’s token from the keychain?</h4><p>Orbyn deletes the token it saved. Issues from Forgejo stop showing until you add one again. Linked threads keep their links.</p>'
             '<div class="acts"><span class="ghost" role="button">Cancel</span><span class="danger" role="button">Remove token</span></div></div>'))
new_html['issues-linear-connect-enter'] = frame(
    'issues-linear-connect-enter', 'Linear: API token', 'Beta',
    'Beta. Linear has one host (api.linear.app), so its dialog is the token field alone, titled “Linear API token”: no address. Save token stays off until a token is pasted. After saving, the row says “Saved in your keychain · https://api.linear.app”.' + BETA_TAIL,
    settings({}, dialog('Linear API token', NEW_SENTENCE, None, token=True, save=True, width=440)))
new_html['issues-linear-connect-needs-attention'] = frame(
    'issues-linear-connect-needs-attention', 'Linear: needs attention', 'Beta',
    'Beta. A connection that is stored but whose token the keychain no longer has is “Needs attention”. The banner carries the service’s words (here “No token is saved”; the other is “There is no usable keychain here”) with Try again, and the row offers Retry, Replace… and Remove…. '
    'The service does not ask Linear whether the token is good when it builds the rows, so a token the tracker refuses is not shown here (Planned, with reading).' + BETA_TAIL,
    settings({'LN': 'attn'}, banner_html=banner('No token is saved')))

# narrow: Azure DevOps dialog in a phone
PHONE = ('<div class="phone app" style="position:relative"><div class="top"><span>9:41</span><span>●●●</span></div><div class="ttl" style="font-size:19px">Source control</div>'
         '<div class="list" style="padding:0 16px"><div style="display:flex;align-items:center;gap:8px;padding:6px 0 8px"><b style="font-weight:500;flex:1;color:var(--t1)">Issue trackers <span class="st beta"><i class="sd"></i>Beta</span></b></div>'
         '<div class="t3" style="font-size:12.5px;padding-bottom:6px">GitHub uses your gh sign-in. Tokens you add for other trackers are kept in your keychain and never shown again.</div>%s</div>'
         '<div class="scrim">%s</div></div>')
PHONE_TBL = ('<div class="tbl"><div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto"><span><span class="pl" style="background:var(--sel);color:var(--t1)">AZ</span></span><span><b style="font-weight:500;color:var(--t1)">Azure DevOps</b><br>'
             '<small class="t3" style="font-size:12px">Host and API token, kept in your keychain</small></span><span class="st "><i class="sd"></i>Not connected</span></div></div>')
new_html['issues-azure-connect-narrow'] = frame(
    'issues-azure-connect-narrow', 'Azure DevOps: token dialog on a phone', 'Beta',
    'Beta. On a 390 px screen the dialog takes the width less 32 px; the address, its hint and the token field stack and the hints wrap. Same fields and same off state as the wide dialog.' + BETA_TAIL,
    '<div class="phonepair">%s</div>' % (PHONE % (PHONE_TBL, dialog('Azure DevOps organisation and token', NEW_SENTENCE, addr(AZ_ADDR, 'dev.azure.com/orbyn'), token=True, save=True, width='calc(100% - 32px)'))))

# ---------------------------------------------------------------- reading frames (Planned)
LIST = stage_of('t3gap-issues-list')
LA = LIST.index('<div class="ph bar">')
LB = LIST.index('<div class="pad"')
HEAD = LIST[LA:LB]
LEND = LIST.index('</main>')
assert LIST.count('<div class="ph bar">') == 1 and LIST.count('<div class="pad"') == 1 and LIST.count('</main>') == 1
HEAD = once(HEAD, '<span class="st beta"><i class="sd"></i>Beta</span>', '<span class="st planned"><i class="sd"></i>Planned</span>')
HEAD = once(HEAD, '<span class="upd">Updated 2 min ago</span>', '')
HEAD = once(HEAD, '<span class="pl" style="background:var(--sel);color:var(--t1)">·</span>&nbsp;All trackers', '<span class="pl" style="background:var(--sel);color:var(--t1)">@@CODE@@</span>&nbsp;@@NAME@@')
HEAD = once(HEAD, 'aria-label="Filter by tracker"', 'aria-label="Tracker: @@NAME@@"')
HEAD = once(HEAD, '<span class="pill on">Open · 6</span><span class="pill">Closed · 14</span><span class="pill">All</span>', '<span class="pill">Open · 2</span><span class="pill">Closed · 1</span><span class="pill on">All</span>')
# the sort control is Planned in the code until the service offers it: the page's own Planned pill already sits after it
assert HEAD.count('Sort: Updated') == 1


def dot(n):
    return 'var(--c%d)' % n


def lab(name, c):
    return '<span class="pillx" style="height:20px;padding:0 8px;gap:5px"><i style="width:7px;height:7px;border-radius:50%%;background:%s;flex:none"></i>%s</span>' % (dot(c), name)


def state(closed):
    return ('<span style="display:inline-flex;align-items:center;gap:6px;color:var(--t2)">%s Closed</span>' % svg('i-ok', ' style="color:var(--t3)"')) if closed else \
        '<span style="display:inline-flex;align-items:center;gap:6px">%s Open</span>' % svg('i-rec')


def people(*ps):
    if not ps:
        return '<span class="t3" style="font-size:12px">None</span>'
    return '<span class="avs">%s</span>' % ''.join('<span class="av2" style="background:var(--c%d)">%s</span>' % (c, i) for i, c in ps)


COLS = 'grid-template-columns:minmax(0,1fr) 150px 96px 72px 48px'


def irow(key, title, by, labels, closed, ppl, age, closed_words=''):
    sub = '%s · @@NAME@@ · opened by %s%s' % (key, by, (' · ' + closed_words) if closed_words else '')
    return ('<div class="tr" style="%s"><span style="display:block;min-width:0"><b style="font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;display:block%s">%s</b>'
            '<span class="t3" style="font-size:12px;display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">%s</span></span>'
            '<span style="display:flex;gap:4px;align-items:center;min-width:0;overflow:hidden">%s</span><span>%s</span><span>%s</span><span><span class="t3">%s</span></span></div>'
            % (COLS, ';color:var(--t3)' if closed else '', title, sub, ''.join(lab(n, c) for n, c in labels), state(closed), ppl, age))


def list_page(code, name, rows, extra_cls=''):
    head = HEAD.replace('@@CODE@@', code).replace('@@NAME@@', name)
    th = '<div class="tbl"><div class="tr h" style="%s"><span>Title and tracker</span><span>Labels</span><span>State</span><span>Assignees</span><span>Updated</span></div>%s</div>' % (COLS, ''.join(rows).replace('@@NAME@@', name))
    return LIST[:LA] + head + '<div class="pad" style="padding-top:0">' + th + '</div></div>' + LIST[LEND:]


def list_note(name, what):
    return ('Planned. Reading %s issues is not built: the service answers “Reading %s issues arrives in a later update.” (issue_source) and a connection made in Settings has no scope to read. %s ' % (name, name, what))


DATA = {
    'GL': dict(name='GitLab', scope='orbyn/web', host='gitlab.com', rows=[
        ('#31', 'Search box loses focus after a filter', 'riley', [('bug', 4), ('ux', 2)], False, people(('RC', 1)), '4m'),
        ('#29', 'Diff gutter is too dim in the dark theme', 'mika', [('a11y', 3)], False, people(), '2h'),
        ('#24', 'Export the usage table as CSV', 'sam', [('feature', 1)], True, people(('SR', 2), ('RC', 1)), '3d', 'closed 3 days ago')]),
    'AZ': dict(name='Azure DevOps', scope='Platform', host='dev.azure.com/orbyn', rows=[
        ('#2041', 'Build agent loses its workspace on restart', 'jo', [('infra', 3)], False, people(('JO', 2)), '1h'),
        ('#2038', 'Sign-in returns 500 for single sign-on users', 'riley', [('bug', 4), ('auth', 1)], False, people(), '5h'),
        ('#2012', 'Rename the release pipeline', 'sam', [('chore', 2)], True, people(('SR', 2)), '6d', 'closed 6 days ago')]),
    'FJ': dict(name='Forgejo', scope='orbyn/orbyn-docs', host='git.orbyn.dev', rows=[
        ('#58', 'Typo on the install page', 'mika', [('docs', 2)], False, people(), '30m'),
        ('#55', 'Add a page about keychain tokens', 'sam', [('docs', 2), ('newcomer', 3)], False, people(('MK', 2)), '1d'),
        ('#50', 'Broken link in the changelog', 'riley', [('docs', 2)], True, people(('RC', 1)), '4d', 'closed 4 days ago')]),
    'LN': dict(name='Linear', scope='ORB', host='api.linear.app', rows=[
        ('ORB-87', 'Show Issues next to Pull requests', 'riley', [('design', 2)], False, people(('MK', 2)), '3h'),
        ('ORB-91', 'Icon picker search is slow', 'mika', [('perf', 3)], False, people(), '2d'),
        ('ORB-80', 'Retire the old planner export', 'sam', [('cleanup', 1)], True, people(('SR', 2)), '5d', 'closed 5 days ago')]),
}
SCOPE_WORDS = {'GL': 'The scope is a project path (orbyn/web); the key is the project’s own number.', 'AZ': 'The scope is the project inside the organisation (Platform); the key is the work item’s number.',
               'FJ': 'The scope is owner/repo; the key is the issue number.', 'LN': 'The scope is a team key (ORB) and the key is the team’s own, ORB-87.'}
ROW_WORDS = (' A row has the title, the key and tracker with who opened it (and “closed N days ago” on a closed issue), up to three labels, the state as a shape and a word (Open or Closed only; the tracker’s own state names are not drawn in the list), '
             'the assignees and the age. State, label, assignee and search are the only filters. The comment count is carried by the service but the page does not draw it.')


def list_frame(code, extra=''):
    d = DATA[code]
    rows = [irow(*r) for r in d['rows']]
    sid = 'issues-%s-list' % {'GL': 'gitlab', 'AZ': 'azure', 'FJ': 'forgejo', 'LN': 'linear'}[code]
    return sid, frame(sid, '%s: issues list' % d['name'], 'Planned', list_note(d['name'], SCOPE_WORDS[code]) + 'Drawn from the contract (docs/issues.md, issues.rs) and the GitHub list’s code.' + ROW_WORDS + extra + SAMPLE,
                      list_page(code, d['name'], rows))


for c in ['GL', 'AZ', 'FJ', 'LN']:
    k, h = list_frame(c, {'GL': ' GitLab reports no “not planned” close reason, so a closed issue is plain Closed.', 'AZ': ' Azure DevOps reports no “not planned” close reason, so a closed item is plain Closed.',
                          'FJ': ' Forgejo reports no “not planned” close reason, so a closed issue is plain Closed.', 'LN': ' Linear’s workflow states (for example In Progress) are not drawn: the row says Open or Closed. Whether Linear reports a not-planned close is not in the contract; it is drawn as plain Closed.'}[c])
    new_html[k] = h

# not readable: the list page with the service's sentence
BLOCK = ('<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 28px 80px"><span style="color:var(--t3)">%s</span>'
         '<b style="font-weight:500;font-size:15px;color:var(--t1)">GitLab issues are not available yet</b><span class="t3" style="max-width:460px">Reading GitLab issues arrives in a later update. Your token is saved and is not used for anything else.</span>'
         '<div style="display:flex;gap:6px;margin-top:6px"><span class="ghost">Manage trackers in Settings</span></div></div>' % svg('i-plug'))
HEAD_NR = HEAD.replace('@@CODE@@', 'GL').replace('@@NAME@@', 'GitLab').replace('Open · 2', 'Open · –').replace('Closed · 1', 'Closed · –')
assert HEAD_NR.count('Open · –') == 1
new_html['issues-gitlab-not-readable'] = frame(
    'issues-gitlab-not-readable', 'GitLab: connected, issues cannot be read yet', 'Planned',
    'Planned. Today a saved GitLab (or Azure DevOps, Forgejo, Linear) token connects the tracker but nothing reads it: the service answers “Reading GitLab issues arrives in a later update.” for that tracker in the list’s failed entry, '
    'and the page draws nothing of that entry, so with only GitLab connected it shows the empty list. The counts are – because the tracker cannot say. This frame is the state the page should show; the title is design text, the second sentence is the service’s. Same for the other three, with their name. ' + 'Sample: the token and project are examples.',
    LIST[:LA] + HEAD_NR + BLOCK + '</div>' + LIST[LEND:])

# ---------------------------------------------------------------- detail
DET = stage_of('t3gap-issue-detail')
DA = DET.index('<div class="ph bar">')
DEND = DET.index('</main>')
assert DET.count('<div class="ph bar">') == 1 and DET.count('</main>') == 1

DD = {
    'GL': dict(key='#31', title='Search box loses focus after a filter', scope='orbyn/web', by=('riley', 'RC', 1), labels=[('bug', 4), ('ux', 2)], assign=[('RC', 1)], opened='2 days ago', updated='4 min ago',
               body=['Type in the search box, then open Filters and press Apply: focus lands on the page, not on the box.', 'Expected: the box keeps focus.'],
               comments=[('sam', 'SR', 2, '1 day ago', 'Reproduced on 1.4. The filter panel returns focus to the body.')]),
    'AZ': dict(key='#2041', title='Build agent loses its workspace on restart', scope='Platform', by=('jo', 'JO', 2), labels=[('infra', 3)], assign=[('JO', 2)], opened='1 day ago', updated='1 hour ago',
               body=['After the agent service restarts, the first job starts with an empty workspace and re-clones the repository.', 'Expected: the workspace is kept.'],
               comments=[('riley', 'RC', 1, '3 hours ago', 'The cleanup task runs before the service reports ready.')]),
    'FJ': dict(key='#55', title='Add a page about keychain tokens', scope='orbyn/orbyn-docs', by=('sam', 'SR', 2), labels=[('docs', 2), ('newcomer', 3)], assign=[('MK', 2)], opened='3 days ago', updated='1 day ago',
               body=['The docs say tokens are kept in the keychain but not which ones or how to replace one.', 'A short page with the steps would help.'],
               comments=[('mika', 'MK', 2, '1 day ago', 'I can take this one.')]),
    'LN': dict(key='ORB-87', title='Show Issues next to Pull requests', scope='ORB', by=('riley', 'RC', 1), labels=[('design', 2)], assign=[('MK', 2)], opened='2 days ago', updated='3 hours ago',
               body=['Issues sit in their own page. People move between Pull requests and Issues all day, so the two should be neighbours in the bar.', 'Expected: Issues directly under Pull requests.'],
               comments=[('mika', 'MK', 2, '3 hours ago', 'Agreed. Draft is in the design file.')]),
}


def person(login, ini, c):
    return '<span style="display:inline-flex;align-items:center;gap:6px"><span class="av2" style="background:var(--c%d)">%s</span>%s</span>' % (c, ini, login)


def detail_frame(code, sid):
    n = NAMES[code]
    d = DD[code]
    ph = ('<div class="ph bar"><h3>%s</h3><span class="sub">%s · %s · %s</span><div class="acts"><span class="st planned"><i class="sd"></i>Planned</span></div></div>' % (d['title'], d['key'], n, d['scope']))
    entry = ('<div class="card" style="gap:8px"><div style="display:flex;align-items:center;gap:8px"><span class="av2" style="background:var(--c%d)">%s</span><b style="font-weight:500">%s</b><span class="t3" style="font-size:12px">opened %s</span></div>%s</div>'
             % (d['by'][2], d['by'][1], d['by'][0], d['opened'], ''.join('<span class="t2">%s</span>' % t for t in d['body'])))
    prs = ('<div class="card" style="gap:2px"><div class="kv" style="height:auto;padding-bottom:4px"><b style="font-weight:500;color:var(--t1)">Linked pull requests</b></div>'
           '<span class="t3" style="font-size:12.5px">No pull request is linked to this issue.</span></div>')
    cm = ''.join('<div class="card" style="gap:6px"><div style="display:flex;align-items:center;gap:8px"><span class="av2" style="background:var(--c%d)">%s</span><b style="font-weight:500">%s</b><span class="t3" style="font-size:12px">%s</span></div><span class="t2">%s</span></div>' % (c, i, w, t, x)
                 for w, i, c, t, x in d['comments'])
    acts = ('<div style="display:flex;gap:8px;align-items:center"><span class="ghost" role="button">%s Open on %s</span><span class="btn" role="button">Start a thread</span></div>' % (svg('i-share'), n))
    left = '<div class="blk" style="gap:12px">%s%s%s%s</div>' % (acts, entry, prs, cm)
    facts = ('<div class="card" style="gap:2px"><div class="kv"><span>State</span><b><span style="display:inline-flex;align-items:center;gap:8px" aria-label="Issue state, Open">%s Open<span class="st planned"><i class="sd"></i>Planned</span></span></b></div>'
             '<div class="kv"><span>Tracker</span><b>%s</b></div><div class="kv"><span>Author</span><b>%s</b></div>'
             '<div class="kv"><span>Assignees</span><b>%s</b></div><div class="kv"><span>Labels</span><b style="display:flex;gap:4px;align-items:center">%s</b></div>'
             '<div class="kv"><span>Opened</span><b>%s</b></div><div class="kv"><span>Updated</span><b>%s</b></div></div>'
             % (svg('i-rec'), n, d['by'][0], people(*d['assign']), ''.join(lab(a, b) for a, b in d['labels']), d['opened'], d['updated']))
    threads = ('<div class="card" style="gap:6px"><div class="kv" style="height:auto"><b style="font-weight:500;color:var(--t1)">Linked threads</b></div>'
               '<span class="t3" style="font-size:12.5px">No thread is linked to this issue yet.</span><span class="ghost sm" role="button" style="align-self:flex-start;margin-top:4px">%s Start a thread from this issue</span></div>' % svg('i-plus'))
    right = '<div class="blk" style="gap:10px">%s%s</div>' % (facts, threads)
    return frame(sid, '%s: issue detail' % n, 'Planned',
                 list_note(n, SCOPE_WORDS[code]) + 'The page is the GitHub detail with this tracker’s name: Open on %s, Start a thread, the description, “Linked pull requests” (the tracker’s own report, empty when it reports none; which of these four report any is not in the contract), the first 50 comments oldest first, the Facts (the state is Open or Closed with a Planned note, the change controls are Planned) and the linked threads. '
                 % n + 'No comment box and no activity events: the code draws neither.' + SAMPLE,
                 DET[:DA] + ph + '<div class="cols">' + left + right + '</div></div>' + DET[DEND:])


for c, s in [('GL', 'issues-gitlab-detail'), ('AZ', 'issues-azure-detail'), ('FJ', 'issues-forgejo-detail'), ('LN', 'issues-linear-detail')]:
    new_html[s] = detail_frame(c, s)

# narrow list (Linear)
PH = stage_of('t3gap-issues-phone')
pa = PH.index('<div class="phone app">')
pb = PH.index('<div class="phone app">', pa + 10)
first_phone = PH[pa:pb]
pl = ('<div class="prow"><b style="font-weight:500"><span class="t3" style="font-weight:400;margin-right:6px">%s</span>%s</b><span class="t3" style="font-size:12px;display:block;max-width:100%%;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">Linear · opened by %s%s</span>'
      '<span style="display:flex;gap:6px;align-items:center">%s%s<span class="t3" style="font-size:12px;margin-left:auto">%s</span></span></div>')
prows = ''.join(pl % (k, t, by, (' · ' + cw) if cw else '', '<span class="pillx">%s</span>' % ('Closed' if cl else 'Open'), lab(lb[0][0], lb[0][1]), age) for k, t, by, lb, cl, _p, age, *cw0 in DATA['LN']['rows'] for cw in [cw0[0] if cw0 else ''])
head_phone = first_phone[:first_phone.index('<div class="list">')]
head_phone = once(head_phone, '<span class="pill on">Open · 6</span><span class="pill">Closed · 14</span><span class="pill">All</span>', '<span class="pill">Open · 2</span><span class="pill">Closed · 1</span><span class="pill on">All</span>')
new_html['issues-linear-list-narrow'] = frame(
    'issues-linear-list-narrow', 'Linear: issues list on a phone', 'Planned',
    list_note('Linear', 'On a phone the tracker joins the filters in one sheet.') + 'Each row is the title, the key and tracker with who opened it, the state word, the first label and the age. Linear’s own state names are not drawn.' + SAMPLE,
    '<div class="phonepair">%s<div class="list">%s</div></div></div>' % (head_phone, prows))

# ---------------------------------------------------------------- relabel two old frames, fix win-folder-error
mm = sec(out, 't3gap-tracker-token-rejected')
s_old = mm.group(0)
s_new = once(s_old, '<span class="sbb-label">Beta</span></h2><p>Beta. The tracker answered', '<span class="sbb-label">Planned</span></h2><p>Planned: the app has no Rejected chip. The rows come from the keychain alone (see issues-linear-connect-needs-attention for what is built); a token the tracker refuses can only show once reading is built. The tracker answered')
out = out[:mm.start()] + s_new + out[mm.end():]
mm = sec(out, 't3gap-tracker-host-unreachable')
s_old = mm.group(0)
s_new = once(s_old, '<span class="sbb-label">Beta</span></h2><p>Beta. When the address', '<span class="sbb-label">Planned</span></h2><p>Planned: the app has no Can’t reach chip. The rows come from the keychain alone (see issues-linear-connect-needs-attention for what is built); an address that does not answer can only show once reading is built. When the address')
out = out[:mm.start()] + s_new + out[mm.end():]

mm = sec(out, 'win-folder-error')
s_old = mm.group(0)
s_new = once(s_old, '<span class="ghost sm dis" role="button" aria-disabled="true"><svg class="ic sm" aria-hidden="true"><use href="#i-up"/></svg> Up</span><code class="mono">D:\\Backups',
             '<span class="ghost sm" role="button"><svg class="ic sm" aria-hidden="true"><use href="#i-up"/></svg> Up</span><code class="mono">D:\\Backups')
s_new = once(s_new, 'Up and “Add this folder” are both off after a failed read, so Retry or Close is the way out.',
             'Up is on: with no listing to ask for a parent, it works from the path that failed (here D:\\, the folder above D:\\Backups; at a root it stays off). “Add this folder” is off after a failed read, so Up, Retry or Close is the way out.')
out = out[:mm.start()] + s_new + out[mm.end():]

# ---------------------------------------------------------------- place
def place(after_sid, sids):
    global out
    m = sec(out, after_sid)
    out = out[:m.end()] + ''.join('\n' + new_html[s] for s in sids) + out[m.end():]


place('t3gap-tracker-host-unreachable', CONNECT)
place('t3gap-issue-chip-phone', READ)
TOC = {
    'issues-gitlab-connect-replace': 'GitLab: replace the saved token', 'issues-gitlab-connect-refused-address': 'GitLab: the address is refused',
    'issues-azure-connect-address-required': 'Azure DevOps: organisation and token', 'issues-azure-connect-narrow': 'Azure DevOps: token dialog on a phone',
    'issues-forgejo-connect-keychain-unavailable': 'Forgejo: the keychain cannot keep the token', 'issues-forgejo-connect-remove': 'Forgejo: remove the saved token',
    'issues-linear-connect-enter': 'Linear: API token', 'issues-linear-connect-needs-attention': 'Linear: needs attention',
    'issues-gitlab-not-readable': 'GitLab: issues cannot be read yet (Planned)', 'issues-gitlab-list': 'GitLab: issues list (Planned)', 'issues-gitlab-detail': 'GitLab: issue detail (Planned)',
    'issues-azure-list': 'Azure DevOps: issues list (Planned)', 'issues-azure-detail': 'Azure DevOps: issue detail (Planned)', 'issues-forgejo-list': 'Forgejo: issues list (Planned)',
    'issues-forgejo-detail': 'Forgejo: issue detail (Planned)', 'issues-linear-list': 'Linear: issues list (Planned)', 'issues-linear-detail': 'Linear: issue detail (Planned)',
    'issues-linear-list-narrow': 'Linear: issues list on a phone (Planned)'}
assert set(TOC) == set(NEW)
link = lambda s: '<a href="#%s">%s</a>' % (s, TOC[s])
for after, sids in [('t3gap-tracker-host-unreachable', CONNECT), ('t3gap-issue-chip-phone', READ)]:
    anchor = re.search(r'<a href="#%s">[^<]*</a>' % after, out)
    assert anchor and len(re.findall(r'<a href="#%s">' % after, out)) == 1
    out = out[:anchor.end()] + ''.join(link(s) for s in sids) + out[anchor.end():]
out = once(out, 'Sample data, not a real workspace. %d screens' % n_before, 'Sample data, not a real workspace. %d screens' % (n_before + len(NEW)))

# ================================================================ checks and write
assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
for sid in NEW:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert ('href="#%s"' % sid) in out, sid
    assert '@@' not in s, sid
    assert ('sbb-label">Beta</span>' in s) == (sid in CONNECT), sid
    assert ('sbb-label">Planned</span>' in s) == (sid in READ), sid
# bytes outside the new sections, the three edited sections, the TOC links and the count are identical
check = out
for sid in NEW:
    check = check.replace('\n' + sec(check, sid).group(0), '', 1).replace(link(sid), '', 1)
check = check.replace('%d screens' % (n_before + len(NEW)), '%d screens' % n_before, 1)
edited = RELABEL + ['win-folder-error']
for sid in edited:
    assert sec(check, sid).group(0) != sec(src, sid).group(0), sid
for sid in edited:
    a, b = sec(check, sid), sec(src, sid)
    check = check[:a.start()] + b.group(0) + check[a.end():]
assert check == src, 'bytes outside the changed frames changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames added, %d changed' % (OUT, len(NEW), len(edited)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames added, %d changed' % (len(NEW), len(edited)))
