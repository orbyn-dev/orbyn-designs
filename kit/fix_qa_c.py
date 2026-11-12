"""QA slice C fixes for Planner, Notes, Studio, Motion and Account (audit/qa-shell-c.md, 2026-11-13).

  M3  Motion sidetabs: no Files tab, Diff is Changes (the strip is Browser, Changes, Tools, Activity, Side chat, +).
  M4  Notes lock: the two 440 px windows grow to 522 px so the sidebar footer is not cut off.
  M5  Studio: "Esc to stop" is in the composer row (and hidden when the composer is narrow), not absolutely placed.
  M6  Planner: the week, month, board and settings narrow frames get the same 28 px / 22 px header as the Today frame.
  M7  Planner auth cards: the passkey row wraps, "Not available yet." sits under the label inside the card.
  m1  Planner Settings: the category list starts 12 px under the 44 px bar (57 px), like Engineer and Studio.
  m5  Dark and Dim: the solid status colours follow the theme (kit/extra.css is updated too).
  m6  Notes logo-blank-state: avatar and swatches use the content colours (--c1 to --c4), not literals.
  m7  Account launcher, first-run launcher, consent and phone frames: the family marks (24 px) replace the old glyph tiles.
  m8  Planner landing: no line that implies sharing exists.
  m9  Planner narrow week: the helper line has no pixel value.
  m10 Panel headers made of .ptabs: the title sits on the 28 px slot's centre line.
  M8  "only" and "first" in product copy: the safe rewordings (the rest is listed in the PR).

Idempotent. Run from the repo root."""
import re

CHANGED = []


def rw(path, fn):
    s = open(path, encoding='utf-8').read()
    o = s
    s = fn(s)
    if s != o:
        open(path, 'w', encoding='utf-8').write(s)
        CHANGED.append(path)


def add_css(s, mark, css):
    if mark in s:
        return s
    return s.replace('</style>', mark + '\n' + css + '\n</style>', 1)


def in_section(s, sid, fn):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    if not m:
        return s
    return s[:m.start()] + fn(m.group(0)) + s[m.end():]


def sub_texts(s, table):
    for a, b in table:
        s = s.replace(a, b)
    return s


MARK = '/* QA slice C fixes (2026-11-13) */'
SOLID = ('.app[data-th="dark"],.app[data-th="dim"]{--blue-solid:var(--blue);--green-solid:var(--green);'
         '--red-solid:var(--red);--amber-solid:var(--amber)}')
PTB = '.ptabs:not(.btabs)>b{display:inline-flex;align-items:center;min-height:28px}'

# ---------------------------------------------------------------- Planner
NARROW7 = ['p-narrow-week-480', 'p-narrow-week-600', 'p-narrow-month-480', 'p-narrow-month-600',
           'p-narrow-board-480', 'p-narrow-settings-480', 'p-narrow-settings-480-list']
PLN_CSS = '''.authcard .ghost.pln-dis{height:auto;min-height:30px;padding:6px 12px;flex-wrap:wrap;row-gap:2px}
.authcard .ghost.pln-dis .pln-note{flex-basis:100%;padding-left:20px;line-height:1.4}
.split>.l{padding-top:56px}
.nw.n28x .pad{padding:6px 28px 20px}
.nw.n28x .nwbar{padding:2px 28px 8px}
.nw.n28x .nwhint{padding:0 28px 6px}
.nw.n28x .month{padding:6px 28px 16px}
.nw.n28x .nwboard{padding:6px 28px 8px;scroll-padding-left:28px}
.nw.n28x .nwtrack{margin:0 28px 14px}
''' + PTB + '\n' + SOLID

PLN_TEXT = [
    ('Make your first list', 'Make a list'),
    ('This sets the first column of your calendar and the week in Today.',
     'This sets the day your week starts on, in the calendar and in Today.'),
    ('Add the first one, or move a task here from another list.', 'Add one, or move a task here from another list.'),
    ('Pending people can’t see anything until they accept. You can change what they can do first.',
     'Pending people can’t see anything until they accept. You can change what they can do before they accept.'),
    ('Sign in with your password here first, then approve this device from one you already trust.',
     'Sign in with your password here, then approve this device from one you already trust.'),
    ('(only if two-factor is on)', '(if two-factor is on)'),
    ('This device was only just added', 'This device was just added'),
    ('Only the link is stored in Planner; the note stays in Notes, encrypted.',
     'Planner stores the link; the note stays in Notes, encrypted.'),
    ('Reminders only work while Orbyn Planner is open in a browser tab.',
     'Reminders need Orbyn Planner open in a browser tab.'),
    ('Booking pages see only free or busy from your calendars, never titles or details.',
     'Booking pages see free or busy from your calendars, never titles or details.'),
    ('Maya Chen shares only when she’s busy. You see “Busy”, never titles or details.',
     'Maya Chen shares when she’s busy, not what she’s doing. You see “Busy”, never titles or details.'),
    ('2 pages · reads only your busy times', '2 pages · reads your busy times'),
    ('Google · busy times only', 'Google · busy times'),
    ('a list is shared only with named people who also use Advanced protection.',
     'a list is shared with named people who also use Advanced protection.'),
    ('Text only, no Undo', 'Text, no Undo'),
]


def planner(s):
    s = add_css(s, MARK, PLN_CSS)
    for sid in NARROW7:
        s = in_section(s, sid, lambda t: t.replace('class="app uni has-side nw"', 'class="app uni has-side nw n28 n28x"'))
    # M7: the landing line
    s = s.replace('Plan your day, keep lists, and share them with the people you live and work with. Simple enough for anyone, from a shopping list to a product launch.',
                  'Plan your day and keep your lists. Simple enough for anyone, from a shopping list to a product launch.')
    # m9: the visible helper line has no pixel value; frame notes use one form
    s = s.replace('The full week appears when the page is 760 px wide or more.', 'The full week appears on a wider page.')
    for sid in NARROW7 + ['p-narrow-today-480', 'p-narrow-tasks-480', 'p-narrow-tasks-600', 'p-narrow-projects-480']:
        s = in_section(s, sid, lambda t: re.sub(r'\b(\d{3}) px\b', r'\1px', t))
    return sub_texts(s, PLN_TEXT)


rw('artifacts/planner-designs.html', planner)

# ---------------------------------------------------------------- Notes
NOTES_TEXT = [
    ('Write your first note, or bring in what you already have.', 'Write a note, or bring in what you already have.'),
    ('Shown only while a change is being written. Under a second, it is skipped.',
     'Shown while a change is being written; skipped if it takes under a second.'),
    ('so the last 2 edits are only in this window.', 'so the last 2 edits are in this window but not saved.'),
    ('Planner shows the note title only. The text opens in Orbyn Notes.', 'Planner shows the note title. The text opens in Orbyn Notes.'),
    ('Make your first card from a note', 'Make a card from a note'),
    ('Shown only if loading takes longer than 400 ms. Static, no shimmer.', 'Shown if loading takes longer than 400 ms. Static, no shimmer.'),
    ('Only when cards are due', 'When cards are due'),
    ('Only this note. Nothing else in your library.', 'This note. Nothing else in your library.'),
    ('It can only propose new cards.', 'It proposes new cards and changes nothing else.'),
    ('Colour and ring only, no scale', 'Colour and ring, no scale'),
    ('Shown only if loading passes 400 ms, then cross-fade to content', 'Shown if loading passes 400 ms, then cross-fade to content'),
    ('keeps the keys on your devices only, so Orbyn can’t make a link', 'keeps the keys on your devices, so Orbyn can’t make a link'),
    ('Links from Planner show only the title.', 'Links from Planner show the title.'),
    ('Desktop only', 'On desktop'),
]


def notes(s):
    s = add_css(s, MARK, PTB + '\n' + SOLID)
    s = in_section(s, 'lock', lambda t: t.replace('style="width:640px;height:440px"', 'style="width:640px;height:522px"'))
    # m6: the project avatar and swatches are content colours
    def blank(t):
        for hexv, v in [('#3b82f6', 'var(--c1)'), ('#16a34a', 'var(--c2)'), ('#a855f7', 'var(--c3)'), ('#f97316', 'var(--c4)')]:
            t = t.replace('background:' + hexv, 'background:' + v)
        return t
    s = in_section(s, 'logo-blank-state', blank)
    return sub_texts(s, NOTES_TEXT)


rw('artifacts/notes-designs.html', notes)

# ---------------------------------------------------------------- Studio
ESC_ABS = '<span class="t3" style="font-size:11.5px;position:absolute;right:56px;bottom:14px">Esc to stop</span>'
STUDIO_CSS = ('.ecomp{container-type:inline-size}\n'
              '.ecomp .esc{margin-left:auto;margin-right:6px;font-size:11.5px;color:var(--t3);white-space:nowrap}\n'
              '.ecomp .esc+.send{margin-left:0}\n'
              '@container (max-width:520px){.ecomp .esc{display:none}}\n' + SOLID)
STUDIO_TEXT = [
    ('Choose where it is installed, or install it first.', 'Choose where it is installed, or install Claude and try again.'),
    ('only colours from the project palette', 'colours from the project palette'),
    ('Change both, or only line 4?', 'Change both, or just line 4?'),
    ('>Line 4 only<', '>Just line 4<'),
    ('waits for the first export', 'waits for the current export'),
    ('First 210 characters show before “more”.', 'The opening 210 characters show before “more”.'),
    ('A notification, only while Studio is closed or in the background', 'A notification when Studio is closed or in the background'),
    ('Each app sees only what you allow. Every access', 'Each app sees what you allow, nothing more. Every access'),
]


def studio(s):
    s = add_css(s, MARK, STUDIO_CSS)
    while ESC_ABS in s:
        i = s.index(ESC_ABS)
        s = s[:i] + s[i + len(ESC_ABS):]
        j = s.index('<span class="send"', i)
        s = s[:j] + '<span class="esc">Esc to stop</span>' + s[j:]
    return sub_texts(s, STUDIO_TEXT)


rw('artifacts/studio-designs.html', studio)

# ---------------------------------------------------------------- Motion
MOTION_TEXT = [
    ('Spinners and skeletons appear only after this', 'Spinners and skeletons appear after this'),
    ('Tooltips, first one only', 'Tooltips, opening delay'),
    ('Only for items that arrive as a group', 'For items that arrive as a group'),
    ('Pinned apps first', 'Pinned apps at the top'),
    ('The first tooltip waits 500ms.', 'A tooltip waits 500ms.'),
    ('Reading the worker and its tests first.', 'Reading the worker and its tests.'),
    ('No, only to automatic ones.', 'No, just the automatic ones.'),
    ('Ready in 250ms: content only, no skeleton', 'Ready in 250ms: content, no skeleton'),
]
TOOLS_ROWS = ('<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg>Orbyn tools · Ready</div>'
              '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-check2"/></svg>Your MCP servers · Ready</div>'
              '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-alert"/></svg>GitHub · Needs sign-in</div>')
TREE = re.compile(r'<div class="tree">(?:<div[^>]*>(?:(?!</div>).)*</div>){3}</div>', re.S)


def sidetabs(t):
    t = t.replace('aria-label="Files" title="Files"><svg class="ic sm" aria-hidden="true"><use href="#i-files"/>',
                  'aria-label="Tools" title="Tools"><svg class="ic sm" aria-hidden="true"><use href="#i-wrench"/>')
    t = t.replace('aria-label="Diff" title="Diff"', 'aria-label="Changes" title="Changes"')
    t = t.replace('<b class="hb">Files</b>', '<b class="hb">Tools</b>').replace('<b class="hb">Diff</b>', '<b class="hb">Changes</b>')
    t = t.replace('&quot;Files&quot;', '&quot;Tools&quot;').replace('&quot;Diff&quot;', '&quot;Changes&quot;')
    t = re.sub(r'(<div class="pn pg d-fast[^"]*p2">)' + TREE.pattern, lambda m: m.group(1) + TOOLS_ROWS, t, flags=re.S)
    return t


def motion(s):
    s = add_css(s, MARK, SOLID)
    s = in_section(s, 'sidetabs', sidetabs)
    return sub_texts(s, MOTION_TEXT)


rw('artifacts/motion-designs.html', motion)

# ---------------------------------------------------------------- Account
TILE = {'ap-pl': ('', '#i-calcheck', 'planner'), 'ap-no': ('var(--c2)', '#i-note', 'notes'),
        'ap-st': ('var(--c3)', '#i-film', 'studio'), 'ap-en': ('var(--c1)', '#i-term', 'engineering')}
MARKS = {}
for key, d in [('planner', 'planner-logo'), ('notes', 'notes-logo'), ('studio', 'studio-logo'), ('engineering', 'engineering-logo')]:
    svg = open('assets/%s/symbol-24.svg' % d, encoding='utf-8').read().strip()
    svg = re.sub(r'<title>.*?</title>', '', svg)
    svg = svg.replace('<svg ', '<svg class="mk" aria-hidden="true" focusable="false" ', 1).replace(' role="img"', '')
    MARKS[key] = svg
ACC_CSS = '.appi.mkt{background:var(--raise);color:var(--t1);border-radius:9px}\n.appi.mkt .mk{width:24px;height:24px}\n' + SOLID


def launcher(t):
    for cls, (acc, icon, key) in TILE.items():
        pat = re.compile(r'<span class="appi %s" aria-hidden="true"><svg class="ic sm" aria-hidden="true"><use href="%s"/></svg></span>' % (cls, re.escape(icon)))
        st = ' style="--logo-accent:%s"' % acc if acc else ''
        t = pat.sub('<span class="appi mkt"%s aria-hidden="true">%s</span>' % (st, MARKS[key]), t)
    return t


def account(s):
    s = add_css(s, MARK, ACC_CSS)
    return launcher(s)


rw('artifacts/account-designs.html', account)

# ---------------------------------------------------------------- shared source
def extra_css(s):
    if '--blue-solid:var(--blue)' in s:
        return s
    return s + '\n/* solid status colours follow the theme (QA 2026-11-13) */\n' + SOLID + '\n'


rw('kit/extra.css', extra_css)

print('changed:', ', '.join(CHANGED) if CHANGED else 'nothing')
