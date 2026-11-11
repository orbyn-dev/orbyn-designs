"""Studio chat reuses the Engineering tool-call rows (collapsed rows with the time at the right) where the agent has done work before it answers."""
import re
E = open('artifacts/engineer-designs.html', encoding='utf-8').read()
p = 'artifacts/studio-designs.html'
S = open(p, encoding='utf-8').read()
if 'studio tool-call rows' in S:
    print('already'); raise SystemExit
st = E.split('</style>')[0]
sst = S.split('</style>')[0]
KEYS = ['.tcr', '.tic', '.tla', '.tlb', '.tln', '.steps', '.tg', '.chev', '.du', '.num', '.lb']
css = []
for m in re.finditer(r'(?:/\*.*?\*/\s*)?([^{}@]+)\{([^{}]*)\}', st, re.S):
    sel, full = m.group(1).strip(), m.group(0).strip()
    if any(k in sel for k in KEYS) and full not in sst and '[data-th' not in sel and 'logo' not in sel and 'drawer' not in sel and 'btabs' not in sel:
        css.append(full)
S = S.replace('</style>', '/* studio tool-call rows (from Engineer Designs) */\n' + '\n'.join(css) + '\n</style>', 1)
def row(icon, verb, obj, tail, du, label):
    return ('<div class="tg"><div class="tcr" role="button" tabindex="0" aria-expanded="false" aria-label="%s"><span class="tic"><svg class="ic sm" aria-hidden="true"><use href="#%s"/></svg></span>'
            '<span class="lb"><span class="tla">%s</span><span class="tlb">%s</span>%s</span><span class="du">%s</span><span class="chev"><svg class="ic sm" aria-hidden="true"><use href="#i-right"/></svg></span></div></div>') % (label, icon, verb, obj, ('<span class="tln">%s</span>' % tail) if tail else '', du)
ROWS = {
 'planning': ('<div class="steps tc">' + row('i-eye', 'Read', 'late-train.txt', '· 28 lines', '0.1s', 'Read late-train.txt, 28 lines, 0.1s') + row('i-activity', 'Listened to', 'late-train.wav', '· 3:42', '2.4s', 'Listened to late-train.wav, 3:42, 2.4s') + '</div>'),
 'agent-asks': ('<div class="steps tc">' + row('i-eye', 'Read', 'late-train.txt', '· 28 lines', '0.1s', 'Read late-train.txt, 28 lines, 0.1s') + '</div>'),
 'storyboard': ('<div class="steps tc">' + row('i-eye', 'Read', 'late-train.txt', '· 28 lines', '0.1s', 'Read late-train.txt, 28 lines, 0.1s') + row('i-layers', 'Planned', '6 scenes', '', '1.8s', 'Planned 6 scenes, 1.8s') + '</div>'),
}
n = 0
for sid, rows in ROWS.items():
    m = re.search(r'<section[^>]*\bid="%s"[^>]*>.*?</section>' % sid, S, re.S)
    t = m.group(0)
    k = t.find('<div class="say">')
    if k < 0:
        print('no say in', sid); continue
    S = S.replace(t, t[:k] + rows + t[k:], 1); n += 1
open(p, 'w', encoding='utf-8').write(S); print('changed studio', n, 'frames', len(css), 'css rules')
