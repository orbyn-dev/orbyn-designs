"""Orbyn Engineering mark: builds every file under assets/engineering-logo/ (SVG, PNG, ICNS, ICO).
Same family as Orbyn Planner's mark (a ring with a dot on it, off-white tile, near-black ink); Engineering
puts a prompt chevron inside the ring and moves the dot to 1:30, in blue. Idempotent: rewrites the same bytes.
Tools: rsvg-convert (SVG to PNG), iconutil (ICNS), ImageMagick convert (ICO). Run from the repo root."""
import math, os, subprocess, shutil, sys
OUT = 'assets/engineering-logo'
os.makedirs(OUT, exist_ok=True)

INK, PAPER, BLUE = '#1a1a1a', '#f4f3ee', '#3b82f6'
INK_D, PAPER_D, BLUE_D, NIGHT = '#f4f3ee', '#101010', '#60a5fa', '#101010'

def symbol_body(cx, cy, r, sw, dot_r, chev, ink, dot, cs, ang=45, us=None):
    """ring + prompt (chevron and underscore) + dot. chev = 3 points, us = 2 points, cs = prompt stroke."""
    dx = cx + r * math.sin(math.radians(ang)); dy = cy - r * math.cos(math.radians(ang))
    c = ' '.join('%g,%g' % p for p in chev)
    u = ''
    if us:
        u = '<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="%g" stroke-linecap="round"/>' % (us[0][0], us[0][1], us[1][0], us[1][1], ink, cs)
    return ('<circle cx="%g" cy="%g" r="%g" fill="none" stroke="%s" stroke-width="%g"/>'
            '<polyline points="%s" fill="none" stroke="%s" stroke-width="%g" stroke-linecap="round" stroke-linejoin="round"/>%s'
            '<circle cx="%.2f" cy="%.2f" r="%g" fill="%s"/>') % (cx, cy, r, ink, sw, c, ink, cs, u, dx, dy, dot_r, dot)

# 512 construction (Planner: ring r 124.5, stroke 29, dot r 31)
def big(ink, dot):
    return symbol_body(256, 256, 124.5, 29, 31, [(202, 204), (262, 254), (202, 304)], ink, dot, 29, us=[(286, 304), (322, 304)])

# hand-tuned small sizes (pixel grid)
SMALL = {
    16: dict(cx=8, cy=8, r=6, sw=2, dot_r=2.4, chev=[(5.6, 5.6), (7.9, 7.8), (5.6, 10)], us=[(9.2, 10), (10.8, 10)], cs=1.4),
    20: dict(cx=10, cy=10, r=8, sw=2, dot_r=2.8, chev=[(6.9, 6.8), (9.6, 9.5), (6.9, 12.2)], us=[(11.4, 12.2), (13.4, 12.2)], cs=1.7),
    24: dict(cx=12, cy=12, r=9.75, sw=2.5, dot_r=3.3, chev=[(8.2, 8.2), (11.6, 11.6), (8.2, 15)], us=[(13.6, 15), (16.2, 15)], cs=2.0),
}
def small(n, ink, dot):
    p = SMALL[n]
    return symbol_body(p['cx'], p['cy'], p['r'], p['sw'], p['dot_r'], p['chev'], ink, dot, p['cs'], us=p['us'])

def svg(w, h, vb, body, title=None, extra=''):
    t = '<title>%s</title>' % title if title else ''
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%g" height="%g" viewBox="%s"%s role="img">%s%s</svg>\n' % (w, h, vb, extra, t, body)

def write(name, text):
    open(os.path.join(OUT, name), 'w').write(text)

def png(name, svgname, size):
    subprocess.run(['rsvg-convert', '-w', str(size), '-h', str(size), os.path.join(OUT, svgname), '-o', os.path.join(OUT, name)], check=True)

T = 'Orbyn Engineering'
def mono(body_fn, vb, geo, halo, w, h):
    """One-colour version: the ring is cut around the dot (a knock-out) so the dot still reads as separate."""
    cx, cy, r, dot_r = geo
    dx = cx + r * math.sin(math.radians(45)); dy = cy - r * math.cos(math.radians(45))
    m = ('<defs><mask id="engknock" maskUnits="userSpaceOnUse" x="%g" y="%g" width="%g" height="%g"><rect x="%g" y="%g" width="%g" height="%g" fill="#fff"/>'
         '<circle cx="%.2f" cy="%.2f" r="%g" fill="#000"/></mask></defs>') % (cx - 300, cy - 300, 600, 600, cx - 300, cy - 300, 600, 600, dx, dy, dot_r + halo)
    return m, dx, dy

# 1 symbol alone
write('symbol.svg', svg(512, 512, '0 0 512 512', big(INK, BLUE), T))
write('symbol-dark.svg', svg(512, 512, '0 0 512 512', big(INK_D, BLUE_D), T))
def mono_svg(w, h, vb, geo, halo, ring, rest):
    m, dx, dy = mono(None, vb, geo, halo, w, h)
    return svg(w, h, vb, m + '<g mask="url(#engknock)">%s</g>%s<circle cx="%.2f" cy="%.2f" r="%g" fill="%s"/>' % (ring[0], rest, dx, dy, geo[3], ring[1]), T)
_b = big('currentColor', 'currentColor')
_ring = '<circle cx="256" cy="256" r="124.5" fill="none" stroke="currentColor" stroke-width="29"/>'
_prompt = ('<polyline points="202,204 262,254 202,304" fill="none" stroke="currentColor" stroke-width="29" stroke-linecap="round" stroke-linejoin="round"/>'
           '<line x1="286" y1="304" x2="322" y2="304" stroke="currentColor" stroke-width="29" stroke-linecap="round"/>')
write('symbol-mono.svg', mono_svg(512, 512, '0 0 512 512', (256, 256, 124.5, 31), 14, (_ring, 'currentColor'), _prompt))
# 3 small sizes: ring and chevron take the text colour, the dot takes --logo-accent (blue by default)
for n in (16, 20, 24):
    write('symbol-%d.svg' % n, svg(n, n, '0 0 %d %d' % (n, n), small(n, 'currentColor', 'var(--logo-accent,%s)' % BLUE), T))
# tray / menu bar template: black on transparent, one colour only
_tr = '<circle cx="8" cy="8" r="6" fill="none" stroke="#000" stroke-width="2"/>'
_tp = ('<polyline points="5.6,5.6 7.9,7.8 5.6,10" fill="none" stroke="#000" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
       '<line x1="9.2" y1="10" x2="10.8" y2="10" stroke="#000" stroke-width="1.4" stroke-linecap="round"/>')
write('tray-template.svg', mono_svg(18, 18, '-1 -1 18 18', (8, 8, 6, 2.4), 0.9, (_tr, '#000'), _tp))
for sc, px in ((1, 18), (2, 36)):
    subprocess.run(['rsvg-convert', '-w', str(px), '-h', str(px), os.path.join(OUT, 'tray-template.svg'), '-o', os.path.join(OUT, 'tray-template%s.png' % ('' if sc == 1 else '@2x'))], check=True)

# 2 macOS app icon: 1024 canvas, 824 body, radius 184 (Apple template), no baked shadow
K = 824 / 512
def app(bg, ink, dot):
    return ('<rect x="100" y="100" width="824" height="824" rx="184" fill="%s"/>' % bg
            + '<g transform="translate(100 100) scale(%.6f)">%s</g>' % (K, big(ink, dot)))
write('app-icon-1024-light.svg', svg(1024, 1024, '0 0 1024 1024', app(PAPER, INK, BLUE), T + ' app icon, light'))
write('app-icon-1024-dark.svg', svg(1024, 1024, '0 0 1024 1024', app(NIGHT, INK_D, BLUE_D), T + ' app icon, dark'))
png('app-icon-1024-light.png', 'app-icon-1024-light.svg', 1024)
png('app-icon-1024-dark.png', 'app-icon-1024-dark.svg', 1024)

# Full-bleed tile (Windows, favicons, iOS): the tile is the whole canvas
def tile(px, bg, ink, dot, rx_ratio, sym):
    return svg(px, px, '0 0 %d %d' % (px, px), '<rect width="%d" height="%d" rx="%g" fill="%s"/>' % (px, px, px * rx_ratio, bg) + sym, T)
def tile_big(bg, ink, dot, rx):
    return svg(512, 512, '0 0 512 512', '<rect width="512" height="512" rx="%g" fill="%s"/>%s' % (rx, bg, big(ink, dot)), T)
write('tile-512-light.svg', tile_big(PAPER, INK, BLUE, 112))
write('tile-512-dark.svg', tile_big(NIGHT, INK_D, BLUE_D, 112))
write('tile-512-square-light.svg', tile_big(PAPER, INK, BLUE, 0))

# tuned small tiles for 16 and 32 (ring and chevron bigger than the 512 construction so they stay readable)
def tile_small(px, bg, ink, dot):
    p = {16: dict(r=5.2, sw=1.6, dot_r=1.9, ch=[(5.9, 6.1), (7.9, 8), (5.9, 9.9)], us=[(9.2, 9.9), (10.5, 9.9)], cs=1.2),
             32: dict(r=10.6, sw=3.2, dot_r=3.8, ch=[(11.6, 12.2), (15.6, 16), (11.6, 19.8)], us=[(18.4, 19.8), (21.4, 19.8)], cs=2.4)}[px]
    c = px / 2
    return svg(px, px, '0 0 %d %d' % (px, px), '<rect width="%d" height="%d" rx="%g" fill="%s"/>' % (px, px, px * 0.22, bg)
               + symbol_body(c, c, p['r'], p['sw'], p['dot_r'], p['ch'], ink, dot, p['cs'], us=p['us']), T)
write('tile-16-light.svg', tile_small(16, PAPER, INK, BLUE))
write('tile-32-light.svg', tile_small(32, PAPER, INK, BLUE))
write('tile-16-dark.svg', tile_small(16, NIGHT, INK_D, BLUE_D))
write('tile-32-dark.svg', tile_small(32, NIGHT, INK_D, BLUE_D))

def render(svgname, pngname, px):
    subprocess.run(['rsvg-convert', '-w', str(px), '-h', str(px), os.path.join(OUT, svgname), '-o', pngname], check=True)

import tempfile
tmp = tempfile.mkdtemp()
def tmpng(svgname, px, tag):
    f = os.path.join(tmp, '%s-%d.png' % (tag, px)); render(svgname, f, px); return f

# symbol PNG on transparent
render('symbol.svg', os.path.join(OUT, 'symbol-512.png'), 512)

# macOS .icns: 16 and 32 use the tuned tiles, 64 and up the Apple-template app icon
iconset = os.path.join(tmp, 'Orbyn-Engineering.iconset')
os.makedirs(iconset)
def src_for(px):
    if px == 16: return 'tile-16-light.svg'
    if px == 32: return 'tile-32-light.svg'
    return 'app-icon-1024-light.svg'
for name, px in (('icon_16x16', 16), ('icon_16x16@2x', 32), ('icon_32x32', 32), ('icon_32x32@2x', 64), ('icon_128x128', 128),
                 ('icon_128x128@2x', 256), ('icon_256x256', 256), ('icon_256x256@2x', 512), ('icon_512x512', 512), ('icon_512x512@2x', 1024)):
    render(src_for(px), os.path.join(iconset, name + '.png'), px)
subprocess.run(['iconutil', '-c', 'icns', iconset, '-o', os.path.join(OUT, 'Orbyn-Engineering.icns')], check=True)

# Windows .ico: 16, 24, 32 use the tuned tiles, larger sizes the full-bleed tile
frames = []
for px in (16, 24, 32, 48, 64, 128, 256):
    src = 'tile-16-light.svg' if px == 16 else ('tile-32-light.svg' if px in (24, 32) else 'tile-512-light.svg')
    frames.append(tmpng(src, px, 'win'))
subprocess.run(['magick'] + frames + [os.path.join(OUT, 'Orbyn-Engineering.ico')], check=True)

# favicon set
fav = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" role="img"><title>%s</title>'
       '<style>.t{fill:%s}.k{stroke:%s;fill:none}.f{fill:%s}.d{fill:%s}'
       '@media (prefers-color-scheme:dark){.t{fill:%s}.k{stroke:%s}.f{fill:%s}.d{fill:%s}}</style>'
       '<rect class="t" width="32" height="32" rx="7"/>'
       '<circle class="k" cx="16" cy="16" r="10.6" stroke-width="3.2"/>'
       '<polyline class="k" points="11.6,12.2 15.6,16 11.6,19.8" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
       '<line class="k" x1="18.4" y1="19.8" x2="21.4" y2="19.8" stroke-width="2.4" stroke-linecap="round"/>'
       '<circle class="d" cx="%.2f" cy="%.2f" r="3.8"/></svg>\n') % (
       T, PAPER, INK, INK, BLUE, NIGHT, INK_D, INK_D, BLUE_D, 16 + 10.6 * math.sin(math.radians(45)), 16 - 10.6 * math.cos(math.radians(45)))
write('favicon.svg', fav)
render('tile-32-light.svg', os.path.join(OUT, 'favicon-32.png'), 32)
render('tile-16-light.svg', os.path.join(OUT, 'favicon-16.png'), 16)
render('tile-512-square-light.svg', os.path.join(OUT, 'apple-touch-icon-180.png'), 180)
f16, f32 = tmpng('tile-16-light.svg', 16, 'fav'), tmpng('tile-32-light.svg', 32, 'fav')
f48 = tmpng('tile-512-light.svg', 48, 'fav')
subprocess.run(['magick', f16, f32, f48, os.path.join(OUT, 'favicon.ico')], check=True)
shutil.rmtree(tmp)

# white tray variant for dark taskbars and menu bars (decision 2026-11-09)
_w = open(os.path.join(OUT, 'tray-template.svg')).read().replace('#000', '#fff')
write('tray-template-white.svg', _w)
for sc, px in ((1, 18), (2, 36)):
    subprocess.run(['rsvg-convert', '-w', str(px), '-h', str(px), os.path.join(OUT, 'tray-template-white.svg'), '-o', os.path.join(OUT, 'tray-template-white%s.png' % ('' if sc == 1 else '@2x'))], check=True)
