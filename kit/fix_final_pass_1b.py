"""Final visual pass, shell slice 1B (2026-11-12). Idempotent; run from the repo root.
Edits artifacts/engineer-designs.html only."""
import re
P = 'artifacts/engineer-designs.html'
h = open(P, encoding='utf-8').read()


def span(i):
    s = h.index('<section id="%s"' % i)
    return s, h.index('</section>', s) + 10


def sub(i, old, new, count=1):
    """Replace old by new inside section i; no-op when already done."""
    global h
    s, e = span(i)
    t = h[s:e]
    if old not in t:
        assert new in t, (i, old[:60])
        return
    assert t.count(old) >= 1
    h = h[:s] + t.replace(old, new, count) + h[e:]


# D1 compare menu clear of its trigger row
sub('changes-compare-menu', 'left:566px;top:128px;width:260px', 'left:566px;top:148px;width:260px')

# D2 split: old side shows } as line 16, new side adds } as line 17
sub('changes-split',
    '<div class="l "><i>17</i><b></b><code>}</code></div></div><div><div class="l "><i>14</i>',
    '<div class="l "><i>16</i><b></b><code>}</code></div></div><div><div class="l "><i>14</i>')
sub('changes-split',
    '<code>  return inside(next) ? next : &quot;/&quot;</code></div></div></div></div></div>',
    '<code>  return inside(next) ? next : &quot;/&quot;</code></div><div class="l "><i>17</i><b></b><code>}</code></div></div></div></div></div>')

# D3 tools empty: the chat shows a finished run, so the text must not say "yet"
sub('thread-tools-empty', '<h4 style="font-size:15px">No tools reported yet</h4><p>Claude Code reports its tools when a run starts. Send a message and they appear here.</p>',
    '<h4 style="font-size:15px">No tools reported for this run</h4><p>Claude Code reports its tools when a run starts. They appear here after the next message.</p>')
sub('thread-tools-empty', 'so the row says “Not reported yet” in plain grey', 'so the row says “Not reported” in plain grey')

# D4 details empty: the panel behind shows the Changes empty state
s, e = span('thread-details-empty')
t = h[s:e]
a = t.find('<div class="pbody"><div style="display:flex;flex-direction:column;padding-top:6px;min-height:0;">')
if a >= 0:
    b = t.index('</aside>', a)
    cs, ce = span('changes-empty')
    c = h[cs:ce]
    ca = c.index('<div class="pbody x2-pbody">')
    cb = c.index('</aside>', ca)
    block = c[ca:cb].replace('No changes in Working tree', 'No changes in Working tree')
    h = h[:s] + t[:a] + block + t[b:] + h[e:]

# D4b details empty: the chat behind must not show an edit when there are no changes
sub('thread-details-empty',
    '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>Edited <span class="t2">auth/redirect.ts</span><span class="num">+2 <span class="r">−1</span></span></div></div><div class="say">The redirect ignored <code>next</code>. I changed it and the tests now expect the original page.</div>',
    '</div><div class="say">The redirect already uses <code>next</code>, so nothing needed changing.</div>')
sub('thread-details-empty', 'A new thread with no changes,', 'A thread with no changes,')

# D5 ledger popover belongs to Project icon picker (feat/icon-picker)
s, e = span('thread-details-ledger')
t = h[s:e]
d = t.index('class="dcard"')
head, card = t[:d], t[d:]
card = card.replace('>fix/login<', '>feat/icon-picker<')
card = card.replace('<span class="num">+4 <span class="r">−3</span></span> <span class="t3">· 2 files</span>',
                    '<span class="num">+88 <span class="r">−4</span></span> <span class="t3">· 1 file</span>')
card = card.replace('<span class="t2">#142</span><span class="pillx">Open</span></span></span>',
                    '<span class="t3">No pull request yet</span></span><small><span style="text-decoration:underline;text-underline-offset:2px;color:var(--t2)">Open a pull request</span> · <span style="text-decoration:underline;text-underline-offset:2px;color:var(--t2)">Link by number</span></small></span>')
card = card.replace('<span class="t2">1 task</span></span><small>Next run 18:00</small>',
                    '<span class="t3" style="white-space:nowrap">None on this thread</span></span>')
h = h[:s] + head + card + h[e:]

# D6 limits are neutral: amber is for Needs you only
sub('thread-details-limit-near', '<span class="amb">5h 18% left</span>', '<span class="t2">5h 18% left</span>')
sub('thread-details-limit-near',
    'A window turns amber with --amber-text at 20% left or less; the other window stays quiet. Build note: the amber state is new behaviour, built together with the card.',
    'A window at 20% left or less keeps the same ink as the other; amber is for Needs you only, so a limit near the cap does not turn amber.')
sub('thread-details-limit-reached', '<span class="amb">5h 0% left</span>', '<span class="t2">5h 0% left</span>')
sub('thread-details-limit-reached', '<span class="status"><span class="dot amber"></span>Usage limit reached</span>',
    '<span class="status"><span class="dot" style="background:var(--t3)"></span>Usage limit reached</span>')
sub('thread-details-limit-reached',
    'stays amber, not red, because the next step is the person’s call (wait or switch model) and nothing has failed.',
    'stays in neutral ink, not amber or red: amber is for Needs you only and nothing has failed.')

# D7 reading frames use the house label
for i in ('thread-details-reading', 'shell-reading'):
    sub(i, '<span class="dot amber"></span>Your turn</span>', '<span class="dot amber"></span>Needs you</span>')

# D8 Light: the amber status word on the selected sidebar row measured 4.48:1; darken it on that row only
MARK = '/* Final pass 1B: amber status on a selected row (Light) */'
if MARK not in h:
    cut = h.index('<div class="wrap">')
    k = h.rindex('</style>', 0, cut)
    h = h[:k] + MARK + '\n.app:not([data-th="dark"]):not([data-th="dim"]) .nav.on .n.amber{color:#8f5004}\n' + h[k:]

open(P, 'w', encoding='utf-8').write(h)
print('ok')
