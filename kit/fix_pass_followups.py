"""Engineer Designs: follow-ups from the full-pass PR and the Light/Dim/Dark check.
1 Skeleton bars on a card use --sel (existing selected-fill token) so they show on the card's --raise fill.
2 .tgtools bottom padding 10px -> 4px: thread-tools-codex no longer overflows its 700 px frame.
3 s-tools-claude: Plugins group drawn collapsed (as in thread-tools-problem) so the page fits the 700 px frame.
Idempotent. Run from repo root."""
import re, sys
P = 'artifacts/engineer-designs.html'
s = open(P).read()
MARK = '/*pass-followups*/'
if MARK in s:
    sys.exit(0)
old = '.sk{display:block;height:10px;border-radius:5px;background:var(--raise)}'
assert old in s
s = s.replace(old, old + MARK + '.skc .sk{background:var(--sel)}', 1)
old = '.tgtools{display:flex;flex-direction:column;padding:2px 6px 10px}'
assert old in s
s = s.replace(old, '.tgtools{display:flex;flex-direction:column;padding:2px 6px 4px}', 1)
a = s.index('<section id="s-tools-claude"'); b = s.index('</section>', a)
sec = s[a:b]
m = re.search(r'<div class="tgh" role="button" tabindex="0" aria-expanded="true">(<svg[^>]*><use href="#i-)down("/></svg>)<span>Plugins</span><span class="tgcnt">1</span></div>.*?(?=<div class="tgh")', sec, re.S)
assert m, 'plugins group'
head = ('<div class="tgh" role="button" tabindex="0" aria-expanded="false">%sright%s<span>Plugins</span><span class="tgcnt">1</span></div>' % (m.group(1), m.group(2)))
sec = sec[:m.start()] + head + sec[m.end():]
s = s[:a] + sec + s[b:]
open(P, 'w').write(s)
