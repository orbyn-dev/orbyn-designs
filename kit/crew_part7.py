"""Orbyn Crew part 7: handing work to a harness by hand, with @ tags in the lead thread (Router v0, item 3).

Executed by crew.py (exec in its namespace, after crew_part6.py). Reuses TB, SIDE, THREAD_COL, sidebar(), window(), page(), stage(), thread_win(),
panel_crew(), mini_card(), card(), col(), fnode(), graph(), fwin(), flow_crumb(), key_row(), BRIEF..., drawer(), btn(), chip(), rej(), add_in().
Idempotent: crew.py rewrites the page. Same rules: amber only for needs-you, red only for failed, no "first"/"only" claims in copy,
nothing says "live" for an ACP engine. Class names start with tg so they never collide with the Engineer styles.
"""

CSS += """
/* part 7: @ tags */
.t7c{display:inline-flex;align-items:baseline;height:20px;padding:0 6px;border-radius:6px;background:var(--sel);color:var(--t1);font-size:12.5px;line-height:20px;vertical-align:1px;white-space:nowrap}
.t7c b{font-weight:500}.t7c i{font-style:normal;color:var(--t2)}
.t7c em{font-style:normal;color:var(--t2);margin-left:6px;padding-left:6px;box-shadow:inset 1px 0 0 var(--line2)}
.t7c.warn{background:var(--amber-bg);color:var(--amber-text);box-shadow:inset 0 0 0 1px var(--amber-line)}
.t7c.warn i,.t7c.warn em{color:var(--amber-text)}
.t7cur{display:inline-block;width:7px;height:14px;background:var(--t2);vertical-align:-2px;margin-left:1px}
.t7m{position:absolute;z-index:40}
.t7m .mi{display:flex;align-items:center;gap:8px;min-width:0}
.t7m .mi .t7n{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.t7m .mi .t7n b{font-weight:500;color:var(--t1)}
.t7m .mi .t7n span{color:var(--t3);margin-left:6px}
.t7m .mi .k{white-space:nowrap;color:var(--t3);font-family:var(--sans);font-size:11.5px}
.t7m .mi.dis,.t7m .mi.dis .t7n b{color:var(--t3)}
.t7m .t7note{padding:6px 9px 4px;color:var(--t3);font-size:11.5px;line-height:1.4;white-space:normal}
.t7r{display:flex;flex-direction:column;gap:8px;margin-top:8px}
.t7x{display:flex;flex-direction:column;gap:6px;padding:10px 12px;border-radius:12px;box-shadow:inset 0 0 0 1px var(--line2);font-size:12.5px;color:var(--t2)}
.t7x .you{align-self:flex-start}
.t7x p{margin:0;line-height:1.45}
.t7x .ra{display:flex;gap:8px;flex-wrap:wrap}
.t7l{display:flex;align-items:center;gap:6px;color:var(--t2);font-size:11.5px}
.t7w{display:flex;gap:8px;flex-wrap:wrap}
.t7aft{display:inline-flex;align-items:center;height:20px;padding:0 6px;border-radius:6px;box-shadow:inset 0 0 0 1px var(--line2);color:var(--t2);font-size:11.5px}
/* the Crew page header sits below the bar in a window with the sidebar hidden (it was drawn under the bar, half hidden) */
#report-advisory .app{height:880px}
"""


# ------------------------------------------------------------------ helpers
def tg(engine, model="", role="", warn=False):
    return (f'<span class="t7c{" warn" if warn else ""}"><b>@{engine}</b>' + (f'<i>/{model}</i>' if model else "") + (f'<em>{role}</em>' if role else "") + '</span>')


_I = THREAD_COL.index('<div class="tl">')
_E = THREAD_COL.index('<div class="ecomp">')
_T7_HEAD = THREAD_COL[:_I]
_T7_REST = THREAD_COL[_E:]
_T7_R = _T7_REST[_T7_REST.index('<div class="r">'):]


def tcol(timeline, comp):
    return (_T7_HEAD + '<div class="tl"><div class="col" style="gap:16px">' + timeline + '</div></div>'
            + '<div class="ecomp"><span class="txt">' + comp + '</span>' + _T7_R)


def twin(col, menu="", w=None, collapsed=False):
    st = f' style="width:{w}px"' if w else ""
    tb = TB.replace('aria-label="Hide sidebar"', 'aria-label="Show sidebar"') if collapsed else TB
    cols = "minmax(0,1fr)" if collapsed else "224px minmax(0,1fr)"
    side = "" if collapsed else sidebar(False, "4")
    return (f'<div class="app uni has-side{" collapsed" if collapsed else ""}"{st}>{tb}<div class="ebody" style="grid-template-columns:{cols}">{side}'
            f'<main class="emain" style="grid-template-columns:minmax(0,1fr)">{col}{menu}</main></div></div>')


BASE_TL = ('<div class="you">Fix the login redirect, then get the CLI and the API ready for review.</div>'
           '<div class="say">I’m the lead on Claude Code. I’ll hand work to other engines when it helps, or to the ones you tag.</div>')
CUR = '<span class="t7cur"></span>'
PH = '<span style="color:var(--t3)">Ask anything, @ to tag an engine, / for commands</span>'


def mrow(icon, name, handle, hint, on=False, dis=False):
    return (f'<div class="mi{" on" if on else ""}{" dis" if dis else ""}">{ic(icon)}<span class="t7n"><b>{name}</b><span>{handle}</span></span><span class="k">{hint}</span></div>')


def menu(inner, w=480, left=22, bottom=116):
    return f'<div class="menu t7m" style="left:{left}px;bottom:{bottom}px;width:{w}px">{inner}</div>'


ENGINES = (mrow("flow", "Claude Code", "@claude", "Signed in · lead, builder, scout", on=True)
           + mrow("flow", "Codex", "@codex", "Signed in · lead, builder, scout")
           + mrow("flow", "OpenCode", "@opencode", "Signed in · Builder · mapped by you")
           + mrow("lock", "Cursor", "@cursor", "Not signed in", dis=True)
           + mrow("lock", "Kimi CLI", "@kimi", "Not installed", dis=True))
SUBAG = ('<div class="msep"></div><div class="mh2">Subagents in this thread</div>'
         + mrow("cpu", "explorer", "@explorer", "Claude Code task agent · running")
         + mrow("cpu", "writer", "@writer", "Codex collab agent · running"))

add_in(TG := "23. Assigning work by hand", "tag-suggest", "Typing @: engines first, then subagents",
       "In the lead thread, typing @ suggests engines first: every installed engine, with its sign-in state and the tiers it can fill. For an engine that connects over ACP the tier is the one you mapped in Settings › Crew; Crew never guesses a tier from a model name. Engines that can’t take work (not signed in, not installed) are listed, dimmed, so nothing seems missing, and choosing one says why it can’t. The engines’ own subagents come after, under their own heading, so a tag for an engine and a mention of a subagent never collide. Enter or Tab inserts the tag; Esc closes the list.",
       stage(twin(tcol(BASE_TL, 'Build the API with @' + CUR), menu('<div class="mh2">Engines</div>' + ENGINES + SUBAG))))

MODELS = ('<div class="mh2">Models for @codex</div>'
          + mrow("flow", "sol", "GPT-5.5", "Lead tier · effort medium", on=True)
          + mrow("flow", "terra", "GPT-5.5", "Builder tier · effort medium")
          + mrow("flow", "luna", "GPT-5.5", "Scout tier · effort medium")
          + '<div class="t7note">Press Esc to keep @codex with no model. Then Crew picks the tier. Effort stays medium.</div>')
add_in(TG, "tag-suggest-model", "Typing @codex/: models",
       "A slash after an engine lists its models, each with the tier it fills. @claude/sonnet and @codex/sol are the same thing as choosing the model in the picker, for this one task. Effort stays medium; a tag never raises it.",
       stage(twin(tcol(BASE_TL, 'Write the CLI with @codex/' + CUR), menu(MODELS, w=380))))

ROLES = ('<div class="mh2">Role for @codex</div>'
         + mrow("diff", "build", "default", "No role means builder", on=True)
         + mrow("search", "review", "Code review lane", "Read-only checkout")
         + mrow("shield", "security", "Security review lane", "Lead tier, always")
         + mrow("check2", "test", "Checks", "Writes and runs tests")
         + '<div class="mh2">Other reviewer lanes</div>'
         + mrow("eye", "accessibility", "lane", "Read-only checkout")
         + mrow("clock", "performance", "lane", "Read-only checkout"))
add_in(TG, "tag-suggest-role", "Typing @codex followed by a space: roles and lanes",
       "After an engine and a space, the list offers a role or a reviewer lane. @codex review and @claude security send the tag to that lane, as its own run on a read-only checkout. With no role the tag means builder. A tag can’t move the Security review below the lead tier, so the list says “Lead tier, always”.",
       stage(twin(tcol(BASE_TL, 'Have @codex ' + CUR), menu(ROLES, w=380))))

NOMATCH = ('<div class="mh2">Engines and subagents</div><div class="t7note" style="padding:8px 9px 10px;color:var(--t2);font-size:12.5px">No engine or subagent is called “zed”.</div>'
           '<div class="msep"></div>' + mrow("plus", "Add an engine", "Settings › Providers", "Opens Settings"))
add_in(TG, "tag-suggest-empty", "Typing @: nothing matches",
       "When nothing matches, the list says so and offers to add an engine in Settings › Providers. It never guesses a different engine for what was typed.",
       stage(twin(tcol(BASE_TL, 'Ask @zed' + CUR), menu(NOMATCH, w=360))))

UNMAPPED = ('<div class="mh2">Engines</div>' + mrow("flow", "Claude Code", "@claude", "Signed in · lead, builder, scout")
            + mrow("flow", "Codex", "@codex", "Signed in · lead, builder, scout")
            + mrow("flow", "OpenCode", "@opencode", "Signed in · Builder · mapped by you")
            + mrow("flow", "Cursor", "@cursor", "Signed in · Builder · not mapped", on=True)
            + '<div class="t7note">Cursor has no tier yet, so it shows as Builder · not mapped. <u>Map it in Settings › Crew</u>. Crew never guesses a tier from the model name.</div>')
add_in(TG, "tag-suggest-unmapped", "Typing @: an engine with no tier mapped",
       "An engine that connects over ACP and that you haven’t mapped shows “Builder · not mapped”, with a link to Settings › Crew where the tier is set. The tag still works: Crew treats the engine as Builder until it is mapped. Crew never reads a tier from the model’s name.",
       stage(twin(tcol(BASE_TL, 'Update the docs with @cursor' + CUR), menu(UNMAPPED, w=500))))

# ------------------------------------------------------------------ chips
SENT1 = BASE_TL + f'<div class="you">{tg("codex")} run the CLI tests and tell me what fails.</div><div class="say">Assigned to Codex by you. It is signed in and can take it. I’ll show the route on the task.</div>'
add_in(TG, "tag-chip", "The tag chip in a message",
       "A tag turns into a chip when it matches an installed engine: in the composer as you type, and in the message once it is sent. The chip is plain: engine handle, nothing else. It is a link to that engine’s row in the Crew map.",
       stage(twin(tcol(SENT1, f'{tg("claude")} update the docs for the new redirect rule{CUR}'))))

SENT2 = BASE_TL + f'<div class="you">{tg("claude", "sonnet")} build the API.</div><div class="say">Assigned to Claude Code · Sonnet 5.5 by you. Effort stays medium.</div>'
add_in(TG, "tag-chip-model", "The chip with a model",
       "With a model after the slash the chip shows both, the model in a lighter weight: @claude/sonnet, @codex/sol. The model is for this task only; it doesn’t change the picker for the thread. Effort stays medium.",
       stage(twin(tcol(SENT2, f'{tg("codex", "terra")} write the CLI{CUR}'))))

SENT3 = BASE_TL + f'<div class="you">{tg("codex", role="review")} look at the redirect change.</div><div class="say">Assigned to Codex · GPT-5.5 as a code reviewer by you. It runs on a read-only checkout and is given the diff, the brief’s purpose and the check results, not the author’s transcript.</div>'
add_in(TG, "tag-chip-role", "The chip with a role",
       "A role or lane after the engine is a second part of the chip, set apart by a divider: @codex review, @claude security. The tag goes to that reviewer lane. With no role it means builder.",
       stage(twin(tcol(SENT3, f'{tg("claude", role="security")} check the redirect for open redirects{CUR}'))))

mini = lambda title, eng, model, who: card("implement", title, eng, model, (0, 2, 0), "now", lease="", extra=f'<div class="t7l" style="flex-wrap:wrap">{who}<span style="flex-basis:100%">Assigned by you</span></div>')
SENT4 = (BASE_TL + f'<div class="you">{tg("claude")} build the API, {tg("codex")} the CLI.</div><div class="say">Two tags, so I split this into two tasks. Each goes where you said.</div>'
         '<div class="t7w" style="align-items:stretch">'
         + f'<div style="width:240px">{mini("Build the API", "Claude Code", "Sonnet 5.5 · Medium", tg("claude"))}</div>'
         + f'<div style="width:240px">{mini("Write the CLI", "Codex", "GPT-5.5 · Medium", tg("codex"))}</div></div>')
add_in(TG, "tag-multi", "Several tags in one message split the work",
       "Each tag takes the part of the message that follows it. The lead splits it into one task per tag and says so, and each task keeps “Assigned by you” with its tag. The tasks run in parallel unless one needs the other’s files, in which case the lead sequences them and says so.",
       stage(twin(tcol(SENT4, '<span style="color:var(--t3)">Ask anything, @ to tag an engine, / for commands</span>'))))

SEQ_Q = card("test", "Write the CLI tests", "Codex", "GPT-5.5 · Medium", (0, 2, 0), "now", cls="queued", lease="auth/redirect.ts", extra=f'<div class="t7l" style="flex-wrap:wrap">{tg("codex")}<span class="t7aft">After @claude</span><span style="flex-basis:100%">Assigned by you</span></div>')
SEQ_R = card("implement", "Build the API", "Claude Code", "Sonnet 5.5 · Medium", (1, 3, 0), "now", lease="auth/redirect.ts", extra=f'<div class="t7l" style="flex-wrap:wrap">{tg("claude")}<span style="flex-basis:100%">Assigned by you</span></div>')
SENT5 = (BASE_TL + f'<div class="you">{tg("claude")} build the API, {tg("codex")} write the CLI tests for it.</div>'
         '<div class="say">Two tags, so I made two tasks. The CLI tests need auth/redirect.ts, which Claude Code is changing, so Codex starts after it finishes. I’ve put them in that order; you can change it.</div>'
         '<div class="t7w" style="align-items:stretch">'
         + f'<div style="width:240px">{SEQ_R}</div>'
         + f'<div style="width:240px">{SEQ_Q}</div></div>')
add_in(TG, "tag-multi-sequenced", "Several tags that depend on each other run in order",
       "Tags run in parallel unless their file leases or their dependencies overlap. When they do, the router puts them in order and the card shows “After @claude”, so the wait is explained. Here the CLI tests need a file the API task holds a lease on. The lead says so in the thread, and the person can change the order or drop the dependency.",
       stage(twin(tcol(SENT5, PH))))

# ------------------------------------------------------------------ a tag that fails the filters
def refusal(msg, say, btns, sub=""):
    return (BASE_TL + f'<div class="you">{msg}</div><div class="say">{say}</div>'
            + f'<div class="cwbn amber" style="margin:0">{ic("alert")}<span><b>Needs you.</b> {sub}</span><span class="acts">{btns}</span></div>')


F1 = refusal(f'{tg("cursor", warn=True)} update the login docs.',
             "Cursor isn’t installed on this computer, so I haven’t started this task. I haven’t given it to another engine either.",
             btn("Install Cursor") + btn("Let Crew pick", "ghost") + btn("Drop the tag", "ghost"), "Nothing has started.")
add_in(TG, "tag-failed-notinstalled", "A tag for an engine that isn’t installed",
       "A tag still has to pass the same filters as everything Crew routes: installed, signed in, compatible. If it fails, the chip turns amber, the lead says why in plain words and says what it did not do, and the task waits under Needs you. It never swaps to a different engine on its own. The choices are to fix the engine, to let Crew pick, or to drop the tag.",
       stage(twin(tcol(F1, PH))))

F2 = refusal(f'{tg("codex", role="review", warn=True)} look at the redirect change.',
             "Codex isn’t signed in, so I haven’t started this review, and I haven’t moved it to another engine.",
             btn("Sign in to Codex") + btn("Let Crew pick the reviewer", "ghost") + btn("Drop the tag", "ghost"), "The review is waiting.")
add_in(TG, "tag-failed-signedout", "A tag for an engine that isn’t signed in",
       "The same rule for a tag that names an engine that isn’t signed in. The lead says so, names the task that is waiting, and puts Sign in at the front of the choices. The tagged review stays where it is, in Flow, as a waiting lane; Crew doesn’t start another reviewer to fill the gap.",
       stage(twin(tcol(F2, PH))))

F3 = refusal(f'{tg("cursor", warn=True)} update the login docs.',
             "Cursor is offline, so I haven’t started this task, and I haven’t given it to another engine. Your other tasks keep running.",
             btn("Wait until it’s back") + btn("Pick another engine", "ghost") + btn("Drop the tag", "ghost"), "The task is waiting. Nothing else is blocked.")
add_in(TG, "tag-failed-offline", "A tag for an engine that is offline",
       "An engine that is offline gets the same refusal as one that isn’t signed in, with the reason “Cursor is offline”. The chip turns amber, the lead says what it did not do, and the task goes to Needs you with two choices: Wait until it’s back, or Pick another engine. It never blocks the other tasks, and Crew doesn’t switch engines on its own. When the engine comes back the task starts by itself, as long as you chose to wait.",
       stage(twin(tcol(F3, PH))))

RS = [("Not installed", "Cursor isn’t installed on this computer, so I haven’t started the task or given it to another engine.", "Install it, or let Crew pick."),
      ("Not signed in", "Codex isn’t signed in, so I haven’t started the task or moved it to another engine.", "Sign in, or let Crew pick."),
      ("Limited support", "OpenCode can only read in this mode, so it can’t take a task that edits files. I haven’t started it or moved it.", "Pick an engine that can write, or change the mode."),
      ("Offline", "Cursor is offline, so I haven’t started the task or moved it to another engine. Your other tasks keep running.", "Wait until it’s back, or pick another engine.")]
RSX = "".join(f'<div class="t7x"><div class="t7l">{tg("cursor" if i in (0, 3) else "codex" if i == 1 else "opencode", warn=True)}<span>{a}</span></div><p>{b}</p><p style="color:var(--t3)">{c}</p></div>' for i, (a, b, c) in enumerate(RS))
add_in(TG, "tag-failed-reasons", "Every reason a tag can fail",
       "Four reasons a tag can fail (not installed, not signed in, limited support, offline), with what the lead says. Each starts with what is wrong, says that nothing was started and that no other engine was used, and ends with what the person can do. The wording stays the same in the thread, in the Needs you inbox and in a notification.",
       stage(twin(tcol(BASE_TL + f'<div class="t7r">{RSX}</div>', PH))))

# ------------------------------------------------------------------ route card
rt_left = ('<div class="col"><div class="fbx" style="box-shadow:inset 0 0 0 1.5px var(--t3)"><h6>Chosen: Codex · GPT-5.5 · Medium ' + preview() + '</h6>'
           '<p style="color:var(--t2)">Assigned by you (@codex). Crew still checked the filters, and Codex passed all of them: installed, signed in, compatible with this kind of task.</p></div>'
           '<div class="fbx"><h6>The task, as Crew read it</h6><div class="fkv"><span>Kind</span><b>test</b><span>Touches</span><b>auth/*.test.ts</b><span>Needs</span><b>write access, a worktree, a lease</b><span>Tag</span><b>@codex, in the message at 14:12</b></div></div></div>')
rt_right = ('<div class="col"><h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">The other engines</h5>'
            + rej("x", "Claude Code · Sonnet 5.5", "Not considered: you chose the engine", False)
            + rej("x", "OpenCode · DeepSeek V4", "Not considered: you chose the engine", False)
            + '<div class="fbx"><h6>What happens if Codex goes offline</h6><p>The task moves to Needs you and says so. Crew doesn’t pick another engine for a task you assigned.</p></div></div>')
rt_acts = '<div style="display:flex;gap:8px;padding:0 20px 14px"><span class="ghost">Change the tag</span><span class="ghost">Let Crew pick instead</span><span class="ghost">Re-route</span></div>'
add_in(TG, "tag-route", "Route card: assigned by you",
       "A task you tagged has a Route card too. It reads “Assigned by you (@codex)”, says Crew still checked the filters and that the engine passed, and lists the other engines as not considered because you chose. It says what happens if the engine goes offline, and lets you change the tag or hand the choice back to Crew. A tag never carries a pass rate, because Crew didn’t choose on one.",
       stage(window(f'<div class="cwpg"><div class="flcr"><span style="color:var(--t3)">Board</span>{ic("right")}<span style="color:var(--t3)">Run the CLI tests</span>{ic("right")}<b>Route</b></div>'
                    f'<div style="padding:12px 20px 0"><div class="frh"><b>Why Codex was picked</b>{preview()}</div></div><div class="rtc">{rt_left}{rt_right}</div>{rt_acts}</div>', collapsed=True, crew_n="4")))

# ------------------------------------------------------------------ flow and board
FN_ROUTE = fnode("Route", "By you", "passed", "Assigned", rd="@codex")
FN_BUILD = fnode("Build", "Codex · GPT-5.5", "passed", "Done", rd="@codex")
FN_CR = fnode("Correctness", "Claude Code · Opus 5.5", "passed", "No findings", rd="@claude review")
FN_SEC = fnode("Security", "Claude Code · Opus 5.5 · Lead", "running", "Reviewing", rd="@claude security")
add_in(TG, "tag-flow", "The tag on Flow nodes",
       "On Flow a tagged stage carries its tag in the corner of the node: the Route node says “Assigned” and “By you” and shows the engine tag, and a tagged reviewer lane shows its role. An untagged stage shows nothing there, so a tag is easy to tell from Crew’s own choice. Here the person tagged Codex to build and Claude Code to review and to do the Security review.",
       stage(fwin(flow_crumb("Run the CLI tests") + graph([[BRIEF], [FN_ROUTE], [FN_BUILD], [CHECKS], [FN_CR], [FN_SEC], [FIND], [pend("PR review")], [YOU_W]], G_MID, M=192, height=322) + key_row(), task_sub="Task: Run the CLI tests")))

tagline = lambda who: f'<div class="t7l" style="flex-wrap:wrap">{who}<span style="flex-basis:100%">Assigned by you</span></div>'
bd_run = [card("implement", "Build the API", "Claude Code", "Sonnet 5.5 · Medium", (1, 3, 0), "now", lease="api/*.ts", extra=tagline(tg("claude", "sonnet"))),
          card("implement", "Write the CLI", "Codex", "GPT-5.5 · Medium", (0, 2, 0), "now", lease="cli/*.ts", extra=tagline(tg("codex")))]
bd_ver = [card("review", "Look at the redirect change", "Codex", "GPT-5.5 · Medium", (1, 2, 0), "now", lease="read only", extra=tagline(tg("codex", role="review")))]
bd_need = [card("docs", "Update the login docs", "Cursor", "Not signed in", None, "1m ago", cls="needs", note="Cursor isn’t signed in. Nothing has started.", extra=tagline(tg("cursor", warn=True)),
                acts='<div style="display:flex;gap:6px;flex-wrap:wrap"><span class="btn" style="height:24px;font-size:12px">Sign in</span><span class="ghost" style="height:24px;font-size:12px">Crew picks</span></div>')]
add_in(TG, "tag-board", "The tag on Taskboard cards",
       "A task card shows the tag the person used and the words “Assigned by you”, under its checks. A task that waits for another shows “After @claude” in Queued, so the wait is explained. A card whose tagged engine can’t take it sits in Needs you with the chip in amber and the reason, never in Running under another engine. The usual card actions still work, and Reassign engine replaces the tag.",
       stage(window(page("Board", f'<div class="cwboard">{col("Queued", "queued", [SEQ_Q])}{col("Routed", "routed", [])}{col("Running", "running", bd_run)}{col("Verifying", "verifying", bd_ver)}{col("Needs you", "needs", bd_need, amber=True)}{rail("Passed", 3, "passed")}{rail("Stopped · Cancelled", 2, "stopped")}</div>', inbox=4), crew_n="4")))

# ------------------------------------------------------------------ same engine
tag_same_dr = drawer("Code review · Same engine as author",
                     f'<div style="display:flex;gap:6px;flex-wrap:wrap">{sp("running", "Reviewing · 1m 10s")}<span class="fbadge sep">{ic("shield")}Separate run</span><span class="fbadge" style="box-shadow:inset 0 0 0 1px var(--amber-line);color:var(--amber-text);background:var(--amber-bg)">Same engine as author</span></div>',
                     '<div class="fbx"><div class="fkv"><span>Tag</span><b>@claude review, from you at 14:20</b><span>Engine</span><b>Claude Code · Opus 5.5 · lead tier</b><span>Author</span><b>Claude Code · Sonnet 5.5</b><span>Checkout</span><b>Read-only at a41c9e2</b></div></div>'
                     '<div class="fbx"><h6>You tagged the author’s own engine</h6><p>That is allowed. The review runs as its own separate run with no shared transcript, and the badge stays on the lane and in the PR proof. It is weaker evidence than a different engine, and the proof says so. The task’s risk stays where it is.</p></div>'
                     '<div class="fbx"><h6>In the PR proof</h6><p style="color:var(--t2)">Code review · Claude Code (same engine as author) · tagged by you · 0 confirmed findings</p></div>',
                     btn("Add a reviewer on another engine") + btn("Open the run", "ghost"))
FN_SAME = fnode("Correctness", "Claude Code · Opus 5.5", "running", "Reviewing", "sel", rd="Same engine")
add_in(TG, "tag-same-engine", "A tagged reviewer on the author’s engine",
       "Tagging the author’s own engine as a reviewer is allowed, and it is badged “Same engine as author” on the lane, on the Flow node and in the PR proof, so it is never mistaken for an independent review. A tag is an explicit choice, so Crew allows it without asking again; the cross-vendor default still applies to reviewers Crew picks. A same-engine code review is badged but doesn’t raise the task’s risk; a same-engine Security review does (see the next frame). A tag never moves a Security review below the lead tier.",
       stage(fwin(flow_crumb() + graph([[BRIEF], [ROUTE], [BUILD], [CHECKS], [FN_SAME], [SEC], [FIND], [pend("PR review")], [YOU_W]], G_MID, M=192, height=322) + key_row(), extra=tag_same_dr)))

FN_SAME_SEC = fnode("Security", "Claude Code · Opus 5.5 · Lead", "running", "Reviewing", "sel", rd="Same engine")
tag_sec_dr = drawer("Security · Same engine as author",
                    f'<div style="display:flex;gap:6px;flex-wrap:wrap">{sp("running", "Reviewing · 0m 52s")}<span class="fbadge sep">{ic("shield")}Separate run</span><span class="fbadge" style="box-shadow:inset 0 0 0 1px var(--amber-line);color:var(--amber-text);background:var(--amber-bg)">Same engine as author</span><span class="rtag hi">High risk</span></div>',
                    '<div class="fbx"><div class="fkv"><span>Tag</span><b>@claude security, from you at 14:20</b><span>Engine</span><b>Claude Code · Opus 5.5 · lead tier</b><span>Author</span><b>Claude Code · Sonnet 5.5</b><span>Checkout</span><b>Read-only at a41c9e2</b></div></div>'
                    '<div class="fbx"><h6>Why the task is now High risk</h6><div class="fkv"><span>Medium</span><b>auth/redirect.ts, 2 files · +18 −4, 84% covered</b><span>Raised</span><b>The Security review ran on the author’s engine</b></div>'
                    '<p style="margin:6px 0 0">You may tag the author’s own engine for a Security review, and Crew allows it at the lead tier, as its own run. It is weaker evidence than a different vendor, so the task was raised from Medium to High.</p></div>'
                    '<div class="fbx"><h6>What that means</h6><p>Under Full it still merges by itself and sits at the top of your Review queue within 4 hours. Under On it waits for you before the merge. The badge stays on the lane and in the PR proof.</p></div>',
                    btn("Sign in to another engine") + btn("Open the run", "ghost"))
add_in(TG, "tag-same-engine-security", "A Security review you tagged on the author’s engine",
       "Tagging the author’s own engine for the Security review is allowed, with the “Same engine as author” badge, and it raises the task to High risk because the evidence is weaker. A same-engine code review is badged too but leaves the risk alone. The drawer says why the tier went up, and what it means under Full (merges by itself, top of the Review queue, review within 4 hours) and under On (waits for you before the merge). Crew still never lets a tag move the Security review below the lead tier.",
       stage(fwin(flow_crumb(extra=f' {rk("High")} <span class="rtag hi" style="margin-left:4px">Raised from Medium</span>') + graph([[BRIEF], [ROUTE], [BUILD], [CHECKS], [CR_CORR], [FN_SAME_SEC], [FIND], [pend("PR review")], [YOU_W]], G_MID, M=192, height=322) + key_row(), extra=tag_sec_dr)))

# ------------------------------------------------------------------ narrow
NARROW_MENU = menu('<div class="mh2">Engines</div>' + mrow("flow", "Claude Code", "@claude", "Signed in", on=True) + mrow("flow", "Codex", "@codex", "Signed in")
                   + mrow("flow", "OpenCode", "@opencode", "Signed in") + mrow("lock", "Cursor", "@cursor", "Not signed in", dis=True) + '<div class="msep"></div><div class="mh2">Subagents in this thread</div>'
                   + mrow("cpu", "explorer", "@explorer", "running"), w=300, left=14, bottom=116)
add_in(TG, "tag-narrow", "Tags in a narrow window (640 px)",
       "In a narrow window the suggestion list is 300 px wide and shows the engine and its sign-in state; the tiers move to the engine’s row in Settings › Crew. The chip, the refusal and the Route card keep their wording.",
       stage(twin(tcol(BASE_TL, 'Build the API with @' + CUR), NARROW_MENU, w=640, collapsed=True)))

NB = ('<div style="padding:8px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0">'
      + mini_card("implement", "Build the API", "Claude Code · Sonnet 5.5", (1, 3, 0), last="now", extra=tagline(tg("claude", "sonnet")))
      + mini_card("review", "Update the login docs", "Cursor · not signed in", (0, 2, 0), last="1m ago", cls="needs", extra=tagline(tg("cursor", warn=True))) + '</div>')
add_in(TG, "tag-narrow-panel", "Tags on cards in a 320 px panel",
       "In the panel a card keeps its tag line under the engine, and a card whose tag can’t be honoured sits in amber with the chip in amber. The actions are in the card’s ⋯ menu. The Crew view tabs follow the panel tab rule: those that don’t fit go into a ⋯ menu, and the active tab is always visible.",
       stage(thread_win(panel_crew(NB, width=320, active="Board"))))

add_in("1. Where Crew lives", "crew-panel-tabs-overflow", "Crew side panel at 320 px: tabs that don’t fit go into a menu",
       "At the panel’s minimum width of 320 px the seven Crew views don’t all fit. The tabs that fit stay as they are, the rest go into a ⋯ menu at the end, and the active tab is always visible: a view chosen from the menu takes the last visible slot. The same rule as the panel’s own tab strip: slots = floor((width − 2 border − 16 padding − 58 end buttons) ÷ 34) for that strip; here each tab is measured, with room kept for the ⋯ slot. At 380 px and wider all seven fit.",
       stage(thread_win(panel_crew(nar_rep, width=320, active="Report", menu_open=True))))

# ------------------------------------------------------------------ decisions: a short section on tagging
_old = [s for s in SECTIONS if s[1] == "crew-decisions"][0]
_add = ('<div class="bx wide"><h5>Assigning work by hand: @ tags</h5><ul>'
        '<li><b>Forms:</b> <span class="num">@claude</span>, <span class="num">@codex</span>, <span class="num">@opencode</span> or any installed engine’s id; <span class="num">@claude/sonnet</span> or <span class="num">@codex/sol</span> for a model; <span class="num">@codex review</span> or <span class="num">@claude security</span> for a role or reviewer lane. With no role a tag means builder. Several tags in one message split the work, one task per tag.</li>'
        '<li><b>Suggestions:</b> typing @ lists engines first, with their sign-in state and tiers, and then the engines’ own subagents under their own heading, so the two never collide.</li>'
        '<li><b>Rules:</b> a tag passes the same filters as everything else (installed, signed in, compatible). If it fails, the lead says why and what it did not do, and never swaps engines on its own. Effort stays medium. A tag can’t move a Security review below the lead tier. Tagging the author’s own engine as a reviewer is allowed and badged “Same engine as author”; a same-engine Security review also raises the task to High risk, a code review doesn’t.</li><li><b>Tiers and waiting:</b> an ACP engine shows the tier you mapped in Settings › Crew, or “Builder · not mapped”; Crew never guesses a tier from a model name. A tag for an offline engine is refused like one that isn’t signed in, and the task waits under Needs you. Several tags run in parallel unless their leases or dependencies overlap; then the router orders them and the card shows “After @claude”.</li>'
        '<li><b>Shown as:</b> a chip in the message, “Assigned by you (@codex)” on the Route card, and the tag on Flow nodes and Taskboard cards.</li></ul></div>')
_html = _old[4].replace('<div class="bx wide"><h5>Example data</h5>', _add + '<div class="bx wide"><h5>Example data</h5>', 1)
SECTIONS[SECTIONS.index(_old)] = (_old[0], _old[1], _old[2], _old[3], _html)
