"""orbyn.dev is the only domain. No old .app domain anywhere; CalDAV is dav.orbyn.dev and Planned; no Orbyn video-call service (the person's own meeting link on a neutral domain)."""
import re, glob
PLN = '<span class="st planned"><i class="sd"></i>Planned</span>'
OLD = 'orbyn' + '.app'
changed = []
def sub(path, pairs):
    s = open(path, encoding='utf-8').read(); o = s
    for a, b in pairs:
        s = s.replace(a, b)
    if s != o:
        open(path, 'w', encoding='utf-8').write(s); changed.append(path)

p = 'artifacts/planner-designs.html'
sub(p, [
 (OLD+'/call/kx7-9fa-2lm', 'meet.example.com/kx7-9fa-2lm'),
 ('Anyone you invite can join with the link. It stops working a day after the event.',
  'A link from your own meeting service. Orbyn doesn’t host video calls.'),
 ('A call link that anyone invited can use, and stops after the event.',
  'A meeting link the person pastes from their own meeting service (the example uses a neutral domain). Orbyn has no video-call service, so it only stores and opens the link.'),
 ('dav.'+OLD+'/sam', 'dav.orbyn.dev/sam'),
 ('<span>CalDAV address</span><b><span class="mono">dav.orbyn.dev/sam</span></b></div><div class="kv" style="height:44px;"><span>App password</span><b>Create <span class="pillx red">Not saved</span></b>',
  '<span>CalDAV address ' + PLN + '</span><b><span class="mono">dav.orbyn.dev/sam</span></b></div><div class="kv" style="height:44px;"><span>App password ' + PLN + '</span><b>Create <span class="pillx red">Not saved</span></b>'),
])
NOTE = ' The CalDAV rows are Planned: no CalDAV server exists yet, so the beta app hides them.'
s = open(p, encoding='utf-8').read()
m = re.search(r'(<section[^>]*\bid="p-set-calendars-error"[^>]*><h2>[^<]*</h2><p>)([^<]*)(</p>)', s)
if m and NOTE not in m.group(2):
    s = s[:m.start(2)] + m.group(2) + NOTE + s[m.end(2):]
    open(p, 'w', encoding='utf-8').write(s)
for f in ('kit/planner_more.py', 'kit/fix_recovery.py'):
    sub(f, [(OLD+'/call/kx7-9fa-2lm', 'meet.example.com/kx7-9fa-2lm'),
            ('Anyone you invite can join with the link. It stops working a day after the event.', 'A link from your own meeting service. Orbyn doesn’t host video calls.'),
            ('A call link that anyone invited can use, and stops after the event.', 'A meeting link the person pastes from their own meeting service. Orbyn has no video-call service.'),
            ('dav.'+OLD+'/sam', 'dav.orbyn.dev/sam'),
            ("url='"+OLD+" / Recover'", "url='orbyn.dev / Recover'")])
left = [f for f in glob.glob('**/*', recursive=True) if re.search(r'\.(html|py|md|svg|json|txt|css)$', f) and OLD in open(f, encoding='utf-8', errors='ignore').read()]
print('changed', changed, 'remaining old domain:', left)
