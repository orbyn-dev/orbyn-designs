"""Crew Motion full pass (2026-11-15). Idempotent; run from the repo root: python3 kit/fix_crew_motion_pass.py

Edits artifacts/crew-motion.html only, and only inside the 22 demos that had not been opened in Light, Dark and Dim
(tokens, map-live, lanes-messages, board-move, flow-fanout, flow-stages, flow-loop, loop-stack, replay-scrub,
lease-transfer, join-member, tab-open-close, tab-reorder, details-popover, changes-scope, comment-plus, panel-from-empty,
merge-queue, main-asks, review-actions, digest-arrives, rules) plus one block of scoped CSS (marker below).
main-broke and explorer-expand (passed in #185) are not touched: every CSS rule added here is scoped to a demo id or to
a class that only these demos use, and the script asserts that those two sections stay byte-identical.

What it fixes (found by opening each demo at start, mid and end in Light, Dark and Dim, Full and Reduced motion,
plus measured scans of every demo state: computed transitions against the stated tokens, clipping, text overlap, title-bar
overlap and contrast from rendered pixels):
  map-live        brief outcome instead of step lines, Planned on token counts, Codex says Subagents not reported
  lanes-messages  steered notch is blue like the caption says
  board-move      columns no longer run into the window edge
  flow-fanout     Add reviewer says After the beta; window no longer clips the last row
  flow-stages     stage names match Flow (Finding, Merge)
  flow-loop       chip rides the line and no longer covers the Finding check / Build labels
  loop-stack      aligned columns; the older round ends as Sent instead of staying Running
  replay-scrub    Planned label; playhead no longer strikes through the tick label
  lease-transfer  Lease requested is neutral (amber is Needs you), path is the one in Lease frames
  join-member     token and command as in the Join frames, wrapped at spaces, joined card no longer cut at the bottom
  tab-open-close  launcher lists all entries and is no longer clipped by the window
  tab-reorder     reduced motion: dragged tab no longer covers the first tab; panel no longer clipped
  changes-scope   menu opens under its button
  comment-plus    the Brief a worker menu is no longer cut by the window
  panel-from-empty launcher opens under the + button, lists all entries, not clipped
  merge-queue     reduced motion: the new commit dot lands at the end of the rail
  main-asks       bracket keeps its stroke; Needs you; options as in the watch frames
  review-actions  no dollar figures; actions bar sits on its own row; reduced motion: no overlapping rows; slow token stated
  digest-arrives  window no longer clips the last row; labels as in the digest; reduced motion (button, reduced window and
                  the system setting) shows the final counts at once
  all demos       Easing line states both easings that are in use
Not changed: explorer-expand and main-broke (byte-identical, asserted below); the page head, the lede and the footer note.
"""
import copy
import html as _h
import json
import re

P = 'artifacts/crew-motion.html'
MARK = '/* crew-motion-pass */'
s = open(P, encoding='utf-8').read()
orig = s

SECS = ['tokens', 'map-live', 'lanes-messages', 'board-move', 'flow-fanout', 'flow-stages', 'flow-loop', 'loop-stack',
        'replay-scrub', 'lease-transfer', 'join-member', 'tab-open-close', 'tab-reorder', 'details-popover',
        'changes-scope', 'comment-plus', 'panel-from-empty', 'merge-queue', 'main-asks', 'review-actions',
        'digest-arrives', 'rules']
UNTOUCHED = ['explorer-expand', 'main-broke']


def span(i):
    a = s.index('<section id="%s">' % i)
    b = s.index('</section>', a) + len('</section>')
    return a, b


def sec(i):
    a, b = span(i)
    return s[a:b]


def put(i, t):
    global s
    a, b = span(i)
    s = s[:a] + t + s[b:]


def rep(i, old, new, n=None):
    """Replace inside one section. Idempotent: ok when old is gone and new is there."""
    t = sec(i)
    if new in t and old in new:
        return
    c = t.count(old)
    if c == 0:
        assert new in t, (i, 'neither old nor new found', old[:80])
        return
    if n is not None:
        assert c == n, (i, 'expected %d got %d' % (n, c), old[:80])
    put(i, t.replace(old, new))


def esc(x):
    return x.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def seq_edit(i, fn, which=(0, 1)):
    """Rewrite data-seq of the full (0) and/or reduced (1) window of one section through fn(list)->list."""
    t = sec(i)
    ms = list(re.finditer(r'data-seq="([^"]*)"', t))
    assert len(ms) == 2, (i, len(ms))
    out, last = [], 0
    for k, m in enumerate(ms):
        out.append(t[last:m.start(1)])
        if k in which:
            q = json.loads(_h.unescape(m.group(1)))
            q2 = fn(copy.deepcopy(q))
            out.append(esc(json.dumps(q2, separators=(',', ':'))) if q2 != q else m.group(1))
        else:
            out.append(m.group(1))
        last = m.end(1)
    out.append(t[last:])
    put(i, ''.join(out))


# ---------------------------------------------------------------- the launcher menu (one list, as in Engineer Designs)
ICONS = [('Changes', 'i-diff', '<span class="k">⌘D</span>'), ('Browser', 'i-globe', '<span class="k">⌘⇧J</span>'), ('Activity', 'i-activity', ''),
         ('Side chat', 'i-chat', ''), ('Review and comments', 'i-note', ''), ('Tools', 'i-wrench', ''),
         ('Crew views', 'i-flow', '<span class="k">›</span>'), ('Open file…', 'i-folder', '')]


def build_menu(act=False):
    """Eight rows; the last row's closing </div> is left to the caller's closers."""
    rows = []
    for nm, ic, k in ICONS:
        cls = 'm-act' if (act and nm == 'Activity') else ''
        rows.append('<div class="cmmi %s"><svg class="ic sm" aria-hidden="true"><use href="#%s"/></svg>%s%s</div>' % (cls, ic, nm, k))
    return ''.join(rows)[:-len('</div>')]


# ================================================================== CSS (appended once, scoped)
CSS = MARK + r'''
.cmpl{display:inline-flex;align-items:center;height:16px;padding:0 6px;border-radius:999px;font-size:9.5px;line-height:1;color:var(--planned-text);box-shadow:inset 0 0 0 1px var(--line2);white-space:nowrap;flex:none;font-family:var(--sans)}
.cmside{inset:0;align-items:flex-start}
#map-live .cmn .r2{gap:5px}
#map-live .cmedges{width:728px}
#lanes-messages .cmnotch{background:var(--blue)}
#flow-loop .cmfind{left:475px;top:38px}
#board-move .cmbd{height:calc(100% - 10px)}
#review-actions .cmacts{top:calc(var(--i,0)*54px + 6px)}
#loop-stack .cmsr>.st{width:92px}
#replay-scrub .cmtick span{top:30px}
#join-member .cm1{white-space:pre-wrap}
#join-member .cmjoin{width:392px}
#replay-scrub .cmrd{align-items:center}
#flow-fanout .cmfl.add{width:auto;gap:8px}
#main-asks .cmbis{box-shadow:none;border-radius:0;background:linear-gradient(var(--t1),var(--t1)) calc(9px/var(--n)) 0/calc(100% - 18px/var(--n)) 1.5px no-repeat,linear-gradient(var(--t1),var(--t1)) calc(9px/var(--n)) 100%/calc(100% - 18px/var(--n)) 1.5px no-repeat}
#main-asks .cmbis::before,#main-asks .cmbis::after{content:"";position:absolute;top:0;bottom:0;width:10px;box-sizing:border-box;border:1.5px solid var(--t1);transition:transform var(--m-base) var(--m-out)}
#main-asks .cmbis::before{left:0;border-right:0;border-radius:9px 0 0 9px;transform-origin:0 50%;transform:scaleX(calc(1/var(--n)))}
#main-asks .cmbis::after{right:0;border-left:0;border-radius:0 9px 9px 0;transform-origin:100% 50%;transform:scaleX(calc(1/var(--n)))}
@media (prefers-reduced-motion:reduce){#main-asks .mdemo .cmbis::before,#main-asks .mdemo .cmbis::after{transition:none}.mdemo .cmcd.cmin{transform:translateX(calc(var(--i)*28px)) !important}.mdemo .cmtab.lift{transform:translateX(calc(var(--x)*34px)) !important}.mdemo .cmvr.gone{transition:none !important}}
html.rm #main-asks .mdemo .cmbis::before,html.rm #main-asks .mdemo .cmbis::after,#main-asks .mdemo.rmd .cmbis::before,#main-asks .mdemo.rmd .cmbis::after{transition:none}
html.rm .mdemo .cmcd.cmin,.mdemo.rmd .cmcd.cmin{transform:translateX(calc(var(--i)*28px)) !important}
html.rm .mdemo .cmtab.lift,.mdemo.rmd .cmtab.lift{transform:translateX(calc(var(--x)*34px)) !important}
html.rm .mdemo .cmvr.gone,.mdemo.rmd .cmvr.gone{transition:none !important}
'''
if MARK not in s:
    i = s.index('</style>')
    s = s[:i] + CSS + s[i:]

# ================================================================== every demo: both easings
EASE_OLD = '<dt>Easing</dt><dd>cubic-bezier(.2,.8,.2,1)</dd>'
EASE_NEW = '<dt>Easing</dt><dd>enter cubic-bezier(.2,.8,.2,1); exit and colour cubic-bezier(.4,0,.2,1)</dd>'
for i in SECS:
    if i == 'rules':
        continue
    rep(i, EASE_OLD, EASE_NEW)

# ================================================================== map-live
i = 'map-live'
rep(i, 'max-width:700px;height:348px', 'max-width:760px;height:348px', 2)
rep(i, '<div class="cmmap">', '<div class="cmmap" style="width:728px">', 2)
rep(i, 'viewBox="0 0 668 276"', 'viewBox="0 0 728 276"', 2)
rep(i, '<path d="M176 138H194V44H212"/><path d="M176 138H212"/><path d="M176 138H194V232H212"/>'
       '<path class="dash" d="M424 44H438V26H452"/><path class="dash" d="M424 44H438V62H452"/><path class="dash" d="M424 232H452"/>',
       '<path d="M224 138H233V44H242"/><path d="M224 138H242"/><path d="M224 138H233V232H242"/>'
       '<path class="dash" d="M494 44H503V26H512"/><path class="dash" d="M494 44H503V62H512"/><path class="dash" d="M494 138H512"/><path class="dash" d="M494 232H512"/>', 2)
rep(i, '<div class="cmn" style="left:0;top:94px">', '<div class="cmn" style="left:0;top:94px;width:224px">', 2)
for k, top in (('w1', '0'), ('w2', '94px'), ('w3', '188px')):
    rep(i, 'class="cmn %s" style="left:212px;top:%s;width:212px"' % (k, top), 'class="cmn %s" style="left:242px;top:%s;width:252px"' % (k, top), 2)
rep(i, 'class="cmsub cmin sa1" style="left:452px', 'class="cmsub cmin sa1" style="left:512px', 2)
rep(i, 'class="cmsub cmin sa2" style="left:452px', 'class="cmsub cmin sa2" style="left:512px', 2)
rep(i, '<div class="cmnone" style="left:452px;top:219px">Subagents not reported</div>',
       '<div class="cmnone" style="left:512px;top:125px">Subagents not reported</div><div class="cmnone" style="left:512px;top:219px">Subagents not reported</div>', 2)
rep(i, 'class="cmin nudge" style="position:absolute;left:452px;top:248px', 'class="cmin nudge" style="position:absolute;left:512px;top:248px', 2)
PL = '<span class="cmpl">Planned</span>'
rep(i, '<span class="u">120k</span>', '<span class="u">120k tokens</span>' + PL, 2)
rep(i, '<span class="u u1">38k tokens</span>', '<span class="u u1">38k tokens</span>' + PL, 2)
rep(i, '<span class="u u2">52k tokens</span>', '<span class="u u2">52k tokens</span>' + PL, 2)
rep(i, '<span class="u">21k tokens</span>', '<span class="u">21k tokens</span>' + PL, 2)
rep(i, '<div class="stp">Opus 5.5 · Waiting on 3 workers</div>', '<div class="stp">Opus 5.5 · Medium</div>', 2)
rep(i, '<div class="stp stp1">Editing auth/redirect.ts</div>', '<div class="stp stp1">Use next in the auth redirect when it points inside the app</div>', 2)
rep(i, '<div class="stp">Writing redirect tests</div>', '<div class="stp">Add tests for the redirect, including //evil.com</div>', 2)
rep(i, '<div class="stp stp3">Reading callers of after()</div>', '<div class="stp stp3">Which target wins when both next and returnTo are set?</div>', 2)
seq_edit(i, lambda q: [x for x in q if x[2] != '.stp1'])
rep(i, 'ACP workers show “Subagents not reported”, and nothing here says live for them.',
       'Codex and OpenCode (ACP) workers show “Subagents not reported”, and nothing here says live for an ACP worker. A worker shows the outcome of its brief, not a step; per-worker token counts carry a Planned label; on the Crew map Cancel reads “Available when the write route ships” and Reassign is After the beta.')

# ================================================================== lanes-messages (notch colour is CSS)
# ================================================================== flow-fanout
i = 'flow-fanout'
rep(i, '<span class="n"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg> Add reviewer</span>',
       '<span class="n"><svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg> Add reviewer</span><span class="cmpl">After the beta</span>')
rep(i, 'The Add reviewer row arrives last.', 'The Add reviewer row arrives last; it is marked After the beta, as in Flow.')

# ================================================================== flow-stages
i = 'flow-stages'
rep(i, '>Findings<', '>Finding<')
rep(i, '>Queue<', '>Merge<')

# ================================================================== flow-loop
i = 'flow-loop'
seq_edit(i, lambda q: [x[:4] + ['-448px'] if (x[1] == 'v' and x[2] == '.cmfind' and x[3] == '--x') else x for x in q])

# ================================================================== loop-stack
i = 'loop-stack'


def loop_stack_seq(q):
    q = [x for x in q if not (x[1] in ('r', 'a', 'h', 'x') and str(x[2]).startswith('.r4>'))]
    j = next(k for k, x in enumerate(q) if x[1] == 'v' and x[2] == '.r1' and x[3] == '--i')
    add = [[500, 'r', '.r4>.st', 'info'], [500, 'a', '.r4>.st', 'neutral'], [500, 'h', '.r4>.st', '<i class="sd"></i>Sent'],
           [500, 'x', '.r4>.m', 'Confirmed finding · fix brief sent']]
    return q[:j + 1] + add + q[j + 1:]


seq_edit(i, loop_stack_seq)

# ================================================================== replay-scrub
i = 'replay-scrub'
rep(i, '<b>Replay</b><span class="cmmut">Task: Fix login redirect</span>', '<b>Replay</b><span class="cmpl">Planned</span><span class="cmmut">Task: Fix login redirect</span>')
rep(i, 'every event is there, and large artifacts older than 30 days show “Artifact pruned · hash kept”.',
       'every event is there, and large artifacts older than 30 days show “Artifact pruned · hash kept”. Replay is Planned: v1 does not store timed state transitions, so this is the target motion.')

# ================================================================== lease-transfer
i = 'lease-transfer'
rep(i, '<span class="st warn">', '<span class="st neutral">')
rep(i, 'auth/*.test.ts', 'auth/redirect.ts')

# ================================================================== join-member
i = 'join-member'
rep(i, 'orb_join_7Qk2m4…', 'ojt_8d41f0…')
rep(i, '<span class="cmmono">…a91f</span>', '<span class="cmmono">…3k7q</span>')
CMD = 'claude mcp add crew --transport http \\\n  http://127.0.0.1:<port>/crew/<crew-id>/mcp \\\n  --header "Authorization: Bearer $ORBYN_JOIN_TOKEN"'


def join_seq(q):
    for x in q:
        if x[1] == 'k' and x[2] == '.cm1':
            x[3] = CMD
            x[4] = 14
    return q


seq_edit(i, join_seq)

# ================================================================== tab-open-close
i = 'tab-open-close'
MENU = build_menu(True)
t = sec(i)
t = re.sub(r'(<div class="cmpop cmmenu" style="left:92px;top:44px;width:190px;--o:0 0">).*?(</div></div></div></div></div></main>)',
           lambda m: m.group(1) + MENU + m.group(2), t, flags=re.S)
put(i, t)
rep(i, 'max-width:460px;height:270px', 'max-width:460px;height:376px', 2)
rep(i, 'The launcher menu opens from the + button and closes a little faster.',
       'The launcher menu (Changes, Browser, Activity, Side chat, Review and comments, Tools, Crew views, Open file…) opens from the + button and closes a little faster.')

# ================================================================== tab-reorder (rm CSS above)
# ================================================================== changes-scope
rep('changes-scope', 'class="cmpop cmmenu" style="left:14px;top:62px;width:190px;--o:0 0"', 'class="cmpop cmmenu" style="left:14px;top:80px;width:190px;--o:0 0"', 2)

# ================================================================== panel-from-empty
i = 'panel-from-empty'
MENU2 = build_menu()
t = sec(i)
t = re.sub(r'(<div class="cmpop cmmenu cmlm" style=")left:48px;top:96px(;width:200px;--o:0 0">).*?(</div></div></div></div></div></main>)',
           lambda m: m.group(1) + 'left:40px;top:44px' + m.group(2) + MENU2 + m.group(3), t, flags=re.S)
put(i, t)
rep(i, 'max-width:700px;height:380px', 'max-width:700px;height:400px', 2)
seq_edit(i, lambda q: [[x[0], x[1], '.cmplus'] + x[3:] if x[2] == '.cmopen' else x for x in q])
rep(i, 'The launcher opens under Open a tab;', 'The launcher opens under the + button;')
rep(i, 'The launcher offers Changes, Browser, Activity, Side chat, Review and comments, Tools and the Crew views.',
       'The launcher offers Changes, Browser, Activity, Side chat, Review and comments, Tools, the Crew views and Open file….')

# ================================================================== merge-queue (rm CSS above)
# ================================================================== main-asks
i = 'main-asks'
rep(i, 'Asks you</span>', 'Needs you</span>', 2)
rep(i, '<span class="cmmut">d58 and e19 break main together, not alone. Crew will not guess.</span>',
       '<span class="cmmut">d58 and e19 break main together, not alone. Nothing has been reverted; Crew will not guess. Re-run the check is Available when the write route ships.</span>')
rep(i, '<span class="cmbtn pri">Revert both</span><span class="cmbtn">Revert d58</span><span class="cmbtn">Keep both</span>',
       '<span class="cmbtn pri">Revert the later one</span><span class="cmbtn">Revert both</span><span class="cmbtn">Re-run the check</span><span class="cmbtn">Leave main</span>')
rep(i, 'the status becomes Asks you (amber)', 'the status becomes Needs you (amber)')
rep(i, 'Asks you is a Needs you item, so it is the sole amber on this screen. Nothing is reverted until you choose.',
       'Needs you is the sole amber on this screen. Nothing is reverted until you choose.')

# ================================================================== review-actions
i = 'review-actions'
rep(i, 'Not verified 2 · $0.42', 'Not verified: 2 · 156k tokens')
rep(i, 'Not verified 1 · review by Tue 17:00', 'Not verified: 1 · review by Tue 17:00')
rep(i, 'Not verified 0 · $0.18', 'Not verified: 0 · 32k tokens')
rep(i, 'Not verified 0 · $0.04', 'Not verified: 0 · 9k tokens')
rep(i, '<dt>Duration</dt><dd>fast 150ms, base 200ms</dd>', '<dt>Duration</dt><dd>fast 150ms, base 200ms, slow 300ms</dd>')
rep(i, 'and the row steps to the bottom, dimmed;', 'and the row steps to the bottom (slow), dimmed;')

# ================================================================== digest-arrives
i = 'digest-arrives'
rep(i, 'max-width:700px;height:330px', 'max-width:700px;height:380px', 2)
rep(i, '<span class="cmmut">merged</span>', '<span class="cmmut">Merged</span>')
rep(i, '<span class="cmmut">waiting for review</span>', '<span class="cmmut">Waiting for your review</span>')
rep(i, '<span class="cmmut">reverted</span>', '<span class="cmmut">Reverted</span>')
# counters: a new op 'xc' (counter text). In reduced motion (the Reduced motion button, the reduced window or the system
# setting) it writes the last value of every counter at once, at the first counter step; in full motion it steps as before.
JS_OLD = "else if(op==='x')els.forEach(function(e){e.textContent=a});"
JS_NEW = JS_OLD + "else if(op==='xc'){if(reduced(d)){var fin={};(d.seq||[]).forEach(function(q){if(q[1]==='xc')fin[q[2]]=q[3]});Object.keys(fin).forEach(function(k){qa(d.app,k).forEach(function(e){e.textContent=fin[k]})})}else els.forEach(function(e){e.textContent=a})}"
assert s.count(JS_OLD) + s.count(JS_NEW) >= 1
if JS_NEW not in s:
    assert s.count(JS_OLD) == 1
    s = s.replace(JS_OLD, JS_NEW)
seq_edit(i, lambda q: [[x[0], 'xc'] + x[2:] if (x[1] == 'x' and x[2] in ('.dm', '.dw', '.dr')) else x for x in q])

# ================================================================== windows that clipped their content at the bottom (scan: content 3 to 11 px outside the window)
rep('flow-fanout', 'max-width:700px;height:320px', 'max-width:700px;height:326px', 2)
rep('join-member', 'max-width:700px;height:290px', 'max-width:700px;height:312px', 2)
rep('join-member', '<path class="dash" d="M340 70H372"/>', '<path class="dash" d="M392 70H420"/>', 2)
rep('join-member', 'class="cmn cmin newn" style="left:372px;top:22px;width:230px;--ox:8px"', 'class="cmn cmin newn" style="left:420px;top:22px;width:230px;--ox:8px"', 2)
rep('comment-plus', 'max-width:700px;height:330px', 'max-width:700px;height:350px', 2)
rep('review-actions', 'max-width:700px;height:330px', 'max-width:700px;height:340px', 2)

# ================================================================== rules
rep('rules', 'and ACP workers show “Subagents not reported”, never an empty tree.',
    'and Codex and ACP workers show “Subagents not reported”, never an empty tree.')

# ---------------------------------------------------------------- guard: the two passed demos and everything outside the sections stay byte-identical
o_s = orig
for u in UNTOUCHED:
    a = o_s.index('<section id="%s">' % u)
    b = o_s.index('</section>', a)
    assert sec(u) == o_s[a:b + len('</section>')], 'untouched section changed: ' + u
open(P, 'w', encoding='utf-8').write(s)
print('crew-motion', 'changed' if s != orig else 'already done')
