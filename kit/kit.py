"""Orbyn design-page kit.

Builds review pages in the same markup, tokens and component language as the
Orbyn Planner and Orbyn Engineer design artifacts. base.css and icons.svg were
extracted from the Engineer design; extra.css adds the pieces new products need.
"""
import html, os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_CSS = open(os.path.join(HERE, "base.css")).read()
EXTRA_CSS = open(os.path.join(HERE, "extra.css")).read()
ICONS = open(os.path.join(HERE, "icons.svg")).read()
EXTRA_ICONS = open(os.path.join(HERE, "icons-extra.svg")).read()

e = html.escape


def ic(name, sm=True, style=""):
    st = f' style="{style}"' if style else ""
    return f'<svg class="ic{" sm" if sm else ""}"{st} aria-hidden="true"><use href="#i-{name}"/></svg>'


def btn(label, icon=None, kind="btn", style=""):
    st = f' style="{style}"' if style else ""
    i = ic(icon) if icon else ""
    return f'<span class="{kind}"{st}>{i}{label}</span>'


def ghost(label, icon=None, style="", kind="ghost"):
    return btn(label, icon, kind, style)


def status(label, kind="neutral", dot=True):
    """kind: ok, info, warn (needs you), err, neutral, planned"""
    d = '<i class="sd"></i>' if dot else ""
    return f'<span class="st {kind}">{d}{label}</span>'


def tgl(on=False):
    return f'<span class="tgl{" on" if on else ""}" role="switch" aria-checked="{str(on).lower()}"></span>'


def field(label=None, value="", placeholder="", state="", hint="", mono=False, icon=None, w=None):
    """state: '', focus, error, disabled"""
    lab = f'<label>{label}</label>' if label else ""
    txt = f'<span class="v{" mono" if mono else ""}">{value}</span>' if value else f'<span class="ph">{placeholder}</span>'
    i = ic(icon) if icon else ""
    h = ""
    if hint:
        h = f'<small class="{"err" if state == "error" else "hint"}">{hint}</small>'
    ws = f' style="width:{w}px"' if w else ""
    return f'<div class="fld {state}"{ws}>{lab}<div class="inp">{i}{txt}</div>{h}</div>'


def srow(title, sub="", right=""):
    s = f"<small>{sub}</small>" if sub else ""
    return f'<div class="srow"><div class="lab2"><b>{title}</b>{s}</div>{right}</div>'


def kv(k, v):
    return f'<div class="kv"><span>{k}</span><b>{v}</b></div>'


def nav(label, icon=None, on=False, n=None, amber=False, sub=False, sw=None):
    cls = "nav" + (" on" if on else "") + (" sub" if sub else "")
    lead = ic(icon, sm=False) if icon else (f'<span class="sw" style="background:{sw}"></span>' if sw else "")
    cnt = f'<span class="n{" amber" if amber else ""}">{n}</span>' if n is not None else ""
    lab = f'<span class="nm">{label}</span>' if sub else label
    return f'<div class="{cls}">{lead}{lab}{cnt}</div>'


def side(items, search="Search", bottom=None, width=224, head=""):
    out = [f'<aside class="side">{head}<div class="search">{ic("search")}{search}<kbd>⌘K</kbd></div>']
    for it in items:
        if isinstance(it, str):
            out.append(it)
        else:
            out.append(nav(**it))
    if bottom:
        out.append(f'<div style="margin-top:auto">{bottom}</div>')
    out.append("</aside>")
    return "".join(out)


def ph(title, sub="", acts=""):
    s = f'<span class="sub">{sub}</span>' if sub else ""
    a = f'<div class="acts">{acts}</div>' if acts else ""
    return f'<div class="ph"><h3>{title}</h3>{s}{a}</div>'


def win(crumb, body, app="Orbyn", url=None, sidebar=None, side_w=224, cls="", style="", tb_right=""):
    """A desktop window (or a browser window when url is given). body is the main area."""
    lights = '<div class="lights"><i></i><i></i><i></i></div>'
    if url:
        tb = (f'<div class="tb web">{lights}<span class="urlb mono" style="max-width:520px;margin:0 auto">{ic("lock")}'
              f'<span class="mono">{url}</span></span>{tb_right}</div>')
    else:
        tb = f'<div class="tb">{lights}<b>{app}</b><span>{crumb}</span><span style="margin-left:auto;display:flex;gap:8px;align-items:center">{tb_right}</span></div>'
    if sidebar is not None:
        inner = f'<div class="body" style="grid-template-columns:{side_w}px minmax(0,1fr)">{sidebar}<main class="sheet">{body}</main></div>'
    else:
        inner = f'<div class="body" style="grid-template-columns:minmax(0,1fr)"><main class="sheet flat">{body}</main></div>'
    st = f' style="{style}"' if style else ""
    return f'<div class="app {cls}"{st}>{tb}{inner}</div>'


def bare(body, cls="", style=""):
    """A window-sized canvas with no chrome (for component sheets)."""
    st = f' style="{style}"' if style else ""
    return f'<div class="app sheetonly {cls}"{st}><div class="sheetpad">{body}</div></div>'


def phone(title=None, sub=None, body="", tabbar=None, top_right="●●●", back=None, cls="", head_acts=""):
    t = ""
    if back:
        t += f'<div class="pback">{ic("left")}{back}<span style="margin-left:auto;display:flex;gap:6px">{head_acts}</span></div>'
    if title:
        t += f'<div class="ttl">{title}</div>'
    if sub:
        t += f'<div class="sub">{sub}</div>'
    tb = ""
    if tabbar:
        cells = "".join(
            f'<span class="{"on" if on else ""}">{ic(i, sm=False)}{l}</span>' for (i, l, on) in tabbar)
        tb = f'<div class="tabbar" style="grid-template-columns:repeat({len(tabbar)},1fr)">{cells}</div>'
    return (f'<div class="phone app {cls}"><div class="top"><span>9:41</span><span>{top_right}</span></div>'
            f'{t}<div class="list pbody2">{body}</div>{tb}</div>')


def phones(*ps):
    return f'<div class="phonepair">{"".join(ps)}</div>'


def section(id, title, desc, stage, note=None):
    n = f'<p class="note">{note}</p>' if note else ""
    return f'<section id="{id}"><h2>{title}</h2><p>{desc}</p><div class="stage">{stage}</div>{n}</section>'


def page(title, lede, groups, note, extra_css=""):
    from fix_chrome import fix as _fix
    return _fix(_page(title, lede, groups, note, extra_css))[0]


def _page(title, lede, groups, note, extra_css=""):
    toc = []
    body = []
    for gname, secs in groups:
        body.append(f'<p class="group-h">{gname}</p>')
        for s in secs:
            sid, stitle = s[0], s[1]
            toc.append(f'<a href="#{sid}">{stitle}</a>')
            body.append(section(*s))
    return f"""<title>{title}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500&family=JetBrains+Mono:wght@400;500&display=swap">
<style>{BASE_CSS}
{EXTRA_CSS}
{extra_css}</style>
{ICONS}
{EXTRA_ICONS}
<div class="wrap">
  <header>
    <div>
      <h1>{title}</h1>
      <p class="lede">{lede}</p>
      <nav class="toc" aria-label="Screens">{''.join(toc)}</nav>
    </div>
    <div class="seg"><span>Theme</span><div role="group" aria-label="Theme" id="th">
      <button type="button" data-v="light">Light</button><button type="button" data-v="dark">Dark</button><button type="button" data-v="dim">Dim</button></div></div>
  </header>
  {''.join(body)}
  <p class="note">{note}</p>
</div>
<script>
(function(){{
  var apps=document.querySelectorAll('.app,.phone');
  function theme(v){{document.querySelectorAll('#th button').forEach(function(b){{b.setAttribute('aria-pressed',String(b.dataset.v===v))}});apps.forEach(function(a){{a.dataset.th=v}});try{{localStorage.setItem('orbyn-th',v)}}catch(e){{}}}}
  var start;try{{start=localStorage.getItem('orbyn-th')}}catch(e){{}}
  if(!start){{var r=document.documentElement.dataset.theme;start=r==='dark'||(!r&&matchMedia('(prefers-color-scheme: dark)').matches)?'dark':'light'}}
  theme(start);
  document.getElementById('th').addEventListener('click',function(e){{var b=e.target.closest('button');if(b)theme(b.dataset.v)}});
}})();
</script>"""
