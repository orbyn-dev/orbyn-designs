#!/usr/bin/env python3
"""Engineer page: ACP engine status screens (Kiro, Factory Droid, Oh My Pi, Mistral Vibe, GLM, Kimi Code), audited against the merged app code.

Read against the app (read only, origin/main 06f1add46): crates/orbyn-core/src/agents/{engines/known.rs,engines/notice.rs,provider_facts.rs,provider_list.rs,permission_modes.rs,driver/acp/{mod.rs,sign_in.rs}},
crates/orbyn-core/src/{crew/filters.rs,crew/tier_settings.rs,crew/tests/unmanaged.rs,conversation/runs/admission.rs}, crates/orbyn-contracts/src/{engines.rs,crew/route.rs},
web/src/product/engines/{unmanaged.ts,UnmanagedLabel.tsx}, web/src/product/composer/access.ts, web/src/features/{thread/composer/ModelPicker.tsx,thread/composer/ComposerContext.tsx,cursorthread/*,
crew/autopilot/approvals/{EngineTiers.tsx,RouteCard.tsx},settings/providers/{ProviderTable.tsx,providerLabels.ts,providerDetailFamily.ts},enginehost/gaps.ts}, and orbyn-engineering #1166, #1170, #1171.

What the code says (it decides):
- managed:false (and so Unmanaged and Reviewer only) is Kiro, Factory Droid, Oh My Pi, Mistral Vibe and GLM (known.rs: asks false). Kimi Code asks (asks true): it is managed, has no Unmanaged label and may write.
- #1170: the visible word Unmanaged is built on the picker's chips, headings and trigger, the composer's context row and the draft. The Crew tier list draws only the Reviewer only chip (reason as its tooltip; the service's
  crew_role_reason is "Orbyn cannot ask before it acts", no engine name, no full stop; the fallback is the same) and no Unmanaged or Not verified beside the name. The button is Map it for every engine.
- #1171: the reason with an engine name is "Orbyn cannot ask before <Engine> acts." (Cursor keeps its own words); a follow-on is a new sentence, not a comma clause.
- The provider list writes the program alone as an ACP row's line ("kiro-cli"); the clause "Not seen asking before it acts." is not in the code. Signed out for an ACP engine and a start issue are not in the code (EngineStatus has no
  start_issue; the ACP probe reports auth Not applicable). Planned.
- The thread mode refusal (engine_mode_refused) is raised only for an engine whose modes include no_approvals (Cursor). For a managed:false engine it is Planned.
- The Crew router already refuses a pinned writing pick of such an engine (crew/filters.rs, RejectionWhy not_managed: "<Name> can't be gated by Orbyn, so it can't write.") and never swaps it. The web Route card draws a refusal only
  when a path class took part; "Reassign engine" and "Add reviewer lane" are inert ("After the beta"), so every Crew picker here is Planned.

Existing frames corrected in place (text only): see CHANGED. New frames: NEW (13). Idempotent: does nothing when acp-status-list-mixed exists. `--out PATH` writes to PATH and leaves the artifact alone.
All counts asserted; the bytes outside the new and changed sections (TOC links and the screen count aside) are asserted identical."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

LIST = ['acp-status-list-mixed', 'acp-status-list-signed-out-narrow', 'acp-status-list-not-installed-narrow']
PICK = ['acp-status-picker-states', 'acp-status-picker-states-narrow']
TIERS = ['acp-status-crew-tiers', 'acp-status-crew-tiers-narrow']
CREW = ['acp-status-crew-writer-picker', 'acp-status-crew-writer-picker-narrow', 'acp-status-crew-reviewer-picker', 'acp-status-crew-reviewer-picker-narrow']
REFUSE = ['acp-status-crew-start-refused', 'acp-status-crew-start-refused-narrow']
NEW = LIST + PICK + TIERS + CREW + REFUSE
assert len(NEW) == 13 + 0 and len(set(NEW)) == 13, len(NEW)
CHANGED = ['engine-acp-list-ready', 'engine-acp-list-only-ready', 'engine-acp-list-ready-narrow', 'engine-picker-open-unmanaged', 'engine-picker-crew-tiers', 'engine-picker-crew-tiers-narrow',
           'unmanaged-thread-open', 'unmanaged-thread-open-narrow', 'unmanaged-thread-mode-refused', 'unmanaged-thread-mode-refused-narrow', 'unmanaged-thread-mode-refused-auto-edits',
           'unmanaged-thread-mode-refused-auto-edits-narrow']
STAGE_CHANGED = ['engine-picker-crew-tiers', 'engine-picker-crew-tiers-narrow', 'unmanaged-thread-open', 'unmanaged-thread-open-narrow', 'unmanaged-thread-mode-refused',
                 'unmanaged-thread-mode-refused-narrow', 'unmanaged-thread-mode-refused-auto-edits', 'unmanaged-thread-mode-refused-auto-edits-narrow']

if 'id="acp-status-list-mixed"' in out:
    assert all(('id="%s"' % n) in out for n in NEW)
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('id="%s"' % n) in out for n in NEW)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def balanced_div(t, start):
    assert t.startswith('<div', start), t[start:start + 40]
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


n_before = len(re.findall(r'<section id=', src))

# ================================================================ the changed frames (text only)
def edit(sid, old, new, count=1):
    global out
    m = sec(out, sid)
    s = m.group(0)
    assert s.count(old) == count, (sid, old[:90], s.count(old))
    out = out[:m.start()] + s.replace(old, new) + out[m.end():]


NOTE_PLANNED = ('Planned: the second half of each row’s line, “Not seen asking before it acts.”. The service writes the program alone as an ACP row’s line (provider_list.rs, note), so the app draws “kiro-cli” only today; '
                'the Unmanaged and Not verified labels and Ready are built. ')
edit('engine-acp-list-ready', 'Code decides: orbyn-engineering #1152 and #1153', NOTE_PLANNED + 'Code decides: orbyn-engineering #1152 and #1153')
edit('engine-acp-list-ready-narrow', 'Code decides: orbyn-engineering #1152 and #1153', NOTE_PLANNED + 'Code decides: orbyn-engineering #1152 and #1153')
edit('engine-acp-list-only-ready', 'This frame draws nothing the code does not build; engine-new-* list frames stay Planned',
     'This frame draws what the code builds, except the note: “Not seen asking before it acts.” is Planned, because the service writes the program alone as an ACP row’s line (provider_list.rs, note), so the app draws “kiro-cli” only today; '
     'engine-new-* list frames stay Planned')
edit('engine-acp-list-only-ready', 'carry Unmanaged, with the note “Not seen asking before it acts.”, and Kimi Code', 'carry Unmanaged, and Kimi Code')
edit('engine-acp-list-only-ready', 'Code read (app origin/main 2fe6bdfb6)', 'Code read (app origin/main 06f1add46)')

OLD_UNMANAGED = re.search(r'<p>.*?</p>', sec(out, 'engine-picker-open-unmanaged').group(0), re.S).group(0)
edit('engine-picker-open-unmanaged', OLD_UNMANAGED,
     '<p>Beta for the visible word Unmanaged, built by orbyn-engineering #1170: ModelPicker.tsx draws it on the engine’s chip and beside the engine’s name in the list (UnmanagedLabel; the chip’s accessible name ends “(Unmanaged)”), '
     'and its hover reason is “Orbyn cannot ask before Kiro acts.” (#1171). Planned: Not verified beside the name, and the lines under the model, “Not seen asking before it acts.” and “Asks before it acts. Not seen working on a real install.”, which the picker does not draw. '
     'Kimi Code asks before it acts, so it has no Unmanaged label. The label sits on the engine, not on each model. The pickers are disabled while a turn runs, so this is an idle thread. Code read (app origin/main 06f1add46): ModelPicker.tsx, UnmanagedLabel.tsx, unmanaged.ts.</p>')
edit('engine-picker-open-unmanaged', '<h2>Engine picker: an Unmanaged engine in the list (Planned)</h2>', '<h2>Engine picker: an Unmanaged engine in the list<span class="sbb-label">Beta</span></h2>')

# Settings · Crew tiers: the code draws the chip with its reason as a tooltip, one button (Map it), and no Unmanaged or Not verified beside the name.
OLD_TIERS = re.search(r'<p>.*?</p>', sec(out, 'engine-picker-crew-tiers').group(0), re.S).group(0)
edit('engine-picker-crew-tiers', OLD_TIERS,
     '<p>Beta for the Reviewer only chip and its hover reason: EngineTiers.tsx shows it under an ACP engine whose crew_role is reviewer_only, with the service’s crew_role_reason as the tooltip (CrewRole.tsx, #1170). The service now sends reviewer_only for every managed:false engine '
     '(notice.rs, crew_role; built, #1166), with the reason “Orbyn cannot ask before it acts” (no engine name, no full stop); the reason is a tooltip only, so it is not drawn as a line here, and the button is Map it for every engine, as the code draws it. '
     'Planned: Unmanaged and Not verified beside each name (EngineTiers.tsx draws neither). Writer pickers must not offer such an engine at all; reviewer pickers may (acp-status-crew-writer-picker, acp-status-crew-reviewer-picker). The Worker provider row has no engine list '
     '(Same as lead or Any provider), so the banner here says what it means. Kimi Code asks before it acts, so it may map as a writer. All six engines: acp-status-crew-tiers. Code read (app origin/main 06f1add46): crew/autopilot/approvals/EngineTiers.tsx, cursorthread/CrewRole.tsx, WorkerProvider.tsx.</p>')
edit('engine-picker-crew-tiers', '<br>Reviewer only: “Orbyn cannot ask before it acts.”', '', 2)
edit('engine-picker-crew-tiers', 'Map as reviewer', 'Map it', 2)
OLD_TIERS_N = re.search(r'<p>.*?</p>', sec(out, 'engine-picker-crew-tiers-narrow').group(0), re.S).group(0)
edit('engine-picker-crew-tiers-narrow', OLD_TIERS_N,
     '<p>Beta for the Reviewer only chip; Planned for the labels, as in engine-picker-crew-tiers. At 560 px the labels and the chip wrap under the name and the button (Map it, as the code draws it) drops under them. '
     'Planned: the reason as a visible line, drawn here because a tooltip does not exist on touch (the code gives it as a tooltip only). Code read (app origin/main 06f1add46): EngineTiers.tsx.</p>')
edit('engine-picker-crew-tiers-narrow', '“Orbyn cannot ask before it acts.”', '“Orbyn cannot ask before it acts”')
edit('engine-picker-crew-tiers-narrow', 'Map as reviewer', 'Map it')

# Unmanaged thread: the sentences of #1171 (a full stop, then the consequence; Cursor keeps its comma clause).
for sid in ('unmanaged-thread-open', 'unmanaged-thread-open-narrow'):
    edit(sid, 'Orbyn cannot ask before Kiro acts, so this thread has one mode.', 'Orbyn cannot ask before Kiro acts. This thread has one mode.')
    edit(sid, 'Planned beside it: the note “Orbyn cannot ask before Kiro acts.” and the mode pick, which the app draws only for Cursor.',
         'Built beside it (#1171): the note “Orbyn cannot ask before Kiro acts.”. Planned: the mode pick, which the app draws only for Cursor.') if sid == 'unmanaged-thread-open' else None
for sid in ('unmanaged-thread-mode-refused', 'unmanaged-thread-mode-refused-narrow', 'unmanaged-thread-mode-refused-auto-edits', 'unmanaged-thread-mode-refused-auto-edits-narrow'):
    edit(sid, 'Orbyn cannot ask before Kiro acts, so it can’t run where approvals are required.', 'Orbyn cannot ask before Kiro acts. It can’t run where approvals are required.')
    edit(sid, 'Planned: the code does not refuse for these engines today; Engineering builds it.',
         'Planned: the code does not refuse for these engines today (engine_mode_refused is raised only for an engine whose modes include no_approvals, Cursor); Engineering builds it. The card’s words are the app’s (ModeRefusedCard.tsx, #1171): for another engine a full stop, then “It can’t run where approvals are required.”.')

# ================================================================ pieces
def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


def pill(label, cls=''):
    return '<span class="st %s"><i class="sd"></i>%s</span>' % (cls, label)


def planned():
    return '<span class="st planned">Planned</span>'


UNM = pill('Unmanaged')
NV = pill('Not verified')
READY = pill('Ready', 'ok')
SIGNED = pill('Signed out')
FAILED = pill('Start failed', 'err')
NOTFOUND = pill('Not found')
MARK = lambda t: '<span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span>' % t
ENG = {'kiro': ('Ki', 'Kiro', 'kiro-cli', '/usr/local/bin/kiro-cli', 'kiro-cli login', True),
       'droid': ('FD', 'Factory Droid', 'droid', '/usr/local/bin/droid', None, True),
       'omp': ('OP', 'Oh My Pi', 'omp', '/usr/local/bin/omp', None, True),
       'vibe': ('MV', 'Mistral Vibe', 'vibe-acp', '/usr/local/bin/vibe-acp', None, True),
       'glm': ('GL', 'GLM', 'glm-acp-agent', '/usr/local/bin/glm-acp-agent', None, True),
       'kimi': ('Km', 'Kimi Code', 'kimi', '/usr/local/bin/kimi', 'kimi login', False)}
PROGRAM_ID = {'kiro': 'kiro', 'droid': 'droid', 'omp': 'omp', 'vibe': 'mistral-vibe', 'glm': 'glm', 'kimi': 'kimi'}


def signed_sentence(k):
    _, name, _, _, cmd, _ = ENG[k]
    return ('%s isn’t signed in. Run %s, then try again.' % (name, cmd)) if cmd else ('%s isn’t signed in. Sign in with its own app, then try again.' % name)


def failed_sentence(k, how):
    path = ENG[k][3]
    tail = {'code': 'It exited with code 1.', 'time': 'It did not answer in time.', 'start': 'It could not be started.'}[how]
    return 'Couldn’t run %s. %s' % (path, tail)


def list_row(k, pills, line=None, grid='28px minmax(0,1fr) auto auto', btn=''):
    mark, name, prog, _, _, _ = ENG[k]
    return ('<div class="tr" style="grid-template-columns:%s">%s<span><b style="font-weight:400;color:var(--t1)">%s</b><br><small class="t3" style="font-size:12px">%s</small></span>'
            '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">%s</span><span>%s</span></div>' % (grid, MARK(mark), name, line or prog, ''.join(pills), btn))


def cmd_span(k):
    return '<span class="mono t2" style="font-size:11.5px">%s</span>' % ENG[k][4]


def labels(k):
    return ([UNM] if ENG[k][5] else []) + [NV]


def grp(text, extra=''):
    return '<div class="grp" style="padding:18px 0 4px">%s%s</div>' % (text, extra)


MORE_BANNER = ('<div class="banner info" style="margin:6px 0">%s<div>These start over ACP when Orbyn finds their program. Each was tried so far with a test agent, so launch, models and approvals are not verified.</div>'
               '<div class="end"></div></div>' % svg('i-info'))
LIST_BANNER = ('<div class="banner info" style="margin:6px 0">%s<div>Orbyn lists an engine when it finds its program on this computer. A label says what Orbyn has seen work on a real install and what it has not; '
               '“Not verified” is not a promise that a feature works.</div><div class="end"></div></div>' % svg('i-info'))
HOW = ' Programs are the known-engine entries (known.rs); paths are samples. Code read (app origin/main 06f1add46): provider_list.rs, provider_facts.rs, settings/providers/ProviderTable.tsx.'


def frame(sid, title, label, caption, stage):
    return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p>%s</section>' % (sid, title, label, caption, stage)


def stage_of(sid):
    s = sec(src, sid).group(0)
    a = s.index('<div class="stage">')
    return s[a:s.index('</section>')]


def with_pad(base_sid, pad_html, size=None):
    """The stage of base_sid with the content of its first settings pad (gap:0px) replaced, and its app size changed when asked."""
    st = stage_of(base_sid)
    key = '<div class="pad" style="gap:0px">'
    assert st.count(key) == 1, base_sid
    a = st.index(key)
    end = balanced_div(st, a)
    st = st[:a] + key + pad_html + '</div>' + st[end:]
    if size:
        m = re.search(r'(<div class="app uni[^"]*" style=")width:\d+px;height:\d+px', st)
        assert m
        st = st[:m.end(1)] + 'width:%dpx;height:%dpx' % size + st[m.end():]
    return st


def tbl(rows):
    return '<div class="tbl">%s</div>' % ''.join(rows)


# ---------------------------------------------------------------- the provider list
mixed = (LIST_BANNER + grp('More engines') + MORE_BANNER + tbl([
    list_row('kiro', [READY] + labels('kiro')),
    list_row('droid', [SIGNED] + labels('droid')),
    list_row('omp', [FAILED] + labels('omp'), failed_sentence('omp', 'code')),
    list_row('vibe', [READY] + labels('vibe')),
    list_row('kimi', [SIGNED, cmd_span('kimi')] + labels('kimi')),
]) + grp('Not found') + tbl([list_row('glm', [NOTFOUND], 'via ACP')]))
new_html = {}
new_html['acp-status-list-mixed'] = frame(
    'acp-status-list-mixed', 'Settings · Providers: the six ACP engines, each in a different state', 'Planned',
    'Planned. One list with the six engines in six different states, to see them side by side: Kiro Ready, Factory Droid Signed out (no command: its key comes from its environment), Oh My Pi Start failed, Mistral Vibe Ready, Kimi Code Signed out with kimi login to copy, '
    'GLM Not found (its own group, with “via ACP”). Built: Ready, Not found, and the labels Unmanaged (the five that cannot be gated) and Not verified, in the service’s order (provider_facts.rs). Planned: Signed out and Start failed for an ACP engine. '
    'Today an ACP engine’s auth is Not applicable, so no ACP row reads Signed out, and EngineStatus has no start_issue (the agreed shape is start_issue {kind: signed_out | failed, message}); the row’s line stays the program, and the sentence is in the detail and the picker. '
    'Kimi Code asks before it acts, so it has no Unmanaged label. A sign-in command shows only for Kiro and Kimi Code; the other four name none. The other states of all six, with Codex: engine-acp-list-ready, -signed-out, -not-installed, -failed.' + HOW,
    with_pad('engine-acp-list-signed-out', mixed))
SO_NARROW = (LIST_BANNER + grp('More engines') + MORE_BANNER + tbl([
    list_row('kiro', [SIGNED, cmd_span('kiro')] + labels('kiro')),
    list_row('droid', [SIGNED] + labels('droid')),
    list_row('omp', [SIGNED] + labels('omp')),
    list_row('vibe', [SIGNED] + labels('vibe')),
    list_row('glm', [SIGNED] + labels('glm')),
    list_row('kimi', [SIGNED, cmd_span('kimi')] + labels('kimi')),
]))
new_html['acp-status-list-signed-out-narrow'] = frame(
    'acp-status-list-signed-out-narrow', 'Settings · Providers: the six ACP engines signed out, in a narrow window', 'Planned',
    'Planned. The signed-out list in a window of 560 px, the six ACP engines only: the left bar and the category column are folded, the labels and the command stay at the row’s right end and nothing is cut. Kiro and Kimi Code show their command (kiro-cli login, kimi login); '
    'the other four name none. Signed out for an ACP engine is the agreed start issue (kind signed_out), not in the code: today an ACP engine’s auth is Not applicable. The labels are built.' + HOW,
    with_pad('engine-acp-list-failed-narrow', SO_NARROW, (560, 740)))
NI_NARROW = (LIST_BANNER + grp('Not found') + tbl([list_row(k, [NOTFOUND], 'via ACP') for k in ('kiro', 'droid', 'omp', 'vibe', 'glm', 'kimi')]))
new_html['acp-status-list-not-installed-narrow'] = frame(
    'acp-status-list-not-installed-narrow', 'Settings · Providers: the six ACP engines not installed, in a narrow window', 'Beta',
    'Beta. None of the six is found, in a window of 560 px: each row reads “via ACP” and the label Not found alone (a missing program has no Unmanaged or Not verified label: labels are added only for a program that can start), with no Open and no install page '
    '(vendor_pages.rs has none for these). The wide frame, with Codex: engine-acp-list-not-installed.' + HOW,
    with_pad('engine-acp-list-failed-narrow', NI_NARROW, (560, 640)))

# ---------------------------------------------------------------- the engine picker
SMALL = 'style="white-space:normal;overflow:visible;text-overflow:clip"'


def mph(k, extra=''):
    name = ENG[k][1]
    return '<div class="mph" style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">%s%s</div>' % (name, ''.join(labels(k)) + extra)


def mpr(title, sentence, chips, on=False):
    return ('<div class="mpr%s"><span class="mtx"><b>%s</b><small %s>%s</small></span><span style="display:flex;flex-direction:column;gap:6px;align-items:flex-end">%s</span></div>'
            % (' on' if on else '', title, SMALL, sentence, chips))


def state_row(kind, k):
    if kind == 'signed':
        return mpr('Signed out', signed_sentence(k), pill('Signed out') + planned())
    if kind in ('code', 'time', 'start'):
        return mpr('Start failed', failed_sentence(k, kind), pill('Start failed', 'err') + '<span class="ghost sm" role="button">Check again</span>' + planned())
    if kind == 'missing':
        return mpr('Not installed', '%s isn’t installed on this computer.' % PROGRAM_ID[k], pill('Not found') + '<span class="ghost sm" role="button">Check again</span>')
    if kind == 'ready':
        return mpr('Default', 'Not seen asking before it acts.' if ENG[k][5] else 'Asks before it acts. Not seen working on a real install.', '')
    raise AssertionError(kind)


def chip_tab(k):
    name = ENG[k][1]
    extra = '<span style="margin-left:6px;padding-left:6px;border-left:1px solid var(--line2);font-size:11px;color:var(--t2)">Unmanaged</span>' if ENG[k][5] else ''
    return '<span class="mc" role="tab">%s%s</span>' % (name, extra)


def picker_stage(base_sid, order, h_list, h_app):
    st = stage_of(base_sid)
    m = re.search(r'(<div class="app uni[^"]*" style="[^"]*?height:)\d+px', st)
    assert m
    st = st[:m.end(1)] + '%dpx' % h_app + st[m.end():]
    a = st.index('<div class="mpc"')
    b = balanced_div(st, a)
    chips = '<div class="mpc" role="tablist" aria-label="Provider"><span class="mc on" role="tab">All</span><span class="mc" role="tab">Claude Code</span>%s</div>' % ''.join(chip_tab(k) for k, _ in order)
    st = st[:a] + chips + st[b:]
    a = st.index('<div class="mpl top"')
    b = balanced_div(st, a)
    rows = ('<div class="mph" style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">Claude Code</div>' + mpr('Opus 5.5', 'Ready', svg('i-check'), True)
            + ''.join(mph(k) + state_row(kind, k) for k, kind in order))
    st = st[:a] + '<div class="mpl top" style="height:%dpx">%s</div>' % (h_list, rows) + st[b:]
    return st


P_WIDE = [('kiro', 'signed'), ('droid', 'start'), ('omp', 'code'), ('vibe', 'missing'), ('glm', 'signed'), ('kimi', 'time')]
new_html['acp-status-picker-states'] = frame(
    'acp-status-picker-states', 'Engine picker: the six ACP engines in other states (Planned)', 'Planned',
    'Planned. The picker open on an idle thread (the model picker; the same one the composer, the draft and the project default use), one state row per engine in the slot where its models would be: Kiro Signed out with kiro-cli login, Factory Droid Start failed (“could not be started”), '
    'Oh My Pi Start failed (exit code), Mistral Vibe Not installed, GLM Signed out with no command, Kimi Code Start failed (“did not answer in time”). Together with engine-picker-open-states every engine shows in two states. Built: Not installed (a gap row, “&lt;program&gt; isn’t installed on this computer.”, '
    'where the program is the engine’s id: omp, mistral-vibe, kiro), the Not found chip and Check again; the visible Unmanaged word on the chips and headings (#1170). Planned: Signed out, Start failed and Not verified beside the name; EngineStatus has no start_issue, and the sentences are Orbyn’s own '
    '(Eng 4), never the agent’s output. Nothing on a state row can be picked; Check again is the only live part. An engine that is signed out or has failed to start still carries its labels, so they are there before a person tries it; Kimi Code, which asks, has no Unmanaged label. '
    'Code read (app origin/main 06f1add46): ModelPicker.tsx, UnmanagedLabel.tsx, enginehost/gaps.ts (pickerGap).',
    picker_stage('engine-picker-open-states', P_WIDE, 740, 1060))
P_NARROW = [('kiro', 'missing'), ('droid', 'ready'), ('omp', 'signed'), ('vibe', 'time'), ('glm', 'ready'), ('kimi', 'ready')]
new_html['acp-status-picker-states-narrow'] = frame(
    'acp-status-picker-states-narrow', 'Engine picker in a narrow window: the six ACP engines in other states (Planned)', 'Planned',
    'Planned. At 640 px the picker is 320 px wide: the chip row stays on one line and scrolls sideways, so the visible Unmanaged word on a chip is cut with its chip and the full name stays in the chip’s accessible name; under each engine’s name the labels wrap and the state pill moves under the sentence. '
    'Rows: Kiro Not installed, Factory Droid ready, Oh My Pi Signed out (no command), Mistral Vibe Start failed (“did not answer in time”), GLM ready, Kimi Code ready. Same sentences as acp-status-picker-states; the two frames and the two engine-picker-open frames show each engine in two states. '
    'Built: Not installed and the Unmanaged word. Planned: Signed out, Start failed, Not verified beside the name and the lines under “Default”. Code read (app origin/main 06f1add46): ModelPicker.tsx.',
    picker_stage('engine-picker-open-narrow', P_NARROW, 640, 940))

# ---------------------------------------------------------------- the Crew tier list, all six
CHIP = '<span class="st" tabindex="0" title="Orbyn cannot ask before it acts">%s Reviewer only</span>' % svg('i-info')


def tier_row(k, grid='28px minmax(250px,1fr) auto auto', narrow=False):
    mark, name, _, _, _, unm = ENG[k]
    sub = 'Connects over ACP' + ('' if narrow else ' · Saved model: Not mapped')
    if narrow:
        sub += '</small><small class="t3" style="font-size:12px;display:block">Saved model: Not mapped'
    tags = ''.join(([UNM] if unm else []) + [NV] + ([CHIP] if unm else []))
    return ('<div class="tr" style="grid-template-columns:%s;align-items:center">%s<span><b style="font-weight:400;color:var(--t1)">%s</b><br><small class="t3" style="font-size:12px">%s</small></span>'
            '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end;max-width:300px">%s</span><span><span class="ghost sm" role="button">Map it</span></span></div>' % (grid, MARK(mark), name, sub, tags))


def tiers_pad(narrow):
    b1 = ('<div class="banner " style="margin:6px 0">%s<div>Map ACP engines explicitly. Saving pins each mapped engine’s current default model.</div><div class="end"></div></div>' % svg('i-info'))
    b2 = ('<div class="banner " style="margin:6px 0">%s<div>Engines that do not ask before they act are never offered as workers. They may review.%s</div><div class="end"></div></div>'
          % (svg('i-info'), '' if narrow else ' Any provider lets Crew pick among the engines that can run workers.'))
    return (b1 + b2 + '<div style="display:flex;justify-content:flex-end;padding:2px 0"><span class="st planned">Planned</span></div>' + grp('Engine tiers', '')
            + tbl([tier_row(k, narrow=narrow) for k in ('kiro', 'droid', 'omp', 'vibe', 'glm', 'kimi')]))


TIER_CAP = ('Beta for the Reviewer only chip and its hover reason: EngineTiers.tsx draws it under an ACP engine whose crew_role is reviewer_only, and the service sends that for each of the five engines that cannot be gated (Kiro, Factory Droid, Oh My Pi, Mistral Vibe, GLM; '
            'notice.rs, crew_role; known.rs asks false) with the reason “Orbyn cannot ask before it acts” as the tooltip (no engine name: the web’s fallback is the same words). Kimi Code asks, so it has no chip and may map as a writer. The button is Map it for all six, as the code draws it. '
            'Planned: Unmanaged and Not verified beside each name (EngineTiers.tsx draws neither). The tier a person maps does not make an engine a writer: the router refuses a writing pick of a reviewer-only engine whatever its tier (acp-status-crew-start-refused). ')
new_html['acp-status-crew-tiers'] = frame(
    'acp-status-crew-tiers', 'Settings · Crew: engine tiers, all six ACP engines', 'Beta',
    TIER_CAP + 'Code read (app origin/main 06f1add46): crew/autopilot/approvals/EngineTiers.tsx, cursorthread/CrewRole.tsx, agents/engines/notice.rs.',
    with_pad('engine-picker-crew-tiers', tiers_pad(False), (1120, 860)))
new_html['acp-status-crew-tiers-narrow'] = frame(
    'acp-status-crew-tiers-narrow', 'Settings · Crew: engine tiers, all six ACP engines, in a narrow window', 'Beta',
    TIER_CAP + 'At 560 px the labels and the chip wrap under the name and the button drops under them (the code stacks the row up to 640 px). The reason stays a tooltip, as in the code; the narrow frame engine-picker-crew-tiers-narrow draws it as a line, which is Planned. '
    'Code read (app origin/main 06f1add46): EngineTiers.tsx, review-controls.css.',
    with_pad('engine-picker-crew-tiers-narrow', tiers_pad(True), (560, 1060)))

# ---------------------------------------------------------------- Crew pickers (dialogs over an empty page)
CSS = '''<style id="acp-status-css">
.acs-dlg{padding:0;gap:0;max-width:calc(100% - 32px)}
.acs-h{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;padding:18px 20px 0}
.acs-h div{display:flex;flex-direction:column;gap:2px;min-width:0}
.acs-h small{color:var(--t3);font-size:12px;overflow-wrap:anywhere}
.acs-b{display:flex;flex-direction:column;gap:2px;padding:12px 12px 6px;min-width:0}
.acs-b .field{margin:0 8px 6px;height:34px}
.acs-g{font-size:11px;color:var(--t3);padding:10px 9px 3px}
.acs-r{display:flex;align-items:flex-start;gap:10px;padding:8px 9px;border-radius:8px;min-width:0;color:var(--t1)}
.acs-r.on{background:var(--sel)}
.acs-n{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}
.acs-n b{font-weight:500;font-size:12.5px;display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.acs-n small{font-size:11.5px;color:var(--t3);overflow-wrap:anywhere}
.acs-n small.why{color:var(--t2)}
.acs-off .acs-nm{opacity:.55}
.acs-t{display:flex;gap:6px;flex-wrap:wrap;margin-top:2px}
.acs-r>svg{margin-top:2px;color:var(--t2)}
.acs-f{display:flex;justify-content:flex-end;gap:6px;padding:8px 20px 18px}
.acs-note{padding:2px 20px 0;font-size:12px;color:var(--t3)}
.acs-bx{display:flex;flex-direction:column;gap:8px;padding:12px 14px;border-radius:14px;background:var(--amber-bg);box-shadow:inset 0 0 0 1px var(--amber-line);color:var(--t1);font-size:12.5px;min-width:0}
.acs-bx b{font-weight:500;font-size:13.5px}
.acs-bx p{margin:0;overflow-wrap:anywhere}
.acs-cl{display:flex;flex-direction:column;gap:6px;min-width:0}
.acs-cl>div{display:flex;flex-direction:column;gap:2px;padding:6px 0;border-top:1px solid var(--line);min-width:0}
.acs-cl>div:first-child{border-top:0}
.acs-cl b{font-weight:500;font-size:12.5px;color:var(--t1)}
.acs-cl small{color:var(--t3);font-size:12px;overflow-wrap:anywhere}
.acs-pg{display:flex;flex-direction:column;gap:12px;padding:6px 24px 24px;max-width:760px;min-width:0}
.acs-hd{display:flex;align-items:center;gap:8px;flex-wrap:wrap;color:var(--t1)}
.acs-hd b{font-weight:500;font-size:14px}
.acs-mu{font-size:12px;color:var(--t3);margin:0;overflow-wrap:anywhere}
</style>'''


def blank_stage(base_sid, size, dlg):
    st = stage_of(base_sid)
    a = st.index('<div class="ecol">')
    b = balanced_div(st, a)
    st = st[:a] + '<div class="ecol"><div class="empty"></div></div>' + st[b:]
    m = re.search(r'(<div class="app uni[^"]*" style=")width:\d+px;height:\d+px', st)
    assert m
    st = st[:m.end(1)] + 'width:%dpx;height:%dpx' % size + st[m.end():]
    ap = st.index('<div class="app uni')
    end = balanced_div(st, ap)
    return st[:end - len('</div>')] + '<div class="scrim">%s</div></div>' % dlg + st[end:]


GENERIC = {'claude': ('Claude Code', 'Ready · Opus 5.5 · Medium'), 'codex': ('Codex', 'Ready · GPT-5.5 · Medium')}


def crew_row(name, sub, tags='', why=None, off=False, on=False):
    return ('<div class="acs-r%s%s"><span class="acs-n"><b><span class="acs-nm">%s</span>%s</b><small>%s</small>%s</span>%s</div>'
            % (' acs-off' if off else '', ' on' if on else '', name, tags, sub, ('<small class="why">%s</small>' % why) if why else '', svg('i-check') if on else ''))


REASON = 'Orbyn cannot ask before it acts'


def unmanaged_tags(k):
    return UNM + NV


def writer_dialog(narrow):
    w = 328 if narrow else 480
    can = (crew_row('Claude Code', 'Ready · Opus 5.5 · Medium', on=True) + crew_row('Codex', 'Ready · GPT-5.5 · Medium')
           + crew_row('Kimi Code', 'Asks before it acts. Not seen working on a real install.', NV))
    off = ''.join(crew_row(ENG[k][1], ENG[k][2], unmanaged_tags(k), 'Reviewer only. %s.' % REASON, off=True) for k in ('kiro', 'droid', 'omp', 'vibe', 'glm'))
    return ('<div class="dlg acs-dlg" role="dialog" aria-label="Reassign engine" style="width:%dpx"><div class="acs-h"><div><h4>Reassign engine</h4><small>Use next in the auth redirect · Builder · writes files</small></div>'
            '<span class="icb" role="button" aria-label="Close" title="Close">%s</span></div><div class="acs-b"><div class="field"><span>Search engines</span></div>'
            '<div class="acs-g">Can take this brief</div>%s<div class="acs-g">Not offered: a brief that writes needs an engine Orbyn can ask</div>%s</div>'
            '<div class="acs-f"><span class="ghost" role="button">Cancel</span><span class="btn dis" role="button" aria-disabled="true">Reassign</span></div></div>' % (w, svg('i-x'), can, off))


def reviewer_dialog(narrow):
    w = 328 if narrow else 480
    rows = (crew_row('Claude Code', 'Ready · Opus 5.5 · Medium') + crew_row('Codex', 'Ready · GPT-5.5 · Medium') + crew_row('Kimi Code', 'Asks before it acts. Not seen working on a real install.', NV)
            + ''.join(crew_row(ENG[k][1], ENG[k][2], unmanaged_tags(k) + CHIP) for k in ('kiro', 'droid', 'omp', 'vibe', 'glm')))
    return ('<div class="dlg acs-dlg" role="dialog" aria-label="Add reviewer lane" style="width:%dpx"><div class="acs-h"><div><h4>Add reviewer lane</h4><small>Use next in the auth redirect · Reviewer</small></div>'
            '<span class="icb" role="button" aria-label="Close" title="Close">%s</span></div><div class="acs-b"><div class="field"><span>Search engines</span></div>'
            '<div class="acs-g">Engines</div>%s</div><div class="acs-note">Reviewer only engines may review. They are never offered for a brief that writes.</div>'
            '<div class="acs-f"><span class="ghost" role="button">Cancel</span><span class="btn dis" role="button" aria-disabled="true">Add lane</span></div></div>' % (w, svg('i-x'), rows))


PLAN_CREW = ('Planned. Nothing on this frame is built: “Reassign engine” and “Add reviewer lane” are inert in the beta (“After the beta”: board/CardMenu.tsx), and no Crew picker lists engines with a reason. What is built is the rule: the service marks each managed:false engine reviewer_only with the reason '
             '“Orbyn cannot ask before it acts” (notice.rs) and the router never gives it a writing brief (crew/filters.rs, tests/unmanaged.rs). ')
new_html['acp-status-crew-writer-picker'] = CSS + frame(
    'acp-status-crew-writer-picker', 'Crew: Reassign engine, the writer picker', 'Planned',
    PLAN_CREW + 'The writer picker for a brief that edits files offers Claude Code, Codex and Kimi Code (it asks before it acts, so it may write), and does not offer the five engines Orbyn cannot ask: Kiro, Factory Droid, Oh My Pi, Mistral Vibe and GLM stay in the list, '
    'dimmed and unselectable, each with its labels and the reason (“Reviewer only. Orbyn cannot ask before it acts.”) as a visible line, so a person sees why and not just a missing row. Reassign stays off until another engine is picked. Sample: the brief, the models and the engines are examples; the dialog stands over an empty page.',
    blank_stage('engine-picker-crew-tiers', (1120, 900), writer_dialog(False)))
new_html['acp-status-crew-writer-picker-narrow'] = frame(
    'acp-status-crew-writer-picker-narrow', 'Crew: Reassign engine, the writer picker, in a narrow window', 'Planned',
    PLAN_CREW + 'In a 360 px window the dialog is the window less 32 px wide; names, labels and the reason wrap and nothing is cut. Same rows as acp-status-crew-writer-picker.',
    blank_stage('engine-picker-crew-tiers-narrow', (360, 980), writer_dialog(True)))
new_html['acp-status-crew-reviewer-picker'] = frame(
    'acp-status-crew-reviewer-picker', 'Crew: Add reviewer lane, the reviewer picker', 'Planned',
    PLAN_CREW + 'A reviewer lane may use an engine that cannot be gated (the router refuses only a writing pick), so the reviewer picker offers all eight engines, selectable. The five carry Unmanaged, Not verified and the Reviewer only chip (the same chip as Settings · Crew, with the reason as its tooltip); '
    'Kimi Code carries Not verified only. Add lane stays off until an engine is picked. Whether a reviewer lane must differ from the author’s engine is Crew’s own rule and is not drawn here. Sample: the brief and the engines are examples.',
    blank_stage('engine-picker-crew-tiers', (1120, 760), reviewer_dialog(False)))
new_html['acp-status-crew-reviewer-picker-narrow'] = frame(
    'acp-status-crew-reviewer-picker-narrow', 'Crew: Add reviewer lane, the reviewer picker, in a narrow window', 'Planned',
    PLAN_CREW + 'In a 360 px window the dialog is the window less 32 px wide and the labels and the chip wrap under the name. Same rows as acp-status-crew-reviewer-picker.',
    blank_stage('engine-picker-crew-tiers-narrow', (360, 980), reviewer_dialog(True)))

# ---------------------------------------------------------------- run-start refusal in Crew
def refused_page(narrow):
    lines = ''.join('<div><b>%s</b><small>%s can’t be gated by Orbyn, so it can’t write.</small></div>' % (ENG[k][1], ENG[k][1]) for k in ('kiro', 'droid', 'omp', 'vibe', 'glm'))
    head = ('<div class="acs-hd"><b>Why no engine was picked</b><span class="st warn"><i class="sd"></i>Needs you</span>%s</div>' % planned())
    box = ('<div class="acs-bx" role="alert"><b>The pinned engine can’t take this task</b><p>Kiro can’t be gated by Orbyn, so it can’t write.</p>'
           '<p>Nothing was started. The task keeps its place in Needs you, and Crew does not swap in another engine.</p></div>')
    cons = ('<div class="card" style="gap:8px"><b style="font-weight:500;color:var(--t1)">Every engine considered, and why not</b><div class="acs-cl"><div><b>Kiro</b><small>Kiro can’t be gated by Orbyn, so it can’t write.</small></div></div></div>')
    each = ('<div class="card" style="gap:8px"><b style="font-weight:500;color:var(--t1)">The service’s sentence for each engine that cannot be gated</b><div class="acs-cl">%s</div>'
            '<p class="acs-mu">Kimi Code asks before it acts, so it is not refused for a brief that writes.</p></div>' % lines)
    act = '<div style="display:flex;gap:6px"><span class="ghost sm" role="button">Choose another engine</span>%s</div>' % planned()
    return ('<div class="ph bar"><h3>Use next in the auth redirect</h3><span class="sub">Route</span></div><div class="acs-pg">%s%s%s%s%s'
            '<p class="acs-mu">Workers run as you, with your machine’s permissions.</p></div>' % (head, box, cons, each, act))


def refused_stage(base_sid, size):
    st = stage_of(base_sid)
    a = st.index('<div class="ecol">')
    b = balanced_div(st, a)
    narrow = size[0] < 700
    st = st[:a] + '<div class="ecol">%s</div>' % refused_page(narrow) + st[b:]
    m = re.search(r'(<div class="app uni[^"]*" style=")width:\d+px;height:\d+px', st)
    assert m
    return st[:m.end(1)] + 'width:%dpx;height:%dpx' % size + st[m.end():]


REF_CAP = ('Planned for the screen; built in the service. A Crew task that pins an engine Orbyn cannot ask before it acts, to write, is refused at its start: crew/filters.rs refuses a writing pick of a managed:false engine with RejectionWhy not_managed and the sentence '
           '“&lt;Name&gt; can’t be gated by Orbyn, so it can’t write.”, never swaps the engine, and a crew saved with such a worker is refused the same way at start (tests/unmanaged.rs). The Route card (RouteCard.tsx) draws a refusal’s message and the engines considered with the service’s own words, '
           'but only when a path class took part; the card for a pinned engine, its title and “Choose another engine” are Planned (the beta has no pick or reassign). The thread’s own run-start refusal for a saved Supervised or Auto edits mode is unmanaged-thread-mode-refused (Planned; '
           'the code refuses only a no_approvals engine, Cursor). Kimi Code is not refused. Sample: the task is an example. Code read (app origin/main 06f1add46): crew/filters.rs, crew/tests/unmanaged.rs, RouteCard.tsx.')
new_html['acp-status-crew-start-refused'] = frame(
    'acp-status-crew-start-refused', 'Crew: a pinned Unmanaged engine refused for a brief that writes', 'Planned', REF_CAP,
    refused_stage('engine-picker-crew-tiers', (1120, 820)))
new_html['acp-status-crew-start-refused-narrow'] = frame(
    'acp-status-crew-start-refused-narrow', 'Crew: a pinned Unmanaged engine refused for a brief that writes, in a narrow window', 'Planned',
    REF_CAP + ' In a 560 px window the sentences wrap and nothing is cut.', refused_stage('engine-picker-crew-tiers-narrow', (560, 900)))

# ================================================================ place, TOC, count
def place(after_sid, sids):
    global out
    m = sec(out, after_sid)
    out = out[:m.end()] + ''.join('\n' + new_html[s] for s in sids) + out[m.end():]


place('engine-acp-list-failed-narrow', LIST)
place('engine-picker-open-narrow', PICK)
place('engine-picker-crew-tiers-narrow', TIERS + CREW + REFUSE)
TOC = {'acp-status-list-mixed': 'Settings · Providers: the six ACP engines, each in a different state (Planned)',
       'acp-status-list-signed-out-narrow': 'Settings · Providers: the six ACP engines signed out, in a narrow window (Planned)',
       'acp-status-list-not-installed-narrow': 'Settings · Providers: the six ACP engines not installed, in a narrow window',
       'acp-status-picker-states': 'Engine picker: the six ACP engines in other states (Planned)',
       'acp-status-picker-states-narrow': 'Engine picker in a narrow window: the six ACP engines in other states (Planned)',
       'acp-status-crew-tiers': 'Settings · Crew: engine tiers, all six ACP engines',
       'acp-status-crew-tiers-narrow': 'Settings · Crew: engine tiers, all six ACP engines, in a narrow window',
       'acp-status-crew-writer-picker': 'Crew: Reassign engine, the writer picker (Planned)',
       'acp-status-crew-writer-picker-narrow': 'Crew: Reassign engine, the writer picker, in a narrow window (Planned)',
       'acp-status-crew-reviewer-picker': 'Crew: Add reviewer lane, the reviewer picker (Planned)',
       'acp-status-crew-reviewer-picker-narrow': 'Crew: Add reviewer lane, the reviewer picker, in a narrow window (Planned)',
       'acp-status-crew-start-refused': 'Crew: a pinned Unmanaged engine refused for a brief that writes (Planned)',
       'acp-status-crew-start-refused-narrow': 'Crew: a pinned Unmanaged engine refused for a brief that writes, in a narrow window (Planned)'}
assert set(TOC) == set(NEW)
link = lambda s: '<a href="#%s">%s</a>' % (s, TOC[s])


def toc_after(anchor_sid, sids):
    global out
    m = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(anchor_sid), out)
    assert m and len(re.findall(r'<a href="#%s">' % re.escape(anchor_sid), out)) == 1, anchor_sid
    out = out[:m.end()] + ''.join(link(s) for s in sids) + out[m.end():]


toc_after('engine-acp-list-failed-narrow', LIST)
toc_after('engine-picker-open-narrow', PICK)
toc_after('engine-picker-crew-tiers-narrow', TIERS + CREW + REFUSE)
old_count = 'Sample data, not a real workspace. %d screens' % n_before
assert out.count(old_count) == 1
out = out.replace(old_count, 'Sample data, not a real workspace. %d screens' % (n_before + len(NEW)))

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
for sid in NEW:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
    assert ('href="#%s"' % sid) in out, sid
    planned_frame = 'sbb-label">Planned</span>' in s
    assert planned_frame == (' (Planned)' in TOC[sid] or TOC[sid].endswith('(Planned)')), sid
    assert ('sbb-label">Beta</span>' in s) == (not planned_frame), sid
for sid in CHANGED:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>'), sid
assert out.count('Map as reviewer') == 0
# everything outside the new and the changed sections is identical
check = out.replace(CSS, '', 1)
assert check != out
for sid in NEW:
    check = check.replace('\n' + sec(check, sid).group(0), '', 1)
    check = check.replace(link(sid), '', 1)
check = check.replace('%d screens' % (n_before + len(NEW)), '%d screens' % n_before, 1)
for sid in CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + sec(src, sid).group(0) + check[m.end():]
assert check == src, 'bytes outside the new and changed frames changed'
# the stage of every caption-only change is identical
for sid in CHANGED:
    if sid in STAGE_CHANGED:
        continue
    a, b = sec(src, sid).group(0), sec(out, sid).group(0)
    assert a[a.index('<div class="stage">'):] == b[b.index('<div class="stage">'):], sid
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames added, %d changed' % (OUT, len(NEW), len(CHANGED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames added, %d changed' % (len(NEW), len(CHANGED)))
