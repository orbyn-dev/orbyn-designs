#!/usr/bin/env python3
"""Engineer, pass 224: the Browser start page's server wording, drawn as the app now draws it.

Read against the app (origin/main 931d17153, via git show only; StartView.tsx and StartView.test.tsx
"says servers running when the tab opened are listed, and never says automatically" and
"with servers listed, drops the empty sentence and adds the one line under the list").

  engineer-designs.html, 6 changed frames:
    x-browser-start          the bare start page: the long line, quoted in the caption; the R13 sentence goes;
                             x-browser-empty, drawn earlier, becomes the same screen.
    x-browser-start-recent   no servers: the long line; the R13 sentence goes.
    x-browser-start-servers  servers listed: the short line, the Local servers list as it is, then the one line
                             under the list; both R13 sentences go.
    x-browser-start-profile  no servers: the long line; the R13 sentence goes. Stays Planned.
    x-browser-start-private  no servers: the long line; the R13 sentence goes. Stays Planned.
    x-browser-empty          redrawn as the bare start page, the identical stage as x-browser-start, titled
                             "Browser: no page open, as built" and labelled Beta.
  Table of contents: x-browser-empty's one entry becomes its new title, with Beta.

Idempotent: does nothing once the pin "Pass 224 (app origin/main 931d17153)" is in engineer-designs.html.
--out-eng PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the changed sections and the table of contents identical; ids and order of
existing sections stable.

Note on the word "automatically": the old sentence is removed everywhere. The word remains once inside an
x-browser section, in the x-browser-empty caption, because the app's test title that the caption must quote
contains it ("... and never says automatically"). No x-browser frame picture contains it.
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
P_ENG = os.path.join(ART, 'engineer-designs.html')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


E = open(P_ENG, encoding='utf-8').read()
PIN = 'Pass 224 (app origin/main 931d17153)'
if PIN in E:
    print('already applied: nothing to do')
    sys.exit(0)


def sub1(s, old, new):
    assert s.count(old) == 1, (old[:140], s.count(old))
    return s.replace(old, new)


def subn(s, old, new, n):
    assert s.count(old) == n, (old[:140], s.count(old), n)
    return s.replace(old, new)


S = {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', E, re.S)}
TOC = re.search(r'<nav class="toc".*?</nav>', E, re.S).group(0)
NOT_RUN = 'Read from the source with git show; the app was not run.'

OLD = 'Type a URL above, or run a dev script. Browser-ready localhost servers will show up here automatically.'
SHORT = 'Type a URL above, or run a dev script.'
LONG = 'Type a URL above, or run a dev script. Browser-ready localhost servers running when you open this tab are listed here.'
LISTED = 'Listed when this tab opened. Open a new tab to look again.'
COPY = 'Copy under review: the list is read once on open (R13).'
VIEW_R13 = 'The list is read once when the view opens (R13), so a server that starts later does not appear until the view is opened again; that is why the sentence is under review.'
P_STYLE = 'style="margin:0;font-size:12.5px"'


def caption_of(s):
    return re.search(r'<p>.*?</p>', s, re.S)


def with_pin(s):
    cap = caption_of(s)
    p = cap.group(0)
    assert p.startswith('<p>') and p.endswith('</p>'), p[:60]
    return s[:cap.start()] + p[:-len('</p>')].rstrip() + ' ' + PIN + '.</p>' + s[cap.end():]


# ------------------------------------------------------------------------------------------------ the five built frames
CHANGED = {}

# 1. the bare start page: both the caption's quoted line and the stage's paragraph take the long line
s = S['x-browser-start']
s = subn(s, OLD, LONG, 2)
s = sub1(s, ' ' + COPY, '')
s = sub1(s, 'x-browser-empty, drawn earlier, is a design the app does not draw: it has a globe, “No page open” and a Start npm run dev card, and the app has none of them.',
         'x-browser-empty shows the same screen.')
s = sub1(s, 'No test asserts the sentence under the heading.',
         'StartView.test.tsx covers the sentence in this bare state and its shorter form once a server is listed.')
s = with_pin(s)
CHANGED['x-browser-start'] = s

# 2. recent pages, no servers: the long line
s = S['x-browser-start-recent']
s = sub1(s, OLD, LONG)
s = sub1(s, ' ' + COPY, '')
s = with_pin(s)
CHANGED['x-browser-start-recent'] = s

# 3. servers listed: the short line, the list as it is, then the muted line under it
s = S['x-browser-start-servers']
s = sub1(s, OLD, SHORT)
s = sub1(s, ' ' + COPY, '')
s = sub1(s, VIEW_R13 + ' Tests: web/e2e/real/workflows.spec.ts',
         'The line under the list says the list is the one read when the tab opened; a server that starts later appears after a new tab is opened. '
         'Tests: StartView.test.tsx “with servers listed, drops the empty sentence and adds the one line under the list”; web/e2e/real/workflows.spec.ts')
assert s.count('<ul aria-label="Local servers"') == 1
_i = s.index('<ul aria-label="Local servers"')
_j = s.index('</ul>', _i) + len('</ul>')
assert s[_i:_j].count('<li ') == 3
assert LISTED not in s
s = s[:_j] + '<p %s>%s</p>' % (P_STYLE, LISTED) + s[_j:]
s = with_pin(s)
CHANGED['x-browser-start-servers'] = s

# 4 and 5. profile choice and private tab, no servers: the long line; both stay Planned
for _sid in ['x-browser-start-profile', 'x-browser-start-private']:
    s = S[_sid]
    s = sub1(s, OLD, LONG)
    s = sub1(s, ' ' + COPY, '')
    s = with_pin(s)
    CHANGED[_sid] = s

# 6. x-browser-empty is the bare start picture, once more, under its old id
START = CHANGED['x-browser-start']
STAGE = START[START.index('<div class="stage">'):START.rindex('</section>')]
assert STAGE.startswith('<div class="stage">') and STAGE.endswith('</div>')
EMPTY_TITLE = 'Browser: no page open, as built'
EMPTY_CAP = ('Beta. The Browser panel with no page open and nothing listed: the same screen as x-browser-start, kept under this id so existing links stay valid. '
             'The heading “No preview yet”, the line “' + LONG + '” and nothing else. '
             'Tests: StartView.test.tsx “says servers running when the tab opened are listed, and never says automatically”. '
             'App: orbyn-engineering #1957.')
EMPTY = ('<section id="x-browser-empty"><h2>%s<span class="sbb-label">Beta</span></h2><p>%s %s %s.</p>%s</section>'
         % (EMPTY_TITLE, EMPTY_CAP, NOT_RUN, PIN, STAGE))
assert EMPTY.count('<section id="x-browser-empty">') == 1
assert EMPTY.count('sbb-label">Beta') == 1
assert EMPTY.count(PIN) == 1
assert 'No page open' not in EMPTY
assert 'Start npm run dev' not in EMPTY
assert 'Preview the dev server and let the agent click through it.' not in EMPTY
CHANGED['x-browser-empty'] = EMPTY

# ------------------------------------------------------------------------------------------------ table of contents
TOC_OLD = '<a href="#x-browser-empty">Browser: no page open</a>'
TOC_NEW = '<a href="#x-browser-empty">Browser: no page open, as built (Beta)</a>'
assert TOC.count(TOC_OLD) == 1, TOC.count(TOC_OLD)
toc = TOC.replace(TOC_OLD, TOC_NEW)

# ------------------------------------------------------------------------------------------------ assemble the file
out_e = E
for sid, new in CHANGED.items():
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), out_e, re.S)
    assert m, sid
    out_e = out_e[:m.start()] + new + out_e[m.end():]
assert out_e.count(TOC) == 1
out_e = out_e.replace(TOC, toc)


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack, self.bad = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.bad.append(('extra', tag))
        elif self.stack[-1] != tag:
            self.bad.append(('mismatch', tag, self.stack[-1]))
        else:
            self.stack.pop()


def imbalance(text):
    p = Balance()
    p.feed(text)
    p.close()
    return len(p.bad), len(p.stack)


def sections(text):
    return {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', text, re.S)}


def outside(text):
    text = re.sub(r'<nav class="toc".*?</nav>', '', text, flags=re.S)
    return re.sub(r'\s+', '', re.sub(r'<section id="[^"]+">.*?</section>', '', text, flags=re.S))


a, b = sections(E), sections(out_e)
assert imbalance(out_e) == imbalance(E) == (0, 0), (imbalance(out_e), imbalance(E))
assert set(a) == set(b), 'a section id changed'
assert [i for i in b if i in a] == list(a), 'order of existing sections changed'
assert sorted(i for i in a if a[i] != b[i]) == sorted(CHANGED), sorted(i for i in a if a[i] != b[i])
assert outside(E) == outside(out_e), 'bytes outside the changed sections and the table of contents differ'
new_toc = re.search(r'<nav class="toc".*?</nav>', out_e, re.S).group(0)
assert new_toc == toc
assert new_toc.count(TOC_NEW) == 1
assert new_toc.replace(TOC_NEW, TOC_OLD) == TOC, 'the table of contents changed beyond the one entry'

LABELS = {'x-browser-start': 'Beta', 'x-browser-start-recent': 'Beta', 'x-browser-start-servers': 'Beta',
          'x-browser-start-profile': 'Planned', 'x-browser-start-private': 'Planned', 'x-browser-empty': 'Beta'}
for sid, label in LABELS.items():
    sec = b[sid]
    assert imbalance(sec) == (0, 0), sid
    assert sec.count(PIN) == 1, sid
    assert sec.count(' id="') == 1, sid
    assert re.findall(r'sbb-label">([^<]*)', sec) == [label], (sid, re.findall(r'sbb-label">([^<]*)', sec))
    assert sec.count('R13') == 0, (sid, 'R13')
    assert sec.count(OLD) == 0, (sid, 'old sentence')
    assert sec.count(COPY) == 0, (sid, 'copy under review')
    cap = caption_of(sec).group(0)[len('<p>'):-len('</p>')]
    assert '<' not in cap and '>' not in cap and '—' not in cap, sid

SHORT_P = '<p %s>%s</p>' % (P_STYLE, SHORT)
LONG_P = '<p %s>%s</p>' % (P_STYLE, LONG)
LISTED_P = '<p %s>%s</p>' % (P_STYLE, LISTED)
for sid in ['x-browser-start', 'x-browser-start-recent']:
    assert b[sid].count(LONG_P) == 1 and b[sid].count(LISTED_P) == 0, sid
for sid in ['x-browser-start-profile', 'x-browser-start-private']:
    assert b[sid].count(LONG_P) == 1 and b[sid].count(LISTED_P) == 0, sid
assert b['x-browser-start-servers'].count(SHORT_P) == 1
assert b['x-browser-start-servers'].count(LONG_P) == 0
# The line sits directly under the Local servers list, above Recent pages.
_s = b['x-browser-start-servers']
_l = _s.index('<ul aria-label="Local servers"')
_r = _s.index('</ul>', _l) + len('</ul>')
_p = _s.index(LISTED_P)
assert _p == _r, (_p, _r)
assert b['x-browser-start-servers'].count('<li ') == 3
# The narrow paragraph style is the one already on the other start lines: no class, no colour.
assert 'class=' not in LISTED_P and 'color:' not in LISTED_P
assert b['x-browser-start'].index('x-browser-empty shows the same screen.') > 0
assert 'x-browser-empty, drawn earlier' not in b['x-browser-start']

# x-browser-empty is x-browser-start's stage, byte for byte.
assert b['x-browser-empty'][b['x-browser-empty'].index('<div class="stage">'):b['x-browser-empty'].rindex('</section>')] == STAGE
assert b['x-browser-empty'].startswith('<section id="x-browser-empty"><h2>Browser: no page open, as built<span class="sbb-label">Beta</span></h2>')
assert 'App: orbyn-engineering #1957.' in b['x-browser-empty']

# The old sentence and R13 are gone; the test title is the only "automatically" left in an x-browser section.
assert out_e.count(OLD) == 0
XB = {sid: sec for sid, sec in b.items() if sid.startswith('x-browser')}
assert all('R13' not in sec for sec in XB.values())
AUTO = {sid: sec.count('automatically') for sid, sec in XB.items() if 'automatically' in sec}
assert AUTO == {'x-browser-empty': 1}, AUTO
for sid, sec in XB.items():
    assert 'automatically' not in sec[sec.index('<div class="stage">'):], sid
assert b['x-browser-empty'].count('and never says automatically') == 1

open(arg('--out-eng') or P_ENG, 'w', encoding='utf-8').write(out_e)
print('changed (%d): %s' % (len(CHANGED), ', '.join(CHANGED)))
print('table of contents: x-browser-empty -> %s (Beta)' % EMPTY_TITLE)
print('R13 in x-browser sections: 0')
print('automatically in x-browser sections: 1 (x-browser-empty caption, the required test title); 0 in every frame picture')
