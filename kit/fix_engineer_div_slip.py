#!/usr/bin/env python3
"""Make `</main>` close `<main>` in the Engineer frames where it is written too late (pass 31).

Why: 225 frame sections (Settings, Providers, Account, Redaction and the other `split` frames) write the stage as
`<div class="stage"><div class="app"><div class="ebody"><aside>..</aside><main><div class="ecol"><div class="split">..</div>
</div></div></main></div></div>` but put one `</div>` too many before `</main>` (the `.ebody` close, written one place early)
and leave the matching one out after it. Two shapes:
  A. 176 sections: the content ends `...</div>x5</main></div></div>` (3 of them x6, off by two). The section total is
     balanced (0), which is why the stray-div pass (PR #347) never saw it; `</main>` sits at depth 2, `<main>` opened at 3.
  B. 49 sections (redact-*): the same early close, then an overlay (`.scrim` dialog or `.menu`) written after it, still
     inside `<main>` for html.parser: `...</div>x5<div class="scrim">..</div></div></main></div></div></div>`.
Both are one defect: the first `</div>` seen while `<main>` is the innermost open element is the one that ends `.ebody`.
Fix: put `</main>` directly before that `</div>` and delete the later, now stray, `</main>`. One tag moves; no `</div>` is
added or removed; every other byte stays.

Browsers render before and after identically: the early `</div>` used to pop `<main>` and `.ebody` together and the late
`</main>` was ignored; now `</main>` closes `<main>` and the same `</div>` closes `.ebody`. Checked by DOM hash and pixels.

Edits artifacts/engineer-designs.html in place; counts are asserted; a second run changes nothing. Validation is a full
tag-stack check (div, main, aside, section...), not only div depth. Not touched: `pr-detail-checks`, which has an unclosed
`<span>` (a different defect).
"""
import os
import re
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
N_SECTIONS, N_FIXED, N_A, N_B, N_OTHER = 907, 225, 176, 49, 1
SEC = re.compile(r'<section id="([^"]+)">.*?</section>', re.S)


VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


class _Stack(HTMLParser):
    """Tag-stack check: records mismatched end tags and the offset of the first `</div>` seen while <main> is innermost."""

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.st, self.err, self.first = [], [], None

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.st.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if self.st and self.st[-1] == tag:
            self.st.pop()
            return
        self.err.append(tag)
        if tag == 'div' and self.first is None and self.st and self.st[-1] == 'main':
            self.first = self.getpos()


def check(html):
    p = _Stack()
    p.feed(html)
    p.close()
    return p


def offset(html, pos):
    line, col = pos
    return sum(len(x) for x in html.split('\n', line - 1)[:line - 1]) + (line - 1) + col


def main():
    src = open(PATH, encoding='utf-8').read()
    secs = list(SEC.finditer(src))
    assert len(secs) == N_SECTIONS, len(secs)
    out, last, fixed, shape = [], 0, 0, {'A': 0, 'B': 0}
    before_other = 0
    for m in secs:
        h = m.group(0)
        p = check(h)
        if p.first is None:
            before_other += bool(p.err or p.st)
            continue
        i = offset(h, p.first)
        assert h.startswith('</div>', i) and h.count('</main>') == 1, m.group(1)
        j = h.index('</main>')
        assert j > i
        h2 = h[:i] + '</main>' + h[i:j] + h[j + 7:]
        q = check(h2)
        assert not q.err and not q.st, (m.group(1), q.err[:3], q.st)
        assert len(h2) == len(h) and h2.count('</div>') == h.count('</div>')
        shape['A' if h[i:j].count('<') == h[i:j].count('</div>') else 'B'] += 1
        out += [src[last:m.start()], h2]
        last = m.end()
        fixed += 1
    assert before_other == N_OTHER, before_other
    if not fixed:
        print('engineer-designs.html: no change; <main> closes where it opens in all %d sections' % len(secs))
        return
    assert (fixed, shape['A'], shape['B']) == (N_FIXED, N_A, N_B), (fixed, shape)
    out.append(src[last:])
    new = ''.join(out)
    assert len(new) == len(src) and new.count('</main>') == src.count('</main>') and new.count('</div>') == src.count('</div>')
    assert sum(1 for x in SEC.finditer(new) if check(x.group(0)).err or check(x.group(0)).st) == N_OTHER
    open(PATH, 'w', encoding='utf-8').write(new)
    print('engineer-designs.html: changed; %d sections (%d shape A, %d shape B): </main> moved before the early </div>; '
          '%d other unbalanced section left (pr-detail-checks span)' % (fixed, shape['A'], shape['B'], N_OTHER))


if __name__ == '__main__':
    main()
