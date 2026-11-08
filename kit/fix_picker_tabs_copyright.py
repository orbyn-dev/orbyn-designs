"""Engineer Designs: model picker without a glyph rail, icon-only side-panel tabs, copyright holder
(Orbyn Engineering 2 defect pass, 2026-11-09).
1 Model picker: search, provider chips with full names, list under full-name provider headings
  (new frames model-picker, model-picker-scroll-end, model-picker-narrow). No two-letter glyph rail.
2 Side-panel tab strip: every tab is an icon in a fixed 32 px slot, the active tab is a filled slot with an
  underline, the active tab's name is a header line under the strip, tooltips name the tabs, and a strip that
  runs out of room ends in a "..." menu (new frames panel-tabs-narrow, panel-tabs-overflow).
3 "© 2026 Orbyn" becomes "© 2026 Anh Dang" (LICENSE and orbyn.dev already say so).
Idempotent: does nothing if the section model-picker exists. Run from the repo root."""
import re, sys

P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="model-picker"' in s:
    sys.exit(0)

ORDER = ['Details', 'Diff', 'Files', 'Browser', 'Activity', 'Side chat', 'Tools', 'Gate', 'Review gate']
ICON = {'Details': 'i-info', 'Diff': 'i-diff', 'Files': 'i-files', 'Browser': 'i-globe', 'Activity': 'i-activity',
        'Side chat': 'i-side', 'Tools': 'i-wrench', 'Gate': 'i-gate', 'Review gate': 'i-gate'}


def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


def section(sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + len('</section>')


# ---------------------------------------------------------------- CSS
CSS = """
/* icon-only side-panel tabs in fixed 32 px slots; model picker */
.ptabs.btabs.ico{align-items:center;gap:2px;padding:4px 8px;height:auto;background:var(--bg);border-bottom:1px solid var(--line)}
.btabs.ico .ptab,.btabs.ico .ptab:not(.on),.btabs.ico .ptab.on{flex:0 0 32px;width:32px;min-width:32px;height:32px;margin:0;padding:0;gap:0;justify-content:center;border-radius:8px;background:transparent;box-shadow:none;color:var(--t3);position:relative;z-index:0;display:inline-flex;align-items:center}
.btabs.ico .ptab::before,.btabs.ico .ptab:not(.on)+.ptab:not(.on)::before{display:none}
.btabs.ico .ptab .ptl,.btabs.ico .ptab .ptx{display:none}
.btabs.ico .ptab.on{background:var(--sel);color:var(--t1)}
.btabs.ico .ptab.on::after{content:"";position:absolute;left:7px;right:7px;bottom:-4px;height:2px;border-radius:2px;background:var(--t1)}
.btabs.ico .padd,.btabs.ico .tmore{width:32px;height:32px;margin:0;border-radius:8px;display:inline-grid;place-items:center;color:var(--t3);flex:none}
.btabs.ico .tmore.on{background:var(--sel);color:var(--t1)}
.btabs.ico .end{align-self:center;margin:0 0 0 auto;display:flex;gap:2px}
.phd2{display:flex;align-items:center;height:36px;padding:0 8px 0 14px;border-bottom:1px solid var(--line);font-size:12.5px;color:var(--t1);flex:none;background:var(--main)}
.phd2 b{font-weight:600}
.phd2 .pha{margin-left:auto;display:flex;gap:2px}
.ttip{position:absolute;z-index:6;height:24px;padding:0 8px;border-radius:6px;background:var(--btn);color:var(--btnt);font-size:11.5px;display:flex;align-items:center;white-space:nowrap}
.tstage{display:flex;gap:28px;align-items:flex-start;flex-wrap:wrap;width:auto;height:auto;padding:28px;background:var(--bg)}
.tcol{display:flex;flex-direction:column;gap:8px}
.tcol .cap{font-size:12px;color:var(--t3)}
.tpanel{position:relative;height:250px;background:var(--main);border:1px solid var(--line);border-radius:12px;display:flex;flex-direction:column;overflow:visible}
.tpanel .ptabs{border-radius:12px 12px 0 0}
.tpanel .tbody{flex:1;min-height:0;overflow:hidden;padding:6px 6px;border-radius:0 0 12px 12px}
.tpanel .tbody .file{display:flex;align-items:center;gap:8px;height:30px;padding:0 8px;border-radius:8px;color:var(--t2);font-size:12.5px}
.tpanel .tbody .file.on{background:var(--sel);color:var(--t1)}
.tpanel .menu{right:10px;top:48px;width:190px}
.mpick{padding:0;width:380px;overflow:hidden;gap:0}
.mps{display:flex;align-items:center;gap:8px;height:36px;margin:8px 8px 6px;padding:0 10px;border-radius:9px;background:var(--raise);color:var(--t3);font-size:12.5px}
.mpc{display:flex;gap:6px;padding:0 8px 8px;overflow:hidden;white-space:nowrap;position:relative}
.mpc .mc{display:inline-flex;align-items:center;height:26px;padding:0 10px;border-radius:13px;font-size:12px;color:var(--t2);box-shadow:0 0 0 1px var(--line2);flex:none}
.mpc .mc.on{background:var(--sel);color:var(--t1)}
.mpc.fade::after{content:"";position:absolute;right:0;top:0;bottom:8px;width:36px;background:linear-gradient(90deg,transparent,var(--main))}
.mpl{position:relative;height:300px;overflow:hidden;padding:0 5px;display:flex;flex-direction:column;border-top:1px solid var(--line)}
.mpl.end{justify-content:flex-end;padding-bottom:8px}
.mpl.top::after{content:"";position:absolute;left:0;right:0;bottom:0;height:34px;background:linear-gradient(transparent,var(--main));pointer-events:none}
.mpl.end::before{content:"";position:absolute;left:0;right:0;top:0;height:30px;background:linear-gradient(var(--main),transparent);pointer-events:none;z-index:1}
.mpl .sb{position:absolute;right:2px;width:4px;border-radius:2px;background:var(--line2)}
.mpr{display:flex;align-items:center;gap:10px;min-height:44px;padding:0 9px;border-radius:8px;color:var(--t2);flex:none}
.mpr.on{background:var(--sel);color:var(--t1)}
.mpr .mtx{display:flex;flex-direction:column;gap:1px;min-width:0;flex:1}
.mpr .mtx b{font-weight:500;font-size:12.5px}
.mpr .mtx small{font-size:11.5px;color:var(--t3);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.mph{font-size:11px;color:var(--t3);padding:10px 9px 3px;flex:none}
"""
s = s.replace('</style>', CSS + '</style>', 1)

# ---------------------------------------------------------------- 2 tab strips
TAB = re.compile(r'<span class="ptab( on)?">(<svg[^>]*>.*?</svg>)<span class="ptl">([^<]*)</span>'
                 r'<span class="ptx"[^>]*><svg[^>]*>.*?</svg></span></span>', re.S)
STRIP = re.compile(r'<div class="ptabs btabs">(.*?)</div>', re.S)


def header(name):
    return ('<div class="phd2"><b>%s</b><span class="pha"><span class="icb" role="button" aria-label="Tab menu" '
            'title="Tab menu">%s</span></span></div>' % (name, svg('i-more')))


def rebuild(m):
    inner = m.group(1)
    tabs = [(t.group(3), bool(t.group(1)), t.group(2)) for t in TAB.finditer(inner)]
    rest = TAB.sub('', inner)
    tabs.sort(key=lambda t: ORDER.index(t[0]) if t[0] in ORDER else 99)
    out = '<div class="ptabs btabs ico" role="tablist" aria-label="Panel tabs">'
    active = None
    for name, on, icon in tabs:
        if on:
            active = name
        out += ('<span class="ptab%s" role="tab" tabindex="0" aria-selected="%s" aria-label="%s" title="%s">%s</span>'
                % (' on' if on else '', 'true' if on else 'false', name, name, icon))
    out += rest + '</div>'
    if active:
        out += header(active)
    return out


n_strips = len(STRIP.findall(s))
s = STRIP.sub(rebuild, s)

# description of the tab strip
s = s.replace('with browser-style tabs you can close, reopen from + and reorder: Browser, Diff, Files, Activity and Side chat.',
              'with icon tabs in fixed slots (hover or focus a tab for its name; the active tab’s name is shown on a line under the strip, with its ⋯ menu for Close tab), reopened from +: Details, Diff, Files, Browser, Activity, Side chat and Tools.', 1)


# the header line under the strip is 36 px taller than the old strip: four frames that were full to the bottom get
# a taller window so nothing is cut off
GROW = {'thread-tools': 700 + 27 + 6, 'thread-tools-problem': 700 + 13 + 6, 'thread-tools-codex': 700 + 38 + 6,
        'thread-details-reading': 700 + 36 + 6}
for sid, h in GROW.items():
    a, b = section(sid)
    t_ = s[a:b]
    m_ = re.search(r'<div class="app([^"]*)"( style="([^"]*)")?', t_)
    assert m_, sid
    st = 'height:%dpx' % h
    if m_.group(2):
        new = '<div class="app%s" style="%s;%s"' % (m_.group(1), m_.group(3), st)
    else:
        new = '<div class="app%s" style="%s"' % (m_.group(1), st)
    s = s[:a] + t_[:m_.start()] + new + t_[m_.end():] + s[b:]

# ---------------------------------------------------------------- new tab frames


def strip_html(visible, active, more=False, more_on=False):
    h = '<div class="ptabs btabs ico" role="tablist" aria-label="Panel tabs">'
    for n in visible:
        on = n == active
        h += ('<span class="ptab%s" role="tab" tabindex="0" aria-selected="%s" aria-label="%s" title="%s">%s</span>'
              % (' on' if on else '', 'true' if on else 'false', n, n, svg(ICON[n])))
    if more:
        h += ('<span class="tmore%s" role="button" aria-haspopup="menu" aria-expanded="%s" aria-label="More tabs" '
              'title="More tabs">%s</span>' % (' on' if more_on else '', 'true' if more_on else 'false', svg('i-more')))
    h += '<span class="padd" aria-label="Open a tab" title="Open a tab">%s</span>' % svg('i-plus')
    h += ('<span class="end"><span class="icb" role="button" aria-label="Maximise panel" title="Maximise panel">%s</span>'
          '<span class="icb" role="button" aria-label="Close side panel" title="Close side panel">%s</span></span></div>'
          % (svg('i-max'), svg('i-x')))
    return h


def tbody():
    return ('<div class="tbody"><div class="file on">%s<span class="nm">auth/redirect.ts</span></div>'
            '<div class="file">%s<span class="nm">auth/redirect.test.ts</span></div>'
            '<div class="file">%s<span class="nm">auth/session.ts</span></div>'
            '<div class="file">%s<span class="nm">README.md</span></div></div>'
            % (svg('i-diff'), svg('i-diff'), svg('i-diff'), svg('i-diff')))


def panel(width, strip, name, extra='', cap=''):
    return ('<div class="tcol"><div class="cap">%s</div><div class="tpanel" style="width:%dpx">%s%s%s%s</div></div>'
            % (cap, width, strip, header(name), tbody(), extra))


ALL = ['Details', 'Diff', 'Files', 'Browser', 'Activity', 'Side chat', 'Tools']
tip = '<span class="ttip" style="left:82px;top:44px">Files</span>'
narrow = (
    '<section id="panel-tabs-narrow"><h2>Side panel tabs: icon slots at every width</h2>'
    '<p>Every tab is an icon in a fixed 32 px slot, at every width. Activating a tab never moves the icons: the active one gets a filled slot and an underline, and its name is on the line under the strip, with a ⋯ menu for Close tab. '
    'Hover or keyboard focus on a slot shows its name (the tooltip below). The order is always Details, Diff, Files, Browser, Activity, Side chat, Tools, then +. '
    'When the panel is too narrow for all seven, the tabs that do not fit move into a ⋯ menu at the end of the row (next frame), so the row never scrolls and never shrinks a slot.</p>'
    '<div class="stage"><div class="app tstage">'
    + panel(380, strip_html(ALL, 'Diff'), 'Diff', cap='380 px · all seven fit')
    + panel(320, strip_html(ALL[:5], 'Files', more=True), 'Files', tip, cap='320 px · five fit, two in ⋯ · hover shows the name')
    + panel(280, strip_html(ALL[:4], 'Files', more=True), 'Files', cap='280 px · four fit, three in ⋯')
    + '</div></div></section>')

overflow = (
    '<section id="panel-tabs-overflow"><h2>Side panel tabs: the ⋯ menu</h2>'
    '<p>The ⋯ menu lists the tabs that do not fit, by name with their icon. The active tab is always visible: choosing a hidden tab puts it in the last visible slot and moves that slot’s tab into the menu, so this is the one time a slot changes. '
    'Here Tools was chosen at 280 px: it took the last visible slot, Browser, Activity and Side chat are in the menu, and the line under the strip reads Tools. A press on a menu row activates that tab and closes the menu; Esc closes it and returns focus to ⋯.</p>'
    '<div class="stage"><div class="app tstage">'
    + panel(280, strip_html(['Details', 'Diff', 'Files', 'Tools'], 'Tools', more=True, more_on=True), 'Tools',
            '<div class="menu" role="menu" aria-label="More tabs">'
            '<div class="mi" role="menuitem">%s Browser</div><div class="mi" role="menuitem">%s Activity</div>'
            '<div class="mi" role="menuitem">%s Side chat</div></div>' % (svg('i-globe'), svg('i-activity'), svg('i-side')),
            cap='280 px · Tools chosen from the menu')
    + '</div></div></section>')

# ---------------------------------------------------------------- 1 model picker
PROVIDERS = [
    ('Claude Code', [('Opus 5.5', 'Deepest reasoning. Slower and uses more of your limit.'),
                     ('Sonnet 5.5', 'Balanced for everyday coding.'),
                     ('Haiku 5.5', 'Fastest, for small and clear tasks.')]),
    ('Codex', [('GPT-5.2 Codex', 'Strong at long edits across many files.'),
               ('GPT-5.2 Codex Mini', 'Quick answers and small fixes.')]),
    ('Gemini CLI', [('Gemini 3 Pro', 'A large context for reading big repositories.'),
                    ('Gemini 3 Flash', 'Fast and light.')]),
    ('OpenCode', [('Qwen3 Coder', 'From your OpenCode setup.'),
                  ('DeepSeek V3.2', 'From your OpenCode setup.')]),
]


def rows(groups, selected='Opus 5.5'):
    h = ''
    for prov, models in groups:
        h += '<div class="mph">%s</div>' % prov
        for name, note in models:
            on = name == selected
            h += ('<div class="mpr%s" role="option" aria-selected="%s"><span class="mtx"><b>%s</b><small>%s</small></span>%s</div>'
                  % (' on' if on else '', 'true' if on else 'false', name, note, svg('i-check') if on else ''))
    return h


def chips(active='All', fade=False):
    names = ['All'] + [p for p, _ in PROVIDERS]
    return ('<div class="mpc%s" role="tablist" aria-label="Provider">%s</div>'
            % (' fade' if fade else '', ''.join('<span class="mc%s" role="tab">%s</span>' % (' on' if n == active else '', n) for n in names)))


def picker(width, state, style=''):
    search = '<div class="mps">%s<span>Search models</span></div>' % svg('i-search')
    if state == 'top':
        lst = '<div class="mpl top" role="listbox" aria-label="Models">%s<span class="sb" style="top:6px;height:96px"></span></div>' % rows(PROVIDERS)
    else:
        lst = ('<div class="mpl end" role="listbox" aria-label="Models">%s<span class="sb" style="bottom:10px;height:96px"></span></div>'
               % rows(PROVIDERS[1:]))
    return ('<div class="menu mpick" role="dialog" aria-label="Choose a model" style="width:%dpx;%s">%s%s%s</div>'
            % (width, style, search, chips(fade=width < 340), lst))


a, b = section('composer-menus')
base = s[a:b]
base = re.sub(r' id="[^"]*"', '', base)
head, tail = base.split('<div class="menu"', 1)
tail_end = tail[tail.rindex('</div></main>'):]
head = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>@@T@@</h2><p>@@P@@</p>', head, count=1, flags=re.S)
head = head.replace('<span class="txt">/co</span>', '<span class="phd">Ask anything, @ to add files, / for commands</span>')


def picker_frame(sid, title, para, state):
    h = head.replace('@@T@@', title).replace('@@P@@', para)
    h = h.replace('<section>', '<section id="%s">' % sid, 1) if '<section>' in h else '<section id="%s">%s' % (sid, h)
    return h + picker(380, state, 'left:152px;bottom:100px') + tail_end


m1 = picker_frame(
    'model-picker', 'Model picker',
    'Opens from the model pill in the composer. A search field, then one chip per provider with its full name (All first), then the models under full-name provider headings. Each row has the model name and one line saying what it is for; the current model has a check. '
    'There is no rail of two-letter provider glyphs: the names are written out, so nothing reads as cut off. Chips filter the list; typing in the search filters across all providers. The list scrolls and a soft fade at the bottom shows there is more. Model names are examples.',
    'top')
m2 = picker_frame(
    'model-picker-scroll-end', 'Model picker, end of the list',
    'The list scrolled to its end: the last row is fully visible with 8 px of room under it, the bottom fade is gone, and a fade at the top shows there is more above. The scrollbar thumb sits at the bottom.',
    'end')

# narrow: just the composer pills row and the picker at 300 px
narrow_pick = (
    '<section id="model-picker-narrow"><h2>Model picker, narrow window</h2>'
    '<p>In a narrow window the picker is 300 px wide. The chips stay on one row and scroll sideways, with a fade at the right edge where they continue; the last chip is cut by the fade rather than wrapping. Rows keep their name and one-line note, and the note is shortened with an ellipsis if it does not fit.</p>'
    '<div class="stage"><div class="app tstage" style="min-height:420px"><div class="tcol"><div class="cap">300 px</div>'
    + picker(300, 'top', 'position:relative') + '</div></div></div></section>')

new_tabs = narrow + overflow
new_pick = m1 + m2 + narrow_pick

# insert tab frames at the head of "Side panel, every state"; picker frames after the composer menus
marker = '<p class="group-h">Side panel, every state</p>'
assert marker in s
s = s.replace(marker, marker + new_tabs, 1)
a, b = section('composer-menus-engine')
s = s[:b] + new_pick + s[b:]

# ---------------------------------------------------------------- 3 copyright
s = s.replace('© 2026 Orbyn<', '© 2026 Anh Dang<')
s = s.replace('© 2026 Orbyn', '© 2026 Anh Dang')

# ---------------------------------------------------------------- nav and count
m = re.search(r'<a href="#composer-menus">[^<]*</a>', s)
s = s[:m.end()] + ('<a href="#model-picker">Model picker</a><a href="#model-picker-scroll-end">Model picker, end of the list</a>'
                   '<a href="#model-picker-narrow">Model picker, narrow window</a>') + s[m.end():]
m = re.search(r'<a href="#x-diff-empty">', s)
s = s[:m.start()] + ('<a href="#panel-tabs-narrow">Side panel tabs: icon slots at every width</a>'
                     '<a href="#panel-tabs-overflow">Side panel tabs: the ⋯ menu</a>') + s[m.start():]
s = s.replace('425 screens', '430 screens')
open(P, 'w').write(s)
print('strips rebuilt:', n_strips)
