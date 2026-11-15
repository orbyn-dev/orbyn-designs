"""Final visual pass, step 3, second slice of the rest of Engineer Designs: the last 36 pr-* frames (2026-11-12).
Idempotent; run from the repo root. Edits artifacts/engineer-designs.html only.

Frames (36, document order): pr-detail-closed .. pr-detail-thread (11), pr-phone-list, pr-phone-detail, all pr-tb-* (17),
pr-row-pending, pr-row-pending-failed, pr-row-variants, pr-row-tooltips, pr-row-actions-hover, pr-list-narrow-900.

Defects found by the strict by-eye pass (every image opened, Light, Dark, Dim):
  D1  the reviewer avatar stack overlapped by 4 px (2 px margin and the 2 px ring) and cut the last letter of the
      first chip's initials ("RC"): 28 frames carry the stack (19 in this slice, 9 in the first slice)
  D2  check rows said "running" / "queued" in lower case beside "Passed" / "Failed"; the description says
      Running and Queued
  D3  pr-detail-checks: the check name wrapped onto two lines beside six controls
  D4  pr-detail-merge-menu: the menu covered the "1 approval · No conflicts" line under the Merge button
  D5  pr-detail-menu: the ... menu sat 70 px below its button and covered the banner
  D6  pr-detail-files: "2 of 4 done" in neutral ink where the same state is blue in pr-detail-conversation
  D7  pr-phone-detail: check durations and an error text the service does not send; Fix in a thread and View log
      without the Planned marks the desktop frames carry
  D8  pr-tb-sort: "Oldest" was both a sort option and the direction
  D9  pr-row-pending, pr-row-pending-failed: six rows under "Open · 4" and "Drafts · 1"; "Retry Updated" ran together
  D10 pr-tb-filter-failed, -rate-limited, -still-limited: the chip read "Needs my review", every other chip reads
      "Group: value"
  D11 pr-tb-filter-rate-limited, -still-limited: Label: bug still applies but the list showed a row without it;
      the still-limited banner said "still limiting" and "Still limited" in one line
  D12 pr-tb-empty: the toolbar ran 11 px past the page edge; the description said Clear filters is "the one way out"
  D13 pr-tb-author, pr-tb-author-none: "Filters · 3" over "2 active"; the author filter is sam, the row says riley;
      "No one matches ril" in the frame where ril matches five people
  D14 pr-tb-phone: "Show 12 pull requests" over a list of one
  D15 pr-row-variants: nine rows under "Open · 4"; two tooltips hid cells of the next rows; a GitLab row showing a count
  D16 pr-row-tooltips: three rows under "Open · 4"; a GitLab tooltip on a GitHub row; the old one-field toolbar
  D17 pr-row-actions-hover: a Closed row in the Open list; the old one-field toolbar
  D18 pr-list-narrow-900: two active filters over four rows that do not match them; a Closed row in the Open list
  D19 decisions: a conflict is information (neutral ink) in pr-list-conflict, pr-detail-conflict; "Changes requested"
      on a review you wrote is neutral in pr-review-done
  D20 placeholders in fields took the page-header class .ph (a unique class now)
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
    if old not in t:
        assert new in t, (i, old[:90])
        return
    put(i, t.replace(old, new) if count == 0 else t.replace(old, new, count))


def rowspan(t, text):
    """(start, end) of the table row (div.tr) that holds text."""
    k = t.index(text)
    a = t.rfind('<div class="tr"', 0, k)
    depth, j = 0, a
    for m in re.finditer(r'<div\b|</div>', t[a:]):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0:
            return a, a + m.end()
    raise AssertionError(text)


# ---------------------------------------------------------------- CSS
MARK = '/* Final pass 3, pr-b (2026-11-12)'
CSS = (MARK + ': the avatar stack keeps the first chip\'s initials whole, a neutral banner for information (a conflict), '
       'a unique class for placeholders in fields. */\n'
       '.av2+.av2,.avs .av2+.av2{margin-left:0}\n'
       '.pin.pin-n{background:var(--raise);border-color:transparent}.pin.pin-n .lab{color:var(--t1)}\n'
       '.fld .inp .fph{display:inline;flex:1;white-space:nowrap;overflow:hidden;color:var(--t3)}\n'
       '.tcell .avs+span{white-space:nowrap}\n'
       '.tbx.narrow~.pad .tcell .avs+span{margin-left:4px!important}\n')
if MARK not in h:
    k = h.index('</style>')
    h = h[:k] + CSS + h[k:]

# D20 placeholders in fields: a unique class (the page header class .ph padded them, a field override hid it)
n_ph = 0
ph_frames = []
for m in re.finditer(r'<section id="([^"]+)"', h):
    i = m.group(1)
    t = sec(i)
    if '<span class="ph">' in t:
        ph_frames.append(i)
for i in ph_frames:
    t = sec(i)
    put(i, t.replace('<span class="ph">', '<span class="fph">'))
    n_ph += t.count('<span class="ph">')

# D2 check rows: Running / Queued
for i in ('pr-detail-draft', 'pr-detail-conversation', 'pr-detail-files', 'pr-detail-offline', 'pr-detail-filtered',
          'pr-detail-running'):
    t = sec(i)
    t = re.sub(r'>running<', '>Running<', t)
    t = re.sub(r'>queued<', '>Queued<', t)
    put(i, t)

# D3 the check name stays on one line; the controls wrap under it instead of running past the column
sub('pr-detail-checks',
    '<div style="display:flex;align-items:center;gap:8px"><b style="font-weight:500">e2e (macOS)</b><span class="t3">Failed</span>'
    '<span style="margin-left:auto;display:flex;gap:6px">',
    '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap"><b style="font-weight:500;white-space:nowrap">e2e (macOS)</b>'
    '<span class="t3" style="white-space:nowrap">Failed</span>'
    '<span style="margin-left:auto;display:flex;gap:6px;align-items:center;min-width:0;flex-wrap:wrap">')

# D4 the merge method menu sits clear of the helper line under the Merge button
sub('pr-detail-merge-menu', '<div class="menu" style="right:96px;top:392px;width:250px">',
    '<div class="menu" style="right:96px;top:412px;width:250px">')

# D5 the ... menu opens under its button
sub('pr-detail-menu', '<div class="menu" style="right:40px;top:92px;width:236px">',
    '<div class="menu" style="right:20px;top:44px;width:236px">')

# D6 the running state of the checks card is blue in every frame
for i in ('pr-detail-files', 'pr-detail-filtered', 'pr-detail-offline'):
    sub(i, '<div class="kv"><span>Checks</span><b>2 of 4 done</b></div>',
        '<div class="kv"><span>Checks</span><b style="color:var(--blue)">2 of 4 done</b></div>')

# D7 the phone card says only what the service sends: states, no durations, no error text; Planned marks as on desktop
PL = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'
sub('pr-phone-detail', '<span class="t2">login ignores unsafe next values</span>', '')
sub('pr-phone-detail',
    '<span style="display:flex;gap:6px"><span class="btn">',
    '<span style="display:flex;gap:6px;flex-wrap:wrap;align-items:center"><span style="display:inline-flex;align-items:center"><span class="btn">')
sub('pr-phone-detail', '</svg>Fix in a thread</span><span class="ghost">View log</span></span>',
    '</svg>Fix in a thread</span>' + PL + '</span><span style="display:inline-flex;align-items:center"><span class="ghost">View log</span>'
    + PL + '</span></span>')
t = sec('pr-phone-detail')
t = t.replace('<b class="t3">12s</b>', '<b>Passed</b>').replace('<b class="t3">41s</b>', '<b>Passed</b>')
t = t.replace('<b class="t3">1m 52s</b>', '<b>Passed</b>').replace('<b class="t3">2m 4s</b>', '<b>Passed</b>')
t = t.replace('<b style="color:var(--red)">failed · 2m 4s</b>', '<b style="color:var(--red)">Failed</b>')
put('pr-phone-detail', t)
sub('pr-phone-detail',
    '<p>Tabs become a row of chips. A failed check leads, with Fix in a thread; a ready pull request ends in the merge row.</p>',
    '<p>Tabs become a row of chips. A failed check leads and names only the check, as on desktop: the service sends no '
    'check durations and no error text. Fix in a thread and View log are Planned. A ready pull request ends in the merge row.</p>')

# D8 three sort options and a direction ("Oldest" is the direction)
sub('pr-tb-sort',
    '<div class="mi" role="menuitemradio" aria-checked="false"><span class="cs"></span>Oldest</div><div class="msep"></div>',
    '<div class="msep"></div>')
sub('pr-tb-sort', 'Four sort options and a direction: the target set.', 'Three sort options and a direction: the target set.')

# D9 six rows, none a draft; the header reads Retry then Updated
for i in ('pr-row-pending', 'pr-row-pending-failed'):
    sub(i, '<span class="pill on">Open · 4</span>', '<span class="pill on">Open · 6</span>', 0)
    sub(i, '<span class="pill">Drafts · 1</span>', '<span class="pill">Drafts · 0</span>', 0)
sub('pr-row-pending-failed',
    'style="color:var(--t2);text-decoration:underline">Retry</span><span class="upd">Updated 2 min ago</span>',
    'style="color:var(--t2);text-decoration:underline">Retry</span><span class="upd">·</span><span class="upd">Updated 2 min ago</span>')

# D10 / D11 filter chips read "Group: value"; the list honours the filter that keeps working
for i in ('pr-tb-filter-failed', 'pr-tb-filter-rate-limited', 'pr-tb-filter-still-limited'):
    t = sec(i)
    t = t.replace('</span>Needs my review<span class="icb" role="button" aria-label="Remove filter Needs my review">',
                  '</span>Review: needs my review<span class="icb" role="button" aria-label="Remove filter Review: needs my review">')
    put(i, t)
for i in ('pr-tb-filter-rate-limited', 'pr-tb-filter-still-limited'):
    t = sec(i)
    if 'Footer links' in t:
        a, b = rowspan(t, 'Footer links')
        put(i, t[:a] + t[b:])
sub('pr-tb-filter-rate-limited',
    'the list shows every row unfiltered, like the failed state,',
    'the paused filters are not applied (the Label: bug filter still is), like the failed state,')
sub('pr-tb-filter-still-limited',
    'GitHub is still limiting requests, so the reviewer and check filters stay paused. Still limited. Checking again at 14:07.',
    'GitHub is limiting requests, so the reviewer and check filters stay paused. Still limited. Checking again at 14:07.')

# D12 the toolbar fits the page; Clear filters is not the only way out
sub('pr-tb-empty', '<div class="fld sr"><div class="inp">', '<div class="fld sr" style="width:190px"><div class="inp">')
sub('pr-tb-empty', 'Clear filters is the one way out.',
    'Clear filters removes every filter at once; each chip also has its own ×.')

# D13 the author filter is on: three active, a row by sam, a query that really matches no one
for i in ('pr-tb-author', 'pr-tb-author-none'):
    sub(i, '<span class="t3" style="margin-left:auto;font-size:12px">2 active</span>',
        '<span class="t3" style="margin-left:auto;font-size:12px">3 active</span>')
    sub(i, '#142 · fix/login · orbyn-engineering · riley</span>', '#142 · fix/login · orbyn-engineering · sam</span>')
sub('pr-tb-author-none', '<span class="v">ril</span>', '<span class="v">zq</span>')
sub('pr-tb-author-none', 'No one matches “ril”', 'No one matches “zq”')

# D14 the sheet counts the list it would show
sub('pr-tb-phone', 'Show 12 pull requests', 'Show 1 pull request')

# D15 nine rows, none a draft; tooltips open above their cell so they hide only the header; a GitLab row shows no count
sub('pr-row-variants', '<span class="pill on">Open · 4</span>', '<span class="pill on">Open · 9</span>')
sub('pr-row-variants', '<span class="pill">Drafts · 1</span>', '<span class="pill">Drafts · 0</span>')
sub('pr-row-variants', '<div class="tip" role="tooltip" style="right:-4px;top:30px">12 comments, including review comments</div>',
    '<div class="tip" role="tooltip" style="right:-4px;bottom:30px">12 comments, including review comments</div>')
sub('pr-row-variants', '<div class="tip" role="tooltip" style="left:0;top:30px"><b style="font-weight:500">Failing</b>',
    '<div class="tip" role="tooltip" style="left:0;bottom:30px"><b style="font-weight:500">Failing</b>')
t = sec('pr-row-variants')
a, b = rowspan(t, 'Footer links')
row = t[a:b]
row2 = re.sub(r'<span class="tcell"><span class="t3" style="display:inline-flex;align-items:center;gap:4px"><svg[^>]*>.*?</svg>4</span></span>',
              '<span class="tcell"><span class="t4">—</span></span>', row, flags=re.S)
if row2 != row:
    put('pr-row-variants', t[:a] + row2 + t[b:])
else:
    assert '<span class="t4">—</span></span><span><span class="t3">3d</span>' in row

# D16 / D17 the toolbar of the other list frames (search, project, Filters, Sort, Updated), counts that add up
d = sec('pr-tb-default')
NEW_TBX = d[d.index('<div class="tbx">'):d.index('<div class="pad"')]
NEW_ACTS = re.search(r'<div class="acts">.*?</div>', d[d.index('<h3>Pull requests</h3>'):], re.S).group(0)
OLD_ACTS = '<div class="acts"><span class="icb" role="button" aria-label="Refresh pull requests">'


def newer_toolbar(i, open_n, drafts_n):
    t = sec(i)
    if '<div class="tbx">' in t:
        return
    a = t.index('<div class="filters">')
    b = t.index('<div class="pad"')
    tbx = NEW_TBX.replace('Open · 4', 'Open · %d' % open_n).replace('Drafts · 1', 'Drafts · %d' % drafts_n)
    t = t[:a] + tbx + t[b:]
    k = t.index(OLD_ACTS)
    e = t.index('</div>', k) + 6
    t = t[:k] + NEW_ACTS + t[e:]
    put(i, t)


# pr-row-tooltips: the same three rows, two of them GitLab merge requests (a forge that sends no reviewers or counts)
newer_toolbar('pr-row-tooltips', 3, 0)
t = sec('pr-row-tooltips')
if 'Docs for the login flow' in t:
    t = t.replace('Docs for the login flow', 'Pin the CI image')
    t = t.replace('#140 · docs/login-flow · orbyn-engineering</span>', '!58 · chore/ci-image · orbyn-engine · GitLab</span>')
    a, b = rowspan(t, 'Pin the CI image')
    row = t[a:b]
    row = re.sub(r'<span class="tcell"><span class="avs">.*?</span></span><span class="t3" style="margin-left:6px;font-size:11.5px">\+1</span></span>',
                 '<span class="tcell"><span class="t3">—</span></span>', row, flags=re.S)
    t = t[:a] + row + t[b:]
    a, b = rowspan(t, 'Footer links')
    row = t[a:b]
    row = re.sub(r'<span class="tcell"><span class="t3" style="display:inline-flex;align-items:center;gap:4px"><svg[^>]*>.*?</svg>4</span></span>',
                 '<span class="tcell"><span class="t3">—</span></span>', row, flags=re.S)
    t = t[:a] + row + t[b:]
    put('pr-row-tooltips', t)

# pr-row-actions-hover: the fourth row is a draft (Open · 4 holds one draft), not a closed pull request
newer_toolbar('pr-row-actions-hover', 4, 1)
sub('pr-row-actions-hover',
    '<span class="pillx" style="margin-left:8px;height:18px;font-size:11px;flex:none">Closed</span></span>'
    '<span class="t3" style="font-size:12px;display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">#131 · chore/rename',
    '<span class="pillx" style="margin-left:8px;height:18px;font-size:11px;flex:none">Draft</span></span>'
    '<span class="t3" style="font-size:12px;display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">#131 · chore/rename')

# D18 the narrow window shows the list without filters; the fourth row is a draft
t = sec('pr-list-narrow-900')
if 'Review: needs my review' in t:
    a = t.index('<div class="chiprow">')
    b = t.index('<div class="pad"')
    t = t[:a] + t[b:]
    t = t.replace('<span class="sel on"><svg', '<span class="sel"><svg', 1) if '<span class="sel on">' in t else t
    t = t.replace('Filters · 2', 'Filters')
    t = re.sub(r'<div class="fld"><div class="inp">(<svg[^>]*>.*?</svg>)<span class="v">label:bug</span><span class="icb" role="button" aria-label="Clear search"[^>]*>.*?</span></div></div>',
               r'<div class="fld"><div class="inp">\1<span class="fph">Search, or label:bug</span></div></div>', t, flags=re.S)
    put('pr-list-narrow-900', t)
sub('pr-list-narrow-900',
    '<span class="pillx" style="margin-left:8px;height:18px;font-size:11px;flex:none">Closed</span></span>',
    '<span class="pillx" style="margin-left:8px;height:18px;font-size:11px;flex:none">Draft</span></span>')

# D19 a conflict is information: neutral ink (as changes-conflict); changes requested on a review you wrote: neutral
sub('pr-list-conflict', '<span class="pillx amber" style="margin-left:8px;height:18px;font-size:11px;flex:none">Conflicts</span>',
    '<span class="pillx" style="margin-left:8px;height:18px;font-size:11px;flex:none">Conflicts</span>')
sub('pr-list-conflict',
    'A conflict with main needs a decision, so it is amber. Conflicts is the state label, in amber text, because a conflict needs a decision.',
    'A conflict with main is information, so it stays in neutral ink, as in the Changes panel (changes-conflict). Conflicts is the state label.')
sub('pr-detail-conflict', '<b style="color:var(--amber-text)">Yes</b>', '<b>Yes</b>')
sub('pr-detail-conflict', '<div class="pin" style="margin:0 28px 10px;max-width:none">',
    '<div class="pin pin-n" style="margin:0 28px 10px;max-width:none">')
sub('pr-detail-conflict', 'A conflict with main needs a decision, so amber.',
    'A conflict with main is information, so the banner is neutral (the Changes panel does the same, changes-conflict).')
sub('pr-review-done', '<span class="pillx amber" style="margin-left:8px">Changes requested</span>',
    '<span class="pillx" style="margin-left:8px">Changes requested</span>')
sub('pr-review-done', '<b style="color:var(--amber-text)">Changes requested by you</b>', '<b>Changes requested by you</b>')
sub('pr-review-done', 'The title row shows a “Changes requested” label in amber text.',
    'The title row shows a “Changes requested” label in neutral ink: after you request changes the next step is the author’s.')

# D21 the merge gate stays disabled after a review (a review does not enable it; after changes are requested it needs an
# approval, as pr-detail-changes draws); the other review and detail frames were checked, only pr-review-done drew it enabled
sub('pr-review-done',
    '<div style="display:flex;gap:6px;margin-top:10px"><span class="sel">Squash and merge',
    '<div style="display:flex;gap:6px;margin-top:10px;opacity:.4"><span class="sel">Squash and merge')
sub('pr-review-done', '<span class="t3" style="font-size:12px;margin-top:6px">You requested changes.</span>',
    '<span class="t3" style="font-size:12px;margin-top:6px">You requested changes. Merge needs an approval.</span>')
sub('pr-review-done', 'Merge stays enabled and the merge row says “You requested changes.”',
    'Merge stays disabled: a review does not enable it, and after changes are requested it needs an approval. '
    'The merge row says “You requested changes. Merge needs an approval.”')

# D22 the rule of the Pull requests count in the left bar, where the count is shown or hidden
RULE = ('The Pull requests count in the left bar is the number of open pull requests that need you; it is hidden when '
        'there are none or when there is no data.')


def add_desc(i, sentence):
    t = sec(i)
    if sentence in t:
        return
    k = t.index('</p>')
    put(i, t[:k] + ' ' + sentence + t[k:])


for i in ('pr-tb-default', 'pr-list-none', 'pr-list-signedout'):
    add_desc(i, RULE)

open(P, 'w', encoding='utf-8').write(h)
print('ok; placeholders renamed:', n_ph, 'in', len(ph_frames), 'frames')
