"""Post-process design pages:
1. Unified title bar: no separate grey strip. Window controls sit in the sidebar's top row with
   sidebar toggle and back/forward (like Codex and Claude). Windows without a sidebar get a quiet
   44px toolbar in the content colour with the title centred.
2. (Engineering) side-panel tabs become browser-style tabs: each closable, a + to open one,
   reorderable; the PRs tab is removed because Pull requests lives in the left sidebar.
Idempotent: already converted windows are left alone.
Usage: python3 fix_chrome.py file.html [--tabs] [--drop-pr-sections]
"""
import re, sys

CSS = """
/* Unified title bar (2026-11-07): window controls share the sidebar's top row; no separate title strip. */
.app.uni{grid-template-rows:minmax(0,1fr)!important;position:relative}
.app.uni>.tb{position:absolute;top:0;left:0;height:44px;padding:0 8px 0 16px;gap:2px;z-index:6;background:transparent;display:flex;align-items:center}
.app.uni>.tb .lights{margin-right:12px;gap:8px;display:flex}
.app.uni>.tb .lights i{width:12px;height:12px;border-radius:50%;background:#ff5f57;box-shadow:inset 0 0 0 .5px rgba(0,0,0,.14);display:block}
.app.uni>.tb .lights i:nth-child(2){background:#febc2e}.app.uni>.tb .lights i:nth-child(3){background:#28c840}
.tbi{width:28px;height:28px;display:inline-grid;place-items:center;border-radius:7px;color:var(--t3)}
.tbi .ic{width:16px;height:16px}.tbi.dim{color:var(--t4);opacity:.55}
.app.uni>.tbr{position:absolute;top:8px;right:14px;z-index:6;display:flex;gap:8px;align-items:center;font-size:12px}
.app.uni.has-side .side,.app.uni.has-side .eside{padding-top:46px}
.app.uni.has-side .sheet,.app.uni.has-side .emain{border-top:0;border-radius:0}
.app.uni.no-side{grid-template-rows:44px minmax(0,1fr)!important}
.app.uni.no-side>.tb{position:relative;width:auto;background:var(--main)}
.app.uni.no-side>.tb .tt{position:absolute;left:50%;transform:translateX(-50%);font-size:12.5px;color:var(--t3);white-space:nowrap}
.app.uni.no-side>.tb .tt b{font-weight:500;color:var(--t1)}
.app.uni.no-side .sheet,.app.uni.no-side .emain{border-top:0;border-radius:0}
"""

TABS_CSS = """
/* Browser-style panel tabs (2026-11-07): close any tab, open one from +, drag to reorder. */
.ptabs.btabs{display:flex;align-items:flex-end;gap:0;padding:6px 6px 0;background:var(--bg);border-bottom:1px solid var(--line);min-width:0;height:auto}
.btabs .ptab{position:relative;flex:0 1 128px;min-width:40px;height:30px;padding:0 3px 0 9px;border-radius:8px 8px 0 0;gap:6px;color:var(--t3);background:transparent;display:flex;align-items:center;font-size:12px}
.btabs .ptab .ptl{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0;flex:1}
.btabs .ptab.on{background:var(--main);color:var(--t1);box-shadow:inset 1px 0 0 var(--line),inset -1px 0 0 var(--line),inset 0 1px 0 var(--line);height:31px;margin-bottom:-1px;z-index:1}
.btabs .ptab:not(.on)+.ptab:not(.on)::before{content:"";position:absolute;left:0;top:9px;bottom:9px;width:1px;background:var(--line2)}
.btabs .ptx{width:18px;height:18px;border-radius:5px;display:inline-grid;place-items:center;color:var(--t4);flex:none}
.btabs .ptx .ic{width:11px;height:11px}
.btabs .ptab.on .ptx{color:var(--t2)}
.btabs .padd{width:26px;height:26px;margin:0 4px 2px;border-radius:7px;display:inline-grid;place-items:center;color:var(--t3);flex:none}
.btabs .end{align-self:center;margin-bottom:2px}
.ptabs.btabs{container-type:inline-size}
.btabs .ptab .ic{flex:none}
@container (max-width:440px){.btabs .ptab:not(.on){flex:0 0 auto;padding:0 6px}.btabs .ptab:not(.on) .ptl,.btabs .ptab:not(.on) .ptx{display:none}.btabs .ptab.on{flex:0 1 150px}}
"""

def ic(n, cls="ic sm"):
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{n}"/></svg>'

SYMS = {
 "sidebar": '<symbol id="i-sidebar" viewBox="0 0 24 24"><rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M9.5 4.5v15"/></symbol>',
 "left": '<symbol id="i-left" viewBox="0 0 24 24"><path d="M14.5 6l-6 6 6 6"/></symbol>',
 "right": '<symbol id="i-right" viewBox="0 0 24 24"><path d="M9.5 6l6 6-6 6"/></symbol>',
 "x": '<symbol id="i-x" viewBox="0 0 24 24"><path d="M7 7l10 10M17 7L7 17"/></symbol>',
 "plus": '<symbol id="i-plus" viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></symbol>',
}

def end_of(s, start, tag):
    """index just after the element starting at `start` (balanced on `tag`)."""
    opn = re.compile(r'<%s[\s>]' % tag); cls = '</%s>' % tag
    depth = 0; i = start
    while True:
        o = opn.search(s, i); c = s.find(cls, i)
        if c < 0: raise ValueError("unbalanced " + tag)
        if o and o.start() < c:
            depth += 1; i = o.end()
        else:
            depth -= 1; i = c + len(cls)
            if depth == 0: return i

def convert_titlebars(s):
    out = []; i = 0; n = 0
    pat = re.compile(r'<div class="app([^"]*)"([^>]*)><div class="tb">')
    while True:
        m = pat.search(s, i)
        if not m: out.append(s[i:]); break
        cls = m.group(1)
        if " uni" in cls:
            out.append(s[i:m.end()]); i = m.end(); continue
        app_start = m.start(); tb_start = m.end() - len('<div class="tb">')
        tb_end = end_of(s, tb_start, "div")
        app_end = end_of(s, app_start, "div")
        tb = s[tb_start:tb_end]
        rest = s[tb_end:app_end]
        has_side = bool(re.search(r'<aside class="e?side', rest))
        appname = re.search(r'<b>(.*?)</b>', tb); appname = appname.group(1) if appname else "Orbyn"
        crumb = re.search(r'</b><span>(.*?)</span>', tb, re.S); crumb = crumb.group(1) if crumb else ""
        right = ""
        rm = re.search(r'<span style="margin-left:auto[^"]*">(.*)</span></div>$', tb, re.S)
        if rm and rm.group(1).strip():
            right = f'<div class="tbr">{rm.group(1)}</div>'
        lights = '<div class="lights"><i></i><i></i><i></i></div>'
        if has_side:
            newtb = (f'<div class="tb">{lights}<span class="tbi" aria-label="Hide sidebar">{ic("sidebar","ic")}</span>'
                     f'<span class="tbi" aria-label="Back">{ic("left","ic")}</span><span class="tbi dim" aria-label="Forward">{ic("right","ic")}</span></div>')
            newcls = cls + " uni has-side"
        else:
            t = f'<b>{appname}</b>' + (f' · {crumb}' if crumb else "")
            newtb = f'<div class="tb">{lights}<span class="tt">{t}</span></div>'
            newcls = cls + " uni no-side"
        out.append(s[i:app_start])
        out.append(f'<div class="app{newcls}"{m.group(2)}>' + newtb + right)
        i = tb_end; n += 1
    return "".join(out), n

TAB_ICONS = [("diff","diff"),("files","files"),("browser","globe"),("activity","activity"),("side chat","side"),("gate","gate"),("review gate","gate"),("zsh","term"),("npm","term"),("terminal","term")]

PR_LABELS = {"PRs", "Pull requests", "PR"}

def convert_tabs(s):
    out = []; i = 0; n = 0; dropped = 0
    pat = re.compile(r'<div class="ptabs( [^"]*)?"([^>]*)>')
    while True:
        m = pat.search(s, i)
        if not m: out.append(s[i:]); break
        if m.group(1) and "btabs" in m.group(1):
            out.append(s[i:m.end()]); i = m.end(); continue
        start = m.start(); end = end_of(s, start, "div")
        inner = s[m.end():end - len("</div>")]
        if 'class="ptab' not in inner:
            out.append(s[i:end]); i = end; continue
        # rebuild ptab spans
        parts = []; j = 0; last_tab_end = None
        tp = re.compile(r'<span class="ptab( on)?"([^>]*)>')
        while True:
            t = tp.search(inner, j)
            if not t: parts.append(inner[j:]); break
            parts.append(inner[j:t.start()])
            te = end_of(inner, t.start(), "span")
            body = inner[t.end():te - len("</span>")]
            svg = re.match(r'\s*(<svg.*?</svg>)', body, re.S)
            icon = svg.group(1) if svg else ""
            if not icon:
                lp = re.sub(r'<[^>]+>', '', body).strip().lower()
                for key, nm in TAB_ICONS:
                    if lp.startswith(key):
                        icon = ic(nm); break
            label = body[svg.end():] if svg else body
            plain = re.sub(r'<[^>]+>', '', label).strip()
            if plain in PR_LABELS:
                dropped += 1
            else:
                aria = re.sub(r'\s+', ' ', plain)
                parts.append(f'<span class="ptab{t.group(1) or ""}"{t.group(2)}>{icon}<span class="ptl">{label.strip()}</span>'
                             f'<span class="ptx" aria-label="Close {aria}">{ic("x")}</span></span>')
                last_tab_end = len("".join(parts))
            j = te
        newinner = "".join(parts)
        if last_tab_end is not None:
            newinner = newinner[:last_tab_end] + f'<span class="padd" aria-label="Open a tab">{ic("plus")}</span>' + newinner[last_tab_end:]
        cls = (m.group(1) or "") + " btabs"
        out.append(s[i:start]); out.append(f'<div class="ptabs{cls}"{m.group(2)}>{newinner}</div>')
        i = end; n += 1
    return "".join(out), n, dropped

def drop_sections(s, ids):
    for sid in ids:
        a = s.find(f'<section id="{sid}">')
        if a < 0: continue
        b = s.index('</section>', a) + len('</section>')
        s = s[:a] + s[b:]
        s = re.sub(r'<a href="#%s">[^<]*</a>' % re.escape(sid), '', s)
    return s

def ensure_icons(s):
    k = s.find('<svg width="0" height="0"')
    if k < 0: return s
    k2 = s.index('</svg>', k)
    add = "".join(v for n, v in SYMS.items() if f'id="i-{n}"' not in s)
    return s[:k2] + add + s[k2:]

def add_css(s, css):
    marker = css.strip().splitlines()[0]
    if marker in s: return s
    j = s.rfind('</style>')
    return s[:j] + css + s[j:]

AMBER_CSS = """
/* Small-text amber (2026-11-07): --amber #c2710a is 3.4-3.7:1 on light backgrounds, so text uses --amber-text (>= 4.8:1 on #fff, #f6f6f6 and amber tints). Fills, dots, borders keep --amber. */
.app{--amber-text:#9a5705}
.app[data-th="dark"]{--amber-text:#fbbf24}
.app[data-th="dim"]{--amber-text:hsl(40 78% 63%)}
"""

DANGER_CSS = """
/* Filled danger button (2026-11-07): white text on --danger-bg reaches >= 4.8:1 in every theme and state. Red text keeps --red. */
.app{--danger-bg:#d42a2a;--danger-bg-hover:#b91c1c;--danger-bg-press:#991b1b}
.app[data-th="dark"]{--danger-bg:#dc2626;--danger-bg-hover:#c81e1e;--danger-bg-press:#b91c1c}
.app[data-th="dim"]{--danger-bg:#c93a33;--danger-bg-hover:#b8322b;--danger-bg-press:#a82a24}
.app .danger{background:var(--danger-bg);color:#fff}
.app .danger:hover,.app .danger.hov{background:var(--danger-bg-hover)}
.app .danger:active,.app .danger.press{background:var(--danger-bg-press)}
"""

def amber_text(s):
    s, n = re.subn(r'(?<![-\w])color:(\s*)var\(--amber\)', r'color:\1var(--amber-text)', s)
    return add_css(s, AMBER_CSS), n

def fix(s, tabs=False, drop_pr=False):
    s, n = convert_titlebars(s)
    s, na = amber_text(s)
    s = add_css(s, DANGER_CSS)
    s = add_css(s, CSS)
    info = {"titlebars": n, "amber_text": na}
    if tabs:
        s, t, d = convert_tabs(s)
        s = add_css(s, TABS_CSS)
        info.update(tabs=t, pr_tabs_dropped=d)
    if drop_pr:
        ids = re.findall(r'<section id="(panel-pulls|x-pulls-[^"]+)">', s)
        s = drop_sections(s, ids)
        info["sections_dropped"] = ids
    s = ensure_icons(s)
    return s, info

if __name__ == "__main__":
    f = sys.argv[1]
    s = open(f).read()
    s, info = fix(s, "--tabs" in sys.argv, "--drop-pr-sections" in sys.argv)
    open(f, "w").write(s)
    print(f, info)
