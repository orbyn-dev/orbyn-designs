"""Brand frames for every Orbyn product: Planner, Notes (with Study), Studio, Account, orbyn.dev (the umbrella mark),
and one family frame in Components (logo-family). The marks' files are built by kit/logo_family.py (assets/<product>-logo/)
and kit/logo_engineering.py (assets/engineering-logo/). Idempotent: an artifact that already has id="logo-mark" is skipped.
Run from the repo root, after the two asset builders. Follows the Engineer frames and their decisions: no mark in the
unified title bar, no pull request footer, copyright "© 2026 Anh Dang", the native About panel shows name, version, mark
and copyright only."""
import re, sys, math

A = 'assets/'
PR = {  # key: name, dir, accent var, dot position, glyph words, kind, tagline, dot angle
    'planner': dict(name='Orbyn Planner', d='planner-logo', var=None, pos='12 o’clock', angle=0, glyph='none (the ring and dot alone)', kind='desktop',
                    tag='Tasks, lists, projects and calendar.', file='planner-designs.html', light=None),
    'engineering': dict(name='Orbyn Engineering', d='engineering-logo', var='--c1', pos='1:30', angle=45, glyph='a prompt: a chevron and an underscore', kind='desktop',
                        tag='A workspace for coding agents.', file='engineer-designs.html', light='#3b82f6'),
    'notes': dict(name='Orbyn Notes', d='notes-logo', var=None, pos='12 o’clock', angle=0, glyph='two lines of text, the second shorter', kind='desktop',
                  tag='Encrypted notes and pages.', file='notes-designs.html', light=None),
    'studio': dict(name='Orbyn Studio', d='studio-logo', var='--c3', pos='7:30', angle=225, glyph='a play triangle', kind='desktop',
                   tag='Films, lyric videos and demos, made from code.', file='studio-designs.html', light='#a855f7'),
    'account': dict(name='Orbyn Account', d='account-logo', var='--c4', pos='10:30', angle=315, glyph='a person: a head over rounded shoulders', kind='web',
                    tag='Your Orbyn account.', file='account-designs.html', light='#f97316'),
    'orbyn': dict(name='Orbyn', d='orbyn-logo', var=None, pos='none', angle=None, glyph='none (the ring alone)', kind='web',
                  tag='Orbyn.', file='orbyn-dev-designs.html', light=None),
}
LT = 'background:#f4f3ee;color:#1a1a1a;border:1px solid rgba(0,0,0,.08)'
DK = 'background:#101010;color:#f4f3ee;border:1px solid rgba(255,255,255,.1)'

CSS = """
.app{--mk-bg:#f4f3ee;--mk-ink:#1a1a1a}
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
.btab2{grid-template-columns:130px minmax(0,1fr) 130px minmax(0,1fr)}
.zoom{image-rendering:pixelated}
"""

def rd(p):
    return open(p).read()

def inner(path):
    t = re.sub(r'^<svg[^>]*>', '', rd(path).strip())
    t = re.sub(r'<title>.*?</title>', '', t)
    return t[:-len('</svg>')]

def symbols(pk):
    """theme-aware symbols: ring and glyph take currentColor, the dot takes --logo-accent."""
    p = PR[pk]; d = A + p['d'] + '/'
    def fix(t):
        t = t.replace('#1a1a1a', 'currentColor')
        if p['light']:
            t = t.replace('fill="%s"' % p['light'], 'fill="var(--logo-accent,%s)"' % p['light'])
        return t
    big = fix(inner(d + 'symbol.svg'))
    out = '<symbol id="m-%s" viewBox="0 0 512 512">%s</symbol>' % (pk, big)
    for n in (16, 20, 24):
        out += '<symbol id="m-%s-%d" viewBox="0 0 %d %d">%s</symbol>' % (pk, n, n, n, inner(d + 'symbol-%d.svg' % n))
    tray = re.sub(r'(<defs>.*?</defs>)|#000', lambda match: match.group(1) or 'currentColor', inner(d + 'tray-template.svg'), flags=re.S)
    out += '<symbol id="m-%s-tray" viewBox="-1 -1 18 18">%s</symbol>' % (pk, tray)
    return out

def mk(sid, px, extra=''):
    return '<svg class="mk" width="%d" height="%d" aria-hidden="true"%s><use href="#%s"/></svg>' % (px, px, extra, sid)

def acc(pk):
    v = PR[pk]['var']
    return '--logo-accent:var(%s)' % v if v else '--logo-accent:currentColor'

def tile(pk, px, glyph_px, r, sid=None, extra=''):
    sid = sid or 'm-' + pk
    return '<span class="mkt" style="width:%dpx;height:%dpx;border-radius:%dpx;%s%s">%s</span>' % (px, px, r, acc(pk), extra, mk(sid, glyph_px))

def sec(fid, title, text, body, pk):
    return ('<section id="%s"><h2>%s</h2><p>%s</p><div class="stage"><div class="app brand" data-th="light" style="%s">%s</div></div></section>'
            % (fid, title, text, acc(pk), body))

def file_svg(path, px, cls=''):
    t = rd(path)
    t = re.sub(r'<title>.*?</title>', '', t)
    t = re.sub(r'width="\d+" height="\d+"', 'width="%d" height="%d"' % (px, px), t, count=1)
    return t.replace(' role="img"', ' aria-hidden="true"')

def construction(pk, px):
    k = px / 512.0
    ang = PR[pk]['angle']
    g = ''
    for v in (0, 64, 128, 192, 256, 320, 384, 448, 512):
        g += ('<line x1="%g" y1="0" x2="%g" y2="%d" stroke="var(--line2)" stroke-width="1"/>'
              '<line x1="0" y1="%g" x2="%d" y2="%g" stroke="var(--line2)" stroke-width="1"/>') % (v * k, v * k, px, v * k, px, v * k)
    guides = ('<circle cx="%g" cy="%g" r="%g" fill="none" stroke="var(--c1)" stroke-width="1"/>' % (256 * k, 256 * k, 110 * k)
              + '<circle cx="%g" cy="%g" r="%g" fill="none" stroke="var(--c1)" stroke-width="1"/>' % (256 * k, 256 * k, 139 * k))
    if ang is not None:
        dx, dy = 256 + 124.5 * math.sin(math.radians(ang)), 256 - 124.5 * math.cos(math.radians(ang))
        guides += ('<circle cx="%g" cy="%g" r="%g" fill="none" stroke="var(--c1)" stroke-width="1"/>' % (dx * k, dy * k, 31 * k)
                   + '<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="var(--c1)" stroke-width="1"/>' % (256 * k, 256 * k, dx * k, dy * k))
    return ('<svg width="%d" height="%d" viewBox="0 0 %d %d" aria-hidden="true" class="mk" style="background:var(--main);border-radius:12px;%s">%s'
            '<use href="#m-%s" width="%d" height="%d"/>%s</svg>' % (px, px, px, px, acc(pk), g, pk, px, px, guides))

# ---------------- frames ----------------
def f_mark(pk):
    p = PR[pk]
    # These two swatches demonstrate fixed light/dark variants in every gallery theme.
    light_mark = file_svg(A + p['d'] + '/symbol.svg', 170)
    dark_mark = file_svg(A + p['d'] + '/symbol-dark.svg', 170)
    dotline = ('The dot sits at %s on the ring%s.' % (p['pos'], (' and is %s' % ('ink, like Planner’s shipped icon' if pk == 'planner' else 'ink, matching Planner’s mark' if pk == 'notes' else 'the app’s accent colour (' + p['var'].replace('--', '') + ')')))) if p['angle'] is not None else 'There is no dot: the umbrella mark is the ring alone.'
    gl = 'Inside the ring: %s.' % p['glyph'] if pk not in ('planner', 'orbyn') else ('The ring and the dot, nothing inside.' if pk == 'planner' else 'The ring alone, nothing inside.')
    body = (
        '<div class="bg3"><div class="bcol"><h3 class="bh3">The mark</h3><div class="bbox" style="gap:16px">'
        '<span class="mkt" style="%s;width:200px;height:200px;border-radius:44px">%s</span>'
        '<span class="mkt" style="%s;width:200px;height:200px;border-radius:44px">%s</span></div>'
        '<div class="bcap">%s %s The tile is off-white in light and near-black in dark; ring and glyph are near-black or off-white.</div></div>'
        '<div class="bcol"><h3 class="bh3">Construction, 512 grid</h3><div class="bbox" style="padding:12px">%s</div>'
        '<div class="bcap">The family’s construction: ring radius 124.5 and stroke 29 (so the ring runs from 110 to 139), dot radius 31 centred on the ring. Only the glyph, the dot’s position and its accent change from app to app.</div></div>'
        '<div class="bcol"><h3 class="bh3">Clear space and size</h3><div class="bbox" style="gap:28px">'
        '<span style="outline:1px dashed var(--t3);outline-offset:0;padding:16px;display:inline-block">%s</span><span class="mk" style="display:flex;gap:12px;align-items:flex-end">%s%s%s</span></div>'
        '<div class="btab"><b>Clear space</b><span>The dot’s diameter (12%% of the mark) on every side.</span><b>Smallest size</b><span>16 px, full colour.</span><b>Small sizes</b><span>Use the 16, 20 and 24 px drawings, never a scaled-down large file.</span></div></div></div>'
        % (LT + ';' + acc(pk), light_mark, DK + ';' + acc(pk), dark_mark, dotline, gl, construction(pk, 330),
           mk('m-' + pk, 130), mk('m-%s-24' % pk, 24), mk('m-%s-20' % pk, 20), mk('m-%s-16' % pk, 16)))
    return sec('logo-mark', 'Brand · The mark',
               '%s’s mark, in the family of the Orbyn apps: a ring with a dot on it, and a glyph that says what the app is for. Files: assets/%s/symbol.svg (full colour), symbol-dark.svg and symbol-mono.svg (currentColor, the dot knocked out of the ring). All six marks are together in Components › logo-family.' % (p['name'], p['d']),
               body, pk)

def app_icon(pk, name, px):
    t = rd(A + PR[pk]['d'] + '/' + name)
    t = re.sub(r'<title>.*?</title>', '', t)
    t = re.sub(r' width="1024" height="1024"', ' width="%d" height="%d"' % (px, px), t, count=1)
    return t.replace(' role="img"', ' aria-hidden="true"').replace('<svg ', '<svg class="mk" ', 1)

def f_icon(pk):
    p = PR[pk]; d = p['d']; fp = {'planner': 'Orbyn-Planner', 'notes': 'Orbyn-Notes', 'studio': 'Orbyn-Studio', 'engineering': 'Orbyn-Engineering'}[pk]
    body = (
        '<div class="bg3"><div class="bcol"><h3 class="bh3">macOS, light</h3><div class="bbox" style="background:#e9e8e3">%s</div></div>'
        '<div class="bcol"><h3 class="bh3">macOS, dark</h3><div class="bbox" style="background:#2a2a2a">%s</div></div>'
        '<div class="bcol"><h3 class="bh3">In the Dock</h3><div class="bbox" style="gap:12px;align-items:flex-end;background:var(--bg)">%s%s%s</div></div></div>'
        '<div class="btab" style="margin-top:20px"><b>Canvas</b><span>1024 px, with the tile as the template’s 824 px rounded square (corner radius 184) centred, 100 px clear all round. No shadow is drawn in; macOS adds its own.</span>'
        '<b>Light and dark</b><span>Light: off-white tile #F4F3EE, near-black ring and glyph #1A1A1A. Dark: near-black tile #101010, off-white ring and glyph #F4F3EE. The dot is the accent: %s.</span>'
        '<b>Dark tile contrast</b><span>The dark tile (#101010) on Dark and Dim backgrounds is only 1.03 to 1.15:1 by design. The 1 px border carries the edge, as it does for Apple’s own icons.</span>'
        '<b>Small sizes</b><span>16 and 32 px use their own drawings with a heavier ring and a bigger dot, so the icon holds up in lists and the Dock’s smallest sizes.</span>'
        '<b>Windows and web</b><span>Windows uses the full-bleed tile as one .ico with 16, 24, 32, 48, 64, 128 and 256 px. The favicon is the 32 px tile and follows the browser’s light or dark setting.</span></div>'
        % (app_icon(pk, 'app-icon-1024-light.svg', 300), app_icon(pk, 'app-icon-1024-dark.svg', 300),
           app_icon(pk, 'app-icon-1024-light.svg', 64), app_icon(pk, 'app-icon-1024-dark.svg', 64), app_icon(pk, 'app-icon-1024-light.svg', 40),
           ('ink (no colour)' if not p['var'] else '%s, %s in light, lightened in dark' % (p['var'].replace('--', ''), p['light']))))
    return sec('logo-app-icon', 'Brand · App icon, light and dark',
               'The macOS app icon in both variants, on the Apple template. Files: assets/%s/app-icon-1024-light.svg and .png, app-icon-1024-dark.svg and .png, and %s.icns built from them. Windows: %s.ico. Web: favicon.svg, favicon-16.png, favicon-32.png, apple-touch-icon-180.png, favicon.ico.' % (d, fp, fp),
               body, pk)

def row_on(pk, bg, fg, label, sid, px):
    return ('<div style="display:flex;align-items:center;gap:10px;height:%dpx;padding:0 12px;background:%s;border-radius:8px;color:%s;font-size:12.5px;%s">%s<span>%s</span></div>'
            % (px + 16, bg, fg, acc(pk), mk(sid, px), label))
def zoomed(sid, px, z, pk):
    return '<span class="bbox" style="padding:10px;min-height:0;background:var(--main);%s">%s</span>' % (acc(pk), mk(sid, px * z))

def f_small(pk):
    p = PR[pk]
    if p['kind'] == 'desktop':
        rowsA = 'Sidebar and tab rows, list and dialog rows'
    else:
        rowsA = 'Browser tab, page header and sign-in card'
    labels = {'planner': ('Orbyn Planner', 'Today'), 'notes': ('Orbyn Notes', 'Meeting notes'), 'studio': ('Orbyn Studio', 'Spring launch film'),
              'engineering': ('Orbyn Engineering', 'Fix login redirect'), 'account': ('Orbyn Account', 'Devices'), 'orbyn': ('Orbyn', 'Apps')}[pk]
    cols = ''
    for n, cap in ((16, 'Ring 2 px, dot 4.8 px. Every ring edge sits on a whole pixel.'), (20, 'Ring 2 px, dot 5.6 px.'), (24, 'Ring 2.5 px, dot 6.6 px.')):
        cols += ('<div class="bcol"><h3 class="bh3">%d px</h3><div class="bbox" style="flex-direction:column;align-items:stretch;gap:6px">%s%s</div><div class="bcap">%s</div>%s</div>'
                 % (n, row_on(pk, 'var(--sel)', 'var(--t1)', labels[0], 'm-%s-%d' % (pk, n), n), row_on(pk, 'transparent', 'var(--t2)', labels[1], 'm-%s-%d' % (pk, n), n),
                    cap, zoomed('m-%s-%d' % (pk, n), n, {16: 8, 20: 6, 24: 5}[n], pk)))
    web = ''
    if p['kind'] == 'web':
        web = ('<div class="bg2" style="margin-top:20px"><div class="bcol"><h3 class="bh3">Browser tab</h3><div class="bbox" style="justify-content:flex-start;background:var(--bg)">'
               '<span style="display:inline-flex;align-items:center;gap:8px;background:var(--main);border-radius:8px 8px 0 0;padding:8px 14px;font-size:12.5px;color:var(--t2);%s">%s%s</span></div>'
               '<div class="bcap">The favicon is the 16 px tile (and the 32 px tile at 2x). Files: favicon.svg, favicon-16.png, favicon-32.png, favicon.ico, apple-touch-icon-180.png.</div></div>'
               '<div class="bcol"><h3 class="bh3">Favicon sizes</h3><div class="bbox" style="gap:18px;align-items:flex-end">%s%s%s</div>'
               '<div class="bcap">16 and 32 px tiles, then the 180 px square used when the page is added to a home screen.</div></div></div>'
               % (acc(pk), file_svg(A + p['d'] + '/tile-16-light.svg', 16), '<span>%s</span>' % labels[0],
                  file_svg(A + p['d'] + '/tile-16-light.svg', 16), file_svg(A + p['d'] + '/tile-32-light.svg', 32), file_svg(A + p['d'] + '/tile-512-light.svg', 64)))
    body = ('<div class="bg3">%s</div>%s<div class="btab" style="margin-top:20px"><b>Where</b><span>%s. The unified 44 px title bar carries no mark on any platform.</span>'
            '<b>Colour</b><span>Ring and glyph take the text colour of the place they sit in. The dot takes --logo-accent (%s). Files: assets/%s/symbol-16.svg, symbol-20.svg, symbol-24.svg. Never scale the large file down.</span>'
            '<b>16 px check</b><span>At 16 px the glyph distinguishes Notes from Planner, which shares its ink top dot. The other apps add their own dot position and colour (see Components › logo-family).</span></div>'
            % (cols, web, rowsA, 'the app’s accent, ' + p['var'].replace('--', '') if p['var'] else 'ink', p['d']))
    return sec('logo-small-sizes', 'Brand · Small sizes: 16, 20 and 24 px',
               'Three drawings of %s’s mark for rows, headers and tabs, each set on the pixel grid rather than scaled from the large file. Shown at their real size on a selected and a plain row, then magnified.' % p['name'],
               body, pk)

def f_tray(pk):
    p = PR[pk]
    def menubar(bg, fg):
        return ('<div style="background:%s;color:%s;height:30px;border-radius:8px;display:flex;align-items:center;gap:16px;padding:0 14px;font-size:12.5px;width:100%%;box-sizing:border-box">'
                '<span>%s</span><span style="margin-left:auto;display:flex;align-items:center;gap:14px"><span>Sat 7 Nov</span>%s<span>14:32</span></span></div>'
                % (bg, fg, p['name'], '<svg class="mk" width="18" height="18" style="color:%s" aria-hidden="true"><use href="#m-%s-tray"/></svg>' % (fg, pk)))
    body = ('<div class="bg2"><div class="bcol"><h3 class="bh3">Menu bar, light</h3><div class="bbox" style="flex-direction:column;align-items:stretch;background:#d9d8d3">%s</div></div>'
            '<div class="bcol"><h3 class="bh3">Menu bar, dark</h3><div class="bbox" style="flex-direction:column;align-items:stretch;background:#262626">%s</div></div></div>'
            '<div class="btab" style="margin-top:20px"><b>Shape</b><span>Ring and glyph as in the 16 px drawing%s.</span>'
            '<b>Colour</b><span>One colour only: black on a transparent background, saved as a template image so macOS tints it for light, dark and a highlighted menu bar. No accent, no tile.</span>'
            '<b>Sizes and files</b><span>18 px at 1x and 36 px at 2x. Files: assets/%s/tray-template.svg, tray-template.png, tray-template@2x.png. A white version (tray-template-white.svg, .png, @2x.png) is for dark taskbars: macOS uses the black template and tints it itself; Windows picks the black or the white file by the taskbar theme. The colour app icon is not used in the tray.</span></div>'
            % (menubar('#e8e7e2', '#1a1a1a'), menubar('#1f1f1f', '#f4f3ee'),
               ', with the dot cut clear of the ring so a one-colour mark still reads as an orbiting dot' if p['angle'] is not None else '', p['d']))
    return sec('logo-mono-tray', 'Brand · Menu bar and tray mark (one colour)',
               'The monochrome mark of %s for the macOS menu bar and the Windows tray, drawn on a light and a dark menu bar.' % p['name'], body, pk)

def f_about(pk):
    p = PR[pk]
    win = ('<div style="width:300px;background:var(--main);border-radius:12px;border:1px solid var(--line2);box-shadow:0 18px 50px rgba(0,0,0,.25);display:flex;flex-direction:column;align-items:center;padding:14px 0 26px;gap:6px">'
           '<div class="lights" style="align-self:flex-start;margin-left:14px"><i></i><i></i><i></i></div>'
           '<span style="margin-top:8px">%s</span><b style="font-size:16px;font-weight:600;margin-top:10px;color:var(--t1)">%s</b>'
           '<span style="font-size:12px;color:var(--t3)">Version 0.1.0 (1)</span>'
           '<span style="font-size:12px;color:var(--t3);margin-top:12px">© 2026 Anh Dang</span></div>' % (app_icon(pk, 'app-icon-1024-light.svg', 112), p['name']))
    body = ('<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px;align-items:center;justify-items:center">'
            '<div class="bbox" style="width:100%%;box-sizing:border-box;min-height:360px;background:var(--bg)">%s</div>'
            '<div class="bcol" style="max-width:380px"><h3 class="bh3">The macOS About window</h3>'
            '<div class="btab" style="grid-template-columns:110px minmax(0,1fr)"><b>Icon</b><span>The app icon at 112 px, light variant, centred.</span><b>Name</b><span>%s, 16 px semibold.</span>'
            '<b>Version</b><span>Version and build in the secondary colour. The numbers here are examples.</span><b>Copyright</b><span>© 2026 Anh Dang, one line in the secondary colour. The system panel has no links; Licences and orbyn.dev live in the app’s Settings.</span></div>'
            '<div class="bcap">The system About panel (%s › About %s), the one place the full app icon is drawn at this size.</div></div></div>' % (win, p['name'], p['name'], p['name']))
    return sec('logo-about', 'Brand · About %s (macOS)' % p['name'],
               'The standard About window with the app icon, the name, the version and the copyright line.', body, pk)

def f_family():
    keys = ['planner', 'engineering', 'notes', 'studio', 'account', 'orbyn']
    cols = ''
    for lt_dk in (0, 1):
        pass
    def tile_ic(pk, px, dark):
        st = (DK if dark else LT) + ';width:%dpx;height:%dpx;border-radius:%dpx' % (px, px, int(px * .22))
        filename = 'symbol-dark.svg' if dark else 'symbol.svg'
        fixed_mark = file_svg(A + PR[pk]['d'] + '/' + filename, int(px * .7))
        return '<span class="mkt" style="%s;%s">%s</span>' % (st, acc(pk), fixed_mark)
    row = lambda dark: ''.join('<div class="bcol" style="align-items:center"><span>%s</span><b class="bh3" style="color:inherit">%s</b></div>' % (tile_ic(pk, 120, dark), PR[pk]['name']) for pk in keys)
    small = ''.join('<div class="bcol" style="align-items:center;gap:8px"><span style="display:flex;gap:10px;align-items:flex-end">%s%s%s</span><span class="bcap">%s</span></div>'
                    % (mk('m-%s-24' % pk, 24, ' style="%s"' % acc(pk)), mk('m-%s-20' % pk, 20, ' style="%s"' % acc(pk)), mk('m-%s-16' % pk, 16, ' style="%s"' % acc(pk)), PR[pk]['name'].replace('Orbyn ', '') or 'Orbyn') for pk in keys)
    table = ('<div class="btab btab2" style="grid-template-columns:130px 90px 90px minmax(0,1fr)"><b>App</b><b>Dot at</b><b>Accent</b><b>Glyph</b>'
             + ''.join('<span>%s</span><span>%s</span><span>%s</span><span>%s</span>' % (PR[pk]['name'], PR[pk]['pos'], (PR[pk]['var'].replace('--', '') if PR[pk]['var'] else ('ink' if pk in ('planner', 'notes') else 'none')), PR[pk]['glyph']) for pk in keys) + '</div>')
    body = ('<div class="bcol"><h3 class="bh3">Light</h3><div class="bbox" style="justify-content:space-around;padding:28px 12px;background:#e9e8e3;color:#1a1a1a">%s</div></div>' % row(False)
            + '<div class="bcol" style="margin-top:20px"><h3 class="bh3">Dark</h3><div class="bbox" style="justify-content:space-around;padding:28px 12px;background:#2a2a2a;color:#f4f3ee">%s</div></div>' % row(True)
            + '<div class="bcol" style="margin-top:20px"><h3 class="bh3">At 24, 20 and 16 px</h3><div class="bbox" style="justify-content:space-around;padding:20px 12px;background:var(--main)">%s</div></div>' % small
            + '<div class="bg2" style="margin-top:24px"><div class="bcol"><h3 class="bh3">What is shared and what changes</h3>%s'
              '<div class="bcap">Every app mark on the 512 grid is one ring (radius 124.5, stroke 29) with one dot (radius 31) centred on it; the umbrella mark is the ring alone. What changes from app to app is the glyph inside, the dot’s position round the ring and the dot’s accent. The 24, 20 and 16 px drawings are hand-set, not scaled copies: their ring and dot sizes are set by hand for each size, and the Notes ring is drawn a little smaller.</div></div>'
              '<div class="bcol"><h3 class="bh3">Rules</h3><div class="btab" style="grid-template-columns:120px minmax(0,1fr)">'
              '<b>Clear space</b><span>The dot’s diameter (12%% of the mark) on every side.</span>'
              '<b>Smallest size</b><span>16 px, with the hand-set 16, 20 and 24 px drawings. Never scale the large file down.</span>'
              '<b>Pairing</b><span>One app mark per place. A launcher, the update list or this sheet may show several, always at one size, each with its name beside it, left to right in the order Planner, Engineering, Notes, Studio, Account. The umbrella mark (the ring alone) stands for Orbyn itself: the website, the sign-in and the account menu.</span>'
              '<b>Choosing the accent</b><span>Planner and Notes share an ink dot at 12 o’clock; Notes is distinguished by its two text lines. Other apps use a free dot position (the ring has eight, 45° apart; four are taken) and their own glyph and accent: blue for Engineering, purple for Studio, orange for Account. Never use red or amber (those mean failed and needs you).</span>'
              '<b>Study</b><span>Study lives inside Orbyn Notes and has no mark of its own.</span>'
              '<b>Never</b><span>Recolour the dot to something else, stretch the mark, add a shadow, outline or gradient, or put a mark in the unified title bar.</span></div></div></div>' % table)
    return sec('logo-family', 'Brand · The Orbyn family of marks',
               'All six Orbyn marks together: Planner, Engineering, Notes (with Study), Studio, Account and the umbrella mark used by orbyn.dev. Files: assets/&lt;product&gt;-logo/ for each, and assets/family-sheet.svg and .png with all six in light and dark; assets/README.md lists every file.',
               body, 'planner')

# ---------------- insertion ----------------
def patch(path, pk_list, extra_sections, toc, count_screens=None):
    s = rd(path)
    if 'id="logo-mark"' in s or 'id="logo-family"' in s:
        return False
    syms = ''.join(symbols(pk) for pk in pk_list)
    i = s.index('<symbol id="')
    s = s[:i] + syms + '\n  ' + s[i:]
    i = s.index('</style>')
    s = s[:i] + CSS + s[i:]
    last = s.rindex('</section>') + len('</section>')
    s = s[:last] + ''.join(extra_sections) + s[last:]
    j = s.index('</nav>')
    s = s[:j] + ''.join('<a href="#%s">%s</a>' % (a, t) for a, t in toc) + s[j:]
    if count_screens:
        m = re.search(r'(\d+) screens', s)
        if m:
            s = s[:m.start()] + '%d screens' % (int(m.group(1)) + count_screens) + s[m.end():]
    open(path, 'w').write(s)
    return True

def clone_blank(path, pk, sec_id, subs, text):
    s = rd(path)
    a = s.index('<section id="%s"' % sec_id); b = s.index('</section>', a) + len('</section>')
    t = s[a:b].replace('<section id="%s">' % sec_id, '<section id="logo-blank-state">', 1)
    t = re.sub(r'<h2>.*?</h2><p>.*?</p>', '<h2>Brand · Blank state with the mark</h2><p>%s</p>' % text, t, count=1, flags=re.S)
    for old, new in subs:
        assert old in t, (pk, old[:60])
        t = t.replace(old, new, 1)
    return t

TOC = lambda pk, ids: [(i, 'Brand: ' + n) for i, n in ids]

def run():
    out = []
    desk = [('logo-mark', 'the mark'), ('logo-app-icon', 'app icon, light and dark'), ('logo-small-sizes', 'small sizes'),
            ('logo-mono-tray', 'menu bar and tray'), ('logo-about', 'About window'), ('logo-blank-state', 'blank state')]
    web = [('logo-mark', 'the mark'), ('logo-small-sizes', 'small sizes and favicon')]
    BLANK = {
        'planner': ('p-today-empty', [('<div class="empty" style="align-items:flex-start;padding:30px 0"><h4>', '<div class="empty" style="align-items:flex-start;padding:30px 0"><span class="mk" style="color:var(--t3);%s">%s</span><h4>' % (acc('planner'), mk('m-planner', 48)))],
                    'Planner’s empty Today with the mark above the headline: the 48 px mark in the tertiary colour, left-aligned with the text. The mark appears only on blank screens and in About, never in the sidebar or the unified title bar.'),
        'notes': ('empty-library', [('<span class="icb fill" style="width:40px;height:40px;border-radius:12px"><svg class="ic" aria-hidden="true"><use href="#i-note"/></svg></span>', '<span class="mk" style="color:var(--t2);%s">%s</span>' % (acc('notes'), mk('m-notes', 48)))],
                  'The empty library with the app’s mark in place of the generic note icon: the 48 px symbol without a tile, ring, two text lines and top dot in the secondary colour.'),
        'studio': ('empty-projects', [('<span class="mini-ap" style="background:var(--raise);color:var(--t2)"><svg class="ic" aria-hidden="true"><use href="#i-film"/></svg></span>', '<span class="mk" style="color:var(--t2);%s">%s</span>' % (acc('studio'), mk('m-studio', 48)))],
                   'The empty projects screen with the app’s mark in place of the generic film icon: the 48 px symbol without a tile, ring and glyph in the secondary colour and the dot in the accent purple.'),
    }
    for pk in ('planner', 'notes', 'studio'):
        p = PR[pk]; path = 'artifacts/' + p['file']
        bid, subs, txt = BLANK[pk]
        secs = [f_mark(pk), f_icon(pk), f_small(pk), f_tray(pk), f_about(pk), clone_blank(path, pk, bid, subs, txt)]
        out.append((path, patch(path, [pk], secs, [(i, 'Brand: ' + n) for i, n in desk], 6 if pk == 'planner' else None)))
    for pk in ('account', 'orbyn'):
        p = PR[pk]; path = 'artifacts/' + p['file']
        out.append((path, patch(path, [pk], [f_mark(pk), f_small(pk)], [(i, 'Brand: ' + n) for i, n in web])))
    # Components: one family frame with every mark
    path = 'artifacts/components.html'
    out.append((path, patch(path, ['planner', 'engineering', 'notes', 'studio', 'account', 'orbyn'], [f_family()], [('logo-family', 'Brand: the Orbyn family of marks')])))
    # Engineer: point its Planner and Engineering family frame at the full family
    path = 'artifacts/engineer-designs.html'
    s = rd(path)
    old = 'Planner’s mark is drawn from the Planner app icon.'
    if old in s and 'Components › logo-family' not in s:
        s = s.replace(old, old + ' The whole family (Planner, Engineering, Notes, Studio, Account and the Orbyn umbrella) is in Components › logo-family.', 1)
        open(path, 'w').write(s); out.append((path, True))
    for p, ch in out:
        print(('changed ' if ch else 'unchanged ') + p)

def refresh_notes():
    """Refresh existing Notes brand frames after changing the canonical assets."""
    from pathlib import Path

    def replace_once(source, pattern, replacement):
        result, count = re.subn(pattern, lambda match: replacement, source, count=1, flags=re.S)
        if count != 1:
            raise ValueError('Missing expected brand content: ' + pattern)
        return result

    def update_symbols(source):
        for symbol in re.findall(r'<symbol\b.*?</symbol>', symbols('notes'), re.S):
            sid = re.search(r'id="([^"]+)"', symbol).group(1)
            source = replace_once(source, r'<symbol id="' + re.escape(sid) + r'".*?</symbol>', symbol)
        return source

    path = Path('artifacts/notes-designs.html')
    source = update_symbols(path.read_text(encoding='utf-8'))
    for fid, frame in [('logo-mark', f_mark), ('logo-app-icon', f_icon), ('logo-small-sizes', f_small),
                       ('logo-mono-tray', f_tray), ('logo-about', f_about)]:
        source = replace_once(source, r'<section id="' + fid + r'">.*?</section>', frame('notes'))
    source = source.replace('the dot in the accent green', 'the top dot in the same ink')
    # The blank-state mark follows the surrounding text, without a green override.
    source = source.replace('--logo-accent:var(--c2)', '--logo-accent:currentColor')
    path.write_text(source, encoding='utf-8')

    path = Path('artifacts/components.html')
    source = update_symbols(path.read_text(encoding='utf-8'))
    source = replace_once(source, r'<section id="logo-family">.*?</section>', f_family())
    path.write_text(source, encoding='utf-8')

    # Product badges only: ordinary note/document UI icons remain unchanged.
    badge = inner('assets/notes-logo/tile-32-light.svg').replace('#1a1a1a', 'var(--mk-ink)').replace('#f4f3ee', 'var(--mk-bg)')
    badge = '<span class="appi ap-no" style="background:transparent"><svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true">' + badge + '</svg></span>'
    for filename in ['notes-designs.html', 'orbyn-dev-designs.html']:
        path = Path('artifacts') / filename
        source = path.read_text(encoding='utf-8')
        source, count = re.subn(r'<span class="appi ap-no"[^>]*>.*?</span>', lambda match: badge, source, flags=re.S)
        if count == 0:
            raise ValueError('No Notes product badges found in ' + filename)
        path.write_text(source, encoding='utf-8')


if __name__ == '__main__':
    if sys.argv[1:] == ['--refresh-notes']:
        refresh_notes()
    elif not sys.argv[1:]:
        run()
    else:
        raise SystemExit('Usage: python kit/fix_logo_family.py [--refresh-notes]')
