#!/usr/bin/env python3
"""Run-failure and background-stopped frames follow the built app (#732, #730), pass 28 (2026-11-19).

Source: audit/live-732-730-diff.md, compared with orbyn-engineering origin/main 17a63945 (read only; the code decides):
- web/src/features/thread/items.tsx  Notice(): the failed-run card draws OctagonAlert (16) and, for the two resend failures, `.notice-actions` with ResendButton
  and no error-code pill. Stopped(): the `.stop-mark` line "Stopped when the run ended" and one `.stopped-row` per task.
- web/src/features/thread/ThreadBanners.tsx  ResendButton: `<Button small tone="quiet">` with RotateCcw (12) before the label; ThreadErrorBanner: CircleAlert (14),
  no Retry for the two resend failures (failureWantsResend).
- web/src/styles/base.css .btn (13 px, weight 500, 1px border, radius 9), .btn-small (28 px, padding 0 10px), .btn-quiet (transparent border and background).
- web/src/lib/useLayout.ts  panelOverlays: the side panel docks only from 1160 px; at 600 to 1159 it floats over the right of the thread.
- web/src/features/thread/composer/{suggestions.ts,MentionMenu.tsx,ComposerChips.tsx}, styles/composer.css  (#730): the @ menu rows (mono name with the @ in front,
  the match in weight 500, detail "Thread" for a thread row, none for a file), files first then threads, no group headings, no icons; a picked thread becomes a
  chip (MessageSquare, title, "Copy", X) above the draft and its text leaves the draft; the sent prompt starts with "Thread: [title](orbyn://thread/id)".
- crates/orbyn-core/src/conversation/composer.rs mentions(): files ranked by the match (git ls-files), threads of the same project, not this one, not archived,
  whose title contains the query.

Changes artifacts/engineer-designs.html only:
- 8 changed sections: thread-run-no-reply, thread-run-session-lost, thread-background-stopped, thread-background-stopped-many and their -narrow variants
  (Planned pills and sentences become Built; Resend and the alert icons as the app draws them; narrow frames say the app overlays the panel at 800 px).
- 1 changed section: x-chat-mention (the menu as the app draws it; what the app lacks stays in the text as Planned).
- 1 new section: x-chat-mention-thread-chip (after x-chat-mention, one TOC link), footer screen count +1.
No other byte changes. Idempotent: every edit is "old text -> new text", applied when the old text is there and counted as already done when the new one is.

Run: python3 kit/fix_engineer_run_failure_built.py
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
before = src

N_SECTIONS_BEFORE = 903
RUN = ['thread-run-no-reply', 'thread-run-session-lost']
STOP = ['thread-background-stopped', 'thread-background-stopped-many']
IDS8 = [i + s for i in RUN + STOP for s in ('', '-narrow')]
NEW_ID = 'x-chat-mention-thread-chip'
COUNT_RE = re.compile(r'\b\d+ screens, each drawn')


def span(text, sid):
    m = '<section id="%s">' % sid
    if text.count(m) != 1:
        sys.exit('section %s found %d times' % (sid, text.count(m)))
    a = text.index(m)
    return a, text.index('</section>', a) + len('</section>')


class _Depth(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.d = 0
        self.low = 0

    def handle_starttag(self, tag, attrs):
        if tag == 'div':
            self.d += 1

    def handle_endtag(self, tag):
        if tag == 'div':
            self.d -= 1
            self.low = min(self.low, self.d)


def balance(html):
    p = _Depth()
    p.feed(html)
    return p.d, p.low


applied = already = 0


def edit(sid, old, new, count=1):
    """Replace old by new inside one section; already done when new is there and old is not."""
    global src, applied, already
    a, b = span(src, sid)
    sec = src[a:b]
    if new and sec.count(new) >= 1:      # checked first: some old texts are a prefix of the new one
        already += 1
        return
    elif sec.count(old) == count:
        sec = sec.replace(old, new)
        applied += 1
    elif sec.count(old) == 0 and not new:
        already += 1
        return
    else:
        sys.exit('%s: %r found %d times' % (sid, old[:60], sec.count(old)))
    src = src[:a] + sec + src[b:]


# ---------------------------------------------------------------- icons, as the app's lucide set draws them (inline, so the page's sprite does not change)
OCTAGON = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;margin-top:2px;width:16px;height:16px;color:var(--red)">'
           '<path d="M12 16h.01"/><path d="M12 8v4"/><path d="M15.312 2a2 2 0 0 1 1.414.586l4.688 4.688A2 2 0 0 1 22 8.688v6.624a2 2 0 0 1-.586 1.414l-4.688 4.688'
           'a2 2 0 0 1-1.414.586H8.688a2 2 0 0 1-1.414-.586l-4.688-4.688A2 2 0 0 1 2 15.312V8.688a2 2 0 0 1 .586-1.414l4.688-4.688A2 2 0 0 1 8.688 2z"/></svg>')
CIRCLE = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;width:14px;height:14px;color:var(--red)">'
          '<circle cx="12" cy="12" r="10"/><path d="M12 8v4"/><path d="M12 16h.01"/></svg>')
ROTATE = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="width:12px;height:12px">'
          '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/></svg>')
MSG = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="width:12px;height:12px">'
       '<path d="M22 17a2 2 0 0 1-2 2H6.828a2 2 0 0 0-1.414.586l-2.202 2.202A.71.71 0 0 1 2 21.286V5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2z"/></svg>')
X12 = '<svg class="ic" aria-hidden="true" style="width:12px;height:12px"><use href="#i-x"/></svg>'

# ---------------------------------------------------------------- run-failure frames
OLD_ALERT_CARD = '<svg class="ic" aria-hidden="true" style="flex:none;margin-top:2px;color:var(--red)"><use href="#i-alert"/></svg>'
OLD_ALERT_LINE = '<svg class="ic sm" aria-hidden="true" style="flex:none;color:var(--red)"><use href="#i-alert"/></svg><span style="flex:1;min-width:0">'
NEW_ALERT_LINE = CIRCLE + '<span style="flex:1;min-width:0">'
OLD_RESEND = ('<span class="ghost sm" role="button" tabindex="0" aria-label="Resend"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Resend</span>'
              '<span class="st planned"><i class="sd"></i>Planned</span>')
NEW_RESEND = ('<span role="button" tabindex="0" aria-label="Resend" style="display:inline-flex;align-items:center;justify-content:center;gap:6px;height:28px;padding:0 10px;'
              'border:1px solid transparent;border-radius:9px;background:transparent;color:var(--t1);font-size:13px;font-weight:500;line-height:20px;white-space:nowrap">'
              + ROTATE + 'Resend</span>')

OLD_FAIL = ('Built today: the red failed-run notice, and the red line above the composer with the failure text, Retry and a dismiss. '
            'Planned: Resend on the failed run (it sends the person’s last message again as a new run, and is disabled while it sends). '
            'Once Resend exists, the red line drops Retry for this failure, so Resend is the one action; the line keeps the failure text and its dismiss, and the frame draws it that way. ')
NEW_FAIL = ('Built (#732): Resend on the failed run, the one action for this failure. It sends the person’s last message again as a new run and is disabled while it sends. '
            'It is a quiet small button: transparent, 28 px high, a 13 px label in weight 500, the turn-back arrow before the word, so the arrow sits 11 px in from the message text. '
            'The run card draws an octagon alert icon and the red line above the composer a circle alert icon; the red line keeps the failure text and its dismiss and has no Retry for this failure, '
            'and neither shows an error-code pill. ')
NARROW_OLD = 'side panel at its 320 px minimum, so the thread column is about 420 px.'
NARROW_NEW = ('side panel at its 320 px minimum, so the thread column is about 420 px. The app itself docks the side panel only from 1160 px; at 800 px it opens the panel '
              'as an overlay on top of the right of the thread, so the frame keeps this docked geometry to show the 420 px column.')

for base in RUN:
    for sid in (base, base + '-narrow'):
        edit(sid, OLD_FAIL, NEW_FAIL)
        edit(sid, OLD_RESEND, NEW_RESEND)
        edit(sid, OLD_ALERT_CARD, OCTAGON)
        edit(sid, OLD_ALERT_LINE, NEW_ALERT_LINE)
        if sid.endswith('-narrow'):
            edit(sid, NARROW_OLD, NARROW_NEW)

# ---------------------------------------------------------------- background-stopped frames
PILL = '<span style="margin-left:2px" class="st planned"><i class="sd"></i>Planned</span>'
OLD_BUILT = ('Built: that event, in the run’s event log only. Planned: the “Stopped when the run ended” line and its rows; '
             'the app does not show them yet, so the line carries a Planned pill. ')
NEW_BUILT = ('Built (#732): that event, and the “Stopped when the run ended” line with its rows, one row per task, in the order the engine reports them. ')
OLD_MANY = 'Built and Planned as in “Background work stopped”: the event is built, the line and rows are Planned.'
NEW_MANY = 'Built, as in “Background work stopped”: the event, the line and the rows.'
for base in STOP:
    for sid in (base, base + '-narrow'):
        edit(sid, PILL, '')
        if base == 'thread-background-stopped':
            edit(sid, OLD_BUILT, NEW_BUILT)
        else:
            edit(sid, OLD_MANY, NEW_MANY)
        if sid.endswith('-narrow'):
            edit(sid, NARROW_OLD, NARROW_NEW)

# ---------------------------------------------------------------- x-chat-mention (#730): the menu as the app draws it
THREAD_TITLE = 'Redirect loop on logout'
ROW = ('<div style="display:flex;align-items:baseline;gap:9px;min-height:30px;padding:4px 9px;border-radius:8px;color:var(--t1)%s">'
       '<span style="flex:none;font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px">%s</span>%s</div>')
DETAIL = '<span style="min-width:0;margin-left:auto;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-family:var(--mono);font-variant-ligatures:none;font-size:11.5px;color:var(--t3)">Thread</span>'


def mark(name):
    i = name.lower().index('redir')
    return '@' + name[:i] + '<b style="font-weight:500">' + name[i:i + 5] + '</b>' + name[i + 5:]


MENU_NEW = ('<div class="menu" style="left:36px;bottom:112px;width:484px;gap:0" role="listbox" aria-label="Suggestions">'
            + ROW % (';background:var(--sel)', mark('auth/redirect.ts'), '')
            + ROW % ('', mark('auth/redirect.test.ts'), '')
            + ROW % ('', mark('web/src/redirect-notice.svelte'), '')
            + ROW % ('', mark(THREAD_TITLE), DETAIL) + '</div>')
MENU_RE = re.compile(r'<div class="menu" style="left:22px;bottom:112px;width:360px">.*?</div></main>', re.S)
a, b = span(src, 'x-chat-mention')
sec = src[a:b]
m = MENU_RE.search(sec)
if m:
    old_menu = m.group(0)
    assert old_menu.count('class="mh2"') == 2 and 'Calendar feed token' in old_menu
    sec = sec[:m.start()] + MENU_NEW + '</main>' + sec[m.end():]
    applied += 1
else:
    assert MENU_NEW in sec
    already += 1
src = src[:a] + sec + src[b:]

OLD_DESC_MENTION = ('<p>Type @ to add a file, folder or thread. Recent and changed files come first; the match is marked.</p>')
NEW_DESC_MENTION = ('<p>Type @ to add a file or a thread. Built (#730): the menu lists the files that match, best match first, then the threads of the same project whose title '
                    'contains what was typed (not this thread, not archived), at most six rows in all. Each row is the name in the mono face with the @ in front and the typed match in weight 500; '
                    'a thread row says “Thread” at the right and a file row has no tag. The menu opens above the composer, inset 8 px, as wide as the composer. There are no group headings and no icons. Picking a file puts its path in the text; picking a thread '
                    'puts nothing in the text and adds a chip above it (see “@-mention: picked thread chip”). '
                    'Planned: folders, files ranked by recent and changed first, a “changed” tag on changed files, group headings (Files, Threads) and an icon on each row.</p>')
edit('x-chat-mention', OLD_DESC_MENTION, NEW_DESC_MENTION)

# ---------------------------------------------------------------- the new frame: the picked thread chip
CHIP = ('<ul aria-label="Context chips" style="display:flex;flex-wrap:wrap;gap:4px;margin:-2px 0 -4px -6px;padding:0;list-style:none">'
        '<li data-kind="thread" style="display:inline-flex;align-items:center;gap:4px;max-width:100%;height:24px;padding:0 4px 0 8px;border-radius:6px;background:var(--raise);font-size:12px;color:var(--t1)">'
        + MSG + '<span title="' + THREAD_TITLE + '" style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' + THREAD_TITLE + '</span>'
        '<span role="button" tabindex="0" aria-label="Copy thread chip" style="display:grid;place-items:center;height:16px;padding:0 2px;color:var(--t3);font-size:12px">Copy</span>'
        '<span role="button" tabindex="0" aria-label="Remove thread chip" style="display:grid;place-items:center;height:16px;padding:0 2px;color:var(--t3)">' + X12 + '</span>'
        '</li></ul>')
a, b = span(src, 'x-chat-mention')
BASE = src[a:b]
CARET = '<span style="display:inline-block;width:7px;height:14px;background:var(--t2);vertical-align:-2px;margin-left:2px"></span>'
OLD_TXT = '<div class="ecomp"><span class="txt">Also check @redir' + CARET + '</span>'
assert BASE.count(OLD_TXT) == 1
NEW_SEC = BASE.replace(OLD_TXT, '<div class="ecomp">' + CHIP + '<span class="txt">Also check ' + CARET + '</span>')
assert NEW_SEC.count(MENU_NEW) == 1
NEW_SEC = NEW_SEC.replace(MENU_NEW, '')
NEW_SEC = NEW_SEC.replace('<section id="x-chat-mention">', '<section id="%s">' % NEW_ID, 1)
h2_old = '<h2>@-mention file picker</h2>'
assert NEW_SEC.count(h2_old) == 1
NEW_SEC = NEW_SEC.replace(h2_old, '<h2>@-mention: picked thread chip</h2>')
p = re.search(r'<p>.*?</p>', NEW_SEC, re.S)
NEW_SEC = (NEW_SEC[:p.start()]
           + '<p>Built (#730): picking a thread in the @ menu does not write its title into the text. The typed “@redir” leaves the draft (here “Also check ” is left, caret after it) and a chip '
             'waits above the text in the composer: a speech-bubble icon, the thread’s title, “Copy” and a remove cross. The chip is a 24 px row, 6 px radius, in the soft chip fill, 12 px text; '
             'a long title ends in an ellipsis and the full title is its tooltip. Copy puts the chip on the clipboard for another composer (toast “Chip copied”); remove drops it. '
             'On send the message starts with “Thread: [title](orbyn://thread/id)”, then the text; the agent reads that thread on demand, and the chip leaves the composer. '
             'More than one chip adds a “Copy all” link at the end of the row.</p>'
           + NEW_SEC[p.end():])
if '<section id="%s">' % NEW_ID in src:
    a2, b2 = span(src, NEW_ID)
    if src[a2:b2] != NEW_SEC:
        src = src[:a2] + NEW_SEC + src[b2:]
        applied += 1
    else:
        already += 1
else:
    a, b = span(src, 'x-chat-mention')
    src = src[:b] + NEW_SEC + src[b:]
    applied += 1

TOC_OLD = '<a href="#x-chat-mention">@-mention file picker</a>'
TOC_NEW = '<a href="#%s">@-mention: picked thread chip</a>' % NEW_ID
assert src.count(TOC_OLD) == 1
if TOC_NEW not in src:
    src = src.replace(TOC_OLD, TOC_OLD + TOC_NEW, 1)

n_sections = src.count('<section id=')
assert len(COUNT_RE.findall(src)) == 1
src = COUNT_RE.sub('%d screens, each drawn' % n_sections, src)

# ---------------------------------------------------------------- checks
assert n_sections == N_SECTIONS_BEFORE + 1, n_sections
assert src.count('<section id="%s">' % NEW_ID) == 1 and src.count('href="#%s"' % NEW_ID) == 1
CHANGED = IDS8 + ['x-chat-mention', NEW_ID]
for sid in CHANGED:
    a, b = span(src, sid)
    d, low = balance(src[a:b])
    assert d == 0 and low == 0, (sid, d, low)
    assert 'Planned</span>' not in src[a:b] or sid == 'x-chat-mention', sid


def outside(text):
    for sid in CHANGED:
        if '<section id="%s">' % sid in text:
            a, b = span(text, sid)
            text = text[:a] + text[b:]
    text = re.sub(r'<a href="#%s">[^<]*</a>' % re.escape(NEW_ID), '', text)
    return COUNT_RE.sub('N screens, each drawn', text)


assert outside(src) == outside(before), 'bytes outside the changed and new sections changed'
for sid in IDS8:
    a, b = span(src, sid)
    assert 'Planned' not in src[a:b], sid
    assert 'Built' in src[a:b], sid
if src != before:
    open(PATH, 'w', encoding='utf-8').write(src)
    print('wrote: %d edits applied, %d already done; sections %d, footer %d screens' % (applied, already, n_sections, n_sections))
else:
    print('no change (%d edits already done)' % already)
