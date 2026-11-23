#!/usr/bin/env python3
"""Engineer page, pass 147: clearing a text generator choice (Automatic enabled) and the project scope of the K58 frames (all Planned).

Read against the app (read only, origin/main 6aa2b90ec, #1333 landed):
- crates/orbyn-core/src/agents/text_models.rs (layers(), choose(), text_generators(); tests a_project_entry_wins_over_the_global_one and
  the_read_lists_an_engines_models_choice_reason_and_project, which clears by writing the map without the engine and reads own false and the global choice back),
  crates/orbyn-contracts/src/text_generators.rs (TextGeneratorProject: project_id, chosen = the project's own entry else the global one, own, resolved, reason),
  crates/orbynd/src/routes/text_generators.rs, crates/orbynd/tests/threads.rs (the_text_generators_read_lists_models_choices_and_project_scope),
  docs/architecture.md (Text generators: clearing is a write of the map without that engine, at either scope; at project scope the engine then inherits the global choice;
  a project's map is layered over the global one engine by engine; the write goes through PUT /api/preferences or PUT /api/projects/{id}/preferences; engine-level chosen is global only).
  The web has no client, page or Settings entry for it yet.

NEW frames (6): textgen-picker-chosen, textgen-project-inherited, textgen-project-own, textgen-project-picker, textgen-project-cleared, textgen-project-own-narrow.
CHANGED frames (6): textgen-picker (picture: the menu now opens on a row with nothing chosen, Automatic ticked, so it differs from the new chosen frame; caption);
  textgen-list, textgen-no-models, textgen-save-refused, textgen-narrow (picture: the Codex row's line "Your choice" under the project's layers icon now reads "Set for this project");
  textgen-list, textgen-default, textgen-narrow (caption: clearing and the project scope); textgen-default is caption only (stage asserted identical). No frame in main drew Automatic as disabled or "Can't be cleared yet" (asserted: none of the 9 frames contains it).
Idempotent: does nothing when textgen-picker-chosen exists. `--out PATH` writes to PATH and leaves the artifact alone.
All counts asserted; the bytes outside the changed and new sections (TOC links and the screen count aside) are asserted identical."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

NEW = ['textgen-picker-chosen', 'textgen-project-inherited', 'textgen-project-own', 'textgen-project-picker', 'textgen-project-cleared', 'textgen-project-own-narrow']
OLD_TG = ['textgen-list', 'textgen-default', 'textgen-picker', 'textgen-no-models', 'textgen-empty', 'textgen-loading', 'textgen-error', 'textgen-save-refused', 'textgen-narrow']
PIC_CHANGED = ['textgen-list', 'textgen-picker', 'textgen-no-models', 'textgen-save-refused', 'textgen-narrow']
CAP_CHANGED = ['textgen-list', 'textgen-default', 'textgen-picker', 'textgen-narrow']
assert len(NEW) == 6 and len(set(NEW)) == 6

if 'id="textgen-picker-chosen"' in out:
    assert all(('id="%s"' % n) in out for n in NEW)
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('id="%s"' % n) in out for n in NEW)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def balanced(t, start, tag):
    assert t.startswith('<' + tag, start), t[start:start + 40]
    depth = 0
    for m in re.finditer(r'<%s\b|</%s>' % (tag, tag), t[start:]):
        depth += 1 if not m.group(0).startswith('</') else -1
        if depth == 0:
            return start + m.end()
    raise AssertionError('unbalanced')


def stage_of(sid, text=None):
    s = sec(text or src, sid).group(0)
    return s[s.index('<div class="stage">'):s.rindex('</section>')]


n_before = len(re.findall(r'<section id=', src))
m_count = re.search(r'Sample data, not a real workspace\. (\d+) screens', src)
assert m_count and int(m_count.group(1)) == n_before, (m_count and m_count.group(1), n_before)
for sid in OLD_TG:   # the interim text the brief names is not in main: nothing to remove
    s = sec(src, sid).group(0)
    assert not re.search(r'can.t be cleared|cleared yet|aria-disabled="true"', s), sid

APP = 'app origin/main 6aa2b90ec'
ghost = lambda t, extra='': '<span class="ghost sm" role="button"%s>%s</span>' % (extra, t)
DOWN = '<svg class="ic sm" aria-hidden="true" style="color:var(--t3)"><use href="#i-down"/></svg>'
INH_PROJECT = '<span class="inh" title="Set for this project" aria-label="Set for this project"><svg class="ic sm"><use href="#i-layers"/></svg></span>'
INH_DEVICE = '<span class="inh" title="From this device" aria-label="From this device"><svg class="ic sm"><use href="#i-layers"/></svg></span>'
CHECK = '<svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>'

# the 133 frames' own shared strings, copied exactly: the captions of the changed frames are checked against them
TG_NOTE = ('Planned, not built: the route is in (Eng 4), the web page is not (Eng 1 builds it after this frame): no client, page or Settings entry for it exists in web/src today, and the Settings list in SettingsPage.tsx has no Text generators entry. '
           'So no nav entry is drawn: the group sits on the Threads page, under the Title model row it comes before in the order the service resolves (a choice per engine, then Title model, then the engine’s small model, then the thread’s model); '
           'whether it becomes a page of its own is a question for Eng 1. Every row is one engine the service lists for the scope; one model per engine serves both uses (a thread’s first-message title and the text of a confirmed commit or pull request), '
           'there is no choice per use, and branch names and cleanup have no generator in the service, so nothing is drawn for them. Engine names, models and the choice are samples; the sentences on each row are proposed copy. ')
TG_SRC133 = ('Source: GET /api/text-generators (crates/orbynd/src/routes/text_generators.rs, crates/orbyn-core/src/agents/text_models.rs, crates/orbyn-contracts/src/text_generators.rs; test crates/orbynd/tests/threads.rs), '
             'docs/architecture.md (Text generators) and docs/parity.md row K58, on app origin/main 715b4153f. ')
TG_SRC = ('Source: GET /api/text-generators and the preferences write (crates/orbynd/src/routes/text_generators.rs, crates/orbyn-core/src/agents/text_models.rs, crates/orbyn-contracts/src/text_generators.rs; tests '
          'the_read_lists_an_engines_models_choice_reason_and_project and a_project_entry_wins_over_the_global_one in text_models.rs, the_text_generators_read_lists_models_choices_and_project_scope in crates/orbynd/tests/threads.rs), '
          'docs/architecture.md (Text generators) and docs/parity.md row K58, on ' + APP + ' (#1333). ')
HELP = 'One model per engine writes a thread’s title and the text of a commit or pull request you confirm. Automatic uses the engine’s small model.'
CLEAR = ('Clearing is a write of the whole text_generation_models map for the scope without that engine (every other engine’s entry kept as the read gave it); the service has no null write and no delete of one key, '
         'and a project’s map is layered over the all-projects map engine by engine. ')
PROPOSED = 'New strings are proposals: '


def frame(sid, title, caption, stage):
    return '<section id="%s"><h2>%s (Planned)<span class="sbb-label">Planned</span></h2><p>%s</p>%s</section>' % (sid, title, caption, stage)


def select(text, w=190, off=False):
    return '<span class="sel" style="min-width:%dpx;justify-content:space-between%s">%s%s</span>' % (w, ';opacity:.5' if off else '', text, DOWN)


def tg_row(name, line, sel, inh='', action='', wrap=False):
    cluster = '<span style="display:inline-flex;align-items:center;gap:10px%s">%s%s%s</span>' % (';flex-wrap:wrap;margin-left:auto' if (wrap and action) else (';flex-wrap:wrap' if wrap else ''), action, inh, sel)
    if wrap:
        return '<div class="srow" style="flex-wrap:wrap"><div class="lab2" style="flex:1 1 220px"><b>%s</b><small>%s</small></div>%s</div>' % (name, line, cluster)
    return '<div class="srow"><div class="lab2"><b>%s</b><small>%s</small></div>%s</div>' % (name, line, cluster)


# rows as the read gives them: (name, control text, line, layers icon)
R_CLAUDE_LEGACY = ('Claude Code', 'Automatic', 'Haiku 5.5 · from Title model', '')
R_CODEX_OWN = ('Codex', 'GPT-5.2 Codex', 'Set for this project', INH_PROJECT)
R_CODEX_AUTO = ('Codex', 'Automatic', 'GPT-5.2 mini · the engine’s small model', '')
R_CODEX_INHERITED = ('Codex', 'GPT-5.2 Codex Max', 'Same as all projects', '')
R_CURSOR_THREAD = ('Cursor', 'Automatic', 'No small model listed · the thread’s own model writes', '')


def rows(rs, wrap=False):
    return ''.join(tg_row(n, l, select(s), i, wrap=wrap) for n, s, l, i in rs)


def group(body):
    return '<div class="grp" style="padding:18px 0 4px">Text generators</div><div class="pa-cap" style="padding:0 0 8px">%s</div>%s' % (HELP, body)


def threads_pad(base, inner, menu=''):
    a = base.index('<div class="pad" style="gap:0px">')
    b = balanced(base, a, 'div')
    w = stage_of('s-x-threads-titles')
    wa = w.index('<div class="pad" style="gap:0px">')
    pad = w[wa:balanced(w, wa, 'div')]
    s0 = pad.index('<div class="scopebar"')
    scope = pad[s0:balanced(pad, s0, 'div')]
    t0 = pad.index('<div class="srow"><div class="lab2"><b>Title model</b>')
    title_model = pad[t0:balanced(pad, t0, 'div')]
    st = base[:a] + '<div class="pad" style="gap:0px">' + scope + title_model + inner + '</div>' + base[b:]
    if menu:
        assert st.count('</main>') == 1
        st = st.replace('</main>', menu + '</main>')
    return st


def full_stage(inner, menu=''):
    base = stage_of('s-x-threads-titles')
    st = threads_pad(base, inner, menu)
    assert st.count('<div class="app uni has-side" style="height:784px">') == 1
    return st


def narrow_stage(inner):
    base = stage_of('claude-path-settings-sdk-narrow')
    assert base.count('<div class="nav on" style="height:28px">Providers</div>') == 1
    st = base.replace('<div class="nav on" style="height:28px">Providers</div>', '<div class="nav" style="height:28px">Providers</div>')
    st = st.replace('<div class="nav" style="height:28px">Threads</div>', '<div class="nav on" style="height:28px">Threads</div>')
    ph0 = st.index('<div class="ph"><span class="t3"')
    ph1 = balanced(st, ph0, 'div')
    st = st[:ph0] + ('<div class="ph"><h3 style="font-size:18px">Threads</h3><div class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">'
                     '<svg class="ic" aria-hidden="true"><use href="#i-x"/></svg></span></div></div>') + st[ph1:]
    st = threads_pad(st, inner)
    assert st.count('width:560px;height:820px') == 1
    return st.replace('width:560px;height:820px', 'width:560px;height:700px')


MENU_STYLE = 'right:28px;top:340px;width:300px'
SANS = ' style="font-family:var(--sans)"'


def menu_html(first, models, top=340):
    return ('<div class="menu" role="menu" aria-label="Codex text model" style="%s">%s<div class="msep"></div>%s</div>') % (MENU_STYLE.replace('top:340px', 'top:%dpx' % top), first, models)


def mi(label, on=False, k=''):
    return '<div class="mi%s" role="menuitemradio" aria-checked="%s">%s%s</div>' % (' on' if on else '', 'true' if on else 'false', label, k)


TICK = '<span class="k">✓</span>'
hint = lambda t: '<span class="k"%s>%s</span>' % (SANS, t)


def models_menu(selected):
    items = [('GPT-5.2 Codex', ''), ('GPT-5.2 mini', ''), ('GPT-5.2 Codex Max', hint('Default')), ('team-tuned-mini', hint('Added in settings'))]
    return ''.join(mi(n, n == selected, TICK if n == selected else k) for n, k in items)


# ================================================================ the changed frames
orig_sections = {sid: sec(src, sid).group(0) for sid in PIC_CHANGED + CAP_CHANGED}


def caption_of(sid):
    s = sec(out, sid).group(0)
    return re.search(r'<p>(.*?)</p>', s, re.S).group(1)


def set_caption(sid, new_p):
    global out
    m = sec(out, sid)
    s = m.group(0)
    a, b = s.index('<p>') + 3, s.index('</p>')
    out = out[:m.start()] + s[:a] + new_p + s[b:] + out[m.end():]


def set_stage(sid, old_stage, new_stage):
    global out
    m = sec(out, sid)
    s = m.group(0)
    assert s.count(old_stage) == 1, sid
    out = out[:m.start()] + s.replace(old_stage, new_stage) + out[m.end():]


# the Codex row under the project's layers icon: "Your choice" becomes "Set for this project" (the project view, the icon only for the project's own value)
old_line = '<div class="lab2"><b>Codex</b><small>Your choice</small></div>'
new_line = '<div class="lab2"><b>Codex</b><small>Set for this project</small></div>'
old_line_w = '<div class="lab2" style="flex:1 1 220px"><b>Codex</b><small>Your choice</small></div>'
new_line_w = '<div class="lab2" style="flex:1 1 220px"><b>Codex</b><small>Set for this project</small></div>'
for sid in ['textgen-list', 'textgen-no-models', 'textgen-save-refused']:
    set_stage(sid, old_line, new_line)
set_stage('textgen-narrow', old_line_w, new_line_w)

# captions that are TG_NOTE + own text + the 133 source line
def split_caption(sid):
    p = caption_of(sid)
    assert p.startswith(TG_NOTE) and p.endswith(TG_SRC133), sid
    return p[len(TG_NOTE):-len(TG_SRC133)]


mid = split_caption('textgen-list')
set_caption('textgen-list', TG_NOTE + mid + 'The row’s line for its own choice now reads Set for this project, the layers icon’s tip: the icon and that line mark only a value the project’s own map names (the read’s project.own); '
            'a choice that only comes from all projects has no icon and reads Same as all projects (textgen-project-inherited). Automatic is always pickable: picking it while a model is chosen clears the choice (textgen-picker-chosen). ' + TG_SRC)
mid = split_caption('textgen-default')
set_caption('textgen-default', TG_NOTE + mid + 'Automatic here means nothing is stored for the engine in either map. A row on Automatic has nothing to clear; once a model is chosen, Automatic is pickable and clears it (textgen-picker-chosen). ' + TG_SRC)
mid = split_caption('textgen-narrow')
set_caption('textgen-narrow', TG_NOTE + mid + 'The Codex row says Set for this project under its layers icon, as in textgen-list. ' + TG_SRC)

# the picker: the menu opens on a row with nothing chosen, so it differs from textgen-picker-chosen
mid = split_caption('textgen-picker')
assert mid.startswith('The menu on the Codex row: Automatic first')
picker_stage = full_stage(group(rows([R_CLAUDE_LEGACY, R_CODEX_AUTO, R_CURSOR_THREAD])),
                          menu_html(mi('Automatic', True, '<span class="k"%s>GPT-5.2 mini<span style="margin-left:8px">✓</span></span>' % SANS), models_menu(None)))
set_stage('textgen-picker', stage_of('textgen-picker'), picker_stage)
set_caption('textgen-picker', TG_NOTE + (
    'The menu on a row with nothing chosen: Codex reads Automatic, so Automatic is ticked, with the model it resolves to on its right (the read’s resolved, here the engine’s small model), '
    'then the models the engine’s catalog returned (up to 200 per engine; a longer list scrolls inside the menu), none ticked. A model the engine marks as its default carries Default; a model added in Settings rather than reported by the engine carries Added in settings (the read’s is_default and custom). '
    'Picking a model saves at once to the scope the bar names, through the ordinary preferences write (PUT /api/preferences for all projects, PUT /api/projects/{id}/preferences for a project); there is no write route of its own. '
    'Automatic is enabled in every state: with a model chosen, picking it clears the choice (textgen-picker-chosen). ') + TG_SRC)

# ================================================================ the new frames
new_html = {}
SAMPLES = 'Engine names, models and the choices are samples. '

new_html['textgen-picker-chosen'] = frame(
    'textgen-picker-chosen', 'Settings · Threads: a text generator model already chosen',
    TG_NOTE + 'The same menu on a row whose choice is made: Codex has GPT-5.2 Codex for this project (layers icon, line Set for this project), so that model is ticked and Automatic is not. Automatic is enabled and pickable, and picking it clears the choice. '
    + CLEAR + 'Here nothing is chosen for Codex in all projects, so after the write the row reads Automatic and resolves to the engine’s small model, and the layers icon goes. '
    'When all projects do name a model, a project row’s first item reads Same as all projects instead (textgen-project-picker). The write is the ordinary preferences write, at once, as for a model. No new string beyond the earlier frames’ proposed copy. ' + TG_SRC,
    full_stage(group(rows([R_CLAUDE_LEGACY, R_CODEX_OWN, R_CURSOR_THREAD])), menu_html(mi('Automatic', False, hint('GPT-5.2 mini')), models_menu('GPT-5.2 Codex'))))

new_html['textgen-project-inherited'] = frame(
    'textgen-project-inherited', 'Settings · Threads: text generators, a project that follows all projects',
    TG_NOTE + 'The project view where the choice comes from all projects: the read gives project.own false and project.chosen the all-projects model, so the Codex row shows that model, says Same as all projects and carries no layers icon (the icon marks only a value the project’s own map names). '
    'There is no clear action on this row: nothing is stored for this project, so there is nothing to clear here. Claude Code and Cursor have nothing chosen in either map, so they read Automatic (a menu opened on them ticks Automatic). '
    'Where the all-projects choice itself is edited is not drawn: the bar under the title always names a project, so this is a question for Eng 1. ' + PROPOSED + 'Same as all projects. Set for this project is the layers icon’s existing tip. ' + TG_SRC,
    full_stage(group(rows([R_CLAUDE_LEGACY, R_CODEX_INHERITED, R_CURSOR_THREAD]))))

USE_GLOBAL = ghost('Use the global choice', ' aria-label="Use the global choice"')
R_OWN_LINE = 'Set for this project · all projects use <span style="white-space:nowrap">GPT-5.2 Codex Max</span>'

new_html['textgen-project-own'] = frame(
    'textgen-project-own', 'Settings · Threads: text generators, set for this project',
    TG_NOTE + 'The project overrides all projects for Codex: project.own is true, so the row carries the layers icon (tip Set for this project), the line says so and says what it falls back to, and a Use the global choice action sits beside the control. '
    'The action clears this project’s entry: it writes the project’s map without codex (PUT /api/projects/{id}/preferences, the project’s other engines kept), and the engine then inherits the all-projects choice, as textgen-project-cleared shows. '
    'The action is drawn only on a value the project’s own map names. ' + PROPOSED + 'Use the global choice (the action) and Same as all projects (the state’s label on the inherited row and in the menu) name the same thing; whether they should read alike is a question for Eng 1. ' + TG_SRC,
    full_stage(group(rows([R_CLAUDE_LEGACY]) + tg_row('Codex', R_OWN_LINE, select('GPT-5.2 Codex'), INH_PROJECT, USE_GLOBAL) + rows([R_CURSOR_THREAD]))))

new_html['textgen-project-picker'] = frame(
    'textgen-project-picker', 'Settings · Threads: choosing a model for one project',
    TG_NOTE + 'The menu on a project row where all projects already name a model. The first item reads Same as all projects, with the all-projects model on its right, and stands where Automatic stands elsewhere: a project cannot be set to Automatic over an all-projects choice, '
    'because the service only stores models and a key can only be set or removed. Picking it removes the project’s entry (the same write as Use the global choice). Below it are the engine’s models; the project’s own choice, GPT-5.2 Codex, is ticked, and none is ticked when the project follows all projects. '
    'When nothing is chosen in all projects, the first item is Automatic (textgen-picker). ' + PROPOSED + 'the item’s label and its hint. ' + TG_SRC,
    full_stage(group(rows([R_CLAUDE_LEGACY]) + tg_row('Codex', R_OWN_LINE, select('GPT-5.2 Codex'), INH_PROJECT, USE_GLOBAL) + rows([R_CURSOR_THREAD])),
               menu_html(mi('Same as all projects', False, hint('GPT-5.2 Codex Max')), models_menu('GPT-5.2 Codex'), 350)))

new_html['textgen-project-cleared'] = frame(
    'textgen-project-cleared', 'Settings · Threads: text generators, back to all projects',
    TG_NOTE + 'After Use the global choice (or picking Same as all projects): the project’s map no longer names Codex, so the next read gives project.own false and project.chosen the all-projects model. The row is the inherited row again: GPT-5.2 Codex Max, Same as all projects, no layers icon and no action. '
    'The line under the row is the page’s own confirmation. ' + PROPOSED + 'the confirmation “Saved. Codex follows all projects again.” ' + TG_SRC,
    full_stage(group(rows([R_CLAUDE_LEGACY, R_CODEX_INHERITED])
                     + '<div class="status" style="padding:6px 0 10px;white-space:normal">%sSaved. Codex follows all projects again.</div>' % CHECK
                     + rows([R_CURSOR_THREAD]))))

new_html['textgen-project-own-narrow'] = frame(
    'textgen-project-own-narrow', 'Settings · Threads: set for this project in a narrow window',
    TG_NOTE + 'The set-for-this-project row in a 560 px window: the text keeps its column and the action, the icon and the control wrap together under it; nothing is cut and the page does not scroll sideways. ' + PROPOSED + 'as in textgen-project-own. ' + TG_SRC,
    narrow_stage(group(rows([R_CLAUDE_LEGACY], True) + tg_row('Codex', R_OWN_LINE, select('GPT-5.2 Codex'), INH_PROJECT, USE_GLOBAL, True) + rows([R_CURSOR_THREAD], True))))

assert len(new_html) == 6
for sid in NEW:
    h = new_html[sid]
    assert h.count('<div') == h.count('</div>') and h.count('<span') == h.count('</span>') and h.count('<main') == h.count('</main>'), sid
    assert not re.search(r'<(id|model)>', h), sid
    assert not re.search(r'can.t be cleared|cleared yet', h), sid


# ================================================================ place, TOC, count
def place(after_sid, sids):
    global out
    m = sec(out, after_sid)
    out = out[:m.end()] + ''.join('\n' + new_html[s] for s in sids) + out[m.end():]


TOC = {sid: re.search(r'<h2>(.*?)(<span class="sbb-label">|</h2>)', new_html[sid]).group(1) for sid in NEW}
link = lambda s: '<a href="#%s">%s</a>' % (s, TOC[s])


def toc_after(anchor_sid, sids):
    global out
    ms = re.findall(r'<a href="#%s">[^<]*</a>' % re.escape(anchor_sid), out)
    assert len(ms) == 1, anchor_sid
    k = out.index(ms[0]) + len(ms[0])
    out = out[:k] + ''.join(link(s) for s in sids) + out[k:]


for after, sids in (('textgen-picker', NEW[:1]), ('textgen-narrow', NEW[1:])):
    place(after, sids)
    toc_after(after, sids)
old_count = 'Sample data, not a real workspace. %d screens' % n_before
assert out.count(old_count) == 1
out = out.replace(old_count, 'Sample data, not a real workspace. %d screens' % (n_before + len(NEW)))

# ================================================================ asserts
assert len(re.findall(r'<section id=', out)) == n_before + len(NEW)
ids_before = re.findall(r'<section id="([^"]+)"', src)
ids_after = re.findall(r'<section id="([^"]+)"', out)
assert [i for i in ids_after if i not in NEW] == ids_before, 'existing ids changed or moved'
for sid in NEW + OLD_TG:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>') and s.count('<span') == s.count('</span>'), sid
    assert 'sbb-label">Planned</span>' in s and '(Planned)</h2>' not in s.replace('(Planned)<span', '') and 'Planned, not built' in s and 'Source: GET /api/text-generators' in s, sid
    assert not re.search(r'can.t be cleared|cleared yet', s), sid
# the changed frames: the stage is identical where only the caption changed
for sid in ['textgen-default']:
    assert stage_of(sid, out) == stage_of(sid, src), sid
for sid in ['textgen-empty', 'textgen-loading', 'textgen-error']:
    assert sec(out, sid).group(0) == sec(src, sid).group(0), sid
for sid in ['textgen-list', 'textgen-no-models', 'textgen-save-refused', 'textgen-narrow']:   # only the one line changed
    assert stage_of(sid, out).replace('Set for this project</small></div>', 'Your choice</small></div>', 1) == stage_of(sid, src), sid
# bytes outside the changed and new sections are identical
check = out
for sid in NEW:
    check = check.replace('\n' + sec(check, sid).group(0), '', 1)
    check = check.replace(link(sid), '', 1)
for sid in PIC_CHANGED + CAP_CHANGED:
    m = sec(check, sid)
    check = check[:m.start()] + orig_sections[sid] + check[m.end():]
check = check.replace('%d screens' % (n_before + len(NEW)), '%d screens' % n_before, 1)
assert check == src, 'bytes outside the changed and new frames changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames added, 6 changed' % (OUT, len(NEW)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames added, 6 changed' % len(NEW))
