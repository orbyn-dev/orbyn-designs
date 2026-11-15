"""orbyn.dev Designs: one CalDAV line on the Planner page (Calendar feature), Planned, no address, no link.
Frames: page-planner (desktop), tablet-app (tablet), phone-app-planner (phone). Idempotent. Run from the repo root."""
import sys
P = 'artifacts/orbyn-dev-designs.html'
s = open(P).read()
if 'Use it with your other calendar apps.' in s:
    sys.exit(0)
PILL = '<span class="st planned"><i class="sd"></i>Planned</span>'
LINE = '<p style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:8px">Use it with your other calendar apps. ' + PILL + '</p>'
OLD = '<h6 style="font-size:13.5px">Calendar</h6><p>Week, day, agenda and month, with your other calendars.</p>'
NEW = OLD + LINE

def section(sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + len('</section>')

NOTE = (' The Calendar card carries one extra line, “Use it with your other calendar apps.”, with the Planned label (CalDAV). '
        'No address and no link: dav.orbyn.dev is shown only in the app’s Settings › Calendars card (also Planned) until a server exists, '
        'and the Security page does not mention it. When CalDAV ships the label is dropped; if it is cancelled the line is removed.')

for sid in ('page-planner', 'tablet-app'):
    a, b = section(sid)
    t = s[a:b]
    assert t.count(OLD) == 1, sid
    t = t.replace(OLD, NEW)
    i = t.index('</p>')
    t = t[:i] + NOTE + t[i:]
    s = s[:a] + t + s[b:]

# phone: the page has no feature cards, so the Calendar card is one row under the hero
a, b = section('phone-app-planner')
t = s[a:b]
HERO_END = '<div class="pvstack">'
assert t.count(HERO_END) == 1
CARD = ('<div class="acard" style="background:var(--raise);margin:0 6px 10px"><h6 style="font-size:13.5px">Calendar</h6>'
        '<p>Week, day, agenda and month, with your other calendars.</p>' + LINE + '</div>')
t = t.replace(HERO_END, CARD + HERO_END)
i = t.index('</p>')
t = t[:i] + NOTE.replace('The Calendar card carries', 'On a phone the Calendar card is one row under the hero and carries') + t[i:]
s = s[:a] + t + s[b:]
open(P, 'w').write(s)
