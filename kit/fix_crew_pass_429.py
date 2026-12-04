#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pass 429 (app origin/main abb2891df; app #2589 merged as 1ad08a8ba): escape-route-shifted draws the test's fixture (claude 11, codex 11, so no engine is low sample)
and cites the new titles and the three wordings. Idempotent; --dry-run; --crew PATH."""
import argparse,re,sys
ap=argparse.ArgumentParser(); ap.add_argument('--crew',default='artifacts/crew-designs.html'); ap.add_argument('--dry-run',action='store_true'); a=ap.parse_args()
PIN='Pass 429 (app origin/main abb2891df).'
t=open(a.crew,encoding='utf-8',newline='').read()
if PIN in t: print('Pass 429: already applied'); sys.exit(0)
def rep(s,x,y):
    assert s.count(x)==1,('mismatch',s.count(x),x[:100]); return s.replace(x,y)
m=re.search(r'<section id="escape-route-shifted">.*?</section>',t,re.S); o=m.group(0); s=o
s=rep(s,'<p>Beta (jsdom-tested; app pull request #2552, web/src/features/crew/escape/live/route-counts.test.tsx ‘escape-route-shifted: reads its own area and says the tie-break is Planned and decides nothing’ and ‘escape-route-shifted: a failed read says it can\'t read, never a zero’; the mock’s test, web/mock/escapes.test.ts ‘escape-route-shifted: a damaged log answers 500 on the counts read too’).',
 '<p>Beta (jsdom-tested; app pull requests #2552 and #2589, web/src/features/crew/escape/live/route-counts.test.tsx ‘escape-route-shifted: reads its own area and says the tie-break is Planned and decides nothing’, ‘escape-route-shifted: an engine under the sample threshold never makes the engines equal’, ‘escape-route-shifted: while the counts load it says nothing of equal engines or of merges’, ‘escape-route-shifted: says nothing of equal engines or of merges when the counts can\'t be read’, ‘escape-route-shifted: removing the project after an equal read drops the equal claim’ and ‘escape-route-shifted: a failed read says it can\'t read, never a zero’; the mock’s tests, web/mock/escapes.test.ts ‘escape-route-shifted: a damaged log answers 500 on the counts read too’ and ‘escape-route-shifted: the default scenario has web/api merges for both engines at the threshold, within the project\'s totals’).')
i=s.index('the stage draws the test’s web/api counts'); j=s.index('not run in a real browser.',i)
s=s[:i]+'the stage draws the test’s web/api fixture (claude 11 merges, codex 11), while the mock’s default web/api has claude 11 and codex 10, both at the threshold; '+s[j:]
i=s.index('the card says both engines suit the task equally'); j=s.index('A failed read says')
s=s[:i]+('the card reads the counts once, for the active project and area, and its one sentence follows that read. With two or more engines and none low sample it says “Both engines suit the task equally. The Router does not read escape counts in v1, so they did not decide between them, and you can pin either engine.” (drawn here). With any engine under 10 merges it says “The engines are not shown as equal here: both need at least 10 merges in this area, and they don’t. The Router does not read escape counts in v1, so they did not decide, and you can pin either engine.” While the counts load, when the read fails, with no project, with an empty area or a single engine at the threshold it says only “The Router does not read escape counts in v1, so they did not decide, and you can pin either engine.”, with no claim about merges or equality. The rows draw each engine’s merges and counts apart with “Rate: Not measured” and, for an engine under min_merges, “low sample”. ')+s[j:]
s=rep(s,'<b>20 merges touched this area','<b>22 merges touched this area') if '<b>20 merges touched this area' in s else rep(s,'20 merges touched this area','22 merges touched this area')
s=rep(s,'9 merges · 0 possible · 0 confirmed · 0 dismissed · low sample · Rate: Not measured','11 merges · 0 possible · 0 confirmed · 0 dismissed · Rate: Not measured')
s=rep(s,' Pass 421b (app origin/main fcd315bfb).</p>',' Pass 421b (app origin/main fcd315bfb). '+PIN+'</p>')
assert s.count('<section')==1 and s.count('</section>')==1
t=t.replace(o,s)
if a.dry_run: print('dry run ok'); sys.exit(0)
open(a.crew,'w',encoding='utf-8',newline='').write(t); print('Pass 429 applied')
