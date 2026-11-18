#!/usr/bin/env python3
"""Remove the stray closing divs from the Engineer page (pass 27).

Why: 229 frame sections carry one `</div>` more than they open (3 of them, signout-syncing, signout-sync-failed and
signout-failed, carry two: 232 extra closes in all), and `acp-label` is missing one. The first extra close ends
`<div class="wrap">` early, so most of the page sat outside the column (pass 26 made the layout independent of that with
four style lines; those stay). The extra close is always the last `</div>` (or the last two) of the frame, right before
`</section>`: the stage wrapper's end, written once too often.

Where it came from: build_eng.py reads a scratch source (pub/orbyn-engineer-designs.src.html, not in the repo) and
every later change is an in-place fix_engineer_*.py, so the extra close cannot be fixed in one generator. This
script is the durable place: a rebuild from the scratch source must be followed by it. It edits
artifacts/engineer-designs.html in place; the counts are asserted; a second run changes nothing.

`acp-label` ends `...</div></div></div></main></div></div></div></section>` with one div short inside `<main>`; the missing
close goes right before `</main>`, which is where the browser already closed it (same DOM, checked in Chrome).
Divs are counted with html.parser depth tracking, never with a regex.
"""
import os
import re
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
N_SECTIONS, N_STRAY_SECTIONS, N_STRAY_CLOSES, N_TWO = 903, 229, 232, 3
SHORT = {'acp-label': 1}
SEC = re.compile(r'<section id="([^"]+)">.*?</section>', re.S)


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


def depth(html):
    p = _Depth()
    p.feed(html)
    p.close()
    return p.d, p.low


def main():
    src = open(PATH, encoding='utf-8').read()
    secs = list(SEC.finditer(src))
    assert len(secs) == N_SECTIONS, len(secs)
    extra, short = {}, {}
    for m in secs:
        d, low = depth(m.group(0))
        if low < 0:
            assert d == low, (m.group(1), d, low)        # extra closes only, at the end, none inside
            extra[m.group(1)] = -d
        elif d > 0:
            short[m.group(1)] = d
    if not extra and not short:
        print('engineer-designs.html: no change; all %d sections balanced' % len(secs))
        return
    assert len(extra) == N_STRAY_SECTIONS and sum(extra.values()) == N_STRAY_CLOSES, (len(extra), sum(extra.values()))
    assert sum(1 for v in extra.values() if v == 2) == N_TWO and set(extra.values()) == {1, 2}
    assert short == SHORT, short
    out, last = [], 0
    for m in secs:
        i = m.group(1)
        h = m.group(0)
        if i in extra:
            k = extra[i]
            tail = h[:-len('</section>')]
            tail = tail.rstrip('\n')
            assert tail.endswith('</div>' * k), (i, tail[-60:])
            h = tail[:-6 * k] + h[len(tail):]
        elif i in short:
            assert h.count('</main>') == 1, i
            h = h.replace('</main>', '</div>' * short[i] + '</main>')
        assert depth(h) == (0, 0), (i, depth(h))
        out.append(src[last:m.start()])
        out.append(h)
        last = m.end()
    out.append(src[last:])
    new = ''.join(out)
    assert new.count('</div>') == src.count('</div>') - N_STRAY_CLOSES + sum(SHORT.values())
    assert all(depth(m.group(0)) == (0, 0) for m in SEC.finditer(new))
    open(PATH, 'w', encoding='utf-8').write(new)
    print('engineer-designs.html: changed; %d sections lost %d extra </div> (%d with two), %s gained one; all %d sections balanced'
          % (len(extra), sum(extra.values()), N_TWO, ', '.join(SHORT), len(secs)))


if __name__ == '__main__':
    main()
