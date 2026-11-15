"""Notes Designs: icon formatting toolbar, right-click menu and Markdown view for the note editor.

- Every desktop and web editor frame gets a pinned formatting toolbar under the note header
  (icons with tooltips, a text-style picker, and a Rich / Markdown view switch).
- New frames after the slash menu: format-menu (right-click menu), format-shortcuts
  (tooltips and Markdown typed as you go) and markdown-view (the note as Markdown source).
- Narrow web keeps the most used icons and folds the rest into More.

Idempotent. Run from the repo root."""
import re
import sys

P = 'artifacts/notes-designs.html'
s = open(P, encoding='utf-8').read()
if 'id="format-menu"' in s:
    sys.exit(0)

# ---------- icons ----------
ICONS = {
    'i-bold': '<path d="M7 5h6a3.5 3.5 0 0 1 0 7H7zM7 12h7a3.5 3.5 0 0 1 0 7H7z"/>',
    'i-italic': '<path d="M10 5h8M6 19h8M14 5l-4 14"/>',
    'i-strike': '<path d="M5 12h14M16 7.5C15.5 5.8 13.8 5 12 5c-2.5 0-4 1.3-4 3 0 1.3.8 2.2 2.3 2.8M8 16.5c.5 1.7 2.2 2.5 4.2 2.5 2.4 0 4-1.3 4-3.2 0-.7-.2-1.3-.6-1.8"/>',
    'i-code': '<path d="M9 7l-5 5 5 5M15 7l5 5-5 5"/>',
    'i-quote': '<path d="M5 6v12M9 8h10M9 12h10M9 16h6"/>',
    'i-listnum': '<path d="M10 6.5h10M10 12h10M10 17.5h10M4 5l1.5-1v5M4 14.5c0-1 .8-1.5 1.5-1.5s1.5.5 1.5 1.3c0 1.2-3 2.2-3 3.7h3"/>',
    'i-todo': '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    'i-undo': '<path d="M9 14L4 9l5-5M4 9h10.5a5.5 5.5 0 0 1 0 11H11"/>',
    'i-redo': '<path d="M15 14l5-5-5-5M20 9H9.5a5.5 5.5 0 0 0 0 11H13"/>',
    'i-md': '<rect x="2.5" y="5.5" width="19" height="13" rx="2.5"/><path d="M6 15V9l3 3 3-3v6M16 9v6M14 13l2 2 2-2"/>',
    'i-clipboard': '<rect x="6" y="4.5" width="12" height="16" rx="2"/><path d="M9.5 4.5h5v3h-5z"/>',
    'i-heading': '<path d="M6 5v14M18 5v14M6 12h12"/>',
}
sym = ''.join('<symbol id="%s" viewBox="0 0 24 24">%s</symbol>' % (k, v) for k, v in ICONS.items())
i = s.index('<symbol id="i-flow"')
j = s.index('</symbol>', i) + len('</symbol>')
s = s[:j] + sym + s[j:]

# ---------- css ----------
CSS = """
/* Notes formatting toolbar, right-click menu and Markdown view (2026-11-15) */
.fmt{display:flex;align-items:center;gap:2px;height:42px;padding:0 18px;border-bottom:1px solid var(--line);flex:none;min-width:0}
.fmt .icb{width:30px;height:30px;color:var(--t2)}
.fmt .icb.on{color:var(--t1)}
.fmt .fsep{width:1px;height:18px;background:var(--line2);margin:0 6px;flex:none}
.fmt .fsel{display:inline-flex;align-items:center;gap:6px;height:30px;padding:0 6px 0 9px;border-radius:8px;color:var(--t1);font-size:12.5px;white-space:nowrap;min-width:96px;justify-content:space-between}
.fmt .fsel .ic{color:var(--t3)}
.fmt .fview{margin-left:auto;display:inline-flex;gap:2px;padding:2px;border-radius:9px;background:var(--raise);font-size:12px;flex:none}
.fmt .fview span{display:inline-flex;align-items:center;gap:5px;height:26px;padding:0 9px;border-radius:7px;color:var(--t3);white-space:nowrap}
.fmt .fview span.on{background:var(--main);color:var(--t1);box-shadow:0 0 0 1px var(--line2)}
.ftip{position:absolute;z-index:6;display:inline-flex;align-items:center;gap:8px;padding:5px 8px;border-radius:7px;background:var(--t1);color:var(--main);font-size:11.5px;white-space:nowrap}
.ftip .k{font-family:var(--mono);font-size:10.5px;opacity:.75}
.mrow{display:flex;gap:2px;padding:2px 2px 3px}
.mrow .icb{width:30px;height:30px;color:var(--t2)}
.mdsrc{margin:0;font-family:var(--mono);font-size:12.5px;line-height:1.85;color:var(--t1);white-space:pre-wrap}
.mdsrc .mdm{color:var(--t3)}
.mdhint{display:flex;flex-wrap:wrap;gap:6px;align-items:center;color:var(--t3);font-size:12px}
.mdhint code{font-family:var(--mono);font-size:11px;padding:1px 6px;border-radius:5px;background:var(--raise);color:var(--t2)}
"""
k = s.index('</style>')
s = s[:k] + CSS + s[k:]

# ---------- toolbar ----------
def ic(name, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, name)

def b(name, label, on=False):
    return '<span class="icb%s" role="button" aria-label="%s">%s</span>' % (' on' if on else '', label, ic(name))

SEP = '<span class="fsep"></span>'

def toolbar(compact=False, view='rich', style_label='Text', on=(), tip=''):
    if view == 'md':
        style_label = 'Text'
    out = '<div class="fmt" role="toolbar" aria-label="Formatting"%s>' % (' style="position:relative"' if tip else '')
    out += b('i-undo', 'Undo') + b('i-redo', 'Redo') + SEP
    out += '<span class="fsel" role="button" aria-label="Text style">%s%s</span>%s' % (style_label, ic('i-down'), SEP)
    out += b('i-bold', 'Bold', 'bold' in on) + b('i-italic', 'Italic', 'italic' in on)
    if not compact:
        out += b('i-strike', 'Strikethrough') + b('i-code', 'Inline code')
    out += SEP + b('i-list', 'Bulleted list', 'list' in on) + b('i-listnum', 'Numbered list') + b('i-todo', 'To-do')
    if not compact:
        out += b('i-quote', 'Quote')
    out += SEP + b('i-link', 'Link') + b('i-note', 'Link to a note')
    if compact:
        out += b('i-more', 'More formatting')
    out += ('<span class="fview" role="group" aria-label="View"><span class="%s">%sRich</span><span class="%s">%sMarkdown</span></span>'
            % ('on' if view == 'rich' else '', '' if compact else ic('i-eye'), 'on' if view == 'md' else '', '' if compact else ic('i-md')))
    out += tip + '</div>'
    return out

KEY = '<div class="scroll"><div class="ed">'

def span(sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + len('</section>')

def add_toolbar(sid, compact=False):
    global s
    a, z = span(sid)
    sec = s[a:z]
    assert KEY in sec, sid
    sec = sec.replace(KEY, toolbar(compact=compact) + KEY)
    s = s[:a] + sec + s[z:]

# capture the clean editor frame before it changes; new frames are built from it
a, z = span('editor')
TPL = s[a:z]

for sid in ['editor', 'slash-menu', 'link-picker', 'backlinks', 'note-menu',
            'st-make-toolbar', 'st-make-popover', 'st-make-added', 'layout-desktop', 'layout-web']:
    add_toolbar(sid)
add_toolbar('layout-narrow', compact=True)

# editor frame copy
a, z = span('editor')
sec = s[a:z].replace(
    '<p>Headings, a list, to-dos, and chips that link to a Planner task and event.</p>',
    '<p>Headings, a list, to-dos, and chips that link to a Planner task and event. The formatting toolbar sits under the note header and stays put while the note scrolls: undo and redo, text style, bold, italic, strikethrough, inline code, lists, to-do, quote, link and link to a note. Each icon has a tooltip with its name and shortcut. Rich and Markdown switch the view; the note is stored as Markdown either way.</p>', 1)
s = s[:a] + sec + s[z:]

# ---------- new frames ----------
def frame(sid, title, desc, bar, ed_inner=None, after_ed='', overlay='', height=None, edit=None):
    t = TPL.replace('<section id="editor">', '<section id="%s">' % sid, 1)
    t = re.sub(r'<h2>[^<]*</h2><p>[^<]*</p>', '<h2>%s</h2><p>%s</p>' % (title, desc), t, count=1)
    if height:
        t = t.replace('<div class="app  uni has-side">', '<div class="app  uni has-side" style="height:%dpx">' % height, 1)
    t = t.replace(KEY, bar + KEY, 1)
    if edit:
        t = edit(t)
    if ed_inner is not None:
        i = t.index(KEY) + len(KEY)
        j = t.index('</div></div></div></div></main>', i)
        t = t[:i] + ed_inner + t[j:]
    if overlay:
        j = t.index('</div></main>')
        t = t[:j] + overlay + t[j:]
    return t

def mi(icon, label, k='', on=False):
    kk = '<span class="k">%s</span>' % k if k else ''
    return '<div class="mi%s" role="menuitem">%s%s%s</div>' % (' on' if on else '', ic(icon), label, kk)

MSEP = '<div class="msep"></div>'
MENU = ('<div class="menu" role="menu" aria-label="Format" style="left:300px;top:490px;width:250px">'
        '<div class="mrow">' + b('i-bold', 'Bold') + b('i-italic', 'Italic') + b('i-strike', 'Strikethrough')
        + b('i-code', 'Inline code') + b('i-link', 'Link') + '</div>' + MSEP
        + mi('i-scissors', 'Cut', '⌘X') + mi('i-copy', 'Copy', '⌘C') + mi('i-md', 'Copy as Markdown', '⇧⌘C', on=True)
        + mi('i-clipboard', 'Paste', '⌘V') + MSEP
        + '<div class="mh2">Turn into</div>'
        + mi('i-text', 'Text') + mi('i-heading', 'Heading', '#') + mi('i-heading', 'Subheading', '##')
        + mi('i-list', 'Bulleted list', '-') + mi('i-listnum', 'Numbered list', '1.') + mi('i-todo', 'To-do', '[ ]')
        + mi('i-quote', 'Quote', '&gt;') + MSEP
        + mi('i-note', 'Link to a note', '[[') + mi('i-cards', 'Make a card', 'Planned')
        + '</div>')

def sel_day2(t):
    return t.replace('Day 2: Belém by tram, pastéis de nata', 'Day 2: Belém by tram, <mark class="hl">pastéis de nata</mark>', 1)

F_MENU = frame('format-menu', 'Right-click menu',
    'Right-click in the note, or long-press on touch, for the same formatting as the toolbar: a row of quick formats, then cut, copy, copy as Markdown and paste, then Turn into for the block the cursor is in. Each block type shows the Markdown it stands for. The menu opens at the pointer and stays inside the window; Esc or a click elsewhere closes it. Make a card is Planned, like the selection toolbar.',
    toolbar(on=('list',), style_label='Bulleted list'), overlay=MENU, height=1020, edit=sel_day2)

TIP = ('<span class="ftip" role="tooltip" style="left:150px;top:40px">Bold<span class="k">⌘B</span><span class="k">**text**</span></span>')
TYPE_ED = (
    '\n<h4>Lisbon trip, May</h4>\n'
    '<div class="meta"><span class="pv"><span class="sw" style="background:var(--c1)"></span>trip</span><span>·</span><span>Edited today, 09:41</span></div>\n'
    '<p>Three nights in Alfama with Maya. Flights are booked; the rest is below.</p>\n'
    '<h5>Getting around</h5>\n'
    '<p>Tram 28 is <b style="font-weight:500;color:var(--t1)">cash only</b><span class="caret"></span></p>\n'
    '<div class="mdhint" style="margin-top:8px"><span>Markdown formats as you type:</span><code># </code><code>## </code><code>- </code><code>1. </code><code>[ ] </code><code>&gt; </code><code>**bold**</code><code>*italic*</code><code>~~strike~~</code><code>`code`</code><code>[[note]]</code></div>\n'
    '<div class="mdhint"><span>⌘Z right after puts the characters back.</span></div>\n')
F_TYPE = frame('format-shortcuts', 'Tooltips and Markdown as you type',
    'Hovering an icon shows its name, shortcut and the Markdown it writes. Typing Markdown in the Rich view formats it in place: a line that starts with # becomes a heading, - a bulleted list, 1. a numbered list, [ ] a to-do and &gt; a quote; **bold**, *italic*, ~~strike~~ and `code` format when the closing marks are typed. Undo right after puts the typed characters back. Pasted Markdown arrives formatted.',
    toolbar(on=('bold',), tip=TIP), ed_inner=TYPE_ED)

def mk(x):
    return '<span class="mdm">%s</span>' % x

MD = (mk('## ') + 'Before we go\n'
      + mk('- [x] ') + 'Book flights\n'
      + mk('- [ ] ') + 'Book a hostel in Alfama ' + mk('[[') + 'task: Book hostel in Alfama' + mk(']]') + '\n'
      + mk('- [ ] ') + 'Download offline maps\n\n'
      + mk('## ') + 'Plan\n'
      + mk('- ') + 'Day 1: Alfama, then the viewpoint at Senhora do Monte\n'
      + mk('- ') + 'Day 2: Belém by tram, ' + mk('**') + 'pastéis de nata' + mk('**') + '\n'
      + mk('- ') + 'Day 3: LX Factory, then the airport at 17:10\n\n'
      + mk('[[') + 'event: Dinner with Priya' + mk(']]') + '<span class="caret"></span>')
MD_ED = (
    '\n<h4>Lisbon trip, May</h4>\n'
    '<div class="meta"><span class="pv"><span class="sw" style="background:var(--c1)"></span>trip</span><span>·</span><span>Edited today, 09:41</span></div>\n'
    '<pre class="mdsrc">Three nights in Alfama with Maya. Flights are booked; the rest is below.\n\n' + MD + '</pre>\n')
F_MD = frame('markdown-view', 'Markdown view',
    'The same note as Markdown source, in a monospace face with the marks in a quieter colour. The title and tags stay above as note details. The toolbar keeps working and writes Markdown: Bold wraps the selection in **, a list icon adds - to the line. Planner chips appear as [[task: …]] and [[event: …]] links. Switching back to Rich shows the same note; nothing is converted or lost because the note is stored as Markdown.',
    toolbar(view='md'), ed_inner=MD_ED)

a, z = span('slash-menu')
s = s[:z] + F_MENU + F_TYPE + F_MD + s[z:]

# ---------- table of contents ----------
toc_old = '<a href="#slash-menu">Slash menu</a>'
assert toc_old in s
s = s.replace(toc_old, toc_old + '<a href="#format-menu">Right-click menu</a><a href="#format-shortcuts">Tooltips and Markdown as you type</a><a href="#markdown-view">Markdown view</a>', 1)

open(P, 'w', encoding='utf-8', newline='').write(s)
print('ok')
