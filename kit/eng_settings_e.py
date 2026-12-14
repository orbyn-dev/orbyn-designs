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

# Projects and Worktrees: the full row order (2026-11-07), built over the original frames
_op = _orig("s-projects")
_icon = re.search(r'<div class="srow"><div class="lab2"><b>Project icon</b>.*?</span></div>(?=<div class="srow">)', _op, re.S).group(0)
_ai = _op.index('<div class="bh"><b>Actions</b>')
_actions = _op[_ai:_op.index(TAIL_MAIN + "</main>", _ai)]
assert _actions.endswith("</div>") and "Run dev server" in _actions
REPL["s-projects"] = frame("s-projects", "Settings · Projects",
 "Per-project icon, name, checkouts and actions such as Run dev server; the model defaults continue on the next frame. Full row order: Project icon, Name, Checkouts, Actions, Default model (provider, model, effort, options), Fallback model, Skill library, then the Danger group with Remove project. Name is how the project appears in the sidebar, and Checkouts are the folders for the project with the branch each is on. A setting here overrides the general one, and the row says so. The bar under the title says which project and which device these settings apply to. Providers in use is not on this page: it is a per-project block on Providers. This frame shows Project icon, Name, Checkouts and Actions; Default model, Fallback model, Skill library and Danger follow on the next frame.",
 "Projects", "Projects",
 scopebar() + _icon + row("Name", "", tin("orbyn-engineering", 200)) +
 '<div class="srow" style="align-items:flex-start"><div class="lab2"><b>Checkouts</b><small>Folders for this project</small></div><div style="display:flex;flex-direction:column;gap:6px;align-items:flex-end">' +
 '<span class="t2" style="font-size:12.5px"><span class="mono">~/Documents/Github/orbyn-engineering</span> · main</span>' + ghost("Add checkout", "plus", sm=True) + '</div></div>' +
 _actions)

REPL["s-worktrees"] = frame("s-worktrees", "Settings · Worktrees",
 "Where worktrees live, how new ones start and how finished ones are cleaned up. Full row order: the scope line, Worktree folder, Setup script, Start from origin, Submodules, Branch naming, Branch prefix, Branch name instructions, then Automatic worktree cleanup (Off or On, with Days when On), then the Delete settled worktrees action. Delete moves nothing to the Trash: it removes finished worktrees from disk, lists what it would do first, and asks again.",
 "Worktrees", "Worktrees",
 scopebar() +
 row("Worktree folder", "Next to each project", '<span class="mono t2">&lt;project&gt;-wt/&lt;purpose&gt;</span>') +
 row("Setup script", "Runs once in each new worktree", '<span class="mono t2">.orbyn/setup.sh</span>') +
 row("Start from origin", "Base new worktrees on the remote branch, not the local one", tg(True)) +
 row("Submodules", "Initialise submodules in each new worktree", tg(False)) +
 row("Branch naming", "", seg(["From the thread title", "Random"], 0)) +
 row("Branch prefix", "Added in front of every branch Orbyn creates", tin("feat/", 140, True)) +
 row("Branch name instructions", "Extra guidance for the names Orbyn generates", tin("Optional", 200, ph=True)) +
 row("Automatic worktree cleanup", "Merged or archived worktrees, untouched for the days set", sel("On", 74) + num("7", "days")) +
 row("Delete settled worktrees", "Removes 4 finished worktrees (2.1 GB) from disk. One has uncommitted changes and is kept.", redlink("Delete…")))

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
