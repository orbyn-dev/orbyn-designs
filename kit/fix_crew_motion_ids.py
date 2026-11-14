"""Crew Motion follows Crew Designs #276 (2026-11-15). Idempotent; run from the repo root: python3 kit/fix_crew_motion_ids.py

Edits artifacts/crew-motion.html only (the kit/crew_motion*.py generators are retired), by exact string replacement:
every edit asserts how often the old string is found (or that the new one is already there), and a second run changes
nothing. Run it twice and compare: the output must be byte-identical.

What it edits (nothing else in the file):
  1 engine ids   the service gives ids only (claude, codex, opencode); Crew Designs draws them everywhere since #276.
                 map-live, lanes-messages, lease-transfer (display names put there by #273), board-move, flow-fanout,
                 flow-stages (its captions), join-member (the harness list), plus the lede line and the notes.
  2 Crew tabs    no demo draws the Crew page tab strip (checked: tab-open-close and tab-reorder are the workspace panel
                 tabs). The demos that animate a Review or Report view keep the view and carry the Planned pill of
                 Crew Designs ("the beta has no Review tab"): review-actions, digest-arrives, merge-queue, main-broke,
                 main-asks. digest-arrives said Inbox: the digest is a Review view, so it says Review · Digest.
  3 wording      map-live and join-member animate the drawn tree: Planned pill and "The beta Map is the nested list, at
                 every width." (the nested list is not drawn: its rows are a different component, see the PR).
                 lanes-messages animates the swim lanes with arrows, which are Planned in the beta (the Lanes tab lists the
                 lanes beside a list of messages). Cancel on a node says "Use the Board card"; claude and codex report
                 their subagents (map-live, rules); People cancel a card once the write route ships (rules).
Untouched on purpose: the finding words (flow-loop, loop-stack use "confirmed finding" in prose, as Crew Designs does).
"""
import re

P = 'artifacts/crew-motion.html'
s = open(P, encoding='utf-8').read()
orig = s


def span(i):
    a = s.index('<section id="%s">' % i)
    return a, s.index('</section>', a) + len('</section>')


def rep(old, new, n=None, sec=None):
    """Replace old by new n times (all of them when n is None) inside one section, or the whole page. Idempotent."""
    global s
    if sec:
        a, b = span(sec)
        t = s[a:b]
    else:
        t = s
    if n is not None and t.count(new) >= n:
        return
    if n is None and t.count(old) == 0:
        assert t.count(new) >= 1, (sec, 'neither old nor new found', old[:80])
        return
    c = t.count(old)
    assert c >= 1 and (n is None or c == n), (sec, 'expected %s got %d' % (n, c), old[:80])
    t = t.replace(old, new)
    s = s[:a] + t + s[b:] if sec else t


def note(sec, add, marker):
    """Append a sentence to the Notes line of a demo's spec table, once."""
    global s
    a, b = span(sec)
    t = s[a:b]
    if marker in t:
        return
    k = t.index('<dt>Notes</dt><dd>')
    e = t.index('</dd>', k)
    t = t[:e] + ' ' + add + t[e:]
    s = s[:a] + t + s[b:]


TIP_TREE = 'Planned: the drawn tree is not built; the beta Map is the nested list'
TIP_REVIEW = 'Planned: the beta has no Review tab; this view is drawn here and is reached another way'
TREE = ('<div class="cmplnote"><span class="cmpl" title="%s">Planned</span>'
        '<span>The beta Map is the nested list, at every width.</span></div>' % TIP_TREE)
TREE_ABS = TREE.replace('class="cmplnote"', 'class="cmplnote cmabs"')
RV = '<span class="cmpl cmrvp" title="%s">Planned</span>' % TIP_REVIEW
REVIEW_NOTE = ('This view is Planned: the beta has no Review tab, so it is drawn here and is reached another way '
               '(the Crew tabs are Approvals, Trust, Background, Inbox, Flow, Board, Map and Lanes).')

# ---- CSS: one small scoped block (the note line under a drawn tree, and the Planned pill in a Review view header)
MARK = '/* crew-motion-ids */'
CSS = (MARK + '\n.cmplnote{display:flex;align-items:center;gap:8px;margin:8px 16px 0;font-size:11.5px;line-height:1.3;color:var(--t3)}\n'
       '.cmlanes .cmplnote{position:absolute;left:16px;bottom:34px;margin:0}\n'
       '.cmrvp{margin-left:10px;vertical-align:middle}\n'
       '.cmstackh .cmrvp{align-self:center;margin-left:4px}\n'
       '.cmcolh .cmrvp{margin-left:0}\n'
       '.cmplnote.cmabs{position:absolute;left:16px;bottom:12px;margin:0}\n')
if MARK in s:
    k = s.index(MARK)
    s = s[:k] + CSS + s[s.index('</style>', k):]
else:
    k = s.index('</style>')
    s = s[:k] + CSS + s[k:]

# ---- lede: engines are ids
if 'Engines are named by their id (claude, codex, opencode), as the service gives them.</p>' not in s:
    rep('Crew is a Preview and the demos show example data.</p>',
        'Crew is a Preview and the demos show example data. Engines are named by their id (claude, codex, opencode), as the service gives them.</p>', 1)

# ================================================================== 1 + 3: map-live (tree: ids, Planned, subagents, Cancel)
i = 'map-live'
rep('<b>Lead</b> Claude Code', '<b>Lead</b> claude', 2, i)
rep('<b>Claude Code</b> Sonnet 5.5', '<b>claude</b> Sonnet 5.5', 2, i)
rep('<b>Codex</b> GPT-5.5 · Medium', '<b>codex</b> GPT-5.5 · Medium', 2, i)
rep('<b>OpenCode</b> ACP', '<b>opencode</b> ACP', 2, i)
rep('<div class="cmnone" style="left:512px;top:125px">Subagents not reported</div>',
    '<div class="cmnone" style="left:512px;top:125px">Subagents reported · none running</div>', 2, i)
rep('max-width:760px;height:348px', 'max-width:760px;height:372px', 2, i)
rep('<span class="cmbtn">Reassign</span></span></div></div></main>',
    '<span class="cmbtn">Reassign</span></span></div>' + TREE + '</div></main>', 2, i)
rep('Codex and OpenCode (ACP) workers show “Subagents not reported”, and nothing here says live for an ACP worker.',
    'claude and codex report their subagents (codex shows “Subagents reported” while none run); opencode, over ACP, shows '
    '“Subagents not reported”, and nothing here says live for an ACP worker.', 1, i)
rep('on the Crew map Cancel reads “Available when the write route ships” and Reassign is After the beta.',
    'on a node Cancel reads “Use the Board card” and Reassign is After the beta.', 1, i)
note(i, 'The drawn tree is Planned: the beta Map is the nested list, at every width (crew-map-list in Crew Designs), and its '
        'rows say the same states in the same words.', 'The drawn tree is Planned')

# ================================================================== 1 + 3: lanes-messages (swim lanes are Planned)
i = 'lanes-messages'
rep('<b>Lead</b>Claude Code · L2', '<b>Lead</b>claude · L2', 2, i)
rep('<b>Codex</b>L2 steerable', '<b>codex</b>L2 steerable', 2, i)
rep('<b>OpenCode</b>ACP', '<b>opencode</b>ACP', 2, i)
rep('(Codex and Claude Code)', '(claude and codex)', 2, i)
rep('<div class="cmcap">Solid blue',
    '<div class="cmplnote"><span class="cmpl" title="Planned: the beta Lanes tab is the lanes listed beside a list of messages">'
    'Planned</span><span>The swim lanes with arrows are Planned: the beta Lanes tab lists the lanes beside its messages.</span></div>'
    '<div class="cmcap">Solid blue', 2, i)
note(i, 'The swim lanes with arrows are Planned: the beta Lanes tab lists the lanes (the lead, then each member with its engine '
        'and model) beside a list of messages in time order, each one line and never its text.', 'The swim lanes with arrows are Planned')

# ================================================================== 1: lease-transfer (Crew Designs: Lease frames, ids)
i = 'lease-transfer'
rep('<b>Claude Code</b> Sonnet 5.5</div>', '<b>claude</b> · Sonnet 5.5</div>', 2, i)
rep('<b>Codex</b> GPT-5.5</div>', '<b>codex</b> · GPT-5.5</div>', 2, i)
rep('moved to Codex · approved by the lead', 'moved to codex · approved by the lead', 2, i)

# ================================================================== 1: board-move (card text, also inside the sequence)
i = 'board-move'
rep('<div class="m">Claude Code ', '<div class="m">claude ', None, i)
rep('<div class="m">Codex ', '<div class="m">codex ', None, i)
rep('<div class="m">OpenCode ', '<div class="m">opencode ', None, i)
rep('&quot;Codex &lt;span', '&quot;codex &lt;span', None, i)

# ================================================================== 1: flow-fanout, flow-stages
i = 'flow-fanout'
rep('Claude Code · Sonnet 5.5', 'claude · Sonnet 5.5', None, i)
rep('Claude Code · Haiku 5.5', 'claude · Haiku 5.5', None, i)
rep('Codex · GPT-5.5 · separate run', 'codex · GPT-5.5 · separate run', None, i)
rep('OpenCode · ACP', 'opencode · ACP', None, i)
i = 'flow-stages'
rep('Routed to Claude Code (why:', 'Routed to claude (why:', None, i)
rep('Build running on Claude Code.', 'Build running on claude.', None, i)

# ================================================================== 1 + 3: join-member (harness list as ids; the member node is the drawn tree)
i = 'join-member'
rep('Claude Code · Codex · OpenCode · Other', 'claude · codex · opencode · Other', 2, i)
rep('max-width:700px;height:312px', 'max-width:700px;height:336px', 2, i)
rep('Subagents not reported</div></div></div></div></main>', 'Subagents not reported</div></div></div>' + TREE_ABS + '</div></main>', 2, i)
note(i, 'The member node and its L0 chip are Planned: the beta Map is the nested list, and no source reports a member’s level yet.',
     'The member node and its L0 chip are Planned')

# ================================================================== 2: Review views carry Planned (the beta has no Review tab)
i = 'review-actions'
rep('2 to review</span></span></div>', '2 to review</span></span>' + RV + '</div>', 2, i)
note(i, REVIEW_NOTE, 'This view is Planned')
i = 'digest-arrives'
rep('<b>Crew</b><span class="cmmut">Inbox</span></div>', '<b>Crew</b><span class="cmmut">Review · Digest</span>' + RV + '</div>', 2, i)
rep('a summary arrives at the top of the inbox:', 'a summary arrives as the Digest:', 1, i)
note(i, REVIEW_NOTE, 'This view is Planned')
i = 'merge-queue'
rep('<div class="cmcolh">Merge queue</div>', '<div class="cmcolh">Merge queue ' + RV + '</div>', 2, i)
rep('<div class="cmcolh">Review queue</div>', '<div class="cmcolh">Review queue ' + RV + '</div>', 2, i)
note(i, REVIEW_NOTE, 'This view is Planned')
for i in ('main-broke', 'main-asks'):
    rep('</span></span></span></div><div class="cmcmrail">', '</span></span></span>' + RV + '</div><div class="cmcmrail">', 2, i)
    note(i, REVIEW_NOTE, 'This view is Planned')

# ================================================================== rules table
i = 'rules'
rep('and Codex and ACP workers show “Subagents not reported”, never an empty tree.',
    'and ACP workers show “Subagents not reported”, never an empty tree (claude and codex report theirs).', 1, i)
rep('People cancel or reassign; they do not drag a card between states.',
    'People can cancel a card once the write route ships; Reassign is After the beta. They do not drag a card between states.', 1, i)

if s != orig:
    open(P, 'w', encoding='utf-8').write(s)
left = [m for m in re.findall(r'Claude Code|Codex|OpenCode|Cursor|Kimi|Goose|Worker \d', s)]
print('display names left in the page:', len(left), sorted(set(left)))
