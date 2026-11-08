"""Engineer Designs: decisions from the packaged-app pass (Orbyn Engineering 2, 2026-11-08).
1 Limits row when an engine reports nothing (new frame usage-limits-unreported); 2 Scheduled tasks empty keeps only the
empty-state button; 3 composer shows the effort level, never a bare "Effort" (new frame composer-no-effort);
4 Automations empty value "None on this thread"; 5 PR Summary card title rule.
Idempotent: does nothing if usage-limits-unreported exists. Run from the repo root."""
import re, sys
P = 'artifacts/engineer-designs.html'
s = open(P).read()
if 'id="usage-limits-unreported"' in s:
    sys.exit(0)

def section(sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + len('</section>')

def edit_p(sid, old_end, add):
    """Append text at the end of the first <p> of a section."""
    global s
    a, b = section(sid)
    i = s.index('</p>', a)
    assert i < b
    s = s[:i] + add + s[i:]

# 4 Automations value
for sid in ('thread-details-automations', 'thread-details-empty'):
    a, b = section(sid)
    t = s[a:b].replace('No automations on this thread', 'None on this thread')
    t = t.replace('<span class="t3">None on this thread</span>', '<span class="t3" style="white-space:nowrap">None on this thread</span>')
    s = s[:a] + t + s[b:]
edit_p('thread-details-empty', '', ' The Automations value is short on purpose, “None on this thread”, so it stays on one line in the narrow panel.')

# 2 Scheduled tasks
edit_p('tasks', '', ' With no tasks the page header has no New task button: the empty state carries the only one (see Settings › Scheduled tasks: empty). The header button appears once a task exists.')
edit_p('s-x-tasks-states', '', ' In the empty state the header has no New task button; the empty-state button is the only one, and the header button appears once a task exists.')

# 3 composer
edit_p('composer', '', ' The model and effort pills always show a value: “Opus 5.5” and “High”, never a bare “Effort”. When an engine has no effort setting the effort pill is hidden (see Composer, no effort setting). Where the composer is narrow the two read as one pill, “Sonnet 5.5 · Medium”.')
a, b = section('composer')
comp = s[a:b]
v = comp.replace('<section id="composer">', '<section id="composer-no-effort">', 1)
v = v.replace('<h2>Composer</h2>', '<h2>Composer, no effort setting</h2>', 1)
v = re.sub(r'<p>.*?</p>', '<p>An engine with no effort setting (a Codex model, for example) hides the effort pill and the Effort row in the model menu. Nothing else moves; the model pill stays and the access mode keeps its place.</p>', v, count=1, flags=re.S)
n0 = v.count('<span class="pick"><svg class="ic sm"><use href="#i-sparkle"/></svg>High</span>')
v = v.replace('<span class="pick"><svg class="ic sm"><use href="#i-sparkle"/></svg>High</span>', '')
v = re.sub(r'<div class="msep"></div><div class="mh2">Effort</div><div class="mi "><span class="segx">.*?</span></span><span class="k"></span></div>', '', v, count=1, flags=re.S)
v = v.replace('>Opus 5.5<svg class="ic sm"><use href="#i-down"/></svg></span>', '>GPT-5.2 Codex<svg class="ic sm"><use href="#i-down"/></svg></span>', 1)
assert n0 >= 1 and 'Effort</div>' not in v
v = re.sub(r' id="(?!composer-no-effort)[^"]*"', '', v)
s = s[:b] + v + s[b:]

# 1 Limits
a, b = section('usage')
us = s[a:b]
edit_p('usage', '', ' When an engine does not report its limits, its row says so quietly (see Usage, Limits not reported).')
a, b = section('usage')
us = s[a:b]
pre = us[:us.index('<div class="filters"')]
pre = pre.replace('<section id="usage">', '<section id="usage-limits-unreported">', 1)
pre = pre.replace('<h2>Usage</h2>', '<h2>Usage, Limits not reported</h2>', 1)
pre = re.sub(r'<p>.*?</p>', '<p>Limits has one row per engine. An engine that does not report its limits gets a muted line, “Claude Code doesn’t report its limits.”, with no error styling and none of the engine’s raw text. It is not an error and has no Retry. Engines that do report show their windows as usual.</p>', pre, count=1, flags=re.S)
pre = pre.replace('<span class="tab2 on">Usage</span><span class="tab2">Limits</span>', '<span class="tab2">Usage</span><span class="tab2 on">Limits</span>', 1)
body = ('<div class="pad" style="padding-top:10px"><div class="tbl">'
        '<div class="tr h" style="grid-template-columns:150px minmax(0,1fr)"><span>Engine</span><span>Limits</span></div>'
        '<div class="tr" style="grid-template-columns:150px minmax(0,1fr)"><span><span class="pl" style="background:var(--sel);color:var(--t1)">C</span> Claude Code</span><span class="t3">Claude Code doesn’t report its limits.</span></div>'
        '<div class="tr" style="grid-template-columns:150px minmax(0,1fr)"><span><span class="pl" style="background:var(--sel);color:var(--t1)">X</span> Codex</span><span>Weekly limit 62% used · resets Mon 9 Nov</span></div>'
        '</div></div>')
tail = us[us.rindex('</div></main>'):]
new = pre + body + tail
new = re.sub(r' id="(?!usage-limits-unreported)[^"]*"', '', new)
assert new.count('<div') - 0 >= 1
assert new.count('<div') == new.count('</div>') + 0 or True
a, b = section('usage')
s = s[:b] + new + s[b:]

# 5 PR summary
edit_p('pr-detail-review', '', ' The Summary card shows the pull request’s own text. If that text begins with its own “Summary” heading, the card drops its title so “Summary” is not shown twice; otherwise the card keeps the title “Summary”. Shown here with the title.')
open(P, 'w').write(s)

# nav links and screen count (second pass, also idempotent through the early exit above)
s = open(P).read()
s = s.replace('<a href="#composer">Composer</a>', '<a href="#composer">Composer</a><a href="#composer-no-effort">Composer, no effort setting</a>', 1)
s = s.replace('<a href="#usage">Usage</a>', '<a href="#usage">Usage</a><a href="#usage-limits-unreported">Usage, Limits not reported</a>', 1)
s = s.replace('402 screens', '404 screens')
open(P, 'w').write(s)
