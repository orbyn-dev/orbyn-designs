"""Engineer Designs, Part F: three leftovers from the last pass, then the Run page for a PR (W11, runpage-*).
Leftovers: (a) acct-password-done: the Change control is Planned and must be disabled; (b) throttle messages ("Too many attempts") use the neutral note, red is only for failures;
(c) the Confirm it's you helper line uses the muted token.
Idempotent: the leftover edits only change what is still wrong and the frames are added once. Run from the repo root."""
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parity_f_lib  # noqa: E402
import parity_f_run  # noqa: E402

P = 'artifacts/engineer-designs.html'
s = open(P).read()
orig = s

# ---- (a) change password is Planned: the control is disabled
old = '<div class="lab2"><b>Password</b><small>Changed just now</small></div><span class="ghost">Change</span>'
new = '<div class="lab2"><b>Password</b><small>Changed just now</small></div><span class="ghost dis">Change</span>'
a = parity_f_lib.section_of(s, 'acct-password-done')
if old in a:
    s = s.replace(a, a.replace(old, new))

# ---- (b) throttle messages are a neutral note, not red
n_thr = 0
for sid in re.findall(r'<section id="([^"]+)"', s):
    if not sid.startswith('acct-'):
        continue
    a = parity_f_lib.section_of(s, sid)
    b = re.sub(r'<div class="ac-err" role="alert">(<svg.*?</svg>)<span>(Too many[^<]*)</span></div>', r'<div class="ac-note" role="alert">\1<div>\2</div></div>', a, flags=re.S)
    if b != a:
        s = s.replace(a, b)
        n_thr += 1

# ---- (c) the dialog helper line is muted: CSS (idempotent by marker)
CSS_C = '.dlg .ac-sub{color:var(--t3)}'
if CSS_C not in s:
    s = s.replace('</style>', CSS_C + '.app .dlg .ac-sub{color:var(--t3)}</style>', 1)

# ---- Run page (W11)
if 'id="runpage"' not in s:
    s = s.replace('</style>', parity_f_lib.PF_CSS + '</style>', 1)
    items = parity_f_run.build(s)
    ids = [i for i, _, _ in items]
    assert len(ids) == len(set(ids))
    for i in ids:
        assert 'id="%s"' % i not in s, i
    s = parity_f_lib.insert_after(s, 'pr-list-narrow-900', items)
    n = s.count('<section id=')
    s = re.sub(r'\b\d+ screens, each drawn', '%d screens, each drawn' % n, s)
    print('sections', n, 'new', len(ids))

# ---- proof-of-work wait: the device client reports no progress, so no bar and no number (spinner only)
a = parity_f_lib.section_of(s, 'acct-signup-check')
if 'ac-bar' in a:
    b = a.replace('This takes a moment, sometimes a few seconds.</p>', 'Orbyn does this on your device.</p>', 1) if False else a
    import re as _re
    b = _re.sub(r'<p>Orbyn does a short check on this device before it sends your code\. This takes a moment, sometimes a few seconds\.</p><div class="ac-prog">.*?</div><small>.*?</small></div>',
                '<p>Orbyn does a short check on this device before it sends your code.</p>'
                '<div class="ac-wait" role="status"><span class="spin" aria-hidden="true"></span><span>Checking this device…</span></div>'
                '<div class="ac-sub">This takes a moment.</div>', b, flags=_re.S)
    b = b.replace('shows it as a wait: a progress bar and Cancel. The helper line and bar appear only if it takes longer than 400 ms; the form behind is off.',
                  'shows it as a wait: a spinner, “Checking this device…”, “This takes a moment.” and Cancel. The device client reports no progress, so no bar and no percentage are shown, and nothing slides or loops except the spinner (a still ring with reduced motion). The spinner and helper line appear only if it takes longer than 400 ms; the form behind is off.')
    assert 'ac-bar' not in b and 'ac-wait' in b
    s = s.replace(a, b)
    s = s.replace('</style>', '.ac-wait{display:flex;align-items:center;gap:10px;font-size:14px;color:var(--t1)}.ac-wait .spin{width:14px;height:14px}</style>', 1)
a = parity_f_lib.section_of(s, 'acct-signup-check-failed')
if 'Red is only the failure message.' in a and 'no bar' not in a:
    s = s.replace(a, a.replace('Red is only the failure message.', 'Red is only the failure message. There is no progress bar: the device client reports no progress, so none is shown.', 1))
if s != orig:
    open(P, 'w').write(s)
print('throttle notes changed in', n_thr, 'frames')
