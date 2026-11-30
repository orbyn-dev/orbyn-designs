#!/usr/bin/env python3
"""Engineer, pass 232: one Start a crew dialog in three page-1 sections.

Page 1 (artifacts/engineer-designs.html) is patched in place. The file is 16.4 MB
and must not grow: the three new dialogs and captions together are smaller than
what they replace, and the write asserts the new byte length is not larger.

Edits, each inside its own <section>:
  block-ask-crew       the scrim dialog replaced by the shared Start a crew dialog,
                       with the terminal evidence chip; caption replaced
  block-start-crew     the same dialog and evidence chip; the block-foot button
                       "Ask Crew to fix" becomes "Start a crew with this brief";
                       caption replaced
  profile-picker-crew  the same dialog without a terminal evidence chip; caption
                       replaced

The pin "Pass 232 (app origin/main 4b3bdb8cb)" is the trailing sentence of each
of the three new captions: exactly one per section, three in the file after the
first run. A second run prints "already applied" and writes nothing.

--dry-run exercises every assertion and prints the counts without writing.
"""
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')

PIN = 'Pass 232 (app origin/main 4b3bdb8cb)'
SECTIONS = ('block-ask-crew', 'block-start-crew', 'profile-picker-crew')
SCRIM = '<div class="scrim">'
TAIL = '</main></div></div></div></section>'
EXPECTED_SECTIONS = 1733

GOAL_BLOCK = 'Fix npm test, which exited 1'
BRIEF_BLOCK = ('npm test exited with code 1 in orbyn-engineering. Find the cause, '
               'fix it, and show that the command passes.')
GOAL_PROFILE = 'Fix the failing browser login test and prove the fix with checks.'
BRIEF_PROFILE = ('The login test in e2e/login.spec.ts expects /settings after sign-in '
                 'but gets /home. Find the cause, fix it, and show that the test passes.')

EVIDENCE = ('<div class="pd-fld"><span class="pd-chip"><svg class="ic xs" aria-hidden="true">'
            '<use href="#i-term"/></svg><b>Terminal output · npm test · exit 1 · 6 lines</b>'
            '<span class="pd-x"><svg class="ic xs" aria-hidden="true"><use href="#i-x"/></svg></span></span><small>Secrets are hidden before this is sent.'
            '</small></div>')

DIALOG = (
    '<div class="scrim"><div class="dlg" role="dialog" aria-label="Start a crew" '
    'style="width:520px"><h4>Start a crew</h4>'
    '<div class="pd-fld"><span>Goal</span><div class="tin" style="height:auto;'
    'min-height:32px;white-space:normal;align-items:flex-start;padding:8px 10px;'
    'width:100%">{goal}</div></div>'
    '<div class="pd-fld"><span>Brief</span><div class="tin" style="height:auto;'
    'min-height:96px;white-space:normal;align-items:flex-start;padding:8px 10px;'
    'width:100%">{brief}</div></div>'
    '{evidence}'
    '<div class="pd-fld"><span>Profile</span><span class="sel" style="min-width:100%;'
    'justify-content:space-between">No profile<svg class="ic sm" aria-hidden="true">'
    '<use href="#i-down"/></svg></span></div>'
    '<div class="ac-note"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
    '<div><span class="pf-chip2">Preview</span> Workers run as you, with your machine’s '
    'permissions.</div></div>'
    '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Start crew</span>'
    '</div></div></div>'
)


def dialog(goal, brief, evidence):
    out = DIALOG.format(goal=goal, brief=brief, evidence=evidence)
    assert out.count(SCRIM) == 1
    assert out.count('<div class="dlg"') == 1
    assert out.count('role="dialog"') == 1
    assert out.count('aria-label="Start a crew"') == 1
    assert out.count('<h4>Start a crew</h4>') == 1
    assert out.count('<span>Goal</span>') == 1
    assert out.count('<span>Brief</span>') == 1
    assert out.count('No profile') == 1
    assert out.count('>Start crew</span>') == 1
    assert out.count('>Cancel</span>') == 1
    assert out.count('Budget') == 0 and out.count('Autopilot') == 0
    assert out.count('#i-users') == 0
    assert out.startswith(SCRIM) and out.endswith('</div></div>')
    if evidence:
        assert out.count(evidence) == 1
    return out


DIALOGS = {
    'block-ask-crew': dialog(GOAL_BLOCK, BRIEF_BLOCK, EVIDENCE),
    'block-start-crew': dialog(GOAL_BLOCK, BRIEF_BLOCK, EVIDENCE),
    'profile-picker-crew': dialog(GOAL_PROFILE, BRIEF_PROFILE, ''),
}
assert DIALOGS['block-ask-crew'] == DIALOGS['block-start-crew']
assert DIALOGS['profile-picker-crew'].count(EVIDENCE) == 0
assert DIALOGS['block-ask-crew'].count(EVIDENCE) == 1
NEW_DIALOGS = tuple(dict.fromkeys(DIALOGS[sid] for sid in SECTIONS))

CAPTION_ASK = (
    'Planned until pull request #2011 merges, then Beta. '
    'The button is built in that pull request: on a finished block with a non-zero exit, '
    'a text button in the block foot beside Send to agent opens the Start a crew dialog '
    'filled in from the block (block-start-crew). '
    'It reads “Ask Crew to fix” when the project already has a crew, and '
    '“Start a crew with this brief” when it has none; while the crews read is loading or '
    'has failed it reads “Ask Crew to fix”. Either way it starts a new crew: the service '
    'never adds a task to an existing one. It is absent when Crew Preview is off, while '
    'the command runs, for exit 0 and for a full-screen program. The “Exit code 1” at the '
    'right of the foot is not drawn by the app. Judged from the code; not seen rendered.'
)
CAPTION_START = (
    'Planned until pull request #2011 merges, then Beta. '
    'The same dialog as block-ask-crew, reached from the button that reads '
    '“Start a crew with this brief” (the project has no crew). '
    'Goal is one line of at most 200 characters and Brief is at most 8,000: both are '
    'filled in from the block and the person edits them. The brief never carries the '
    'output: the output is the evidence chip, which the person can remove, and the '
    'service reads, redacts and cuts it itself. Profile starts on No profile. Nothing '
    'starts until Start crew is pressed; a second start in the same project within 5 '
    'seconds is refused and the button waits. The result is a toast, “Crew started.”, '
    'with Open on the board. Errors stay in the dialog above the buttons and keep what '
    'was typed; a profile that raises permissions shows the inline note “This profile '
    'allows more than your current settings. Pick another profile or No profile to '
    'start.” with no extra button; a budget or disk refusal shows the service’s own '
    'sentence. The dialog has no Budget or Autopilot row: the route takes only the goal, '
    'the brief, the evidence and the profile. The line “Workers run as you, with your '
    'machine’s permissions.” sits next to the Preview label.'
)
CAPTION_PROFILE = (
    'Planned. The Start a crew dialog without a terminal block, as the Crew page and the '
    'composer would open it: Goal, Brief, Profile (starts on No profile) and the Preview '
    'line, with Cancel and Start crew. It is the same dialog the terminal block opens '
    '(block-start-crew) with no evidence chip. It has no Budget or Autopilot row: the '
    'route that starts a crew from a brief takes only the goal, the brief, the evidence '
    'and the profile. A task on the Taskboard can still be given another profile '
    '(Reassign engine). Crew Designs’ budget dialog (crew-budget-start) is separate.'
)
CAPTIONS = {
    'block-ask-crew': CAPTION_ASK + ' ' + PIN + '.',
    'block-start-crew': CAPTION_START + ' ' + PIN + '.',
    'profile-picker-crew': CAPTION_PROFILE + ' ' + PIN + '.',
}
for _sid, _cap in CAPTIONS.items():
    assert _cap.endswith(' ' + PIN + '.'), _sid
    assert _cap.count(PIN) == 1, _sid
    assert '<' not in _cap and '>' not in _cap, _sid
    assert _cap.count('“') == _cap.count('”'), _sid
assert CAPTIONS['block-start-crew'].count('service’s') == 1
assert CAPTIONS['profile-picker-crew'].count('Crew Designs’') == 1

FOOT_OLD_RE = re.compile(
    r'<span class="ghost sm">'
    r'(?:<svg class="ic sm" aria-hidden="true"><use href="#i-users"/></svg>)?'
    r'Ask Crew to fix</span>')
FOOT_NEW = '<span class="ghost sm">Start a crew with this brief</span>'


def read_section(text, sid):
    marker = '<section id="%s">' % sid
    assert text.count(marker) == 1, (sid, 'marker count', text.count(marker))
    start = text.index(marker)
    end = text.index('</section>', start) + len('</section>')
    sec = text[start:end]
    assert sec.startswith(marker) and sec.endswith('</section>'), sid
    assert sec.count('<section') == 1 and sec.count('</section>') == 1, sid
    return sec


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, sid
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end) + len('</p>')
    cap = sec[h2_end + len('<p>'):p_end - len('</p>')]
    assert cap, sid
    assert '<' not in cap and '>' not in cap, (sid, 'caption has markup')
    return cap


def replace_caption(sec, old_cap, new_cap, sid):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    return sec.replace(old, '<p>%s</p>' % new_cap, 1)


def change_foot(sec, sid):
    found = list(FOOT_OLD_RE.finditer(sec))
    n = len(found)
    assert 1 <= n <= 2, (sid, 'block-foot Ask Crew to fix count', n)
    for m in found:
        at = sec.rfind('<div class="pd-bf">', 0, m.start())
        assert at != -1, (sid, 'Ask Crew to fix is not after a block foot')
        assert '</div>' not in sec[at:m.start()], (sid, 'Ask Crew to fix is outside the block foot')
    out = FOOT_OLD_RE.sub(FOOT_NEW, sec)
    assert out.count(FOOT_NEW) == n, (sid, FOOT_NEW, out.count(FOOT_NEW))
    assert len(FOOT_OLD_RE.findall(out)) == 0, sid
    return out, n


def section_ids(text):
    return re.findall(r'<section id="([^"]+)">', text)


with open(PAGE, encoding='utf-8', newline='') as f:
    before = f.read()
before_bytes = before.encode('utf-8')
with open(PAGE, 'rb') as f:
    assert f.read() == before_bytes, 'utf-8 round trip is not byte-identical'
before_len = len(before_bytes)
before_sha = hashlib.sha256(before_bytes).hexdigest()

assert before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not before.startswith('<!doctype html>'), 'page 1 must not carry a doctype'
assert before.count('<section id=') == EXPECTED_SECTIONS, before.count('<section id=')
assert before.count('</section>') == EXPECTED_SECTIONS, before.count('</section>')
BEFORE_IDS = section_ids(before)
assert len(BEFORE_IDS) == EXPECTED_SECTIONS, len(BEFORE_IDS)
assert len(set(BEFORE_IDS)) == EXPECTED_SECTIONS, 'section ids are not unique'

if PIN in before:
    assert before.count(PIN) == 3, ('pin count', before.count(PIN))
    old_secs = {sid: read_section(before, sid) for sid in SECTIONS}
    for sid in SECTIONS:
        sec = old_secs[sid]
        cap = caption_of(sec, sid)
        assert cap.count(PIN) == 1, (sid, 'pin count in caption', cap.count(PIN))
        assert cap.endswith(' ' + PIN + '.'), sid
        assert sec.count(PIN) == 1, (sid, 'pin count in section', sec.count(PIN))
        assert sec.count(DIALOGS[sid]) == 1, (sid, 'new dialog count', sec.count(DIALOGS[sid]))
        assert sec.count(SCRIM) == 1, (sid, 'scrim count', sec.count(SCRIM))
        assert sec.count(TAIL) == 1 and sec.endswith(TAIL), sid
    assert len(FOOT_OLD_RE.findall(old_secs['block-ask-crew'])) == 1
    assert len(FOOT_OLD_RE.findall(old_secs['block-start-crew'])) == 0
    assert old_secs['block-start-crew'].count(FOOT_NEW) == 1
    assert before.count(EVIDENCE) == 2, ('evidence chip count', before.count(EVIDENCE))
    with open(PAGE, 'rb') as f:
        assert f.read() == before_bytes, 'page 1 changed'
    print('already applied')
    print('sections edited (3): %s' % ', '.join(SECTIONS))
    print('pin count: 3 (one in each edited caption)')
    print('new dialog count: 3 (one in each edited section)')
    print('evidence chip count: 2')
    print('bytes before: %d' % before_len)
    print('bytes after: %d (unchanged)' % before_len)
    sys.exit(0)

assert before.count(PIN) == 0, ('pin without applying', before.count(PIN))
assert before.count(EVIDENCE) == 0, ('evidence chip already present', before.count(EVIDENCE))

old = {sid: read_section(before, sid) for sid in SECTIONS}
new = {}
foot_changed = None

for sid in SECTIONS:
    sec = old[sid]
    h2_end = sec.index('</h2>') + len('</h2>')
    h2 = sec[:h2_end]
    old_cap = caption_of(sec, sid)
    assert old_cap.count(PIN) == 0, sid
    sec = replace_caption(sec, old_cap, CAPTIONS[sid], sid)
    assert sec.startswith(h2), (sid, 'h2 changed')
    assert sec.count(PIN) == 1, (sid, 'pin count after caption', sec.count(PIN))

    if sid == 'block-start-crew':
        sec, foot_changed = change_foot(sec, sid)
    elif sid == 'block-ask-crew':
        assert len(FOOT_OLD_RE.findall(sec)) == 1, (sid, 'block foot changed')
    else:
        assert len(FOOT_OLD_RE.findall(sec)) == 0, (sid, 'profile dialog has no block foot')

    assert sec.count(SCRIM) == 1, (sid, 'scrim count', sec.count(SCRIM))
    assert sec.count(TAIL) == 1, (sid, 'tail count', sec.count(TAIL))
    assert sec.endswith(TAIL), sid
    scrim_at = sec.index(SCRIM)
    tail_at = sec.index(TAIL)
    old_dialog = sec[scrim_at:tail_at]
    assert old_dialog.startswith(SCRIM), sid
    assert old_dialog.count('<div class="dlg"') == 1, (sid, 'old dialog count')
    assert old_dialog.count('role="dialog"') == 1, (sid, 'old role count')
    assert old_dialog.count(SCRIM) == 1, (sid, 'old scrim count')
    assert old_dialog.endswith('</div></div>'), (sid, 'old dialog ending')
    assert DIALOGS[sid] not in sec, (sid, 'new dialog already present')

    sec = sec[:scrim_at] + DIALOGS[sid] + sec[tail_at:]
    assert sec.count(SCRIM) == 1 and sec.count(TAIL) == 1, sid
    assert sec.count(DIALOGS[sid]) == 1, (sid, 'new dialog count', sec.count(DIALOGS[sid]))
    assert sec.count(PIN) == 1, (sid, 'pin count after dialog', sec.count(PIN))
    assert sec.endswith(TAIL), sid
    new[sid] = sec

after = before
for sid in SECTIONS:
    assert after.count(old[sid]) == 1, (sid, 'old section count', after.count(old[sid]))
    after = after.replace(old[sid], new[sid], 1)

assert after != before
assert after.count(PIN) == 3, ('pin count', after.count(PIN))
assert after.count(EVIDENCE) == 2, ('evidence chip count', after.count(EVIDENCE))
assert after.count(FOOT_NEW) == 1, ('new block-foot count', after.count(FOOT_NEW))
assert len(FOOT_OLD_RE.findall(new['block-ask-crew'])) == 1, 'the block-ask-crew foot must stay Ask Crew to fix'
assert len(FOOT_OLD_RE.findall(new['block-start-crew'])) == 0, 'the block-start-crew foot must be changed'
assert section_ids(after) == BEFORE_IDS, 'section ids or order changed'
assert after.count('<section id=') == EXPECTED_SECTIONS
assert after.count('</section>') == EXPECTED_SECTIONS

for sid in SECTIONS:
    assert new[sid].count(DIALOGS[sid]) == 1, sid
    assert new[sid].count(PIN) == 1, sid
    assert new[sid].count(TAIL) == 1 and new[sid].endswith(TAIL), sid
    assert new[sid].count(SCRIM) == 1, sid
assert new['block-ask-crew'].count(EVIDENCE) == 1
assert new['block-start-crew'].count(EVIDENCE) == 1
assert new['profile-picker-crew'].count(EVIDENCE) == 0
assert new['block-ask-crew'].count(FOOT_NEW) == 0
assert new['block-start-crew'].count(FOOT_NEW) == 1

# Reversing only the three section edits gives the input back byte for byte, so
# nothing outside the three sections moved.
stripped = after
for sid in SECTIONS:
    assert stripped.count(new[sid]) == 1, sid
    stripped = stripped.replace(new[sid], old[sid], 1)
assert stripped == before, 'page 1 changed outside the three sections'

after_bytes = after.encode('utf-8')
after_len = len(after_bytes)
assert after_len <= before_len, ('page 1 grew', before_len, after_len)
assert after_len < before_len, ('the net change must be a shrink', before_len, after_len)
after_sha = hashlib.sha256(after_bytes).hexdigest()

if '--dry-run' in sys.argv:
    print('dry run: page 1 not written')
else:
    with open(PAGE, 'w', encoding='utf-8', newline='') as f:
        f.write(after)
    assert os.path.getsize(PAGE) == after_len, (os.path.getsize(PAGE), after_len)
    with open(PAGE, 'rb') as f:
        assert f.read() == after_bytes, 'page 1 did not write back byte for byte'
    with open(PAGE, encoding='utf-8', newline='') as f:
        assert f.read() == after, 'page 1 did not read back as written'
    print('page 1 updated: %s' % PAGE)

print('sections edited (3): %s' % ', '.join(SECTIONS))
print('block-ask-crew: caption 1, dialog 1, evidence chip 1, block foot unchanged')
print('block-start-crew: caption 1, dialog 1, evidence chip 1, block foot Ask Crew to fix %d -> 0'
      % foot_changed)
print('block-start-crew: block foot Start a crew with this brief %d' % after.count(FOOT_NEW))
print('profile-picker-crew: caption 1, dialog 1, evidence chip 0')
print('pin count: %d -> %d (one in each edited caption)' % (before.count(PIN), after.count(PIN)))
print('new dialog count: %d -> %d (one in each edited section)'
      % (sum(before.count(d) for d in NEW_DIALOGS),
         sum(after.count(d) for d in NEW_DIALOGS)))
print('scrim count in edited sections: %d -> %d (one in each)'
      % (sum(old[sid].count(SCRIM) for sid in SECTIONS),
         sum(new[sid].count(SCRIM) for sid in SECTIONS)))
print('tail count in edited sections: %d -> %d (one in each)'
      % (sum(old[sid].count(TAIL) for sid in SECTIONS),
         sum(new[sid].count(TAIL) for sid in SECTIONS)))
print('evidence chip count: %d -> %d' % (before.count(EVIDENCE), after.count(EVIDENCE)))
print('bytes before: %d' % before_len)
print('bytes after: %d' % after_len)
print('bytes delta: %+d' % (after_len - before_len))
print('sha256 before: %s' % before_sha)
print('sha256 after: %s' % after_sha)
