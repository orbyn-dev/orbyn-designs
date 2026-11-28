#!/usr/bin/env python3
"""Engineer, pass 206: Reveal here on an env set's keychain value is REJECTED (reverses pass 205).

Lead ruling: the app tells the person "Orbyn never shows it again" (ValueForm.tsx hint) and draws one fixed mask by design, with no read route.
A Reveal would contradict that promise and add a secret-read route. A secret kept in the keychain is write-only to the screen: the same reason family
as the rejected Reveal on a block's output (redact-revealed, pass 203). It is not Planned.

Read against the app (origin/main 9938b23bb, 29 Nov 2026), via git fetch and git show only: web/src/features/library/ValueForm.tsx (hint "Kept in this computer's keychain.
Orbyn never shows it again, and it is not saved anywhere else."), Pages.tsx (EnvSetPage: "Not drawn (the contract has no route): Reveal here, ..."), LibraryPanel.test.tsx
(asserts no button named Reveal). The app draws no Reveal on an env value.

Changes (captions and notes only; no picture draws a Reveal control, so no picture changes):
  engineer-designs.html  workflow-env   caption: the Planned claim, the "different feature" sentence, the never-in-context sentence and the "hint changes with it" sentence
                                        are replaced by the rejection and its reason. The frame stays Beta; id, label and table-of-contents entry unchanged.
  components.html        library-rows   Secret value note: Reveal here marked rejected, with the reason.
  crew-designs.html      crew-ledger-masked  back to "The app has no Reveal control anywhere." (true again).

Idempotent: does nothing once the pin "Pass 206 (app origin/main 9938b23bb)" is in engineer-designs.html. --out-eng / --out-cmp / --out-crew PATH write there and leave the artifacts alone.
All counts asserted; bytes outside the changed sections identical; ids and order stable."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
P = {k: os.path.join(ART, k + '.html') for k in ('engineer-designs', 'components', 'crew-designs')}


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


src = {k: open(p, encoding='utf-8').read() for k, p in P.items()}
PIN = 'Pass 206 (app origin/main 9938b23bb)'
if PIN in src['engineer-designs']:
    print('already applied: nothing to do')
    sys.exit(0)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def sub1(s, old, new):
    assert s.count(old) == 1, (old[:90], s.count(old))
    return s.replace(old, new)


WHY = ('the app tells the person “Orbyn never shows it again” (the value form’s hint) and draws one fixed mask by design, with no read route. '
       'A Reveal would contradict that promise and add a route that reads a secret back out of the keychain. A secret kept in the keychain is write-only to the screen, '
       'for the same reason as the rejected Reveal on a block’s output (redact-revealed).')
OLD_ENG = ('Reveal here, which would show a saved value on this screen only, is kept and stays Planned, '
           'not built (the app draws none). This is a different feature from the rejected Reveal on a block’s output (redact-revealed): the person reads their own saved value, on their own device, at their own click, '
           'and they stored it in the keychain themselves; it is not redacted command output. The value is never in agent context, logs, audit rows or the thread. '
           'Until it is built the app says it never shows a value again (the value form’s hint), and that hint changes with it.')
NEW_ENG = ('Reveal here is rejected, not Planned: ' + WHY + ' The app draws none, and nothing replaces it: to change a saved value, use Replace value.')
OLD_CMP = ('grey mask, never revealed in the list; Reveal here (Planned, not built) shows it on screen only, to the person who saved it, at their own click: not the rejected Reveal on block output. '
           'The value is never in agent context, logs, audit rows or the thread.')
NEW_CMP = 'grey mask, never revealed, in the list or anywhere else. Reveal here is rejected: ' + WHY
OLD_CREW = 'The ledger has no Reveal control (an env set’s saved value has its own, Planned and separate, in workflow-env).'
NEW_CREW = 'The app has no Reveal control anywhere.'

out = {}
e = sec(src['engineer-designs'], 'workflow-env')
s = sub1(e.group(0), OLD_ENG, NEW_ENG)
s = sub1(s, 'Pass 205 (app origin/main 9938b23bb).</p>', 'Pass 205 (app origin/main 9938b23bb). ' + PIN + '.</p>')
out['engineer-designs'] = src['engineer-designs'][:e.start()] + s + src['engineer-designs'][e.end():]
c = sec(src['components'], 'library-rows')
out['components'] = src['components'][:c.start()] + sub1(c.group(0), OLD_CMP, NEW_CMP) + src['components'][c.end():]
k = sec(src['crew-designs'], 'crew-ledger-masked')
out['crew-designs'] = src['crew-designs'][:k.start()] + sub1(k.group(0), OLD_CREW, NEW_CREW) + src['crew-designs'][k.end():]
CH = {'engineer-designs': 'workflow-env', 'components': 'library-rows', 'crew-designs': 'crew-ledger-masked'}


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
    return re.sub(r'\s+', '', re.sub(r'<section id="[^"]+">.*?</section>', '', text, flags=re.S))


for k in P:
    assert imbalance(out[k]) == imbalance(src[k]), (k, imbalance(out[k]), imbalance(src[k]))  # these files are not clean for html.parser; not worse
    a, b = sections(src[k]), sections(out[k])
    assert list(a) == list(b), k
    assert [i for i in a if a[i] != b[i]] == [CH[k]], k
    assert outside(src[k]) == outside(out[k]), k
assert imbalance(out['engineer-designs']) == (0, 0)
for k2, i2 in (('engineer-designs', 'workflow-env'), ('components', 'library-rows')):
    t = sections(out[k2])[i2]
    assert 'Planned' not in re.sub(r'<svg.*?</svg>', '', t, flags=re.S) or k2 == 'engineer-designs', k2
    assert 'rejected' in t and 'never shows it again' in t
w = sections(out['engineer-designs'])['workflow-env']
cap = re.search(r'<p>.*?</p>', w, re.S).group(0)
assert 'stays Planned' not in cap and 'kept and' not in cap and 'read route' in cap and 'Reveal here is rejected' in cap
assert 'Reveal control anywhere' in sections(out['crew-designs'])['crew-ledger-masked']
assert 'Planned' not in sections(out['components'])['library-rows']
assert re.search(r'sbb-label">Beta', sections(out['engineer-designs'])['workflow-env'])

for k, p in P.items():
    open(arg('--out-' + {'engineer-designs': 'eng', 'components': 'cmp', 'crew-designs': 'crew'}[k]) or p, 'w', encoding='utf-8').write(out[k])
print('changed: engineer-designs workflow-env, components library-rows, crew-designs crew-ledger-masked')
