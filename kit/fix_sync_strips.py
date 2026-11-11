"""Every app uses the Engineer icon-only side-panel tab strip (fixed 32 px slots, name on the line under it).
Studio and Motion convert their labelled strips; Notes and Planner side panels are single-purpose panels with a title and Close, not tab strips (stated in Components)."""
import re

ICO_CSS = """/* icon-only side-panel tabs in fixed 32 px slots (shared piece, Components: panel-tab-strip) */
.ptabs.btabs.ico{align-items:center;gap:2px;padding:4px 8px;height:auto;background:var(--bg);border-bottom:1px solid var(--line)}
.btabs.ico .ptab,.btabs.ico .ptab:not(.on),.btabs.ico .ptab.on{flex:0 0 32px;width:32px;min-width:32px;height:32px;margin:0;padding:0;gap:0;justify-content:center;border-radius:8px;background:transparent;box-shadow:none;color:var(--t3);position:relative;z-index:0;display:inline-flex;align-items:center}
.btabs.ico .ptab::before,.btabs.ico .ptab:not(.on)+.ptab:not(.on)::before{display:none}
.btabs.ico .ptab .ptl,.btabs.ico .ptab .ptx{display:none}
.btabs.ico .ptab.on{background:var(--sel);color:var(--t1)}
.btabs.ico .ptab.on::after{content:"";position:absolute;left:7px;right:7px;bottom:-4px;height:2px;border-radius:2px;background:var(--t1)}
.btabs.ico .padd,.btabs.ico .tmore{width:32px;height:32px;margin:0;border-radius:8px;display:inline-grid;place-items:center;color:var(--t3);flex:none}
.btabs.ico .tmore.on{background:var(--sel);color:var(--t1)}
.btabs.ico .end{align-self:center;margin:0 0 0 auto;display:flex;gap:2px}
.phd2{display:flex;align-items:center;height:36px;padding:0 8px 0 14px;border-bottom:1px solid var(--line);font-size:12.5px;color:var(--t1);flex:none;background:var(--main)}
.phd2 b{font-weight:600}
.phd2 .pha{margin-left:auto;display:flex;gap:2px}
.icb{display:inline-grid;place-items:center;width:28px;height:28px;border-radius:8px;color:var(--t3);flex:none}
.icb.on{background:var(--sel);color:var(--t1)}
/* end shared strip */
"""
MARK = 'icon-only side-panel tabs in fixed 32 px slots (shared piece'

def add_css(s):
    if '/* end shared strip */' in s:
        return s
    if MARK in s:
        a = s.index('/* icon-only side-panel tabs in fixed 32 px slots (shared piece')
        b = s.index('.icb{display:inline-grid', a)
        b = s.index('\n', b) + 1
        return s[:a] + ICO_CSS + s[b:]
    return s.replace('</style>', ICO_CSS + '</style>', 1)

TAB = re.compile(r'<span class="(ptab[^"]*)"[^>]*>(<svg[^>]*><use href="#([^"]+)"/></svg>)<span class="ptl">([^<]*)</span><span class="ptx"[^>]*>.*?</span></span>', re.S)
STRIP = re.compile(r'<div class="ptabs btabs">(.*?)</div>', re.S)

def convert(strip_html, header=True, tabclass_extra=''):
    inner = STRIP.match(strip_html).group(1)
    tabs = []
    out = ''
    for m in TAB.finditer(inner):
        cls, svg, icon, label = m.group(1), m.group(2), m.group(3), m.group(4)
        on = ' on' in (' ' + cls + ' ')
        out += '<span class="%s" role="tab" tabindex="0" aria-selected="%s" aria-label="%s" title="%s">%s</span>' % (cls, 'true' if on else 'false', label, label, svg.replace('<svg class="ic sm"', '<svg class="ic sm"'))
        if on:
            tabs.append(label)
    rest = TAB.sub('', inner)
    new = '<div class="ptabs btabs ico" role="tablist" aria-label="Panel tabs">' + out + rest + '</div>'
    if header and tabs:
        new += '<div class="phd2"><b class="hb">%s</b></div>' % tabs[0]
    return new

def conv_all(s, header=True):
    def r(m):
        if 'class="ptab' not in m.group(0):
            return m.group(0)
        return convert(m.group(0), header)
    return STRIP.sub(r, s) if False else re.sub(r'<div class="ptabs btabs">.*?</div>', lambda m: convert(m.group(0), header) if TAB.search(m.group(0)) else m.group(0), s, flags=re.S)

def rw(path, fn):
    s = open(path, encoding='utf-8').read(); o = s
    s = fn(s)
    if s != o:
        open(path, 'w', encoding='utf-8').write(s); print('changed', path)

# ---- Studio
def studio(s):
    s = add_css(s)
    return conv_all(s)
rw('artifacts/studio-designs.html', studio)

# ---- Motion: the side panel tabs section becomes the icon strip (switch, close from the tab menu, open from +, drag)
import json, html
MOTION_CSS = """/* motion for the icon strip */
.mdemo .btabs.ico .ptab{transition:background-color var(--m-fast) var(--m-io),color var(--m-fast) var(--m-io),flex-basis var(--m-base) var(--m-out),max-width var(--m-base) var(--m-out),width var(--m-base) var(--m-out),padding var(--m-base) var(--m-out),opacity var(--m-base) var(--m-out),transform var(--m-fast) var(--m-out)}
.mdemo .btabs.ico .ptab.x{flex-basis:0;width:0;max-width:0;min-width:0;opacity:0;overflow:hidden;pointer-events:none}
.mdemo .btabs.ico .ptab.drg,.mdemo .btabs.ico .ptab.nt{transition:none}
.mdemo .btabs.ico .ptab.on::after{transition:opacity var(--m-fast) var(--m-io)}
"""
MORE = '<span class="pha"><span class="icb" role="button" aria-label="Tab menu" title="Tab menu"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span></span>'
def motion(s):
    s = add_css(s)
    if 'motion for the icon strip' not in s:
        s = s.replace('</style>', MOTION_CSS + '</style>', 1)
    m = re.search(r'<section[^>]*\bid="sidetabs"[^>]*>.*?</section>', s, re.S)
    t = m.group(0)
    if 'ptabs btabs ico' in t:
        return s
    n = conv_all(t, header=True)
    n = n.replace('<b class="hb">Browser</b></div>', '<b class="hb">Browser</b>' + MORE + '</div>')
    n = n.replace('Browser-style tabs: switch, close, open from + and drag to reorder. Pull requests lives in the left sidebar.',
                  'Icon-only tabs in fixed 32 px slots: switching only moves the filled slot and the underline, and the icons never move. Close from the ⋯ menu on the line under the strip, open from +, drag to reorder. Pull requests lives in the left sidebar.')
    names = {'.t0': 'Browser', '.t1': 'Diff', '.t2': 'Files', '.t3': 'Activity', '.t4': 'Side chat'}
    def seq(mm):
        d = mm.group(1)
        arr = json.loads(html.unescape(mm.group(2)))
        out = []
        for st in arr:
            if st[1] in ('a', 'r') and 'ptx' in st[2]:
                continue
            out.append(st)
            if d in ('sidetabs-switch', 'sidetabs-close') and st[1] == 'a' and st[2] in names and st[3] == 'on':
                out.append([st[0], 'x', '.hb', names[st[2]]])
            if d == 'sidetabs-close' and st[1] == 'a' and st[2] == '.t2' and st[3] == 'x':
                out.insert(len(out) - 1, [st[0] - 500, 'a', '.pha .icb', 'on'])
                out.append([st[0], 'r', '.pha .icb', 'on'])
        if d == 'sidetabs-drag':
            out = [[x[0], x[1], x[2], x[3], {'22px': '8px', '55px': '18px', '92px': '28px', '128px': '34px', '-128px': '-34px'}.get(x[4], x[4])] if len(x) > 4 else x for x in out]
        return '<div class="mdemo" data-d="%s" data-seq="%s">' % (d, html.escape(json.dumps(out, separators=(',', ':')), quote=True).replace('&#x27;', "'"))
    n = re.sub(r'<div class="mdemo" data-d="([^"]+)" data-seq="([^"]*)">', seq, n)
    n = n.replace('property</b> tab background-color and color; content opacity cross-fade', 'property</b> tab slot background-color and color, underline opacity; content opacity cross-fade')
    n = n.replace('tab flex-basis, max-width and padding to 0, opacity out; neighbours slide in as it collapses (one small strip, layout)', 'tab slot width, flex-basis and max-width to 0, opacity out; neighbours slide in as it collapses (one small strip, layout); the line under the strip names the next tab')
    n = n.replace('tab flex-basis, max-width and padding from 0 to full, opacity in', 'tab slot width from 0 to 32 px, opacity in')
    n = n.replace('dragged tab lifts', 'dragged slot lifts').replace('one tab width', 'one 34 px slot step')
    return s.replace(t, n)
rw('artifacts/motion-designs.html', motion)

# the open demo also renames the line under the strip
def motion_open(s):
    def f(mm):
        arr = json.loads(html.unescape(mm.group(2)))
        if any(x[1] == 'x' and x[2] == '.hb' for x in arr):
            return mm.group(0)
        out = []
        for st in arr:
            out.append(st)
            if st[1] == 'a' and st[2] in ('.t3', '.t0') and st[3] == 'on':
                out.append([st[0], 'x', '.hb', {'.t3': 'Activity', '.t0': 'Browser'}[st[2]]])
        return '<div class="mdemo" data-d="sidetabs-open" data-seq="%s">' % html.escape(json.dumps(out, separators=(',', ':')), quote=True).replace('&#x27;', "'")
    return re.sub(r'<div class="mdemo" data-d="(sidetabs-open)" data-seq="([^"]*)">', f, s)
rw('artifacts/motion-designs.html', motion_open)

def motion_more(s):
    return re.sub(r'<div class="phd2"><b class="hb">([^<]*)</b></div>', lambda m: '<div class="phd2"><b class="hb">%s</b>%s</div>' % (m.group(1), MORE), s)
rw('artifacts/motion-designs.html', motion_more)
