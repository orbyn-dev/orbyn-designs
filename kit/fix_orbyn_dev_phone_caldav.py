"""orbyn.dev Designs: phone Planner page keeps the four feature cards in the tail (one column, 12px padding, 8px gap);
the standalone Calendar row under the hero from PR #127 is removed and the CalDAV line lives in the tail Calendar card.
Frame: phone-app-planner. Idempotent. Run from the repo root."""
import sys
P = 'artifacts/orbyn-dev-designs.html'
s = open(P).read()
if 'data-tail="phone-cards"' in s:
    sys.exit(0)
PILL = '<span class="st planned"><i class="sd"></i>Planned</span>'
LINE = '<p style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:8px">Use it with your other calendar apps. ' + PILL + '</p>'
a = s.index('<section id="phone-app-planner"')
b = s.index('</section>', a) + len('</section>')
t = s[a:b]

# 1) remove the standalone Calendar row under the hero
ROW = ('<div class="acard" style="background:var(--raise);margin:0 6px 10px"><h6 style="font-size:13.5px">Calendar</h6>'
       '<p>Week, day, agenda and month, with your other calendars.</p>' + LINE + '</div>')
assert t.count(ROW) == 1
t = t.replace(ROW, '')

# 2) the four feature cards after the screens, one column
def card(h, p, extra=''):
    return ('<div class="acard" style="background:var(--raise)"><h6 style="font-size:13.5px">%s</h6><p>%s</p>%s</div>' % (h, p, extra))
CARDS = ('<div data-tail="phone-cards" style="display:flex;flex-direction:column;gap:8px;padding:12px">'
         + card('Today', 'Events and tasks for the day, in order.')
         + card('Calendar', 'Week, day, agenda and month, with your other calendars.', LINE)
         + card('Projects', 'Boards and lists for anything from a trip to a launch.')
         + card('Booking', 'Pages that read only your busy times. Planned.')
         + '</div>')
last = t.rindex('</figure>') + len('</figure>')
assert t[last:last + 6] == '</div>'
t = t[:last + 6] + CARDS + t[last + 6:]

# 3) frame text: the phone page does have feature cards, in the tail
OLD = ' On a phone the Calendar card is one row under the hero and carries one extra line'
assert t.count(OLD) == 1
t = t.replace(OLD, ' The four feature cards (Today, Calendar, Projects, Booking) sit after the screens in one column, 12px padding and 8px gap. The Calendar card carries one extra line')
s = s[:a] + t + s[b:]
open(P, 'w').write(s)
