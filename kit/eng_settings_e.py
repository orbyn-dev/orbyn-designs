"""Settings decisions (2026-11-07): scope bar, inheritance icon legend, free-text fonts, scope bars on the original project-scoped pages."""
from eng_settings_d import *

def _orig(sid):
    return re.search(r'<section id="%s">.*?</section>' % sid, SRC, re.S).group(0)

def _bar(html, bar):
    return re.sub(r'(<div class="pad"[^>]*>)', lambda m: m.group(1) + bar, html, count=1)

# scope bar on the original project-scoped pages (Keybindings and Archive have none)
for _sid, _extra in [("s-threads", ""), ("s-worktrees", ""), ("s-projects", ""), ("s-source", "")]:
    _h = _bar(_orig(_sid), scopebar())
    _h = re.sub(r'(<section id="%s"><h2>[^<]*</h2><p>[^<]*)(</p>)' % _sid,
                lambda m: m.group(1) + " The bar under the title says which project and which device these settings apply to." + m.group(2), _h, count=1)
    REPL[_sid] = _h

# fonts are free text: any installed font name works
_a = _orig("s-appearance")
for _n, _sub, _ctl in [("Interface font", "Any installed font name", tin("Geist", 200) + ghost("Reset to default", sm=True)),
                       ("Code font", "Any installed font name", tin("Any installed font", 200, ph=True) + ghost("Reset to default", sm=True))]:
    _a, _k = re.subn(r'<div class="srow"><div class="lab2"><b>%s</b></div><span class="sel">.*?</span></div>' % _n, lambda m, h=row(_n, _sub, _ctl): h, _a, count=1, flags=re.S)
    assert _k == 1, _n
assert "Reset to default" in _a
_a = re.sub(r'(<section id="s-appearance"><h2>[^<]*</h2><p>[^<]*)(</p>)',
            lambda m: m.group(1) + " Interface font and Code font are text fields, because any installed font name works; an empty field shows the placeholder and Reset to default returns to the app font." + m.group(2), _a, count=1)
REPL["s-appearance"] = _a

add("s-x-inherit", "Settings · where a value comes from",
 "On a project-scoped row a small layers icon says where the value comes from. Hover or keyboard focus shows one of three tips: Set for this project, From this device, or Default. Only settings the service keeps per project carry it: Threads, Worktrees, Source control (Writing style, Automatically pull), Projects (Actions, Default model, Fallback model), the Providers in use column and Diffs & pull requests (Merge method, Remove agent credits on merge, Review guides, Guide instructions, Guide model). Device-only pages (General, Appearance, Chat, Maintenance, Keybindings, Archive, Labs, About) and the three settings kept per device on purpose, Show answers, Default access mode and New threads start in, carry no icon.",
 frame("s-x-inherit", "x", "x", "Projects", "Projects",
 scopebar() +
 row("Branch prefix", "Added in front of every branch Orbyn creates", wi("project", tin("feat/", 140, True))) +
 row("Automatically pull", "Keep tracked branches up to date in the background", wi("device", tg(True))) +
 row("Fallback model", "Used when the default model is unavailable", wi("default", sel("Sonnet 5.5"))) +
 '<div class="card" style="margin-top:14px;gap:10px"><small class="t3">The three tips</small>' +
 '<div style="display:flex;align-items:center;gap:10px">' + inh("project") + '<span class="tipx">Set for this project</span></div>' +
 '<div style="display:flex;align-items:center;gap:10px">' + inh("device") + '<span class="tipx">From this device</span></div>' +
 '<div style="display:flex;align-items:center;gap:10px">' + inh("default") + '<span class="tipx">Default</span></div></div>'))

add("s-x-scope", "Settings · project and device scope",
 "Threads, Worktrees, Source control, Projects, Providers and Diffs & pull requests show a bar under the title: Applying settings for a project on a device, each a select. Both menus are open here. The bar is not shown on Keybindings or Archive, where it would change nothing.",
 frame("s-x-scope", "x", "x", "Worktrees", "Worktrees",
 '<div style="display:flex;gap:150px">' + scopebar(opened="p") + '</div>' +
 '<div style="height:118px"></div>' +
 scopebar(opened="d") + '<div style="height:96px"></div>' +
 row("Start from origin", "Base new worktrees on the remote branch, not the local one", tg(True))))

MAP += [("Settings decisions → Chat width, Queue or Steer", ["s-chat", "s-x-chat-steer"]),
 ("Settings decisions → inheritance icon", ["s-x-inherit"]), ("Settings decisions → scope line", ["s-x-scope", "s-threads", "s-worktrees", "s-projects", "s-source"]),
 ("Settings decisions → free-text fonts", ["s-appearance"])]
