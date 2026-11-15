"""Engineer Designs: no invented progress, and the Run page saves or copies instead of publishing.

1. Progress audit: a bar or percentage is drawn only where the system can report it. Fixed here (invented): acct-device-approved (80% bar), x-browser-loading (page-load bar), x-gate-running (gate bar).
   The classification table of every other bar and meter is in the PR.
2. Run page (Products Research, Part F): no Publish. Two actions, Save as file and Copy PR comment; hosted or shared links are Planned; diff and prompt off by default; secrets hidden and locked on;
   the signed proof / `orbyn verify` is Planned; runpage-unpublish-confirm is removed (nothing referenced it); new runpage-copied.
3. A quiet "Crew run" marker on PR list rows, PR detail headers and pull rows for a pull request a crew made.
Idempotent. Run from the repo root."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parity_f_lib as L  # noqa: E402
import parity_f_run  # noqa: E402

P = 'artifacts/engineer-designs.html'
s = open(P).read()
orig = s


def sect(sid):
    return L.section_of(s, sid)


def sub_in(sid, old, new, count=1):
    global s
    a = sect(sid)
    if old in a:
        s = s.replace(a, a.replace(old, new, count))
        return True
    return False


# ---- 1. progress ----------------------------------------------------------------------------------------------------------------
# CSS for the wait row (added by Part F for acct-signup-check; guard in case it is missing)
if '.ac-wait{' not in s:
    s = s.replace('</style>', '.ac-wait{display:flex;align-items:center;gap:10px;font-size:14px;color:var(--t1)}.ac-wait .spin{width:14px;height:14px}</style>', 1)

a = sect('acct-device-approved')
if 'ac-bar' in a:
    b = re.sub(r'<div class="ac-prog"><div class="ac-bar".*?</div><small>.*?</small></div>',
               '<div class="ac-wait" role="status"><i class="spin" aria-hidden="true"></i><span>Signing you in…</span></div>', a, flags=re.S)
    assert 'ac-bar' not in b and 'ac-wait' in b, 'acct-device-approved'
    b = b.replace('</p><div class="ac-wait"', '</p><div class="ac-wait"', 1)
    # frame text: say that no progress is shown
    m = re.search(r'<h2>[^<]*</h2><p>(.*?)</p>', b, re.S)
    if m and 'reports no progress' not in m.group(1):
        b = b.replace(m.group(0), m.group(0).replace(m.group(1), m.group(1) + ' Orbyn does not know how far the sign-in is, so no progress bar or percentage is shown: a spinner and the words only (a still ring with reduced motion).', 1), 1)
    s = s.replace(a, b)

a = sect('x-browser-loading')
if 'xbar blue' in a:
    b = a.replace('<span class="xbar blue" style="margin:0 10px"><i style="width:58%"></i></span>', '')
    b = b.replace('<div class="urlb"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg><span class="mono">localhost:5173/login?next=/settings</span></div>',
                  '<div class="urlb"><svg class="ic sm" aria-hidden="true"><use href="#i-lock"/></svg><span class="mono">localhost:5173/login?next=/settings</span><i class="spin" style="margin-left:auto" aria-label="Loading"></i></div>', 1)
    b = b.replace('A thin blue bar and a stop button while the page loads.', 'A spinner in the address bar and a stop button while the page loads. The page does not say how far along it is, so no bar or percentage is drawn.')
    assert 'xbar' not in b and 'Loading' in b, 'x-browser-loading'
    s = s.replace(a, b)

a = sect('x-gate-running')
if 'xbar blue' in a:
    b = a.replace('<span class="xbar blue"><i style="width:40%"></i></span>', '')
    b = b.replace('Blue progress while it runs; the commit waits.', 'The steps show where it is; there is no bar or percentage because the gate does not report one. The commit waits.')
    assert 'xbar' not in b, 'x-gate-running'
    s = s.replace(a, b)

# ---- 2. Run page ----------------------------------------------------------------------------------------------------------------
if '/* pf2:' not in s:
    s = s.replace('</style>', L.PF_CSS2 + '</style>', 1)

assert 'id="runpage"' in s
items = parity_f_run.build(s)
by_id = {i: (t, h) for i, t, h in items}
prev = 'runpage-published'
for i, t, h in items:
    if 'id="%s"' % i in s:
        old = sect(i)
        s = s.replace(old, h.rstrip('\n'))
        # TOC link text
        s = re.sub(r'(<a href="#%s">).*?(</a>)' % re.escape(i), lambda m: m.group(1) + t + m.group(2), s, count=1)
    else:
        # new frame (runpage-copied): after the previous frame of the run page
        s = L.insert_after(s, prev, [(i, t, h)])
    prev = i
# remove the unpublish frame: nothing refers to it (checked: only its own section and its TOC link)
if 'id="runpage-unpublish-confirm"' in s:
    old = sect('runpage-unpublish-confirm')
    s = s.replace(old, '')
    s = re.sub(r'<a href="#runpage-unpublish-confirm">.*?</a>', '', s, count=1)
assert s.count('runpage-unpublish-confirm') == 0
s = re.sub(r'</section>\n*(<section id="runpage)', r'</section>\n\1', s)
n = s.count('<section id=')
s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)

# ---- 3. "Crew run" marker ---------------------------------------------------------------------------------------------------------
T = 'Return to the page people came from'
MARK = '<span class="pf-crewrun" title="Made by a crew. Opens its run page.">%s Crew run</span>' % L.svg('i-flow', 'ic sm')
ids = [m for m in re.findall(r'<section id="([^"]+)"', s)]
count = 0
for sid in ids:
    if not (sid.startswith('pr-list-') or sid.startswith('pr-row-') or sid.startswith('pr-detail-') or sid in ('pulls', 'pr-phone-list', 'pr-tb-phone')):
        continue
    a = sect(sid)
    if T not in a or 'pf-crewrun' in a:
        continue
    b = a
    MARK_FIRST = MARK.replace('class="pf-crewrun"', 'class="pf-crewrun pf-first"')
    # table rows (pr-list-*): the marker leads the meta line under the title so the title keeps its width
    def meta_first(m):
        return m.group(1) + m.group(2) + MARK_FIRST + m.group(3)
    b = re.sub(r'(<b[^>]*>%s</b>(?:</span>)?(?:<br>)?)(.{0,600}?<span class="t3" style="[^"]*">)(#142 )' % re.escape(T), meta_first, b, flags=re.S)
    if 'pf-crewrun' not in b:
        b = re.sub(r'(min-width:0(?:" class="t3)?">%s</b>)' % re.escape(T), lambda m: m.group(1) + MARK, b)
        b = re.sub(r'(<b style="font-weight:500">%s</b>)(<br>)' % re.escape(T), lambda m: m.group(1) + MARK + m.group(2), b)
        b = re.sub(r'(<div class="prow"><b style="font-weight:500">%s</b>)' % re.escape(T), lambda m: m.group(1) + MARK, b)
    b = re.sub(r'(<h3>%s</h3>)' % re.escape(T), lambda m: m.group(1) + MARK, b)
    if b != a:
        s = s.replace(a, b)
        count += 1
a = sect('pr-list-review')
if 'Crew run' not in re.search(r'<p>.*?</p>', a, re.S).group(0):
    p0 = re.search(r'<p>(.*?)</p>', a, re.S)
    s = s.replace(a, a.replace(p0.group(0), '<p>' + p0.group(1) + ' A pull request that a crew made carries a quiet “Crew run” marker after its title; it opens the run page.</p>', 1), 1)
print('crew-run marker added to', count, 'frames; sections', n)
if s != orig:
    open(P, 'w').write(s)
