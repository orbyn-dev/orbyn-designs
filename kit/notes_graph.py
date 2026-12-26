"""Notes Designs: the Graph page and the small graph in the links panel (Planned).

Adds eleven frames after library-link-edges, their contents links, one icon and one style block:
graph, graph-highlight, graph-tags, graph-find, graph-list, graph-large, graph-states,
graph-narrow, graph-phone, graph-local and graph-motion.

Dot positions come from kit/notes_graph_layout.json (see kit/notes_graph_layout.mjs). The app draws
the graph on a canvas; these frames draw the same picture as SVG so it can be inspected.

Idempotent: a second run replaces the frames. Run from the repo root:  python kit/notes_graph.py
"""
import json
import math
import re
from html import escape

P = 'artifacts/notes-designs.html'
D = json.load(open('kit/notes_graph_layout.json', encoding='utf-8'))
SMALL, BIG = D['small'], D['big']
NOTES, LINKS = SMALL['notes'], SMALL['links']
IDX = {n['title']: i for i, n in enumerate(NOTES)}
NEAR = {i: set() for i in range(len(NOTES))}
for _a, _b in LINKS:
    NEAR[_a].add(_b)
    NEAR[_b].add(_a)
LINKED = {i for i in NEAR if NEAR[i]}
TAG_VAR = {'trip': '--c1', 'study': '--c2', 'home': '--c3', 'launch': '--c4'}
TOTAL = f'{len(NOTES)} notes · {len(LINKS)} links'

ICON = '<symbol id="i-graph" viewBox="0 0 24 24"><circle cx="6" cy="7" r="2.5"/><circle cx="18" cy="9.5" r="2.5"/><circle cx="9.5" cy="18" r="2.5"/><path d="M8.5 7.5l7 1.5M6.8 9.4l1.9 6.2M16.2 11.3l-4.9 5"/></symbol>'

CSS = """
/* notes-graph: Graph page and small graph (Planned) */
.app{--g-dot:#707070;--g-line:rgba(0,0,0,.2)}
.app[data-th="dark"]{--g-dot:#949494;--g-line:rgba(255,255,255,.22)}
.app[data-th="dim"]{--g-dot:#9e9e9e;--g-line:rgba(255,255,255,.24)}
.gstack{display:flex;flex-direction:column;gap:24px}
.gcv{position:relative;flex:1;min-height:0;overflow:hidden}
.gcv>svg{display:block;position:absolute;inset:0;width:100%;height:100%}
.gcv.focusring{outline-offset:-3px;border-radius:12px}
.g-l{stroke:var(--g-line);stroke-width:1;fill:none}
.g-l.hi{stroke:var(--t2);stroke-width:1.5}
.g-d{fill:var(--g-dot);stroke:var(--main);stroke-width:1.5}
.g-d.un{fill:var(--main);stroke:var(--g-dot);stroke-width:1.4}
.g-d.hi{fill:var(--t1)}
.g-d.tg{stroke:var(--t3);stroke-width:1}
.g-ring{fill:none;stroke:var(--t1);stroke-width:2}
.g-dim{opacity:.25}
.g-t{font-family:var(--sans);font-size:11.5px;fill:var(--t2);paint-order:stroke;stroke:var(--main);stroke-width:4px;stroke-linejoin:round}
.g-t.hi{fill:var(--t1);font-weight:500}
.g-bl{stroke:var(--g-line);fill:none;stroke-width:var(--gw,.6)}
.g-bd{stroke:var(--g-dot);fill:none;stroke-linecap:round}
.phone .g-t{stroke:var(--bg)}.phone .g-d{stroke:var(--bg)}.phone .g-d.un{fill:var(--bg);stroke:var(--g-dot)}
.phone .lsheet .g-t,.phone .lsheet .g-d{stroke:var(--main)}
.gtools{display:flex;align-items:center;gap:6px;padding:4px 28px 10px;flex:none}
.gtools .status{margin-left:auto}
.gfind{width:210px;height:30px;border-radius:9px;gap:8px;font-size:12.5px}
.gfind .n{margin-left:auto;font-size:11.5px;color:var(--t3)}
.gfind.focus{border-color:var(--t2);box-shadow:0 0 0 3px var(--sel);color:var(--t1)}
.gzoom{position:absolute;right:16px;bottom:16px;display:flex;flex-direction:column;background:var(--main);border-radius:10px;box-shadow:0 0 0 1px var(--line2);padding:2px}
.gzoom .icb{color:var(--t2)}
.phone .gzoom .icb{width:44px;height:44px}
.gkey{position:absolute;left:16px;bottom:16px;display:flex;align-items:center;gap:14px;background:var(--main);border-radius:10px;box-shadow:0 0 0 1px var(--line2);padding:7px 12px;font-size:12px;color:var(--t2)}
.gkey kbd{font-family:var(--mono);font-size:10.5px;color:var(--t1);margin-right:5px}
.gtip{position:absolute;background:var(--main);border-radius:10px;padding:8px 12px;box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--line2);font-size:12px;color:var(--t3);display:flex;flex-direction:column;gap:1px;max-width:260px}
.app[data-th="dark"] .gtip,.app[data-th="dim"] .gtip{box-shadow:0 10px 30px rgba(0,0,0,.6),0 0 0 1px var(--line2)}
.gtip b{font-weight:500;color:var(--t1);font-size:13px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.gbn{display:flex;align-items:center;gap:12px;margin:0 28px 8px;padding:7px 8px 7px 14px;border-radius:12px;background:var(--raise);color:var(--t2);font-size:12.5px;flex:none}
.gbn .ghost{margin-left:auto}
.glist{padding:0 28px;overflow:hidden;flex:1;min-height:0}
.glist .tr{grid-template-columns:minmax(0,1fr) 110px 110px 90px}
.glist .tr b{font-weight:500;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.glist .tr.on{background:var(--sel);border-radius:8px}
.glist .gnum{text-align:right;font-variant-numeric:tabular-nums;color:var(--t3)}
.gst{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;width:1160px}
.app.gsc{width:auto;height:330px;grid-template-rows:minmax(0,1fr)}
.app.gsc .sheet{border:0;border-radius:0}
.gmsg{margin:auto;display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;text-wrap:balance;max-width:360px;padding:0 20px 24px}
.gmsg b{font-weight:500;font-size:16px;color:var(--t1)}
.gmsg p{margin:0;color:var(--t3)}
.gmsg .r{display:flex;gap:6px;margin-top:4px}
.gmini{position:relative;height:196px;border-radius:12px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line);overflow:hidden;flex:none;margin:0 4px}
.gmini svg{display:block;width:100%;height:100%}
.gmf{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:6px 4px 4px 8px;color:var(--t3);font-size:12px;flex:none}
.app.gpn{width:360px;height:560px;grid-template-rows:minmax(0,1fr)}
.app.gpn .panel{width:auto;border-left:0}
.gpns{display:flex;gap:24px;flex-wrap:wrap}
.gpns h3{font-size:13px;font-weight:500;margin:0 0 8px;color:var(--ink2)}
.phone .gseg{align-self:flex-start;margin:0 20px 8px}
.phone .segx.gseg span{height:40px;padding:0 18px;font-size:13px}
.phone .gli{display:flex;align-items:center;gap:12px;min-height:52px;padding:4px 8px;border-top:1px solid var(--line)}
.phone .gli b{flex:1;min-width:0;font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.phone .gli small{color:var(--t3);font-size:12px;white-space:nowrap}
/* /notes-graph */
"""


def ic(name, sm=True):
    return f'<svg class="ic{" sm" if sm else ""}" aria-hidden="true"><use href="#i-{name}"/></svg>'


def icb(name, label, extra=''):
    return f'<span class="icb{extra}" role="button" aria-label="{label}">{ic(name)}</span>'


# ---------- drawing ----------
def radius(incoming):
    return min(16, 4 + 2.2 * math.sqrt(incoming))


def fit(points, w, h, pad):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    l, t, r, b = pad
    k = min((w - l - r) / (max(xs) - min(xs)), (h - t - b) / (max(ys) - min(ys)))
    ox = l + (w - l - r) / 2 - k * (max(xs) + min(xs)) / 2
    oy = t + (h - t - b) / 2 - k * (max(ys) + min(ys)) / 2
    return lambda p: (p[0] * k + ox, p[1] * k + oy)


def hits(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


LABEL_BOXES = []  # where the last drawing put its names, so the hover card can keep clear


def place(order, spots, w, h, blocked, must=()):
    """Labels, most important first. A label that would touch another one is left out, as in the app."""
    taken, out = list(blocked), {}
    dots = {i: (x - r, y - r, x + r, y + r) for i, (x, y, r, _) in spots.items()}
    for i in order:
        x, y, r, title = spots[i]
        text = title if len(title) <= 30 else title[:29] + '…'
        tw = len(text) * 5.9 + 6
        options = [(x, y + r + 14, 'middle'), (x + r + 6, y + 4, 'start'), (x - r - 6, y + 4, 'end'), (x, y - r - 7, 'middle')]
        for tx, ty, anchor in options:
            left = {'middle': tx - tw / 2, 'start': tx, 'end': tx - tw}[anchor]
            box = (left, ty - 11, left + tw, ty + 4)
            if box[0] < 4 or box[2] > w - 4 or box[1] < 2 or box[3] > h - 4:
                continue
            if any(hits(box, t) for t in taken) or any(hits(box, d) for j, d in dots.items() if j != i):
                continue
            taken.append(box)
            out[i] = (tx, ty, anchor, text)
            break
        else:
            if i not in must:
                continue
            # An important name may sit over small dots or lines, never over another name.
            best = None
            for tx, ty, anchor in options + [(x + r + 6, y - r, 'start'), (x - r - 6, y - r, 'end'), (x + r + 6, y + r + 8, 'start'), (x - r - 6, y + r + 8, 'end'), (x, y + r + 26, 'middle'), (x, y - r - 19, 'middle')]:
                left = {'middle': tx - tw / 2, 'start': tx, 'end': tx - tw}[anchor]
                box = (left, ty - 11, left + tw, ty + 4)
                if box[0] < 4 or box[2] > w - 4 or box[1] < 2 or box[3] > h - 4 or any(hits(box, t) for t in taken):
                    continue
                cost = sum(d[2] - d[0] for j, d in dots.items() if j != i and hits(box, d))
                if best is None or cost < best[0]:
                    best = (cost, box, (tx, ty, anchor, text))
            if best is None:
                raise SystemExit(f'no room for the label {title!r}')
            taken.append(best[1])
            out[i] = best[2]
    LABEL_BOXES[:] = taken[len(blocked):]
    return out


def graph(w, h, pad=(60, 24, 60, 40), show=None, focus=None, match=None, tags=False, labels=14, blocked=(), scale=1):
    """The sample library. Returns (svg, positions)."""
    show = set(range(len(NOTES))) if show is None else show
    at = fit([(n['x'], n['y']) for n in NOTES], w, h, pad)  # hiding notes never moves the others
    spots = {i: (*at((NOTES[i]['x'], NOTES[i]['y'])), (radius(NOTES[i]['in']) if NEAR[i] else 3.6) * scale, NOTES[i]['title']) for i in show}
    lit = None
    if focus is not None:
        lit = {focus} | NEAR[focus]
    if match is not None:
        lit = set(match)
    out = [f'<svg viewBox="0 0 {w} {h}" aria-hidden="true">']

    def lines(pairs, cls):
        d = ''.join(f'M{spots[a][0]:.1f} {spots[a][1]:.1f}L{spots[b][0]:.1f} {spots[b][1]:.1f}' for a, b in pairs)
        return f'<path class="{cls}" d="{d}"/>' if d else ''

    def dot(i):
        x, y, r, _ = spots[i]
        cls, style = 'g-d', ''
        if not NEAR[i]:
            cls += ' un'
        if tags and NOTES[i]['tag']:
            cls += ' tg'
            style = f' style="fill:var({TAG_VAR[NOTES[i]["tag"]]})"'
        elif lit is not None and i in lit:
            cls += ' hi'
        return f'<circle class="{cls}"{style} cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}"/>'

    pairs = [(a, b) for a, b in LINKS if a in show and b in show]
    by_size = sorted(show, key=lambda i: (-NOTES[i]['in'], -len(NEAR[i]), i))
    if lit is None:
        out += [lines(pairs, 'g-l'), *map(dot, sorted(show))]
        names = place(by_size[:labels], spots, w, h, blocked, by_size[:3])
    else:
        hot = [p for p in pairs if focus in p] if focus is not None else []
        out += ['<g class="g-dim">', lines([p for p in pairs if p not in hot], 'g-l'), *map(dot, sorted(show - lit)), '</g>']
        out += [lines(hot, 'g-l hi'), *map(dot, sorted(lit))]
        order = [i for i in by_size if i in lit]
        if focus is not None:
            order = [focus] + [i for i in order if i != focus]
        names = place(order, spots, w, h, blocked, order)
    for i, (tx, ty, anchor, text) in names.items():
        hi = ' hi' if lit is not None else ''
        out.append(f'<text class="g-t{hi}" x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}">{escape(text)}</text>')
    return ''.join(out) + '</svg>', spots


def big_symbol(key):
    """1,412 linked notes as a few paths, so the page stays small."""
    pts = BIG[key]
    d = ''.join(f'M{pts[a][0]:.0f} {pts[a][1]:.0f}L{pts[b][0]:.0f} {pts[b][1]:.0f}' for a, b in BIG['links'])
    sizes = {}
    for p, n in zip(pts, BIG['in']):
        sizes.setdefault(min(32, round(2 * (2.6 + 1.25 * math.sqrt(n)))), []).append(p)
    dots = ''.join(
        f'<path class="g-bd" stroke-width="{s}" d="{"".join(f"M{x:.0f} {y:.0f}h0" for x, y in ps)}"/>' for s, ps in sorted(sizes.items()))
    return f'<symbol id="gbig-{key}" overflow="visible"><path class="g-bl" d="{d}"/>{dots}</symbol>'


def big_graph(key, w, h, labels, zoom=1, centre=None, blocked=(), pad=(20, 16, 20, 24)):
    pts = BIG[key]
    xs, ys = sorted(p[0] for p in pts), sorted(p[1] for p in pts)
    k = min((w - pad[0] - pad[2]) / (xs[-1] - xs[0]), (h - pad[1] - pad[3]) / (ys[-1] - ys[0])) * zoom
    cx, cy = pts[centre] if centre is not None else ((xs[0] + xs[-1]) / 2, (ys[0] + ys[-1]) / 2)
    ox, oy = w / 2 - cx * k, (pad[1] + h - pad[3]) / 2 - cy * k
    spots = {}
    for i, (p, n) in enumerate(zip(pts, BIG['in'])):
        x, y = p[0] * k + ox, p[1] * k + oy
        if -20 < x < w + 20 and -20 < y < h + 20:
            title = BIG['hubs'][i] if i < len(BIG['hubs']) else f'{["Notes", "Call", "Draft", "Plan", "List", "Ideas", "Review"][i % 7]}, {1 + i % 28} {["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov"][i // 28 % 11]}'
            spots[i] = (x, y, (2.6 + 1.25 * math.sqrt(n)) * k, title)
    order = sorted((i for i in spots if zoom > 1 or i < len(BIG['hubs'])), key=lambda i: (-BIG['in'][i], i))[:labels]
    names = {}
    taken = list(blocked)
    big = [(x - r, y - r, x + r, y + r) for x, y, r, _ in spots.values() if r > 5.5] if zoom > 1 else []
    for i in order:  # Names avoid each other and, when zoomed in, larger dots. Small dots may sit under a name.
        x, y, r, _ = spots[i]
        got = place([i], {i: spots[i]}, w, h, taken + [d for d in big if d != (x - r, y - r, x + r, y + r)])
        if got:
            names.update(got)
            tx, ty, anchor, text = got[i]
            tw = len(text) * 5.9 + 6
            left = {'middle': tx - tw / 2, 'start': tx, 'end': tx - tw}[anchor]
            taken.append((left, ty - 12, left + tw, ty + 5))
    text = ''.join(f'<text class="g-t hi" x="{a:.1f}" y="{b:.1f}" text-anchor="{c}">{escape(t)}</text>' for a, b, c, t in names.values())
    return (f'<svg viewBox="0 0 {w} {h}" aria-hidden="true"><g transform="translate({ox:.1f} {oy:.1f}) scale({k:.4f})" style="--gw:{0.7 / k:.2f}">'
            f'<use href="#gbig-{key}"/></g>{text}</svg>')


# ---------- page parts ----------
def side(total='48', pinned='2', due='12 due', clips='7', tags=(6, 14, 9, 5)):
    rows = [('note', 'All notes', total), ('pin', 'Pinned', pinned), ('link', 'Linked', ''), ('graph', 'Graph', ''),
            ('sun', 'Journal', ''), ('cards', 'Study', due), ('clip', 'Clips', clips)]
    nav = ''.join(
        f'<div class="nav{" on" if name == "Graph" else ""}"{" aria-current=page" if name == "Graph" else ""}>{ic(i, False)}{name}'
        + (f'<span class="n">{n}</span>' if n else '') + '</div>' for i, name, n in rows)
    tag_rows = ''.join(f'<div class="nav"><span class="sw" style="background:var({TAG_VAR[t]})"></span>{t}<span class="n">{n}</span></div>'
                   for t, n in zip(('trip', 'study', 'launch', 'home'), tags))
    return (f'<aside class="side"><div class="nav" style="margin-bottom:4px"><span class="avatar" style="background:var(--c1)">S</span><span>sam@example.com</span>'
            f'<span class="n">{icb("plus", "New note")}</span></div><div class="search">{ic("search")}Search notes<kbd>⌘K</kbd></div>{nav}'
            f'<div class="grp">Tags</div>{tag_rows}<div class="grp"></div><div class="nav">{ic("trash", False)}Trash<span class="n">3</span></div>'
            f'<div style="margin-top:auto"><div style="display:flex;flex-direction:column;gap:6px"><div style="padding:0 8px"><span class="st ok"><i class="sd"></i>Synced</span></div>'
            f'<div class="nav">{ic("gear", False)}Settings</div></div></div></aside>')


def window(main, sidebar=None):
    return ('<div class="app  uni has-side"><div class="tb"><div class="lights"><i></i><i></i><i></i></div>'
            f'<span class="tbi" aria-label="Hide sidebar">{ic("sidebar", False)}</span><span class="tbi" aria-label="Back">{ic("left", False)}</span>'
            f'<span class="tbi dim" aria-label="Forward">{ic("right", False)}</span></div><div class="body" style="grid-template-columns:224px minmax(0,1fr)">'
            f'{sidebar or side()}<main class="sheet">{main}</main></div></div>')


def seg(view='Graph', cls=''):
    return f'<span class="segx{cls}" role="group" aria-label="View">' + ''.join(
        f'<span class="{"on" if v == view else ""}" role="button" aria-pressed="{str(v == view).lower()}">{v}</span>' for v in ('Graph', 'List')) + '</span>'


def find(text='', count='', focus=False):
    if text:
        inner = f'<span style="color:var(--t1)">{text}{"<span class=caret></span>" if focus else ""}</span><span class="n">{count}</span>'
    else:
        inner = '<span>Find a note</span>'
    return f'<div class="field gfind{" focus" if focus else ""}" role="searchbox" aria-label="Find a note">{ic("search")}{inner}</div>'


def head(sub=TOTAL, view='Graph', q=None):
    return f'<div class="ph"><h3>Graph</h3><span class="sub">{sub}</span><div class="acts">{q or find()}{seg(view)}</div></div>'


def tools(hide=False, colour=False, status='', listing=False):
    def pill(name, on):
        return f'<span class="pill{" on" if on else ""}" role="button" aria-pressed="{str(on).lower()}">{name}</span>'
    return ('<div class="gtools">' + pill('Hide unlinked', hide) + ('' if listing else pill('Colour by tag', colour))
            + (f'<span class="status" role="status">{status}</span>' if status else '') + '</div>')


ZOOM = ('<div class="gzoom" role="group" aria-label="Zoom">' + icb('plus', 'Zoom in')
        + '<span class="icb" role="button" aria-label="Zoom out"><svg class="ic sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"/></svg></span>'
        + '<span class="icb" role="button" aria-label="Fit graph"><svg class="ic sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V5a1 1 0 0 1 1-1h4M15 4h4a1 1 0 0 1 1 1v4M20 15v4a1 1 0 0 1-1 1h-4M9 20H5a1 1 0 0 1-1-1v-4"/></svg></span></div>')


def canvas(svg, extra='', label=TOTAL, cls='', zoom=True):
    return f'<div class="gcv{cls}" role="application" aria-label="Note graph, {label}" tabindex="0">{svg}{ZOOM if zoom else ""}{extra}</div>'


W, H = 935, 592
Z = (W - 62, H - 116, W, H)  # room kept clear for the zoom buttons


def counts(i):
    n = NOTES[i]
    return f'Linked from {n["in"]} · Links to {n["out"]}'


def tip(i, spots, w=W, h=H):
    x, y, r, title = spots[i]
    # The first place close to the dot that covers no neighbour and no name.
    keep = LABEL_BOXES + [(spots[j][0] - spots[j][2], spots[j][1] - spots[j][2], spots[j][0] + spots[j][2], spots[j][1] + spots[j][2]) for j in NEAR[i] | {i}]
    options = [(x + dx, y + dy) for gap in range(8, 200, 8) for dx, dy in ((gap + r, -34), (gap + r, gap), (gap + r, -68 - gap), (-200 - gap - r, gap), (-200 - gap - r, -68 - gap), (-100, gap + r))]
    left, top = next(o for o in options if not any(hits((o[0] - 4, o[1] - 4, o[0] + 204, o[1] + 72), k) for k in keep))
    tag = NOTES[i]['tag']
    row = f'<span class="pv"><span class="sw" style="background:var({TAG_VAR[tag]})"></span>{tag}</span>' if tag else ''
    return (left, top, left + 200, top + 68), (
        f'<div class="gtip" role="tooltip" style="left:{left:.0f}px;top:{top:.0f}px;width:200px"><b>{title}</b><span>{counts(i)}</span>{row}</div>')


def section(i, title, text, body):
    return f'<section id="{i}"><h2>{title}</h2><p>{text}</p><div class="stage">{body}</div></section>'


def rows(ids, on=None):
    out = []
    for i in ids:
        n = NOTES[i]
        tag = f'<span class="pv t3"><span class="sw" style="background:var({TAG_VAR[n["tag"]]})"></span>{n["tag"]}</span>' if n['tag'] else '<span></span>'
        out.append(f'<div class="tr{" on" if i == on else ""}" role="link"><b>{n["title"]}</b>{tag}<span class="gnum">{n["in"]}</span><span class="gnum">{n["out"]}</span></div>')
    return ''.join(out)


RANK = sorted(range(len(NOTES)), key=lambda i: (-NOTES[i]['in'], -NOTES[i]['out'], NOTES[i]['title']))
TABLE_HEAD = '<div class="tr h"><span>Note</span><span>Tag</span><span class="gnum">Linked from ↓</span><span class="gnum">Links to</span></div>'

frames = []

# graph
svg, _ = graph(W, H, blocked=[Z])
frames.append(('graph', 'Graph', section(
    'graph', 'Graph',
    'Planned. Graph sits after Linked in the sidebar and appears only when Linked does. One dot for each active note; one line for each linked pair, however many times or in whichever direction they link. '
    'A dot grows with the number of different notes linking to it, up to a limit. Hollow dots have no links. The most linked notes are named first and more names appear as you zoom in. Click a dot to open its note; Back returns to the same view.',
    window(head() + tools() + canvas(svg)))))

# graph-highlight
hub = IDX['Exam study plan']
hover, spots = graph(W, H, focus=hub, blocked=[Z])
_, card = tip(hub, spots)
lis = IDX['Lisbon trip, May']
keys, _ = graph(W, H, focus=lis, blocked=[Z, (0, H - 60, 380, H)])
ring_x, ring_y, ring_r, _ = spots[lis]
keys = keys.replace('</svg>', f'<circle class="g-ring" cx="{ring_x:.1f}" cy="{ring_y:.1f}" r="{ring_r + 4:.1f}"/></svg>')
KEYS = '<div class="gkey"><span><kbd>← ↑ ↓ →</kbd>Move</span><span><kbd>⏎</kbd>Open</span><span><kbd>Esc</kbd>Clear</span></div>'
frames.append(('graph-highlight', 'Graph: highlight', section(
    'graph-highlight', 'Graph: hover and keyboard focus',
    'Planned. Pointing at a dot keeps it, its neighbours and their lines at full strength and fades the rest; a card gives the full title and counts. '
    'By keyboard the graph is one Tab stop: arrow keys move to the nearest dot in that direction, Enter opens, Esc clears. The ring marks the focused note, and a screen reader hears “Lisbon trip, May. Linked from 2. Links to 1.”',
    '<div class="gstack">' + window(head() + tools() + canvas(hover, card)) + window(head() + tools() + canvas(keys, KEYS, cls=' focusring')) + '</div>')))

# graph-tags
LEG = '<div class="gkey" role="note" aria-label="Tag colours">' + ''.join(
    f'<span class="pv"><span class="sw" style="background:var({v})"></span>{t}</span>' for t, v in TAG_VAR.items()) + '<span class="pv"><span class="sw" style="background:var(--g-dot)"></span>No tag</span></div>'
svg, _ = graph(W, H, show=LINKED, tags=True, blocked=[Z, (0, H - 60, 380, H)])
frames.append(('graph-tags', 'Graph: tag colours', section(
    'graph-tags', 'Graph: tag colours, unlinked notes hidden',
    'Planned. Both controls are off at first. Colour by tag uses the colours the person picked in Tags; a note with several tags takes its first tag that has a colour. The key names each colour, and the hover card and the list name the tag, so colour is never the only sign. '
    'Hide unlinked removes notes with no links and the count says how many are left.',
    window(head(f'{len(LINKED)} of {len(NOTES)} notes · {len(LINKS)} links') + tools(True, True) + canvas(svg, LEG)))))

# graph-find
bio = [i for i, n in enumerate(NOTES) if n['title'].startswith('Biology')]
svg, _ = graph(W, H, match=bio, blocked=[Z])
frames.append(('graph-find', 'Graph: find a note', section(
    'graph-find', 'Graph: find a note',
    'Planned. Typing highlights the notes whose titles match and fades the rest. The view moves only if every match is off screen. Enter goes to the most linked match, Enter again to the next, and Esc clears.',
    window(head(q=find('biology', f'{len(bio)} notes', True)) + tools() + canvas(svg)))))

# graph-list
frames.append(('graph-list', 'Graph: list', section(
    'graph-list', 'Graph: list',
    'Planned. The same notes as text, most linked first, so nothing is only in the picture. Find a note and Hide unlinked work the same way here. Each row opens its note. The choice of Graph or List is kept on this device.',
    window(head(view='List') + tools(listing=True) + f'<div class="glist"><div class="tbl">{TABLE_HEAD}{rows(RANK[:14], RANK[0])}</div></div>'))))

# graph-large
BH = 548
BZ = (W - 62, BH - 116, W, BH)
bsub = f'{len(BIG["in"]):,} of {BIG["total"]:,} notes · {len(BIG["links"]):,} links'
BSIDE = side('3,206', '24', '40 due', '318', (212, 640, 175, 96))
BANNER = '<div class="gbn"><span>Large library: showing linked notes only.</span><span class="ghost sm">Show unlinked</span></div>'
SPIN = '<i class="spin"></i>Arranging notes…'
top = max(range(len(BIG['in'])), key=lambda i: BIG['in'][i])
large = [
    window(head(bsub) + tools(True, status=SPIN) + BANNER + canvas(big_graph('early', W, BH, 5, blocked=[BZ]), label=bsub), BSIDE),
    window(head(bsub) + tools(True) + BANNER + canvas(big_graph('late', W, BH, 18, blocked=[BZ]), label=bsub), BSIDE),
    window(head(bsub) + tools(True) + BANNER + canvas(big_graph('late', W, BH, 60, zoom=3.4, centre=top, blocked=[BZ]), label=bsub), BSIDE),
]
frames.append(('graph-large', 'Graph: large library', section(
    'graph-large', 'Graph: large library',
    'Planned. Above 2,000 notes the graph opens with linked notes only and says so. It draws at once and then settles, for up to about 12 seconds in the largest libraries. “Arranging notes…” shows while dots are moving, and the graph can be used the whole time. '
    'The view keeps everything in frame until the person moves it. Top: settling, with only the five most linked notes named. Middle: settled. Bottom: zoomed in, where more names fit. A name that would touch another is left out.',
    f'<svg width="0" height="0" style="position:absolute" aria-hidden="true">{big_symbol("early")}{big_symbol("late")}</svg><div class="gstack">{"".join(large)}</div>')))


# graph-states
def state(title, body, sub='', busy=False, bare=True, q=None, foot=''):
    acts = f'<div class="acts">{q}{seg()}</div>' if q else ''
    return (f'<div class="app gsc" data-case="{title}"><main class="sheet"{" aria-busy=true" if busy else ""}><div class="ph"><h3>Graph</h3>'
            f'<span class="sub">{sub}</span>{acts}</div>{body}{foot}</main></div>')


def msg(title, text, actions, icon='', role='status'):
    return f'<div class="gmsg" role="{role}">{icon}<b>{title}</b>' + (f'<p>{text}</p>' if text else '') + (f'<div class="r">{actions}</div>' if actions else '') + '</div>'


ghost = lambda t: f'<span class="ghost" role="button">{t}</span>'
btn = lambda t: f'<span class="btn" role="button">{t}</span>'
small_svg, _ = graph(568, 262, pad=(40, 16, 60, 30), labels=3, scale=.75, blocked=[(506, 146, 568, 262)])
states = [
    state('loading', msg('<span style="display:inline-flex;align-items:center;gap:9px"><i class="spin"></i>Loading graph…</span>', '', ''), busy=True),
    state('no-notes', msg('No notes yet', 'Write notes, then type <span class="code">[[</span> to link them.', btn(ic('plus') + 'New note'))),
    state('no-links', msg('No links yet', 'Type <span class="code">[[</span> in a note to link it to another.', ghost('Show all notes')), sub='48 notes'),
    state('pending', msg('Checking note links…', 'Complete checking to see how your notes connect.', btn('Continue verification') + ghost('Show all notes'))),
    state('paused', msg('Note-link checking is paused', 'Complete checking to see how your notes connect.', btn('Continue verification') + ghost('Show all notes'))),
    state('repair', msg('Note links need repair', 'Review note-link recovery. Your notes are still available.', btn('Review note links') + ghost('Show all notes'))),
    state('error', msg('Couldn’t load the graph', 'Your notes are safe on this device.', btn('Try again') + ghost('Show all notes'), f'<span style="color:var(--red)">{ic("alert", False)}</span>', 'alert')),
    state('no-match', canvas(small_svg), sub=TOTAL, q=find('late check-in', 'No match', True)),
]
frames.append(('graph-states', 'Graph: states', section(
    'graph-states', 'Graph: loading, empty, checking, repair, error and no match',
    'Planned. A graph is drawn only when every link has been checked; a partial one is never shown. Checking, paused and repair use the words and actions the Linked list already has. “Loading graph…” waits 400 ms before it appears. '
    'With reduced motion, a large graph says “Arranging notes…” here until it has settled. No match keeps the graph at full strength. When the library locks or the account changes, the graph clears at once.',
    f'<div class="gst">{"".join(states)}</div>')))


# graph-narrow
def narrow(body, view):
    return ('<div class="app " style="width:760px;height:620px"><div class="tb web"><div class="lights"><i></i><i></i><i></i></div>'
            f'<span class="urlb mono" style="max-width:520px;margin:0 auto">{ic("lock")}<span class="mono">notes.orbyn.dev/graph</span></span></div>'
            '<div class="body" style="grid-template-columns:minmax(0,1fr)"><main class="sheet flat"><div class="rel">'
            f'<div class="hdr">{icb("sidebar", "Open sidebar")}<span class="hm" style="color:var(--t1)">Graph</span><span class="t3" style="font-size:12px">{TOTAL}</span>'
            f'<span style="margin-left:auto;display:flex;gap:6px;align-items:center">{find()}{seg(view)}</span></div>{body}</div></main></div></div>')


NW, NH = 758, 480
svg, _ = graph(NW, NH, labels=11, blocked=[(NW - 62, NH - 116, NW, NH)])
frames.append(('graph-narrow', 'Graph on narrow web', section(
    'graph-narrow', 'Graph on narrow web, under 900px',
    'Planned. The sidebar folds to a button, and the title, count, find field and view switch share one row. Everything else is the same as on desktop.',
    '<div class="gstack">' + narrow(tools() + canvas(svg), 'Graph')
    + narrow(tools(listing=True) + f'<div class="glist"><div class="tbl">{TABLE_HEAD}{rows(RANK[:11])}</div></div>', 'List') + '</div>')))

# graph-phone
BAR = '<div class="tabbar" style="grid-template-columns:repeat(5,1fr)">' + ''.join(
    f'<span class="{"on" if n == "Notes" else ""}">{ic(i, False)}{n}</span>' for i, n in (('note', 'Notes'), ('sun', 'Journal'), ('cards', 'Study'), ('clip', 'Clips'), ('search', 'Search'))) + '</div>'
TOP = '<div class="top"><span>9:41</span><span>●●●</span></div>'


def phone(inner):
    return f'<div class="phone app ">{TOP}{inner}{BAR}</div>'


PBACK = f'<div class="pback">{ic("left")}Notes<span style="margin-left:auto">{icb("search", "Find a note")}</span></div>'
PHEAD = f'{PBACK}<div class="ttl">Graph</div><div class="sub">{TOTAL}</div>'
SAMPLE = [('Lisbon trip, May', 'Three nights in Alfama with Maya. Flights are booked; the rest is below.'),
          ('Biology: chapter 5', 'Cell respiration: glycolysis, the Krebs cycle and the electron transport chain.'),
          ('Spring launch checklist', 'Announcement draft, pricing page, press list, support macros.'),
          ('Exam study plan', 'Week 1: chapters 1 to 3. Week 2: past papers and the weak spots.'),
          ('Meeting with Priya', 'Review the onboarding flow. She sends her notes by Friday.'),
          ('Reading list', 'Three books for the flight, one for after.')]
PW, PH = 388, 478
svg, _ = graph(PW, PH, pad=(26, 24, 26, 40), labels=8, scale=.72, blocked=[(PW - 78, PH - 164, PW, PH)])
phones = [
    phone(f'<div class="ttl">Notes</div><div class="sub">48 notes</div><div class="list pbody2"><div class="field" style="margin-bottom:8px">{ic("search")}<span style="margin-left:8px">Search notes</span></div>'
          f'<div class="filters" style="padding:0 0 6px"><span class="pill on">All</span><span class="pill">Pinned</span><span class="pill">Linked</span><span class="pill">{ic("graph")}Graph</span></div>'
          + ''.join(f'<div class="noteli"><b>{a}</b><small>{b}</small></div>' for a, b in SAMPLE) + '</div>'),
    phone(PHEAD + seg('List', ' gseg') + '<div class="list pbody2" style="gap:0">'
          + ''.join(f'<div class="gli" role="link"><b>{NOTES[i]["title"]}</b><small>Linked from {NOTES[i]["in"]}</small></div>' for i in RANK[:9]) + '</div>'),
    phone(PHEAD + seg('Graph', ' gseg') + canvas(svg)),
    phone(f'{PBACK}<div class="ttl">Graph</div><div class="list pbody2">' + msg('Checking note links…', 'Complete checking to see how your notes connect.', '<span class="btn lg" role="button">Continue verification</span>') + '</div>'),
]
frames.append(('graph-phone', 'Phone: graph', section(
    'graph-phone', 'Phone: graph',
    'Planned. Graph opens from the filter row on Notes and starts on the list, with the graph one tap away. Pinch to zoom, drag to move, and tap a dot to open its note; a tap within 22 px picks the nearest dot. '
    'Zoom buttons are 44 px for people who cannot pinch, and the search button opens Find a note. Hide unlinked and Colour by tag stay on larger screens. The other states match the desktop ones.',
    f'<div class="phones">{"".join(phones)}</div>')))


# graph-local
def mini(titles, w=324, h=196, labelled=99, centre='Lisbon trip, May', sizes=None):
    n = len(titles)
    out, spots = [], {}
    for j, t in enumerate(titles):
        a = -math.pi / 2 + 2 * math.pi * j / n + (.5 if n == 3 else 0)
        ring, r = 1, radius(sizes[j]) if sizes else 5
        if n > 8:  # Named notes spread round the outer ring; the rest fill the gaps.
            a = -math.pi / 2 + 2 * math.pi * (j / 6 + 1 / 12 if j < 6 else (j - 5.5) / (n - 6))
            ring, r = (1.12, 7 - j * .5) if j < 6 else (.52 if j % 2 else .74, 4.5 - (j - 6) * .08)
        spots[j] = (w / 2 + math.cos(a) * (w * .36) * ring, h / 2 + math.sin(a) * (h * .36) * ring, min(r, 10), t)
    if n == 1:
        spots[0] = (w / 2, h * .24, spots[0][2], titles[0])
    spots[-1] = (w / 2, h / 2 + (14 if n == 1 else 0), 8, centre)
    c = spots[-1]
    out.append('<path class="g-l" d="' + ''.join(f'M{c[0]:.1f} {c[1]:.1f}L{spots[j][0]:.1f} {spots[j][1]:.1f}' for j in range(n)) + '"/>')
    out += [f'<circle class="g-d" cx="{spots[j][0]:.1f}" cy="{spots[j][1]:.1f}" r="{spots[j][2]:.1f}"/>' for j in range(n)]
    out.append(f'<circle class="g-d hi" cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="8"/>')
    order = [-1, *range(min(n, labelled))]
    names = place(order, spots, w, h, [], order)
    out += [f'<text class="g-t{" hi" if j == -1 else ""}" x="{x:.1f}" y="{y:.1f}" text-anchor="{a}">{escape(t)}</text>' for j, (x, y, a, t) in names.items()]
    return f'<svg viewBox="0 0 {w} {h}" aria-hidden="true">{"".join(out)}</svg>'


def mini_block(svg, text, label):
    return (f'<div class="gmini" role="application" tabindex="0" aria-label="Small graph, {label}">{svg}</div>'
            f'<div class="gmf"><span>{text}</span><span class="ghost sm" role="button">{ic("graph")}Open in Graph</span></div>')


def panel(body, width=''):
    return (f'<aside class="panel"{width} aria-label="Links and backlinks"><div class="ptabs"><b style="font-weight:500;color:var(--t1);padding:0 4px">Linked from</b>'
            f'<span class="end">{icb("x", "Close links and backlinks")}</span></div><div class="pbody" style="padding:0 14px;gap:2px">{body}</div></aside>')


def back(items, total=None):
    total = len(items) if total is None else total
    return (f'<div class="bh"><b>Linked from</b><span>{total} {"note" if total == 1 else "notes"}</span></div>'
            + ''.join(f'<div class="noteli"><b>{ic("note")}&nbsp;{a}</b><small>{b}</small></div>' for a, b in items))


def out_links(items):
    if not items:
        return '<div class="bh"><b>Links in this note</b><span>0</span></div><p class="t3" style="margin:0;padding:0 4px">No links in this note.</p>'
    return (f'<div class="bh"><b>Links in this note</b><span>{len(items)}</span></div><div style="display:flex;flex-direction:column;gap:6px;padding:0 4px">'
            + ''.join(f'<span class="lchip">{ic("note")}{t}</span>' for t in items) + '</div>')


LISBON_IN = [('Spring launch checklist', '…offsite plan is in Lisbon trip, May. Announcement draft…'), ('Weekly plan', 'Mon: confirm hostel for Lisbon trip, May.')]
LOCAL = mini_block(mini(['Spring launch checklist', 'Packing list', 'Weekly plan'], sizes=[9, 4, 0]), '3 linked notes', '3 linked notes')
assert {NOTES[i]['title'] for i in NEAR[lis]} == {'Spring launch checklist', 'Packing list', 'Weekly plan'}
MANY = ['Daily notes', 'Projects', 'Course index', 'Reading log', 'Ideas', 'People', 'Travel', 'Recipes'] + [''] * 22
many_svg = mini(MANY, labelled=6, centre='Book notes', sizes=[60, 38, 30, 24, 16, 12, 9, 7] + [max(0, 5 - j // 5) for j in range(22)])
ONE = mini_block(mini(['Lisbon trip, May'], centre='Flat hunting', sizes=[2]), '1 linked note', '1 linked note')
note = ('<div class="ws"><div class="ecol" style="min-width:0"><div class="hdr"><span class="hm">' + ic('note') + 'All notes<span class="t4">/</span><span style="color:var(--t1)">Lisbon trip, May</span></span>'
        f'<span style="margin-left:auto;display:flex;align-items:center;gap:6px"><span class="status">{ic("check2")}Saved</span>{icb("link", "Links and backlinks", " on")}{icb("clock", "Version history")}{icb("share", "Share")}{icb("more", "Note menu")}</span></div>'
        '<div class="scroll"><div class="ed"><h4>Lisbon trip, May</h4><div class="meta"><span class="pv"><span class="sw" style="background:var(--c1)"></span>trip</span><span>·</span><span>Edited today, 09:41</span></div>'
        '<p>Three nights in Alfama with Maya. Flights are booked; the rest is below.</p><h5>Before we go</h5><div class="todo"><span class="check done"></span><span class="t3">Book flights</span></div>'
        f'<div class="todo"><span class="check"></span><span>Pack from</span><span class="lchip">{ic("note")}Packing list</span></div><div class="todo"><span class="check"></span><span>Download offline maps</span></div>'
        '<h5>Plan</h5><ul><li>Day 1: Alfama, then the viewpoint at Senhora do Monte</li><li>Day 2: Belém by tram, pastéis de nata</li></ul></div></div></div>'
        + panel(LOCAL + back(LISBON_IN) + out_links(['Packing list']), ' style="width:360px"') + '</div>')
note_side = side().replace('nav on" aria-current=page>', 'nav">').replace('<div class="nav">' + ic('note', False), '<div class="nav on">' + ic('note', False), 1)
cases = [
    ('One link', panel(ONE + back([], 0) + '<p class="t3" style="margin:0;padding:0 4px">No notes link here yet.</p>' + out_links(['Lisbon trip, May']))),
    ('Many links', panel(mini_block(many_svg, 'Showing 30 of 46', '30 of 46 linked notes') + back([('Daily notes', 'Finished chapter 3, see Book notes.'), ('Projects', 'Collect quotes from Book notes.'), ('Course index', 'Week 6 reading is in Book notes.'), ('Reading log', 'Quotes are in Book notes.'), ('Ideas', 'Turn Book notes into a short talk.')], 44))),
    ('No links', panel(back([], 0) + '<p class="t3" style="margin:0;padding:0 4px">No notes link here yet.</p>' + out_links([]))),
]
sheet = (f'<div class="phone app lrel">{TOP}<div class="pback">{ic("left")}Notes<span style="margin-left:auto;display:flex;gap:6px">{icb("link", "Links and backlinks")}{icb("more", "Note menu")}</span></div>'
         '<div class="list pbody2"><b style="font-weight:500;font-size:22px">Lisbon trip, May</b><p class="t2" style="margin:8px 0">Three nights in Alfama with Maya. Flights are booked; the rest is below.</p></div>'
         '<div class="lscrim"></div><div class="lsheet" role="dialog" aria-label="Links and backlinks"><div class="grab"></div><div style="display:flex;align-items:center"><b style="font-weight:500;font-size:16px;flex:1">Linked from</b>'
         + icb('x', 'Close') + '</div>' + LOCAL.replace('ghost sm', 'ghost lg') + '<div class="mh2">2 notes</div>'
         + ''.join(f'<div class="mi" style="height:44px">{ic("note")}{a}</div>' for a, _ in LISBON_IN) + '<div class="mh2">Links in this note · 1</div>'
         + f'<div class="mi" style="height:44px">{ic("note")}Packing list</div></div></div>')
frames.append(('graph-local', 'Small graph in the links panel', section(
    'graph-local', 'Small graph in the links panel',
    'Planned. The open note sits in the centre with the notes one link away, in either direction, above the lists the panel already has. It shows up to 30, most linked first, and says how many there are; the lists below stay complete. '
    'Click a note to open it the way the lists do, so an unsaved draft is still protected. Open in Graph centres the Graph page on this note. With no links the small graph is hidden. It updates after the note is saved.',
    '<div class="gstack">' + window(note, note_side) + '<div class="gpns">'
    + ''.join(f'<div><h3>{t}</h3><div class="app gpn">{p}</div></div>' for t, p in cases) + f'<div><h3>Phone</h3>{sheet}</div></div></div>')))

# graph-motion
COLS = 'style="grid-template-columns:200px minmax(0,1.6fr) minmax(0,1.3fr) minmax(0,1fr)"'
MOTION = [
    ('Graph appears', 'Dots, lines and names fade in together at their first positions', 'page 240 ms; ease-out', 'Appears settled, with no fade'),
    ('Settling', 'Dots drift to rest while the view keeps them all in frame; it stops following once the person zooms or pans', 'Set by the layout: about 2 s at 2,000 notes, up to about 12 s at 10,000', 'Not shown: “Arranging notes…”, then the settled graph'),
    ('Arranging notes…', 'Shown if settling passes 400 ms; fades out when dots stop', 'wait 400 ms, fast 150 ms, exit 105 ms; spinner loops linear 900 ms', 'Static ring'),
    ('Highlight', 'Other dots, lines and names fade to 25%; nothing moves or grows', 'fast 150 ms, exit 105 ms; cubic-bezier(.4,0,.2,1)', 'Changes with no fade'),
    ('Hover card', 'Opacity, and translateY -2 px to 0', 'delay 500 ms, then 0 between dots; fast 150 ms, exit 105 ms', 'Opacity only, same delay'),
    ('Zoom buttons, Fit, find', 'The view scales and moves to its new place', 'base 200 ms; ease-out', 'Jumps to the new view'),
    ('Wheel, pinch and drag', 'Follows the hand exactly, with no easing or glide', 'none', 'Same'),
    ('Graph and List', 'The switch changes at once and the view cross-fades', 'fast 150 ms', 'Changes with no fade'),
    ('Colour by tag, Hide unlinked', 'Dot colour changes in place; hidden dots fade out and the rest keep their places', 'fast 150 ms, exit 105 ms', 'Changes with no fade'),
    ('Open a note', 'The graph cross-fades to the note, as other pages do. Back restores the same view, already settled', 'page 240 ms, exit 170 ms', 'Changes with no fade'),
    ('A note or link changes', 'A new dot fades in; only its neighbours move to make room', 'fast 150 ms, then set by the layout', 'New places appear at once'),
    ('Small graph', 'Already settled when shown; it fades in with the panel', 'slow 300 ms, exit 210 ms, with the panel', 'Appears with no fade'),
]
table = f'<div class="tbl"><div class="tr h" {COLS}><span>Interaction</span><span>Movement</span><span>Tokens</span><span>Reduced motion</span></div>' + ''.join(
    f'<div class="tr" {COLS}><span style="color:var(--t1)">{a}</span><span class="t2">{b}</span><span class="t3">{c}</span><span class="t3">{d}</span></div>' for a, b, c, d in MOTION) + '</div>'
frames.append(('graph-motion', 'Graph motion', section(
    'graph-motion', 'Graph motion', 'Planned. Durations and easings are from Motion Designs. Only settling is set by the layout itself.',
    f'<div class="app sheetonly "><div class="sheetpad"><div style="display:flex;gap:10px;align-items:center"><span class="st planned">Planned</span><b style="font-weight:500;color:var(--t1)">Graph motion</b></div>{table}</div></div>')))

# ---------- write ----------
s = open(P, encoding='utf-8', newline='').read()
s = re.sub(r'\n/\* notes-graph: .*?/\* /notes-graph \*/\n', '', s, flags=re.S)
s = re.sub(r'<symbol id="i-graph".*?</symbol>', '', s)
s = re.sub(r'<a href="#graph[a-z-]*">.*?</a>', '', s)
s = re.sub(r'<section id="graph[a-z-]*">.*?</section>', '', s, flags=re.S)


def once(text, old, new):
    assert text.count(old) == 1, (old[:60], text.count(old))
    return text.replace(old, new)


# Without this, a browser opening the file has to guess the encoding and can garble “…” and “⌘”.
if '<meta charset=' not in s[:1024]:
    s = '<meta charset="utf-8">\n' + s
end = s.index('</style>')
s = s[:end] + CSS + s[end:]
k = s.index('</symbol>', s.index('<symbol id="i-flow"')) + len('</symbol>')
s = s[:k] + ICON + s[k:]
link = re.search(r'<a href="#library-link-edges">.*?</a>', s)
s = s[:link.end()] + ''.join(f'<a href="#{i}">{t}</a>' for i, t, _ in frames) + s[link.end():]
k = s.index('</section>', s.index('<section id="library-link-edges"')) + len('</section>')
s = s[:k] + ''.join(f for _, _, f in frames) + s[k:]
open(P, 'w', encoding='utf-8', newline='').write(s)
print(f'{len(frames)} frames, {sum(len(f) for _, _, f in frames) // 1024} KB')
