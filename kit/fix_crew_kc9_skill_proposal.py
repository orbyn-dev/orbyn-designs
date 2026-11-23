"""Crew, KC9 "Skill proposals" (docs/crew.md "Kiro Crew features" row KC9, docs/parity.md row M29; plan: harness-crew/crew-kiro-gaps.md).
Ideas only from Kiro Crew's docs (Apache-2.0); nothing copied. All frames are Planned: nothing proposes, stores or adds a skill from lessons today, and no lesson exists in the app yet either (KC5 is also Planned).
App read only through `git show origin/main:<path>` on repo/orbyn-engineering; every file named in a caption is a path in that tree.

Executed by crew.py (exec in its namespace, last). It edits SECTIONS. Idempotent: crew.py rebuilds the page from its sources on every run; frames already in SECTIONS are not added twice; no existing section is
changed (asserted); the added sections sit together at the end of group "32. Lessons". Alone: python3 kit/fix_crew_kc9_skill_proposal.py

Adds 15 frames (ids kc9-skill-proposal-*). The shell, the Lessons page and the dialog and toast markup are taken from the merged Lessons frames (lessons-card, lessons-list, lessons-list-narrow, lessons-delete-confirm,
lessons-deleted-undo) at build time, so they stay the same as those frames; the Skills page shell is kit/crew_kc9_skills_shell.html (the sidebar and title bar of the t-skills frame in engineer-designs.html).
This file keeps its own constants (kc4 and others reassign module-level names such as _NOTE and _SRC in the shared namespace, so none of those is reused).
"""
import os as _os
import re as _re9
from html.parser import HTMLParser as _HP9

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_K9_BEFORE = list(SECTIONS)
_K9_GROUP = "32. Lessons"


def _k9_idx(i):
    for _k, _s in enumerate(SECTIONS):
        if _s[1] == i:
            return _k
    raise AssertionError(('kc9: no section', i))


def _k9_stage(i):
    return SECTIONS[_k9_idx(i)][4]


# ------------------------------------------------------------------ shells taken from the merged Lessons frames
_W_OPEN = '<div class="cwsheet" style="max-width:760px;margin-top:44px">'
_N_OPEN = '<div class="cwsheet" style="margin-top:44px;padding:14px">'
_TAIL = '</main></div></div></div>'

_s = _k9_stage('lessons-card')
assert _s.count(_W_OPEN) == 1 and _s.endswith('</div></div>' + _TAIL)
_WIDE_PRE = _s[:_s.index(_W_OPEN)] + _W_OPEN
assert _re9.match(r'<div class="stage"><div class="app uni has-side collapsed" style="height:\d+px">', _WIDE_PRE)

_s = _k9_stage('lessons-list-narrow')
assert _s.count(_N_OPEN) == 1 and _s.endswith('</div></div>' + _TAIL)
_NARROW_PRE = _s[:_s.index(_N_OPEN)] + _N_OPEN
assert _NARROW_PRE.startswith('<div class="stage"><div class="app uni has-side collapsed" style="width:640px;height:')

_s = _k9_stage('lessons-list')
_LIST_INNER = _s[_s.index(_W_OPEN) + len(_W_OPEN):-len('</div></div>' + _TAIL)]
_s = _k9_stage('lessons-list-narrow')
_LIST_N_INNER = _s[_s.index(_N_OPEN) + len(_N_OPEN):-len('</div></div>' + _TAIL)]

_s = _k9_stage('lessons-deleted-undo')
_t0 = _s.index('<div class="toast"')
assert _s.endswith('</div>' + _TAIL) or _s.endswith(_TAIL)
_TOAST_TPL = _s[_t0:_s.rindex(_TAIL)]
assert _TOAST_TPL.count('Lesson deleted') == 2 and _TOAST_TPL.startswith('<div class="toast"') and _TOAST_TPL.endswith('</div>')

_SKILLS_SHELL = open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)) if '__file__' in globals() else HERE, 'crew_kc9_skills_shell.html'), encoding='utf-8').read()
assert _SKILLS_SHELL.startswith('<div class="stage"><div class="app  uni has-side">') and _SKILLS_SHELL.count('<main') == 0


def _w(h, body, overlay=''):
    return _re9.sub(r'height:\d+px', 'height:%dpx' % h, _WIDE_PRE, count=1) + body + '</div></div>' + overlay + _TAIL


def _n(h, body, overlay=''):
    return _re9.sub(r'height:\d+px', 'height:%dpx' % h, _NARROW_PRE, count=1) + body + '</div></div>' + overlay + _TAIL


# ------------------------------------------------------------------ constants (own copies)
_IC = '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>'
_PLWHY = 'Planned: no code proposes, stores or adds a skill from lessons, and no card or page for it is built (KC9, parity M29)'
_PL = '<span class="cwpv" style="height:16px;margin-left:6px;vertical-align:middle;white-space:nowrap" title="%s">Planned</span>' % _PLWHY
_H3 = '<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">%s<span class="cwpv">Preview</span>' + _PL + '</h3>'
_P = '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">%s</p>'
_SM = '<span style="color:var(--t3);font-size:12px;line-height:1.5">%s</span>'
_FOOT = ('<p class="t11n" style="margin:2px 0 0;display:flex;gap:6px;align-items:flex-start;color:var(--t3);font-size:12px;line-height:1.45">' + _IC % 'info' +
         '<span>Workers run as you, with your machine’s permissions.</span></p>')
_BACK = ('<div style="display:flex"><span class="t10r" style="margin-left:0;white-space:nowrap;display:inline-flex;align-items:center;gap:2px" role="link" aria-label="Back to Lessons">' + _IC % 'left' +
         '<span style="text-decoration:underline;text-underline-offset:2px">Back to Lessons</span></span></div>')
_U = '<u style="text-underline-offset:2px;color:var(--t1)">%s</u>'
_REPOCHIP = '<span class="apchip ">This repository</span> <span style="color:var(--t3)">orbyn-engineering</span>'

_NAME = 'redirect-checks'
_PATH = 'skills/redirect-checks/SKILL.md'
_DESC = 'Check where a redirect or returnTo link goes before changing code that follows it.'
_SKILL = [
    '---',
    'name: redirect-checks',
    'description: "' + _DESC + '"',
    '---',
    '',
    '# Redirect checks',
    '',
    'Use when a task changes how the app follows a redirect or a returnTo link.',
    '',
    '1. Keep the target inside the app. A redirect that followed an outside target failed the auth-paths checks before.',
    '2. Keep the check in web/nav/redirect.ts, not in the login page.',
    '3. Before renaming or removing a helper that builds returnTo links, look for old links that still use it. A helper rename once stopped old returnTo links from redirecting.',
    '',
    'Drafted by Crew from 3 lessons learned in orbyn-engineering.',
]
_NLINES = len(_SKILL)
_NCHARS = len('\n'.join(_SKILL))
assert _NLINES == 14
_SHOWN = 8

_LES = [
    ('Repeated failure', 'apchip ', 'Checks like a unit test failed on auth-paths before: a redirect followed a target outside the app.', 'Task 5b2d8a3 and 1 more', 'Sat 7 Nov, 14:20'),
    ('Confirmed escape', 'apchip no', 'A change like web/nav escaped: old returnTo links stopped redirecting after a helper was renamed.', 'Rename the legacy returnTo helper', 'Sat 7 Nov, 15:40'),
    ('Your correction', 'apchip dim', 'Keep the redirect check in web/nav/redirect.ts, not in the login page.', 'Task 91c4e07', 'Sat 7 Nov, 16:30'),
]
for _l in _LES:   # the texts and kinds are the three sample lessons the merged Lessons list already draws
    assert _k9_stage('lessons-list').count(_l[2]) == 1, ('kc9: lesson text not in lessons-list', _l[2])

_SCAN = ('Crew is meant to scan the text for secrets before it makes a proposal, so a text that holds one is never proposed, and to scan it again when you edit it.')


# ------------------------------------------------------------------ pieces
def _txt(n):
    return '\n'.join(_SKILL[:n])


def _mono(text, ring='transparent', extra=''):
    return ('<div role="textbox" aria-multiline="true" aria-readonly="true" aria-label="Proposed skill text" style="font-family:var(--mono);font-size:12px;line-height:1.6;white-space:pre-wrap;overflow-wrap:anywhere;'
            'background:var(--main);border-radius:9px;padding:9px 12px;color:var(--t1);box-shadow:inset 0 0 0 1px %s%s">%s</div>' % (ring, extra, text))


def _lrow(l, first):
    return ('<div style="display:flex;gap:10px;align-items:flex-start;padding:7px 0;%s"><span class="%s" style="flex:none">%s</span>'
            '<span style="flex:1;min-width:0;color:var(--t1);font-size:12px;line-height:1.45">%s<br><small style="color:var(--t3);font-size:11.5px">%s · %s</small></span>'
            '<span class="ghost sm" role="link" aria-label="Open this lesson" style="flex:none">Open</span></div>' % ('' if first else 'border-top:1px solid var(--line);', l[1], l[0], l[2], _U % l[3], l[4]))


def _actions(approve_on=True, narrow=False):
    ap = ('<span class="ghost" role="button">Approve</span>' if approve_on else
          '<span class="ghost" role="button" aria-disabled="true" style="opacity:.5">Approve</span>')
    return ('<div class="t13row" style="flex-wrap:wrap;margin-top:2px"><span class="btn" role="button">' + _IC % 'doc' + 'Review</span>' + ap +
            '<span class="ghost" role="button" style="%s">Dismiss</span></div>' % ('' if narrow else 'margin-left:auto'))


def _proposal(kind):
    """kind: wide, narrow, stale. The proposal card as it sits on the Lessons page."""
    narrow = kind == 'narrow'
    stale = kind == 'stale'
    n_les = 2 if stale else 3
    les = _LES[:2] if stale else _LES
    head = ('<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap"><h6>Proposed skill</h6><span class="apchip" style="background:var(--blue-bg);color:var(--blue)">Proposed</span>'
            '<span style="margin-left:auto;color:var(--t3);font-size:11.5px">Proposed Sat 7 Nov, 16:31</span></div>')
    what = ('<div><b style="font-family:var(--mono);font-size:14px;font-weight:500;color:var(--t1)">%s</b></div>'
            '<div style="color:var(--t1);font-size:13px;line-height:1.5">%s</div>' % (_NAME, _DESC))
    if stale:
        based = ('<b>2 lessons now <span style="color:var(--t3)">(3 when it was proposed)</span></b>')
        stale_note = ('<div class="fbx amber" role="status" style="flex-direction:row;gap:8px;align-items:flex-start;font-size:12.5px;color:var(--t1)">' + _IC % 'alert' +
                      '<span><b style="font-weight:500">Based on 2 lessons now: needs 3.</b> A lesson it was based on was deleted, so the pattern no longer has three. '
                      'You can still read the text or dismiss it; Approve is off.</span></div>')
    else:
        based = '<b>3 lessons with the same pattern: redirects and returnTo links</b>'
        stale_note = ''
    if narrow:
        exp = ('<div style="display:flex;align-items:center;gap:4px;color:var(--t1);font-size:12px" role="button" aria-expanded="false" aria-label="Show the 3 lessons">' + _IC % 'right' +
               '<span style="text-decoration:underline;text-underline-offset:2px">Show the 3 lessons</span></div>')
        les_html = ''
    else:
        exp = ('<div style="display:flex;align-items:center;gap:4px;color:var(--t1);font-size:12px" role="button" aria-expanded="true" aria-label="Hide the %d lessons">' % n_les + _IC % 'down' +
               '<span style="text-decoration:underline;text-underline-offset:2px">Hide the %d lessons</span></div>' % n_les)
        les_html = '<div>' + ''.join(_lrow(l, i == 0) for i, l in enumerate(les)) + '</div>'
    kv = ('<div class="fkv" style="grid-template-columns:%s minmax(0,1fr)"><span>Based on</span><div style="display:flex;flex-direction:column;gap:6px;min-width:0">%s%s%s</div>'
          '<span>Applies to</span><b>%s</b><span>Would be saved as</span><b><span style="font-family:var(--mono);font-size:11.5px">%s</span> in the skills workspace</b></div>'
          % ('96px' if not narrow else '84px', based, exp, les_html, _REPOCHIP, _PATH))
    shown = _SHOWN if not narrow else 6
    pv = ('<div style="display:flex;flex-direction:column;gap:5px"><span style="color:var(--t3);font-size:11.5px">Proposed text (SKILL.md), first %d of %d lines</span>' % (shown, _NLINES) +
          _mono(_txt(shown) + '\n…') + '</div>')
    note = ('<div style="display:flex;flex-direction:column;gap:3px;color:var(--t3);font-size:12px;line-height:1.5"><span><b style="font-weight:500;color:var(--t1)">Nothing is added until you approve.</b> '
            'A lesson is data in a brief; a skill is instructions, so you read it first. Until then the skills workspace is unchanged.</span><span>' + _SCAN + '</span></div>')
    return ('<div class="fbx" role="region" aria-label="Proposed skill %s" style="gap:10px;padding:14px 16px;box-shadow:inset 0 0 0 1px var(--line2)">' % _NAME + head + what + stale_note + kv + pv + note +
            _actions(not stale, narrow) + '</div>')


def _section(inner_card_or_none, count):
    body = inner_card_or_none or ('<div class="fbx" role="status"><h6>No proposals</h6><p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">'
                                  'Crew proposes a skill when 3 or more lessons share a pattern. You read it and approve it; nothing is added to the skills workspace on its own.</p></div>')
    return ('<h5 class="t10h5">Skill proposals<span class="t10r" style="text-decoration:none">%s</span></h5>' % count) + body


def _list_page(inner, section, status='', rows_fn=None):
    """The Lessons list with the Skill proposals section before the first group."""
    i = inner.index('<h5 class="t10h5">')
    assert inner.count('<h5 class="t10h5">This repository') == 1
    out = inner[:i] + status + section + inner[i:]
    return rows_fn(out) if rows_fn else out


def _became(html, narrow=False):
    """Mark the three source lessons 'Became a skill' on the list."""
    chip = '<span class="apchip ok" style="margin:0 4px 4px 0">Became a skill</span>'
    for l in (_LES[0], _LES[1], _LES[2]):
        if narrow:
            old = '<span style="color:var(--t1);font-size:12.5px;line-height:1.45">%s</span>' % l[2]
            new = '<div class="t14r">' + chip + '</div>' + old
            assert html.count(old) == 1, ('kc9 became narrow', l[2])
        else:
            old = '<div style="color:var(--t1)">%s</div>' % l[2]
            new = '<div style="color:var(--t1)">' + chip + ' ' + (_U % _NAME) + '<br>%s</div>' % l[2]
            assert html.count(old) == 1, ('kc9 became wide', l[2])
        html = html.replace(old, new)
    return html


def _status_ok(msg):
    return '<div class="cwbn " role="status" style="margin:0;background:var(--green-bg)">' + _IC % 'ok' + '<span>%s</span></div>' % msg


def _banner(head, msg, act=''):
    return ('<div role="alert" style="display:flex;align-items:flex-start;gap:10px;padding:12px 14px;border-radius:12px;background:var(--red-bg);color:var(--t1);font-size:12.5px;line-height:1.45">'
            '<span style="flex:none;margin-top:1px;color:var(--red)">' + _IC % 'alert' + '</span><span style="display:flex;flex-direction:column;flex:1;min-width:0"><b style="font-weight:500">%s</b>'
            '<span style="color:var(--t2)">%s</span></span>%s</div>' % (head, msg, act))


def _dialog(title, text, rows, buttons, extra='', top=1260):
    return ('<div class="cwov" style="align-items:flex-start;padding-top:%dpx"><div><div class="cwdlg" style="width:600px"><h4>%s</h4><p>%s</p><div class="fbx"><div class="fkv">%s</div></div>%s<div class="ra">%s</div></div></div></div>'
            % (top, title, text, rows, extra, buttons))


# ------------------------------------------------------------------ the review page
_KV_REVIEW = ('<div class="fbx"><h6>The proposal</h6><div class="fkv" style="grid-template-columns:120px minmax(0,1fr)">'
              '<span>Name</span><b><span style="font-family:var(--mono);font-size:12px">%s</span></b>'
              '<span>What it does</span><b>%s</b>'
              '<span>Based on</span><b>%s</b>'
              '<span>Applies to</span><b>%s</b>'
              '<span>Will be saved as</span><b><span style="font-family:var(--mono);font-size:11.5px">%s</span> in the skills workspace, with one line for it in <span style="font-family:var(--mono);font-size:11.5px">skills/catalog.json</span></b>'
              '</div></div>' % (_NAME, _DESC, ' · '.join(_U % t for t in ('Task 5b2d8a3 and 1 more', 'Rename the legacy returnTo helper', 'Task 91c4e07')) + ' (3 lessons)', _REPOCHIP, _PATH))


def _review(mode='view', narrow=False, text=None):
    """mode: view, refused, approving, failed."""
    body = _BACK + _H3 % 'Crew › Proposed skill'
    if mode == 'failed':
        body += _banner('Can’t add the skill', 'The skills workspace refused the write: %s could not be created (permission denied). Nothing was added. Your text is still here and the proposal is still open.' % _PATH,
                        '<span class="ghost sm" style="flex:none;margin-left:8px" role="button">Try again</span>')
    elif mode == 'refused':
        body += ('<div role="alert" style="display:flex;align-items:flex-start;gap:10px;padding:12px 14px;border-radius:12px;background:var(--red-bg);color:var(--t1);font-size:12.5px;line-height:1.45">'
                 '<span style="flex:none;margin-top:1px;color:var(--red)">' + _IC % 'alert' + '</span><span style="flex:1;min-width:0"><b style="font-weight:500">Not added:</b> this looks like it holds a secret. Edit it and approve again.</span></div>')
    elif mode == 'approving':
        body += ('<div class="cwbn " role="status" style="margin:0">' + _IC % 'info' + '<span><b>Adding the skill.</b> It is not listed or used until the write has finished.</span></div>')
    else:
        body += ('<div class="cwbn " style="margin:0">' + _IC % 'info' + '<span><b>Nothing is installed or enabled until you press Approve.</b> Until then the skills workspace is unchanged: the skill is not listed and not used.</span></div>')
    body += _KV_REVIEW
    lines = list(_SKILL) if text is None else text
    ring = {'view': 'var(--t2)', 'refused': 'var(--red)', 'approving': 'var(--line2)', 'failed': 'var(--t2)'}[mode]
    ro = 'true' if mode == 'approving' else 'false'
    box = ('<div class="t12fl"><span class="t12lb">Skill text (SKILL.md)%s</span><div role="textbox" aria-multiline="true" aria-readonly="%s" aria-label="Skill text" '
           'style="font-family:var(--mono);font-size:12px;line-height:1.6;white-space:pre-wrap;overflow-wrap:anywhere;background:var(--raise);border-radius:9px;padding:10px 12px;color:var(--t1);box-shadow:inset 0 0 0 1px %s">%s</div>'
           '<span class="t12lb" style="text-align:right">%d lines · %d characters</span></div>' % ('' if mode == 'approving' else '. You can edit it.', ro, ring, '\n'.join(lines), len(lines), len('\n'.join(lines))))
    body += box
    body += _P % ('Keep the name line as it is: the skills workspace lists a skill only when the name in the file is the name of its folder. ' + _SCAN)
    if mode == 'approving':
        foot = ('<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap"><span role="status" style="display:inline-flex;align-items:center;gap:8px;color:var(--t2);font-size:12px"><i class="spin" aria-hidden="true"></i>'
                'Adding %s to the skills workspace.</span><span style="margin-left:auto;display:flex;gap:8px"><span class="ghost" role="button" aria-disabled="true">Cancel</span>'
                '<span class="btn" role="button" aria-busy="true" aria-disabled="true">Adding…</span></span></div>' % _NAME)
    else:
        what = 'Approve adds the skill to the skills workspace and lists it on the Skills page. Cancel leaves the proposal where it is.' if mode != 'failed' else 'Nothing was written. Approve or Try again sends the same text once more.'
        foot = ('<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap"><span style="color:var(--t3);font-size:12px;flex:1;min-width:200px">%s</span><span style="margin-left:auto;display:flex;gap:8px">'
                '<span class="ghost" role="button">Cancel</span><span class="btn" role="button">Approve</span></span></div>' % what)
    body += foot
    return body + _FOOT


# ------------------------------------------------------------------ the Skills page
_FILTERS = ('<div class="filters" style="flex-wrap:wrap;row-gap:6px"><span class="pill on">All</span><span class="pill">Workflow and planning</span><span class="pill">Engineering practice</span>'
            '<span class="pill">Product design</span><span class="pill" style="margin-left:auto">' + _IC % 'search' + 'Search skills</span></div>')


def _skc(name, desc, foot):
    return ('<div class="skc"><b>%s</b><span class="skd">%s</span><div style="margin-top:auto;display:flex;gap:6px;align-items:center">%s</div></div>' % (name, desc, foot))


_BUILT = ('<span class="st neutral">Built in</span><span class="t3" style="font-size:11.5px">%s</span>')


def _skills_item():
    prop = ('<div class="skc" role="region" aria-label="Proposed skill %s" style="box-shadow:inset 0 0 0 1px var(--t3);background:var(--main)"><b>%s</b><span class="skd">%s</span>'
            '<div style="margin-top:auto;display:flex;gap:6px;align-items:center;flex-wrap:wrap"><span class="st info">Proposed</span><span class="t3" style="font-size:11.5px">From 3 lessons · This repository</span>'
            '</div><div style="display:flex"><span class="btn sm" role="button" style="color:var(--btnt)">Review</span></div></div>' % (_NAME, _NAME, _DESC))
    cards = (_skc('orbyn-workflow', 'Route engineering work through investigation, design, implementation and verification, including open-source contribution intake and bounded PR feedback/CI iteration.', _BUILT % 'Workflow and planning') +
             _skc('architect', 'Design data shapes, interfaces, ownership, statecharts and module boundaries for substantive features or refactors; use for lifecycle rules and code organization.', _BUILT % 'Engineering practice') +
             _skc('tdd', 'Design focused contract tests, failing-before regressions or verification of critical properties; use for requested TDD and verification drift.', _BUILT % 'Engineering practice'))
    main = ('<main class="sheet"><div class="ph bar"><h3>Skills</h3><span class="sub">37 built in · 1 proposed</span><div class="acts"><span class="ghost">' + _IC % 'refresh' + 'Check for updates</span></div></div>' + _FILTERS +
            '<div class="pad" style="padding-top:0"><h5 class="t10h5" style="margin-top:2px">Proposed<span class="t10r" style="text-decoration:none">1</span></h5>'
            '<div class="skl" style="grid-template-columns:repeat(3,minmax(0,1fr))">' + prop + '</div>'
            '<span style="color:var(--t3);font-size:12px;line-height:1.5">Crew proposed this from 3 lessons on this device. Nothing is added until you review and approve it; Review opens the same page as on Lessons.</span>'
            '<h5 class="t10h5" style="margin-top:6px">Built in</h5><div class="skl">' + cards + '</div></div></main>')
    return _SKILLS_SHELL + main + '</div></div></div>'


def _skill_added():
    main = ('<main class="sheet"><div class="ph bar"><h3>%s</h3><span class="sub">Added from 3 lessons · This repository</span><div class="acts"><span class="ghost">Open folder</span><span class="btn">Use in a new thread</span></div></div>'
            '<div class="cols"><div class="blk"><div class="bh"><b>What it does</b></div><p class="t2" style="margin:0;line-height:1.7">%s</p>'
            '<div class="bh" style="padding-top:16px"><b>Where it came from</b><span>Added by you, Sat 7 Nov, 16:48</span></div>%s'
            '<p class="t2" style="margin:8px 0 0;font-size:12px;color:var(--t3)">The lessons stay on the Lessons page, marked Became a skill.</p></div>'
            '<div class="blk"><div class="bh"><b>Files</b></div><div class="tree"><div class="on">' % (_NAME, _DESC, ''.join(
                '<div class="kv" style="justify-content:flex-start;gap:16px"><span style="flex:none;width:130px">%s</span><b style="font-weight:400;color:var(--t1)">%s</b></div>' % (l[0], _U % l[3]) for l in _LES)) +
            _IC % 'doc' + 'SKILL.md</div></div></div></div></main>')
    return _SKILLS_SHELL + main + '</div></div></div>'


# ------------------------------------------------------------------ the dialogs and the toast
_CONFIRM = _dialog('Add redirect-checks to the skills workspace?',
                   'Crew writes the skill to the skills workspace and lists it on the Skills page. It writes nothing to your repository. You have not opened the full text yet.',
                   '<span>Skill</span><b><span style="font-family:var(--mono);font-size:12px">%s</span></b><span>Will be saved as</span><b><span style="font-family:var(--mono);font-size:11.5px">%s</span></b>'
                   '<span>Applies to</span><b>This repository (orbyn-engineering)</b><span>Text</span><b>As proposed, %d lines. <u style="text-underline-offset:2px">Read the full text first</u></b>' % (_NAME, _PATH, _NLINES),
                   '<span class="ghost">Cancel</span><span class="btn">Add to skills workspace</span>')

_CHECK = ('<span role="checkbox" aria-checked="true" aria-label="Don’t propose this pattern again" style="width:15px;height:15px;border-radius:4px;background:var(--t1);color:var(--main);display:inline-flex;'
          'align-items:center;justify-content:center;flex:none"><svg class="ic sm" style="width:11px;height:11px" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7"/></svg></span>')
_DISMISS = _dialog('Dismiss this proposal?', 'Nothing was added to the skills workspace. The three lessons it was based on stay as they are.',
                   '<span>Skill</span><b><span style="font-family:var(--mono);font-size:12px">%s</span></b><span>Based on</span><b>3 lessons · This repository (orbyn-engineering)</b>' % _NAME,
                   '<span class="ghost">Cancel</span><span class="btn">Dismiss</span>',
                   '<div class="opt" role="group">' + _CHECK + '<span style="display:flex;flex-direction:column"><span>Don’t propose this pattern again</span>'
                   '<small style="color:var(--t3);font-size:11.5px">Crew will not propose a skill from this pattern. The lessons themselves stay.</small></span></div>')

_TOAST = _TOAST_TPL.replace('aria-label="Lesson deleted. Undo for 10 seconds"', 'aria-label="Proposal dismissed. Undo for 10 seconds"').replace('<span>Lesson deleted ·</span>', '<span>Proposal dismissed. Crew won’t propose this pattern again.</span>')
assert _TOAST != _TOAST_TPL and 'Lesson deleted' not in _TOAST


# ------------------------------------------------------------------ frames
_P0 = 'Planned, not built: '
_SAMPLE = 'Sample data: the repository, lessons, skill, counts and dates are examples. '
_SRC = ('Source: Crew gap KC9 (docs/crew.md, Kiro Crew features; parity row M29). App read (origin/main): web/src/features/skills/SkillsPage.tsx (the Skills page lists the skills workspace as read-only cards, every one “Built in”, and a skill’s own page), '
        'crates/orbyn-core/src/tools/skills.rs (a skill is a folder skills/&lt;name&gt;/SKILL.md whose name line must match its entry in skills/catalog.json, or it is not listed; nothing writes a skill today), '
        'crates/orbyn-core/src/project/workspace.rs (the skills workspace is a Git folder; a move or swap refuses local edits). Sources: Kiro Crew docs, reviewed for ideas, nothing copied.')
_RULE = ('It is meant to be the person’s decision alone: Crew proposes, a person reads and approves, and nothing is added to the skills workspace, listed or used on its own. ')

_H = {'card': 2440, 'card-narrow': 2400, 'review': 990, 'review-narrow': 1000, 'review-refused': 1010, 'confirm': 2440, 'approving': 1000, 'approved': 1890,
      'approve-failed': 1020, 'dismiss-confirm': 2440, 'dismissed': 1740, 'stale': 2460, 'none': 1740}
_FR = []


def _add(sid, title, desc, stage):
    _FR.append((_K9_GROUP, 'kc9-skill-proposal-' + sid, title + ' (Planned)', _P0 + desc + ' ' + _SAMPLE + _SRC, stage))


_CARD = _proposal('wide')
_CARD_N = _proposal('narrow')
_CARD_S = _proposal('stale')
_PAGE_CARD = _list_page(_LIST_INNER, _section(_CARD, '1'))
_PAGE_NONE = _list_page(_LIST_INNER, _section(None, '0'))

_add('card', 'Settings › Crew › Lessons: a proposed skill',
     'the Lessons page with a Skill proposals section above the groups. Three lessons with the same pattern (here redirects and returnTo links: a repeated failure, a confirmed escape and your correction) made one proposal. '
     'The card shows the skill’s name and what it does in one line, “Based on 3 lessons” with the three lessons listed (each opens its own card; the list is open here and folds), where it applies (all three lessons are for this repository, so the skill is too), '
     'where it would be saved in the skills workspace (skills/redirect-checks/SKILL.md), the first 8 of its 14 lines, and the secret scan sentence, written “is meant to” because nothing is built and no test has run. '
     'Three actions: Review opens the whole text (kc9-skill-proposal-review), Approve asks first (kc9-skill-proposal-confirm), Dismiss asks whether Crew may propose this pattern again (kc9-skill-proposal-dismiss-confirm). '
     'Placement: the Lessons page and the Skills page (kc9-skill-proposal-skills-item) only. There is no row in Needs you: Needs you (KC3) is one service field for a task, a run or a merge that waits for a person, and a proposal blocks nothing, '
     'so a row there would be a nag for something that can wait. Whether KC3’s field should ever carry a proposal is an open question for Engineering 2. How Crew decides that three lessons share a pattern, and who writes the text '
     '(a template filled from the lessons, or a model call with a budget), are not decided. ' + _RULE,
     _w(_H['card'], _PAGE_CARD))

_add('card-narrow', 'Settings › Crew › Lessons in a narrow window (640 px): a proposed skill',
     'the same card below 640 px. The three lessons fold behind “Show the 3 lessons”, the text preview is the first 6 lines, the facts stack under their labels and the three actions wrap onto one row. Nothing is cut: the path and the lines wrap. '
     'The lessons list below it is the narrow Lessons list (lessons-list-narrow). ' + _RULE,
     _n(_H['card-narrow'], _list_page(_LIST_N_INNER, _section(_CARD_N, '1'))))

_add('review', 'Settings › Crew › Proposed skill: read it and approve',
     'the full review, a page of its own like a lesson’s card (Back to Lessons returns). It opens from Review on the card, or from Review on the Skills page, and shows the whole proposed SKILL.md in a box you can edit before you approve: '
     'the name, what it does, the three lessons it is based on, where it applies, and where it would be saved: skills/redirect-checks/SKILL.md in the skills workspace, with one line for it in skills/catalog.json (the app lists a skill only through that file, and only when the name line in the text is the name of its folder, so the page says to keep the name line as it is). '
     'The blue line at the top states the rule: nothing is installed or enabled until Approve, and until then the skills workspace is unchanged. Approve and Cancel sit at the foot. Approve here has no second dialog, because this page already shows everything the dialog of kc9-skill-proposal-confirm would. '
     'Whether the person may widen the scope to all repositories, and what category the catalog line gets (the app’s page accepts none), are open questions for Engineering 4. ' + _RULE,
     _w(_H['review'], _review('view')))

_add('review-narrow', 'Settings › Crew › Proposed skill in a narrow window (640 px)',
     'the review below 640 px: one column, the facts stack, the text box keeps its mono lines and wraps, Approve and Cancel stay on one row. ' + _RULE,
     _n(_H['review-narrow'], _review('view', narrow=True)))

_add('review-refused', 'Settings › Crew › Proposed skill: the secret scan refused the edit',
     'the review after you edit the text and press Approve, when the secret scan finds what looks like a key in it (here in an added line). Wording follows the lead’s ruling for a refused lesson (“Not saved: this looks like it holds a secret. Edit it and save again.”): '
     '“Not added: this looks like it holds a secret. Edit it and approve again.” It is a proposal for Engineering 2, and the service’s own words win when it is built. The box keeps what you typed and is outlined red, and nothing was added to the skills workspace. '
     'A proposal Crew itself drafts is meant to be scanned before it is shown, so this refusal is for what you add by hand. ' + _RULE,
     _w(_H['review-refused'], _review('refused', text=_SKILL[:-2] + ['4. Use the staging token sk-live-xxxxxxxxxxxx when you test a redirect.', ''] + _SKILL[-1:])))

_add('confirm', 'Settings › Crew › Lessons: Approve asks first',
     'the dialog over the Lessons page when you press Approve on the card without opening Review. It is the person’s confirmation: the question names the skill and the skills workspace, the rows show where it would be saved, who it applies to and that the full text has not been opened '
     '(a link opens it first), and the button reads “Add to skills workspace”. It is the plain button, not red: the skill is a new folder, and nothing is lost. Writing is a change to the skills workspace, which is a Git folder: '
     'a later library update or move refuses local edits today (workspace.rs), so what happens to an added skill when the library updates is an open question for Engineering 4. ' + _RULE,
     _w(_H['confirm'], _PAGE_CARD, _CONFIRM))

_add('approving', 'Settings › Crew › Proposed skill: adding it',
     'the review while the skill is written: the box stays as it was approved and is read-only, both buttons are inert, Approve reads Adding…, and a line with the working mark says which file is being written. The pending text stays full strength because it is what says what is happening. ' + _RULE,
     _w(_H['approving'], _review('approving')))

_add('approved', 'Settings › Crew › Lessons: the skill is added',
     'the Lessons page after Approve worked: a green line says “Added to skills workspace” and links to the skill (kc9-skill-proposal-skill-added), the Skill proposals section is empty again, and the three lessons it came from carry a green “Became a skill” chip and a link to the skill. '
     'Only the chip and the link are drawn: whether a lesson that became a skill stops going into briefs (it would repeat the skill), stays on, or is the person’s choice is an open question for Engineering 2, so no switch is drawn. ' + _RULE,
     _w(_H['approved'], _became(_list_page(_LIST_INNER, _section(None, '0'),
                                           status=_status_ok('<b>Added to skills workspace.</b> <u style="text-underline-offset:2px;color:var(--t1)">redirect-checks</u> is listed on the Skills page. The three lessons it came from stay here.')))))

_add('approve-failed', 'Settings › Crew › Proposed skill: could not add it',
     'the review when the write fails (the skills workspace is missing, read-only or refuses the file). One red banner says so in plain words, names the file, and says nothing was added; the text you edited stays in the box and the proposal stays open, and Try again sends the same text once more. '
     'The service’s own message, when it has one, is shown as it is (“permission denied” is an example). Other refusals that are not drawn: a skill with this name already exists, and the name line no longer matches the folder: both are open questions for Engineering 4. ' + _RULE,
     _w(_H['approve-failed'], _review('failed')))

_add('dismiss-confirm', 'Settings › Crew › Lessons: Dismiss asks first',
     'the dialog over the Lessons page when you press Dismiss. It says nothing was added and the lessons stay, and it offers one choice: “Don’t propose this pattern again” (ticked here). Dismiss is the plain button. '
     'Whether a dismissed proposal comes back when the pattern grows to 4 lessons, where a muted pattern is listed and how it is cleared, are open questions for Engineering 2: no list of muted patterns is drawn. ' + _RULE,
     _w(_H['dismiss-confirm'], _PAGE_CARD, _DISMISS))

_add('dismissed', 'Settings › Crew › Lessons: a proposal dismissed',
     'the Lessons page right after Dismiss with the box ticked: the card is gone, the section reads “No proposals”, and the app’s toast says “Proposal dismissed. Crew won’t propose this pattern again.” with Undo and a thin bar that empties over 10 seconds (7 s left here), '
     'the same toast as a deleted lesson (lessons-deleted-undo; components.html, Toasts and banners). Undo brings the proposal back and clears the “don’t propose again” choice. With the box not ticked the toast says “Proposal dismissed.” and the same Undo. After the 10 seconds the proposal is gone. ' + _RULE,
     _w(_H['dismissed'], _PAGE_NONE, _TOAST))

_add('stale', 'Settings › Crew › Lessons: a proposal whose lessons were deleted',
     'a proposal after one of its lessons was deleted: the card says “Based on 2 lessons now: needs 3” in an amber note, lists the 2 that remain, and Approve is off (drawn dimmed on purpose). Review and Dismiss still work, so the text can be read and the proposal cleared. '
     'The frame draws a proposal that stays until you dismiss it; whether Crew withdraws it by itself, or adds a third lesson and proposes again, is an open question for Engineering 2. ' + _RULE,
     _w(_H['stale'], _list_page(_LIST_INNER, _section(_CARD_S, '1'))))

_add('none', 'Settings › Crew › Lessons: no proposals yet',
     'the Lessons page with nothing proposed: the Skill proposals section stays, with one line saying when Crew proposes (3 or more lessons that share a pattern), that you read and approve it, and that nothing is added on its own. '
     'The section is always there so a person can learn that proposals exist before the first one; it carries no button. ' + _RULE,
     _w(_H['none'], _PAGE_NONE))

_add('skills-item', 'Skills: a proposed skill',
     'the Skills page (SkillsPage.tsx) with one proposed skill above the built-in ones, in its own “Proposed” group: a dashed-outline card with the name, the one line, a blue Proposed chip, where it came from and its scope, and one button, Review, which opens the same review page as on Lessons. '
     'There is no Approve here: approval happens where the text is read. The count in the header says 37 built in · 1 proposed; the sidebar’s Skills number does not count a proposal, because it is not a skill yet. '
     'The page today is read-only and every skill is “Built in”, so a proposed item, and the labels on a skill that was added, are new for Engineering 1 and Engineering 4. ' + _RULE,
     _skills_item())

_add('skill-added', 'Skills: the skill page after it was added',
     'the page of the added skill, reached from the green line on Lessons or the Skills list. The header says “Added from 3 lessons · This repository” where a built-in skill says “Built in”, with Open folder and Use in a new thread as on any skill page. '
     '“Use in a new thread” follows the app’s rule: the page offers it when the skill is enabled, and the app’s default selection enables every skill except the rea and social ones, so an added skill is in the default selection as soon as it is listed. '
     'The plan says nothing is enabled until Approve, and that holds, because Approve is what lists it; whether a person can add it but leave it off is an open question for Engineering 4. The left side shows what it does and the three lessons it came from; the right shows the file. ' + _RULE,
     _skill_added())

# ------------------------------------------------------------------ checks and insertion
_K9_IDS = [f[1] for f in _FR]
assert len(_K9_IDS) == len(set(_K9_IDS)) == 15, _K9_IDS
assert all(i.startswith('kc9-skill-proposal-') for i in _K9_IDS)
for _need in ('card', 'card-narrow', 'review', 'review-narrow', 'approving', 'approved', 'approve-failed', 'dismissed', 'stale', 'none'):
    assert 'kc9-skill-proposal-' + _need in _K9_IDS, _need


class _Bal9(_HP9):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.st, self.bad = [], 0

    def handle_starttag(self, t, a):
        if t in ('div', 'span'):
            self.st.append(t)

    def handle_endtag(self, t):
        if t in ('div', 'span'):
            if self.st and self.st[-1] == t:
                self.st.pop()
            else:
                self.bad += 1


for _g, _i, _t, _d, _s in _FR:
    _b = _Bal9()
    _b.feed(_s)
    assert not _b.st and not _b.bad, ('kc9: unbalanced', _i, _b.st[-3:], _b.bad)
    assert '—' not in _s + _d + _t, ('kc9: em dash', _i)
    assert '<name>' not in _d and '<engine>' not in _d, ('kc9: raw placeholder tag', _i)
    assert 'KC9' in _d and 'M29' in _d and 'Kiro Crew docs, reviewed for ideas, nothing copied' in _d and _d.startswith(_P0), _i
    assert _t.endswith('(Planned)'), _i

_have9 = {s[1] for s in SECTIONS}
_new9 = [f for f in _FR if f[1] not in _have9]
if _new9:
    assert len(_new9) == 15
    _last = max(k for k, s in enumerate(SECTIONS) if s[0] == _K9_GROUP)
    assert all(s[0] == _K9_GROUP for s in SECTIONS[_k9_idx('lessons-settings-row'):_last + 1]), 'kc9: group 32 is not contiguous'
    SECTIONS[_last + 1:_last + 1] = _new9
assert [s for s in SECTIONS if s[1] not in set(_K9_IDS)] == _K9_BEFORE, 'kc9: an existing section changed'
assert len({s[1] for s in SECTIONS}) == len(SECTIONS)
print('crew KC9 skill proposals: new %d (%s .. %s); %d screens' % (len(_new9), _K9_IDS[0], _K9_IDS[-1], len(SECTIONS)))
