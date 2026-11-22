#!/usr/bin/env python3
"""Engineer page: small fixes 5, three items from the lead, checked against the app code (read only: app origin/main 4b202726d).

1. Welcome page: "Address and API token" -> "Host and API token" (the app's shared trackerLine: model.ts). Five t3gap-welcome-page frames carried it (and four of them read GitLab as plain \"API token\", which trackerLine does not: GitLab is a host and token tracker);
   engine-picker-welcome-agents never did. That frame's Factory Droid row is corrected to the app's welcomeModel (detail "Not signed in", button "Sign in").
2. Issues (app #1186, #1190, and the coordinator's correction from Eng 4):
   - The Linked pull requests card is hidden unless the tracker reports one (IssueDetail.tsx), and linked pull requests and the close reason are Planned for the beta:
     the Beta detail frames draw no card; the frames that exist to show pull requests or "Closed as not planned" become Planned; Beta frames draw plain Closed.
   - GitLab / Azure DevOps / Forgejo scope comes only from the project's git remotes whose host matches the connection's address; a connection made in the dialog keeps no scope.
     Linear has no remote: the team key stays Planned (issues-linear-connect-team-key).
   - Tracker connect states (#1190: 480 px address dialogs, the attention banner above the group, narrow rows) were compared with the frames; no picture drifted.
3. Start issue (app #1187): EngineStatus.start_issue and the labels signed_out / start_failed are in the service. The web draws the row note (the message), the Signed out
   status with the sign-in command, the detail's error banner with Check again and the Login row; it does not draw the two provider labels (providerLabels.ts has no
   word for them), the Version row note, or any start state in the picker or on the Welcome row. engine-acp-list-signed-out is therefore Beta; the others stay Planned,
   with captions that say what is built. Mode refusal for managed:false engines (unmanaged-modes) is still unmerged: those frames are untouched.

Idempotent: does nothing once the new wording is in. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted; the bytes outside the changed sections
(and outside the changed TOC lines) are asserted identical; no frame is added or removed, so the screen count is unchanged."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

if 'Start issue (merged, orbyn-engineering #1187)' in src and 'Address and API token' not in src:
    print('already applied: nothing to do')
    sys.exit(0)

SEC_RE = re.compile(r'<section id="([^"]+)">(.*?)</section>', re.S)
n_sections = len(re.findall(r'<section id=', src))
assert n_sections == len(SEC_RE.findall(src))
changed = set()
toc_changed = set()


def edit_sec(sid, fn):
    global out
    ms = [m for m in SEC_RE.finditer(out) if m.group(1) == sid]
    assert len(ms) == 1, (sid, len(ms))
    m = ms[0]
    new = fn(m.group(0))
    if new != m.group(0):
        changed.add(sid)
        out = out[:m.start()] + new + out[m.end():]


def edit(sid, old, new, count=1):
    def f(s):
        assert s.count(old) == count, (sid, old[:100], s.count(old))
        return s.replace(old, new)
    edit_sec(sid, f)


def append_cap(sid, text):
    def f(s):
        i = s.index('</p>')
        return s[:i] + ' ' + text + s[i:]
    edit_sec(sid, f)


def toc_set(sid, planned):
    """The TOC line of a frame: its h2 text, with " (Planned)" after it when the frame is Planned."""
    global out
    sec = [m.group(0) for m in SEC_RE.finditer(out) if m.group(1) == sid][0]
    h2 = re.match(r'<section id="[^"]+"><h2>(.*?)</h2>', sec).group(1)
    base = re.sub(r'<span class="sbb-label">[^<]*</span>', '', h2)
    base = re.sub(r' \(Planned\)$', '', base)
    new = '<a href="#%s">%s</a>' % (sid, base + (' (Planned)' if planned else ''))
    ms = list(re.finditer(r'<a href="#%s">[^<]*</a>' % re.escape(sid), out))
    assert len(ms) == 1, (sid, len(ms))
    if ms[0].group(0) != new:
        toc_changed.add(sid)
        out = out[:ms[0].start()] + new + out[ms[0].end():]


def set_label(sid, new):
    """Beta <-> Planned: the label on the title, the first word of the caption, and the TOC line."""
    def f(sec):
        m = re.match(r'(<section id="[^"]+"><h2>)(.*?)(</h2><p>)(Beta|Planned)(\. )', sec)
        assert m, sid
        h2 = re.sub(r'<span class="sbb-label">[^<]*</span>', '', m.group(2))
        h2 = re.sub(r' \(Planned\)$', '', h2)
        return m.group(1) + h2 + '<span class="sbb-label">%s</span>' % new + m.group(3) + new + m.group(5) + sec[m.end():]
    edit_sec(sid, f)
    toc_set(sid, new == 'Planned')


def drop_pr_card(sid):
    """Remove the Linked pull requests card from the stage (one balanced div)."""
    def f(sec):
        st = sec.index('class="stage"')
        heads = [m.start() for m in re.finditer(re.escape('<b style="font-weight:500;color:var(--t1)">Linked pull requests'), sec) if m.start() > st]
        assert len(heads) == 1, (sid, len(heads))
        a = sec.rfind('<div class="card"', 0, heads[0])
        assert a > st
        depth, i = 0, a
        while True:
            o, c = sec.find('<div', i), sec.find('</div>', i)
            if o != -1 and o < c:
                depth += 1
                i = o + 4
            else:
                depth -= 1
                i = c + 6
                if depth == 0:
                    break
        return sec[:a] + sec[i:]
    edit_sec(sid, f)


# ---------------------------------------------------------------- 1. Host and API token
WELCOME = ('t3gap-welcome-page', 't3gap-welcome-page-first-run', 't3gap-welcome-page-no-engine', 't3gap-welcome-page-trackers', 't3gap-welcome-page-narrow')
assert src.count('Address and API token') == 9
for sid in WELCOME:
    sec = [m.group(0) for m in SEC_RE.finditer(out) if m.group(1) == sid][0]
    edit(sid, 'Address and API token, kept in your keychain', 'Host and API token, kept in your keychain', sec.count('Address and API token'))
assert 'Address and API token' not in out
# GitLab's row on the Welcome page read "API token"; the app's trackerLine gives every tracker but GitHub and Linear "Host and API token"
for sid in ('t3gap-welcome-page', 't3gap-welcome-page-first-run', 't3gap-welcome-page-no-engine', 't3gap-welcome-page-narrow'):
    edit(sid, 'GitLab</b><small>API token, kept in your keychain', 'GitLab</b><small>Host and API token, kept in your keychain')

# engine-picker-welcome-agents: the Factory Droid row as welcomeModel.ts / WelcomePage.tsx draw a signed-out engine
edit('engine-picker-welcome-agents', '<small>Not signed in. Sign in with its own app, then try again.</small>', '<small>Not signed in</small>')
edit('engine-picker-welcome-agents', '<span class="ghost sm" role="button">Check again</span>', '<span class="ghost sm" role="button">Sign in</span>')
append_cap('engine-picker-welcome-agents', 'App check (origin/main 4b202726d, welcomeModel.ts and WelcomePage.tsx): a signed-out row reads “Not signed in” under the name, the status Needs sign-in and a Sign in button (it copies the engine’s sign-in command, or opens Settings · Providers when it has none). The Welcome row does not read start_issue, so the longer start-issue sentence is not drawn here. The Unmanaged and Not verified words are still not drawn on this page.')

# ---------------------------------------------------------------- 2. Issues
# 2a. the Linked pull requests card
CARD_DROP = ('t3gap-issue-detail', 'issues-detail-built', 't3gap-issue-detail-closed', 't3gap-issue-closed-date-detail', 't3gap-issue-closed-date-not-planned',
             't3gap-issue-detail-no-thread', 't3gap-issue-linked-empty', 't3gap-issue-linked-error', 't3gap-issue-detail-state-menu', 't3gap-issue-start-thread',
             't3gap-issue-chip-link', 't3gap-issue-chip-link-error')
for sid in CARD_DROP:
    drop_pr_card(sid)

PR_NOTE = ('Linked pull requests are Planned for the beta: the app hides the Linked pull requests card unless the tracker reports a pull request (orbyn-engineering #1186), '
           'so this frame draws none.')
edit('t3gap-issue-detail', 'description, linked pull requests (with “Closes this issue”) and the activity:', 'description and the activity:')
append_cap('t3gap-issue-detail', PR_NOTE)
edit('issues-detail-built', 'the Linked pull requests card, which the page draws on every issue (“No pull request is linked to this issue.” when empty); then the comments',
     'then the comments')
append_cap('issues-detail-built', 'The Linked pull requests card is not drawn: the app hides it unless the tracker reports a pull request (orbyn-engineering #1186), and linked pull requests are Planned for the beta (see t3gap-issue-linked-items). '
          'The earlier note that the page draws the card on every issue, saying “No pull request is linked to this issue.” when empty, is withdrawn.')
for sid in ('t3gap-issue-closed-date-detail', 't3gap-issue-detail-no-thread', 't3gap-issue-start-thread', 't3gap-issue-chip-link', 't3gap-issue-chip-link-error', 't3gap-issue-detail-state-menu'):
    append_cap(sid, PR_NOTE)
edit('t3gap-issue-linked-empty', 'Linked pull requests says so; a tracker that reports no pull requests looks the same, because the service sends an empty list for it. Linked threads offers Link to a thread…',
     'The Linked pull requests card is hidden when the tracker reports no pull request (orbyn-engineering #1186), so only Linked threads shows, and it offers Link to a thread…')
edit('t3gap-issue-linked-error', 'when only that fails, the pull requests and facts still show,', 'when only that fails, the facts still show (linked pull requests are Planned, and the card is hidden unless a pull request is reported),')

# 2b. frames that exist to show pull requests or a close reason are Planned; the Beta frames draw plain Closed
# the second phone of t3gap-issue-linked-phone drew the empty card; the app hides it when the tracker reports none
EMPTY_CARD = ('<div class="card" style="gap:2px"><div class="kv" style="height:auto;padding-bottom:4px"><b style="font-weight:500;color:var(--t1)">Linked pull requests</b></div>'
              '<span class="t3" style="font-size:12.5px;padding:2px 0 4px">No pull request is linked to this issue.</span></div>')
edit('t3gap-issue-linked-phone', EMPTY_CARD, '')
edit('t3gap-issue-linked-phone', 'The second phone shows nothing linked for pull requests and the thread links that could not be read, with Retry.',
     'The second phone shows the thread links that could not be read, with Retry; with no pull request reported it draws no pull request card.')
PLAN_PR = ('t3gap-issue-linked-items', 't3gap-issue-linked-many', 't3gap-issue-linked-phone')
for sid in PLAN_PR:
    set_label(sid, 'Planned')
    edit(sid, 'Beta: Engineering 4 builds the backend and Engineering 1 the interface.', 'Planned: Engineering 4 builds the backend and Engineering 1 the interface.')
    append_cap(sid, 'Linked pull requests are Planned for the beta: the card is drawn only when the tracker reports a pull request (orbyn-engineering #1186; the app hides it otherwise), and the Beta detail frames draw none.')
for sid in ('t3gap-issue-detail-closed', 't3gap-issue-closed-date-not-planned'):
    set_label(sid, 'Planned')
    edit(sid, 'Beta: Engineering 4 builds the backend and Engineering 1 the interface', 'Planned: Engineering 4 builds the backend and Engineering 1 the interface', 1)
    append_cap(sid, 'The close reason is Planned for the beta: Beta frames draw plain Closed (t3gap-issue-closed-date-detail), with the tracker’s own state name as a plain label where the reader has it. Closed as not planned needs the service to report the reason.')

PLAIN_GLYPH = re.compile(r'<svg class="ic sm" aria-hidden="true"( style="color:var\(--t3\)")? viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M6\.5 17\.5l11-11"/></svg>')


def plain_closed(sec):
    st = sec.index('class="stage"')
    head, stage = sec[:st], sec[st:]
    stage = PLAIN_GLYPH.sub(lambda m: '<svg class="ic sm" aria-hidden="true"%s><use href="#i-ok"/></svg>' % (m.group(1) or ''), stage)
    stage = stage.replace('Closed as not planned', 'Closed').replace('closed as not planned', 'closed')
    assert 'not planned' not in stage, re.findall('.{60}not planned.{20}', stage)
    return head + stage


NP_NOTE = 'Closed as not planned (the close reason) is Planned for the beta: the Beta frames draw plain Closed.'
PLAIN = {
    'issues-list-built': ('The state is a shape and a word: Open, Closed, or Closed as not planned (GitHub reports the reason).', 'The state is a shape and a word: Open or Closed. ' + NP_NOTE),
    't3gap-issue-chip-multiple': ('a tick for Closed (#391), a slashed ring for Closed as not planned (#388).', 'a tick for Closed (#391 and #388). ' + NP_NOTE),
    't3gap-issue-chip-list': ('an open ring, a closed ring with a tick, or a slashed ring for not planned.', 'an open ring or a closed ring with a tick. A slashed ring for not planned is Planned for the beta.'),
    't3gap-thread-details-issues-several': ('a tick for Closed (#391), a slashed ring for Closed as not planned (#388, GitHub only).', 'a tick for Closed (#391 and #388). A slashed ring for Closed as not planned (GitHub only) is Planned for the beta.'),
    't3gap-issue-closed-date-phone': None, 't3gap-issue-chip-phone': None, 't3gap-thread-details-issues-narrow': None,
}
for sid, cap in PLAIN.items():
    edit_sec(sid, plain_closed)
    if cap:
        edit(sid, cap[0], cap[1])
    else:
        append_cap(sid, NP_NOTE)

# 2c. the other trackers' detail frames: the card, as #1186 draws it
CARD_OLD = '(Planned: the app draws the card on every issue page, saying “No pull request is linked to this issue.” when empty)'
CARD_NEW = '(the app hides the card when the tracker reports none, orbyn-engineering #1186; linked pull requests are Planned for the beta)'
edit('issues-gitlab-detail', CARD_OLD, CARD_NEW)
edit('issues-azure-detail', CARD_OLD, CARD_NEW)
CARD_OLD2 = 'so no Linked pull requests card is drawn here (Planned; the app draws the card on every issue page, saying “No pull request is linked to this issue.” when empty).'
CARD_NEW2 = 'so no Linked pull requests card is drawn here (the app hides the card when there is none, orbyn-engineering #1186).'
edit('issues-forgejo-detail', CARD_OLD2, CARD_NEW2)
edit('issues-linear-detail', CARD_OLD2, CARD_NEW2)

# 2d. scope: only from the project's git remotes whose host matches the connection's address; a connection made in the dialog keeps no scope
for sid in ('issues-gitlab-list', 'issues-gitlab-detail'):
    edit(sid, 'taken from the project’s git remote when its host matches the connection (gitlab.com); the app has no scope field in the connect dialog.',
         'taken only from the project’s git remotes whose host matches the connection’s address (gitlab.com); a connection made in the dialog keeps no scope, and the dialog has no scope field.')
edit('issues-azure-list', 'taken from the project’s git remote when its host matches the connection; the app has no scope field in the connect dialog.',
     'taken only from the project’s git remotes whose host matches the connection’s address; a connection made in the dialog keeps no scope, and the dialog has no scope field.')
edit('issues-azure-detail', 'taken from the project’s git remote when its host matches the connection; the app has no scope field in the connect dialog.',
     'taken only from the project’s git remotes whose host matches the connection’s address; a connection made in the dialog keeps no scope, and the dialog has no scope field.')
for sid in ('issues-forgejo-list', 'issues-forgejo-detail'):
    edit(sid, 'taken from the project’s git remote when its host matches the connection; the app has no scope field in the connect dialog.',
         'taken only from the project’s git remotes whose host matches the connection’s address; a connection made in the dialog keeps no scope, and the dialog has no scope field.')
SCOPE_OLD = ('The app’s dialog has no scope field: the scope comes from the project’s git remote when its host matches the connection (Planned for this tracker; only GitHub’s is built), '
             'and with no remote and no scope the tracker reads nothing (issues-list-add-project).')
SCOPE_NEW = ('The dialog has no scope field and a connection made here keeps no scope: the scope comes only from the project’s git remotes whose host matches the connection’s address '
             '(Planned for this tracker; only GitHub’s is built), and with no matching remote the tracker reads nothing (issues-list-add-project).')
for sid in ('issues-gitlab-connect-replace', 'issues-gitlab-connect-refused-address', 'issues-azure-connect-address-required', 'issues-azure-connect-narrow',
            'issues-forgejo-connect-keychain-unavailable', 'issues-forgejo-connect-remove'):
    edit(sid, SCOPE_OLD, SCOPE_NEW)


edit('issues-list-add-project', 'comes from the project’s git remote when the remote’s host matches the connection (GitLab, Forgejo, Azure DevOps), or from a scope stored with the connection (Linear has no remote: its team key). With no remote and no scope',
     'comes only from the project’s git remotes whose host matches the connection’s address (GitLab, Forgejo, Azure DevOps); a connection made in the dialog keeps no scope. Linear has no remote: its connection stores a team key the person picks (Planned, issues-linear-connect-team-key). With no matching remote and no team key')

# ---------------------------------------------------------------- 3. start issue (app #1187)
SI_OLD = ('Start issue (Planned: Eng 4’s change is in the queue and the app has none today): EngineStatus.start_issue {kind: signed_out | failed, message, at}, the labels Signed out and Start failed, and for signed_out the auth logged_out. '
          'A row’s note is the issue message when there is one and the program name otherwise. The sentences are Orbyn’s own, never agent output: “&lt;Name&gt; isn’t signed in. Run &lt;command&gt;, then try again.” (no command: “&lt;Name&gt; isn’t signed in. Sign in with its own app, then try again.”) '
          'and “Couldn’t run &lt;Name&gt;. &lt;reason&gt;.”, the reason being “The agent did not answer its handshake” or “The agent did not open a session”. The longer forms with the program’s path and an exit code, '
          '“Couldn’t run &lt;path&gt;. It exited with code &lt;n&gt;.”, “… did not answer in time.” and “… could not be started.”, need the spawn layer: Planned, and not drawn here.')
SI_SHORT_OLD = ('Start issue sentences are Planned until Eng 4’s change merges: “Couldn’t run &lt;Name&gt;. &lt;reason&gt;.” with the core’s own reason (“The agent did not answer its handshake” or “The agent did not open a session”); '
                'the forms with the program’s path and an exit code need the spawn layer and are Planned, not drawn.')
SI_NEW = ('Start issue (merged, orbyn-engineering #1187): EngineStatus.start_issue {kind: signed_out | failed, message, at} and the labels signed_out and start_failed are in the service; for signed_out the auth becomes logged_out. '
          'The message is Orbyn’s own sentence, never agent output: “&lt;Name&gt; isn’t signed in. Run &lt;command&gt;, then try again.” (no command: “&lt;Name&gt; isn’t signed in. Sign in with its own app, then try again.”) '
          'and “Couldn’t run &lt;Name&gt;. &lt;reason&gt;.”, the reason being “The agent did not answer its handshake” or “The agent did not open a session”. '
          'What Settings · Providers draws from it today (app origin/main 4b202726d, ProviderTable.tsx and ProviderDetail.tsx): the row’s note is the message in place of the program name; a signed-out engine reads the Signed out status with its sign-in command when it has one; '
          'the detail shows the message in the error banner with Check again, and the Login row reads Not signed in with Copy sign-in command. '
          'Planned, because the web does not draw it: the Signed out and Start failed provider labels (providerLabels.ts has no word for them, so the app shows an empty chip), the Version row note, and any start state in the engine picker or on the Welcome row. '
          'The detail banner also puts “Couldn’t run &lt;path&gt;.” in front of the message when the engine’s path is known, which doubles the failed sentence; that is not drawn here. '
          'The longer forms with the program’s path and an exit code need the spawn layer: Planned, and not drawn.')
SI_SHORT_NEW = ('Start issue (merged, orbyn-engineering #1187): the service sends start_issue and the labels signed_out and start_failed. The app draws the row note (the message), the Signed out status with its command, the detail banner and the Login row; '
                'the two labels (no word for them in providerLabels.ts), the Version row note and any start state in the picker or on the Welcome row are Planned. '
                'Sentences: “Couldn’t run &lt;Name&gt;. &lt;reason&gt;.” with the core’s own reason (“The agent did not answer its handshake” or “The agent did not open a session”); the forms with the program’s path and an exit code need the spawn layer and are Planned, not drawn.')
n_long = n_short = 0
for m in list(SEC_RE.finditer(out)):
    sid = m.group(1)
    body = m.group(2)
    a, b = body.count(SI_OLD), body.count(SI_SHORT_OLD)
    if a or b:
        assert a <= 1 and b <= 1 and not (a and b), (sid, a, b)
        edit_sec(sid, lambda s: s.replace(SI_OLD, SI_NEW).replace(SI_SHORT_OLD, SI_SHORT_NEW))
        n_long += a
        n_short += b
assert (n_long, n_short) == (8, 13), (n_long, n_short)
assert SI_OLD not in out and SI_SHORT_OLD not in out

# the six captions that said an ACP engine never reads Signed out or that EngineStatus has no start_issue
set_label('engine-acp-list-signed-out', 'Beta')
edit('engine-acp-list-signed-out', 'The six ACP engines signed out is the shape agreed with Eng 2: a start issue of kind signed_out sets the engine’s auth to logged out and carries the sign-in command, so the row reads Signed out instead of Ready, with the command for Kiro (kiro-cli login) and Kimi Code (kimi login, which the agent also offers as an ACP terminal method, so the existing capture shows it). The other four name no command: their line stays the program and the sentence in the detail says how they sign in. Today an ACP engine never reads Signed out: its auth is Not applicable.',
     'The six ACP engines signed out: a start issue of kind signed_out (merged, orbyn-engineering #1187) sets the engine’s auth to logged out, so the row reads Signed out instead of Ready, with the sign-in command when the engine has one (Kiro: kiro-cli login; Kimi Code: kimi login, which the agent also offers as an ACP terminal method), and its note is the issue message in place of the program name. The other four name no command. Beta: the app draws the note, the Signed out status and the command. The new Signed out label itself is not drawn (providerLabels.ts has no word for it, so the app adds an empty chip beside the status); this frame leaves that chip out.')
edit('engine-new-signin', 'Planned: a start issue of kind signed_out (agreed with Eng 2) sets auth to logged out and shows the sign-in command, so a row reads Signed out.',
     'A start issue of kind signed_out (merged, orbyn-engineering #1187) sets auth to logged out and the row shows the sign-in command, so a row reads Signed out; the frame stays Planned for the other engines (Pi, Muse Code, OpenCode serve) and their hints.')
edit('engine-new-kiro-signed-out', 'The agreed start issue of kind signed_out sets its auth to logged out', 'The start issue of kind signed_out (merged, orbyn-engineering #1187) sets its auth to logged out')
edit('acp-status-list-mixed', 'Planned: Signed out and Start failed for an ACP engine. Today an ACP engine’s auth is Not applicable, so no ACP row reads Signed out, and EngineStatus has no start_issue (the agreed shape is start_issue {kind: signed_out | failed, message}); a row’s note',
     'Signed out is built for an ACP engine (a start issue of kind signed_out sets auth to logged out, orbyn-engineering #1187). Planned: the Start failed label, which the app has no word for (providerLabels.ts), so a failed engine reads Ready there today; a row’s note')
edit('acp-status-list-signed-out-narrow', 'Signed out for an ACP engine is the agreed start issue (kind signed_out), not in the code: today an ACP engine’s auth is Not applicable. The labels are built.',
     'Signed out for an ACP engine is the start issue of kind signed_out (merged, orbyn-engineering #1187), which the app draws as the status and the row note. The frame stays Planned for the arrangement: the rows stack the labels under the sentence here, which was not checked against the app at 560 px. The Unmanaged and Not verified labels are built.')
edit('engine-picker-open-states', 'Signed out and Start failed are Planned: the picker reads no sign-in state for an ACP engine, and EngineStatus has no start_issue field yet (the agreed shape is start_issue {kind signed_out|failed, message, at}).',
     'Signed out and Start failed are Planned: EngineStatus has start_issue (merged, orbyn-engineering #1187), but the picker (ModelPicker.tsx) reads no sign-in or start state for an ACP engine.')
edit('acp-status-list-signed-out-narrow', '(the sentence wraps under the name); Start issue (merged', '(the sentence wraps under the name). Start issue (merged')
edit('acp-status-picker-states', 'EngineStatus has no start_issue, and the sentences are Orbyn’s own (Eng 4), never the agent’s output.',
     'EngineStatus has start_issue (merged, orbyn-engineering #1187) but the picker does not read it, and the sentences are Orbyn’s own, never the agent’s output.')
edit('engine-acp-list-failed', 'a provider label (here Start failed; the word is not fixed).', 'a provider label (here Start failed; the service sends start_failed, and the app has no word for it yet).')

# ---------------------------------------------------------------- checks
assert 'Start issue (Planned' not in out
assert 'Planned until Eng 4’s change merges' not in out
for sid in ('engine-acp-list-signed-out',):
    assert 'class="sbb-label">Beta<' in [m.group(0) for m in SEC_RE.finditer(out) if m.group(1) == sid][0]

# a Beta frame of the Issues family draws no not-planned reason and no Linked pull requests card
for m in SEC_RE.finditer(out):
    sid, body = m.group(1), m.group(2)
    if re.match(r'(t3gap-issue|t3gap-thread-details-issues|issues-list-built|issues-detail-built)', sid) and 'class="sbb-label">Beta<' in body:
        st = body[body.index('class="stage"'):]
        assert 'not planned' not in st, sid
        assert 'Linked pull requests' not in st, sid


def strip(text):
    text = SEC_RE.sub(lambda m: '<section id="%s"></section>' % m.group(1) if m.group(1) in changed else m.group(0), text)
    return re.sub(r'<a href="#([^"]+)">[^<]*</a>', lambda m: '<a href="#%s"></a>' % m.group(1) if m.group(1) in toc_changed else m.group(0), text)


assert strip(src) == strip(out)
assert [m.group(1) for m in SEC_RE.finditer(src)] == [m.group(1) for m in SEC_RE.finditer(out)]
assert len(re.findall(r'<section id=', out)) == n_sections
print('changed %d frames, %d TOC lines:' % (len(changed), len(toc_changed)))
print(' '.join(sorted(changed)))
print('TOC:', ' '.join(sorted(toc_changed)))
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
else:
    open(PATH, 'w', encoding='utf-8').write(out)
