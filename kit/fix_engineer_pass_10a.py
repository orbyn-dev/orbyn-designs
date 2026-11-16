#!/usr/bin/env python3
"""Engineer pass 10a (2026-11-17): by-eye pass over the 40 worst changed-not-re-viewed Engineer frames (rank-engineer-10). Compared with the real app (read only,
orbyn-dev/orbyn-engineering origin/main: web/src/features/settings/secrets/ProjectsOffDialog.tsx and PatternDialog.tsx).

A  Secrets frames: the page is taller since pass 9 added the banner, so the "Add pattern" button at the foot was cut in half by the window edge (found by the overflow scan,
   7 of the 40 frames). The window gets 70px more height. Same class in redact-settings and redact-pattern-add (not in the 40): fixed by script only.
B  redact-off-project: the dialog drew a Project dropdown; the code's confirm dialog has none (the project is already chosen in Manage) and it has the muted line
   "Not applied yet: agents are not protected today in any project. This takes effect when hiding reaches what agents read." The dropdown goes, the line comes in.
C  redact-pattern-broad: the note used the info icon and the result line read "of the sample text above"; the code uses the warning triangle and "Of a sample of ordinary text".
D  redact-pattern-add / -error / -broad: the code opens the Add a pattern dialog with a hint sentence ("Orbyn tests a new pattern on a sample of ordinary text. ..."); drawn now.

E  changes-huge: the header total (+4,812 -120) did not equal its rows (+4,790 -118 and +2 -1); now +4,792 -119.
F  changes-view-menu: Split was drawn enabled in a 380px panel; the code (ChangesHeader.tsx, WIDE = 640) disables it with the title "Needs about 640 px".
G  changes-find: the bar read "2 of 4" but only 2 of the 4 visible "next" were marked; all 4 are marked now, and the description's "2 of 5" is "2 of 4".
H  comment-select, comment-crew-menu: the unsent comment box said "Sent to the agent"; DiffPatch.tsx says "Sent with your next message" until it is sent.
I  comment-thread (and editor-comment, same markup, script only): the agent reply, Reply and Resolve are not in the code (DiffPatch.tsx draws only the You chip); the Reply/Resolve row gets the Planned pill.
K  dialog-switch-branch: the remote row read "Remote"; GitControl.tsx says "Remote only".
L  dialog-switch-branch: "2 ahead" is not in the code (no ahead count) and had no pill; it gets the Planned pill.

Idempotent: python3 kit/fix_engineer_pass_10a.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}

def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(item, sid, fn):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        src = src[:a] + new + src[b:]
        CHANGED.setdefault(item, set()).add(sid)


def rep(sec, old, new):
    """One exact replacement, asserted; already-new text is left alone."""
    if old in sec:
        if sec.count(old) != 1:
            sys.exit('expected 1 copy of %r, found %d' % (old[:60], sec.count(old)))
        return sec.replace(old, new)
    return sec



HEIGHTS = {'redact-settings': (1160, 1230), 'redact-off-project': (1160, 1230), 'redact-pattern-remove': (1160, 1230), 'redact-pattern-menu': (1160, 1230),
           'redact-manage-projects': (1160, 1230), 'redact-pattern-add': (1100, 1170), 'redact-pattern-error': (1100, 1170), 'redact-pattern-broad': (1145, 1215),
           'redact-builtin-off': (1145, 1215)}


def taller(old, new):
    return lambda sec: rep(sec, '<div class="app uni has-side" style="height:%dpx">' % old, '<div class="app uni has-side" style="height:%dpx">' % new)


for sid, (old, new) in HEIGHTS.items():
    edit('A add-pattern button clipped', sid, taller(old, new))

PROJECT_FIELD = ('<div class="pd-fld"><span>Project</span><span class="sel" style="min-width:100%;justify-content:space-between">orbyn-engine'
                 '<svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></span></div>')
NOT_APPLIED = '<p>Not applied yet: agents are not protected today in any project. This takes effect when hiding reaches what agents read.</p>'
ONLY = '<p>Only this project is affected. You can turn it back on at any time.</p>'


def off_project(sec):
    sec = rep(sec, PROJECT_FIELD, '')
    if NOT_APPLIED not in sec:
        sec = rep(sec, ONLY, ONLY + NOT_APPLIED)
    return sec


edit('B off-project dialog', 'redact-off-project', off_project)


def broad(sec):
    sec = rep(sec, '<div class="banner" style="margin:6px 0"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>',
              '<div class="banner" style="margin:6px 0"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>')
    return rep(sec, '<b>Hides 13 of 13 characters</b>of the sample text above', '<b>Hides 13 of 13 characters</b>Of a sample of ordinary text')


edit('C broad note', 'redact-pattern-broad', broad)

HINT = ('<p>Orbyn tests a new pattern on a sample of ordinary text. A pattern that would hide nearly all of it gets a note with the numbers; '
        'you can still add it.</p>')
H4 = '<h4>Add a pattern</h4>'


def hint(sec):
    if HINT in sec:
        return sec
    return rep(sec, H4, H4 + HINT)


for sid in ('redact-pattern-add', 'redact-pattern-error', 'redact-pattern-broad'):
    edit('D hint sentence', sid, hint)

edit('E huge header total', 'changes-huge', lambda sec: rep(sec, '<span class="num x2n">+4,812 <span class="r">\u2212120</span></span>', '<span class="num x2n">+4,792 <span class="r">\u2212119</span></span>'))

SPLIT = '<div class="mi" role="menuitem" tabindex="0"><span style="width:14px"></span>Split<span class="k"></span></div>'
SPLIT_OFF = '<div class="mi" role="menuitem" aria-disabled="true" title="Needs about 640 px" style="opacity:.45"><span style="width:14px"></span>Split<span class="k"></span></div>'
edit('F split disabled', 'changes-view-menu', lambda sec: rep(sec, SPLIT, SPLIT_OFF))

HL = '<span style="background:var(--sel);box-shadow:0 0 0 1px var(--t3);border-radius:2px">next</span>'


def find(sec):
    sec = rep(sec, 'const ' + HL + ' = req.query.next', 'const ' + HL + ' = req.query.' + HL)
    sec = rep(sec, 'return inside(' + HL + ') ? next : ', 'return inside(' + HL + ') ? ' + HL + ' : ')
    return rep(sec, '\u201c2 of 5\u201d', '\u201c2 of 4\u201d')


edit('G find marks', 'changes-find', find)

for sid in ('comment-select', 'comment-crew-menu'):
    edit('H unsent footer', sid, lambda sec: rep(sec, '<div class="row"><span class="t3" style="flex:1">Sent to the agent</span>',
                                                  '<div class="row"><span class="t3" style="flex:1">Sent with your next message</span>'))

RR = '<div class="row"><span class="ghost" style="height:24px">Reply</span><span class="ghost" style="height:24px">Resolve</span></div>'
RR_NEW = '<div class="row"><span class="ghost" style="height:24px">Reply</span><span class="ghost" style="height:24px">Resolve</span><span class="st planned"><i class="sd"></i>Planned</span></div>'
for sid in ('comment-thread', 'editor-comment'):
    edit('I thread planned', sid, lambda sec: rep(sec, RR, RR_NEW))

REMOTE = '<span class="t3" style="font-size:12px">Remote</span>'


def branch(sec):
    sec = rep(sec, REMOTE, '<span class="t3" style="font-size:12px">Remote only</span>')
    return rep(sec, '<span class="t3" style="font-size:12px">2 ahead</span>',
               '<span class="t3" style="font-size:12px;display:flex;gap:6px;align-items:center"><span class="st planned"><i class="sd"></i>Planned</span>2 ahead</span>')


edit('KL switch branch', 'dialog-switch-branch', branch)

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-32s %3d  %s' % (k, len(v), ' '.join(sorted(v))))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
