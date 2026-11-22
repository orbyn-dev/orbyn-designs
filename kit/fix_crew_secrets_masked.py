"""Crew page: the redaction frames after app #1263 (terminal blocks are masked; the Secrets page no longer says "Not applied yet") (audit/pass-119-secrets-masked.md).
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (origin/main 2ae48c360): web/src/features/settings/secrets/SecretsSection.tsx and ProjectsOffDialog.tsx.
What the code says (it decides): "What agents read" is on by default and switched off per project from Manage; the page draws no "Not applied yet". No Crew header badge, no
"Redaction off" label in a thread header and no Redaction-is-off notice in a start dialog exist in web/src (the words "Redaction off" appear only in the Manage list), so these four frames
stay Planned; only the sentence about what the Secrets switch does changes.

Executed by crew.py (exec in its namespace, last, after fix_crew_sweep_3.py), so it edits SECTIONS: the caption (field 'd') and the stage (field 's') of the four sections below. crew.py rebuilds the
page from its sources on every run, so this is idempotent by construction; every edit asserts how many places it changes, and the section ids (in order), every title, every group, every
field that is not edited and the section count are asserted unchanged.
Run alone: python3 kit/fix_crew_secrets_masked.py
"""
import os as _sm_os

if 'SECTIONS' not in globals():
    import runpy as _sm_runpy
    _sm_runpy.run_path(_sm_os.path.join(_sm_os.path.dirname(_sm_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

_SM_IDS_CAP = ['crew-header-redaction-off', 'crew-header-redaction-off-tabs', 'crew-header-redaction-off-board', 'crew-start-redaction-off']
_SM_CAP_OLD = 'Planned: the app draws no such badge or notice yet; in Settings › Secrets the switch is saved and hiding what agents read is “Not applied yet”.'
_SM_CAP_NEW = ('Planned: the app draws no such badge or notice yet. In Settings › Secrets, “What agents read” is on by default and a project is switched off from Manage; the page '
               'draws no “Not applied yet” (web/src/features/settings/secrets/SecretsSection.tsx, ProjectsOffDialog.tsx on app origin/main 2ae48c360, #1263).')
_SM_TITLE_OLD = 'title="Planned: the app does not draw this yet. The Secrets switch is saved, but hiding what agents read is not applied yet."'
_SM_TITLE_NEW = 'title="Planned: the app does not draw this yet. Redaction is switched off per project in Settings › Secrets."'
_SM_LINE_OLD = '<span>The Redaction off badge is Planned: the app draws none yet, and the Secrets switch is saved but hides nothing yet.</span>'
_SM_LINE_NEW = '<span>The Redaction off badge is Planned: the app draws none yet. Redaction is switched off per project in Settings › Secrets.</span>'

# (section id, 'd' caption or 's' stage, old, new, how many places)
_SM_EDITS = []
for _sid in _SM_IDS_CAP:
    _SM_EDITS.append((_sid, 'd', _SM_CAP_OLD, _SM_CAP_NEW, 1))
    _SM_EDITS.append((_sid, 's', _SM_TITLE_OLD, _SM_TITLE_NEW, 1))
    if _sid != 'crew-start-redaction-off':
        _SM_EDITS.append((_sid, 's', _SM_LINE_OLD, _SM_LINE_NEW, 1))

_SM_BEFORE = list(SECTIONS)
_SM_IDS = [r[1] for r in SECTIONS]
_SM_POS = {i: n for n, i in enumerate(_SM_IDS)}
_SM_FIELD = {'d': 3, 's': 4}
_SM_DONE = {}
for _sid, _fld, _old, _new, _count in _SM_EDITS:
    assert _sid in _SM_POS, ('no section', _sid)
    _row = list(SECTIONS[_SM_POS[_sid]])
    _k = _SM_FIELD[_fld]
    assert _row[_k].count(_old) == _count, ('secrets masked', _sid, _fld, _row[_k].count(_old), _old[:90])
    _row[_k] = _row[_k].replace(_old, _new)
    if _fld == 's':
        assert _row[_k].count('<div') == _row[_k].count('</div>'), _sid
    SECTIONS[_SM_POS[_sid]] = tuple(_row)
    _SM_DONE[(_sid, _fld)] = _SM_DONE.get((_sid, _fld), 0) + _count

assert [r[1] for r in SECTIONS] == _SM_IDS and len(SECTIONS) == len(_SM_BEFORE)
_SM_EDITED = {(e[0], e[1]) for e in _SM_EDITS}
for _a, _b in zip(_SM_BEFORE, SECTIONS):
    assert _a[0] == _b[0] and _a[1] == _b[1] and _a[2] == _b[2], ('group, id or title changed', _a[1])
    for _fld, _k in _SM_FIELD.items():
        if (_a[1], _fld) in _SM_EDITED:
            assert _a[_k] != _b[_k], ('field did not change', _a[1], _fld)
        else:
            assert _a[_k] == _b[_k], ('a field changed outside the edits', _a[1], _fld)
for _r in SECTIONS:
    for _k in (3, 4):
        assert 'is “Not applied yet”' not in _r[_k] and 'hides nothing yet' not in _r[_k] and 'not applied yet.' not in _r[_k], ('stale text left', _r[1])
print('crew secrets masked: changed %d fields in %d sections' % (len(_SM_DONE), len(_SM_IDS_CAP)))
