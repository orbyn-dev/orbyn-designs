"""Final visual pass, step 3, group thread-* (20 frames) (2026-11-13).
Idempotent; run from the repo root. Edits artifacts/engineer-designs.html only.

Frames (the 20 thread-* sections that had no full by-eye pass): thread-menu, thread-empty, thread-tools-problem, thread-header-menu,
thread-header-menu-snooze and the 15 pull request chip frames thread-prs-* (one, link by number, not found, three, unlink on hover,
watch, loading, refresh failed, GitLab, offline, none linked, keyboard focus, focus after closing, inline in the Details popover,
phone). The 20 thread-details* and thread-tools* frames of this group were passed in #181, #191 and #220.

Defects found by the strict by-eye pass (every image opened, Light, Dark and Dim):
  H1  thread status contradicted the thread: the open thread's row in the left bar spun in 17 frames where the thread header says
      Done (16 frames) or Ready (thread-prs-empty)
  H2  thread-prs-inline had no Details popover: since #135 removed the old Details card from the side panel the frame showed a thread
      with a PRs chip and no popover, although the frame is "the Pull requests row in the Details popover, listed inline"
  H3  the popover of five pull request frames (watch, refresh failed, GitLab, offline, keyboard focus) lacked the footer row
      "Link a pull request…" that the same popover has in three other frames and that their descriptions name
  H4  thread-prs-link-by-number typed #142 into "Link a pull request" while #142 is already the thread's linked pull request
"""
import re

P = 'artifacts/engineer-designs.html'
h = open(P, encoding='utf-8').read()


def span(i):
    s = h.index('<section id="%s"' % i)
    return s, h.index('</section>', s) + 10


def sec(i):
    s, e = span(i)
    return h[s:e]


def put(i, t):
    global h
    s, e = span(i)
    h = h[:s] + t + h[e:]


def sub(i, old, new, count=1):
    """Replace old by new inside section i; a no-op when the new text is already there."""
    t = sec(i)
    if old not in t:
        assert new in t, (i, old[:90])
        return
    put(i, t.replace(old, new) if count == 0 else t.replace(old, new, count))


def add_desc(i, sentence):
    t = sec(i)
    if sentence in t:
        return
    k = t.index('</p>')
    put(i, t[:k] + ' ' + sentence + t[k:])


IDS = ['thread-menu', 'thread-empty', 'thread-tools-problem', 'thread-header-menu', 'thread-header-menu-snooze',
       'thread-prs-one', 'thread-prs-link-by-number', 'thread-prs-link-by-number-error', 'thread-prs-three',
       'thread-prs-unlink-hover', 'thread-prs-watch', 'thread-prs-loading', 'thread-prs-refresh-failed',
       'thread-prs-refresh-failed-gitlab', 'thread-prs-offline', 'thread-prs-empty', 'thread-prs-focus',
       'thread-prs-focus-closed', 'thread-prs-inline', 'thread-prs-phone']
for i in IDS:
    assert '<section id="%s"' % i in h, i

# ------------------------------------------------------------------ H1 left-bar row follows the thread
ROW = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>'
ROW_NOW = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n">now</span></div>'
KEEP_WORKING = ('thread-menu',)      # the header says Working · 42s, the row spins
for i in IDS:
    t = sec(i)
    if i in KEEP_WORKING:
        assert 'Working' in t, i
        continue
    if ROW in t:
        assert ('Done' in t) or ('Ready' in t), i
        put(i, t.replace(ROW, ROW_NOW, 1))
    else:
        # no left bar (thread-empty, the phone) or already fixed
        assert (ROW_NOW in t) or ('class="nav sub' not in t), i

# The 16 thread-details* and thread-tools* frames passed earlier (#181, #191, #220) carry the same defect: their header says Done
# (14 frames), Ready (thread-details-empty) or Usage limit reached (thread-details-limit-reached) while the row spins.
SIBLINGS = [i for i in re.findall(r'<section id="(thread-(?:details|tools)[a-z-]*)"', h) if i not in IDS]
assert len(SIBLINGS) == 20, len(SIBLINGS)
fixed_siblings = 0
for i in SIBLINGS:
    t = sec(i)
    if ROW in t:
        st = re.search(r'<span class="status">(.*?)</span></span><div class="acts">', t, re.S).group(1)
        st = re.sub(r'<[^>]+>', '', st).strip()
        assert st.startswith(('Done', 'Ready', 'Usage limit reached')), (i, st)
        put(i, t.replace(ROW, ROW_NOW, 1))
        fixed_siblings += 1
print('sibling rows fixed this run:', fixed_siblings)

# ------------------------------------------------------------------ H5 thread-details-menu draws the Rows menu it describes
# The frame is "Details popover, right-click menu" and its text describes the checkable Rows menu with Reset to default at the
# bottom, but the render showed the popover alone (the menu was lost in the shell redesign). The menu is the one of s-x-general-rows.
t = sec('s-x-general-rows')
a = t.index('<div class="menu" role="menu" aria-label="Rows"')
b = t.index('Reset to default', a)
b = t.index('</div></div>', b) + len('</div></div>')
ROWS_MENU = t[a:b]
assert ROWS_MENU.count('menuitemcheckbox') == 10 and ROWS_MENU.endswith('</div></div>')
ROWS_MENU = ROWS_MENU.replace('style="width:220px;box-shadow:0 0 0 1px var(--line2),0 12px 32px rgba(0,0,0,.14);background:var(--main);'
                              'border-radius:12px;padding:6px;z-index:5;position:absolute;right:0;top:34px;"',
                              'style="width:220px;box-shadow:0 0 0 1px var(--line2),0 12px 32px rgba(0,0,0,.14);background:var(--main);'
                              'border-radius:12px;padding:6px;z-index:50;position:absolute;right:128px;top:112px;"', 1)
assert 'z-index:50' in ROWS_MENU and 'right:128px;top:112px' in ROWS_MENU
t = sec('thread-details-menu')
if 'aria-label="Rows"' not in t:
    assert t.count('</main>') == 1
    put('thread-details-menu', t.replace('</main>', ROWS_MENU + '</main>', 1))
else:
    put('thread-details-menu', t.replace('z-index:6;position:absolute;right:128px;top:112px;', 'z-index:50;position:absolute;right:128px;top:112px;'))

# ------------------------------------------------------------------ H6 a Codex thread shows a Codex model in its composer
# thread-tools-codex is "the same tab for a Codex thread" (its Tools tab header says Codex) but the composer's model pill said
# Opus 5.5, while the Codex frames next to it (thread-details-limit-near, -limit-reached) say GPT-5.5.
sub('thread-tools-codex', '<span class="pick">Opus 5.5<svg', '<span class="pick">GPT-5.5<svg')

# ------------------------------------------------------------------ H2 the Details popover of thread-prs-inline
t = sec('thread-prs-three')
a = t.index('<div class="prr"')
b = t.index('<div class="ft">')
ROWS_AND_LINK = t[a:b]                       # three rows and the "Link a pull request…" footer row
FT = t[b:t.index('</div></div>', b) + len('</div></div>')]
assert 'Link a pull request' in ROWS_AND_LINK and FT.startswith('<div class="ft">') and 'Refresh' in FT
FT = FT[:FT.index('</div>', FT.index('class="r"')) + 6]      # the footer div only
INLINE_POP = (
    '<div class="prpop" role="dialog" aria-label="Thread details" style="right:96px;top:34px;padding:0;background:none;'
    'box-shadow:none;width:392px"><div class="dcard" role="group" aria-label="Thread details"><div class="dh">Details</div>'
    '<div class="drow" role="button" tabindex="0" aria-label="Branch"><svg class="ic sm" aria-hidden="true"><use href="#i-branch"/></svg>'
    '<span class="dl">Branch</span><span class="dv"><span class="row1"><span class="mono" style="font-size:11.5px">fix/login</span></span>'
    '<small>~/orbyn-engineering</small></span></div>'
    '<div class="drow" role="button" tabindex="0" aria-expanded="true" aria-label="Pull requests"><svg class="ic sm" aria-hidden="true">'
    '<use href="#i-pr"/></svg><span class="dl">Pull requests</span><span class="dv"><span class="row1"><span class="t2">3 pull requests'
    '</span></span></span><svg class="ic sm" aria-hidden="true"><use href="#i-down"/></svg></div>'
    '<div class="dpr">' + ROWS_AND_LINK + FT + '</div></div></div>')
t = sec('thread-prs-inline')
if 'aria-label="Thread details"' not in t:
    assert t.count('</aside></main>') == 1
    t = t.replace('</aside></main>', '</aside>' + INLINE_POP + '</main>', 1)
    t = t.replace('<span class="dbtn" role="button" aria-haspopup="dialog" aria-pressed="false" aria-label="Details">',
                  '<span class="dbtn on" role="button" aria-haspopup="dialog" aria-pressed="true" aria-label="Details">', 1)
    put('thread-prs-inline', t)
add_desc('thread-prs-inline', 'The Details button is pressed while the popover is open.')

# ------------------------------------------------------------------ H3 the popover keeps its "Link a pull request…" row
LINK = ('<div role="button" tabindex="0" aria-label="Link a pull request" style="display:flex;align-items:center;gap:8px;'
        'padding:8px 14px;border-top:1px solid var(--line);color:var(--t2);font-size:12.5px">'
        '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg>Link a pull request…</div>')
LINK_MUTED = LINK.replace('font-size:12.5px"', 'font-size:12.5px;opacity:.5"')
for i in ('thread-prs-watch', 'thread-prs-focus', 'thread-prs-refresh-failed', 'thread-prs-refresh-failed-gitlab',
          'thread-prs-offline'):
    t = sec(i)
    if 'Link a pull request' in t.replace(sec(i)[:sec(i).index('<div class="stage">')], ''):
        continue
    k = t.index('<div class="ft">')
    put(i, t[:k] + (LINK_MUTED if i == 'thread-prs-offline' else LINK) + t[k:])
add_desc('thread-prs-offline', 'Link a pull request… is muted too, because finding the pull request needs the network.')

# ------------------------------------------------------------------ H4 link a pull request that is not linked yet
sub('thread-prs-link-by-number', '<span class="mono" style="color:var(--t1)">142</span>',
    '<span class="mono" style="color:var(--t1)">143</span>')

open(P, 'w', encoding='utf-8').write(h)
print('ok')
