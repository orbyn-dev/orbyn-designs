"""orbyn.dev Designs: phone Notes, Studio and Engineering pages draw the four feature cards in the tail,
like phone-app-planner (one column, 12px padding, 8px gap), with each app's card texts from its desktop page frame.
Frames: phone-app-notes, phone-app-studio, phone-app-engineering. Idempotent. Run from the repo root."""
import re
P = 'artifacts/orbyn-dev-designs.html'
s = open(P).read()
PAIRS = [('phone-app-notes', 'page-notes', 'Notes'),
         ('phone-app-studio', 'page-studio', 'Studio'),
         ('phone-app-engineering', 'page-engineering', 'Engineering')]
INTRO_OLD = '<p>Same order: phone hero, walkthrough, key screens one per row.</p>'
changed = 0
for ph, pg, name in PAIRS:
    a = s.index('<section id="%s"' % ph)
    b = s.index('</section>', a) + len('</section>')
    t = s[a:b]
    if 'data-tail="phone-cards"' in t:
        continue
    # the four feature cards from the desktop page frame (the raised cards; the app-list cards use padding:12px)
    pa = s.index('<section id="%s"' % pg)
    pb = s.index('</section>', pa) + len('</section>')
    cards = re.findall(r'<div class="acard" style="background:var\(--raise\)">.*?</div>', s[pa:pb], re.S)
    assert len(cards) == 4, (pg, len(cards))
    tail = ('<div data-tail="phone-cards" style="display:flex;flex-direction:column;gap:8px;padding:12px">'
            + ''.join(cards) + '</div>')
    last = t.rindex('</figure>') + len('</figure>')
    assert t[last:last + 6] == '</div>', ph
    t = t[:last + 6] + tail + t[last + 6:]
    assert t.count(INTRO_OLD) == 1, ph
    t = t.replace(INTRO_OLD, '<p>Same order: phone hero, walkthrough, key screens one per row. The four feature cards '
                  'sit after the screens in one column, 12px padding and 8px gap, with the same texts as the %s page on '
                  'desktop.</p>' % name)
    s = s[:a] + t + s[b:]
    changed += 1
open(P, 'w').write(s)
print('changed', changed)
