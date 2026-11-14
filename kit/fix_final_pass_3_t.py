"""Final visual pass, step 3, group t-* (19 frames) plus the Done-thread spinner frames and the GitLab heading (2026-11-13).
Idempotent; run from the repo root. Edits artifacts/engineer-designs.html only.

Frames (the 19 t-* sections that had no full by-eye pass): the Tools pages t-memory, t-memory-detail, t-memory-forget, t-memory-states,
t-gate, t-gate-log, t-gate-settings, t-skills, t-skills-empty, t-skills-no-match, t-skill, t-diagrams, t-diagrams-new, t-audit-start,
t-audit, t-audit-finding, t-inspect, t-inspect-empty and t-phone.

Defects found by the strict by-eye pass (every image opened, Light, Dark and Dim):
  U1  t-memory-states: the sidebar said Memory 148 beside a sheet whose first state is "No memories yet"
  U2  t-gate: the Changes requested chip sat 2 px under the header rule of the panel
  U3  t-gate-settings: "nothing leaves this machine" next to a model that runs on the person's own Claude sign-in (a claim the
      product cannot back); the CLI was called "grove review" (an old product name)
  U4  t-skills-no-match: the search "migrations" matches the built-in skill orbyn-data-migration that the same library lists
  U5  t-diagrams: Postgres and Push relay were two different widths in one column
  U6  t-diagrams-new: "Found 6 components and 9 calls" was done while "Reading 14 files" was still running
  U7  t-audit-start: "Nothing leaves this machine" (the audit runs on the person's Claude), and invented "About 5 minutes",
      "About 20 minutes" and "about 2M tokens"
  U8  t-audit: Low 5 in the tile and one Low row in the table
  U9  t-audit-finding: "try every token in about a day" (an invented time); the flagged line was line 57 (the link) while the
      finding is the token on line 56; a removal sign on a line that is not removed
  U10 t-inspect: hex rows of 8 bytes with offsets 0x10 apart; "Mach-O universal" over an arm64 header; "talks to ... only"
  U11 t-inspect-empty: the error wrapped and left "format." alone on a second line
  U12 t-phone: the memory just suggested appeared again in the saved list; the review gate showed 2 of its 3 findings
  U13 19 frames drew a spinner beside a Done, Stopped, Waiting-for-you, Offline, Waiting-for-limit or Not-started thread (the open
      thread's row in the left bar, and the status in the header of the Waiting-for-you frames)
  U14 thread-prs-refresh-failed-gitlab said pull requests where GitLab has merge requests
  U15 mcpaccess-expired: "Stopped" was drawn with a check mark
  U16 mcpaccess-url: the card asks for GitHub, the message above it asked for Linear
  U17 summary-crew-*: "3 of 4 tasks passed" over 2 passed rows, "2 of 3 checks passed" over 5 of 5, an open question in a Done thread,
      and a Claude Code lead with GPT-5.5 in the composer
  U18 acp-refused: "Your message is kept in the composer" over an empty composer
"""
import re

P = 'artifacts/engineer-designs.html'
h = open(P, encoding='utf-8').read()


def span(i):
    s = h.index('<section id="%s"' % i)
    return s, h.index('</section>', s) + 10


def sec(i):
    s, e = span(i)
    return h[s:e]


def put(i, t):
    global h
    s, e = span(i)
    h = h[:s] + t + h[e:]


def sub(i, old, new, count=1):
    """Replace old by new inside section i; a no-op when the new text is already there."""
    t = sec(i)
    if old not in t:
        assert new in t, (i, old[:90])
        return
    put(i, t.replace(old, new) if count == 0 else t.replace(old, new, count))


def sub_stage(i, old, new, count=0):
    """Same, but only after the description (inside the stage)."""
    t = sec(i)
    k = t.index('<div class="stage">')
    head, body = t[:k], t[k:]
    if old not in body:
        assert new in body, (i, old[:90])
        return
    put(i, head + (body.replace(old, new) if count == 0 else body.replace(old, new, count)))


def add_desc(i, sentence):
    t = sec(i)
    if sentence in t:
        return
    k = t.index('</p>')
    put(i, t[:k] + ' ' + sentence + t[k:])


T_IDS = [l.strip() for l in '''t-memory t-memory-detail t-memory-forget t-memory-states t-gate t-gate-log t-gate-settings t-skills
t-skills-empty t-skills-no-match t-skill t-diagrams t-diagrams-new t-audit-start t-audit t-audit-finding t-inspect t-inspect-empty
t-phone'''.split()]
SPIN_IDS = '''mcpaccess-allow mcpaccess-form mcpaccess-form-error mcpaccess-url mcpaccess-queued mcpaccess-resolved mcpaccess-expired
mcpaccess-error summary-work-group summary-outcomes summary-crew-collapsed summary-crew-expanded layout-medium layout-medium-panel
layout-small-sidebar acp-refused x-panel-offline x-chat-attach x-chat-ratelimit x-chat-compacting'''.split()
for i in T_IDS + SPIN_IDS + ['thread-prs-refresh-failed-gitlab']:
    assert '<section id="%s"' % i in h, i

# ------------------------------------------------------------------ U1
sub('t-memory-states', 'Memory<span class="n">148</span>', 'Memory')
add_desc('t-memory-states', 'The sidebar count is left off here: each of the three states has its own count.')

# ------------------------------------------------------------------ U2
sub('t-gate', '<div style="display:flex;gap:8px;align-items:center"><span class="st warn"><i class="sd"></i>Changes requested</span>',
    '<div style="display:flex;gap:8px;align-items:center;padding-top:10px"><span class="st warn"><i class="sd"></i>Changes requested</span>')

# ------------------------------------------------------------------ U3
sub('t-gate-settings', 'Your own agent reviews; nothing leaves this machine.', 'Your own agent does the review, with your own sign-in.')
sub('t-gate-settings', 'grove review', 'orbyn review', 0)

# ------------------------------------------------------------------ U4
sub_stage('t-skills-no-match', 'migrations', 'kubernetes')

# ------------------------------------------------------------------ U5
sub('t-diagrams', '<div class="dn" style="left:470px;top:48px">Postgres',
    '<div class="dn" style="left:470px;top:48px;width:134px;box-sizing:border-box">Postgres')
sub('t-diagrams', '<div class="dn" style="left:470px;top:190px">Push relay',
    '<div class="dn" style="left:470px;top:190px;width:134px;box-sizing:border-box">Push relay')

# ------------------------------------------------------------------ U6
sub('t-diagrams-new',
    '<div class="steps"><div class="step"><i class="spin"></i>Reading 14 files in orbyn-engine/memory</div><div class="step">'
    '<svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg>Found 6 components and 9 calls</div></div>',
    '<div class="steps"><div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg>'
    'Read 14 files in orbyn-engine/memory</div><div class="step"><i class="spin"></i>Finding components and calls</div></div>')

# ------------------------------------------------------------------ U7
sub('t-audit-start', 'A read-only review of this project, with a report you can keep. Nothing leaves this machine.',
    'A read-only review of this project, with a report you can keep. Nothing in your files is changed.')
sub('t-audit-start', 'What could go wrong, from the design. About 5 minutes.', 'What could go wrong, from the design. The quicker one.')
sub('t-audit-start', 'Every file, with line-level findings. About 20 minutes.', 'Every file, with line-level findings. It takes longer.')
sub('t-audit-start', 'Runs on your Claude · uses about 2M tokens', 'Runs on your Claude · uses tokens from your plan')
sub('t-audit-start', 'Threat model or source audit, read-only, with the cost up front.',
    'Threat model or source audit, read-only, with what it runs on stated up front.')

# ------------------------------------------------------------------ U8
t = sec('t-audit')
MORE = ('<div class="tr" style="grid-template-columns:minmax(0,1fr)"><span class="t3">4 more Low findings</span></div>')
if MORE not in t:
    anchor = 'Accepted</span></span></div>\n</div>'
    assert anchor in t
    t = t.replace(anchor, 'Accepted</span></span></div>' + MORE + '\n</div>', 1)
    put('t-audit', t)
sub('t-audit', 'api/src/share.rs:57', 'api/src/share.rs:56')

# ------------------------------------------------------------------ U9
sub('t-audit-finding', 'High · api/src/share.rs:57', 'High · api/src/share.rs:56')
sub('t-audit-finding', 'so someone could try every token in about a day.', 'so someone could keep trying tokens until one works.')
sub('t-audit-finding',
    '<div><span>56</span><span></span>let token = nanoid!(8);</div><div class="del"><span>57</span><span>−</span>'
    'let link = format!("/s/{token}");</div>',
    '<div class="del"><span>56</span><span>!</span>let token = nanoid!(8);</div><div><span>57</span><span></span>'
    'let link = format!("/s/{token}");</div>')

# ------------------------------------------------------------------ U10
sub('t-inspect', 'Mach-O universal, signed', 'Mach-O 64-bit, arm64, signed')
if '<b>0040</b>' in sec('t-inspect'):             # not yet renumbered (8 bytes a row: 0000, 0008, 0010, 0018, 0020)
    sub('t-inspect', '<b>0010</b>', '<b>0008</b>')
    sub('t-inspect', '<b>0020</b>', '<b>0010</b>')
    sub('t-inspect', '<b>0030</b>', '<b>0018</b>')
    sub('t-inspect', '<b>0040</b>', '<b>0020</b>')
assert all(('<b>%s</b>' % o) in sec('t-inspect') for o in ('0000', '0008', '0010', '0018', '0020'))
sub('t-inspect', 'The app talks to <span class="code">sync.orbyn.dev</span> only, and stores its keys in the macOS keychain.',
    'The host found in the app is <span class="code">sync.orbyn.dev</span>. Its keys are stored in the macOS keychain.')

# ------------------------------------------------------------------ U11
sub('t-inspect-empty', 'class="card" style="width:460px;height:140px', 'class="card" style="width:560px;height:140px')
sub('t-inspect-empty', 'class="banner err" style="width:460px"', 'class="banner err" style="width:560px"')

# ------------------------------------------------------------------ U12
sub('t-phone', '<div class="noteli"><b>Planner sync uses change tokens per zone, not timestamps</b><small>orbyn-planner · project</small></div>',
    '<div class="noteli"><b>Never empty the Trash; cleanup only moves files there</b><small>orbyn-engineering · project</small></div>')
if 'Test name doesn’t match the behaviour' not in sec('t-phone'):          # the third finding of the three the desktop frame lists
    sub('t-phone',
        '<div class="card" style="gap:4px"><span class="sev med">Medium</span><span style="color:var(--t1)">Token logged at debug level</span></div>',
        '<div class="card" style="gap:4px"><span class="sev med">Medium</span><span style="color:var(--t1)">Token logged at debug level</span></div>'
        '<div class="card" style="gap:4px"><span class="sev low">Low</span><span style="color:var(--t1)">Test name doesn’t match the behaviour</span></div>')
assert sec('t-phone').count('Test name doesn’t match the behaviour') == 1

# ------------------------------------------------------------------ U13 the left-bar row and the status follow the thread
ROW = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>'
ROW_NOW = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n">now</span></div>'
ROW_NEEDS = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><span class="dot amber"></span></span></div>'
ROW_QUIET = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><span class="dot"></span></span></div>'
NEEDS = ['mcpaccess-allow', 'mcpaccess-form', 'mcpaccess-form-error', 'mcpaccess-url', 'mcpaccess-queued', 'mcpaccess-error']
QUIET = ['x-chat-ratelimit', 'x-panel-offline']
KEEP = ['x-chat-compacting']                      # the thread is compacting: it is working
for i in SPIN_IDS:
    t = sec(i)
    if i in KEEP:
        assert ROW in t and 'Compacting' in t, i
        continue
    if ROW in t:
        t = t.replace(ROW, ROW_NEEDS if i in NEEDS else ROW_QUIET if i in QUIET else ROW_NOW, 1)
    else:
        assert any(r in t for r in (ROW_NOW, ROW_NEEDS, ROW_QUIET)), i
    if i in NEEDS:
        # the header of a thread waiting for the person says so with the amber dot, not a spinner
        t = t.replace('<span class="status"><i class="spin" aria-label="Waiting"></i>Waiting for you',
                      '<span class="status"><span class="dot amber"></span>Waiting for you', 1)
        assert 'aria-label="Waiting"' not in t, i
        # two threads of the project now wait for the person (this one and Project icon picker): the project's count says 2
        assert t.count('<span class="dot amber"></span></span></div>') >= 2, i
        t = t.replace('orbyn-engineering<span class="n amber">1</span>', 'orbyn-engineering<span class="n amber">2</span>', 1)
    put(i, t)


# ------------------------------------------------------------------ U15 a stopped request is not drawn with a check mark
sub('mcpaccess-expired', '<use href="#i-check"/></svg>Stopped · 3m 2s', '<use href="#i-minus"/></svg>Stopped · 3m 2s')

# ------------------------------------------------------------------ U16 the card asks for GitHub, the message above it said Linear
sub('mcpaccess-url', 'To file the issue I need your Linear workspace.', 'To link this change I need you signed in to GitHub.')

# ------------------------------------------------------------------ U17 the crew summary adds up and its thread is the crew's lead
# Rows: Claude Code redirect.ts passed (2 of 2 checks), Codex tests passed (3 of 3), OpenCode review (1 of 1) and Claude Code docs stopped
# at its budget: 3 of 4 tasks passed, 6 of 6 checks passed. A Done thread has no open question, and its lead is Claude Code.
for i in ('summary-crew-collapsed', 'summary-crew-expanded'):
    sub(i, '3 of 4 tasks passed · 2 of 3 checks passed · 1 claim not verified', '3 of 4 tasks passed · 6 of 6 checks passed · 1 claim not verified')
    sub(i, '<span class="pick">GPT-5.5<svg', '<span class="pick">Opus 5.5<svg')
t = sec('summary-crew-expanded')
if 'Asked you a question' in t:
    row1 = re.search(r'<div class="pa-w"><span>(<svg.*?</svg>)</span>', t, re.S).group(1)
    t = t.replace('<span><span class="dot amber"></span></span><span><b style="font-weight:400;color:var(--t1)">OpenCode</b>',
                  '<span>' + row1 + '</span><span><b style="font-weight:400;color:var(--t1)">OpenCode</b>', 1)
    t = t.replace('Asked you a question', 'Passed · 1 of 1 check', 1)
    put('summary-crew-expanded', t)
assert 'Asked you a question' not in sec('summary-crew-expanded')

# ------------------------------------------------------------------ U18 "Your message is kept in the composer" with the composer showing it
t = sec('acp-refused')
KEPT = '<span class="txt">Run the tests.</span>'
if KEPT not in t:
    assert t.count('<span class="phd">Ask anything, @ to add files, / for commands</span>') == 1
    put('acp-refused', t.replace('<span class="phd">Ask anything, @ to add files, / for commands</span>', KEPT, 1))

# ------------------------------------------------------------------ U14 GitLab has merge requests
G = 'thread-prs-refresh-failed-gitlab'
sub_stage(G, '3 linked pull requests', '3 linked merge requests')
sub_stage(G, 'Link a pull request…', 'Link a merge request…')
sub_stage(G, 'aria-label="Link a pull request"', 'aria-label="Link a merge request"')
sub_stage(G, 'PRs 3<span class="d red"></span>', 'MRs 3<span class="d red"></span>')
sub_stage(G, 'class="prchip on" role="button" aria-haspopup="dialog" aria-expanded="true" aria-label="Pull requests"',
          'class="prchip on" role="button" aria-haspopup="dialog" aria-expanded="true" aria-label="Merge requests"')
sub_stage(G, 'class="prpop" role="dialog" aria-label="Pull requests"', 'class="prpop" role="dialog" aria-label="Merge requests"')

open(P, 'w', encoding='utf-8').write(h)
print('ok')
