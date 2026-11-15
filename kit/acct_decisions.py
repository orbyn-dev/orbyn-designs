"""Decisions of record applied to existing Engineer frames (Products Research on Parts B, C and D; the coordinator's Part D list). apply(s) -> s.
Each step asserts what it changed, so a frame that moved fails loudly."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from acct_lib import svg, dlg, ic  # noqa: E402

PLANNED = '<span class="st planned"><i class="sd"></i>Planned</span>'


def span(s, sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + 10


def edit(s, sid, fn):
    a, b = span(s, sid)
    new = fn(s[a:b])
    return s[:a] + new + s[b:]


def rep(sec, old, new, count=1, must=True):
    if old not in sec:
        if must:
            raise AssertionError('missing %r' % old[:80])
        return sec
    return sec.replace(old, new, count) if count else sec.replace(old, new)


def desc(sec, old, new):
    """Replace text inside the frame's description paragraph (the <p> right after the <h2>)."""
    m = re.search(r'(<h2>.*?</h2><p>)(.*?)(</p>)', sec, re.S)
    assert m, 'no description'
    body = m.group(2)
    assert old in body, 'description missing %r' % old[:80]
    return sec[:m.start(2)] + body.replace(old, new, 1) + sec[m.end(2):]


def add_desc(sec, extra):
    m = re.search(r'(<h2>.*?</h2><p>)(.*?)(</p>)', sec, re.S)
    return sec[:m.end(2)] + ' ' + extra + sec[m.end(2):]


def remove_section(s, sid):
    a, b = span(s, sid)
    s = s[:a] + s[b:]
    s, n = re.subn(r'<a href="#%s">.*?</a>' % re.escape(sid), '', s, count=1)
    assert n == 1, 'nav link for %s' % sid
    return s


def add_section(s, after_id, sid, html):
    a, b = span(s, after_id)
    s = s[:b] + html + s[b:]
    m = re.search(r'<a href="#%s">.*?</a>' % re.escape(after_id), s)
    h2 = re.search(r'<h2>(.*?)</h2>', html, re.S).group(1)
    return s[:m.end()] + '<a href="#%s">%s</a>' % (sid, h2) + s[m.end():]


def retitle(s, sid, new_h2):
    a, b = span(s, sid)
    sec = s[a:b]
    old = re.search(r'<h2>(.*?)</h2>', sec, re.S).group(1)
    sec = sec.replace('<h2>%s</h2>' % old, '<h2>%s</h2>' % new_h2, 1)
    s = s[:a] + sec + s[b:]
    s = s.replace('<a href="#%s">%s</a>' % (sid, old), '<a href="#%s">%s</a>' % (sid, new_h2), 1)
    return s


# ====================================================================== welcome: three steps
def stepper(n, total=3):
    return ('<div class="stepper" aria-label="Step %d of %d">%s<span class="t3" style="font-size:12px">Step %d of %d</span></div>'
            % (n, total, ''.join('<i class="%s"></i>' % ('on' if i < n else '') for i in range(total)), n, total))


STEP_PAT = re.compile(r'<div class="stepper" aria-label="Step \d of \d">(?:<i class="[a-z]*"></i>)+<span class="t3" style="font-size:12px">Step \d of \d</span></div>')


def welcome(s):
    s = remove_section(s, 'welcome-computers')
    s = remove_section(s, 'welcome-computers-found')

    def agents(sec):
        n = len(STEP_PAT.findall(sec))
        assert n >= 1, 'stepper'
        sec = STEP_PAT.sub(stepper(1), sec)
        sec = sec.replace('Step 2 of 5', 'Step 1 of 3')
        return sec
    for sid in ('welcome-agents', 'welcome-agents-none', 'welcome-agents-checking', 'welcome-agents-narrow'):
        s = edit(s, sid, agents)
    s = edit(s, 'welcome-agents', lambda sec: add_desc(rep(sec, 'These are the agents on this computer and what each one still needs.</p>',
            'These are the agents on this computer and what each one still needs.</p><p class="t3" style="font-size:12.5px;margin-top:-6px">This computer: Sam’s MacBook Pro · macOS 15. Orbyn’s service runs here.</p>'),
            'The beta welcome has three steps: Agents, Add a project and Agent history. The computer Orbyn runs on is one line of text here, not a step; setting up other computers is outside the beta. Orbyn installs no toolchain: a missing tool shows the vendor’s steps and Check again.'))

    def intro(sec):
        sec = rep(sec, 'Choose how agents ask', 'Import agent history')
        sec = rep(sec, 'Supervised, Auto edits, Auto or Full access', 'Bring in past Claude Code and Codex sessions')
        sec = rep(sec, 'Connect an agent', 'Check your agents')
        sec = rep(sec, 'Claude Code, Codex or any ACP agent', 'What each one still needs')
        return desc(sec, 'Three short steps on first launch, each skippable.', 'Three short steps on first launch, each skippable: Agents, Add a project and Agent history.')
    s = edit(s, 'welcome', intro)

    def addp(sec):
        sec = rep(sec, 'You can import past agent sessions later in Settings › Providers.', 'Next, you can bring in past agent sessions. You can also do it later in Settings › Providers.')
        return sec
    s = edit(s, 'welcome-add-project-added', addp)
    s = edit(s, 'welcome-add-project', addp)
    s = edit(s, 'welcome-add-project', lambda sec: rep(sec, 'A quiet line points to Settings › Providers for importing past agent sessions; it is text, not a control.',
                                                       'A quiet line says the next step brings in past agent sessions; it is text, not a control.', must=False))

    def access(sec):
        sec = STEP_PAT.sub('<div class="t3" style="font-size:12px">Not a welcome step · also in Settings › Chat</div>', sec)
        sec = sec.replace('Auto-accept edits', 'Auto edits')
        return desc(sec, 'Step 3 of 3. The four access modes', 'Not a step in the beta welcome (the three steps are Agents, Add a project and Agent history); the same choice is made in Settings › Chat as the default access mode, and this frame is the reference for it. The four access modes')
    s = edit(s, 'welcome-access', access)
    s = retitle(s, 'welcome-access', 'Settings · Chat: the default access mode (was a welcome step)')

    # ---- new step 3: agent history import (K36)
    def hist(sid, h2, d, inner):
        base = span(s, 'welcome-add-project-added')
        sec = s[base[0]:base[1]]
        i = sec.index('<main')
        sec = sec[:i] + ('<main class="emain "><div class="ecol"><div class="doc" style="max-width:720px;gap:14px">' + stepper(3) + inner + '</div></div></main></div></div></div></section>')
        sec = rep(sec, 'id="welcome-add-project-added"', 'id="%s"' % sid)
        sec = re.sub(r'<h2>.*?</h2><p>.*?</p>', lambda m: '<h2>%s</h2><p>%s</p>' % (h2, d), sec, count=1, flags=re.S)
        return sec

    def row(on, name, proj, when):
        return ('<div class="pc-row" style="grid-template-columns:22px minmax(0,1fr) 150px 70px"><span><span class="tgl%s" role="switch" aria-checked="%s" style="transform:scale(.8)"></span></span><span><b>%s</b></span><span class="t3">%s</span><span class="t3">%s</span></div>'
                % (' on' if on else '', 'true' if on else 'false', name, proj, when))
    foot = '<div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><span class="ghost">Back</span><div style="display:flex;gap:8px">%s</div></div>'
    found = ('<h4 style="font-size:22px">Bring in your agent history</h4><p class="t3" style="font-size:13px">Orbyn found sessions that Claude Code and Codex kept on this computer from before Orbyn. Choose the ones to import as threads. Nothing in the agents’ own history is changed.</p>'
             '<div class="tbl"><div class="pc-row" style="grid-template-columns:22px minmax(0,1fr) 150px 70px;color:var(--t3);font-size:11.5px;min-height:28px"><span></span><span>Session</span><span>Project</span><span>Last used</span></div>'
             + row(True, 'Fix login redirect', 'orbyn-engineering', '6 Nov') + row(True, 'Sync conflict on rename', 'orbyn-engine', '5 Nov') + row(True, 'Try the calendar feed token', 'orbyn-planner', '2 Nov') + row(False, 'Why is CI slow?', 'orbyn-engineering', '28 Oct')
             + '</div><span class="t3" style="font-size:12px">Found 42 sessions in 6 projects. 3 chosen. You can import more later in Settings › Providers.</span>'
             + foot % '<span class="ghost">Skip</span><span class="btn">Import 3 sessions</span>')
    s = add_section(s, 'welcome-add-project-added', 'welcome-history', hist(
        'welcome-history', 'Welcome: Agent history',
        'Step 3 of 3 (K36). The last step offers to bring in past sessions from Claude Code and Codex found on this computer. The three most recent are chosen; Select all and Scan again are in Settings › Providers. Skip leaves the history where it is. Nothing in the agents’ own history changes.', found))
    none = ('<h4 style="font-size:22px">Bring in your agent history</h4><p class="t3" style="font-size:13px">Orbyn didn’t find past sessions from Claude Code or Codex on this computer. You can look again later in Settings › Providers.</p>'
            + foot % '<span class="ghost">Scan again</span><span class="btn">Finish</span>')
    s = add_section(s, 'welcome-history', 'welcome-history-none', hist('welcome-history-none', 'Welcome: Agent history, nothing found',
                                                                       'When no past sessions are found the step says so plainly and offers Scan again; Finish ends the welcome. Nothing is an error.', none))
    prog = ('<h4 style="font-size:22px">Bringing in your agent history</h4><p class="t3" style="font-size:13px">Importing 3 sessions as threads. You can keep using Orbyn while this runs.</p>'
            '<div class="ac-prog"><div class="ac-bar" role="progressbar" aria-valuenow="66" aria-valuemin="0" aria-valuemax="100"><i style="width:66%"></i></div><small><span>Importing…</span><span>2 of 3</span></small></div>'
            + foot % '<span class="ghost">Run in background</span><span class="btn dis">Finish</span>')
    s = add_section(s, 'welcome-history-none', 'welcome-history-importing', hist('welcome-history-importing', 'Welcome: Agent history, importing',
                                                                                  'Importing shows progress as sessions are read; Run in background closes the welcome and the import carries on. Finish turns on when it is done.', prog))

    def reopen(sec):
        sec = rep(sec, 'Two steps are unfinished: Agents and Add a project.', 'Two steps are unfinished: Add a project and Agent history.')
        sec = rep(sec, '<b>Finished steps</b><small>Your computer</small>', '<b>Finished steps</b><small>Agents</small>')
        return add_desc(sec, 'The welcome has three steps: Agents, Add a project and Agent history.')
    s = edit(s, 'welcome-reopen', reopen)
    return s


# ====================================================================== scopes: Planned (remote access)
CODE_PAT = re.compile(r'(<code>[a-z-]+:[a-z]+</code>)')


PL_PAT = re.compile(r'<span class="st planned"( style="[^"]*")?><i class="sd"></i>Planned</span>')


def scopes(s):
    pill = ' <span class="st planned" style="height:18px;padding:0 7px;font-size:11px;vertical-align:1px"><i class="sd"></i>Planned</span>'
    for sid in ('scopes-list', 'scopes-editor', 'scopes-request', 'scopes-revoked'):
        def f(sec, sid=sid):
            a = sec.index('<main')
            head, body = sec[:a], sec[a:]
            head = PL_PAT.sub(lambda m: '<span class="st planned"%s><i class="sd"></i>Planned: remote access</span>' % (m.group(1) or ''), head)
            body = PL_PAT.sub(lambda m: '<span class="st planned"%s><i class="sd"></i>Planned: remote access</span>' % (m.group(1) or ''), body)
            body = CODE_PAT.sub(lambda m: m.group(1) + pill, body)
            head = head.replace('(Planned)</h2>', '(Planned: remote access)</h2>', 1)
            sec = head + body
            return add_desc(sec, 'Outside clients are not in the beta; only the local checks are built (see Settings · Maintenance: local access). Every scope name a remote client could receive carries the Planned label.')
        s = edit(s, sid, f)
        s = s.replace('(Planned)</a>', '(Planned)</a>')
    s = re.sub(r'(<a href="#scopes-[a-z]+">[^<]*?)\(Planned\)</a>', lambda m: m.group(1) + '(Planned: remote access)</a>', s)
    s = edit(s, 'scopes-narrow', lambda sec: add_desc(sec, 'This is the local-access page in a narrow window and is part of the beta; the remote scope frames (list, editor, request, revoked) are Planned: remote access.'))
    s = edit(s, 'scopes-local', lambda sec: add_desc(sec, 'Beta: this page and the refused-request list are what is built. The scope frames that follow are Planned: remote access.'))
    return s


# ====================================================================== update tracks and toolchains
def tracks(s):
    s = edit(s, 'update-tracks', lambda sec: desc(sec, 'Stable is the only track that exists:', 'Nightly appears only when the release feed has a nightly track; until then Stable is the only live track:'))
    s = edit(s, 'device-setup-tools-android', lambda sec: add_desc(sec, 'This applies to every Android tool in the hub: Orbyn shows the vendor’s steps and Check again, and never installs the Android tools itself.'))
    s = edit(s, 'device-setup-platform-windows', lambda sec: add_desc(sec, 'Windows setup is Not verified: it follows the Android steps and has not been checked on a real Windows machine.'))
    return s


APP_RE = re.compile(r'<div class="app uni has-side collapsed" style="width:(\d+)px;height:(\d+)px">')


def narrow_panels(s):
    """Narrow frames whose panel tab strip sits under the window bar: the panel starts below the bar and the window is 800 px high (as in Part D's narrow frames)."""
    for sid in ('device-narrow-window', 'preview-more-moved'):
        def f(sec):
            sec, n = re.subn(r'<aside class="panel" style="([^"]*)">', lambda m: '<aside class="panel" style="%s;padding-top:44px">' % m.group(1), sec)
            assert n >= 1, sid
            sec, k = APP_RE.subn(lambda m: '<div class="app uni has-side collapsed" style="width:%spx;height:800px">' % m.group(1), sec, count=1)
            assert k == 1, sid
            return add_desc(sec, 'The panel’s tab strip starts below the window bar here, as in every narrow frame with a panel; it was hidden under the bar before.')
        s = edit(s, sid, f)
    return s


def apply(s):
    s = s.replace('Auto-accept edits', 'Auto edits')
    s = welcome(s)
    s = narrow_panels(s)
    s = scopes(s)
    s = tracks(s)
    import acct_decisions_d
    s = acct_decisions_d.apply(s)
    return s
