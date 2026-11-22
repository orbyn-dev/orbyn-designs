#!/usr/bin/env python3
"""Engine picker (Engineer): the Unmanaged and Not verified labels where a person CHOOSES the engine, an ACP-only ready list, and the agreed start-issue sentences.
Adds 13 frames (ids engine-picker-* and engine-acp-list-only-ready), edits the #404 frames engine-acp-*-states, engine-acp-list-failed(-narrow) and engine-new-signin so their
signed-out and failed sentences read as Eng 4 confirmed them, and bumps the screen count and the TOC.
Code read (read only, app origin/main 2fe6bdfb6): web/src/features/thread/composer/ModelPicker.tsx (the one picker: composer, new-thread draft, repository dialog, project default;
a chip carries "(Unmanaged)" in its aria-label ONLY, nothing visible; a gap row exists for Not installed and the engine-host states), thread/composer/ComposerContext.tsx and
onboarding/DraftView/{index,RepoStart}.tsx (the word Unmanaged stands where the access control would be), onboarding/WelcomePage.tsx + welcomeModel.ts (Welcome agent rows with Use for
new threads), crew/autopilot/approvals/EngineTiers.tsx + cursorthread/CrewRole.tsx (Crew engine tiers; the Reviewer only chip and crew_role_reason as its tooltip),
settings/projects/ProjectModelDefaults.tsx (project default, same picker), crew/autopilot/approvals/WorkerProvider.tsx (Same as lead / Any provider, no engine list).
NOT in the code: EngineStatus.start_issue (no field in generated/EngineStatus.ts), a visible Unmanaged or Not verified word in the picker, in a Crew list or in a thread header, a
per-agent host row. Those are drawn Planned. Beta only where the code builds it (the picker itself, its not-installed row, the word Unmanaged beside the composer and in the new-thread
draft, the Reviewer only chip, the ACP-only ready list).
Run: python3 kit/fix_engineer_engine_picker.py. Idempotent: does nothing when engine-picker-open-unmanaged is in the page; all-or-none; counts asserted.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()

if '<section id="engine-picker-open-unmanaged">' in src:
    print('engine-picker frames already applied: nothing to do')
    sys.exit(0)
assert '<section id="engine-acp-droid-states">' in src, 'run kit/fix_engineer_acp_known_engines.py first'


def section(text, sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S)
    assert m, sid
    return m.group(0)


# ---------------------------------------------------------------- shells taken from existing frames
wide_src = section(src, 'provider-list')
narrow_src = section(src, 'provider-list-narrow')
SHELL_W = wide_src[wide_src.index('<div class="stage">'):wide_src.index('<div class="r">')]
SHELL_N = narrow_src[narrow_src.index('<div class="stage">'):narrow_src.index('<div class="r">')]
assert SHELL_W.count('style="height:784px"') == 1 and SHELL_N.count('style="width:560px;height:840px"') == 1
NAV_P = '<div class="nav on" style="height:28px">Providers</div>'
NAV_C = '<div class="nav" style="height:28px">Crew</div>'
NAV_J = '<div class="nav" style="height:28px">Projects</div>'
assert SHELL_W.count(NAV_P) == 1 and SHELL_W.count(NAV_C) == 1 and SHELL_W.count(NAV_J) == 1


def shell(narrow, nav, height, width=1000):
    s = SHELL_N if narrow else SHELL_W
    plain = NAV_P.replace(' on', '')
    if nav == 'crew':
        s = s.replace(NAV_P, plain).replace(NAV_C, NAV_C.replace('class="nav"', 'class="nav on"'))
    if nav == 'projects':
        s = s.replace(NAV_P, plain).replace(NAV_J, NAV_J.replace('class="nav"', 'class="nav on"'))
    if narrow:
        return s.replace('style="width:560px;height:840px"', 'style="width:560px;height:%dpx"' % height)
    return s.replace('style="height:784px"', 'style="width:%dpx;height:%dpx"' % (width, height))


TPL = section(src, 'provider-picker')
TPLN = section(src, 'provider-picker-narrow')
H0 = TPL.index('<h2>')
THREAD_PRE = TPL[:H0] + '@@HEAD@@' + TPL[TPL.index('</p>', H0) + 4:TPL.index('<div class="menu mpick"')]
HN = TPLN.index('<h2>')
THREAD_PRE_N = TPLN[:HN] + '@@HEAD@@' + TPLN[TPLN.index('</p>', HN) + 4:TPLN.index('<div class="menu mpick"')]
THREAD_SUF = TPL[TPL.rindex('</div></main>'):]
assert THREAD_SUF == '</div></main></div></div></div></section>', THREAD_SUF
assert THREAD_PRE.count('Pick the engine for this thread.') == 1 and THREAD_PRE.count('fix/login</span></span><div class="acts">') == 1
APP_W = '<div class="app uni has-side">'
assert THREAD_PRE.count(APP_W) == 1 and THREAD_PRE_N.count('style="width:640px;height:700px"') == 1

# ---------------------------------------------------------------- markup
I_INFO = '<svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
I_ALERT = '<svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
I_X = '<svg class="ic" aria-hidden="true"><use href="#i-x"/></svg>'
I_SHIELD = '<svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>'
I_DOWN = '<svg class="ic sm"><use href="#i-down"/></svg>'
CLOSE = '<span class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">' + I_X + '</span></span>'
GRID = 'grid-template-columns:28px minmax(0,1fr) auto auto'
BETA = '<span class="sbb-label">Beta</span>'
PLANNED = '<span class="st planned">Planned</span>'
UNM = '<span class="st"><i class="sd"></i>Unmanaged</span>'
NVF = '<span class="st"><i class="sd"></i>Not verified</span>'
NOTE_UNM = 'Not seen asking before it acts.'


def pill(kind, text):
    return '<span class="st %s"><i class="sd"></i>%s</span>' % (kind, text)


def ghost(text):
    return '<span class="ghost sm" role="button">%s</span>' % text


def banner(text, err=False):
    return '<div class="banner%s" style="margin:6px 0">%s<div>%s</div><div class="end"></div></div>' % (' err' if err else ' ', I_ALERT if err else I_INFO, text)


def tr(mono_, name, sub, pills, act=''):
    return ('<div class="tr" style="%s"><span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span>'
            '<span><b style="font-weight:400;color:var(--t1)">%s</b><br><small class="t3" style="font-size:12px">%s</small></span>'
            '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">%s</span><span>%s</span></div>') % (GRID, mono_, name, sub, ''.join(pills), act)


def grp(text, extra=''):
    return '<div class="grp" style="padding:18px 0 4px">%s%s</div>' % (text, extra)


def srow(title, small, ctl):
    return '<div class="srow"><div class="lab2"><b>%s</b><small>%s</small></div>%s</div>' % (title, small, ctl)


def settings(sid, h2, p, nav, h3, body, narrow=False, height=784, width=1000):
    r = '<div class="r"><div class="ph"><h3 style="font-size:18px">%s</h3>%s</div><div class="pad" style="gap:0px">%s</div>' % (h3, CLOSE, body)
    return '<section id="%s"><h2>%s</h2><p>%s</p>%s%s</div></div></div></main></div></div></div></section>' % (sid, h2, p, shell(narrow, nav, height, width), r)


# ---------------------------------------------------------------- the engines (known.rs)
E = [
    dict(n='Kiro', m='Ki', prog='kiro-cli', unm=True, cmd='kiro-cli login'),
    dict(n='Factory Droid', m='FD', prog='droid', unm=True, cmd=None),
    dict(n='Oh My Pi', m='OP', prog='omp', unm=True, cmd=None),
    dict(n='Mistral Vibe', m='MV', prog='vibe-acp', unm=True, cmd=None),
    dict(n='GLM', m='GL', prog='glm-acp-agent', unm=True, cmd=None),
    dict(n='Kimi Code', m='Km', prog='kimi', unm=False, cmd='kimi login'),
]
BY = {e['n']: e for e in E}
for e in E:
    e['path'] = '/usr/local/bin/' + e['prog']
    e['out'] = ('%s isn’t signed in. Run %s, then try again.' % (e['n'], e['cmd'])) if e['cmd'] else '%s isn’t signed in. Sign in with its own app, then try again.' % e['n']


def labels(e):
    return ([UNM] if e['unm'] else []) + [NVF]


# ---------------------------------------------------------------- picker pieces (the model picker: search, chip row, groups)
SMALL = 'white-space:normal;overflow:visible;text-overflow:clip'
CHIP_MARK = '<span style="margin-left:6px;padding-left:6px;border-left:1px solid var(--line2);font-size:11px;color:var(--t2)">Unmanaged</span>'


def chips(items, on='All'):
    out = ''
    for name in ['All'] + items:
        mark = CHIP_MARK if name in BY and BY[name]['unm'] else ''
        out += '<span class="mc%s" role="tab">%s%s</span>' % (' on' if name == on else '', name, mark)
    return '<div class="mpc" role="tablist" aria-label="Provider">' + out + '</div>'


def mph(name, labs=()):
    return '<div class="mph" style="display:flex;align-items:center;gap:6px;flex-wrap:wrap">%s%s</div>' % (name, ''.join(labs))


def mpr(title, small, right='', on=False):
    chk = '<svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>' if on else ''
    return '<div class="mpr%s"><span class="mtx"><b>%s</b><small style="%s">%s</small></span>%s%s</div>' % (' on' if on else '', title, SMALL, small, right, chk)


def side(*items):
    return '<span style="display:flex;flex-direction:column;gap:6px;align-items:flex-end">' + ''.join(items) + '</span>'


def menu(chip_html, rows, width, left, h):
    return ('<div class="menu mpick" role="dialog" aria-label="Choose an engine and model" style="width:%dpx;left:%dpx;bottom:100px">'
            '<div class="mps"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg><span>Search models</span></div>%s'
            '<div class="mpl top" style="height:%dpx">%s</div></div>') % (width, left, chip_html, h, ''.join(rows))


def thread(sid, h2, p, body, narrow=False, height=None, header=None, ctx=None, say=None, pick=None, no_access=False, no_composer=False):
    pre = THREAD_PRE_N if narrow else THREAD_PRE
    if height:
        if narrow:
            pre = pre.replace('style="width:640px;height:700px"', 'style="width:640px;height:%dpx"' % height)
        else:
            pre = pre.replace(APP_W, '<div class="app uni has-side" style="height:%dpx">' % height)
    if header:
        pre = pre.replace('fix/login</span></span><div class="acts">', 'fix/login</span></span>' + header + '<div class="acts">')
    if say:
        pre = pre.replace('Pick the engine for this thread.', say)
    if pick:
        a = '<span class="pick">Opus 5.5<svg class="ic sm"><use href="#i-down"/></svg></span>'
        assert pre.count(a) == 1
        pre = pre.replace(a, pick)
    if no_access:
        sup = '<span class="pick"><svg class="ic sm"><use href="#i-shield"/></svg>Supervised</span>'
        assert pre.count(sup) == 1
        pre = pre.replace(sup, '')
    if no_composer:
        pre = pre[:pre.index('<div class="ecomp">')]
    if ctx:
        pre += ctx
    pre = re.sub(r'^<section id="[^"]+">', '<section id="%s">' % sid, pre, count=1)
    return pre.replace('@@HEAD@@', '<h2>%s</h2><p>%s</p>' % (h2, p)) + body + THREAD_SUF


def ctxrow(left, right):
    return ('<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;padding:2px 22px 12px;font-size:12px;color:var(--t2)">%s'
            '<span style="display:inline-flex;align-items:center;gap:6px;flex-wrap:wrap">%s</span></div>' % (left, right))


frames = []
TITLES = {}


def add(fid, toc, html, after):
    assert html.startswith('<section id="%s">' % fid) and html.endswith('</section>'), fid
    frames.append((fid, html, after))
    TITLES[fid] = toc


CODE = ' Code read (app origin/main 2fe6bdfb6): '
KIRO_PICK = '<span class="pick">Kiro · Default<svg class="ic sm"><use href="#i-down"/></svg></span>'

# ---- closed: what the composer shows for an Unmanaged engine
UNM_CTX = '<span style="display:inline-flex;align-items:center;gap:6px;color:var(--amber-text)">%s<span>Unmanaged</span></span>' % I_SHIELD
P1 = ('Beta for the word Unmanaged: Composer.tsx and ComposerContext.tsx replace the access control with the word Unmanaged (a shield-off icon, warning tone) when the engine’s capabilities.managed is false, and hide the profile picker. '
      'Planned: the Not verified word beside it, which the code does not draw. The model pill is the one picker, shown closed.' + CODE + 'ComposerBar.tsx, ComposerContext.tsx.')
T = 'Engine picker: closed, on a thread with an Unmanaged engine'
add('engine-picker-closed', T, thread(
    'engine-picker-closed', T + BETA, P1, '',
    say='Kiro does not ask before it acts, so Orbyn cannot hold its actions for your approval.', pick=KIRO_PICK, no_access=True,
    ctx=ctxrow('<span>main</span>', UNM_CTX + NVF + PLANNED)), 'engine-acp-kimi-states')

# ---- open with an Unmanaged row
P2 = ('Planned. The picker open on an idle thread, with four engines. The code gives an Unmanaged engine a chip whose accessible name ends “(Unmanaged)” and nothing visible; this frame adds the visible word on the chip, and Unmanaged and Not verified beside the engine’s name '
      'in the list, the same words as Settings · Providers. Kimi Code asks before it acts, so it has Not verified only. The label sits on the engine, not on each model. The pickers are disabled while a turn runs, so this is an idle thread.' + CODE + 'ModelPicker.tsx (chip aria-label).')
T = 'Engine picker: an Unmanaged engine in the list'
add('engine-picker-open-unmanaged', T, thread(
    'engine-picker-open-unmanaged', T + ' (Planned)', P2,
    menu(chips(['Claude Code', 'Codex', 'Kiro', 'Kimi Code']), [
        mph('Claude Code'), mpr('Opus 5.5', 'Ready', on=True),
        mph('Codex'), mpr('GPT-5.5', 'Ready'),
        mph('Kiro', [UNM, NVF]), mpr('Default', NOTE_UNM),
        mph('Kimi Code', [NVF]), mpr('Default', 'Asks before it acts. Not seen working on a real install.')], 460, 96, 430)), 'engine-picker-closed')

# ---- every state of a row
P3 = ('Planned. One picker, every state of an engine row, each in the slot where the models would be. Not installed is built in the code (a gap row, “Not installed”, the Not found chip, Check again). '
      'Signed out and Start failed are Planned: the picker reads no sign-in state for an ACP engine, and EngineStatus has no start_issue field yet (the agreed shape is start_issue {kind signed_out|failed, message, at}). '
      'Their sentences are Orbyn’s own, confirmed by Eng 4, and the picker shows the message as written, never agent output. Nothing on a state row can be picked; Check again is the only live part. '
      'An engine that is signed out or has failed to start still carries Unmanaged and Not verified, so the label is there before a person tries it.' + CODE + 'ModelPicker.tsx, enginehost/gaps.ts (pickerGap).')
rows3 = [
    mph('Claude Code'), mpr('Opus 5.5', 'Ready', on=True),
    mph('Kiro', [UNM, NVF]), mpr('Default', NOTE_UNM),
    mph('Factory Droid', [UNM, NVF]), mpr('Signed out', BY['Factory Droid']['out'], side(pill('', 'Signed out'), PLANNED)),
    mph('Kimi Code', [NVF]), mpr('Signed out', BY['Kimi Code']['out'], side(pill('', 'Signed out'), PLANNED)),
    mph('Oh My Pi', [UNM, NVF]), mpr('Not installed', 'omp isn’t installed on this computer.', side(pill('', 'Not found'), ghost('Check again'))),
    mph('GLM', [UNM, NVF]), mpr('Start failed', 'Couldn’t run /usr/local/bin/glm-acp-agent. It did not answer in time.', side(pill('err', 'Start failed'), ghost('Check again'), PLANNED)),
]
T = 'Engine picker: Unmanaged, signed out, not installed and start failed'
add('engine-picker-open-states', T, thread(
    'engine-picker-open-states', T + ' (Planned)', P3,
    menu(chips(['Claude Code', 'Kiro', 'Factory Droid', 'Kimi Code', 'Oh My Pi', 'GLM']), rows3, 480, 96, 560), height=860, say='&nbsp;'), 'engine-picker-open-unmanaged')

# ---- narrow
P4 = ('Planned. At 640 px the picker is 320 px wide. The chip row stays on one line and scrolls sideways, so the visible Unmanaged word on a chip is cut with its chip and the full name stays in the chip’s accessible name; '
      'under each engine’s name the labels wrap and the state pill moves under the sentence. The list scrolls. Same rows and sentences as the wide frame.' + CODE + 'ModelPicker.tsx.')
rows4 = [
    mph('Claude Code'), mpr('Opus 5.5', 'Ready', on=True),
    mph('Kiro', [UNM, NVF]), mpr('Default', NOTE_UNM),
    mph('Factory Droid', [UNM, NVF]), mpr('Signed out', BY['Factory Droid']['out'], side(pill('', 'Signed out'), PLANNED)),
    mph('GLM', [UNM, NVF]), mpr('Start failed', 'Couldn’t run /usr/local/bin/glm-acp-agent. It exited with code 1.', side(pill('err', 'Start failed'), ghost('Check again'), PLANNED)),
]
T = 'Engine picker in a narrow window: Unmanaged and start states'
add('engine-picker-open-narrow', T, thread(
    'engine-picker-open-narrow', T + ' (Planned)', P4, menu(chips(['Claude Code', 'Kiro', 'Factory Droid', 'GLM']), rows4, 320, 24, 430), narrow=True, height=760), 'engine-picker-open-states')

# ---- new-thread draft (the code builds the word Unmanaged here)
nt = section(src, 'new-thread')
a = '<span class="pick">Opus 5.5<svg class="ic sm"><use href="#i-down"/></svg></span>'
b = '<span class="pick"><svg class="ic sm"><use href="#i-shield"/></svg>Supervised</span>'
assert nt.count(a) == 1 and nt.count(b) == 1
nt = nt.replace(a, KIRO_PICK).replace(b, '<span class="pick" style="color:var(--amber-text)">' + I_SHIELD + 'Unmanaged</span>')
P5 = ('Beta for the word Unmanaged: DraftView draws it in place of the permission control, and RepoStart does the same inside the repository dialog, when the chosen engine’s capabilities.managed is false. '
      'The draft’s engine is chosen with the model pill, the one picker (frames engine-picker-open-*); the draft prefers a managed engine and a signed-in one (draftEngine.ts). '
      'Planned: Not verified, which the code does not draw here.' + CODE + 'DraftView/index.tsx, RepoStart.tsx, product/engines/draftEngine.ts.')
nt, k = re.subn(r'<h2>.*?</h2><p>.*?</p>', lambda m: '<h2>Engine picker: new thread on an Unmanaged engine%s</h2><p>%s</p>' % (BETA, P5), nt, count=1, flags=re.S)
assert k == 1
nt = nt.replace('<section id="new-thread">', '<section id="engine-picker-new-thread">', 1)
tailn = '</div></div></div></main></div></div></div></section>'
assert nt.endswith(tailn)
nt = nt[:-len(tailn)] + '</div></div><div style="display:flex;gap:8px;align-items:center;justify-content:flex-end;padding:2px 22px 10px;font-size:12px">' + NVF + PLANNED + '</div></div></main></div></div></div></section>'
add('engine-picker-new-thread', 'Engine picker: new thread on an Unmanaged engine', nt, 'engine-picker-open-narrow')

# ---- project default
P6 = ('Planned. Settings · Projects · Default model: the row uses the same picker as the composer, so it opens the frames engine-picker-open-*. A person choosing a default engine for a project sees the same labels beside the choice. '
      'The picker and the row exist in the code (ProjectModelDefaults.tsx); the Unmanaged and Not verified words beside the choice do not. The default may be an Unmanaged engine; only Crew’s writers refuse one.' + CODE + 'settings/projects/ProjectModelDefaults.tsx.')
ctl = '<span style="display:inline-flex;gap:8px;align-items:center;flex-wrap:wrap;justify-content:flex-end"><span class="sel">Kiro · Default' + I_DOWN + '</span>' + UNM + NVF + '</span>'
body6 = (srow('Default model', 'New threads in orbyn-engineering start on this engine and model. Chosen with the same picker as the composer.', ctl)
         + banner('Kiro does not ask before it acts. Orbyn cannot hold its actions for your approval, so new threads on it carry no access control.')
         + '<div style="display:flex;justify-content:flex-end;padding:6px 0">' + PLANNED + '</div>')
T = 'Settings · Projects: the project default engine'
add('engine-picker-project-default', T, settings('engine-picker-project-default', T + ' (Planned)', P6, 'projects', 'Projects', body6, height=784), 'engine-picker-new-thread')

# ---- Welcome agent rows
wa = section(src, 'welcome-agents')
i0 = wa.index('<div class="tbl">')
i1 = wa.index('<div style="display:flex;justify-content:space-between')


def pcrow(m, n, sub, chips_, act):
    return ('<div class="pc-row"><span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span><span><b>%s</b><small>%s</small></span>'
            '<span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;justify-content:flex-end">%s%s</span></div>') % (m, n, sub, chips_, act)


tbl = ('<div class="tbl">' + pcrow('C', 'Claude Code', '2.1.318 · signed in', pill('ok', 'Ready'), ghost('Used for new threads'))
       + pcrow('Ki', 'Kiro', 'kiro-cli · runs over ACP · ' + NOTE_UNM, pill('ok', 'Ready') + UNM + NVF + PLANNED, ghost('Use for new threads'))
       + pcrow('FD', 'Factory Droid', 'Not signed in. Sign in with its own app, then try again.', pill('', 'Needs sign-in') + UNM + NVF + PLANNED, ghost('Check again'))
       + pcrow('Km', 'Kimi Code', 'kimi · runs over ACP', pill('ok', 'Ready') + NVF + PLANNED, ghost('Use for new threads')) + '</div>')
wa = wa[:i0] + tbl + wa[i1:]
P7 = ('Planned. Welcome · Your agents is where a person first chooses the engine new threads start on (Use for new threads, welcomeModel.ts). The row’s status words (Ready, Needs sign-in, Not found) and the button are built in the code and match Settings; '
      'the Unmanaged and Not verified words are not, so they are Planned here. A person sees the label before the first thread. Only an installed ACP engine is listed; Kimi Code asks, so it has Not verified only.' + CODE + 'onboarding/WelcomePage.tsx, welcomeModel.ts.')
wa, k = re.subn(r'<h2>.*?</h2><p>.*?</p>', lambda m: '<h2>Engine picker: Welcome, choosing the engine for new threads (Planned)</h2><p>%s</p>' % P7, wa, count=1, flags=re.S)
assert k == 1
wa = wa.replace('<section id="welcome-agents">', '<section id="engine-picker-welcome-agents">', 1)
assert wa.startswith('<section id="engine-picker-welcome-agents">') and wa.count('<section') == 1 and 'Unmanaged' in wa
add('engine-picker-welcome-agents', 'Engine picker: Welcome, choosing the engine for new threads', wa, 'engine-picker-project-default')

# ---- Crew engine tiers (wide, narrow)
REASON = 'Orbyn cannot ask before it acts'
ROLE = '<span class="st" tabindex="0" title="%s">%s Reviewer only</span>' % (REASON, I_INFO)


def crew_row(e):
    sub = 'Connects over ACP · Saved model: Not mapped' + ('<br>Reviewer only: “%s.”' % REASON if e['unm'] else '')
    right = ''.join(labels(e)) + (ROLE if e['unm'] else '')
    return ('<div class="tr" style="grid-template-columns:28px minmax(250px,1fr) auto auto;align-items:center"><span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span>'
            '<span><b style="font-weight:400;color:var(--t1)">%s</b><br><small class="t3" style="font-size:12px">%s</small></span>'
            '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end;max-width:300px">%s</span><span>%s</span></div>'
            % (e['m'], e['n'], sub, right, ghost('Map as reviewer' if e['unm'] else 'Map it')))


P8 = ('Beta for the Reviewer only chip and its hover reason: EngineTiers.tsx shows it under an ACP engine whose crew_role is reviewer_only, with the service’s crew_role_reason as the tooltip (CrewRole.tsx; frame crew-cursor-reviewer-only). '
      'Planned: Unmanaged and Not verified beside each name (not in the code), and the service sending reviewer_only with the reason “Orbyn cannot ask before it acts” for an engine that is not managed (Eng 4: new on the wire). '
      'This list is where Crew’s engines are mapped to tiers, so the labels sit on the choice. Writer pickers must not offer such an engine at all; reviewer pickers may. The Worker provider row has no engine list (Same as lead or Any provider), so the banner here says what it means. Kimi Code asks before it acts, so it may map as a writer.' + CODE + 'crew/autopilot/approvals/EngineTiers.tsx, cursorthread/CrewRole.tsx, WorkerProvider.tsx.')
body8 = (banner('Map ACP engines explicitly. Saving pins each mapped engine’s current default model.')
         + banner('Engines that do not ask before they act are never offered as workers. They may review. Any provider lets Crew pick among the engines that can run workers.')
         + '<div style="display:flex;justify-content:flex-end;padding:2px 0">' + PLANNED + '</div>'
         + grp('Engine tiers') + '<div class="tbl">' + ''.join(crew_row(BY[n]) for n in ('Kiro', 'Factory Droid', 'Kimi Code')) + '</div>')
T = 'Settings · Crew: engine tiers with Unmanaged and Reviewer only'
add('engine-picker-crew-tiers', T, settings('engine-picker-crew-tiers', T + BETA, P8, 'crew', 'Crew', body8, height=760, width=1120), 'engine-picker-welcome-agents')


def crew_row_n(e):
    sub = 'Connects over ACP<br>Saved model: Not mapped' + ('<br>Reviewer only: “%s.”' % REASON if e['unm'] else '')
    return ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr);align-items:start"><span><span class="pl" style="background:var(--sel);color:var(--t1)">%s</span></span>'
            '<span><b style="font-weight:400;color:var(--t1)">%s</b><br><small class="t3" style="font-size:12px">%s</small>'
            '<span style="display:flex;gap:6px;flex-wrap:wrap;padding-top:6px">%s%s</span><span style="display:block;padding-top:6px">%s</span></span></div>'
            % (e['m'], e['n'], sub, ''.join(labels(e)), ROLE if e['unm'] else '', ghost('Map as reviewer' if e['unm'] else 'Map it')))


body9 = (banner('Engines that do not ask before they act are never offered as workers. They may review.')
         + '<div style="display:flex;justify-content:flex-end;padding:2px 0">' + PLANNED + '</div>'
         + grp('Engine tiers') + '<div class="tbl">' + ''.join(crew_row_n(BY[n]) for n in ('Kiro', 'Kimi Code')) + '</div>')
P9 = ('Beta for the Reviewer only chip; Planned for the labels, as in engine-picker-crew-tiers. At 560 px the labels and the chip wrap under the name and the button drops under them; the reason is a visible line here, as a tooltip does not exist on touch.' + CODE + 'EngineTiers.tsx.')
T = 'Settings · Crew: engine tiers in a narrow window'
add('engine-picker-crew-tiers-narrow', T, settings('engine-picker-crew-tiers-narrow', T + BETA, P9, 'crew', 'Crew', body9, narrow=True, height=640), 'engine-picker-crew-tiers')

# ---- thread header and history
HEAD_LIVE = '<span class="sub"><span class="hm">Kiro</span>%s%s</span>' % (UNM, NVF)
P10 = ('Planned. The thread header today shows the title, branch and Details; it does not name the engine, and the code shows the word Unmanaged only beside the composer (frame engine-picker-closed). '
       'Eng 4’s ruling is that a live thread on an Unmanaged engine says so where the person looks first, so the header carries the engine with Unmanaged and Not verified, the same words as in the picker.' + CODE + 'thread/ThreadView.tsx (header), details/DetailsPopover.tsx.')
T = 'Thread header on an Unmanaged engine'
add('engine-picker-thread-header', T, thread(
    'engine-picker-thread-header', T + ' (Planned)', P10, '', header=HEAD_LIVE, say='Kiro is working on the login redirect. Its actions are not held for your approval.',
    pick=KIRO_PICK, no_access=True, ctx=ctxrow('<span>main</span>', UNM_CTX)), 'engine-picker-crew-tiers-narrow')
P11 = ('Planned. A thread that is finished or archived is read-only history. Its header keeps the engine as a plain note, in the normal text colour with no icon and no label pills: “Ran on Kiro. It did not ask before it acted.” '
       'It has no composer, so there is nothing to choose and nothing to warn about.' + CODE + 'thread/ThreadView.tsx.')
T = 'Thread header, read-only history on an Unmanaged engine'
add('engine-picker-thread-history', T, thread(
    'engine-picker-thread-history', T + ' (Planned)', P11, '',
    header='<span class="sub"><span class="hm" style="color:var(--t2)">Ran on Kiro. It did not ask before it acted.</span></span>', say='Done. The login redirect is fixed on fix/login.', no_composer=True), 'engine-picker-thread-header')

# ---- host rows
P12 = ('Planned. One helper program runs each engine family; the app’s host list knows the claude and cursor slots only. Per-agent host entries for the ACP engines are merged in the service but need Eng 2’s HostDriver mapping before the app can show them, '
       'so these rows are Planned. A host row is not a place to choose an engine, so the labels follow the name as plain words.' + CODE + 'enginehost/contract.ts, settings/engineHost/HostGroup.tsx.')
host_rows = ''.join(tr(e['m'], e['n'], 'Runs through the ACP host' + (' · ' + NOTE_UNM if e['unm'] else ''), labels(e), pill('ok', 'Running')) for e in E[:3])
body12 = (banner('One helper program runs each engine family. Orbyn starts it, stops it when it is idle and restarts it if it crashes.')
          + grp('Engine hosts', ' ' + PLANNED) + '<div class="tbl">' + host_rows + '</div>')
T = 'Settings · Providers: per-agent engine host rows'
add('engine-picker-host-rows', T, settings('engine-picker-host-rows', T + ' (Planned)', P12, 'providers', 'Providers', body12, height=784, width=1120), 'engine-picker-thread-history')

# ---- ACP-only ready list (Beta)
P13 = ('Beta. Only the ACP engines: Ready, Not verified and Unmanaged, as the app’s own list writes them (known.rs, provider_list.rs). Each row reads its program as the line; the five new engines carry Unmanaged, with the note “Not seen asking before it acts.”, '
       'and Kimi Code, which asks, has Not verified only. No Open: an ACP engine has no detail page yet. This frame draws nothing the code does not build; engine-new-* list frames stay Planned because they mix in engines that are not in the code. Programs and paths are samples.'
       + CODE + 'provider_list.rs, provider_facts.rs, settings/providers/ProviderTable.tsx.')
rows13 = ''.join(tr(e['m'], e['n'], e['prog'] + (' · ' + NOTE_UNM if e['unm'] else ''), [pill('ok', 'Ready')] + labels(e)) for e in E)
body13 = (banner('Orbyn lists an engine when it finds its program on this computer. A label says what Orbyn has seen work on a real install and what it has not; “Not verified” is not a promise that a feature works.')
          + grp('ACP engines') + '<div class="tbl">' + rows13 + '</div>')
T = 'Settings · Providers: ACP engines only, ready'
add('engine-acp-list-only-ready', T, settings('engine-acp-list-only-ready', T + BETA, P13, 'providers', 'Providers', body13, height=784, width=1120), 'engine-acp-list-ready')

# ---------------------------------------------------------------- apply: inserts, TOC, count
n = src.count('<section id=')
out = src
for fid, html, after in frames:
    sec = section(out, after)
    p = out.index(sec) + len(sec)
    out = out[:p] + html + out[p:]
    m = re.search(r'<a href="#%s">.*?</a>' % re.escape(after), out)
    assert m, after
    out = out[:m.end()] + '<a href="#%s">%s</a>' % (fid, TITLES[fid]) + out[m.end():]
assert out.count('<section id=') == n + len(frames)
mm = re.search(r'(\d+) screens, each drawn', out)
assert mm and int(mm.group(1)) == n, mm.group(0)
out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + len(frames)), 1)


# ---------------------------------------------------------------- the agreed sentences on the #404 frames
def edit_section(text, sid, fn):
    sec = section(text, sid)
    new = fn(sec)
    assert new != sec, sid
    return text.replace(sec, new, 1)


FAIL = {'Kiro': 'It exited with code 1.', 'Factory Droid': 'It could not be started.', 'Oh My Pi': 'It exited with code 1.',
        'Mistral Vibe': 'It did not answer in time.', 'GLM': 'It exited with code 1.', 'Kimi Code': 'It exited with code 1.'}
STATES = {'engine-acp-kiro-states': 'Kiro', 'engine-acp-droid-states': 'Factory Droid', 'engine-acp-omp-states': 'Oh My Pi',
          'engine-acp-vibe-states': 'Mistral Vibe', 'engine-acp-glm-states': 'GLM', 'engine-acp-kimi-states': 'Kimi Code'}


def fix_states(name):
    e = BY[name]

    def fn(t):
        pat = re.compile(re.escape(name) + r' exited when Orbyn started it as [^<]*?\. Check its log or update it\.')
        assert len(pat.findall(t)) == 1, (name, 'failed sentence')
        t = pat.sub(lambda m: 'Couldn’t run %s. %s' % (e['path'], FAIL[name]), t)
        pat2 = re.compile(re.escape(name) + r' isn’t signed in\. [^<]*?, then try again\.')
        found = pat2.findall(t)
        assert len(found) == 1, (name, 'signed-out sentence')
        if e['cmd']:
            assert found[0] == e['out'], (name, found[0])
        else:
            t = pat2.sub(lambda m: e['out'], t)
        return t
    return fn


for sid, name in STATES.items():
    out = edit_section(out, sid, fix_states(name))

LF = re.compile(r'(<b style="font-weight:400;color:var\(--t1\)">([^<]+)</b><br><small class="t3" style="font-size:12px">)Exited when Orbyn started it\. Check its log or update it\.(</small>)')
for sid, expect in (('engine-acp-list-failed', 6), ('engine-acp-list-failed-narrow', 2)):
    sec = section(out, sid)
    new, c = LF.subn(lambda m: m.group(1) + 'Couldn’t run %s. %s' % (BY[m.group(2)]['path'], FAIL[m.group(2)]) + m.group(3), sec)
    assert c == expect, (sid, c)
    out = out.replace(sec, new, 1)


# Kiro and Kimi Code have a sign-in command, so their auth is unknown until the engine fails to open (authLabels.unknown), not "No login needed"
LOGIN = re.compile(r'(<b>Login</b><small>)No login needed(</small></div><span class="mono t2"[^>]*>(?:kiro-cli|kimi) login)')
for sid in ('engine-acp-kiro-states', 'engine-acp-kimi-states'):
    sec = section(out, sid)
    new, c = LOGIN.subn(r'\1Login unknown\2', sec)
    assert c == 2, (sid, c)
    old = 'Login reads No login needed, and the labels'
    assert new.count(old) == 1, sid
    new = new.replace(old, 'Login reads Login unknown with the command to copy (auth is only learned when the engine fails to open, as the app’s own label says), and the labels')
    out = out.replace(sec, new, 1)

sec = section(out, 'engine-new-signin')
assert sec.count('Sign in through its own CLI.') == 1
out = out.replace(sec, sec.replace('Sign in through its own CLI.', 'Sign in with its own app.'), 1)

for sid in list(STATES) + ['engine-acp-list-failed', 'engine-acp-list-failed-narrow', 'engine-new-signin']:
    t = section(out, sid)
    for old in ('Check its log or update it', 'own CLI', 'xited when Orbyn started it'):
        assert old not in t, (sid, old)

assert out.count('<section id=') == n + len(frames)
open(PATH, 'w', encoding='utf-8').write(out)
print('added %d frames: %s; sentences fixed on %d frames' % (len(frames), [f[0] for f in frames], len(STATES) + 3))
