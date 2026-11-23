#!/usr/bin/env python3
"""Engineer page, pass 133: the not-found frames (Beta) and the K58 Text generators Settings frames (Planned).

Read against the app (read only, origin/main 715b4153f):
- Not found (app #1253): web/src/app/shell/routes.tsx (case "not-found": Empty title "Page not found", no body, one LinkButton "Back to workspace" to the home route),
  web/src/features/thread/ThreadView.tsx (a 404 on the thread read: Empty "Thread not found", the same one action; any other failure is the ErrorState "Couldn't load this thread"),
  web/src/product/ui/states.tsx (Empty = p.empty-title + children), web/src/ui/controls.tsx (LinkButton), web/src/styles/{base.css,shell.css} (.empty, .page),
  web/src/app/App.test.tsx (the three not-found tests, and "closes Settings back to the page it covered, adding no history entry").
- K58 Text generators: GET /api/text-generators (crates/orbynd/src/routes/text_generators.rs), crates/orbyn-core/src/agents/text_models.rs,
  crates/orbyn-contracts/src/text_generators.rs, crates/orbynd/tests/threads.rs (the_text_generators_read_lists_models_choices_and_project_scope),
  crates/orbyn-core/src/settings/preferences{.rs,/scoped.rs}, docs/architecture.md (Text generators), docs/parity.md K58,
  web/src/features/settings/{SettingsPage.tsx,pages/Threads.tsx,rows/SettingsScopeContext.tsx}. No web page, nav entry or client for the route exists.

New frames: NEW (12). Changed frames: none (no settings frame says where Close returns to; nothing to caption).
Idempotent: does nothing when not-found-page exists. `--out PATH` writes to PATH and leaves the artifact alone.
All counts asserted; the bytes outside the new sections (TOC links and the screen count aside) are asserted identical."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

NF = ['not-found-page', 'not-found-page-narrow', 'not-found-thread']
TG = ['textgen-list', 'textgen-default', 'textgen-picker', 'textgen-no-models', 'textgen-empty', 'textgen-loading', 'textgen-error', 'textgen-save-refused', 'textgen-narrow']
NEW = NF + TG
assert len(NEW) == 12 and len(set(NEW)) == 12

if 'id="not-found-page"' in out:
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


def stage_of(sid):
    s = sec(src, sid).group(0)
    return s[s.index('<div class="stage">'):s.rindex('</section>')]


n_before = len(re.findall(r'<section id=', src))
m_count = re.search(r'Sample data, not a real workspace\. (\d+) screens', src)
assert m_count and int(m_count.group(1)) == n_before, (m_count and m_count.group(1), n_before)

APP = 'app origin/main 715b4153f'
ghost = lambda t, extra='': '<span class="ghost sm" role="button"%s>%s</span>' % (extra, t)
DOWN = '<svg class="ic sm" aria-hidden="true" style="color:var(--t3)"><use href="#i-down"/></svg>'


def frame(sid, title, label, caption, stage):
    if label == 'Planned':
        return '<section id="%s"><h2>%s (Planned)<span class="sbb-label">Planned</span></h2><p>%s</p>%s</section>' % (sid, title, caption, stage)
    return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p>%s</section>' % (sid, title, label, caption, stage)


new_html = {}

# ================================================================ not found
NF_SRC = ('Source: web/src/app/shell/routes.tsx, web/src/features/thread/ThreadView.tsx, web/src/product/ui/states.tsx, web/src/ui/controls.tsx and web/src/app/App.test.tsx on ' + APP + ' (#1253). '
          'Not seen in a running app: read from the code and its tests.')


def nf_stage(title, narrow):
    base = stage_of('usage-env-narrow') if narrow else stage_of('t3gap-issues-not-connected')
    a = base.index('<main class="emain ">')
    b = balanced(base, a, 'main')
    main = ('<main class="emain "><div class="ecol"><div class="empty" style="flex:none;justify-content:flex-start;padding:%dpx %dpx">'
            '<h4 style="font-size:16px">%s</h4>%s</div></div></main>') % (80 if narrow else 36, 32 if narrow else 60, title, ghost('Back to workspace', ' aria-label="Back to workspace"').replace('ghost sm', 'ghost'))
    st = base[:a] + main + base[b:]
    if not narrow:   # no screen is selected: the not-found route is none of the sidebar's entries
        old = '<div class="nav on"><svg class="ic"><use href="#i-hash"/></svg>Issues'
        assert st.count(old) == 1
        st = st.replace(old, '<div class="nav"><svg class="ic"><use href="#i-hash"/></svg>Issues')
        assert st.count('<div class="app uni has-side">') == 1
        st = st.replace('<div class="app uni has-side">', '<div class="app uni has-side" style="height:640px">')
    else:
        assert st.count('width:640px;height:700px') == 1
        st = st.replace('width:640px;height:700px', 'width:640px;height:400px')
    return st


new_html['not-found-page'] = frame(
    'not-found-page', 'Page not found', 'Beta',
    'Beta. An address that names no screen (for example #/nonsense/deeper). Built (app #1253): the main pane draws the app’s empty state with the title Page not found, no body text and one action, Back to workspace, a link to the workspace home (#/). '
    'The address stays as it was typed; the designs draw no address bar, so it is only said here, and nothing in the page repeats it. The sidebar stays and no entry in it is selected; the page has no header, no icon and no Retry. '
    'The empty state sits at the top left of the page, 24 px under the title bar’s edge and 32 px in (the page’s own padding), not centred. ' + NF_SRC,
    nf_stage('Page not found', False))
new_html['not-found-page-narrow'] = frame(
    'not-found-page-narrow', 'Page not found in a narrow window', 'Beta',
    'Beta. The same page in a 640 px window: the left bar is folded (its toggle shows it) and the empty state keeps its top-left place with the page’s 32 px padding. Title and button are one short line each, so nothing wraps. '
    'The page draws no back arrow of its own (Empty has none), so on a phone the way out is the one button. ' + NF_SRC,
    nf_stage('Page not found', True))
new_html['not-found-thread'] = frame(
    'not-found-thread', 'Thread not found', 'Beta',
    'Beta. An address #/threads/&lt;id&gt; whose id no thread has: the service answers the thread read with 404 and the thread page draws the same empty state with the title Thread not found, no body text and the same one action, Back to workspace (#/). '
    'Only a 404 reads this way: any other failed read draws the error state “Couldn’t load this thread” with Retry (thread-empty). The sidebar stays with no thread selected; the draft is not drawn under it. ' + NF_SRC,
    nf_stage('Thread not found', False))

# ================================================================ text generators
TG_SRC = ('Source: GET /api/text-generators (crates/orbynd/src/routes/text_generators.rs, crates/orbyn-core/src/agents/text_models.rs, crates/orbyn-contracts/src/text_generators.rs; test crates/orbynd/tests/threads.rs), '
          'docs/architecture.md (Text generators) and docs/parity.md row K58, on ' + APP + '. ')
TG_NOTE = ('Planned, not built: the route is in (Eng 4), the web page is not (Eng 1 builds it after this frame): no client, page or Settings entry for it exists in web/src today, and the Settings list in SettingsPage.tsx has no Text generators entry. '
           'So no nav entry is drawn: the group sits on the Threads page, under the Title model row it comes before in the order the service resolves (a choice per engine, then Title model, then the engine’s small model, then the thread’s model); '
           'whether it becomes a page of its own is a question for Eng 1. Every row is one engine the service lists for the scope; one model per engine serves both uses (a thread’s first-message title and the text of a confirmed commit or pull request), '
           'there is no choice per use, and branch names and cleanup have no generator in the service, so nothing is drawn for them. Engine names, models and the choice are samples; the sentences on each row are proposed copy. ')
HELP = 'One model per engine writes a thread’s title and the text of a commit or pull request you confirm. Automatic uses the engine’s small model.'
INH_PROJECT = '<span class="inh" title="Set for this project" aria-label="Set for this project"><svg class="ic sm"><use href="#i-layers"/></svg></span>'
INH_DEVICE = '<span class="inh" title="From this device" aria-label="From this device"><svg class="ic sm"><use href="#i-layers"/></svg></span>'
ALERT = '<svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'


def select(text, w=190, off=False):
    return '<span class="sel" style="min-width:%dpx;justify-content:space-between%s">%s%s</span>' % (w, ';opacity:.5' if off else '', text, DOWN)


def tg_row(name, line, sel, inh=''):
    return ('<div class="srow"><div class="lab2"><b>%s</b><small>%s</small></div><span style="display:inline-flex;align-items:center;gap:10px">%s%s</span></div>') % (name, line, inh, sel)


def tg_row_wrap(name, line, sel, inh=''):   # narrow: the control drops under the text
    return ('<div class="srow" style="flex-wrap:wrap"><div class="lab2" style="flex:1 1 220px"><b>%s</b><small>%s</small></div><span style="display:inline-flex;align-items:center;gap:10px">%s%s</span></div>') % (name, line, inh, sel)


# rows as the read gives them: (name, selected label or Automatic, line)
R_CLAUDE_LEGACY = ('Claude Code', 'Automatic', 'Haiku 5.5 · from Title model', '')
R_CODEX_CHOSEN = ('Codex', 'GPT-5.2 Codex', 'Your choice', INH_PROJECT)
R_CURSOR_THREAD = ('Cursor', 'Automatic', 'No small model listed · the thread’s own model writes', '')
R_CLAUDE_SMALL = ('Claude Code', 'Automatic', 'Haiku 5.5 · the engine’s small model', '')
R_CODEX_SMALL = ('Codex', 'Automatic', 'GPT-5.2 mini · the engine’s small model', '')
R_OPENCODE = ('OpenCode', 'No models listed', 'The engine returned no model list · the thread’s own model writes', '')


def rows(rs, wrap=False):
    f = tg_row_wrap if wrap else tg_row
    return ''.join(f(n, l, select(s, 190, s == 'No models listed'), i) for n, s, l, i in rs)


def group(body, help_text=HELP):
    return '<div class="grp" style="padding:18px 0 4px">Text generators</div><div class="pa-cap" style="padding:0 0 8px">%s</div>%s' % (help_text, body)


def threads_pad(base, inner, menu='', unset=False):
    a = base.index('<div class="pad" style="gap:0px">')
    b = balanced(base, a, 'div')
    w = stage_of('s-x-threads-titles')
    wa = w.index('<div class="pad" style="gap:0px">')
    pad = w[wa:balanced(w, wa, 'div')]   # the scope bar and the Title model row are the Threads page's own
    s0 = pad.index('<div class="scopebar"')
    scope = pad[s0:balanced(pad, s0, 'div')]
    t0 = pad.index('<div class="srow"><div class="lab2"><b>Title model</b>')
    title_model = pad[t0:balanced(pad, t0, 'div')]
    if unset:   # Title model empty: no value of its own, so no layers icon
        assert title_model.count('Haiku 5.5') == 1 and title_model.count(INH_DEVICE) == 1
        title_model = title_model.replace('Haiku 5.5', 'Not set').replace(INH_DEVICE, '')
    new = '<div class="pad" style="gap:0px">' + scope + title_model + inner + '</div>'
    st = base[:a] + new + base[b:]
    if menu:
        assert st.count('</main>') == 1
        st = st.replace('</main>', menu + '</main>')
    return st


def full_stage(inner, menu='', height=784, unset=False):
    base = stage_of('s-x-threads-titles')
    st = threads_pad(base, inner, menu, unset)
    assert st.count('<div class="app uni has-side" style="height:784px">') == 1
    return st.replace('height:784px', 'height:%dpx' % height, 1)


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


def menu_html(top):
    return ('<div class="menu" role="menu" aria-label="Codex text model" style="right:28px;top:%dpx;width:300px">'
            '<div class="mi" role="menuitemradio" aria-checked="false">Automatic<span class="k" style="font-family:var(--sans)">GPT-5.2 mini</span></div>'
            '<div class="msep"></div>'
            '<div class="mi on" role="menuitemradio" aria-checked="true">GPT-5.2 Codex<span class="k">✓</span></div>'
            '<div class="mi" role="menuitemradio" aria-checked="false">GPT-5.2 mini</div>'
            '<div class="mi" role="menuitemradio" aria-checked="false">GPT-5.2 Codex Max<span class="k" style="font-family:var(--sans)">Default</span></div>'
            '<div class="mi" role="menuitemradio" aria-checked="false">team-tuned-mini<span class="k" style="font-family:var(--sans)">Added in settings</span></div></div>') % top


new_html['textgen-list'] = frame(
    'textgen-list', 'Settings · Threads: text generators', 'Planned',
    TG_NOTE + 'Here the project scope is orbyn-engineering: Codex has a choice set for this project (the row’s layers icon, as on the other scoped rows; the read’s project.chosen), Claude Code is on Automatic and resolves through Title model (reason legacy, so the line says so), '
    'and Cursor lists no small model, so nothing resolves in this read and the line says the thread’s own model writes (a thread’s model is the last step of the order). The control is a menu of the engine’s listed models plus Automatic. '
    'The rows below Text generators on the Threads page (snooze presets and the rest) are unchanged and not drawn. ' + TG_SRC,
    full_stage(group(rows([R_CLAUDE_LEGACY, R_CODEX_CHOSEN, R_CURSOR_THREAD]))))
new_html['textgen-default'] = frame(
    'textgen-default', 'Settings · Threads: text generators, nothing chosen', 'Planned',
    TG_NOTE + 'The default: no per-engine choice anywhere and Title model empty, so Title model reads Not set and every row reads Automatic and says what that resolves to and why (the read’s resolved and reason: small for the engine’s own small model, nothing for Cursor). No icon on a row with no value of its own. ' + TG_SRC,
    full_stage(group(rows([R_CLAUDE_SMALL, R_CODEX_SMALL, R_CURSOR_THREAD])), unset=True))
new_html['textgen-picker'] = frame(
    'textgen-picker', 'Settings · Threads: choosing a text generator model', 'Planned',
    TG_NOTE + 'The menu on the Codex row: Automatic first, with the model it resolves to on its right, then the models the engine’s catalog returned (the read returns up to 200 per engine; a longer list scrolls inside the menu), the selected one ticked. '
    'A model the engine marks as its default carries Default; a model added in Settings rather than reported by the engine carries Added in settings (the read’s is_default and custom). Picking a model saves at once to the scope the bar names, through the ordinary preferences write '
    '(PUT /api/preferences, or the project’s preferences route when a project is the scope); there is no write route of its own. ' + TG_SRC,
    full_stage(group(rows([R_CLAUDE_LEGACY, ('Codex', 'GPT-5.2 Codex', 'Your choice', INH_PROJECT), R_CURSOR_THREAD])), menu_html(340)))
new_html['textgen-no-models'] = frame(
    'textgen-no-models', 'Settings · Threads: an engine with no model list', 'Planned',
    TG_NOTE + 'An engine whose model listing failed or came back empty: the service does not report this as an error (a failed listing is an empty list), so the page shows no error either. The row has nothing to choose from, so its control is off and the line says the thread’s own model writes. '
    'Open question: should the control stay off, or take a typed model id (the write accepts any plain id for an engine that has not listed)? ' + TG_SRC,
    full_stage(group(rows([R_CLAUDE_LEGACY, R_CODEX_CHOSEN, R_OPENCODE]))))
new_html['textgen-empty'] = frame(
    'textgen-empty', 'Settings · Threads: text generators, no engines', 'Planned',
    TG_NOTE + 'The read lists every known engine that is not turned off for the scope, so it can come back with no engine at all (every engine off for this project, or none known). The group shows one line and a way to the page where engines are turned on. The sentence and the button are proposed copy. ' + TG_SRC,
    full_stage(group('<div class="empty" style="flex:none;justify-content:flex-start;padding:12px 0"><h4 style="font-size:14px">No engine is on for this project</h4>'
                     '<p>Titles and commit text need one. Turn an engine on in Providers.</p>%s</div>' % ghost('Open Providers'))))
new_html['textgen-loading'] = frame(
    'textgen-loading', 'Settings · Threads: text generators, loading', 'Planned',
    TG_NOTE + 'While the read is out the group heading stays and its rows are skeletons, as on the other Settings pages that load (the Loading state: nothing shows until 400 ms have passed). ' + TG_SRC,
    full_stage('<div class="grp" style="padding:18px 0 4px">Text generators</div><div class="pa-cap" style="padding:0 0 8px">%s</div>' % HELP
               + ''.join('<div class="srow"><div class="lab2"><span class="skel" style="width:%d%%"></span><span class="skel" style="width:%d%%"></span></div></div>' % (a, b) for a, b in ((22, 46), (18, 58), (24, 40)))))
new_html['textgen-error'] = frame(
    'textgen-error', 'Settings · Threads: text generators, the read failed', 'Planned',
    TG_NOTE + 'When the read fails the group shows the page’s error state with Retry (the same one the Threads page draws for its own settings, “Couldn’t load thread settings”): the title is proposed copy, and a network failure reads “Check that the Orbyn service is running.” as everywhere else; '
    'any other failure shows the service’s own message with Details. Title model and the rest of the page stay usable. ' + TG_SRC,
    full_stage('<div class="grp" style="padding:18px 0 4px">Text generators</div><div class="banner err" style="margin:6px 0"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>'
               '<div><b style="font-weight:500">Couldn’t load text generators</b><br>Check that the Orbyn service is running.</div><div class="end">%s</div></div>'
               % ghost('<svg class="ic sm"><use href="#i-refresh"/></svg>Retry')))
new_html['textgen-save-refused'] = frame(
    'textgen-save-refused', 'Settings · Threads: a model the engine does not list', 'Planned',
    TG_NOTE + 'The write checks a choice against the engine’s own list once the engine has listed, and refuses one it does not offer with a 400 whose message is the service’s: “Codex does not list &lt;model&gt; as a model.” '
    'The page shows that message under the row, as a field error, and the row keeps its last saved choice. This can only follow a list that changed since the page read it. Open question: does the row reload the list after a refusal? ' + TG_SRC,
    full_stage(group(rows([R_CLAUDE_LEGACY]) + tg_row('Codex', 'Your choice', select('GPT-5.2 Codex'), INH_PROJECT)
                     + '<div class="status" style="color:var(--red);padding:6px 0 10px;white-space:normal">%sCodex does not list gpt-5.2-codex-max as a model.</div>' % ALERT
                     + rows([R_CURSOR_THREAD]))))
new_html['textgen-narrow'] = frame(
    'textgen-narrow', 'Settings · Threads: text generators in a narrow window', 'Planned',
    TG_NOTE + 'In a 560 px window the settings list folds into the row of names under the search field, as on the other Settings pages. Each row keeps its text and its control on one line and a longer sentence wraps inside its column; nothing is cut and the page does not scroll sideways. ' + TG_SRC,
    narrow_stage(group(rows([R_CLAUDE_LEGACY, R_CODEX_CHOSEN, R_CURSOR_THREAD], True))))

assert len(new_html) == 12
for sid in NEW:
    h = new_html[sid]
    assert h.count('<div') == h.count('</div>') and h.count('<span') == h.count('</span>') and h.count('<main') == h.count('</main>'), sid
    assert not re.search(r'<(id|model)>', h), sid   # a bare placeholder in a caption would parse as a tag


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


for after, sids in (('thread-empty', NF), ('s-x-threads-titles', TG)):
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
for sid in NEW:
    s = sec(out, sid).group(0)
    assert s.count('<div') == s.count('</div>') and s.count('<span') == s.count('</span>'), sid
    assert ('href="#%s"' % sid) in out
    if sid in TG:
        assert 'sbb-label">Planned</span>' in s and TOC[sid].endswith('(Planned)') and 'Planned, not built' in s and 'Source: GET /api/text-generators' in s, sid
    else:
        assert 'sbb-label">Beta</span>' in s and 'Beta. ' in s and not TOC[sid].endswith('(Planned)') and 'Source: web/src/app/shell/routes.tsx' in s, sid
    assert 'After the beta' not in s, sid
check = out
for sid in NEW:
    check = check.replace('\n' + sec(check, sid).group(0), '', 1)
    check = check.replace(link(sid), '', 1)
check = check.replace('%d screens' % (n_before + len(NEW)), '%d screens' % n_before, 1)
assert check == src, 'bytes outside the new frames changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d frames added' % (OUT, len(NEW)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d frames added' % len(NEW))
