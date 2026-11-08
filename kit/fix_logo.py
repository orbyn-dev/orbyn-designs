"""Engineer Designs: the Orbyn Engineering mark (request from Orbyn Engineering 2, 2026-11-09).
Adds a Brand section: logo-mark, logo-app-icon, logo-small-sizes, logo-mono-tray, logo-family, logo-about,
logo-settings-about, logo-blank-state, logo-cards. The mark's files are built by kit/logo_engineering.py into
assets/engineering-logo/. Idempotent: does nothing if logo-mark exists. Run from the repo root, after logo_engineering.py."""
import re, sys, math
P = 'artifacts/engineer-designs.html'
A = 'assets/engineering-logo/'
s = open(P).read()
if 'id="logo-mark"' in s:
    sys.exit(0)

def inner(name):
    t = open(A + name).read()
    t = re.sub(r'^<svg[^>]*>', '', t.strip())
    t = re.sub(r'<title>.*?</title>', '', t)
    return t[:-len('</svg>')]

# ---- symbols (theme-aware: ring and prompt take currentColor, the dot takes --logo-accent) ----
def sym(sid, name, vb):
    body = inner(name).replace('var(--logo-accent,#3b82f6)', 'var(--logo-accent,#3b82f6)')
    return '<symbol id="%s" viewBox="%s">%s</symbol>' % (sid, vb, body)
big = inner('symbol.svg').replace('stroke="#1a1a1a"', 'stroke="currentColor"').replace('fill="#3b82f6"', 'fill="var(--logo-accent,#3b82f6)"')
TRAY = inner('tray-template.svg').replace('#000', 'currentColor')
SYMS = ('<symbol id="m-eng-tray" viewBox="-1 -1 18 18">%s</symbol>' % TRAY + '<symbol id="m-eng" viewBox="0 0 512 512">%s</symbol>' % big
        + sym('m-eng-16', 'symbol-16.svg', '0 0 16 16') + sym('m-eng-20', 'symbol-20.svg', '0 0 20 20') + sym('m-eng-24', 'symbol-24.svg', '0 0 24 24'))
i = s.index('<symbol id="i-search"')
s = s[:i] + SYMS + '\n  ' + s[i:]

CSS = """
.app{--mk-bg:#f4f3ee;--mk-ink:#1a1a1a;--logo-accent:var(--c1)}
.app[data-th="dark"],.app[data-th="dim"]{--mk-bg:#101010;--mk-ink:#f4f3ee}
.mk{display:block;color:var(--mk-ink);flex:none}
.mkt .mk,.mk .mk{color:inherit}
.mkt{display:inline-grid;place-items:center;background:var(--mk-bg);border:1px solid var(--line);color:var(--mk-ink);flex:none}
.brand{width:1160px;height:auto!important;display:block!important;padding:36px;box-sizing:border-box;overflow:hidden}
.bg2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px}
.bg3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:28px}
.bcol{display:flex;flex-direction:column;gap:12px;min-width:0}
.bh3{font-size:13px;font-weight:500;color:var(--t1);margin:0}
.bcap{font-size:12px;color:var(--t3);line-height:1.5}
.bbox{background:var(--raise);border-radius:14px;display:flex;align-items:center;justify-content:center;gap:20px;padding:24px;min-height:150px;flex-wrap:wrap}
.btab{display:grid;grid-template-columns:150px minmax(0,1fr);gap:8px 16px;font-size:12.5px;color:var(--t2)}
.btab b{font-weight:500;color:var(--t1)}
.bswatch{display:inline-flex;align-items:center;gap:8px;font-size:12px;color:var(--t3)}
.bswatch i{width:14px;height:14px;border-radius:4px;border:1px solid var(--line2);display:inline-block}
.zoom{image-rendering:pixelated}
"""
i = s.index('</style>')
s = s[:i] + CSS + s[i:]

def mk(sid, px, extra=''):
    return '<svg class="mk" width="%d" height="%d" aria-hidden="true"%s><use href="#%s"/></svg>' % (px, px, extra, sid)
def tile(px, glyph_px, r, sid='m-eng', extra=''):
    return '<span class="mkt" style="width:%dpx;height:%dpx;border-radius:%dpx%s">%s</span>' % (px, px, r, extra, mk(sid, glyph_px))
LT = 'background:#f4f3ee;color:#1a1a1a;--logo-accent:#3b82f6;border:1px solid rgba(0,0,0,.08)'
DK = 'background:#101010;color:#f4f3ee;--logo-accent:#60a5fa;border:1px solid rgba(255,255,255,.1)'

def sec(fid, title, text, body):
    return ('<section id="%s"><h2>%s</h2><p>%s</p><div class="stage"><div class="app brand" data-th="light">%s</div></div></section>'
            % (fid, title, text, body))

# app icon inlined from the exported SVG (the file in assets/ is the source)
def app_icon(name, px):
    t = open(A + name).read()
    t = re.sub(r'<title>.*?</title>', '', t)
    t = re.sub(r' width="1024" height="1024"', ' width="%d" height="%d"' % (px, px), t, count=1)
    return t.replace(' role="img"', ' aria-hidden="true"')

PLANNER = ('<svg viewBox="0 0 512 512" width="%d" height="%d" aria-hidden="true"><circle cx="256" cy="256" r="124.5" fill="none" stroke="currentColor" stroke-width="29"/>'
           '<circle cx="256" cy="131.5" r="31" fill="currentColor"/></svg>')

# ---------- 1. logo-mark ----------
def construction(px):
    k = px / 512.0
    def c(v): return v * k
    dx, dy = 256 + 124.5 * math.sin(math.radians(45)), 256 - 124.5 * math.cos(math.radians(45))
    g = ''
    for v in (0, 64, 128, 192, 256, 320, 384, 448, 512):
        g += '<line x1="%g" y1="0" x2="%g" y2="%d" stroke="var(--line2)" stroke-width="1"/><line x1="0" y1="%g" x2="%d" y2="%g" stroke="var(--line2)" stroke-width="1"/>' % (c(v), c(v), px, c(v), px, c(v))
    guides = ('<circle cx="%g" cy="%g" r="%g" fill="none" stroke="var(--c1)" stroke-width="1"/>' % (c(256), c(256), c(110))
              + '<circle cx="%g" cy="%g" r="%g" fill="none" stroke="var(--c1)" stroke-width="1"/>' % (c(256), c(256), c(139))
              + '<circle cx="%g" cy="%g" r="%g" fill="none" stroke="var(--c1)" stroke-width="1"/>' % (c(dx), c(dy), c(31))
              + '<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="var(--c1)" stroke-width="1"/>' % (c(256), c(256), c(dx), c(dy)))
    return ('<svg width="%d" height="%d" viewBox="0 0 %d %d" aria-hidden="true" class="mk" style="background:var(--main);border-radius:12px;--logo-accent:var(--c1)">%s'
            '<use href="#m-eng" width="%d" height="%d"/>%s</svg>' % (px, px, px, px, g, px, px, guides))
mark_body = (
    '<div class="bg3"><div class="bcol"><h3 class="bh3">The mark</h3><div class="bbox" style="gap:16px">'
    '<span class="mkt" style="%s;width:200px;height:200px;border-radius:44px">%s</span>'
    '<span class="mkt" style="%s;width:200px;height:200px;border-radius:44px">%s</span></div>'
    '<div class="bcap">A ring with a dot on it, as in Orbyn Planner, with a prompt inside: a chevron and an underscore. The dot is blue, the one place the mark carries colour. Ring and prompt are near-black on off-white, and off-white on near-black in the dark icon.</div></div>'
    '<div class="bcol"><h3 class="bh3">Construction, 512 grid</h3><div class="bbox" style="padding:12px">%s</div>'
    '<div class="bcap">Ring radius 124.5, stroke 29, so the ring runs from 110 to 139. Dot radius 31 centred on the ring at 1:30. The prompt is stroked 29 with round ends, set left of centre so the underscore balances the dot. The ring and the dot are Planner’s own numbers.</div></div>'
    '<div class="bcol"><h3 class="bh3">Clear space and size</h3><div class="bbox" style="gap:28px">'
    '<span style="outline:1px dashed var(--t3);outline-offset:0;padding:%dpx;display:inline-block">%s</span><span class="mk" style="display:flex;gap:12px;align-items:flex-end">%s%s%s</span></div>'
    '<div class="btab"><b>Clear space</b><span>The dot’s diameter (12%% of the mark) on every side.</span><b>Smallest size</b><span>16 px, full colour. The tray version is also 16 px.</span><b>Small sizes</b><span>Use the 16, 20 and 24 px drawings, never a scaled-down large file.</span></div></div></div>'
    % (LT, mk('m-eng', 170), DK, mk('m-eng', 170), construction(330), 16, mk('m-eng', 130), mk('m-eng-24', 24), mk('m-eng-20', 20), mk('m-eng-16', 16)))
f_mark = sec('logo-mark', 'Brand · The mark',
             'Orbyn Engineering’s mark is a ring with a dot on it, like Orbyn Planner’s, with a prompt inside the ring. A ring with a dot says Orbyn; the prompt says this is the app for agents and code. Files: assets/engineering-logo/symbol.svg (full colour), symbol-dark.svg and symbol-mono.svg (currentColor, the dot knocked out of the ring).',
             mark_body)

# ---------- 2. logo-app-icon ----------
icon_body = (
    '<div class="bg3"><div class="bcol"><h3 class="bh3">macOS, light</h3><div class="bbox" style="background:#e9e8e3">%s</div></div>'
    '<div class="bcol"><h3 class="bh3">macOS, dark</h3><div class="bbox" style="background:#2a2a2a">%s</div></div>'
    '<div class="bcol"><h3 class="bh3">In the Dock</h3><div class="bbox" style="gap:12px;align-items:flex-end;background:var(--bg)">%s%s%s</div></div></div>'
    '<div class="btab" style="margin-top:20px"><b>Canvas</b><span>1024 px, with the tile as the template’s 824 px rounded square (corner radius 184) centred, 100 px clear all round. No shadow is drawn in; macOS adds its own.</span>'
    '<b>Light</b><span>Off-white tile #F4F3EE, near-black ring and prompt #1A1A1A, blue dot #3B82F6.</span>'
    '<b>Dark</b><span>Near-black tile #101010, off-white ring and prompt #F4F3EE, light blue dot #60A5FA.</span>'
    '<b>Small sizes</b><span>16 and 32 px use their own drawings with a heavier ring and a bigger dot, so the icon holds up in lists and the Dock’s smallest sizes.</span>'
    '<b>Windows and web</b><span>Windows uses the full-bleed tile (no clear space) as one .ico with 16, 24, 32, 48, 64, 128 and 256 px. The favicon is the 32 px tile and follows the browser’s light or dark setting.</span></div>'
    % (app_icon('app-icon-1024-light.svg', 300), app_icon('app-icon-1024-dark.svg', 300),
       app_icon('app-icon-1024-light.svg', 64), app_icon('app-icon-1024-dark.svg', 64), app_icon('app-icon-1024-light.svg', 40)))
f_icon = sec('logo-app-icon', 'Brand · App icon, light and dark',
             'The macOS app icon in both variants, on the Apple template. Files: assets/engineering-logo/app-icon-1024-light.svg and .png, app-icon-1024-dark.svg and .png, and Orbyn-Engineering.icns built from them. Windows: Orbyn-Engineering.ico. Web: favicon.svg, favicon-16.png, favicon-32.png, apple-touch-icon-180.png, favicon.ico.',
             icon_body)

# ---------- 3. logo-small-sizes ----------
def row_on(bg, fg, label, sid, px, extra=''):
    return ('<div style="display:flex;align-items:center;gap:10px;height:%dpx;padding:0 12px;background:%s;border-radius:8px;color:%s;font-size:12.5px;%s">%s<span>%s</span></div>'
            % (px + 16, bg, fg, extra, mk(sid, px), label))
def zoomed(sid, px, z):
    return '<span class="bbox" style="padding:10px;min-height:0;background:var(--main)">%s</span>' % mk(sid, px * z)
small_body = (
    '<div class="bg3">'
    '<div class="bcol"><h3 class="bh3">16 px · sidebar, tabs, lists</h3><div class="bbox" style="flex-direction:column;align-items:stretch;gap:6px">%s%s</div><div class="bcap">Ring 2 px, dot 4.8 px, prompt 1.4 px. Every ring edge sits on a whole pixel.</div>%s</div>'
    '<div class="bcol"><h3 class="bh3">20 px · title bar, thread header</h3><div class="bbox" style="flex-direction:column;align-items:stretch;gap:6px">%s%s</div><div class="bcap">Ring 2 px, dot 5.6 px, prompt 1.7 px.</div>%s</div>'
    '<div class="bcol"><h3 class="bh3">24 px · settings pages, dialogs</h3><div class="bbox" style="flex-direction:column;align-items:stretch;gap:6px">%s%s</div><div class="bcap">Ring 2.5 px, dot 6.6 px, prompt 2 px.</div>%s</div></div>'
    '<div class="btab" style="margin-top:20px"><b>Colour</b><span>Ring and prompt take the text colour of the place they sit in. The dot takes --logo-accent, which is the blue c1 (it lightens in dark and dim). Files: assets/engineering-logo/symbol-16.svg, symbol-20.svg, symbol-24.svg.</span>'
    '<b>Sidebar row</b><span>The mark replaces no icon: it belongs in the title bar and in About, not in the thread list.</span>'
    '<b>16 px check</b><span>Next to Planner’s mark at 16 px the two differ by the blue dot at 1:30 and the prompt, so a Planner tab and an Engineering tab are never mistaken.</span></div>'
    % (row_on('var(--sel)', 'var(--t1)', 'Orbyn Engineering', 'm-eng-16', 16), row_on('transparent', 'var(--t2)', 'Fix login redirect', 'm-eng-16', 16), zoomed('m-eng-16', 16, 8),
       row_on('var(--sel)', 'var(--t1)', 'Orbyn Engineering', 'm-eng-20', 20), row_on('transparent', 'var(--t2)', 'Fix login redirect', 'm-eng-20', 20), zoomed('m-eng-20', 20, 6),
       row_on('var(--sel)', 'var(--t1)', 'Orbyn Engineering', 'm-eng-24', 24), row_on('transparent', 'var(--t2)', 'Fix login redirect', 'm-eng-24', 24), zoomed('m-eng-24', 24, 5)))
f_small = sec('logo-small-sizes', 'Brand · Small sizes: 16, 20 and 24 px',
              'Three drawings of the mark for the title bar and sidebar, each set on the pixel grid rather than scaled from the large file. Shown at their real size on a selected and a plain row, then magnified.',
              small_body)

# ---------- 4. logo-mono-tray ----------
def menubar(bg, fg, label):
    return ('<div style="background:%s;color:%s;height:30px;border-radius:8px;display:flex;align-items:center;gap:16px;padding:0 14px;font-size:12.5px;width:100%%;box-sizing:border-box">'
            '<span>Orbyn Engineering</span><span style="margin-left:auto;display:flex;align-items:center;gap:14px"><span>Sat 7 Nov</span>%s<span>14:32</span></span></div>'
            % (bg, fg, '<svg class="mk" width="18" height="18" style="color:%s" aria-hidden="true"><use href="#m-eng-tray"/></svg>' % fg))
tray_body = (
    '<div class="bg2"><div class="bcol"><h3 class="bh3">Menu bar, light</h3><div class="bbox" style="flex-direction:column;align-items:stretch;background:#d9d8d3">%s</div></div>'
    '<div class="bcol"><h3 class="bh3">Menu bar, dark</h3><div class="bbox" style="flex-direction:column;align-items:stretch;background:#262626">%s</div></div></div>'
    '<div class="btab" style="margin-top:20px"><b>Shape</b><span>Ring and prompt as in the 16 px drawing, with the dot cut clear of the ring so a one-colour mark still reads as an orbiting dot.</span>'
    '<b>Colour</b><span>One colour only: black on a transparent background, saved as a template image so macOS tints it for light, dark and a highlighted menu bar. No blue, no tile.</span>'
    '<b>Sizes</b><span>18 px at 1x and 36 px at 2x (16 px drawing on an 18 px canvas). Files: assets/engineering-logo/tray-template.svg, tray-template.png, tray-template@2x.png. On Windows the same drawing is tinted white or black to match the taskbar.</span></div>'
    % (menubar('#e8e7e2', '#1a1a1a', 'light'), menubar('#1f1f1f', '#f4f3ee', 'dark')))
f_tray = sec('logo-mono-tray', 'Brand · Menu bar and tray mark (one colour)',
             'The monochrome mark for the macOS menu bar and the Windows tray. Drawn here on a light and a dark menu bar.',
             tray_body)

# ---------- 5. logo-family ----------
def tile_ic(inner_svg, px, bg='#f4f3ee', fg='#1a1a1a', accent='#3b82f6', extra=''):
    return '<span class="mkt" style="width:%dpx;height:%dpx;border-radius:%dpx;background:%s;color:%s;--logo-accent:%s;border-color:rgba(0,0,0,.08)">%s</span>' % (px, px, int(px * .22), bg, fg, accent, inner_svg)
def svg_file(name, px):
    t = open(A + name).read()
    t = re.sub(r'<title>.*?</title>', '', t)
    t = re.sub(r'width="\d+" height="\d+"', 'width="%d" height="%d"' % (px, px), t, count=1)
    return t.replace(' role="img"', ' aria-hidden="true"')
fam_body = (
    '<div class="bg2"><div class="bcol"><h3 class="bh3">Orbyn Planner</h3><div class="bbox" style="gap:24px">%s<span style="display:flex;gap:12px;align-items:flex-end">%s%s</span></div>'
    '<div class="bcap">A ring and a dot at 12 o’clock. Near-black on off-white. No colour. At 32 and 16 px, as it would sit in a list.</div></div>'
    '<div class="bcol"><h3 class="bh3">Orbyn Engineering</h3><div class="bbox" style="gap:24px">%s<span style="display:flex;gap:12px;align-items:flex-end">%s%s</span></div>'
    '<div class="bcap">The same ring and dot, with the dot at 1:30 in blue and a prompt inside. The 32 and 16 px tiles have their own drawings.</div></div></div>'
    '<div class="btab" style="margin-top:20px"><b>Shared</b><span>One ring (radius 124.5, stroke 29 on the 512 grid), one dot (radius 31, centred on the ring), the same tile and corner radius, the same off-white and near-black. Both are drawn on the Apple template with the same clear space.</span>'
    '<b>What changes</b><span>Each app gets its own glyph inside the ring, and its dot moves round the ring: 12 o’clock for Planner, 1:30 for Engineering. The dot is the family’s one point of colour; Planner’s is ink, Engineering’s is blue. A later app (Notes, Studio) follows the same rules with a glyph and a dot position of its own.</span>'
    '<b>Told apart at 16 px</b><span>Engineering is the ring with a blue dot and a mark inside, Planner is the empty ring. Place them side by side in the Dock and neither can be taken for the other.</span></div>'
    % (tile_ic(PLANNER % (66, 66), 120), tile_ic(PLANNER % (17, 17), 32), tile_ic(PLANNER % (9, 9), 16),
       tile_ic(mk('m-eng', 84), 120), svg_file('tile-32-light.svg', 32), svg_file('tile-16-light.svg', 16)))
fam_body = fam_body.replace('<svg viewBox="0 0 512 512" width=', '<svg class="mk" viewBox="0 0 512 512" width=')
f_family = sec('logo-family', 'Brand · Planner and Engineering as one family',
               'The two marks side by side, with the rules they share and the one thing that changes between them. Planner’s mark is drawn from the Planner app icon.',
               fam_body)

# ---------- 6. logo-about (macOS About window) ----------
about_win = (
    '<div style="width:300px;background:var(--main);border-radius:12px;border:1px solid var(--line2);box-shadow:0 18px 50px rgba(0,0,0,.25);display:flex;flex-direction:column;align-items:center;padding:14px 0 26px;gap:6px">'
    '<div class="lights" style="align-self:flex-start;margin-left:14px"><i></i><i></i><i></i></div>'
    '<span style="margin-top:8px">%s</span><b style="font-size:16px;font-weight:600;margin-top:10px;color:var(--t1)">Orbyn Engineering</b>'
    '<span style="font-size:12px;color:var(--t3)">Version 0.42.1 (4212)</span>'
    '<span style="font-size:12px;color:var(--t3);margin-top:8px">Agents that work in your projects</span>'
    '<span style="font-size:12px;color:var(--t3)">while you stay in control.</span>'
    '<span style="display:flex;gap:14px;margin-top:12px;font-size:12px;color:var(--t2)"><span style="text-decoration:underline;text-underline-offset:2px">Licences</span><span style="text-decoration:underline;text-underline-offset:2px">orbyn.dev</span></span></div>'
    % app_icon('app-icon-1024-light.svg', 112).replace('width="112" height="112"', 'width="112" height="112" class="mk"'))
about_body = ('<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px;align-items:center;justify-items:center">'
              '<div class="bbox" style="width:100%%;box-sizing:border-box;min-height:360px;background:var(--bg)">%s</div>'
              '<div class="bcol" style="max-width:380px"><h3 class="bh3">The macOS About window</h3>'
              '<div class="btab" style="grid-template-columns:110px minmax(0,1fr)"><b>Icon</b><span>The app icon at 112 px, light variant, centred.</span><b>Name</b><span>Orbyn Engineering, 16 px semibold.</span>'
              '<b>Version</b><span>Version and build in the secondary colour.</span><b>Links</b><span>Licences (the same list as Settings › About) and orbyn.dev.</span></div>'
              '<div class="bcap">This is the system About panel (Orbyn Engineering › About Orbyn Engineering), the one place the full app icon is drawn at this size. Settings › About shows the same mark as a tile.</div></div></div>' % about_win)
f_about = sec('logo-about', 'Brand · About Orbyn Engineering (macOS)',
              'The standard About window with the app icon, the name, the version and two links.',
              about_body)

# ---------- 7. logo-settings-about: s-about with the mark replacing the "O" tile ----------
a = s.index('<section id="s-about"'); b = s.index('</section>', a) + len('</section>')
src = s[a:b]
f_sabout = src.replace('<section id="s-about">', '<section id="logo-settings-about">', 1)
f_sabout = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>Brand · Settings › About with the mark</h2><p>The “O” tile at the head of the About card is replaced by the Orbyn Engineering mark: the tile at 40 px, in the theme’s light or dark variant (off-white tile with near-black ring in light, near-black tile with off-white ring in dark and dim). The tile’s own corner radius is 9 px, the mark inside is 28 px. Nothing else on the page changes.</p>', f_sabout, count=1, flags=re.S)
old = re.search(r'<span class="pl" style="width:40px;height:40px[^>]*>O</span>', f_sabout)
assert old, 'About tile not found'
f_sabout = f_sabout.replace(old.group(0), tile(40, 28, 9))
f_sabout = f_sabout.replace('class="app uni has-side"', 'class="app uni has-side" data-th="light"', 1) if 'data-th' not in f_sabout.split('<div class="stage">')[1][:80] else f_sabout

# ---------- 8. logo-blank-state: thread-empty with the mark ----------
a = s.index('<section id="thread-empty"'); b = s.index('</section>', a) + len('</section>')
src = s[a:b]
f_blank = src.replace('<section id="thread-empty">', '<section id="logo-blank-state">', 1)
f_blank = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>Brand · Blank state and splash</h2><p>The mark sits above the headline on the screens that have nothing else to show: a project with no threads, and the splash while the app opens. It is the 48 px symbol without a tile, ring and prompt in the secondary colour and the dot in blue, so it reads as part of the page rather than a button. The splash (left) is the same mark at 64 px, centred on the window background; it appears only when the app takes longer than 400 ms to open and goes as soon as the real screen is ready. The empty project (middle) uses the 48 px mark. Errors (right) keep their own icon, not the mark.</p>', f_blank, count=1, flags=re.S)
f_blank = f_blank.replace('<div class="empty"><h4>No threads yet</h4>', '<div class="empty"><span class="mk" style="color:var(--t3)">%s</span><h4>No threads yet</h4>' % mk('m-eng', 48), 1)
_m = f_blank.index('<main class="emain flat" style="padding:28px">'); _e = f_blank.index('</main>', _m) + len('</main>')
f_blank = f_blank[:_m] + '<main class="emain flat" style="display:grid;place-items:center;background:var(--bg)"><span class="mk" style="color:var(--t2)">%s</span></main>' % mk('m-eng', 64) + f_blank[_e:]
assert 'm-eng' in f_blank

# ---------- 9. logo-cards: where the mark appears on update and pull request cards ----------
def card_row(title, body):
    return '<div class="bcol"><h3 class="bh3">%s</h3>%s</div>' % (title, body)
cards_body = (
    '<div class="bg3" style="grid-template-columns:1.35fr 1fr 1fr">'
    + card_row('Update card (Settings › About)',
               '<div class="card" style="flex-direction:row;align-items:center;gap:14px">%s<div><b style="font-weight:500">Orbyn Engineering 0.42.1</b><br><span class="t3" style="font-size:12px">Update 0.43.0 downloaded · what’s new</span></div><span style="margin-left:auto" class="btn">Restart to update</span></div>' % tile(40, 28, 9)
               + '<div class="bcap">The tile, 40 px, is the card’s lead. It appears only for the app’s own row; an agent CLI row keeps its provider’s letter.</div>')
    + card_row('Update pill and dialog row',
               '<div class="card" style="flex-direction:row;align-items:center;gap:10px;padding:8px 12px"><span class="mk" style="color:var(--t2)">%s</span><span style="color:var(--t2);font-size:12.5px">Updates waiting · 2</span></div>' % mk('m-eng-16', 16)
               + '<div class="card" style="flex-direction:row;align-items:center;gap:10px;padding:8px 12px">%s<span style="flex:1"><b style="font-weight:500;font-size:12.5px">Orbyn Engineering</b><br><span class="t3" style="font-size:12px">0.42.1 → 0.43.0</span></span><span class="t3" style="font-size:12px">What’s new</span></div>' % tile(28, 20, 7, 'm-eng-20')
               + '<div class="bcap">The sidebar pill takes the 16 px mark in the secondary colour. The dialog’s app row takes a 28 px tile.</div>')
    + card_row('Pull request created by the app',
               '<div class="card"><b style="font-weight:500">Fix login redirect</b><span class="t3" style="font-size:12px">orbyn-engineering · fix/login → main · 3 files</span>'
               '<span style="display:flex;align-items:center;gap:6px;color:var(--t3);font-size:12px;margin-top:4px"><span class="mk" style="color:var(--t3)">%s</span>Opened with Orbyn Engineering</span></div>' % mk('m-eng-16', 16)
               + '<div class="bcap">A pull request the app opens ends with one quiet line and the 16 px mark in the secondary colour, which is the only branding the app adds to a pull request. The line is plain text, so it also reads in a plain-text description.</div>')
    + '</div>')
f_cards = sec('logo-cards', 'Brand · The mark on update and pull request cards',
              'Where the mark appears on cards in the app: the About update card, the update pill and dialog row, and the line at the foot of a pull request the app opens. It appears nowhere else on a card.',
              cards_body)

# ---------- insert all after the last Dialog/phone frames, before the closing of the last section ----------
last = s.rindex('</section>') + len('</section>')
s = s[:last] + f_mark + f_icon + f_small + f_tray + f_family + f_about + f_sabout + f_blank + f_cards + s[last:]

# nav links at the end of the toc
links = ''.join('<a href="#%s">%s</a>' % (i, t) for i, t in (
    ('logo-mark', 'Brand: the mark'), ('logo-app-icon', 'Brand: app icon, light and dark'), ('logo-small-sizes', 'Brand: small sizes'),
    ('logo-mono-tray', 'Brand: menu bar and tray'), ('logo-family', 'Brand: Planner and Engineering'), ('logo-about', 'Brand: About window'),
    ('logo-settings-about', 'Brand: Settings › About'), ('logo-blank-state', 'Brand: blank state and splash'), ('logo-cards', 'Brand: update and pull request cards')))
j = s.index('</nav>')
s = s[:j] + links + s[j:]
m = re.search(r'(\d+) screens', s)
s = s[:m.start()] + '%d screens' % (int(m.group(1)) + 9) + s[m.end():]
open(P, 'w').write(s)
