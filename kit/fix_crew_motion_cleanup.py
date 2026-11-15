"""Crew Motion cleanup (2026-11-15). Idempotent; run from the repo root: python3 kit/fix_crew_motion_cleanup.py

artifacts/crew-motion.html is the source of truth (the kit/crew_motion*.py generators are retired, see their headers).
Changes to the page are made by fix scripts like this one, which edit the published HTML in place: every edit replaces an
exact old string with a new one, asserts the old string is found the expected number of times (or already gone), and a
second run changes nothing. Run it twice and compare: the output must be byte-identical.

What it edits (nothing else in the file):
  lede            says what the demos animate: transform, opacity and colour; several also box-shadow; two also grid rows
  css comment     the Crew Motion CSS header comment says the same (it claimed "only transform, opacity and colour")
  map-live        nodes carry the engine name, as the Crew map frames do (Claude Code, Codex, OpenCode), not Worker 1/2/3
  lanes-messages  lane labels carry the engine name (Codex, OpenCode) instead of Worker 1/2
  lease-transfer  nodes carry engine and model as the Lease frames do; the ledger line says "moved to Codex"
The Lead role label stays (Crew Designs says Lead for the role).
"""
import re

P = 'artifacts/crew-motion.html'
s = open(P, encoding='utf-8').read()
orig = s


def span(i):
    a = s.index('<section id="%s">' % i)
    return a, s.index('</section>', a) + len('</section>')


def rep(old, new, n, sec=None):
    """Replace old by new n times (inside one section when sec is given). Idempotent."""
    global s
    if sec:
        a, b = span(sec)
        t = s[a:b]
    else:
        t = s
    c = t.count(old)
    if c == 0:
        assert t.count(new) >= n, (sec, 'neither old nor new found', old[:80])
        return
    assert c == n, (sec, 'expected %d got %d' % (n, c), old[:80])
    t = t.replace(old, new)
    s = s[:a] + t + s[b:] if sec else t


# ---- 1. lede: what actually animates (checked against the CSS transitions and keyframes of the page)
rep('Everything uses the four Orbyn motion tokens, animates transform, opacity and colour alone, and has a reduced-motion '
    'variant shown beside it. Crew is a Preview, so every demo labels what is example data.',
    'The demos use the four Orbyn motion tokens. They animate transform, opacity and colour; several also animate '
    'box-shadow, and two animate grid rows (the Explorer folder and the comment box). Each demo '
    'has a reduced-motion variant shown beside it. Crew is a Preview and the demos show example data.', 1)

# ---- 2. the CSS header comment said the same thing
rep('Only transform, opacity and colour animate (plus one small strip\'s width). Prefix cm-.',
    'Transform, opacity and colour animate; several demos also animate box-shadow and two animate grid rows. Prefix cm-.', 1)

# ---- 3. engine names instead of Worker 1/2/3 (each section holds the Full and the Reduced copy)
M = 'map-live'
rep('<b>Worker 1</b> Claude Code · Sonnet 5.5', '<b>Claude Code</b> Sonnet 5.5', 2, M)
rep('<b>Worker 2</b> Codex · GPT-5.5 · Medium', '<b>Codex</b> GPT-5.5 · Medium', 2, M)
rep('<b>Worker 3</b> OpenCode · ACP', '<b>OpenCode</b> ACP', 2, M)

L = 'lanes-messages'
rep('<b>Worker 1</b>Codex · L2 steerable', '<b>Codex</b>L2 steerable', 2, L)
rep('<b>Worker 2</b>OpenCode · ACP', '<b>OpenCode</b>ACP', 2, L)

T = 'lease-transfer'
rep('<b>Worker 1</b> Claude Code</div>', '<b>Claude Code</b> Sonnet 5.5</div>', 2, T)
rep('<b>Worker 2</b> Codex</div>', '<b>Codex</b> GPT-5.5</div>', 2, T)
rep('moved to Worker 2 · approved by the lead', 'moved to Codex · approved by the lead', 2, T)

if s != orig:
    open(P, 'w', encoding='utf-8').write(s)
print('Worker left in demos:', len(re.findall(r'Worker \d', s)))
