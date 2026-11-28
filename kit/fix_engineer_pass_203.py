#!/usr/bin/env python3
"""Engineer, pass 203: Reveal here / Hide again on a block's redacted output is REJECTED.

Lead ruling: the service redacts a block's command, working directory and output before it stores them and again before it answers
(docs/command-blocks.md, Security and Decisions 5), so the original is never kept. A Reveal would need the service to keep unredacted
secrets: a security regression. It is not "Planned" and needs no further decision; it is rejected.

Read against the app (origin/main 9938b23bb, 29 Nov 2026), via git fetch and git show only: docs/command-blocks.md (Security, Decisions 5);
a search of web/src, crates and docs for a Reveal / Hide again on a block finds none (only Reveal in Finder, and the env-set note in
web/src/features/library/Pages.tsx, which is a different feature: values kept in the keychain).

Changes:
  engineer-designs.html
    redact-revealed  label Rejected, caption says why, the picture that proposed the reveal is replaced by a note (the idiom of editor-tab-menu: "Removed");
                     the id stays, the table-of-contents entry reads "(rejected)";
    redact-block     the Reveal here button is removed from the "2 values hidden" line; its caption says there is no Reveal (rejected, redact-revealed);
    redact-chip      the Reveal here button is removed; its caption says the same.
  crew-designs.html
    crew-ledger-redaction-locked  the sentence "Reveal exists where a value was shown on your own computer, in the terminal block, and it stays local." is removed, which the picture's footer line sits beside (the picture itself keeps its own line).
Left as they are, on purpose: english-redacted ("There is no Reveal in the input"), crew-ledger-masked ("The app has no Reveal control anywhere"),
workflow-env and components.html (library-rows) mention Reveal here for an env set's keychain values, which is another feature and not part of this ruling.

Idempotent: does nothing once the pin "Pass 203 (app origin/main 9938b23bb)" is in engineer-designs.html. --out-eng PATH / --out-crew PATH write there and leave the artifacts alone.
All counts asserted; bytes outside the changed sections and the table-of-contents entry are asserted identical; ids and order are stable."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
P_ENG = os.path.join(ART, 'engineer-designs.html')
P_CREW = os.path.join(ART, 'crew-designs.html')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


eng = open(P_ENG, encoding='utf-8').read()
crew = open(P_CREW, encoding='utf-8').read()
PIN = 'Pass 203 (app origin/main 9938b23bb)'
if PIN in eng:
    print('already applied: nothing to do')
    sys.exit(0)


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def sub1(s, old, new, n=1):
    assert s.count(old) == n, (old[:90], s.count(old), n)
    return s.replace(old, new)


def set_caption(s, cap):
    m = re.search(r'<p>.*?</p>', s, re.S)
    return s[:m.start()] + '<p>' + cap + '</p>' + s[m.end():]


SRC = ('Source: app origin/main 9938b23bb (docs/command-blocks.md, Security and Decisions 5; crates/orbyn-core/src/redaction/redactor.rs, host/blocks/store.rs; '
       'web/src/features/panels/terminal/blocks/BlockCard.tsx, web/src/features/settings/secrets/SecretsSection.tsx, Secrets.test.tsx). ' + PIN + '.')
REJECT = ('Reveal here and Hide again are rejected: the service redacts before it stores, so the original is never kept, and a reveal would need it to keep unredacted secrets, a security regression '
          '(see redact-revealed). The app has no such control on a block.')

# ---------------------------------------------------------------- engineer-designs
CHANGED = {}

# redact-revealed -------------------------------------------------------------------------------------------
CAP_REV = (
    'Rejected. Reveal here and Hide again will not be built, and nothing else replaces them. The service redacts a block’s command, its working directory and its output before it stores them and again before it answers, '
    'so the original is never kept (docs/command-blocks.md, Security and Decisions 5: “a secret printed by a command is never in the list or the output”). A reveal would need the service to keep unredacted secrets and a new read of them, '
    'which is a security regression, so the ruling is a rejection and not a Planned item waiting for a decision. The app has no Reveal or Hide again on a block (nothing in web/src, crates or docs draws one). '
    'Copy output and Send to agent carry dots, never the value, as built. If a person must see a value, the “Terminal blocks” switch in Settings › Secrets turns the mask off (Secrets.test.tsx, “turns the terminal mask off at once and back on”), a visible, deliberate step. '
    'The frame keeps its id so links hold; the picture that proposed the reveal (real values with a dashed outline, a “Shown on this screen only” line, Hide again after 2 minutes) is removed. ' + SRC)
NOTE_REV = ('<div class="stage"><div style="padding:24px 28px;border:1px dashed var(--rule);border-radius:12px;max-width:640px;color:var(--ink2);font-size:13.5px;line-height:1.6">'
            '<b>Rejected.</b> What this frame drew (a block’s real values on screen, with Reveal here and Hide again) is not part of the design: the service never keeps the original, '
            'and a reveal would need it to keep unredacted secrets. See redact-block for the block as the app draws it.</div></div>')


def f_rev(s):
    s = sub1(s, '<h2>Secrets: revealed on this screen<span class="sbb-label">Planned</span></h2>',
             '<h2>Secrets: revealed on this screen<span class="sbb-label">Rejected</span></h2>')
    s = set_caption(s, CAP_REV)
    a = s.index('<div class="stage"')
    e = s.rindex('</section>')
    return s[:a] + NOTE_REV + s[e:]


CHANGED['redact-revealed'] = f_rev(sec(eng, 'redact-revealed').group(0))

# redact-block ----------------------------------------------------------------------------------------------
REVEAL_BTN = '<span class="ghost sm"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg>Reveal here</span>'


def f_block(s):
    s = sub1(s, REVEAL_BTN, '')
    s = sub1(s, 'and the line “2 values hidden · AWS access key, AWS secret key” with Reveal here. The line needs',
             'and the line “2 values hidden · AWS access key, AWS secret key”. The line needs')
    s = sub1(s, 'This is W4. Source:', 'The line has no Reveal here: ' + REJECT + ' This is W4. Source:')
    s = sub1(s, 'Pass 201 (app origin/main fda96c5b6).</p>', 'Pass 201 (app origin/main fda96c5b6). ' + PIN + '</p>')
    return s


CHANGED['redact-block'] = f_block(sec(eng, 'redact-block').group(0))


def f_chip(s):
    s = sub1(s, REVEAL_BTN, '')
    s = sub1(s, 'A value reaches a chip only if', 'The “2 hidden” line has no Reveal here: ' + REJECT + ' A value reaches a chip only if')
    s = sub1(s, 'Pass 201 (app origin/main fda96c5b6).</p>', 'Pass 201 (app origin/main fda96c5b6). ' + PIN + '</p>')
    return s


CHANGED['redact-chip'] = f_chip(sec(eng, 'redact-chip').group(0))

out = eng
for sid, s in CHANGED.items():
    m = sec(out, sid)
    out = out[:m.start()] + s + out[m.end():]
TOC_OLD = '<a href="#redact-revealed">Secrets: revealed on this screen</a>'
TOC_NEW = '<a href="#redact-revealed">Secrets: revealed on this screen (rejected)</a>'
assert out.count(TOC_OLD) == 1, out.count(TOC_OLD)
out = out.replace(TOC_OLD, TOC_NEW)

# ---------------------------------------------------------------- crew-designs
OLD_C = ' Reveal exists where a value was shown on your own computer, in the terminal block, and it stays local.'
cs = sec(crew, 'crew-ledger-redaction-locked')
new_c = sub1(cs.group(0), OLD_C, '', 1)
out_crew = crew[:cs.start()] + new_c + crew[cs.end():]

# ---------------------------------------------------------------- balance and checks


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
            self.bad.append(('mismatch', tag, self.stack[-1], self.getpos()))
        else:
            self.stack.pop()


def check_balance(text):
    p = Balance()
    p.feed(text)
    p.close()
    assert not p.bad, p.bad[:5]
    assert not p.stack, p.stack[-10:]


def sections(text):
    return {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', text, re.S)}


def outside(text):
    t = re.sub(r'<section id="[^"]+">.*?</section>', '', text, flags=re.S)
    t = t.replace(TOC_NEW, TOC_OLD)
    return re.sub(r'\s+', '', t)


check_balance(out)
# crew-designs.html is not balanced as parsed by html.parser (hand-written custom tags, before this pass too): its balance may not get worse
def imbalance(text):
    p = Balance()
    p.feed(text)
    p.close()
    return len(p.bad), len(p.stack)


assert imbalance(out_crew) == imbalance(crew), (imbalance(out_crew), imbalance(crew))
b0, b1 = sections(eng), sections(out)
assert list(b1) == list(b0), 'ids or order changed'
assert sorted(i for i in b0 if b1[i] != b0[i]) == sorted(CHANGED), 'changed set'
assert outside(eng) == outside(out), 'bytes outside the sections and the toc entry changed'
c0, c1 = sections(crew), sections(out_crew)
assert list(c1) == list(c0) and [i for i in c0 if c1[i] != c0[i]] == ['crew-ledger-redaction-locked']
assert re.sub(r'\s+', '', re.sub(r'<section id="[^"]+">.*?</section>', '', crew, flags=re.S)) == re.sub(r'\s+', '', re.sub(r'<section id="[^"]+">.*?</section>', '', out_crew, flags=re.S))
assert len(re.findall(r'<section id=', out)) == len(re.findall(r'<section id=', eng))

LABEL = lambda i: re.search(r'class="sbb-label">([^<]+)</span>', b1[i]).group(1)  # noqa: E731
assert LABEL('redact-revealed') == 'Rejected' and LABEL('redact-block') == 'Planned' and LABEL('redact-chip') == 'Planned'
r = b1['redact-revealed']
assert 'Reveal here</span>' not in r and 'Hide again</span>' not in r and 'pd-mask rev' not in r and 'class="st planned"' not in r and 'Engineering and security decide' not in r
assert 'Reveal here</span>' not in b1['redact-block'] and 'Reveal here</span>' not in b1['redact-chip'] and 'Hide again</span>' not in b1['redact-block']
for i in CHANGED:
    assert PIN in b1[i], i
assert '2 values hidden' in b1['redact-block'] and 'Hidden value' in b1['redact-chip']
assert 'Reveal exists' not in out_crew and 'there is nothing to reveal here' in out_crew
assert not re.search(r'Reveal here</span>|Hide again</span>', out) and not re.search(r'Reveal here</span>|Hide again</span>', out_crew)

open(arg('--out-eng') or P_ENG, 'w', encoding='utf-8').write(out)
open(arg('--out-crew') or P_CREW, 'w', encoding='utf-8').write(out_crew)
print('engineer-designs: changed %s, toc entry 1 | crew-designs: changed crew-ledger-redaction-locked' % ', '.join(CHANGED))
