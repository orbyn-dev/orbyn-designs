"""Crew pass 146: (1) the "Added from lessons" group drawn as a real group on the Skills page (KC9, parity M29; lessons KC5, M25); (2) the Lessons list samples, so each sample lesson comes from one source.
App read only through `git show origin/main:<path>` on repo/orbyn-engineering (web/src/features/skills/SkillsPage.tsx and skills.css, docs/crew.md rows KC5 and KC9); HEAD never moved.

Executed by crew.py (exec in its namespace, LAST). Alone: python3 kit/fix_crew_pass_146.py

Task 1 (adds 3 frames at the end of group "32. Lessons", changes the caption of kc9-skill-proposal-skills-item):
  kc9-skills-added-group          the Skills page, wide: header, filters, group "Added from lessons" (2 local skills), then Built in
  kc9-skills-added-group-narrow   the same in a 640 px window (2 columns, as skills.css below 800 px)
  kc9-skills-added-group-empty    nothing added yet: the group is absent and one line says where such skills will appear
  The empty state at 640 px is the same markup (the line wraps), so no narrow empty frame is drawn.
Task 2 (changes 10 pictures, adds and removes none): each sample lesson in the Lessons list frames comes from one source and the row says so.

Every replacement asserts its number of occurrences per section; sections not named are asserted equal before and after; ids and order of existing sections are asserted stable.
Idempotent: a second exec finds its marker and does nothing.
"""
import os as _os
import re as _re146
from html.parser import HTMLParser as _HP146

if 'SECTIONS' not in globals():
    import runpy as _runpy
    _runpy.run_path(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'crew.py'), run_name='__main__')
    raise SystemExit(0)

if any(_s[1] == 'kc9-skills-added-group' for _s in SECTIONS):
    print('crew pass 146: already applied, nothing to do')
else:
    _P6_BEFORE = list(SECTIONS)
    _P6_TOUCHED = set()
    _P6_DIR = _os.path.dirname(_os.path.abspath(__file__)) if '__file__' in globals() else HERE

    def _p6_k(i):
        for _k, _s in enumerate(SECTIONS):
            if _s[1] == i:
                return _k
        raise AssertionError(('pass146: no section', i))

    def _p6_sub(i, field, old, new, count=1):
        k = _p6_k(i)
        s = list(SECTIONS[k])
        assert s[field].count(old) == count, ('pass146', i, field, s[field].count(old), count, old[:110])
        s[field] = s[field].replace(old, new)
        SECTIONS[k] = tuple(s)
        _P6_TOUCHED.add(i)

    _U6 = '<u style="text-underline-offset:2px;color:var(--t1)">%s</u>'

    # ================================================================ Task 2: the Lessons list samples
    _TBL = ['lessons-list', 'lessons-use-off', 'lessons-deleted-undo', 'lessons-deleted']   # table rows
    _NAR = 'lessons-list-narrow'                                                              # one card per lesson
    _WORD = 'Checks like a unit test failed on auth-paths before: a redirect followed a target outside the app.'
    _WORD_NEW = 'Checks like a unit test failed on web/nav before: a redirect followed a target outside the app.'
    _FP = 'web/nav/redirect.test.ts › keeps next inside the app'
    _LAST = 'last Sat 7 Nov, 16:40'
    _LAST_NEW = 'last Sat 7 Nov, 16:05'

    # 1. row 1, repeated failure: the text names a non-sensitive path class, the source line shows the fingerprint
    for _i in _TBL + [_NAR, 'lessons-card', 'lessons-left-out']:
        _p6_sub(_i, 4, _WORD, _WORD_NEW)
    for _i in _TBL:
        _p6_sub(_i, 4, (_U6 % 'Task 5b2d8a3 and 1 more') + '<br>Use next in the auth redirect</small>',
                (_U6 % 'Task 5b2d8a3 and 1 more') + '<br>' + _FP + ' · failed on 2 tasks</small>')
    _p6_sub(_NAR, 4, (_U6 % 'Task 5b2d8a3 and 1 more') + ' · Use next in the auth redirect</small>',
            (_U6 % 'Task 5b2d8a3 and 1 more') + ' · ' + _FP + ' · failed on 2 tasks</small>')

    # 2. row 2, confirmed escape: the source line shows the escape (its merge, as the escape log names it) and the path class
    for _i in _TBL:
        _p6_sub(_i, 4, (_U6 % 'Rename the legacy returnTo helper') + '<br>Escape log · confirmed by you</small>',
                (_U6 % 'Rename the legacy returnTo helper') + '<br>Escape 9be4410 · web/nav · confirmed by you</small>')
    _p6_sub(_NAR, 4, (_U6 % 'Rename the legacy returnTo helper') + ' · Escape log · confirmed by you</small>',
            (_U6 % 'Rename the legacy returnTo helper') + ' · Escape 9be4410 · web/nav · confirmed by you</small>')
    _p6_sub('lessons-from-escape', 4, (_U6 % 'Rename the legacy returnTo helper') + ' · Escape log · confirmed by you</b>',
            (_U6 % 'Rename the legacy returnTo helper') + ' · Escape 9be4410 · confirmed by you</b>')

    # 3. row 3, revert: said as a revert by you
    for _i in _TBL:
        _p6_sub(_i, 4, '<br>Switch the date helper to Intl.DateTimeFormat</small>', '<br>Switch the date helper to Intl.DateTimeFormat · your revert</small>')
    _p6_sub(_NAR, 4, ' · Switch the date helper to Intl.DateTimeFormat</small>', ' · Switch the date helper to Intl.DateTimeFormat · your revert</small>')

    # 4. the two All repositories rows: only a person promotes a lesson, so the row says it
    for _i in _TBL:
        _p6_sub(_i, 4, '<br>Your answer · Add a keyboard shortcut to the web client</small>', '<br>Your answer · Add a keyboard shortcut to the web client · promoted by you</small>')
        _p6_sub(_i, 4, '<br>Your override · Clean up build output</small>', '<br>Your override · Clean up build output · promoted by you</small>')
    _p6_sub(_NAR, 4, ' · Your answer · Add a keyboard shortcut to the web client</small>', ' · Your answer · Add a keyboard shortcut to the web client · promoted by you</small>')
    _p6_sub(_NAR, 4, ' · Your override · Clean up build output</small>', ' · Your override · Clean up build output · promoted by you</small>')

    # 5. last used: the last brief that carried a lesson was at 16:05, before the two corrections learned at 16:12 and 16:30 (still "Not used yet")
    for _i, _n in (('lessons-list', 4), ('lessons-use-off', 4), ('lessons-deleted-undo', 4), ('lessons-deleted', 4), (_NAR, 4), ('lessons-card', 1), ('lessons-from-escape', 1),
                   ('lessons-from-revert', 1), ('lessons-left-out', 1)):
        _p6_sub(_i, 4, _LAST, _LAST_NEW, _n)
        assert _LAST not in SECTIONS[_p6_k(_i)][3]

    # 6. the hidden list: the same rule
    _p6_sub('lessons-hidden', 4, 'Checks like a unit test failed on build-cache before: a stale cache entry hid a changed file.',
            'Checks like a unit test failed on web/build before: a stale cache entry hid a changed file.')
    _p6_sub('lessons-hidden', 4, (_U6 % 'Task 3a7e1b9 and 1 more') + '<br>Use next in the build cache</small>',
            (_U6 % 'Task 3a7e1b9 and 1 more') + '<br>web/build/cache.test.ts › rebuilds a changed file · failed on 2 tasks</small>')
    _p6_sub('lessons-hidden', 4, (_U6 % 'Rename the saved-values key') + '<br>Escape log · confirmed by you</small>',
            (_U6 % 'Rename the saved-values key') + '<br>Escape 4d7a2e6 · web/settings · confirmed by you</small>')
    _p6_sub('lessons-hidden', 4, 'Keep migration files out of a refactor task.', 'Keep formatting changes out of a refactor task.')
    _p6_sub('lessons-hidden', 4, '<br>Your answer · Add a keyboard shortcut to the web client</small>', '<br>Your answer · Add a keyboard shortcut to the web client · promoted by you</small>')

    # the source lines wrap onto more lines, so the frames that hold the table grow (the app clips its content at its height)
    for _i, _h0, _h1 in (('lessons-list', 1600, 1690), ('lessons-use-off', 1600, 1690), ('lessons-deleted-undo', 1520, 1610), ('lessons-deleted', 1520, 1610), ('lessons-hidden', 1320, 1360)):
        _p6_sub(_i, 4, 'style="height:%dpx"' % _h0, 'style="height:%dpx"' % _h1)

    # captions
    _CAP6 = (' Pass 146: each sample row now comes from one source and says so. A repeated failure shows its fingerprint (the failing check and what failed) and how many tasks it failed on; '
             'a confirmed escape shows the escape and its path class; a revert or a correction shows who did it and on which task; a lesson in All repositories says you promoted it. '
             'Sample paths are non-sensitive (web/nav/redirect.ts style). The group counts equal the rows drawn. The last brief that carried a lesson was at 16:05, before the two corrections that read “Not used yet”.')
    for _i in _TBL + [_NAR]:
        _p6_sub(_i, 3, ' Sample data:', _CAP6 + ' Sample data:')
    _p6_sub('lessons-hidden', 3, ' Sample data:', ' Pass 146: the three hidden rows follow the same rule (fingerprint, escape and path class, your correction), with sample paths that are non-sensitive; the counts equal the rows drawn (3 and 1, the filter says 4). Sample data:')
    _p6_sub('lessons-card', 3, ' Sample data:', ' Pass 146: the sample path class is web/nav; the last brief carrying it was at 16:05. Sample data:')
    _p6_sub('lessons-left-out', 3, ' Sample data:', ' Pass 146: the sample path class is web/nav; the last brief carrying the lesson was at 16:05. Sample data:')
    _p6_sub('lessons-from-escape', 3, ' Sample data:', ' Pass 146: the source line also names the escape by its merge (9be4410), as the escape log does; the last brief carrying the lesson was at 16:05. Sample data:')
    _p6_sub('lessons-from-revert', 3, ' Sample data:', ' Pass 146: the last brief carrying the lesson was at 16:05. Sample data:')

    # ================================================================ Task 1: the group on the Skills page
    _SHELL6 = open(_os.path.join(_P6_DIR, 'crew_kc9_skills_shell.html'), encoding='utf-8').read()
    assert _SHELL6.startswith('<div class="stage"><div class="app  uni has-side">') and _SHELL6.count('<main') == 0
    _N6 = SECTIONS[_p6_k('lessons-list-narrow')][4]
    _NPRE6 = _N6[:_N6.index('<main class="emain"')]                       # stage, app (640 px, sidebar collapsed), title bar, and the opening of ebody
    assert _NPRE6.startswith('<div class="stage"><div class="app uni has-side collapsed" style="width:640px;height:') and _NPRE6.endswith('<div class="ebody" style="grid-template-columns:minmax(0,1fr)">')
    _IC6 = '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>'
    _DESC6 = 'Check where a redirect or returnTo link goes before changing code that follows it.'
    _DESC6B = 'Check how a date is formatted before changing the helper that builds digest dates.'
    _SENT6 = "Available to engines through Orbyn's skills tools. Applies to all your projects."
    _FILTERS6 = ('<div class="filters" style="flex-wrap:wrap;row-gap:6px"><span class="pill on">All</span><span class="pill">Workflow and planning</span><span class="pill">Engineering practice</span>'
                 '<span class="pill">Product design</span><span class="pill" style="margin-left:auto">' + _IC6 % 'search' + 'Search skills</span></div>')
    _NOTE6 = '<span style="color:var(--t3);font-size:12px;line-height:1.5">%s</span>'
    _H5 = '<h5 class="t10h5" style="margin-top:%s">%s<span class="t10r" style="text-decoration:none">%s</span></h5>'

    def _skc6(name, desc, foot):
        return '<div class="skc"><b>%s</b><span class="skd">%s</span><div style="margin-top:auto;display:flex;gap:6px;align-items:center;flex-wrap:wrap">%s</div></div>' % (name, desc, foot)

    _BUILT6 = '<span class="st neutral">Built in</span><span class="t3" style="font-size:11.5px">%s</span>'

    def _local6(name, desc, repo):
        return _skc6(name, desc, '<div style="display:flex;flex-direction:column;align-items:flex-start;gap:6px"><span class="st neutral">Personal</span><span class="t3" style="font-size:11.5px" role="link" aria-label="Open the 3 lessons in %s">From 3 lessons in <u style="text-underline-offset:2px;color:var(--t1)">%s</u></span></div>' % (repo, repo))

    _BUILT_CARDS = (_skc6('orbyn-workflow', 'Route engineering work through investigation, design, implementation and verification, including open-source contribution intake and bounded PR feedback/CI iteration.', _BUILT6 % 'Workflow and planning') +
                    _skc6('architect', 'Design data shapes, interfaces, ownership, statecharts and module boundaries for substantive features or refactors; use for lifecycle rules and code organization.', _BUILT6 % 'Engineering practice') +
                    _skc6('tdd', 'Design focused contract tests, failing-before regressions or verification of critical properties; use for requested TDD and verification drift.', _BUILT6 % 'Engineering practice'))
    _LOCAL_CARDS = _local6('redirect-checks', _DESC6, 'orbyn-engineering') + _local6('date-format-checks', _DESC6B, 'orbyn-planner')

    def _group6(cols):
        grid = 'grid-template-columns:repeat(%d,minmax(0,1fr))' % cols
        return (_H5 % ('2px', 'Added from lessons', '2') + _NOTE6 % (_SENT6 + ' Saved in skills-local on this device, not in your repository.') +
                '<div class="skl" style="' + grid + '">' + _LOCAL_CARDS + '</div>')

    def _built6(cols, top):
        grid = 'grid-template-columns:repeat(%d,minmax(0,1fr))' % cols
        return _H5 % (top, 'Built in', '37') + '<div class="skl" style="' + grid + '">' + _BUILT_CARDS + '</div>'

    def _page6(kind, narrow):
        cols = 2 if narrow else 3
        sub = {'group': '37 built in · 2 added from lessons', 'empty': '37 built in'}[kind]
        head = ('<div class="ph bar"><h3>Skills</h3><span class="sub">%s</span><div class="acts"><span class="ghost">' % sub + _IC6 % 'refresh' + 'Check for updates</span></div></div>')
        if kind == 'group':
            inner = _group6(cols) + _built6(cols, '6px')
        else:
            inner = (_NOTE6 % 'Nothing added from lessons yet. A skill you approve from a Crew proposal is listed here, above Built in, as Personal.') + _built6(cols, '2px')
        return '<main class="sheet' + (' flat' if narrow else '') + '">' + head + _FILTERS6 + '<div class="pad" style="padding-top:0">' + inner + '</div></main>'

    def _wide6(kind):
        shell = _SHELL6
        if kind == 'empty':   # the sidebar's Skills number is the number of skills listed: 37 here, 39 with the 2 added ones
            assert shell.count('Skills<span class="n">39</span>') == 1
            shell = shell.replace('Skills<span class="n">39</span>', 'Skills<span class="n">37</span>')
        return shell + _page6(kind, False) + '</div></div></div>'

    def _narrow6(kind, h):
        return _re146.sub(r'height:\d+px', 'height:%dpx' % h, _NPRE6, count=1) + _page6(kind, True) + '</div></div></div>'

    _P06 = 'Planned, not built: '
    _SAMPLE6 = 'Sample data: the repositories, skills, lessons and counts are examples. '
    _SRC6 = ('Source: Crew gaps KC9 and KC5 (docs/crew.md, Kiro Crew features; parity rows M29 and M25). App read (origin/main): web/src/features/skills/SkillsPage.tsx (the page is one grid of read-only cards, every one “Built in”, with an optional '
             'category on each; a category with no skill is not drawn and a library with no skill shows one sentence) and skills.css (3 columns, 2 below 800 px, 1 below 500 px). The app has no such area yet. Engineering 4 settled it: '
             'a device-local area named skills-local, never the Git library. Native engines do not find these skills by themselves in v1; they reach them through Orbyn’s skills tools (search and load). Sources: Kiro Crew docs, reviewed for ideas, nothing copied.')
    _COMMON6 = ('The group is the Skills page’s own addition for KC9: the page has no group headings today. Order, top to bottom: Proposed (only while a proposal waits, kc9-skill-proposal-skills-item), then Added from lessons, then Built in; '
                'Proposed asks for a decision, Added is yours, Built in is the library. Each added skill is a card in the page’s own card layout: its name, one line, a neutral Personal chip (where a built-in card says Built in) and a source line, '
                '“From 3 lessons in &lt;repository&gt;”, whose repository name opens those 3 lessons on the Lessons page. The Personal chip is the one label for a skill that lives in skills-local: it is not shared, not in Git and not part of the Built in library. '
                'The group’s note says only what is ruled: the skill is available to engines through Orbyn’s skills tools and applies to all your projects; nothing here says an engine loads one by itself. '
                'An added skill has no category, so, as the page does today for a skill with none, it shows under All only and no category filter lists it. ')
    _NEWF = [
        ('32. Lessons', 'kc9-skills-added-group', 'Skills: the “Added from lessons” group (Planned)',
         _P06 + 'the Skills page after two proposals were approved: a group “Added from lessons” with its count (2) sits above Built in, with a card for each skill. ' + _COMMON6 +
         'The header reads 37 built in · 2 added from lessons and the sidebar’s Skills number is the number of skills listed, 39 (37 and 2); whether skills-local skills are in that count is for Engineering 4. It is Planned: no proposal exists, nothing writes skills-local and the page does not group. ' + _SAMPLE6 + _SRC6, _wide6('group')),
        ('32. Lessons', 'kc9-skills-added-group-narrow', 'Skills: the “Added from lessons” group in a narrow window (Planned)',
         _P06 + 'the same page in a 640 px window with the sidebar hidden: the grid goes to 2 columns as skills.css does below 800 px, and the group note wraps to two lines. ' + _COMMON6 + _SAMPLE6 + _SRC6,
         _narrow6('group', 660)),
        ('32. Lessons', 'kc9-skills-added-group-empty', 'Skills: nothing added from lessons yet (Planned)',
         _P06 + 'the Skills page when no skill was added from lessons: the group is absent, not drawn empty, and one quiet line above Built in says where such a skill will be listed. '
         'The page’s code never draws an empty group: a category with no skill has no filter and no heading, and the only empty states are one sentence for a library with no skill (“No skills in this workspace yet.”) and one for a filter that matches none. '
         'So an empty heading with a 0 would be new, and it would show a person a group they cannot fill from this page. The line stays because a person who never saw a proposal would otherwise not learn that approving one adds a skill here; '
         'it is shown only while Crew Preview is on (a proposal for Engineering 1, not ruled). The Lessons page keeps its always-present “Skill proposals” section for a different reason (kc9-skill-proposal-none). '
         'The empty state at 640 px is the same markup with the line wrapped, so no narrow empty frame is drawn. The sidebar’s Skills number reads 37 here, the skills listed. ' + _SAMPLE6 + _SRC6, _wide6('empty')),
    ]
    for _g, _i, _t, _d, _s in _NEWF:
        assert '<repository>' not in _d
        assert '—' not in _s + _d + _t and 'KC9' in _d and 'M29' in _d and 'KC5' in _d and 'Kiro Crew docs, reviewed for ideas, nothing copied' in _d and _d.startswith(_P06) and _t.endswith('(Planned)'), _i
        for _bad in ('automatic', 'every engine', 'all engines', 'skills workspace', 'skills/redirect-checks'):
            assert _bad not in _s + _d.replace('nothing here says an engine loads one by itself', ''), (_i, _bad)

    class _Bal6(_HP146):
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

    for _g, _i, _t, _d, _s in _NEWF:
        _b = _Bal6()
        _b.feed(_s)
        assert not _b.st and not _b.bad, ('pass146: unbalanced', _i, _b.st[-3:], _b.bad)
        assert _s.count('<main') == 1 and _s.count('</main>') == 1
    for _i in ('lessons-list', 'lessons-use-off', 'lessons-deleted-undo', 'lessons-deleted', _NAR, 'lessons-hidden', 'lessons-card', 'lessons-left-out', 'lessons-from-escape', 'lessons-from-revert'):
        _b = _Bal6()
        _b.feed(SECTIONS[_p6_k(_i)][4])
        assert not _b.st and not _b.bad, ('pass146: unbalanced after edit', _i)

    # the skills-item caption points at the new frames
    _p6_sub('kc9-skill-proposal-skills-item', 3, 'Once added, it is listed in a group “Added from lessons” with the label “Personal”, and the page says:',
            'Once added, it is listed in a group “Added from lessons” with the label “Personal” (drawn in kc9-skills-added-group, kc9-skills-added-group-narrow and kc9-skills-added-group-empty), and the page says:')

    _last = max(k for k, s in enumerate(SECTIONS) if s[0] == '32. Lessons')
    assert SECTIONS[_last][1] == 'kc9-skill-proposal-skill-added'
    SECTIONS[_last + 1:_last + 1] = _NEWF

    # ================================================================ checks
    _before_ids = [s[1] for s in _P6_BEFORE]
    _after_ids = [s[1] for s in SECTIONS if s[1] not in {f[1] for f in _NEWF}]
    assert _before_ids == _after_ids, 'pass146: ids or order of existing sections changed'
    assert len(SECTIONS) == len(_P6_BEFORE) + 3 and len({s[1] for s in SECTIONS}) == len(SECTIONS)
    _byid = {s[1]: s for s in _P6_BEFORE}
    for _s in SECTIONS:
        if _s[1] in {f[1] for f in _NEWF}:
            continue
        if _s[1] in _P6_TOUCHED:
            assert _s != _byid[_s[1]], ('pass146: listed but unchanged', _s[1])
        else:
            assert _s == _byid[_s[1]], ('pass146: an unlisted section changed', _s[1])
    assert SECTIONS[_p6_k('kc9-skill-proposal-skills-item')][4] == _byid['kc9-skill-proposal-skills-item'][4], 'pass146: skills-item picture must not change'
    for _i in ('lessons-list', 'lessons-use-off', 'lessons-deleted-undo', 'lessons-deleted', _NAR, 'lessons-card', 'lessons-left-out', 'lessons-hidden'):
        _t = _re146.sub(r'<[^>]+>', ' ', SECTIONS[_p6_k(_i)][4])
        for _bad in ('auth-paths', 'build-cache', 'migration', 'Escape log · confirmed', '16:40'):
            assert _bad not in _t, ('pass146: left over', _i, _bad)
    print('crew pass 146: changed %d sections, added %d (%s); screens %d' % (len(_P6_TOUCHED), len(_NEWF), ', '.join(f[1] for f in _NEWF), len(SECTIONS)))
