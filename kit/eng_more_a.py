"""Side panel, every state."""
from eng_more_lib import *

S = []  # (id, title, desc, stage)


def add(id, title, desc, stage):
    S.append((id, title, desc, stage))


FILES2 = FILE("auth/redirect.ts", num(2, 1), on=True) + FILE("auth/redirect.test.ts", num(2, 2))

# ---------------- Diff ----------------
add("x-diff-empty", "Diff: no changes",
    "Nothing edited yet. The panel says where changes will appear and offers the one useful next step.",
    WITH_PANEL("Diff", PEMPTY("No changes yet", "Files the agent edits show up here, with a diff for each one.",
                              G("Open Files", "files", st="margin-top:6px"), icon="diff")))

add("x-diff-loading", "Diff: loading",
    "A quiet skeleton while orbynd reads the working tree. The tab keeps its place.",
    WITH_PANEL("Diff", PB(SK("48%", "100%", "86%", "100%", "62%") + SK("40%", "92%", "100%", "74%", pad="18px 14px"))))

add("x-diff-error", "Diff: couldn't read changes",
    "The error says what failed and what is safe. Retry reads again.",
    WITH_PANEL("Diff", '<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 20px 48px">'
               '<span class="fail">' + ic("x") + 'Couldn’t read the changes</span><span class="t3">git stopped with an error: <span class="code">index.lock exists</span>. Your files are not changed.</span>'
               '<div style="display:flex;gap:6px;margin-top:6px">' + G("Copy details", "copy") + G("Retry", "refresh") + "</div></div>"))

add("x-diff-binary", "Diff: binary file",
    "No hunk for a binary file. Show its size change and a preview when it is an image.",
    WITH_PANEL("Diff", PB(FILE("auth/redirect.ts", num(2, 1)) + FILE("public/logo.png", '<span class="num">binary</span>', on=True) +
                          '<div style="padding:12px 14px;display:flex;flex-direction:column;gap:10px"><div class="card" style="flex-direction:row;gap:14px;align-items:center">'
                          '<div style="width:96px;height:72px;border-radius:8px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line);display:grid;place-items:center;color:var(--t3)">' + ic("image", False) + '</div>'
                          '<div style="display:flex;flex-direction:column;gap:2px"><b style="font-weight:500">logo.png</b><span class="t3">Binary file · 18 kB to 22 kB</span><span class="t3">256 × 256 · PNG</span></div></div>'
                          '<div style="display:flex;gap:6px">' + SEG("After", "Before", "Side by side") + '</div></div>')))

add("x-diff-huge", "Diff: huge file collapsed",
    "Large and generated files stay collapsed so the rest stays quick. One click to show them.",
    WITH_PANEL("Diff", PB(FILE("auth/redirect.ts", num(2, 1)) + FILE("generated/schema.ts", num(4812, 3901), on=True) +
                          '<div style="margin:10px 12px;border:1px solid var(--line);border-radius:10px;padding:14px;display:flex;flex-direction:column;gap:8px">'
                          '<b style="font-weight:500">Large file, collapsed</b><span class="t3">8,713 changed lines. Marked as generated in .gitattributes.</span>'
                          '<div style="display:flex;gap:6px;margin-top:2px;flex-wrap:wrap">' + G("Show first 200 lines") + G("Show all") + G("Mark as viewed", "check") + '</div></div>'
                          + FILE("auth/redirect.test.ts", num(2, 2)))))

add("x-diff-conflict", "Diff: conflict markers",
    "A merge left conflicts. Amber, because it needs a decision; the agent can resolve it and you review.",
    WITH_PANEL("Diff", PB('<div class="pin" style="margin:6px 12px 4px"><span class="lab">' + ic("alert") + 'Conflicts</span><span>2 in 1 file</span></div>' +
                          FILE("auth/redirect.ts", '<span class="num" style="color:var(--amber)">conflict</span>', on=True) +
                          HUNK([("", 14, "", "export function after(req) {"), ("del", 15, "", "<<<<<<< fix/login"),
                                ("add", 16, "", "  const next = req.query.next"), ("", 17, "", "======="),
                                ("del", 18, "", '  return "/home"'), ("del", 19, "", ">>>>>>> main"), ("", 20, "", "}")], head="@@ after(req) @@") +
                          '<div style="display:flex;gap:6px;padding:4px 12px">' + G("Keep mine") + G("Keep theirs") + BT("Ask the agent to resolve") + '</div>')))

add("x-diff-staged", "Diff: staged and unstaged",
    "Two groups with a count each. Stage or unstage a file, or the whole group, before a commit.",
    WITH_PANEL("Diff", PB('<div style="display:flex;align-items:center;gap:8px;padding:2px 12px 8px">' + SEG("Unstaged 2", "Staged 1") + '<span style="margin-left:auto">' + G("Stage all", kind="ghost sm") + '</span></div>' +
                          FILE("auth/redirect.ts", num(2, 1), on=True, icon="plus") + FILE("auth/redirect.test.ts", num(2, 2), icon="plus") +
                          '<div class="bh" style="padding:14px 12px 4px"><b>Staged</b><span>1 file</span></div>' + FILE("docs/login.md", num(6, 0), icon="check2") +
                          '<div style="display:flex;gap:6px;padding:12px">' + field(None, "", "Commit message", w=210) + BT("Commit") + '</div>')))

add("x-diff-comment", "Diff: comment on a line",
    "Click a line number to write a comment. It goes to the agent with the line, and stays visible after it is sent.",
    WITH_PANEL("Diff", PB(FILES2 + HUNK([("", 14, "", "export function after(req) {"), ("del", 15, "−", '  return "/home"'),
                                         ("add", 15, "+", "  const next = req.query.next"),
                                         ("raw", '<div class="cmt"><b style="font-weight:500;color:var(--t1)">You</b> · Also allow relative paths like <span class="code">./settings</span>. <span class="t3">Sent to the agent</span></div>'),
                                         ("add", 16, "+", '  return inside(next) ? next : "/"'),
                                         ("raw", '<div class="cmt" style="display:flex;flex-direction:column;gap:8px"><span class="t3">Comment on line 16</span><span style="color:var(--t1);border:1px solid var(--line2);border-radius:8px;padding:6px 8px">Does inside() reject //evil.com' + CARET + '</span><span style="display:flex;gap:6px;justify-content:flex-end">' + G("Cancel", kind="ghost sm") + BT("Send to agent", kind="btn sm") + '</span></div>'),
                                         ("", 17, "", "}")]))))

add("x-diff-search", "Diff: filter files",
    "Type to narrow the changed files. The count says how many match, and the match is marked.",
    WITH_PANEL("Diff", PB('<div style="padding:2px 12px 8px">' + SRCH("redirect.test", right="1 of 2 files", st="") + '</div>' +
                          FILE('auth/<span class="xhl">redirect.test</span>.ts', num(2, 2), on=True) +
                          HUNK([("", 8, "", 'it("returns to the page", () => {'), ("del", 9, "−", '  expect(after(req)).toBe("/home")'),
                                ("add", 9, "+", '  expect(after(req)).toBe("/settings")'), ("", 10, "", "})")], head="@@ it(returns to the page) @@")
                          + '<span class="t3" style="padding:6px 14px;font-size:12px">1 file hidden by the filter</span>')))

add("x-diff-menu", "Diff: panel menu open",
    "The overflow menu holds view options and the bigger actions. Discard is red because it can't be undone.",
    APP(THREAD(), PANEL("Diff", PB(FILES2 + HUNK()), end=B("more", "Panel options", True) + B("x", "Close side panel")),
        MENU([("Unified", "diff", "✓"), ("Split", "layers"), "-", ("Wrap long lines", "text"), ("Ignore whitespace", "eye"), ("Collapse all files", "up"), "-",
              ("Copy patch", "copy"), ("Open in editor", "edit", "⌘O"), "-", ("Discard all changes", "trash", None, "red")], w=232)))

add("x-diff-split", "Diff: split view, maximised",
    "Split needs room, so the panel takes the whole width. Old on the left, new on the right.",
    APP("", PANEL("Diff", PB(
        '<div style="display:flex;align-items:center;gap:8px;padding:0 14px 8px">' + SEG("Unified", "Split", on=1) + '<span class="sel">Turn 2 of 2' + ic("down") + '</span><span style="margin-left:auto;display:flex;gap:6px">' + G("Revert to before turn 2", "refresh") + G("Open pull request", "pr") + '</span></div>' +
        FILES2 +
        '<div class="hunk" style="margin:8px 14px"><div class="hh">@@ after(req) @@</div><div style="display:grid;grid-template-columns:1fr 1fr;padding:0">'
        '<div style="display:block;border-right:1px solid var(--line)"><div style="padding:2px 10px"><span>14</span><span></span>export function after(req) {</div><div class="del" style="padding:2px 10px"><span>15</span><span>−</span>  return "/home"</div><div style="padding:2px 10px;min-height:20px"> </div><div style="padding:2px 10px"><span>16</span><span></span>}</div></div>'
        '<div style="display:block"><div style="padding:2px 10px"><span>14</span><span></span>export function after(req) {</div><div class="add" style="padding:2px 10px"><span>15</span><span>+</span>  const next = req.query.next</div><div class="add" style="padding:2px 10px"><span>16</span><span>+</span>  return inside(next) ? next : "/"</div><div style="padding:2px 10px"><span>17</span><span></span>}</div></div></div></div>'),
        end=B("side", "Restore side panel") + B("x", "Close side panel"), st="width:auto"), cols="minmax(0,1fr)"))

# ---------------- Files ----------------
TREE = ('<div class="tree" style="padding:8px 10px"><div>' + ic("down") + ic("folder") + 'auth</div>'
        '<div style="padding-left:30px">' + ic("files") + 'redirect.ts<span class="num" style="margin-left:auto;padding-right:6px">M</span></div>'
        '<div style="padding-left:30px">' + ic("files") + 'redirect.test.ts<span class="num" style="margin-left:auto;padding-right:6px">M</span></div>'
        '<div style="padding-left:30px">' + ic("files") + 'session.ts</div><div>' + ic("right") + ic("folder") + 'web</div><div>' + ic("right") + ic("folder") + 'docs</div>'
        '<div style="padding-left:16px">' + ic("files") + 'AGENTS.md</div></div>')

add("x-files-empty", "Files: nothing selected",
    "The tree is shown with changed files marked. The preview area says what to do.",
    WITH_PANEL("Files", '<div style="display:grid;grid-template-rows:auto minmax(0,1fr);min-height:0;flex:1">' + TREE +
               '<div style="border-top:1px solid var(--line);display:flex;flex-direction:column;justify-content:center;align-items:flex-start;gap:6px;padding:0 20px 30px"><b style="font-weight:500;color:var(--t1)">Pick a file to preview</b><span class="t3">Read-only here. Use Open in editor to change it.</span></div></div>'))

add("x-files-loading", "Files: loading",
    "The tree streams in folder by folder. Large repositories show progress instead of a blank panel.",
    WITH_PANEL("Files", PB('<div style="padding:8px 14px 0;display:flex;align-items:center;gap:8px;color:var(--t3)">' + SP + 'Reading orbyn-engineering · 1,204 files</div>' +
                           SK("38%", "56%", "44%", "62%", "36%", "52%", "48%", pad="14px 14px") + '<span class="xbar blue" style="margin:0 14px"><i style="width:46%"></i></span>')))

add("x-files-error", "Files: folder can't be read",
    "A folder that fails says so and keeps the rest of the tree usable.",
    WITH_PANEL("Files", '<div style="display:grid;grid-template-rows:auto minmax(0,1fr);min-height:0;flex:1"><div class="tree" style="padding:8px 10px"><div>' + ic("down") + ic("folder") + 'auth</div>'
               '<div style="padding-left:30px">' + ic("files") + 'redirect.ts</div><div style="padding-left:30px">' + ic("files") + 'session.ts</div>'
               '<div>' + ic("down") + ic("folder") + 'secrets</div><div style="padding-left:30px;color:var(--red)">' + ic("x") + 'Permission denied</div><div>' + ic("right") + ic("folder") + 'web</div></div>'
               '<div style="border-top:1px solid var(--line);padding:16px 14px;display:flex;flex-direction:column;gap:8px"><span class="fail">' + ic("x") + 'Couldn’t read secrets/</span><span class="t3">The folder isn’t readable by your user. The agent can’t read it either.</span><div style="display:flex;gap:6px">' + G("Copy path", "copy") + G("Retry", "refresh") + '</div></div></div>'))

add("x-files-search", "Files: search in the tree",
    "Search by name or by text. Matching characters are marked and folders open to show them.",
    WITH_PANEL("Files", PB('<div style="padding:2px 12px 8px">' + SRCH("redir", right="3 files") + '<div style="display:flex;gap:6px;margin-top:8px">' + SEG("Names", "Text") + '</div></div>' +
                           '<div class="tree" style="padding:0 10px"><div>' + ic("down") + ic("folder") + 'auth</div>'
                           '<div class="on" style="padding-left:30px">' + ic("files") + '<span><span class="xhl">redir</span>ect.ts</span><span class="num" style="margin-left:auto;padding-right:6px">M</span></div>'
                           '<div style="padding-left:30px">' + ic("files") + '<span><span class="xhl">redir</span>ect.test.ts</span><span class="num" style="margin-left:auto;padding-right:6px">M</span></div>'
                           '<div>' + ic("down") + ic("folder") + 'web/src/routes</div><div style="padding-left:30px">' + ic("files") + '<span><span class="xhl">redir</span>ect-notice.svelte</span></div></div>')))

add("x-files-edit", "Files: unsaved edit",
    "Files are read-only by default. Editing here is a small, explicit mode with a dot on the tab and Save or Revert.",
    WITH_PANEL("Files", '<div style="display:grid;grid-template-rows:auto minmax(0,1fr);min-height:0;flex:1"><div class="tree" style="padding:8px 10px"><div>' + ic("down") + ic("folder") + 'auth</div><div class="on" style="padding-left:30px">' + ic("files") + 'redirect.ts<span class="dot" style="margin-left:auto;background:var(--t1)"></span></div></div>'
               '<div style="border-top:1px solid var(--line);display:flex;flex-direction:column;min-height:0"><div style="display:flex;align-items:center;gap:8px;padding:8px 12px"><span class="mono t2">auth/redirect.ts</span><span class="pillx">Unsaved</span><span style="margin-left:auto;display:flex;gap:6px">' + G("Revert", kind="ghost sm") + BT("Save", kind="btn sm") + '</span></div>'
               '<div class="src"><i>14</i><span class="k">export function</span> after(req) {\n<i>15</i>  const next = req.query.next\n<i>16</i>  return inside(next) ? next : <span class="s">"/"</span>' + CARET + '\n<i>17</i>}</div></div></div>'))

add("x-files-readonly", "Files: read-only file",
    "Generated, ignored or protected files say why they can't be edited. The reason is one line.",
    WITH_PANEL("Files", '<div style="display:grid;grid-template-rows:auto minmax(0,1fr);min-height:0;flex:1"><div class="tree" style="padding:8px 10px"><div>' + ic("files") + 'package.json</div><div class="on">' + ic("files") + 'pnpm-lock.yaml<span style="margin-left:auto;color:var(--t3)">' + ic("lock") + '</span></div></div>'
               '<div style="border-top:1px solid var(--line);display:flex;flex-direction:column;min-height:0"><div style="display:flex;align-items:center;gap:8px;padding:8px 12px"><span class="mono t2">pnpm-lock.yaml</span><span class="pillx">' + ic("lock") + 'Read-only</span></div>'
               '<div style="padding:0 12px 6px" class="t3">Generated by pnpm. Run <span class="code">pnpm install</span> to change it.</div>'
               '<div class="src"><i>1</i>lockfileVersion: <span class="s">\'9.0\'</span>\n<i>2</i>settings:\n<i>3</i>  autoInstallPeers: true\n<i>4</i>importers:\n<i>5</i>  .:\n<i>6</i>    dependencies:</div></div></div>'))

add("x-files-large", "Files: large tree",
    "Long folders scroll with a track and fold the tail into one row, so a big repository never fills the panel.",
    APP(THREAD(), PANEL("Files", '<div style="position:relative;display:flex;flex-direction:column;min-height:0;flex:1"><div class="tree" style="padding:8px 10px">' +
                        "".join('<div style="padding-left:16px">' + ic("files") + n + '</div>' for n in ["0001_init.sql", "0002_users.sql", "0003_sessions.sql", "0004_redirects.sql", "0005_audit.sql", "0006_indexes.sql", "0007_tokens.sql", "0008_memory.sql", "0009_gate.sql", "0010_skills.sql", "0011_projects.sql", "0012_worktrees.sql", "0013_usage.sql", "0014_tasks.sql", "0015_threads.sql", "0016_archive.sql"]) +
                        '<div style="padding-left:16px;color:var(--t3)">Show 2,402 more files</div></div><div class="xtrack"><i style="top:0;height:18%"></i></div></div>')))

add("x-files-menu", "Files: file menu open",
    "Right-click a file for the actions that matter: bring it into the thread, copy its path, open it elsewhere.",
    APP(THREAD(), PANEL("Files", '<div style="display:grid;grid-template-rows:auto minmax(0,1fr);min-height:0;flex:1">' + TREE + '<div style="border-top:1px solid var(--line)"></div></div>'),
        MENU([("Add to thread", "plus", "@"), ("Open in editor", "edit", "⌘O"), ("Reveal in Finder", "folder"), "-", ("Copy path", "copy"), ("Copy relative path", "copy"), "-", ("Show diff", "diff"), ("Ask about this file", "chat")],
             pos="right:40px;top:130px", w=230)))

# ---------------- Browser ----------------
SITE = ('<div style="height:34px;display:flex;align-items:center;gap:8px;padding:0 12px;background:var(--main);border-bottom:1px solid var(--line)"><b style="font-weight:500;font-size:12px">Acme</b><span class="t3" style="font-size:11.5px;margin-left:auto">Sign in</span></div>'
        '<div style="flex:1;display:grid;place-items:center"><div style="width:220px;display:flex;flex-direction:column;gap:8px"><span class="field" style="height:30px">Email</span><span class="field" style="height:30px">Password</span><span class="btn" style="justify-content:center">Sign in</span></div></div>')


def BROW(site=SITE, url="localhost:5173/login?next=/settings", dock="", bar="", chips=True, dev=None, over=""):
    c = ('<div style="display:flex;gap:6px;padding:0 10px 4px"><span class="fchip" style="background:var(--sel);color:var(--t1)">localhost:5173' + B("x", "Close page", st="width:16px;height:16px") + '</span><span class="fchip">Storybook' + B("x", "Close page", st="width:16px;height:16px") + '</span>' + B("plus", "New page", st="width:24px;height:24px") + '</div>') if chips else ""
    d = (dev or ('<span class="sel">' + ic("phone") + ic("down") + '</span>')) + B("app", "Pop out browser")
    u = ('<div style="display:flex;align-items:center;gap:6px;padding:8px 10px">' + B("left", "Back") + B("refresh", "Reload") +
         '<div class="urlb">' + ic("lock") + '<span class="mono">' + url + '</span></div>' + d + '</div>')
    return PB(c + u + bar + '<div class="site">' + site + over + '</div>' + dock, st="flex:1;padding-top:0")


add("x-browser-empty", "Browser: no page open",
    "Start from the project's dev server, or type an address. Nothing loads by itself.",
    WITH_PANEL("Browser", PEMPTY("No page open", "Preview the dev server and let the agent click through it.",
                                 '<div style="display:flex;flex-direction:column;gap:6px;margin-top:6px;width:100%">' + XCARD(ic("play") + '<span style="flex:1"><b style="font-weight:500">Start npm run dev</b><br><span class="t3">Opens localhost:5173</span></span>', "background:var(--raise)") + '<div class="field" style="height:34px">' + ic("link") + '<span class="t4" style="margin-left:8px">Type an address</span></div></div>', icon="globe")))

add("x-browser-loading", "Browser: loading a page",
    "A thin blue bar and a stop button while the page loads. The old page stays until the new one paints.",
    WITH_PANEL("Browser", BROW(site='<div style="padding:18px;display:flex;flex-direction:column;gap:10px">' + "".join('<span class="skel" style="width:%s"></span>' % w for w in ["40%", "88%", "70%", "92%", "56%"]) + '</div>',
                               bar='<span class="xbar blue" style="margin:0 10px"><i style="width:58%"></i></span>',
                               dev='<span class="sel">' + ic("phone") + ic("down") + '</span>').replace(B("refresh", "Reload"), B("x", "Stop loading"))))

add("x-browser-error", "Browser: page error",
    "The dev server isn't answering. Red says it failed, and the fix is one button.",
    WITH_PANEL("Browser", BROW(url="localhost:5173/login", site='<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 24px"><span class="fail">' + ic("x") + 'Can’t reach localhost:5173</span><span class="t3">Nothing is listening on this port. The dev server may have stopped.</span><div style="display:flex;gap:6px;margin-top:4px">' + BT("Start npm run dev") + G("Reload", "refresh") + '</div></div>')))

add("x-browser-offline", "Browser: offline",
    "Local pages still work. An outside page shows a plain offline message and keeps the last good view.",
    WITH_PANEL("Browser", BROW(url="docs.acme.dev/auth/redirects", site='<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 24px">' + ic("cloudoff", False) + '<b style="font-weight:500;font-size:15px">You’re offline</b><span class="t3">localhost pages still load. Try again when you’re back online.</span>' + G("Retry", "refresh") + '</div>')))

add("x-browser-console", "Browser: console open",
    "The console opens under the page. Errors are red, warnings stay ink, and a line can go to the agent.",
    WITH_PANEL("Browser", BROW(site=SITE, dock='<div style="border-top:1px solid var(--line);height:176px;display:flex;flex-direction:column"><div style="display:flex;align-items:center;gap:8px;padding:6px 12px">' + SEG("All 5", "Errors 1", "Warnings 1") + '<span style="margin-left:auto">' + B("trash", "Clear console") + B("down", "Close console") + '</span></div>'
                                '<div class="term" style="padding:0 12px;line-height:1.7"><span class="p">14:02:11</span> GET /login 200\n<span class="p">14:02:11</span> <span class="wa">Deprecated: cookie without SameSite</span>\n<span class="p">14:02:12</span> POST /api/session 200\n<span class="p">14:02:13</span> <span class="er">TypeError: next is undefined</span>\n<span class="p">14:02:13</span>   at after (redirect.ts:16)</div>'
                                '<div style="margin-top:auto;display:flex;gap:6px;padding:6px 12px">' + G("Send error to the agent", "chat", kind="ghost sm") + '</div></div>')))

add("x-browser-device", "Browser: device size picker",
    "Pick a device or a custom size. The page reflows in place, and the size is kept per page.",
    WITH_PANEL("Browser", BROW(site=SITE, dev='<span class="sel on" style="background:var(--sel)">' + ic("phone") + ic("down") + '</span>'),
               over=MENU(["Device", ("Responsive", "app", "✓"), ("iPhone 16", "phone", "393 × 852"), ("iPhone 16 Pro Max", "phone", "440 × 956"), ("iPad", "layers", "820 × 1180"), ("Desktop", "laptop", "1280 × 800"), "-", ("Custom size…", "sliders"), ("Rotate", "refresh", "⌘R")],
                         pos="right:20px;top:112px", w=250)))

add("x-browser-pick", "Browser: element picked",
    "Point at part of the page to add it to the thread. The element is outlined and its selector and size are shown.",
    WITH_PANEL("Browser", BROW(site=SITE.replace('<span class="btn" style="justify-content:center">Sign in</span>', '<span class="btn" style="justify-content:center;outline:2px solid var(--blue-solid);outline-offset:2px">Sign in</span>'),
                               over='<div style="position:absolute;left:84px;top:238px;background:var(--main);border-radius:10px;padding:8px 10px;box-shadow:0 0 0 1px var(--line2);display:flex;flex-direction:column;gap:6px;width:200px"><span class="mono">button.primary · 220 × 30</span><span class="t3" style="font-size:12px">Sign in</span><div style="display:flex;gap:6px">' + BT("Add to thread", kind="btn sm") + G("Cancel", kind="ghost sm") + '</div></div>',
                               dock='<div class="dock">' + ic("cursor") + 'Pick an element · Esc to stop</div>')))

# ---------------- Activity ----------------
add("x-activity-empty", "Activity: nothing yet",
    "Before the first turn there is nothing to audit.",
    WITH_PANEL("Activity", PEMPTY("No activity yet", "Every file read, edit and command is listed here, in order, with its time.", icon="activity")))

add("x-activity-running", "Activity: running",
    "The running call has a spinner and a live timer. Earlier calls keep their final time.",
    WITH_PANEL("Activity", PB('<div style="display:flex;gap:6px;padding:8px 12px">' + SEG("All", "Commands", "Edits") + '<span class="t3" style="margin-left:auto;font-size:12px">5 calls · 24s</span></div>' +
                              ACTROW("eye", "Read", "auth/redirect.ts", "0.1s") + ACTROW("eye", "Read", "auth/session.ts", "0.1s") + ACTROW("search", "Search", '"next" in auth/', "0.3s") +
                              ACTROW("edit", "Edit", "auth/redirect.ts +2 −1", "0.2s") +
                              '<div class="file on" style="height:32px">' + SP + '<span style="width:46px" class="t3">Run</span><span class="nm mono" style="font-size:11.5px">npm test</span><span class="num">22s</span></div>')))

add("x-activity-failed", "Activity: failed step with log",
    "A failed call is red and opens its log inline. The log can go to the agent or be copied.",
    WITH_PANEL("Activity", PB(ACTROW("edit", "Edit", "auth/redirect.ts +2 −1", "0.2s") +
                              '<div class="file on" style="height:32px">' + ic("term") + '<span style="width:46px" class="t3">Run</span><span class="nm mono" style="font-size:11.5px">npm test</span><span class="num" style="color:var(--red)">38s · exit 1</span></div>' +
                              '<div style="margin:0 12px 8px;border-radius:10px;background:var(--red-bg);padding:8px 0"><div class="term" style="padding:0 12px;line-height:1.6;white-space:pre-wrap"><span class="er">✗ e2e/login.spec.ts › returns to the page after sign-in</span>\n<span class="er">Expected "/settings", received "/home"</span>\n<span class="p">at login.spec.ts:24:18</span>\n<span class="p">1 failed | 47 passed (48)</span></div>'
                              '<div style="display:flex;gap:6px;padding:4px 12px">' + G("Copy log", "copy", kind="ghost sm") + BT("Send to the agent", kind="btn sm") + '</div></div>' +
                              ACTROW("edit", "Edit", "auth/redirect.test.ts +2 −2", "0.2s"))))

add("x-activity-filtered", "Activity: filtered",
    "Filter by kind and search by text. The summary shows how many calls are hidden.",
    WITH_PANEL("Activity", PB('<div style="padding:0 12px 6px">' + SRCH("npm", right="2 of 8") + '</div><div style="display:flex;gap:6px;padding:4px 12px 8px">' + SEG("All", "Commands", "Edits", on=1) + '<span class="t3" style="margin-left:auto;font-size:12px">6 hidden</span></div>' +
                              ACTROW("term", "Run", '<span class="xhl">npm</span> test', "38s", "red") + ACTROW("term", "Run", '<span class="xhl">npm</span> test', "36s"))))

# ---------------- Pull requests ----------------
def PRHEAD(title="#142 Return to the page people came from", sub="fix/login → main · opened 4m ago", state=""):
    return '<div style="display:flex;align-items:center;gap:8px">' + ic("pr") + '<b style="font-weight:500">' + title + '</b></div><span class="t3" style="font-size:12px">' + sub + '</span>' + state


def PRP(inner):
    return '<div style="padding:12px 14px;display:flex;flex-direction:column;gap:10px">' + inner + '</div>'


add("x-pulls-none", "Pull requests: none yet",
    "No pull request is linked. One action opens it with a title the agent has drafted.",
    WITH_PANEL("PRs", PRP('<b style="font-weight:500">No pull request for fix/login</b><span class="t3">2 files changed, +4 −3, not pushed.</span>' + field("Title", "Return to the page people came from", w=330) + '<div style="display:flex;gap:6px">' + BT("Open pull request", "pr") + G("Push only") + '</div>')))

add("x-pulls-running", "Pull requests: checks running",
    "Blue spinners for what's running, ink for what passed. Nothing here needs you yet.",
    WITH_PANEL("PRs", PRP(PRHEAD() + '<div class="card" style="gap:2px"><div class="kv"><span>Checks</span><b>2 of 4 done</b></div>' +
                          '<div class="kv"><span style="display:inline-flex;gap:6px;align-items:center">' + ic("check2") + 'lint</span><b class="t3">12s</b></div>' +
                          '<div class="kv"><span style="display:inline-flex;gap:6px;align-items:center">' + ic("check2") + 'unit</span><b class="t3">41s</b></div>' +
                          '<div class="kv"><span style="display:inline-flex;gap:6px;align-items:center">' + SP + 'e2e (macOS)</span><b class="t3">running</b></div>' +
                          '<div class="kv"><span style="display:inline-flex;gap:6px;align-items:center">' + SP + 'e2e (Linux)</span><b class="t3">queued</b></div></div>' +
                          '<div style="display:flex;gap:6px">' + G("Open on GitHub") + '<span style="margin-left:auto"><span class="btn" style="opacity:.4">Squash and merge</span></span></div><span class="t3" style="font-size:12px">Merge unlocks when checks pass.</span>')))

add("x-pulls-failed", "Pull requests: checks failed",
    "Red names the failing check. The agent can read its log and fix it.",
    WITH_PANEL("PRs", PRP(PRHEAD() + '<div class="card" style="gap:2px"><div class="kv"><span>Checks</span><b style="color:var(--red)">1 failed</b></div>' +
                          '<div class="kv"><span style="display:inline-flex;gap:6px;align-items:center">' + ic("check2") + 'lint</span><b class="t3">12s</b></div>' +
                          '<div class="kv"><span style="display:inline-flex;gap:6px;align-items:center;color:var(--red)">' + ic("x") + 'e2e (macOS)</span><b style="color:var(--red)">failed · 2m 4s</b></div>' +
                          '<div class="kv"><span style="display:inline-flex;gap:6px;align-items:center">' + ic("check2") + 'e2e (Linux)</span><b class="t3">1m 52s</b></div></div>' +
                          '<div style="display:flex;gap:6px">' + G("View log") + BT("Ask the agent to fix") + G("Re-run", "refresh") + '</div>')))

add("x-pulls-review", "Pull requests: review requested",
    "Changes requested need you, so they are amber. A request still waiting on someone else stays ink.",
    WITH_PANEL("PRs", PRP(PRHEAD() + '<div class="pin" style="margin:0;max-width:none"><span class="lab">' + ic("alert") + 'Changes requested</span><span>by @sam</span></div>' +
                          '<div class="card" style="gap:2px"><div class="kv"><span>Checks</span><b>Passed</b></div><div class="kv"><span>Review</span><b>1 changes requested</b></div><div class="kv"><span>Also asked</span><b class="t3">@riley · waiting</b></div></div>' +
                          '<div class="card"><b style="font-weight:500;font-size:12.5px">sam · auth/redirect.ts:16</b><span class="t2">Should this reject <span class="code">//evil.com</span>?</span><div style="display:flex;gap:6px">' + BT("Ask the agent to fix", kind="btn sm") + G("Reply", kind="ghost sm") + '</div></div>')))

add("x-pulls-merged", "Pull requests: merged",
    "Done is quiet. The branch and the thread can be tidied up in one step.",
    WITH_PANEL("PRs", PRP('<div style="display:flex;align-items:center;gap:8px">' + ic("pr") + '<b style="font-weight:500">#142 Return to the page people came from</b></div><span class="t3" style="font-size:12px">Merged into main 2 min ago by you · squash</span>' +
                          '<div class="card" style="gap:2px"><div class="kv"><span>Checks</span><b>Passed</b></div><div class="kv"><span>Review</span><b>Approved by @sam</b></div><div class="kv"><span>Commit</span><b class="mono">a91c4e2</b></div></div>' +
                          '<div style="display:flex;gap:6px;flex-wrap:wrap">' + G("Delete branch", "trash") + G("Archive thread", "archive") + G("Open on GitHub") + '</div>')))

add("x-pulls-error", "Pull requests: GitHub unreachable",
    "Offline or signed out. The cached pull request stays readable, and Retry is the only action.",
    WITH_PANEL("PRs", PRP('<div class="banner">' + ic("cloudoff") + '<span>Can’t reach GitHub. Showing what was loaded 4 min ago.</span><span style="margin-left:auto">' + G("Retry", "refresh", kind="ghost sm") + '</span></div>' + PRHEAD() +
                          '<div class="card" style="gap:2px;opacity:.7"><div class="kv"><span>Checks</span><b>2 of 4 done</b></div><div class="kv"><span>Review</span><b class="t3">Requested from @sam</b></div></div>'),
               tabs=["Diff", "Files", "Browser", "Activity", ("PRs", ic("cloudoff")), "Side chat"]))

# ---------------- Side chat ----------------
SIDE_Q = '<div class="you">What does inside() treat as inside?</div>'
SIDE_A = '<div class="say">Any path that starts with a single <code>/</code> and isn’t <code>//</code>. Full URLs to other hosts are outside.</div>'


def SIDECOMP(**kw):
    c = COMP(hint="Ask on the side", st="margin:0 12px 12px", **kw)
    return c


add("x-side-empty", "Side chat: empty",
    "A quick question that doesn't interrupt the agent or join its history. Starts with what it is for.",
    WITH_PANEL("Side chat", '<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 20px 24px"><b style="font-weight:500;font-size:15px;color:var(--t1)">Ask on the side</b><span class="t3">The agent keeps working. This stays out of the thread.</span>'
               '<div class="sugg" style="margin-top:6px"><span>What does inside() allow?</span><span>Summarise the diff</span></div></div>' + SIDECOMP()))

add("x-side-streaming", "Side chat: answering",
    "The reply streams in. Stop ends only the side question, never the main turn.",
    WITH_PANEL("Side chat", '<div class="tl" style="padding:12px 14px"><div class="col" style="gap:12px">' + SIDE_Q + '<div class="say">Any path that starts with a single <code>/</code> and isn’t <code>//</code>. For example <code>/settings</code> is inside' + CARET + '</div></div></div>' + SIDECOMP(stop=True)))

add("x-side-error", "Side chat: error",
    "A failed side question says so and offers Retry. The main thread is untouched.",
    WITH_PANEL("Side chat", '<div class="tl" style="padding:12px 14px"><div class="col" style="gap:12px">' + SIDE_Q + XCARD('<span class="fail">' + ic("x") + 'Couldn’t answer</span><span class="t2">The provider timed out.</span><span style="margin-left:auto">' + G("Retry", "refresh", kind="ghost sm") + '</span>', "background:var(--red-bg)") + '</div></div>' + SIDECOMP()))

# ---------------- Review gate tab ----------------
GTABS = ["Diff", "Files", "Browser", ("More", ic("down")), "Gate"]


def GP(on_body, **kw):
    return WITH_PANEL("Gate", on_body, tabs=["Diff", "Files", "Browser", "Activity", "Gate"], **kw)


add("x-gate-running", "Review gate: reviewing",
    "The gate reads the staged diff before the commit. Blue progress while it runs; the commit waits.",
    GP(PRP('<div style="display:flex;align-items:center;gap:8px">' + SP + '<b style="font-weight:500">Reviewing 4 files</b><span class="t3" style="margin-left:auto">18s</span></div><span class="xbar blue"><i style="width:40%"></i></span>' +
           STEPS(STEP("check2", "Read the diff"), STEP("", SP + "Checking auth/callback.ts"), STEP("", '<span class="t4">Check tests</span>')) +
           '<span class="t3" style="font-size:12px">The agent can’t commit until this passes or you choose Commit anyway.</span>' + '<div style="display:flex;gap:6px">' + G("Cancel review") + '</div>')))

add("x-gate-passed", "Review gate: passed",
    "A pass is quiet and short. The commit goes ahead.",
    GP(PRP('<div style="display:flex;align-items:center;gap:8px">' + ic("check2") + '<b style="font-weight:500">No findings</b><span class="t3" style="margin-left:auto">23s</span></div><span class="t3">Reviewed 4 files, +62 −18, by Claude · Sonnet 5.5.</span>' +
           '<div class="card" style="gap:2px"><div class="kv"><span>Security</span><b>Clear</b></div><div class="kv"><span>Tests</span><b>Cover the change</b></div><div class="kv"><span>Style</span><b>Clear</b></div></div>' +
           '<div style="display:flex;gap:6px">' + BT("Commit") + G("See full review") + '</div>')))

add("x-gate-selected", "Review gate: finding opened",
    "Pick a finding to see the line, why it matters and the fix. High severity needs a decision, so it is amber.",
    GP(PRP('<div style="display:flex;gap:8px;align-items:center"><span class="pillx amber">' + ic("alert") + 'Changes requested</span><span class="t3" style="font-size:12px">3 findings</span></div>' +
           '<div class="card" style="box-shadow:inset 0 0 0 1px var(--t3);gap:6px"><span class="sev high">' + ic("alert") + 'High</span><span style="color:var(--t1)">Redirect target is not checked against allowed hosts</span><span class="mono t3">web/src/auth/callback.ts:42</span>' +
           HUNK([("del", 42, "−", "  res.redirect(next)"), ("add", 42, "+", "  res.redirect(safe(next))")], head="Suggested fix", st="margin:4px 0") +
           '<div style="display:flex;gap:6px">' + BT("Apply fix", kind="btn sm") + G("Dismiss", kind="ghost sm") + '</div></div>' +
           '<div class="card" style="gap:4px"><span class="sev med">' + ic("info") + 'Medium</span><span style="color:var(--t1)">Token is logged at debug level</span></div>')))

add("x-gate-error", "Review gate: couldn't run",
    "If the reviewer model can't run, say so in red and let the person choose. The gate never passes silently.",
    GP(PRP('<span class="fail">' + ic("x") + 'The review couldn’t run</span><span class="t2">The reviewer model is signed out. Nothing was checked.</span>' +
           '<div style="display:flex;gap:6px">' + BT("Open Providers") + G("Retry", "refresh") + G("Commit anyway") + '</div><span class="t3" style="font-size:12px">Commit anyway is recorded in the gate history.</span>')))

# ---------------- Whole panel ----------------
add("x-panel-collapsed", "Panel: collapsed",
    "With the panel closed, the thread takes the width. Show side panel is plain while the panel is closed and pressed while it is open, and brings the panel back with the tab that was open. Terminal sits beside it: it toggles the bottom terminal drawer, is pressed while the drawer is open, and the terminal is not a panel tab.",
    APP(THREAD(hdr=HDR(acts=B("diff", "Show Diff panel") + HACTS(False))), "", ""))

_TICK = "position:absolute;top:44px;bottom:0;width:0;border-left:1px dashed var(--t3);z-index:5;pointer-events:none"
_TLAB = "position:absolute;bottom:92px;transform:translateX(-50%);font-family:var(--mono);font-size:10.5px;color:var(--t2);background:var(--main);padding:1px 5px;border-radius:5px;box-shadow:0 0 0 1px var(--line);z-index:6"
add("x-panel-resized", "Panel: resized",
    "Drag the left edge to resize. A pill shows the width while dragging, with faint ticks at the three snap points: 360, 520 (the default) and 720 px. The width snaps to a point when it is within 12 px of it. The narrowest is 320 px and the widest is 60% of the window. Double-click the edge to return to 520 px.",
    APP(THREAD(), PANEL("Diff", PB(FILES2 + HUNK()), st="width:520px;position:relative;box-shadow:inset 2px 0 0 var(--t3)",
                        pre='<span class="pillx" style="position:absolute;left:12px;top:50%;background:var(--btn);color:var(--btnt)">520 px</span>'),
        '<span style="%s;right:360px"></span><span style="%s;right:360px;margin-right:0">360</span><span style="%s;right:720px"></span><span style="%s;right:720px">720</span>' % (_TICK, _TLAB.replace("transform:translateX(-50%)", "transform:translateX(50%)"), _TICK, _TLAB.replace("transform:translateX(-50%)", "transform:translateX(50%)"))))

add("x-panel-maximised", "Panel: maximised",
    "One tab can fill the window for a long diff or the browser. Maximise panel, at the right end of the tab row, does this; it becomes Restore, which returns the thread beside it.",
    APP("", PANEL("Browser", BROW(), end=B("restore", "Restore side panel") + B("x", "Close side panel"), st="width:auto"), cols="minmax(0,1fr)"))

add("x-panel-tabs-more", "Panel: tabs overflow",
    "When the panel is narrow, extra tabs fold into More. The tab that is open always stays visible.",
    APP(THREAD(), PANEL("Gate", PB(PEMPTY("Review gate", "Reviews run before each commit.", "")), tabs=["Diff", "Files", "Browser", "Gate"],
                        end=B("more", "More tabs", True) + B("max", "Maximise panel") + B("x", "Close side panel")),
        MENU(["Hidden tabs", ("Activity", "activity"), ("Side chat", "chat"), "-", ("Reset tab order", "refresh")], pos="right:12px;top:52px", w=210)))

add("x-panel-offline", "Panel: offline",
    "Offline marks only the tabs that need the network: here the Browser tab is open and marked, and says pages that need the network load when the device is back. Diff, Files and Activity keep working and are not marked, and so does the Terminal button in the header. Localhost pages in the Browser still open.",
    APP(THREAD(hdr=HDR(status=ic("cloudoff") + "Offline", acts=HACTS(True))),
        PANEL("Browser", PB(PEMPTY("You’re offline", "Pages that need the network will load when you’re back.", G("Retry", "refresh", st="margin-top:6px"), icon="cloudoff")),
              tabs=["Diff", "Files", ("Browser", ic("cloudoff")), "Activity", "Side chat"])))
