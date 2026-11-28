#!/usr/bin/env python3
"""Engineer, pass 220: idle-compaction-return caption states the lead's Undo ruling.

Lead ruling: Undo restores the thread exactly as it was before the summary (the earlier messages come back, the summary line goes), in one step,
and is available until the next message is sent. The caption said the Undo semantics were the Designer's proposal pending the owner; that wording
goes. The rest of the later-design proposal and the rejected "Before cache expiry" note stay as they are.

Standalone, like passes 216 to 218: edits artifacts/engineer-designs.html in place; --out-eng PATH writes there and leaves the artifact alone.
Idempotent (second run prints "already applied"); counts asserted; bytes outside the one caption sentence pair identical; ids stable."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
P_ENG = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
E = open(P_ENG, encoding='utf-8').read()

OLD = ('A proposal until the owner decides (parity I14). ')
OLD2 = ('Undo puts the earlier conversation back and the message then sends on the full thread. ')
NEW = ('The rest of this design is a proposal until the owner decides (parity I14); the Undo behaviour is ruled. ')
NEW2 = ('Undo restores the thread exactly as it was before the summary: the earlier messages come back and the summary line goes, in one step, '
        'and it stays available until the next message is sent; the message then sends on the full thread. ')
if NEW2 in E:
    print('already applied: nothing to do')
    sys.exit(0)

SEC = re.compile(r'<section id="idle-compaction-return">.*?</section>', re.S)
ids_before = re.findall(r'<section id="([^"]+)"', E)
sec = SEC.search(E).group(0)
assert len(SEC.findall(E)) == 1
for o in (OLD, OLD2):
    assert sec.count(o) == 1, (o, sec.count(o))
# the picture's own "Undo the summary" button and line are untouched
assert sec.count('aria-label="Undo the summary"') == 1
sec2 = sec.replace(OLD, NEW).replace(OLD2, NEW2)
assert 'Before cache expiry <span class="sbb-label" style="margin-left:2px">Rejected</span>' in sec2
assert 'pending the owner' not in sec2


class Bal(HTMLParser):
    VOID = {'br', 'hr', 'img', 'input', 'meta', 'link', 'path', 'circle', 'rect', 'line', 'use', 'polyline', 'polygon', 'ellipse'}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.bad = [], 0

    def handle_starttag(self, t, a):
        if t not in self.VOID:
            self.stack.append(t)

    def handle_startendtag(self, t, a):
        pass

    def handle_endtag(self, t):
        if t in self.VOID:
            return
        if self.stack and self.stack[-1] == t:
            self.stack.pop()
        else:
            self.bad += 1


def bal(h):
    p = Bal()
    p.feed(h)
    return p.bad, len(p.stack)


assert bal(sec2) == bal(sec)
out = E.replace(sec, sec2)
assert out.replace(NEW, OLD).replace(NEW2, OLD2) == E, 'bytes outside the caption changed'
assert re.findall(r'<section id="([^"]+)"', out) == ids_before
assert bal(out) == bal(E)
open(sys.argv[sys.argv.index('--out-eng') + 1] if '--out-eng' in sys.argv else P_ENG, 'w', encoding='utf-8').write(out)
print('engineer pass 220: idle-compaction-return caption updated (1 frame), ids stable')
