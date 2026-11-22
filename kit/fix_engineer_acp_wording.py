#!/usr/bin/env python3
"""Engineer page: ACP wording pass, from Eng 4's answers on the open questions (orbyn-designs #404, #406, #412, #413, #422), checked against the app code (read only).

What the code and Eng 4 say (they decide):
1. The row note "Not seen asking before it acts." is not planned and is not in the app. With a start issue the row note is the issue message; otherwise it is the program name (the engine's command, e.g. kiro-cli).
   Removed everywhere (list rows, Version rows, picker lines, host rows, captions). Ready rows read the program; Signed out and Start failed rows read the issue message. Unmanaged and Not verified stay.
2. start_issue (Planned until Eng 4's change merges): EngineStatus.start_issue {kind: signed_out | failed, message, at}; ProviderLabel signed_out / start_failed ("Signed out" / "Start failed"); signed_out also sets auth logged_out
   (Login row "Not signed in", plus the copyable command when there is one). Sentences: "<Name> isn’t signed in. Run <command>, then try again." (no command: "<Name> isn’t signed in. Sign in with its own app, then try again.") and
   "Couldn’t run <Name>. <reason>." with the reason one of the core's own words: "The agent did not answer its handshake" or "The agent did not open a session" (never agent output). The earlier forms with the program path and an exit code
   ("Couldn’t run <path>. It exited with code <n>." / "... did not answer in time." / "... could not be started.") need the spawn layer: they are Planned, and every frame now draws the new form as the primary Start failed sentence.
3. Kimi Code is managed (asks true): no Unmanaged, no Reviewer only. Checked on every frame; only Kiro, Factory Droid, Oh My Pi, Mistral Vibe and GLM carry them.
4. Both wordings exist in the app and are not unified: "<Name> can’t be gated by Orbyn, so it can’t write." (the router's not_managed refusal at a Crew run start) and "Orbyn cannot ask before it acts" (crew_role_reason: the Reviewer only tooltip;
   the thread's first-run notice stem is "Orbyn cannot ask before <Engine> acts."). Each stays where it belongs; the start-refused frames and the tier and picker frames now say which is which.
5. Saving a tier does not refuse a Builder mapping for a reviewer-only engine today: the router refuses a write pick at run start (pinned pick refused, never swapped). A save-time refusal is Planned, post-beta (lead ruling);
   the tier and writer-picker captions say so.
6. unmanaged-modes: a silent engine reports modes=[no_approvals], so engine_mode_refused fires at RUN START for Supervised or Auto edits (not at thread creation) with allowed=["no_approvals"], and the first-run notice comes first
   (engine_notice_required). Planned until unmanaged-modes merges.

Frames are edited in place (text, and a pill label where the sentence changed); ids stay. Idempotent: does nothing once no frame carries "Not seen asking before it acts.". `--out PATH` writes to PATH and leaves the artifact alone.
All counts asserted; the bytes outside the changed sections are asserted identical (TOC and screen count included: no frame is added or removed)."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

OLD_NOTE = 'Not seen asking before it acts.'
if OLD_NOTE not in src:
    print('already applied: nothing to do')
    sys.exit(0)

SEC_RE = re.compile(r'<section id="([^"]+)">(.*?)</section>', re.S)
n_sections = len(SEC_RE.findall(src))
assert n_sections == len(re.findall(r'<section id=', src))

ENGINES = {  # name: (program, command, reason)
    'Kiro': ('kiro-cli', 'kiro-cli login', 'The agent did not answer its handshake'),
    'Factory Droid': ('droid', None, 'The agent did not open a session'),
    'Oh My Pi': ('omp', None, 'The agent did not answer its handshake'),
    'Mistral Vibe': ('vibe-acp', None, 'The agent did not open a session'),
    'GLM': ('glm-acp-agent', None, 'The agent did not answer its handshake'),
    'Kimi Code': ('kimi', 'kimi login', 'The agent did not open a session'),
}
BY_PROGRAM = {v[0]: k for k, v in ENGINES.items()}


def signed_sentence(name):
    cmd = ENGINES[name][1]
    return ('%s isn’t signed in. Run %s, then try again.' % (name, cmd)) if cmd else ('%s isn’t signed in. Sign in with its own app, then try again.' % name)


def failed_sentence(name):
    return 'Couldn’t run %s. %s.' % (name, ENGINES[name][2])


changed = set()
cur = {'sid': None}


def edit_sec(sid, fn):
    """Apply fn(section_html) -> section_html on the one section; record it when it changed."""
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


def sids():
    return [m.group(1) for m in SEC_RE.finditer(out)]


SCOPE = re.compile(r'^(engine-acp-|engine-new-|engine-picker-|acp-status-|unmanaged-thread-|provider-|s-x-provider)')
NAME_ALT = '|'.join(re.escape(n) for n in ENGINES)
PROG_ALT = '|'.join(re.escape(p) for p in BY_PROGRAM)

# ---------------------------------------------------------------- 1. the row note: program name, or the issue message
def mech(s):
    # a list row's line "prog · Not seen ..." and a welcome row "prog · runs over ACP · Not seen ..."
    # host rows: the program name replaces the note
    s = re.sub(r'(<b[^>]*>(%s)</b><br><small[^>]*>Runs through the ACP host) · %s' % (NAME_ALT, re.escape(OLD_NOTE)),
               lambda m: '%s · %s' % (m.group(1), ENGINES[m.group(2)][0]), s)
    s = re.sub(r'(%s) · %s' % (PROG_ALT, re.escape(OLD_NOTE)), lambda m: m.group(1), s)
    s = re.sub(r'(runs over ACP) · %s' % re.escape(OLD_NOTE), r'\1', s)
    # a picker model line under an engine heading: the program of the engine named in the nearest heading above
    def pick(m):
        head = re.findall(r'<div class="mph"[^>]*>(%s)' % NAME_ALT, s[:m.start()])
        assert head, s[max(0, m.start() - 200):m.start()]
        return m.group(1) + ENGINES[head[-1]][0] + m.group(2)
    s = re.sub(r'(<b>Default</b><small[^>]*>)%s(</small>)' % re.escape(OLD_NOTE), pick, s)
    # Kimi Code's twin line
    s = s.replace('Asks before it acts. Not seen working on a real install.', ENGINES['Kimi Code'][0])
    return s


def version_rows(sid, kind_order, name):
    """Version rows of a detail page: <small>Unknown<br>NOTE</small>, one per state in kind_order ('prog', 'signed', 'failed')."""
    def f(s):
        pieces = s.split('<small>Unknown<br>%s</small>' % OLD_NOTE)
        assert len(pieces) == len(kind_order) + 1, (sid, len(pieces))
        res = pieces[0]
        for kind, rest in zip(kind_order, pieces[1:]):
            note = ENGINES[name][0] if kind == 'prog' else (signed_sentence(name) if kind == 'signed' else failed_sentence(name))
            res += '<small>Unknown<br>%s</small>' % note + rest
        return res
    edit_sec(sid, f)


for sid in sids():
    if SCOPE.match(sid):
        edit_sec(sid, mech)

# ---------------------------------------------------------------- 2. the start-issue sentences
FAILED_OLD = re.compile(r'Couldn’t run /usr/local/bin/(%s)\. (?:It exited with code 1\.|It could not be started\.|It did not answer in time\.)' % PROG_ALT)


def failed_new(s):
    s = FAILED_OLD.sub(lambda m: failed_sentence(BY_PROGRAM[m.group(1)]), s)
    # the provider label of an ACP row that failed is Start failed (ProviderLabel start_failed), not the older Can’t start
    def pill(m):
        return m.group(1) + '<span class="st err"><i class="sd"></i>Start failed</span>'
    pat = re.compile(r'(Couldn’t run (?:%s)\. The agent did not (?:answer its handshake|open a session)\.(?:(?!Couldn’t run).){0,500}?)<span class="st "><i class="sd"></i>Can’t start</span>' % NAME_ALT, re.S)
    return pat.sub(pill, s)


for sid in sids():
    if SCOPE.match(sid):
        edit_sec(sid, failed_new)

# the issue message as the row note of a Signed out row (the program was the line before)
SO_LINE = re.compile(r'(<small class="t3" style="font-size:12px">)(%s)(</small></span><span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end"><span class="st "><i class="sd"></i>Signed out)' % PROG_ALT)


def so_rows(s):
    return SO_LINE.sub(lambda m: m.group(1) + signed_sentence(BY_PROGRAM[m.group(2)]) + m.group(3), s)


for sid in sids():
    if SCOPE.match(sid):
        edit_sec(sid, so_rows)
def stack_rows(s):
    """Narrow window: a sentence in a row's note needs the width, so the labels drop under it (the grid keeps the mark and the text in two columns)."""
    assert s.count('grid-template-columns:28px minmax(0,1fr) auto auto"') == 6
    s = s.replace('grid-template-columns:28px minmax(0,1fr) auto auto"', 'grid-template-columns:28px minmax(0,1fr)"')
    assert s.count('flex-wrap:wrap;justify-content:flex-end"><span class="st') == 6
    s = s.replace('flex-wrap:wrap;justify-content:flex-end"><span class="st', 'flex-wrap:wrap;align-items:center;grid-column:2;padding-top:4px"><span class="st')
    assert s.count('</span><span></span></div>') == 6
    return s.replace('</span><span></span></div>', '</span></div>')


edit_sec('acp-status-list-signed-out-narrow', stack_rows)
edit('acp-status-list-signed-out-narrow', 'width:560px;height:740px', 'width:560px;height:930px')  # the six stacked rows need the room (the scan flagged 167 px clipped)

edit('engine-new-signin', 'Run kiro-cli login in a terminal.', signed_sentence('Kiro'))

STATE_ORDER = ['prog', 'signed', 'prog', 'failed']  # Installed, Signed out, Ready, Failed to start
for sid, nm in (('engine-acp-kiro-states', 'Kiro'), ('engine-acp-droid-states', 'Factory Droid'), ('engine-acp-omp-states', 'Oh My Pi'), ('engine-acp-vibe-states', 'Mistral Vibe'), ('engine-acp-glm-states', 'GLM')):
    version_rows(sid, STATE_ORDER, nm)
for sid in ('engine-new-kiro', 'engine-new-droid', 'engine-new-omp', 'engine-new-vibe', 'engine-new-glm'):
    nm = {'kiro': 'Kiro', 'droid': 'Factory Droid', 'omp': 'Oh My Pi', 'vibe': 'Mistral Vibe', 'glm': 'GLM'}[sid.split('-')[-1]]
    version_rows(sid, ['prog'], nm)
version_rows('engine-new-kiro-signed-out', ['signed'], 'Kiro')


def kimi_version_rows(s):
    """Kimi Code's Version rows had no note: they read the same way as the five others (program name, or the issue message)."""
    pieces = s.split('<small>Unknown</small>')
    assert len(pieces) == 5, len(pieces)
    notes = [ENGINES['Kimi Code'][0], signed_sentence('Kimi Code'), ENGINES['Kimi Code'][0], failed_sentence('Kimi Code')]
    res = pieces[0]
    for note, rest in zip(notes, pieces[1:]):
        res += '<small>Unknown<br>%s</small>' % note + rest
    return res


edit_sec('engine-acp-kimi-states', kimi_version_rows)

# ---------------------------------------------------------------- 3. captions
def append_cap(sid, text):
    def f(s):
        i = s.index('</p>')
        return s[:i] + ' ' + text + s[i:]
    edit_sec(sid, f)


SI = ('Start issue (Planned: Eng 4’s change is in the queue and the app has none today): EngineStatus.start_issue {kind: signed_out | failed, message, at}, the labels Signed out and Start failed, and for signed_out the auth logged_out. '
      'A row’s note is the issue message when there is one and the program name otherwise. The sentences are Orbyn’s own, never agent output: “&lt;Name&gt; isn’t signed in. Run &lt;command&gt;, then try again.” (no command: “&lt;Name&gt; isn’t signed in. Sign in with its own app, then try again.”) '
      'and “Couldn’t run &lt;Name&gt;. &lt;reason&gt;.”, the reason being “The agent did not answer its handshake” or “The agent did not open a session”. The longer forms with the program’s path and an exit code, '
      '“Couldn’t run &lt;path&gt;. It exited with code &lt;n&gt;.”, “… did not answer in time.” and “… could not be started.”, need the spawn layer: Planned, and not drawn here.')
SI_SHORT = ('Start issue sentences are Planned until Eng 4’s change merges: “Couldn’t run &lt;Name&gt;. &lt;reason&gt;.” with the core’s own reason (“The agent did not answer its handshake” or “The agent did not open a session”); '
            'the forms with the program’s path and an exit code need the spawn layer and are Planned, not drawn.')
UNM_WHY = 'they cannot be gated (known.rs: asks false)'

# frames that carried the row note: the note is not planned and not in the app
NOTE_OLD_PLANNED = ('Planned: the second half of each row’s line, “Not seen asking before it acts.”. The service writes the program alone as an ACP row’s line (provider_list.rs, note), so the app draws “kiro-cli” only today; '
                    'the Unmanaged and Not verified labels and Ready are built. ')
NOTE_NEW = ('A row’s note is the program name (provider_list.rs, note: “kiro-cli”), as the app draws it; a line about asking before it acts is not planned and is not drawn. The Unmanaged and Not verified labels and Ready are built. ')
edit('engine-acp-list-ready', NOTE_OLD_PLANNED, NOTE_NEW)
edit('engine-acp-list-ready-narrow', NOTE_OLD_PLANNED, NOTE_NEW)
edit('engine-acp-list-ready', 'because none was observed asking before it acts', 'because ' + UNM_WHY)
edit('engine-acp-list-only-ready', 'This frame draws what the code builds, except the note: “Not seen asking before it acts.” is Planned, because the service writes the program alone as an ACP row’s line (provider_list.rs, note), so the app draws “kiro-cli” only today; ',
     'This frame draws what the code builds: an ACP row’s note is the program alone (provider_list.rs, note), “kiro-cli”, and a line about asking before it acts is not planned; ')
edit('engine-new-list', '(none was seen asking before it acts)', '(' + UNM_WHY + ')')
edit('engine-new-found', 'because none was observed asking before it acts', 'because ' + UNM_WHY)
edit('engine-picker-open-unmanaged', 'and the lines under the model, “Not seen asking before it acts.” and “kimi”, which the picker does not draw',
     'and the program name as the line under the model (“kiro-cli”, “kimi”), which the picker does not draw; a line about asking before it acts is not planned')

# start issue: the new sentences, the labels, and the row note
edit('engine-acp-list-failed', 'A program that rejects its arguments is a failed start: the row says so in one line and the detail’s sentence names the launch command Orbyn used.',
     'The row’s note is the issue message, in one line; a program that rejects its arguments is a failed start.')
append_cap('engine-acp-list-failed', SI)
append_cap('engine-acp-list-signed-out', SI)
edit('acp-status-list-mixed', 'the row’s line stays the program, and the sentence is in the detail and the picker.',
     'a row’s note is the issue message when there is one (Factory Droid, Oh My Pi, Kimi Code here) and the program name otherwise (Kiro, Mistral Vibe).')
append_cap('acp-status-list-mixed', SI_SHORT)
append_cap('acp-status-list-signed-out-narrow', 'Each row’s note is the issue message (the sentence wraps under the name); ' + SI_SHORT)
append_cap('engine-acp-list-failed-narrow', SI_SHORT)
for sid in ('engine-acp-kiro-states', 'engine-acp-droid-states', 'engine-acp-omp-states', 'engine-acp-vibe-states', 'engine-acp-glm-states', 'engine-acp-kimi-states'):
    append_cap(sid, 'The Version row’s note is the program name when the engine is installed or ready and the issue message when it is signed out or failed to start. ' + SI)
append_cap('engine-new-kiro-signed-out', 'The Version row’s note is the issue message. ' + SI_SHORT)
for sid in ('engine-new-kiro', 'engine-new-droid', 'engine-new-omp', 'engine-new-vibe', 'engine-new-glm'):
    append_cap(sid, 'The Version row’s note is the program name; a line about asking before it acts is not planned.')
append_cap('engine-new-signin', 'Kiro’s row note is the issue message (start_issue, Planned); the other rows draw sign-in hints, not issue messages. ' + SI_SHORT)
append_cap('engine-new-error', 'Each row of the five ACP engines reads the new start-failed sentence and the label Start failed (ProviderLabel start_failed). ' + SI_SHORT)
append_cap('engine-new-droid-error', 'The banner is the new start-failed sentence, not the path form. ' + SI_SHORT)
append_cap('engine-new-list', SI_SHORT)
append_cap('engine-new-list-narrow', SI_SHORT)
append_cap('engine-picker-open-states', SI_SHORT)
append_cap('engine-picker-open-narrow', SI_SHORT)
edit('acp-status-picker-states', 'Factory Droid Start failed (“could not be started”), Oh My Pi Start failed (exit code)',
     'Factory Droid Start failed (“The agent did not open a session”), Oh My Pi Start failed (“The agent did not answer its handshake”)')
edit('acp-status-picker-states', 'Kimi Code Start failed (“did not answer in time”)', 'Kimi Code Start failed (“The agent did not open a session”)')
edit('acp-status-picker-states-narrow', 'Mistral Vibe Start failed (“did not answer in time”)', 'Mistral Vibe Start failed (“The agent did not open a session”)')
append_cap('acp-status-picker-states', SI_SHORT)
append_cap('acp-status-picker-states-narrow', SI_SHORT + ' A ready row’s line is the program name.')

# Crew: the two wordings, and the save-time refusal
SAVE_NOTE = ('Planned, post-beta: refusing a Builder mapping for a reviewer-only engine when the tier is saved. Today the tier saves, and the router refuses a writing pick of such an engine at run start (the pinned pick is refused, never swapped).')
for sid in ('engine-picker-crew-tiers', 'engine-picker-crew-tiers-narrow', 'acp-status-crew-tiers', 'acp-status-crew-tiers-narrow', 'acp-status-crew-writer-picker', 'acp-status-crew-writer-picker-narrow'):
    append_cap(sid, SAVE_NOTE)
edit('acp-status-crew-writer-picker', 'each with its labels and the reason (“Reviewer only. Orbyn cannot ask before it acts.”) as a visible line',
     'each with its labels and the Reviewer only reason (crew_role_reason, “Orbyn cannot ask before it acts”) as a visible line')
edit('acp-status-crew-writer-picker', 'so a person sees why and not just a missing row.',
     'so a person sees why and not just a missing row. The router’s own refusal at run start reads “&lt;Name&gt; can’t be gated by Orbyn, so it can’t write.” (acp-status-crew-start-refused); the two wordings are both built and are not unified.')
TWO = (' Two wordings exist in the app and are not unified: this sentence is the router’s (not_managed), at a Crew run start; the Reviewer only tooltip says “Orbyn cannot ask before it acts” (crew_role_reason) and the thread’s first-run notice “Orbyn cannot ask before &lt;Engine&gt; acts.”.'
       ' The thread’s own run-start refusal comes after that notice (engine_notice_required first).')
for sid in ('acp-status-crew-start-refused', 'acp-status-crew-start-refused-narrow'):
    edit(sid, 'A Crew task that pins an engine Orbyn cannot ask before it acts, to write, is refused at its start', 'A Crew task that pins an engine that cannot be gated, to write, is refused at its start')
    edit(sid, 'Kimi Code is not refused.', 'Kimi Code is not refused.' + TWO)

# the thread: the refusal is at run start, after the notice
MODE_OLD = 'Planned: the code does not refuse for these engines today (engine_mode_refused is raised only for an engine whose modes include no_approvals, Cursor); Engineering builds it.'
MODE_NEW = ('Planned until unmanaged-modes merges: a silent engine will report modes=[no_approvals], so engine_mode_refused fires at run start for a saved Supervised or Auto edits mode (not when the thread is created or opened), with allowed=["no_approvals"]. '
            'The first-run notice comes first (engine_notice_required, unmanaged-thread-first-run): in a project where this engine has not run yet, a person sees that notice, and after Continue, this refusal. '
            'Today the code raises engine_mode_refused only for an engine whose modes include no_approvals (Cursor).')
for sid in ('unmanaged-thread-mode-refused', 'unmanaged-thread-mode-refused-narrow', 'unmanaged-thread-mode-refused-auto-edits', 'unmanaged-thread-mode-refused-auto-edits-narrow'):
    edit(sid, MODE_OLD, MODE_NEW)
    edit(sid, 'so the core refuses to start the run.', 'so the core refuses to start the run, at run start.')
for sid in ('unmanaged-thread-first-run', 'unmanaged-thread-first-run-narrow'):
    append_cap(sid, 'Order at run start (Planned until unmanaged-modes merges): this notice comes first (engine_notice_required); only after Continue can engine_mode_refused fire for a saved Supervised or Auto edits mode (unmanaged-thread-mode-refused).')

# ---------------------------------------------------------------- checks
assert OLD_NOTE not in out, [m.start() for m in re.finditer(re.escape(OLD_NOTE), out)][:3]
assert not re.search(r'Couldn’t run /usr/local/bin/(%s)\.' % PROG_ALT, out)
assert 'Asks before it acts. Not seen working' not in out

# Kimi Code is managed: no Unmanaged and no Reviewer only on its row (the five others carry them)
others = [n for n in ENGINES if n != 'Kimi Code']
for m in SEC_RE.finditer(out):
    body = m.group(2)
    stage = body[body.index('class="stage"'):] if 'class="stage"' in body else ''
    for k in re.finditer('Kimi Code', stage):
        seg = stage[k.start():k.start() + 900]
        cut = min([seg.find(n) for n in others if seg.find(n) > 0] or [len(seg)])
        seg = seg[:cut]
        assert 'Unmanaged' not in seg and 'Reviewer only' not in seg, (m.group(1), re.sub(r'<[^>]+>', '|', seg)[:200])

# bytes outside the changed sections are identical; the section list (and so the TOC and the screen count) is unchanged
def strip(text):
    return SEC_RE.sub(lambda m: '<section id="%s"></section>' % m.group(1) if m.group(1) in changed else m.group(0), text)


assert strip(src) == strip(out)
assert [m.group(1) for m in SEC_RE.finditer(src)] == sids()
assert len(re.findall(r'<section id=', out)) == n_sections
EXPECTED_MIN = 40
assert len(changed) >= EXPECTED_MIN, len(changed)
print('changed %d frames:' % len(changed))
print(' '.join(sorted(changed)))
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
else:
    open(PATH, 'w', encoding='utf-8').write(out)
