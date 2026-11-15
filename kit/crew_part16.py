"""Orbyn Crew part 16 (slice 4m, U5): the independent oracle.

Executed by crew.py (exec in its namespace, after crew_part15.py) so it reuses settings_win(), stage(), cwin(), ccrumb(), window(), page(), rwin(), claim(), rhead(), tmeta(), chip(), sp(), btn(), srow(), mk(),
sub_nav(), dash_win(), t10head(), t10tile(), ic(), preview(), thread_win(), panel_crew(), add_in(), patch(), bn15(), c15card(), tl(), DET_HEAD-style heads from part 14, RUNAS_UI and the part 14 and 15 classes (t14*, t15*).
Idempotent: crew.py rewrites the page. No new CSS: every piece reuses the t10, t14 and t15 classes, so the page head is unchanged.
Colour rules: ink for the interface, amber only for needs-you, red only for failed, blue only while work runs. A gate that cannot be measured is neutral ("Not measured"): nothing failed and nothing needs the person.
Copy: Preview where specified, no invented numbers (everything here is Sample or Proposed), "Not measured" where nothing is measured, no "first" or "only" claims, no progress bars, no dollar figures.

What U5 is, as drawn here (plan.md: "The answer key and its tests are written by an engine other than the builder and blind to the implementation, then validated with a mutation test: a test that kills no mutants isn't an oracle";
slice 4m: "The author engine differs from the builder; a suite that kills no mutants fails the gate; an unsupported language shows Not measured"; honest limits: "U5's benefit is unmeasured, so we test it on real repos before claiming it.
Mutation tools exist per language (for example cargo-mutants for Rust, Stryker for TypeScript, mutmut for Python), and other languages show Not measured"):
  independent  the answer key (the checks that decide pass or fail) is written by an engine other than the one that builds the task, on another vendor when one is signed in. With no other engine, Crew asks you.
  blind        the author sees the brief and the contract facts. It does not see the builder's code, notes, messages or worktree, and the builder never sees the key (as in every Crew task).
  mutation     the gate makes small deliberate breaks in the changed code (mutants) with the language's mutation tool and runs the key's checks on each. A mutant a check catches is killed; one no check catches survives.
  gate         the gate fails when the suite kills no mutants: such a suite is not an oracle. Survivors are listed so the person can see what the checks don't cover. A failed gate sends the key back to its author
               to be strengthened (2 rounds, Proposed); after that the person decides.
  not measured an unsupported language, or a tool that is not installed, shows Not measured. The key is still independent, but it is labelled "Not validated".
  claims       Crew makes no claim that an independent key finds more bugs. The dashboard counts how keys were used and how many escapes followed, and says the sample is too small to compare.
Story (all Sample): task "Add a rate limit to the login route", built by Codex · GPT-5.5; the key is written by Claude Code · Sonnet 5.5 (another engine, another vendor); TypeScript, so Stryker; 18 mutants in auth/rate-limit.ts
and auth/login.ts; the suite kills 15 and 3 survive. Over 60 days: 38 merges, 24 with an independent key, 14 without.
"""

G16 = "28. Independent oracle"
SAMPLE16 = ("Sample: engines, tasks, mutants, files and counts are examples. The gate rule, the number of rounds and the scope are Proposed: Engineering sets the real ones.")
TASK16 = "Add a rate limit to the login route"
BLD16 = "Codex · GPT-5.5"
AUT16 = "Claude Code · Sonnet 5.5"
WIN16 = "last 60 days"
ASOF16 = "Sat 7 Nov 2026, 17:00"

KEY_CHECKS16 = [  # (name, where, mutants this check killed)
    ("Five failed logins in a minute lock the route for the rest of the minute", "tests/auth/limit.test.ts", 7),
    ("The sixth request in a minute gets 429 with a Retry-After header", "tests/auth/limit.test.ts", 6),
    ("The count starts again after the minute", "tests/auth/limit.test.ts", 3),
    ("A different address is not limited", "tests/auth/limit.test.ts", 2),
    ("A successful login does not use up the limit", "tests/auth/limit.test.ts", 2),
    ("The limit headers are on every response", "tests/auth/headers.test.ts", 0),
]
SURV16 = [  # (id, where, change, why)
    ("m7", "auth/rate-limit.ts:41", "count > limit  →  count >= limit", "No check sends exactly five requests, so the edge of the limit is not tested."),
    ("m12", "auth/rate-limit.ts:58", "resetAt = now + 60_000  →  removed", "The “starts again” check waits out the minute with a fake clock that the mutant does not touch."),
    ("m16", "auth/login.ts:33", "Retry-After: 60  →  Retry-After: 61", "The check asserts that the header is there, not its value."),
]
assert sum(1 for c in KEY_CHECKS16) == 6 and len(SURV16) == 3
KILLED16, TOTAL16 = 15, 18
assert TOTAL16 - KILLED16 == len(SURV16)


def crumb16(last, parts=None):
    return ccrumb(list(parts or ("All tasks", TASK16, "Report")), last)


def k_head(title="Answer key", chips="", acts=None):
    a = acts if acts is not None else '<span class="ghost">Open the brief</span><span class="ghost">Add a check</span>'
    return f'<div class="t10hd"><b>{title}</b>{chips}<span class="t10sp">{a}</span></div>'


def k_win(body, style="", inbox=4):
    return rwin(body, inbox=inbox, style=style)


def tlx(rows, title="Timeline"):
    out = ""
    for t, icon, ti, small, am in rows:
        out += f'<div class="{"am" if am else ""}"><span class="t">{t}</span>{ic(icon)}<span><b>{ti}</b><small>{small}</small></span></div>'
    return f'<div class="t14tl"><div class="h"><b style="color:var(--t1)">{title}</b><span style="color:var(--t3)">Sat 7 Nov, as of 13:30</span></div>{out}</div>'


def fbx(title, rows, extra=""):
    kv = "".join(f"<span>{k}</span><b>{v}</b>" for k, v in rows)
    return f'<div class="fbx"><h6>{title}</h6><div class="fkv">{kv}</div>{extra}</div>'


def checks_table(rows=None, killed_col=True):
    rows = rows or KEY_CHECKS16
    cells = [(f"<b>{n}</b><small>{w}</small>", f"<b>{k}</b><small>mutants killed</small>" if k else "<b>0</b><small>kills no mutant on its own</small>") for n, w, k in rows]
    return tmeta(cells, ["Check written by the author", "In this run"], "minmax(0,2.2fr) minmax(0,1fr)")


def surv_table():
    return tmeta([(f"<b>{i}</b>", f"<b>{w}</b>", f'<span class="t14code" style="padding:2px 6px;display:inline-block">{c}</span>', f"<small style='font-size:12px;color:var(--t2)'>{y}</small>") for i, w, c, y in SURV16],
                 ["Mutant", "Where", "What was changed", "What no check covers"], "70px minmax(0,1.1fr) minmax(0,1.5fr) minmax(0,2fr)")


def gate_tiles(killed, total, state, tool="Stryker · TypeScript", nchecks="6 checks", where="tests/auth/limit.test.ts · tests/auth/headers.test.ts"):
    return (f'<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
            + t10tile("Author", AUT16, f"Builder: {BLD16}", "Another engine, another vendor · saw the brief and the contract facts, not the code")
            + t10tile("Answer key", nchecks, "written before the builder finished", where)
            + t10tile("Mutation gate", state, tool, f"{killed} of {total} mutants killed" if total else "") + '</div>')


# ---------------------------------------------------------------- 1. settings: the policy
LANG_TABLE16 = ('<div class="t15plan" style="grid-template-columns:minmax(0,1fr) minmax(0,1.3fr) minmax(0,1.2fr)"><div class="h">Language</div><div class="h">Mutation tool</div><div class="h">In this project</div>'
                '<div>Rust</div><div>cargo-mutants</div><div>Not installed</div>'
                '<div>TypeScript</div><div>Stryker</div><div>Installed · 8.6</div>'
                '<div>Python</div><div>mutmut</div><div>Not used in this project</div>'
                '<div>Any other language</div><div>None Crew supports yet</div><div>Shows Not measured</div></div>')
SET16 = (srow("Who writes the answer key", "An engine other than the one that builds the task, on another vendor when one is signed in. The author never sees the builder’s code, notes, messages or worktree. With no other engine, Crew asks you.", "Another engine · Auto", ro=False)
         + srow("What the author is given", "The brief and the contract facts. Not given to the author: the diff, the builder’s notes and messages, its worktree. The builder is never given the key, as in every Crew task.", "Brief and contract facts")
         + srow("Mutation gate", "Crew makes small deliberate breaks in the changed code and runs the key on each. A key that kills no mutants isn’t an oracle, so it fails the gate and the task doesn’t pass on it.", "On · Proposed", ro=False)
         + srow("If the gate fails", "The key goes back to its author to be strengthened. After the last round Crew asks you.", "2 rounds · Proposed", ro=False)
         + srow("Which tasks", "Tasks that change code and have a check to write. Documentation-only tasks have no mutants and are skipped.", "Tasks that change code · Proposed", ro=False))
SET16_BODY = (f'<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Independent oracle{preview()}</h3>'
              '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">A check written by the engine that built the change can pass because both made the same mistake. An independent key is written by a different engine, and a mutation gate shows whether its checks can catch a break at all.</p>'
              f'<div class="cwdlgx">{SET16}</div>'
              '<div class="fbx"><h6>What Crew doesn’t claim</h6><p>Crew doesn’t claim that an independent key finds more bugs. The benefit is not measured yet, so the Dashboard counts how keys were used and how many escapes followed, and says when the sample is too small to compare.</p></div>'
              f'<div class="t13row">{mk("Sample data")}{mk("Proposed: Engineering sets the real values")}</div>' + RUNAS_UI)
add_in(G16, "oracle-settings", "Settings › Crew › Independent oracle",
       "Where a person sees how the answer key is made independent: it is written by an engine other than the builder (another vendor when one is signed in), it is given only the brief and the contract facts and never the builder’s code, "
       "and a mutation gate runs it against small deliberate breaks. A key that kills no mutants fails the gate. A failed gate goes back to the author for 2 rounds (Proposed), then to the person. The page says what Crew doesn’t claim: that an independent key finds more bugs. " + SAMPLE16,
       stage(settings_win(SET16_BODY, 840)))

# ---------------------------------------------------------------- 2. languages and tools
LANG16_BODY = (f'<h3 style="margin:0;font-size:16px;font-weight:500;color:var(--t1)">Crew › Independent oracle › Mutation tools{preview()}</h3>'
               '<p style="margin:0;color:var(--t3);font-size:12.5px;line-height:1.5">The mutation gate uses the tool of the project’s language. Crew runs a tool that is installed in the project and doesn’t install one for you. A language with no tool, or a tool that isn’t installed, shows Not measured.</p>'
               + LANG_TABLE16
               + '<div class="fbx"><h6>Install cargo-mutants for this project</h6><p>The Rust crates in orbyn-engine have no mutation tool yet. Run this in the project, then choose Check again. Crew doesn’t run it for you.</p>'
                 '<div class="t14code">cargo install cargo-mutants</div><div style="display:flex;gap:8px;margin-top:6px"><span class="ghost">Copy the command</span><span class="btn">Check again</span></div></div>'
               + '<div class="fbx"><h6>Until then</h6><p>A Rust task still gets an answer key written by another engine. The gate says Not measured, and the key is labelled “Not validated”, wherever it is shown.</p></div>'
               f'<div class="t13row">{mk("Sample data")}{mk("Proposed: Engineering sets the real values")}</div>')
add_in(G16, "oracle-languages", "Settings › Crew › Independent oracle: mutation tools by language",
       "A table of what the gate can use in this project: Rust with cargo-mutants (not installed), TypeScript with Stryker (installed), Python with mutmut (not used here), and any other language with none (Not measured). "
       "Crew runs a tool that is installed and doesn’t install one: the page shows the command to copy and a Check again button. Until a tool is there the gate shows Not measured and the key is labelled “Not validated”. " + SAMPLE16,
       stage(settings_win(LANG16_BODY, 800)))

# ---------------------------------------------------------------- 3. the task report, with the answer key beside the claims
CL16 = (claim("ok", "Five failed logins in one minute lock the route for the rest of the minute.", f"Answer key check 1 · {AUT16} · exit 0 · 5d2e1a8")
        + claim("ok", "The sixth request in a minute gets 429 with a Retry-After header.", f"Answer key check 2 · {AUT16} · exit 0 · 5d2e1a8")
        + claim("ok", "A different address is not limited.", f"Answer key check 4 · {AUT16} · exit 0 · 5d2e1a8")
        + claim("ok", "The change touches just auth/login.ts, auth/rate-limit.ts and their tests.", "File scope · 3 files, all leased · 5d2e1a8")
        + claim("unv", "The limit doesn’t slow down a normal login.", "", "No check backs this. It is a statement by the worker, not a result."))
KEYCARD16 = ('<div class="nvc"><h6>' + ic("shield") + 'Answer key <span class="rtag">Independent</span></h6>'
             f'<div class="prf"><span>Written by</span><b>{AUT16}</b><span>Built by</span><b>{BLD16}</b><span>Given to the author</span><b>The brief and the contract facts</b>'
             f'<span>Mutation gate</span><b>{sp("passed", "Passed")} 15 of 18 killed · 3 survived</b></div>'
             '<span class="cmn">Written by another engine that did not see the code. The gate shows the checks can catch a break; it doesn’t show that the change is right. <u>Open the answer key</u></span></div>')
NV16 = ('<div class="nvc"><h6>' + ic("info") + 'Not verified</h6><ul><li>Whether a normal login is slower (a claim with no check)</li><li>Behaviour behind a proxy that hides the address</li><li>Many addresses at once</li><li>The 3 mutants that survived: see the answer key</li></ul>'
        '<span class="cmn">Nothing here ran or was checked. “Passed” means the checks listed on the left passed, and nothing else.</span></div>')
ADV16 = ('<div class="nvc"><h6>' + ic("eye") + 'Model reviews <span class="rtag">Advisory</span></h6><div class="prf"><span>Claude Code</span><b>Correctness · 0 findings</b><span>OpenCode</span><b>Performance · 1 unconfirmed finding</b></div>'
         '<span class="cmn">A review by a model is a finding to look at. It never passes or fails a task: checks and your decision do.</span></div>')
add_in(G16, "oracle-report", "Task report: the answer key beside the claims",
       "The task report says who wrote the answer key and how it was validated, in one card beside the claims: the author (Claude Code · Sonnet 5.5), the builder (Codex · GPT-5.5), what the author was given (the brief and the contract facts), and the mutation gate (15 of 18 mutants killed, 3 survived). "
       "It says what the gate does and doesn’t show. A claim backed by an answer key check names the check and its author. " + SAMPLE16,
       stage(k_win(rpage(CL16, head=rhead("passed", "Passed · gate passed").replace("Use next in the auth redirect", TASK16), counts="5 claims · 4 verified · 1 unverified", side_extra=KEYCARD16, nv=NV16, adv=ADV16).replace("Use next in the auth redirect", TASK16).replace("Commit a41c9e2 · crew/redirect-impl", "Commit 5d2e1a8 · crew/login-limit"), style="height:990px")))

# ---------------------------------------------------------------- 4. the answer key in detail, gate passed
TL16 = tlx([("12:40", "brief", "Brief written", "The lead wrote the brief, the scope and the contract facts for the login route.", False),
            ("12:41", "branch", "Two engines chosen", f"Builder {BLD16}. Key author {AUT16}: another engine, another vendor. Crew chose both; you can change the author.", False),
            ("12:44", "check2", "Answer key written, blind", "6 checks from the brief and the contract facts. The author was not given the code, the builder’s notes or its worktree.", False),
            ("13:02", "git", "Builder finished", f"{BLD16} · commit 5d2e1a8 · 3 files · +96 −4. The builder never saw the key.", False),
            ("13:10", "refresh", "Mutation gate started", "Stryker made 18 mutants in auth/rate-limit.ts and auth/login.ts and ran the 6 checks on each.", False),
            ("13:19", "ok", "Gate passed", "The key killed 15 of 18 mutants. 3 survived and are listed so you can see what the checks don’t cover.", False)])
RIGHT16 = ('<div class="t14col">' + fbx("The gate", [("Rule", "Fails when the key kills no mutant"), ("Tool", "Stryker · TypeScript"), ("Mutants", "18 made · 15 killed · 3 survived"), ("Result", sp("passed", "Passed"))],
                                       '<p style="margin:6px 0 0">A passed gate means the checks can catch a break. It doesn’t mean the change is right, and it doesn’t say the 3 survivors are harmless.</p>')
           + fbx("Independence", [("Author", AUT16), ("Builder", BLD16), ("Vendors", "Anthropic and OpenAI"), ("Given to the author", "The brief and the contract facts"), ("Not given to the author", "The code, the builder’s notes and messages, its worktree")])
           + '<div class="t13row"><span class="ghost">See the 3 survivors</span><span class="ghost">Change the author…</span></div></div>')
add_in(G16, "oracle-key", "Answer key in detail: written by another engine, gate passed",
       "The answer key for one task, from brief to gate: the lead’s brief, the two engines Crew chose (the builder, and an author on another vendor), the key written blind (6 checks, no code), the builder finishing without seeing it, and the gate (18 mutants, 15 killed, 3 survived). "
       "Under the timeline, each check with how many mutants it killed (the counts overlap, so they don’t add up to 15). A check that kills nothing on its own is shown as such. The right side says what independence means here and what a passed gate does and doesn’t show. " + SAMPLE16,
       stage(k_win(crumb16("Answer key") + '<div class="t14pg">' + k_head("Answer key: " + TASK16, chip("Independent") + sp("passed", "Gate passed"))
                   + gate_tiles(15, 18, "Passed") + f'<div class="t14two">{TL16}{RIGHT16}</div>'
                   + '<h5 class="t10h5">The 6 checks</h5>' + checks_table() + '</div>', style="height:1240px")))

# ---------------------------------------------------------------- 5. the gate running
TL16R = tlx([("12:44", "check2", "Answer key written, blind", "6 checks from the brief and the contract facts. The author was not given the code.", False),
             ("13:02", "git", "Builder finished", f"{BLD16} · commit 5d2e1a8 · 3 files · +96 −4.", False),
             ("13:10", "refresh", "Mutation gate running", "Stryker made 18 mutants in auth/rate-limit.ts and auth/login.ts. 11 have been run so far: 9 killed, 2 survived. It will finish by itself; nothing needs you.", False)])
add_in(G16, "oracle-gate-running", "Answer key: the mutation gate is running",
       "While the gate runs it says what it is doing in plain words and gives counts so far (11 of 18 run; 9 killed, 2 survived). It is blue because work is running. There is no bar and no estimate: the page doesn’t guess when it will finish. "
       "The task isn’t reported as passed on the key until the gate has finished. " + SAMPLE16,
       stage(k_win(crumb16("Answer key") + '<div class="t14pg">' + k_head("Answer key: " + TASK16, chip("Independent") + sp("running", "Gate running"))
                   + gate_tiles(9, 18, "Running").replace("9 of 18 mutants killed", "11 of 18 mutants run so far")
                   + f'<div class="t14two">{TL16R}<div class="t14col">' + fbx("Counts so far", [("Mutants run", "11 of 18"), ("Killed", "9"), ("Survived", "2"), ("Not run yet", "7")])
                   + '<div class="fbx"><h6>What happens next</h6><p>When the last mutant has run, the gate is Passed (the key killed at least one mutant) or Failed (it killed none). A failed gate goes back to the author.</p></div></div></div></div>', style="height:660px")))

# ---------------------------------------------------------------- 6. the gate passed with survivors
add_in(G16, "oracle-gate-survivors", "Answer key: the mutants that survived",
       "The 3 mutants no check caught are listed with where they are, what was changed and what no check covers (the edge of the limit, the reset time, the header value). The gate passed, so nothing is blocked; the list is for the person to see what the checks don’t cover. "
       "Each survivor offers one action: ask the author for a check that kills it. " + SAMPLE16,
       stage(k_win(crumb16("Survivors", ("All tasks", TASK16, "Report", "Answer key")) + '<div class="t14pg">' + k_head("Mutants that survived", chip("3 of 18") + sp("passed", "Gate passed"),
                   '<span class="btn">Ask the author for checks that kill all 3</span>')
                   + bn15("info", "<b>The gate passed: the key killed 15 of 18 mutants.</b> These 3 survived. A survivor is a break that every check missed.", "") + surv_table()
                   + '<div class="fbx"><h6>What a survivor means</h6><p>Some survivors are harmless: a change no behaviour depends on. Crew doesn’t decide which. It lists them, and the author can write a check for any you choose. A new check is proved the same way: it must fail on the survivor and pass on the real code.</p></div></div>', style="height:640px")))

# ---------------------------------------------------------------- 7. the gate failed
FAIL_ROWS16 = [("Five failed logins in a minute lock the route for the rest of the minute", "tests/auth/limit.test.ts", 0),
               ("The sixth request in a minute gets 429 with a Retry-After header", "tests/auth/limit.test.ts", 0),
               ("The limit headers are on every response", "tests/auth/headers.test.ts", 0)]
FAIL_TL = tlx([("12:44", "check2", "Answer key written, blind", f"3 checks from the brief and the contract facts by {AUT16}.", False),
               ("13:02", "git", "Builder finished", f"{BLD16} · commit 5d2e1a8 · 3 files · +96 −4.", False),
               ("13:10", "refresh", "Mutation gate started", "Stryker made 18 mutants and ran the 3 checks on each.", False),
               ("13:16", "x", "Gate failed", "All 18 mutants survived. The checks pass on broken code, so they can’t tell the change from a broken one.", False)])
add_in(G16, "oracle-gate-failed", "Answer key: the gate failed, no mutant was killed",
       "A key that kills no mutants isn’t an oracle, so the gate fails and the task doesn’t pass on it. The frame says so in plain words (all 18 mutants survived; the checks pass on broken code) and what happens next: the key goes back to its author, with the survivors as the brief. "
       "Red is only for the failed gate. Nothing needs the person yet. " + SAMPLE16,
       stage(k_win(crumb16("Answer key") + '<div class="t14pg">' + k_head("Answer key: " + TASK16, chip("Independent") + sp("failed", "Gate failed"))
                   + gate_tiles(0, 18, "Failed", nchecks="3 checks", where="tests/auth/limit.test.ts · tests/auth/headers.test.ts")
                   + f'<div class="t14two">{FAIL_TL}<div class="t14col">'
                   + '<div class="fbx red"><h6>Not an oracle yet</h6><p>The key passes whether the code is right or broken, so a pass would prove nothing. The task doesn’t pass on this key.</p></div>'
                   + fbx("What happens next", [("Sent to", f"{AUT16}, the author"), ("With", "The 18 survivors, as the brief for stronger checks"), ("Rounds", "Up to 2 · Proposed"), ("Then", "If the gate still fails, Crew asks you")])
                   + '</div></div>' + checks_table(FAIL_ROWS16) + '</div>', style="height:880px")))

# ---------------------------------------------------------------- 8. strengthening
STR_TL = tlx([("13:16", "x", "Gate failed", "All 18 mutants survived.", False),
              ("13:17", "refresh", "Sent back to the author", f"{AUT16} was given the 18 survivors and asked for checks that fail on them and pass on the real code. It still doesn’t see the builder’s code, only the changed lines each mutant touches.", False),
              ("13:31", "check2", "Round 1 of 2 · 3 new checks", "Written. The gate will run again on all 6 checks.", False)])
add_in(G16, "oracle-strengthen", "Answer key: sent back to the author to be strengthened",
       "After a failed gate the key goes to its author with the survivors as the brief. The author is shown only the lines each mutant changed, never the builder’s code as a whole. The page shows round 1 of 2 (Proposed), the 3 new checks, and that the gate will run again. "
       "It is blue because work is running, and nothing needs the person. " + SAMPLE16,
       stage(k_win(crumb16("Answer key") + '<div class="t14pg">' + k_head("Answer key: " + TASK16, chip("Independent") + sp("running", "Strengthening · round 1 of 2"))
                   + f'<div class="t14two">{STR_TL}<div class="t14col">'
                   + fbx("This round", [("Author", AUT16), ("Given", "The 18 survivors, and the lines each one changed"), ("Not given", "The builder’s code as a whole, its notes and messages"), ("Asked for", "Checks that fail on a survivor and pass on the real code")])
                   + '<div class="fbx"><h6>Then</h6><p>The gate runs again on the 6 checks. If it kills at least one mutant it passes. If not, round 2, and after round 2 Crew asks you.</p></div></div></div></div>', style="height:600px")))

# ---------------------------------------------------------------- 9. needs you: the gate still fails after the last round
NY_TL = tlx([("13:16", "x", "Gate failed", "All 18 mutants survived.", False),
             ("13:31", "refresh", "Round 1 of 2", "3 checks added. The gate still killed no mutant.", False),
             ("13:52", "refresh", "Round 2 of 2", "2 more checks added. The gate still killed no mutant.", False),
             ("13:58", "alert", "Crew needs you", "The gate failed after 2 rounds. Crew doesn’t go on without your say.", True)])
NY_OPT = ('<div class="t14col"><div class="fbx amber"><h6>The key is not an oracle yet</h6><p>After 2 rounds the checks still pass on every broken version of the code. Choose what to do. Nothing was merged.</p>'
          '<div style="display:flex;flex-direction:column;gap:8px;margin-top:8px">'
          '<div class="t14opt on">' + ic("check2") + '<span><b>Ask another engine to write the key</b><small>OpenCode · DeepSeek V4 starts from the brief and the contract facts, blind, like the first author.</small></span></div>'
          '<div class="t14opt">' + ic("edit") + '<span><b>Edit the checks yourself</b><small>Open the checks in an editor. The gate runs again when you save.</small></span></div>'
          '<div class="t14opt">' + ic("minus") + '<span><b>Continue without the gate</b><small>The task is labelled “Answer key not validated” wherever it is shown, and the choice is logged.</small></span></div>'
          '<div class="t14opt">' + ic("stop") + '<span><b>Stop the task</b><small>Nothing is merged.</small></span></div></div>'
          '<div style="display:flex;gap:8px;margin-top:8px"><span class="btn">Ask OpenCode to write it</span><span class="ghost">Choose another option</span></div></div></div>')
add_in(G16, "oracle-needs-you", "Answer key: the gate still fails after the last round",
       "After 2 rounds the gate still killed no mutant, so Crew asks the person, in amber because it needs them. The four choices are written out: ask another engine to write the key, edit the checks yourself, continue without the gate (the task is then labelled “Answer key not validated”, and the choice is logged), or stop the task. "
       "Nothing was merged. " + SAMPLE16,
       stage(k_win(crumb16("Answer key") + '<div class="t14pg">' + k_head("Answer key: " + TASK16, chip("Independent") + sp("needs"))
                   + f'<div class="t14two">{NY_TL}{NY_OPT}</div></div>', style="height:640px")))

# ---------------------------------------------------------------- 10. no second engine
NS_OPT = ('<div class="t14col"><div class="fbx amber"><h6>Crew needs a second engine to write the key</h6><p>Only Codex · GPT-5.5 is signed in, and it is building this task. An answer key from the same engine could share its mistakes, so Crew doesn’t call it independent.</p>'
          '<div style="display:flex;flex-direction:column;gap:8px;margin-top:8px">'
          '<div class="t14opt on">' + ic("user") + '<span><b>Sign in to another engine</b><small>Claude Code, OpenCode or Cursor. The key is written as soon as one is signed in.</small></span></div>'
          '<div class="t14opt">' + ic("eye") + '<span><b>Use the same engine, labelled</b><small>A separate run of Codex writes the key. It is labelled “Same engine as builder: not independent” wherever it is shown. Crew asks each time.</small></span></div>'
          '<div class="t14opt">' + ic("minus") + '<span><b>Continue without an independent key</b><small>The checks the builder writes decide pass or fail, as before. The choice is logged.</small></span></div></div>'
          '<div style="display:flex;gap:8px;margin-top:8px"><span class="btn">Sign in to another engine</span><span class="ghost">Choose another option</span></div></div></div>')
NS_TL = tlx([("12:40", "brief", "Brief written", "The lead wrote the brief and the contract facts for the login route.", False),
             ("12:41", "branch", "Builder chosen", f"{BLD16}. Crew looked for another engine to write the key and found none signed in.", False),
             ("12:41", "alert", "Crew needs you", "The task is waiting to start building. It doesn’t start on a key Crew can’t call independent.", True)])
add_in(G16, "oracle-no-second-engine", "Answer key: no second engine is signed in",
       "When only the builder’s engine is signed in, Crew can’t write an independent key. It asks, in amber: sign in to another engine, use the same engine with the label “Same engine as builder: not independent” (asked each time), or continue without an independent key. "
       "The task waits and no work is lost. " + SAMPLE16,
       stage(k_win(crumb16("Answer key") + '<div class="t14pg">' + k_head("Answer key: " + TASK16, sp("needs"), '<span class="ghost">Open the brief</span>')
                   + f'<div class="t14two">{NS_TL}{NS_OPT}</div></div>', style="height:620px")))

# ---------------------------------------------------------------- 11. Not measured: an unsupported language
NM_TL = tlx([("10:12", "check2", "Answer key written, blind", f"4 checks from the brief and the contract facts by {AUT16}. The author was not given the code.", False),
             ("10:40", "git", "Builder finished", f"{BLD16} · commit 91ac3d0 · 2 files · +58 −3 · Go.", False),
             ("10:41", "info", "Mutation gate: Not measured", "Crew has no mutation tool for Go yet, so it made no mutants. The key is independent; it is not validated.", False)])
add_in(G16, "oracle-not-measured", "Answer key: an unsupported language shows Not measured",
       "For a language Crew has no mutation tool for (Go here) the gate says Not measured in plain words and doesn’t guess. The key is still written by another engine, so it is labelled Independent, and it is labelled “Not validated” wherever it is shown. "
       "The page is neutral: nothing failed and nothing needs the person. " + SAMPLE16,
       stage(k_win(crumb16("Answer key", ("All tasks", "Add a retry to the calendar feed", "Report")) + '<div class="t14pg">' + k_head("Answer key: Add a retry to the calendar feed", chip("Independent") + chip("Not validated"))
                   + '<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
                   + t10tile("Author", AUT16, f"Builder: {BLD16}", "Another engine, another vendor · saw the brief and the contract facts, not the code")
                   + t10tile("Answer key", "4 checks", "written before the builder finished", "tests/feed/retry_test.go")
                   + t10tile("Mutation gate", "Not measured", "Go · no tool Crew supports yet", "Nothing was run, so there is no result to show") + '</div>'
                   + f'<div class="t14two">{NM_TL}<div class="t14col">' + fbx("What Not measured means", [("Gate", "Not run"), ("Key", "Independent, not validated"), ("Task", "Can pass on the key; the label stays")],
                                                                              '<p style="margin:6px 0 0">It doesn’t mean the checks are good or bad. Nothing measured them.</p>')
                   + '<div class="t13row"><span class="ghost">See supported languages</span></div></div></div></div>', style="height:640px")))

# ---------------------------------------------------------------- 12. the tool is not installed
add_in(G16, "oracle-tool-missing", "Answer key: the mutation tool isn’t installed",
       "When the language has a tool but it isn’t installed in the project, the gate says Not measured and why, in neutral ink, and shows the command to copy. Crew doesn’t install it. The key is still independent and is labelled “Not validated”. " + SAMPLE16,
       stage(k_win(crumb16("Answer key", ("All tasks", "Handle the OAuth state mismatch", "Report")) + '<div class="t14pg">' + k_head("Answer key: Handle the OAuth state mismatch", chip("Independent") + chip("Not validated"))
                   + bn15("info", "<b>Mutation gate: Not measured.</b> cargo-mutants isn’t installed in orbyn-engine, so no mutants were made. The key is still written by another engine.", '<span class="btn">Show how to install</span>')
                   + '<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
                   + t10tile("Author", "Codex · GPT-5.5", "Builder: Claude Code · Sonnet 5.5", "Another engine, another vendor · saw the brief and the contract facts, not the code")
                   + t10tile("Answer key", "5 checks", "written before the builder finished", "crates/auth/tests/oauth_state.rs")
                   + t10tile("Mutation gate", "Not measured", "Rust · cargo-mutants not installed", "Nothing was run, so there is no result to show") + '</div>'
                   + '<div class="fbx"><h6>Install it</h6><p>Run this in orbyn-engine, then choose Check again. Crew doesn’t run it for you.</p><div class="t14code">cargo install cargo-mutants</div>'
                     '<div style="display:flex;gap:8px;margin-top:6px"><span class="ghost">Copy the command</span><span class="btn">Check again</span></div></div></div>', style="height:640px")))

# ---------------------------------------------------------------- 13. the tool failed
add_in(G16, "oracle-tool-error", "Answer key: the mutation run couldn’t finish",
       "If the tool starts and then fails, the page says so in plain words: Stryker exited with an error after 4 of 18 mutants, so there is no result. Red is only for the failure. Nothing was changed, no partial result is shown as a pass, and Try again runs it from the start. " + SAMPLE16,
       stage(k_win(crumb16("Answer key") + '<div class="t14pg">' + k_head("Answer key: " + TASK16, chip("Independent") + sp("failed", "Gate couldn’t run"))
                   + bn15("alert", "Couldn’t finish the mutation run. Stryker exited with code 1 after 4 of 18 mutants, so there is no result. Nothing was changed, and no partial result is counted.", '<span class="ghost">Copy the log</span><span class="btn">Try again</span>', "red")
                   + '<div class="t10g" style="grid-template-columns:repeat(3,minmax(0,1fr))">'
                   + t10tile("Author", AUT16, f"Builder: {BLD16}", "Another engine, another vendor · saw the brief and the contract facts, not the code")
                   + t10tile("Answer key", "6 checks", "written before the builder finished", "tests/auth/limit.test.ts · tests/auth/headers.test.ts")
                   + t10tile("Mutation gate", "No result", "Stryker · TypeScript", "4 of 18 mutants run, then the tool stopped") + '</div>'
                   + '<div class="t14code">Error: the test runner stopped after mutant 4 of 18 (tests/auth/limit.test.ts: “The count starts again after the minute” was still running after 5000 ms).\nStryker exited with code 1.</div>'
                   + '<div class="fbx"><h6>What you can do</h6><p>Try again, or open the key’s checks: one check waits out a real minute, so a mutant that stops the clock can hang the run. The task isn’t reported as passed on the key until the gate has run.</p></div></div>', style="height:720px")))

# ---------------------------------------------------------------- 14. the dashboard
PAIR16 = tmeta([(f"<b>{AUT16}</b><small>Anthropic</small>", "<b>13 keys</b><small>built by Codex 9, OpenCode 4</small>"),
                (f"<b>{BLD16}</b><small>OpenAI</small>", "<b>8 keys</b><small>built by Claude Code 8</small>"),
                ("<b>OpenCode · DeepSeek V4</b><small>DeepSeek</small>", "<b>3 keys</b><small>built by Claude Code 3</small>")],
               ["Author engine", "Keys it wrote"], "minmax(0,1.3fr) minmax(0,1.6fr)")
LANG_DASH16 = tmeta([("<b>TypeScript</b><small>Stryker</small>", "<b>16 gates</b>", "<b>241 of 287</b><small>mutants killed · 84%</small>"),
                     ("<b>Rust</b><small>cargo-mutants</small>", "<b>6 gates</b>", "<b>58 of 71</b><small>mutants killed · too few gates for a rate</small>"),
                     ("<b>Go</b><small>No tool Crew supports yet</small>", "<b>2 keys</b>", "<b>Not measured</b><small>no mutants made</small>")],
                    ["Language", "Gates run", "What the keys killed"], "minmax(0,1.3fr) minmax(0,.8fr) minmax(0,1.6fr)")
add_in(G16, "oracle-dashboard", "Dashboard: independent keys and what the gate found",
       "The Dashboard counts how independent keys were used over the period, with the merges under every number: 24 of 38 merges had an independent key; the other 14 had none (9 documentation-only, 3 a same-engine key you approved, 2 with no second engine). "
       "Of the 24, 17 passed the gate at once, 4 passed after being strengthened, 1 went on without the gate by your choice and 2 are Not measured (Go). By author engine and by language below. "
       "Escapes: 1 of the 24 with an independent key, 2 of the 14 without. The page says plainly that this is too few to compare, and Crew makes no claim that the key finds more bugs. " + SAMPLE16,
       stage(dash_win('<div class="t14pg">' + t10head() + '<div class="t10g t10two" style="grid-template-columns:minmax(0,1fr) minmax(0,1fr)">'
                      + t10tile("Merges with an independent key", "24 of 38", "written by an engine other than the builder", f"{WIN16} · the other 14: 9 documentation-only, 3 same-engine key you approved, 2 with no second engine signed in")
                      + t10tile("The gate on those 24", "17 passed at once", "4 after strengthening · 1 without the gate · 2 Not measured", f"24 keys · {WIN16} · 1 without the gate was your choice; 2 Not measured are Go") + '</div>'
                      + '<h5 class="t10h5">By author engine</h5><span class="t10f" style="margin:0;color:var(--t3);font-size:11.5px">The builder is a different engine from the author in every row.</span>' + PAIR16
                      + '<h5 class="t10h5">By language</h5>' + LANG_DASH16
                      + '<div class="fbx"><h6>Escapes, and why there is no comparison</h6><div class="fkv"><span>With an independent key</span><b>1 escape in 24 merges</b><span>Without</span><b>2 escapes in 14 merges</b><span>Reading it</span><b>Too few to compare. Crew makes no claim that an independent key finds more bugs, and it won’t until it has measured on real repos</b></div></div>'
                      + '<div class="fbx"><h6>How to read this</h6><p>Counts are exact, for this repo, on this device. A rate shows only from 10 gates. The numbers are sample data.</p></div></div>', style="height:1160px")))

# ---------------------------------------------------------------- 15. empty and low data
add_in(G16, "oracle-empty", "Dashboard: no independent keys yet",
       "A repo whose merges had no independent key says so in one line, with what will appear: the count of keys, the gate results and the escapes after them. It doesn’t draw zeros as a result. " + SAMPLE16,
       stage(dash_win('<div class="t14pg">' + t10head("orbyn-docs") + '<div class="cwstate" style="margin:48px auto 0"><b>No independent answer keys in the last 60 days</b><p>Documentation-only merges have no code to mutate, so no key was written. When a task that changes code has a key written by another engine, its gate result appears here.</p>'
                      '<span class="ghost" style="height:28px">Open Settings › Crew › Independent oracle</span></div></div>', style="height:560px")))

LOW16_TILES = ('<div class="t10g" style="grid-template-columns:repeat(2,minmax(0,1fr))">'
               + t10tile("Merges with an independent key", "2 of 5", "written by an engine other than the builder", f"5 merges · {WIN16} · too few for a rate")
               + t10tile("The gate on those 2", "2 passed", "0 strengthened · 0 without the gate · 0 Not measured", f"2 keys · {WIN16} · too few for a rate") + '</div>')
add_in(G16, "oracle-low-sample", "Dashboard: a repo with few merges",
       "A new repo has almost no history, so each tile says what it rests on (5 merges, 2 keys) and “too few for a rate”. The counts are exact and shown. There is no percentage and no comparison. " + SAMPLE16,
       stage(dash_win('<div class="t14pg">' + t10head("orbyn-planner")
                      + '<div class="cwbn" style="margin:0">' + ic("info") + '<span>This repo has 5 merges in the last 60 days. A rate shows from 10, so the tiles show the counts they rest on.</span></div>'
                      + LOW16_TILES + '<div class="fbx"><h6>The two keys</h6><div class="fkv"><span>Sat 31 Oct</span><b>Retry the feed sync on a timeout · key by ' + AUT16 + ' · TypeScript · 12 of 14 mutants killed</b>'
                      '<span>Wed 4 Nov</span><b>Update the calendar feed token · key by ' + AUT16 + ' · TypeScript · 9 of 9 mutants killed</b></div></div></div>', style="height:600px")))

# ---------------------------------------------------------------- 16. narrow: panel (320 px) and window (640 px)
NAR_K = ('<div style="padding:6px 10px;display:flex;flex-direction:column;gap:8px;overflow:hidden;min-height:0;flex:1">'
         '<div class="t10hd"><b style="font-size:13px">Answer key</b><span class="rtag lo">Sample data</span></div>'
         + c15card(TASK16, [f"Built by {BLD16}", f"Key by {AUT16}", "Brief and contract facts only, not the code"], chip("Independent") + sp("passed", "Gate passed"))
         + c15card("Mutation gate", ["15 of 18 mutants killed · 3 survived", "Stryker · TypeScript", "A passed gate shows the checks can catch a break, not that the change is right."], "")
         + c15card("3 mutants survived", ["auth/rate-limit.ts:41 · the edge of the limit", "auth/rate-limit.ts:58 · the reset time", "auth/login.ts:33 · the Retry-After value"], "")
         + '<span style="color:var(--t3);font-size:11.5px">The 6 checks and the timeline are behind Open in Crew.</span></div>')
add_in(G16, "oracle-narrow-panel", "Answer key in a 320 px panel",
       "In the side panel the answer key is three cards: who wrote it and who built the task, the gate result with what it shows, and the survivors. The 6 checks and the timeline are behind Open in Crew. Nothing scrolls sideways. " + SAMPLE16,
       stage(thread_win(panel_crew(NAR_K, width=320, active="Report"))))

add_in(G16, "oracle-narrow-window", "Answer key in a narrow window (640 px)",
       "Below 640 px the sidebar is behind the toggle and the answer key is one column: the heading, the two engines, the gate result, then the survivors as cards. " + SAMPLE16,
       stage(window(f'<div class="cwpg"><div class="ph"><h3>Crew{preview()}</h3><span class="sub">Login redirect crew</span></div><div class="cwtabs" style="padding:8px 14px;overflow:hidden"><span class="segx"><span>Flow</span><span>Review · 7</span><span>Map</span><span>Board</span><span>Lanes</span><span>Inbox · 4</span><span class="on">Report</span></span></div>'
                    '<div style="padding:10px 14px;display:flex;flex-direction:column;gap:10px;overflow:hidden;min-height:0"><div class="t10hd"><b>Answer key</b><span class="rtag lo">Sample data</span></div>'
                    + c15card(TASK16, [f"Built by {BLD16}", f"Key by {AUT16}: another engine, another vendor", "Given only the brief and the contract facts"], chip("Independent") + sp("passed", "Gate passed"))
                    + c15card("Mutation gate · Stryker", ["15 of 18 mutants killed · 3 survived", "The gate fails only when no mutant is killed."], "")
                    + "".join(c15card(i, [w, c, y], "") for i, w, c, y in SURV16) + '</div></div>', collapsed=True, crew_n="4", style="width:640px;height:760px")))

# ---------------------------------------------------------------- existing frames: minimal corrections
patch("settings-crew", lambda s: s.replace('<div class="setrow"><div><b>Daily digest</b>',
                                          '<div class="setrow"><div><b>Independent oracle</b><small>Who writes the answer key (an engine other than the builder) and whether a mutation gate checks that the key can catch a break. Open Independent oracle.</small></div><span class="sv">Another engine · gate on</span></div>'
                                          '<div class="setrow"><div><b>Daily digest</b>', 1).replace('height:1330px', 'height:1420px', 1) if 'Daily digest</b>' in s else s,
      lambda d: d + " An Independent oracle row opens Settings › Crew › Independent oracle.")
patch("report-main", None, lambda d: d + " When the answer key was written by another engine the report says so, with the gate result: see “Task report: the answer key beside the claims”.")

# ---- 4k wording approved by Products Research: "Create the check" defaults to Ask me each time; "Open it by itself" exists and is off until the person turns it on, under Full as well
_OLD = "This sets whether it opens the task itself."
_NEW = "This sets whether it opens the task itself. “Open it by itself” is a choice here and is off until you turn it on, under Full as well."
_n = 0
for _k, (_g, _id, _t, _d, _s) in enumerate(list(SECTIONS)):
    if _id == "escape-settings":
        assert _OLD in _s
        SECTIONS[_k] = (_g, _id, _t, _d.replace("whether Crew opens the check’s task by itself or asks each time (the default)", "whether Crew asks each time (the default, under every Autopilot mode including Full) or opens the check’s task by itself (a choice, off until the person turns it on)"), _s.replace(_OLD, _NEW))
        _n += 1
assert _n == 1
