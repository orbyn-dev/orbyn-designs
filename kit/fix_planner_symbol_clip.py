"""Planner 16/20/24 px symbols: the 12 o'clock dot crossed the top of the viewBox (centre y minus radius < 0).
The ring is unchanged; the dot gives half the overflow to a smaller radius and half to a step toward the centre, so it
ends 0.25 px or more inside the canvas (kit/logo_family.py fit_dot, used by build()). Rewrites assets/planner-logo/symbol-{16,20,24}.svg through the kit's own drawing functions, and the same three
drawings in the components.html sprite (m-planner-16/20/24). Nothing else is touched: the 512 px, tile, app icon, favicon
and tray files are not rebuilt. Idempotent. Run from the repo root."""
import sys
sys.path.insert(0, 'kit')
import logo_family as L

OLD = {  # the clipped drawings, as they stood in assets and in the sprite
    16: '<circle cx="8" cy="2" r="2.4" fill="currentColor"/>',
    20: '<circle cx="10" cy="2" r="2.8" fill="currentColor"/>',
    24: '<circle cx="12" cy="2.25" r="3.3" fill="currentColor"/>',
}

def drawing(n):
    r, sw, dr, cs = L.SMALL[n]
    dd, dr = L.fit_dot(n, r, dr, 0)
    return L.svg(n, n, '0 0 %d %d' % (n, n), L.body('planner', n / 2.0, n / 2.0, r, sw, dr, cs, 'currentColor', 'currentColor', dot_dist=dd), 'Orbyn Planner')

def main():
    sprite = open('artifacts/components.html', encoding='utf-8').read()
    for n in (16, 20, 24):
        new = drawing(n)
        open('assets/planner-logo/symbol-%d.svg' % n, 'w').write(new)
        ring = '<circle cx="%s" cy="%s" r="%s" fill="none"' % tuple(L.fmt(v) for v in (n / 2.0, n / 2.0, L.SMALL[n][0]))
        head = '<symbol id="m-planner-%d" viewBox="0 0 %d %d">' % (n, n, n)
        i = sprite.index(head)
        j = sprite.index('</symbol>', i)
        seg = sprite[i:j]
        inner_new = new[new.index('<circle'):new.rindex('</svg>')].strip()
        seg_new = head + inner_new
        if seg != seg_new:
            assert seg.count(OLD[n]) == 1 and ring in seg, n
            sprite = sprite[:i] + seg_new + sprite[j:]
    open('artifacts/components.html', 'w', encoding='utf-8').write(sprite)

if __name__ == '__main__':
    main()
