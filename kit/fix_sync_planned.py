"""Planned features carry the Planned label: Booking, sharing, Advanced protection, passkeys (idempotent)."""
import re
PLN = '<span class="st planned"><i class="sd"></i>Planned</span>'
def rw(path, fn):
    s = open(path, encoding='utf-8').read(); o = s
    s = fn(s)
    if s != o:
        open(path, 'w', encoding='utf-8').write(s); print('changed', path)

def desc(s, sid, add, marker):
    m = re.search(r'(<section[^>]*\bid="%s"[^>]*><h2>[^<]*</h2><p>)([^<]*)(</p>)' % re.escape(sid), s)
    if not m or marker in m.group(2):
        return s
    return s[:m.end(2)] + add + s[m.end(2):]

# --- Planner
def planner(s):
    # Booking item in every sidebar
    s = re.sub(r'(#i-calcheck"/></svg>) ?Booking(?!\s*<span class="st planned")(?=</div>|<span class="n">)', r'\1Booking ' + PLN, s)
    for sid in ('booking', 'booking-new', 'booking-public', 'booking-form', 'booking-sent', 'booking-none', 'booking-accepted', 'booking-phone'):
        s = desc(s, sid, ' Planned: Booking is not built yet, so the beta app hides it.', 'Planned: Booking is not built yet')
    css = '.nav .st{margin-left:auto;font-size:10.5px}.nav .st+.n{margin-left:6px}'
    if css not in s:
        s = s.replace('</style>', css + '</style>', 1)
    # sharing dialog headings
    for t in ('Share “Groceries”',):
        s = re.sub(r'<b style="font-weight:500;font-size:16px">%s</b>(\s*)<div' % t,
                   lambda m: '<span style="display:flex;align-items:center;gap:10px"><b style="font-weight:500;font-size:16px">%s</b>%s</span>%s<div' % (t, PLN, m.group(1)), s)
    s = s.replace('<b>Shared with</b></div><div class="kv"><span>Maya Chen</span>', '<b>Shared with</b><span>' + PLN + '</span></div><div class="kv"><span>Maya Chen</span>')
    note = ' Planned: sharing is not built yet, so the beta app hides this; it is drawn so the design is ready.'
    for sid in ('share', 'p-share-pending', 'p-share-permission', 'p-share-remove', 'p-share-advanced', 'project-detail', 'p-task-comments', 'p-cal-busy-only', 'p-lists-offline'):
        s = desc(s, sid, note, 'Planned: sharing is not built yet')
    s = desc(s, 'web-approve', ' Planned: Advanced protection is not built yet.', 'Planned: Advanced protection is not built yet')
    s = s.replace('Maya Chen shares only when she’s busy. You see “Busy”, never titles or details.<span class="end">',
                  'Maya Chen shares only when she’s busy. You see “Busy”, never titles or details. ' + PLN + '<span class="end">')
    return s
rw('artifacts/planner-designs.html', planner)

# --- Engineer: passkey
def eng(s):
    s = s.replace('<use href="#i-key"/></svg>Use a passkey</span>', '<use href="#i-key"/></svg>Use a passkey ' + PLN + '</span>')
    return desc(s, 'account', ' Passkeys are Planned.', 'Passkeys are Planned')
rw('artifacts/engineer-designs.html', eng)

# --- orbyn.dev
def dev(s):
    s = s.replace('Encrypted on your device before upload. Advanced protection on every paid plan.', 'Encrypted on your device before upload. Advanced protection is Planned.')
    s = s.replace('Advanced will be in every paid plan.', 'Advanced protection is Planned.')
    return s
rw('artifacts/orbyn-dev-designs.html', dev)

# --- Account protection
def acc(s):
    s = s.replace('Standard by default; Advanced on every paid plan.</p>', 'Standard by default; Advanced protection is Planned.</p>')
    s = s.replace('<span class="st neutral">Plus and Pro</span>', PLN)
    s = s.replace('<span class="btn">Turn on Advanced protection</span>', '<span class="btn dis">Turn on Advanced protection</span>')
    return s
rw('artifacts/account-designs.html', acc)

def acc_nav(s):
    css = '.nav .st{margin-left:auto;font-size:10.5px}'
    if css not in s:
        s = s.replace('</style>', css + '</style>', 1)
    return re.sub(r'(#i-calcheck"/></svg>)Booking(?!\s*<span class="st planned")(?=</div>)', r'\1Booking ' + PLN, s)
rw('artifacts/account-designs.html', acc_nav)
