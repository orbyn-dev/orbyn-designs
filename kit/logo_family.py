"""Orbyn product marks: builds assets/<product>-logo/ for Planner, Notes (and Study), Studio, Account and the
Orbyn umbrella mark, plus assets/family-sheet.svg/.png. Same system as Orbyn Engineering (kit/logo_engineering.py
builds assets/engineering-logo/ and is not touched): a ring (radius 124.5, stroke 29 on the 512 grid), a dot (radius 31)
centred on the ring, a glyph inside. The dot's position and accent colour, and the glyph, tell the apps apart.
Idempotent: rewrites the same bytes. Native tools: rsvg-convert, iconutil, ImageMagick magick.
Portable fallback: resvg-py and Pillow. Use --product notes to rebuild Notes only. Run from the repo root."""
import argparse, math, os, subprocess, shutil, tempfile

INK, PAPER, NIGHT = '#1a1a1a', '#f4f3ee', '#101010'
INK_D = '#f4f3ee'

# product: (title, dir, file prefix, dot angle in degrees clockwise from 12, accent light, accent dark, glyph key)
PRODUCTS = {
    'planner':     ('Orbyn Planner',     'planner-logo',     'Orbyn-Planner',     0,   None,      None,      None),
    'engineering': ('Orbyn Engineering', 'engineering-logo', 'Orbyn-Engineering', 45,  '#3b82f6', '#60a5fa', 'prompt'),
    'notes':       ('Orbyn Notes',       'notes-logo',       'Orbyn-Notes',       0,   None,      None,      'lines'),
    'studio':      ('Orbyn Studio',      'studio-logo',      'Orbyn-Studio',      225, '#a855f7', '#c084fc', 'play'),
    'account':     ('Orbyn Account',     'account-logo',     'Orbyn-Account',     315, '#f97316', '#fb923c', 'person'),
    'compute':     ('Orbyn Compute',     'compute-logo',     'Orbyn-Compute',     135, '#16a34a', '#4ade80', 'cores'),
    'orbyn':       ('Orbyn',             'orbyn-logo',       'Orbyn',             None, None,     None,      None),
}
BUILD = ['planner', 'notes', 'studio', 'account', 'compute', 'orbyn']   # engineering is built by kit/logo_engineering.py

# glyphs on the 512 grid (ring centre 256,256). ('line', x1,y1,x2,y2) ('poly', pts) ('tri', pts) ('dotc', cx,cy,r) ('arc', x1,y1,x2,y2,r)
GLYPH = {
    'prompt': [('poly', [(202, 204), (262, 254), (202, 304)]), ('line', 286, 304, 322, 304)],
    'lines':  [('line', 208, 226, 304, 226), ('line', 208, 286, 270, 286)],
    'play':   [('tri', [(228, 212), (228, 300), (304, 256)])],
    'person': [('dotc', 256, 216, 28), ('dome', 208, 322, 304, 322, 48)],
    'cores':  [('dotc', 224, 224, 21), ('dotc', 288, 224, 21), ('dotc', 224, 288, 21), ('dotc', 288, 288, 21)],
}

def fmt(v):
    return ('%.2f' % v).rstrip('0').rstrip('.')

def glyph_svg(key, cx, cy, k, cs, ink):
    """glyph drawn about (cx,cy) at scale k (512 grid to target); cs = stroke width in target units."""
    if not key:
        return ''
    def X(x): return cx + (x - 256) * k
    def Y(y): return cy + (y - 256) * k
    out = ''
    for g in GLYPH[key]:
        if g[0] == 'line':
            out += '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (fmt(X(g[1])), fmt(Y(g[2])), fmt(X(g[3])), fmt(Y(g[4])), ink, fmt(cs))
        elif g[0] == 'poly':
            out += '<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (' '.join('%s,%s' % (fmt(X(x)), fmt(Y(y))) for x, y in g[1]), ink, fmt(cs))
        elif g[0] == 'tri':
            out += '<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (' '.join('%s,%s' % (fmt(X(x)), fmt(Y(y))) for x, y in g[1]), ink, ink, fmt(cs * 0.76))
        elif g[0] == 'dotc':
            out += '<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (fmt(X(g[1])), fmt(Y(g[2])), fmt(g[3] * k * (1.0 if k > .5 else 1.12)), ink)
        elif g[0] == 'dome':
            out += '<path d="M%s %s A%s %s 0 0 1 %s %s Z" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (fmt(X(g[1])), fmt(Y(g[2])), fmt(g[5] * k), fmt(g[5] * k), fmt(X(g[3])), fmt(Y(g[4])), ink, ink, fmt(cs * 0.5))
    return out

def dot_xy(cx, cy, r, ang):
    return cx + r * math.sin(math.radians(ang)), cy - r * math.cos(math.radians(ang))

def fit_dot(n, r, dr, ang):
    """Small-size dot inside the canvas: the ring stays; a dot that crosses the edge (Planner's 12 o'clock dot) gives half the
    overflow to a smaller radius and half to a step toward the centre, ending 0.25 px or more clear. Returns (distance, radius)."""
    dx, dy = dot_xy(n / 2.0, n / 2.0, r, ang)
    over = dr + 0.25 - min(dx, dy, n - dx, n - dy)
    if over <= 0:
        return r, dr
    half = math.ceil(over / 2 * 20) / 20.0
    return r - half, dr - half

def body(pk, cx, cy, r, sw, dot_r, cs, ink, dot, k=None, with_dot=True, dot_dist=None):
    t, d, f, ang, al, ad, gk = PRODUCTS[pk]
    k = k if k is not None else r / 124.5
    s = '<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (fmt(cx), fmt(cy), fmt(r), ink, fmt(sw))
    s += glyph_svg(gk, cx, cy, k, cs, ink)
    if ang is not None and with_dot:
        x, y = dot_xy(cx, cy, dot_dist if dot_dist is not None else r, ang)
        s += '<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (fmt(x), fmt(y), fmt(dot_r), dot)
    return s

def big(pk, ink, dot):
    return body(pk, 256, 256, 124.5, 29, 31, 29, ink, dot)

# hand sizes: ring r, ring stroke, dot r, glyph stroke
SMALL = {16: (6, 2, 2.4, 1.4), 20: (8, 2, 2.8, 1.7), 24: (9.75, 2.5, 3.3, 2.0)}

def svg(w, h, vb, inner, title):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%s" height="%s" viewBox="%s" role="img"><title>%s</title>%s</svg>\n' % (fmt(w), fmt(h), vb, title, inner)


def render_svg(source, destination, width, height=None):
    """Use librsvg when available, Playwright Chrome via PLAYWRIGHT_MODULE, or resvg-py."""
    if shutil.which('rsvg-convert'):
        args = ['rsvg-convert', '-w', str(width)]
        if height is not None:
            args += ['-h', str(height)]
        subprocess.run(args + [source, '-o', destination], check=True)
    elif os.environ.get('PLAYWRIGHT_MODULE') and shutil.which('node'):
        h = height if height is not None else width
        js = (
            "const fs=require('fs'),pw=require(process.env.PLAYWRIGHT_MODULE);"
            "(async()=>{"
            "const b=await pw.chromium.launch({channel:'chrome',headless:true});"
            "const p=await b.newPage({viewport:{width:%d,height:%d},deviceScaleFactor:1});"
            "const s=fs.readFileSync(process.argv[1],'utf8');"
            "await p.setContent('<!doctype html><html><head><style>html,body{margin:0;padding:0;background:transparent;overflow:hidden}svg{display:block;width:100vw;height:100vh}</style></head><body>'+s+'</body></html>');"
            "await p.screenshot({path:process.argv[2],omitBackground:true});"
            "await b.close();"
            "})().catch(e=>{console.error(e);process.exit(1);});"
        ) % (width, h)
        subprocess.run(['node', '-e', js, source, destination], check=True)
    else:
        import resvg_py
        with open(destination, 'wb') as output:
            output.write(resvg_py.svg_to_bytes(svg_path=source, width=width, height=height))


def _decode_png_rgba(path):
    """Decode an 8-bit RGBA PNG into (width, height, raw_png_bytes, top_down_rgba_rows)."""
    import struct, zlib
    data = open(path, 'rb').read()
    pos, idat = 8, []
    w = h = bd = ct = 0
    while pos < len(data):
        length, ctype = struct.unpack('>I4s', data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b'IHDR':
            w, h, bd, ct = struct.unpack('>IIBB', chunk[:10])
        elif ctype == b'IDAT':
            idat.append(chunk)
        elif ctype == b'IEND':
            break
    if bd != 8 or ct != 6:
        return w, h, data, None
    raw = zlib.decompress(b''.join(idat))
    stride = w * 4
    rows = []
    prev = bytes(stride)
    idx = 0
    for _ in range(h):
        flt = raw[idx]
        idx += 1
        row = bytearray(raw[idx:idx + stride])
        idx += stride
        if flt == 1:
            for i in range(4, stride):
                row[i] = (row[i] + row[i - 4]) & 0xff
        elif flt == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xff
        elif flt == 3:
            for i in range(stride):
                a = row[i - 4] if i >= 4 else 0
                row[i] = (row[i] + ((a + prev[i]) >> 1)) & 0xff
        elif flt == 4:
            for i in range(stride):
                a = row[i - 4] if i >= 4 else 0
                b = prev[i]
                c = prev[i - 4] if i >= 4 else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                row[i] = (row[i] + pr) & 0xff
        rows.append(bytes(row))
        prev = rows[-1]
    return w, h, data, rows


def _write_ico_pure(destination, frames):
    """Write a standard Windows .ico (32-bpp DIB for <256, PNG for >=256) using Python stdlib."""
    import struct
    payloads = []
    for path in frames:
        w, h, raw_png, rows = _decode_png_rgba(path)
        if w >= 256 or h >= 256 or rows is None:
            payloads.append((w, h, raw_png))
        else:
            and_stride = ((w + 31) // 32) * 4
            xor = bytearray()
            and_mask = bytearray()
            for y in range(h - 1, -1, -1):
                r = rows[y]
                row_and = bytearray(and_stride)
                for x in range(w):
                    off = x * 4
                    red, green, blue, alpha = r[off], r[off + 1], r[off + 2], r[off + 3]
                    xor.extend((blue, green, red, alpha))
                    if alpha == 0:
                        row_and[x >> 3] |= 0x80 >> (x & 7)
                and_mask.extend(row_and)
            bih = struct.pack('<IIIHHIIIIII', 40, w, h * 2, 1, 32, 0, len(xor) + len(and_mask), 0, 0, 0, 0)
            payloads.append((w, h, bih + bytes(xor) + bytes(and_mask)))
    header = struct.pack('<HHH', 0, 1, len(payloads))
    offset = 6 + 16 * len(payloads)
    entries = []
    for w, h, blob in payloads:
        entries.append(struct.pack('<BBBBHHII', 0 if w >= 256 else w, 0 if h >= 256 else h, 0, 0, 1, 32, len(blob), offset))
        offset += len(blob)
    with open(destination, 'wb') as out:
        out.write(header + b''.join(entries) + b''.join(blob for _, _, blob in payloads))


def icon_container(destination, frames, format_name):
    """Pillow writes the same icon containers on Windows, macOS and Linux, with stdlib ICO fallback."""
    try:
        from contextlib import ExitStack
        from PIL import Image
    except ImportError:
        if format_name == 'ICO':
            _write_ico_pure(destination, frames)
            return
        raise
    with ExitStack() as stack:
        images = [stack.enter_context(Image.open(path)) for path in frames]
        largest = max(images, key=lambda image: image.width)
        options = {'append_images': images}
        if format_name == 'ICO':
            options['sizes'] = [image.size for image in images]
        largest.save(destination, format=format_name, **options)


def build(pk):
    title, d, fp, ang, al, ad, gk = PRODUCTS[pk]
    OUT = os.path.join('assets', d)
    os.makedirs(OUT, exist_ok=True)
    def W(name, text): open(os.path.join(OUT, name), 'w').write(text)
    def P(name):
        return os.path.join(OUT, name)
    def render(svgname, pngpath, px):
        render_svg(P(svgname), pngpath, px, px)
    LIGHT_DOT = al or INK
    DARK_DOT = ad or INK_D
    has_dot = ang is not None
    uid = 'knock-' + pk

    def mono(vb, cx, cy, r, sw, dot_r, cs, ink, halo, w, h, k=None):
        """one colour; the ring is cut around the dot so the dot still reads as separate"""
        s = body(pk, cx, cy, r, sw, dot_r, cs, ink, ink, k=k, with_dot=False)
        if not has_dot:
            return svg(w, h, vb, s, title)
        dx, dy = dot_xy(cx, cy, r, ang)
        m = ('<defs><mask id="%s" maskUnits="userSpaceOnUse" x="%s" y="%s" width="%s" height="%s"><rect x="%s" y="%s" width="%s" height="%s" fill="#fff"/>'
             '<circle cx="%s" cy="%s" r="%s" fill="#000"/></mask></defs>') % (uid, fmt(cx - 300), fmt(cy - 300), 600, 600, fmt(cx - 300), fmt(cy - 300), 600, 600, fmt(dx), fmt(dy), fmt(dot_r + halo))
        # ring and glyph masked, dot drawn on top
        ring_glyph = body(pk, cx, cy, r, sw, dot_r, cs, ink, ink, k=k, with_dot=False)
        return svg(w, h, vb, m + '<g mask="url(#%s)">%s</g><circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (uid, ring_glyph, fmt(dx), fmt(dy), fmt(dot_r), ink), title)

    # 1 symbol alone
    W('symbol.svg', svg(512, 512, '0 0 512 512', big(pk, INK, LIGHT_DOT), title))
    W('symbol-dark.svg', svg(512, 512, '0 0 512 512', big(pk, INK_D, DARK_DOT), title))
    W('symbol-mono.svg', mono('0 0 512 512', 256, 256, 124.5, 29, 31, 29, 'currentColor', 14, 512, 512))
    render('symbol.svg', P('symbol-512.png'), 512)

    # 3 small sizes: ring and glyph take the text colour, the dot takes --logo-accent
    for n in (16, 20, 24):
        r, sw, dr, cs = SMALL[n]
        # The top dot must fit in the small SVG canvas, not be clipped above it.
        dd = None
        if pk == 'notes':
            r = min(r, n / 2.0 - dr)
        elif ang is not None:
            dd, dr = fit_dot(n, r, dr, ang)
        accent = 'var(--logo-accent,%s)' % LIGHT_DOT if al else 'currentColor'
        W('symbol-%d.svg' % n, svg(n, n, '0 0 %d %d' % (n, n), body(pk, n / 2.0, n / 2.0, r, sw, dr, cs, 'currentColor', accent, dot_dist=dd), title))

    # tray / menu bar template
    W('tray-template.svg', mono('-1 -1 18 18', 8, 8, 6, 2, 2.4, 1.4, '#000', 0.9, 18, 18))
    for sc, px in ((1, 18), (2, 36)):
        render('tray-template.svg', P('tray-template%s.png' % ('' if sc == 1 else '@2x')), px)
    W('tray-template-white.svg', mono('-1 -1 18 18', 8, 8, 6, 2, 2.4, 1.4, '#fff', 0.9, 18, 18))
    for sc, px in ((1, 18), (2, 36)):
        render('tray-template-white.svg', P('tray-template-white%s.png' % ('' if sc == 1 else '@2x')), px)

    # 2 macOS app icon: 1024 canvas, 824 body, radius 184 (Apple template), no shadow
    K = 824 / 512.0
    def app(bg, ink, dot):
        return ('<rect x="100" y="100" width="824" height="824" rx="184" fill="%s"/>' % bg
                + '<g transform="translate(100 100) scale(%.6f)">%s</g>' % (K, big(pk, ink, dot)))
    W('app-icon-1024-light.svg', svg(1024, 1024, '0 0 1024 1024', app(PAPER, INK, LIGHT_DOT), title + ' app icon, light'))
    W('app-icon-1024-dark.svg', svg(1024, 1024, '0 0 1024 1024', app(NIGHT, INK_D, DARK_DOT), title + ' app icon, dark'))
    render('app-icon-1024-light.svg', P('app-icon-1024-light.png'), 1024)
    render('app-icon-1024-dark.svg', P('app-icon-1024-dark.png'), 1024)

    # full-bleed tiles
    def tile_big(bg, ink, dot, rx):
        return svg(512, 512, '0 0 512 512', '<rect width="512" height="512" rx="%s" fill="%s"/>%s' % (fmt(rx), bg, big(pk, ink, dot)), title)
    W('tile-512-light.svg', tile_big(PAPER, INK, LIGHT_DOT, 112))
    W('tile-512-dark.svg', tile_big(NIGHT, INK_D, DARK_DOT, 112))
    W('tile-512-square-light.svg', tile_big(PAPER, INK, LIGHT_DOT, 0))
    render('tile-512-light.svg', P('tile-512-light.png'), 512)
    render('tile-512-dark.svg', P('tile-512-dark.png'), 512)
    def tile_small(px, bg, ink, dot):
        r, sw, dr, cs = {16: (5.2, 1.6, 1.9, 1.2), 32: (10.6, 3.2, 3.8, 2.4)}[px]
        c = px / 2.0
        return svg(px, px, '0 0 %d %d' % (px, px), '<rect width="%d" height="%d" rx="%s" fill="%s"/>' % (px, px, fmt(px * 0.22), bg) + body(pk, c, c, r, sw, dr, cs, ink, dot), title)
    W('tile-16-light.svg', tile_small(16, PAPER, INK, LIGHT_DOT))
    W('tile-32-light.svg', tile_small(32, PAPER, INK, LIGHT_DOT))
    W('tile-16-dark.svg', tile_small(16, NIGHT, INK_D, DARK_DOT))
    W('tile-32-dark.svg', tile_small(32, NIGHT, INK_D, DARK_DOT))

    tmp = tempfile.mkdtemp()
    def tmpng(svgname, px, tag):
        f = os.path.join(tmp, '%s-%d.png' % (tag, px)); render(svgname, f, px); return f
    # macOS .icns
    iconset = os.path.join(tmp, fp + '.iconset'); os.makedirs(iconset)
    def src_for(px):
        return 'tile-16-light.svg' if px == 16 else ('tile-32-light.svg' if px == 32 else 'app-icon-1024-light.svg')
    for name, px in (('icon_16x16', 16), ('icon_16x16@2x', 32), ('icon_32x32', 32), ('icon_32x32@2x', 64), ('icon_128x128', 128),
                     ('icon_128x128@2x', 256), ('icon_256x256', 256), ('icon_256x256@2x', 512), ('icon_512x512', 512), ('icon_512x512@2x', 1024)):
        render(src_for(px), os.path.join(iconset, name + '.png'), px)
    if shutil.which('iconutil'):
        subprocess.run(['iconutil', '-c', 'icns', iconset, '-o', P(fp + '.icns')], check=True)
    else:
        icon_container(P(fp + '.icns'), [os.path.join(iconset, name) for name in sorted(os.listdir(iconset))], 'ICNS')
    # Windows .ico
    frames = []
    for px in (16, 24, 32, 48, 64, 128, 256):
        src = 'tile-16-light.svg' if px == 16 else ('tile-32-light.svg' if px in (24, 32) else 'tile-512-light.svg')
        frames.append(tmpng(src, px, 'win'))
    if shutil.which('magick'):
        subprocess.run(['magick'] + frames + [P(fp + '.ico')], check=True)
    else:
        icon_container(P(fp + '.ico'), frames, 'ICO')
    # favicon set
    if has_dot:
        dx, dy = dot_xy(16, 16, 10.6, ang)
        dotel = '<circle class="d" cx="%s" cy="%s" r="3.8"/>' % (fmt(dx), fmt(dy))
    else:
        dotel = ''
    glyph_fav = glyph_svg(gk, 16, 16, 10.6 / 124.5, 2.4, '#000').replace('stroke="#000"', 'class="k"').replace('fill="#000"', 'class="f"')
    if gk == 'cores':
        glyph_fav = glyph_fav.replace('class="f"', 'class="f" stroke-width="0"')
    glyph_fav = glyph_fav.replace('<polygon ', '<polygon class="f" ').replace('class="f" points', 'points')
    fav = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" role="img"><title>%s</title>'
           '<style>.t{fill:%s}.k{stroke:%s;fill:none}.f{fill:%s;stroke:%s}.d{fill:%s}'
           '@media (prefers-color-scheme:dark){.t{fill:%s}.k{stroke:%s}.f{fill:%s;stroke:%s}.d{fill:%s}}</style>'
           '<rect class="t" width="32" height="32" rx="7"/><circle class="k" cx="16" cy="16" r="10.6" stroke-width="3.2"/>%s%s</svg>\n') % (
        title, PAPER, INK, INK, INK, LIGHT_DOT, NIGHT, INK_D, INK_D, INK_D, DARK_DOT, glyph_fav, dotel)
    W('favicon.svg', fav)
    render('tile-32-light.svg', P('favicon-32.png'), 32)
    render('tile-16-light.svg', P('favicon-16.png'), 16)
    render('tile-512-square-light.svg', P('apple-touch-icon-180.png'), 180)
    fav_frames = [tmpng('tile-16-light.svg', 16, 'fav'), tmpng('tile-32-light.svg', 32, 'fav'), tmpng('tile-512-light.svg', 48, 'fav')]
    if shutil.which('magick'):
        subprocess.run(['magick'] + fav_frames + [P('favicon.ico')], check=True)
    else:
        icon_container(P('favicon.ico'), fav_frames, 'ICO')
    if pk == 'compute':
        tauri = P('tauri')
        os.makedirs(tauri, exist_ok=True)
        render('tile-32-light.svg', os.path.join(tauri, '32x32.png'), 32)
        render('app-icon-1024-light.svg', os.path.join(tauri, '128x128.png'), 128)
        render('app-icon-1024-light.svg', os.path.join(tauri, '128x128@2x.png'), 256)
        render('app-icon-1024-light.svg', os.path.join(tauri, 'icon.png'), 512)
        shutil.copyfile(P(fp + '.icns'), os.path.join(tauri, 'icon.icns'))
        shutil.copyfile(P(fp + '.ico'), os.path.join(tauri, 'icon.ico'))
        render('tray-template.svg', os.path.join(tauri, 'tray.png'), 32)
    shutil.rmtree(tmp)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--product', action='append', choices=BUILD, help='Build only this product (repeatable).')
    parser.add_argument('--no-sheet', action='store_true', help='Skip rebuilding assets/family-sheet.*.')
    args = parser.parse_args()
    for pk in args.product or BUILD:
        build(pk)
    if not args.no_sheet:
        sheet()

# family sheet: all six marks, light and dark, big and small
def sheet():
    cell, pad = 200, 40
    keys = ['planner', 'engineering', 'notes', 'studio', 'account', 'orbyn']
    W_, H_ = pad + len(keys) * (cell + pad), pad + 2 * (cell + pad)
    s = '<rect width="%d" height="%d" fill="#e9e8e3"/>' % (W_, H_)
    for row, (bg, ink, dark) in enumerate(((PAPER, INK, False), (NIGHT, INK_D, True))):
        y0 = pad + row * (cell + pad)
        for i, pk in enumerate(keys):
            x0 = pad + i * (cell + pad)
            al, ad = PRODUCTS[pk][4], PRODUCTS[pk][5]
            dot = (ad or INK_D) if dark else (al or INK)
            s += '<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="%s"/>' % (x0, y0, cell, cell, int(cell * .22), bg)
            s += '<g transform="translate(%d %d) scale(%.5f)">%s</g>' % (x0, y0, cell / 512.0, body(pk, 256, 256, 124.5, 29, 31, 29, ink, dot))
    open('assets/family-sheet.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img"><title>Orbyn product marks</title>%s</svg>\n' % (W_, H_, W_, H_, s))
    render_svg('assets/family-sheet.svg', 'assets/family-sheet.png', W_)
if __name__ == '__main__':
    main()
