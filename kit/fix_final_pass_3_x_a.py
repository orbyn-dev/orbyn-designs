"""Final visual pass, step 3, third slice of the rest of Engineer Designs (2026-11-12).
Idempotent; run from the repo root. Edits artifacts/engineer-designs.html only.

Frames (42, document order):
  (a) the 12 pr-list-* frames that still drew the old one-field toolbar: pr-list-offline, -filtered, -running, -failed,
      -review, -no-review-data, -changes, -approved, -conflict, -merged, -closed, -draft
  (b) the first 30 x-* frames: x-files-edit .. x-chat-tool

Defects found by the strict by-eye pass (every image opened, Light, Dark, Dim):
  D1  x-browser-offline: the address bar said docs.acme.dev but the page chips named localhost:5173 and Storybook
  D2  x-browser-device: "Rotate" carried the key the app binds to Refresh preview (⌘R)
  D3  x-browser-pick: the note covered the Password field and the button that was picked
  D4  x-activity-empty: the thread beside "No activity yet" already showed Read 4 files and an Edit
  D5  x-activity-failed: no filter row and no call count (the running frame has both) and the first calls were missing
  D6  x-activity-running: "5 calls · 24s" over calls that add up to 23 s
  D7  x-side-error: "Couldn't answer" and the message wrapped into two columns of two lines
  D8  x-gate-running, -passed, -selected: the gate named four files and +62 -18 for a thread that changed two files
      (+5 -4) and a finding in a file the thread never touched; "3 findings" over two cards
  D9  x-panel-resized: the dashed snap guides ran through the chat, the composer and the diff
  D10 x-panel-tabs-more: the Side chat entry used another icon than its tab
  D11 x-panel-offline: the offline message sat against the header instead of in the middle of the panel
  D12 x-chat-attach: an invented "62%" on the upload; the thread said Done while the agent said it was still looking
  D13 x-chat-tool: "2 of 48 failed" where the same run fails 1 of 48 in the activity and terminal frames
  D14 pr-list-*: eleven frames drew the old one-field toolbar; pr-list-filtered drew a filter as a second tab
  D15 pr-list-no-review-data: the left bar counted pull requests that need you with no review data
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
    """Replace old by new inside section i (count=0: all); no-op when already done."""
    t = sec(i)
    if old not in t or (old in new and new in t):
        assert new in t, (i, old[:90])
        return
    put(i, t.replace(old, new) if count == 0 else t.replace(old, new, count))


# ---------------------------------------------------------------- D1 browser offline
sub('x-browser-offline',
    '<span class="fchip" style="background:var(--sel);color:var(--t1)">localhost:5173<span class="icb"',
    '<span class="fchip">localhost:5173<span class="icb"')
sub('x-browser-offline',
    '<span class="fchip">Storybook<span class="icb"',
    '<span class="fchip" style="background:var(--sel);color:var(--t1)">docs.acme.dev<span class="icb"')
sub('x-browser-offline',
    'An outside page shows a plain offline message and keeps the last good view.',
    'An outside page shows a plain offline message; its page chip stays open so the page can be tried again.')

# ---------------------------------------------------------------- D2 rotate has no key
sub('x-browser-device', 'Rotate<span class="k">⌘R</span>', 'Rotate')
sub('x-browser-device',
    'The page reflows in place, and the size is kept per page.',
    'The page reflows in place, and the size is kept per page. Rotate has no shortcut: ⌘R refreshes the preview.')

# ---------------------------------------------------------------- D3 the note sits below the picked element
sub('x-browser-pick', 'position:absolute;left:84px;top:238px', 'position:absolute;left:65px;top:326px')
sub('x-browser-pick',
    'The element is outlined and its selector and size are shown.',
    'The element is outlined and its selector and size are shown in a note below it, so the note never covers the element.')

# ---------------------------------------------------------------- D4 nothing to audit, nothing in the thread
t = sec('x-activity-empty')
if '<div class="steps">' in t:
    a = t.index('<div class="steps">')
    b = t.index('</div></div></div>', a)
    assert 'Read 4 files' in t[a:b + 20]
    t = t[:a] + t[b + len('</div></div>'):]
    put('x-activity-empty', t)
sub('x-activity-empty',
    'Before the first turn there is nothing to audit.',
    'Until the agent makes its first call (a read, a search, an edit or a command) there is nothing to audit.')

# ---------------------------------------------------------------- D6 the calls add up
sub('x-activity-running', '5 calls · 24s', '5 calls · 23s')

# ---------------------------------------------------------------- D5 failed: the same filter row and the first calls
HEAD = ('<div style="display:flex;gap:6px;padding:8px 12px"><span class="segx"><span class="on">All</span>'
        '<span class="">Commands</span><span class="">Edits</span></span>'
        '<span class="t3" style="margin-left:auto;font-size:12px">6 calls · 39s</span></div>')
ROWS = ('<div class="file" style="height:32px;"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg>'
        '<span style="width:46px" class="t3">Read</span><span class="nm mono" style="font-size:11.5px">auth/redirect.ts</span>'
        '<span class="num">0.1s</span></div>'
        '<div class="file" style="height:32px;"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg>'
        '<span style="width:46px" class="t3">Read</span><span class="nm mono" style="font-size:11.5px">auth/session.ts</span>'
        '<span class="num">0.1s</span></div>'
        '<div class="file" style="height:32px;"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>'
        '<span style="width:46px" class="t3">Search</span><span class="nm mono" style="font-size:11.5px">"next" in auth/</span>'
        '<span class="num">0.3s</span></div>')
t = sec('x-activity-failed')
FIRST = '<div class="pbody"><div style="display:flex;flex-direction:column;padding-top:6px;min-height:0;"><div class="file" style="height:32px;"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>'
if FIRST in t:
    t = t.replace(FIRST, '<div class="pbody"><div style="display:flex;flex-direction:column;padding-top:6px;min-height:0;">'
                  + HEAD + ROWS + '<div class="file" style="height:32px;"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>', 1)
    put('x-activity-failed', t)
else:
    assert '6 calls · 39s' in t
sub('x-activity-failed',
    'A failed call is red and opens its log inline. The log can go to the agent or be copied.',
    'A failed call is red and opens its log inline. The log can go to the agent or be copied. The count at the top is the number of calls and their total time.')

# ---------------------------------------------------------------- D7 side chat error: label and retry on one line, message under
OLD_ERR = ('<div class="card" style="flex-direction:row;align-items:center;gap:12px;background:var(--red-bg)">'
           '<span class="fail"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg>Couldn’t answer</span>'
           '<span class="t2">The provider timed out.</span><span style="margin-left:auto">'
           '<span class="ghost sm"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Retry</span></span></div>')
NEW_ERR = ('<div class="card" style="gap:4px;background:var(--red-bg)"><div style="display:flex;align-items:center;gap:12px">'
           '<span class="fail" style="white-space:nowrap"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg>Couldn’t answer</span>'
           '<span style="margin-left:auto"><span class="ghost sm"><svg class="ic sm" aria-hidden="true"><use href="#i-refresh"/></svg>Retry</span></span></div>'
           '<span class="t2">The provider timed out.</span></div>')
sub('x-side-error', OLD_ERR, NEW_ERR)

# ---------------------------------------------------------------- D8 the gate reviews the thread's own diff (2 files, +5 -4)
sub('x-gate-running', 'Reviewing 4 files', 'Reviewing 2 files')
sub('x-gate-running', 'Checking auth/callback.ts', 'Checking auth/redirect.test.ts')
sub('x-gate-passed', 'Reviewed 4 files, +62 −18, by Claude · Sonnet 5.5.', 'Reviewed 2 files, +5 −4, by Claude · Sonnet 5.5.')
sub('x-gate-selected', '3 findings', '2 findings')
sub('x-gate-selected', 'web/src/auth/callback.ts:42', 'auth/redirect.ts:16')
sub('x-gate-selected', '<div class="del"><span>42</span><span>−</span>  res.redirect(next)</div>',
    '<div class="del"><span>16</span><span>−</span>  return inside(next) ? next : &quot;/&quot;</div>')
sub('x-gate-selected', '<div class="add"><span>42</span><span>+</span>  res.redirect(safe(next))</div>',
    '<div class="add"><span>16</span><span>+</span>  return allowed(next) ? next : &quot;/&quot;</div>')

# ---------------------------------------------------------------- D9 snap guides stay in the empty space
t = sec('x-panel-resized')
OLDG = 'position:absolute;top:44px;bottom:0;width:0;border-left:1px dashed var(--t3);z-index:5;pointer-events:none;'
NEWG = 'position:absolute;top:330px;bottom:150px;width:0;border-left:1px dashed var(--t3);z-index:5;pointer-events:none;'
OLDL = 'position:absolute;bottom:92px;transform:translateX(50%);'
NEWL = 'position:absolute;bottom:150px;transform:translate(50%,50%);'
if OLDG in t:
    t = t.replace(OLDG, NEWG).replace(OLDL, NEWL)
    put('x-panel-resized', t)
sub('x-panel-resized',
    'with faint ticks at the three snap points: 380 (the default), 520 and 720 px.',
    'with short dashed guides in the empty space at the three snap points: 380 (the default), 520 and 720 px, so they never cross text.')

# ---------------------------------------------------------------- D10 the same icon in the menu as in the strip
sub('x-panel-tabs-more', '<use href="#i-chat"/></svg>Side chat</div>', '<use href="#i-side"/></svg>Side chat</div>')

# ---------------------------------------------------------------- D11 offline message in the middle of the panel
sub('x-panel-offline',
    '<div class="pbody"><div style="display:flex;flex-direction:column;padding-top:6px;min-height:0;"><div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 20px 48px">',
    '<div class="pbody"><div style="display:flex;flex-direction:column;padding-top:6px;min-height:0;flex:1"><div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 20px 48px">')

# ---------------------------------------------------------------- D12 attach: no invented progress; the thread agrees with itself
sub('x-chat-attach', 'trace.zip · 62%', 'trace.zip · Adding')
sub('x-chat-attach', 'An upload shows progress.',
    'A file that is still being added shows a spinner and “Adding”; there is no percentage because none is reported.')
sub('x-chat-attach',
    'I can see the screen redirects to /home. The log shows the same request twice. Looking at the second one now.',
    'I can see the screen redirects to /home. The log shows the same request twice, and the second one is the one that redirects.')

# ---------------------------------------------------------------- D13 the same run everywhere: 1 of 48 fails
sub('x-chat-tool', '2 of 48 failed', '1 of 48 failed')
sub('x-chat-tool', 'Two tests still expect the old page. Updating them now.', 'One test still expects the old page. Updating it now.')

# ---------------------------------------------------------------- D14 / D15 the list frames carry the toolbar of pr-tb-default
d = sec('pr-tb-default')
NEW_TBX = d[d.index('<div class="tbx">'):d.index('<div class="pad"')]
NEW_ACTS = re.search(r'<div class="acts">.*?</div>', d[d.index('<h3>Pull requests</h3>'):], re.S).group(0)
PILLS = re.compile(r'<div class="tbp">.*?</div>', re.S)


def newer_toolbar(i, updated='2 min'):
    t = sec(i)
    if '<div class="tbx">' in t:
        return
    a = t.index('<div class="filters">')
    b = t.index('<div class="pad"')
    old = t[a:b]
    pills = re.findall(r'<span class="pill[^"]*">[^<]*</span>', old)[:4]
    assert len(pills) == 4, (i, pills)
    tbx = NEW_TBX.replace(PILLS.search(NEW_TBX).group(0), '<div class="tbp">' + ''.join(pills) + '</div>')
    t = t[:a] + tbx + t[b:]
    k = t.index('<div class="acts">', t.index('<h3>Pull requests</h3>'))
    e = t.index('</div>', k) + 6
    t = t[:k] + NEW_ACTS.replace('Updated 2 min ago', 'Updated %s ago' % updated) + t[e:]
    put(i, t)


for i in ('pr-list-running', 'pr-list-failed', 'pr-list-review', 'pr-list-no-review-data', 'pr-list-changes',
          'pr-list-approved', 'pr-list-conflict', 'pr-list-merged', 'pr-list-closed', 'pr-list-draft'):
    newer_toolbar(i)
newer_toolbar('pr-list-offline', '4 min')

# pr-list-filtered: one filter chip in its own row, the search typed, Filters pressed with its count
t = sec('pr-list-filtered')
if '<div class="tbx">' not in t:
    a = t.index('<div class="filters">')
    b = t.index('<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center')
    pills = re.findall(r'<span class="pill[^"]*">[^<]*</span>', t[a:b])[:4]
    assert len(pills) == 4
    tbx = NEW_TBX.replace(PILLS.search(NEW_TBX).group(0), '<div class="tbp">' + ''.join(pills) + '</div>')
    tbx = re.sub(r'<div class="fld sr"><div class="inp">.*?</div></div>',
                 '<div class="fld sr"><div class="inp"><svg class="ic sm" aria-hidden="true"><use href="#i-search"/></svg>'
                 '<span class="v">calendar</span><span class="icb" role="button" aria-label="Clear search" '
                 'style="margin-left:auto;width:20px;height:20px"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></div></div>',
                 tbx, count=1, flags=re.S)
    tbx = tbx.replace('<span class="sel"><svg class="ic sm" aria-hidden="true"><use href="#i-sliders"/></svg>Filters</span>',
                      '<span class="sel on"><svg class="ic sm" aria-hidden="true"><use href="#i-sliders"/></svg>Filters · 1</span>')
    chips = ('<div class="chiprow"><span class="fchip">Checks: failing<span class="icb" role="button" aria-label="Remove filter Checks: failing">'
             '<svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span><span class="ghost sm">Clear all</span></div>')
    t = t[:a] + tbx + chips + t[b:]
    k = t.index('<div class="acts">', t.index('<h3>Pull requests</h3>'))
    e = t.index('</div>', k) + 6
    t = t[:k] + NEW_ACTS + t[e:]
    put('pr-list-filtered', t)

# D15 no review data: the count of pull requests that need you cannot be known
sub('pr-list-no-review-data',
    '<div class="nav on"><svg class="ic"><use href="#i-pr"/></svg>Pull requests<span class="n">2</span></div>',
    '<div class="nav on"><svg class="ic"><use href="#i-pr"/></svg>Pull requests</div>')
t = sec('pr-list-no-review-data')
k = t.index('</p>')
SENT = 'The Pull requests count in the left bar is hidden here: without review data the app cannot tell which pull requests need you.'
if SENT not in t:
    put('pr-list-no-review-data', t[:k] + ' ' + SENT + t[k:])

open(P, 'w', encoding='utf-8').write(h)
print('ok')
