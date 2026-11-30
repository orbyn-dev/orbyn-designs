#!/usr/bin/env python3
"""Components pass 230: the type-scale decision is accepted (orbyn-engineering #1115).

Only the caption of the existing type-scale-pages section in artifacts/components.html
changes:
  - the opening "Planned design decision ... not built." becomes the accepted decision,
    with its three pull requests and the eye check in Light, Dark and Dim;
  - the closing sentence now says the Settings frames keep the old sizes "until the tiers
    are built." instead of "until this is accepted.";
  - the pin " Pass 230 (type scale accepted)." is appended at the very end.
The section's "Planned" status label stays (it is not built), the title and TOC entry stay,
the picture is byte-identical, and every other section is byte-identical.

Idempotent: does nothing once the pin "Pass 230 (type scale accepted)." is in the caption.
Alone: python3 kit/fix_components_pass_230.py
"""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
P_CMP = os.path.join(os.path.dirname(HERE), 'artifacts', 'components.html')
TARGET = 'type-scale-pages'
PIN = 'Pass 230 (type scale accepted)'
MARK = PIN + '.'
APPEND = ' ' + MARK

OLD1 = 'Planned design decision for orbyn-engineering #1115; not built.'
NEW1 = ('Accepted design decision for orbyn-engineering #1115 (lead, 30 Nov 2026); not built yet. '
        'It lands after #1969 (leading only), in three pull requests, one per tier, each checked by eye in Light, Dark and Dim '
        'on the pages it moves before it merges: first the 14 px and 12.5 px text to 13 px with the body line-height fixed at 19 px '
        '(not 1.45) and the body default, then 11 px to 11.5 px, then 8 px to 10 px.')
OLD2 = ('The existing Settings frames in Engineer Designs still draw the 18 px title and the quiet group label '
        'until this is accepted.')
NEW2 = ('The existing Settings frames in Engineer Designs still draw the 18 px title and the quiet group label '
        'until the tiers are built.')


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack = []
        self.bad = []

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
            self.bad.append(('mismatch', tag, self.stack[-1], self.getpos()))
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
                if self.stack:
                    self.stack.pop()
        else:
            self.stack.pop()


def check_balance(text):
    p = Balance()
    p.feed(text)
    p.close()
    assert not p.bad, p.bad[:5]
    assert not p.stack, p.stack[-10:]


def section(text):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(TARGET), text, re.S))
    assert len(ms) == 1, ('pass230: section not found once', len(ms))
    return ms[0]


def caption(block):
    ms = list(re.finditer(r'<p>(.*?)</p>', block, re.S))
    assert len(ms) == 1, ('pass230: one caption', len(ms))
    return ms[0]


def sections(text):
    return [(m.group(1), m.group(0)) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', text, re.S)]


text = open(P_CMP, encoding='utf-8').read()
assert text.count('id="type-scale-pages"') == 1, 'pass230: type-scale-pages id count'

if MARK in text:
    assert text.count(MARK) == 1, ('pass230: pin count', text.count(MARK))
    block = section(text).group(0)
    cap = caption(block).group(1)
    assert cap.endswith(APPEND), 'pass230: pin is not at the end of the caption'
    assert cap.count(NEW1) == 1 and cap.count(NEW2) == 1, 'pass230: accepted sentences missing'
    assert cap.count(OLD1) == 0 and cap.count(OLD2) == 0, 'pass230: old sentences still present'
    print('components pass 230: already applied, nothing to do')
    sys.exit(0)

assert text.count(MARK) == 0, ('pass230: pin without the full stop', text.count(MARK))
assert text.count(OLD1) >= 1 and text.count(OLD2) >= 1, 'pass230: old sentences missing'
check_balance(text)

m = section(text)
old_sec = m.group(0)
old_cap_m = caption(old_sec)
old_cap = old_cap_m.group(1)
assert old_cap.startswith(OLD1), 'pass230: first sentence is not first'
assert old_cap.count(OLD1) == 1, ('pass230: first sentence count', old_cap.count(OLD1))
assert old_cap.count(OLD2) == 1, ('pass230: closing sentence count', old_cap.count(OLD2))
assert old_cap.count('Planned') >= 1 and old_cap.count('Pass 189 (app origin/main ac3bb2eaf).') == 1, 'pass230: old caption shape'

new_cap = old_cap.replace(OLD1, NEW1, 1)
new_cap = new_cap.replace(OLD2, NEW2, 1)
assert new_cap.count(OLD1) == 0 and new_cap.count(OLD2) == 0, 'pass230: old sentences after'
assert new_cap.count(NEW1) == 1 and new_cap.count(NEW2) == 1, 'pass230: new sentences after'
assert new_cap.replace(NEW1, OLD1, 1).replace(NEW2, OLD2, 1) == old_cap, 'pass230: caption changed elsewhere'
assert new_cap.endswith('Pass 189 (app origin/main ac3bb2eaf).'), 'pass230: pass 189 pin moved'
new_cap = new_cap + APPEND
assert new_cap.endswith(APPEND) and new_cap.count(MARK) == 1 and new_cap.count(PIN) == 1, 'pass230: new pin'
assert new_cap.replace(APPEND, '', 1).replace(NEW1, OLD1, 1).replace(NEW2, OLD2, 1) == old_cap, 'pass230: caption inverse'

new_sec = old_sec[:old_cap_m.start(1)] + new_cap + old_sec[old_cap_m.end(1):]
assert new_sec != old_sec
assert new_sec.replace(new_cap, old_cap, 1) == old_sec, 'pass230: section changed outside the caption'
assert new_sec.split('</p>', 1)[1] == old_sec.split('</p>', 1)[1], 'pass230: picture changed'
assert re.search(r'<h2>.*?</h2>', new_sec, re.S).group(0) == re.search(r'<h2>.*?</h2>', old_sec, re.S).group(0), 'pass230: title changed'
assert new_sec.count('<span class="sbb-label">Planned</span>') == 1, 'pass230: status label changed'
assert new_sec.count('<p>') == 1 and new_sec.count('</p>') == 1, 'pass230: one caption tag'

new_text = text[:m.start()] + new_sec + text[m.end():]
assert new_text.count(MARK) == 1 and new_text.count(PIN) == 1, 'pass230: pin count after'
assert new_text.count(OLD1) == 0 and new_text.count(OLD2) == 0, 'pass230: old sentences in file'
assert new_text[:m.start()] == text[:m.start()] and new_text[m.start() + len(new_sec):] == text[m.end():], 'pass230: bytes outside the section changed'
check_balance(new_sec)
check_balance(new_text)

old_sections = sections(text)
new_sections = sections(new_text)
assert [i for i, _ in old_sections] == [i for i, _ in new_sections], 'pass230: section ids or order changed'
assert len(new_sections) == len(old_sections) == 26, ('pass230: section count', len(old_sections), len(new_sections))
changed = []
for (sid, before), (sid2, after) in zip(old_sections, new_sections):
    assert sid == sid2
    if sid == TARGET:
        assert after == new_sec, 'pass230: target section is not the new one'
        changed.append(sid)
    else:
        assert after == before, ('pass230: another section changed', sid)
assert changed == [TARGET], changed

toc0 = re.search(r'<nav class="toc"[^>]*>.*?</nav>', text, re.S).group(0)
toc1 = re.search(r'<nav class="toc"[^>]*>.*?</nav>', new_text, re.S).group(0)
assert toc0 == toc1, 'pass230: TOC changed'
assert toc1.count('href="#type-scale-pages"') == 1, 'pass230: TOC entry count'
assert '<a href="#type-scale-pages">Type scale: page title, section heading and body</a>' in toc1, 'pass230: TOC title changed'

open(P_CMP, 'w', encoding='utf-8').write(new_text)
print('components pass 230: type-scale-pages caption accepted (2 sentences rewritten, pin "Pass 230 (type scale accepted)." appended); 26 sections, ids and order stable, picture and every other section byte-identical')
