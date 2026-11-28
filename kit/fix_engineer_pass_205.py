#!/usr/bin/env python3
"""Engineer, pass 205: Reveal here on an env set's keychain value is KEPT, Planned, with a condition.

Lead ruling: Reveal here for an environment set's saved value is a different feature from the rejected Reveal on a block's redacted output
(redact-revealed, pass 203): the person reads their own saved value, on their own device, at their own click; they stored it in the keychain, it is not
redacted command output. It stays Planned, and the frame says the value is never in agent context, logs, audit rows or the thread.

Read against the app (origin/main 9938b23bb, 29 Nov 2026), via git fetch and git show only: web/src/features/library/Pages.tsx (EnvSetPage: "Not drawn (the contract has
no route): Reveal here, plain values from the repo, Apply to a terminal"), LibraryPanel.tsx, ValueForm.tsx (hint "Kept in this computer's keychain. Orbyn never shows it again").

Changes:
  engineer-designs.html  workflow-env   caption: Reveal here is Planned, how it differs from the rejected block reveal, the never-in-context sentence (picture unchanged).
  components.html        library-rows   Secret value note: same sentence, Planned.
  crew-designs.html      crew-ledger-masked  "The app has no Reveal control anywhere" narrowed to the ledger, so it does not contradict the Planned env reveal.

Idempotent: does nothing once the pin "Pass 205 (app origin/main 9938b23bb)" is in engineer-designs.html. --out-eng / --out-cmp / --out-crew PATH write there and leave the artifacts alone.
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
PIN = 'Pass 205 (app origin/main 9938b23bb)'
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


NEVER = 'The value is never in agent context, logs, audit rows or the thread.'
DIFF = ('This is a different feature from the rejected Reveal on a block’s output (redact-revealed): the person reads their own saved value, on their own device, at their own click, '
        'and they stored it in the keychain themselves; it is not redacted command output.')

OLD_ENG = 'The page has no plain or secret kinds, no Reveal here and no Apply to a terminal: those are planned, not built.'
NEW_ENG = ('The page has no plain or secret kinds and no Apply to a terminal: those are planned, not built. Reveal here, which would show a saved value on this screen only, is kept and stays Planned, '
           'not built (the app draws none). ' + DIFF + ' ' + NEVER + ' Until it is built the app says it never shows a value again (the value form’s hint), and that hint changes with it.')
OLD_CMP = 'grey mask, never revealed in the list; Reveal here shows it on screen only'
NEW_CMP = ('grey mask, never revealed in the list; Reveal here (Planned, not built) shows it on screen only, to the person who saved it, at their own click: not the rejected Reveal on block output. ' + NEVER)
OLD_CREW = 'The app has no Reveal control anywhere.'
NEW_CREW = 'The ledger has no Reveal control (an env set’s saved value has its own, Planned and separate, in workflow-env).'

out = {}
e = sec(src['engineer-designs'], 'workflow-env')
s = sub1(e.group(0), OLD_ENG, NEW_ENG)
s = sub1(s, 'The picture’s sentence about the output is worded to match: the app’s own text (Pages.tsx) still says the values are “hidden in its output”.',
         'The picture’s sentence about the output is worded to match: the app’s own text (Pages.tsx) still says the values are “hidden in its output”. ' + PIN + '.')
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
assert NEVER in out['engineer-designs'] and NEVER in out['components'] and 'Planned' in sections(out['components'])['library-rows']
assert 'Reveal here</span>' not in out['engineer-designs'] and 'anywhere' not in sections(out['crew-designs'])['crew-ledger-masked'].split('Reveal control')[1][:5]
assert re.search(r'sbb-label">Beta', sections(out['engineer-designs'])['workflow-env'])

for k, p in P.items():
    open(arg('--out-' + {'engineer-designs': 'eng', 'components': 'cmp', 'crew-designs': 'crew'}[k]) or p, 'w', encoding='utf-8').write(out[k])
print('changed: engineer-designs workflow-env, components library-rows, crew-designs crew-ledger-masked')
