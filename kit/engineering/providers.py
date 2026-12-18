"""Provider settings, model and effort contract, and readiness frames (Pass 618)."""

TABS = ("Runtime", "Connections", "Models", "Behavior", "Config", "Usage")
ICONS = {"pass": "✓", "fail": "✕", "unknown": "–", "checking": "…"}


def pill(text, tone=""):
    return f"""<span class="pill {tone}">{text}</span>"""


def tag(text, kind="unknown"):
    return f"""<span class="tag {kind}">{text}</span>"""


def tabs(active, available=TABS):
    out = ["""<div class="provider-tabs" role="tablist" aria-label="Provider settings">"""]
    for name in available:
        chosen = name == active
        out.append(f"""<button role="tab" aria-selected="{str(chosen).lower()}" tabindex="{0 if chosen else -1}">{name}</button>""")
    out.append("</div>")
    return "".join(out)


def head(mark, subtitle, status, tone, actions=""):
    act = f"""<span class="provider-actions row">{actions}</span>""" if actions else ""
    return ("".join([
        f"""<div class="provider-head"><span class="provider-mark" aria-hidden="true">{mark}</span>""",
        f"""<div class="provider-sub" style="margin:0">{subtitle}</div><span class="grow"></span>""",
        f"""<span class="pill {tone}">{status}</span>""", act, "</div>"]))


def steps(items, label="Readiness steps"):
    out = [f"""<ol class="steps" aria-label="{label}">"""]
    for item in items:
        name, state, detail = item[0], item[1], item[2]
        flag = item[3] if len(item) > 3 else ""
        mark = f"""<span class="step-flag">{flag}</span>""" if flag else ""
        out.append(f"""<li class="{state}"><span class="step-ico {state}" aria-hidden="true">{ICONS[state]}</span>"""
                   f"""<div class="step-body"><b>{name}</b><small>{detail}</small></div>{mark}</li>""")
    out.append("</ol>")
    return "".join(out)


def facts(items):
    return """<div class="facts">""" + "".join(f"""<div><small>{k}</small><b>{v}</b></div>""" for k, v in items) + "</div>"


def caps(items):
    return """<div class="capability-grid">""" + "".join(
        f"""<div class="capability"><small>{k}</small><b>{v}</b></div>""" for k, v in items) + "</div>"


def callout(title, body, tone="", actions="", role="note"):
    act = f"""<div class="controls">{actions}</div>""" if actions else ""
    return f"""<div class="callout {tone}" role="{role}"><b>{title}</b><p>{body}</p>{act}</div>"""


def table(headers, rows):
    h = "".join(f"""<th scope="col">{x}</th>""" for x in headers)
    body = "".join("<tr>" + "".join(f"""<td>{c}</td>""" for c in row) + "</tr>" for row in rows)
    return f"""<div class="table-wrap"><table class="data-table"><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table></div>"""


def pw_table(headers, rows, label=""):
    """App-style provider workspace table: first cell is a row header, no wrapper title."""
    h = "".join(f"""<th scope="col">{x}</th>""" for x in headers)
    body = ""
    for row in rows:
        cells = ""
        for i, c in enumerate(row):
            if i == 0:
                cells += f"""<th scope="row">{c}</th>"""
            else:
                cells += f"<td>{c}</td>"
        body += f"<tr>{cells}</tr>"
    aria = f' aria-label="{label}"' if label else ""
    return f"""<div class="pw-table-wrap"><table class="pw-table"{aria}><thead><tr>{h}</tr></thead><tbody>{body}</tbody></table></div>"""


def pw_facts(items):
    return """<div class="pw-facts">""" + "".join(f"""<div><small>{k}</small><b>{v}</b></div>""" for k, v in items) + "</div>"


def pw_code(text):
    return f"""<code class="pw-code">{text}</code>"""


def selection_layers(account_selection="", *, project_applied=False, project_selection="", harness_selection=""):
    """The five selection layers applied over each other: turn override -> pinned -> project role -> account default -> harness default."""
    higher = project_applied or bool(account_selection)
    rows = (
        ("""<b>Turn override</b>""", pill("Not applied", "muted"), "—", "no turn override is set"),
        ("""<b>Pinned assignment</b>""", pill("Not applied", "muted"), "—", "no pinned assignment is set"),
        ("""<b>Project role</b>""", pill("Applied", "good") if project_applied else pill("Not applied", "muted"),
         project_selection or "—", "reviewer · project role default" if project_applied else "no project role default is set"),
        ("""<b>Account default</b>""", pill("Applied", "good") if (account_selection and not project_applied) else pill("Not applied", "muted"),
         account_selection or "—", "a higher layer takes precedence over the account default" if project_applied else ("—" if account_selection else "no account default is set")),
        ("""<b>Harness default</b>""", pill("Applied", "good") if not higher else pill("Not applied", "muted"),
         harness_selection or "—", "a higher layer takes precedence over the harness default" if higher else "no higher layer applies"),
    )
    return pw_table(("Layer", "Applied", "Selection", "Note"), rows, label="Selection layers")


def provider_frames(add, panel, link, glyph, face, line, box, controls, code_lines, field, icon):
    MCP_REFRESH = {}
    def fix(key, title, note, content, narrow=False, nav="providers"):
        if key in MCP_REFRESH:
            content = mcp_refresh(key, content)
        add("Providers", key, title, note, panel(key, title, content, nav), narrow=narrow)

    recheck = """<button>Recheck</button>"""
    refresh_models = """<button>Refresh models</button>"""
    SHARED_BASE = """<div class="pw-ownership-shared">""" + callout("Shared Codex config", "This is the shared Codex config used by Codex connections without their own isolated home. Edits here can change those other connections.", "warn") + """</div>"""
    NO_LOCAL_BASE = callout("No local admin file", "No local Codex admin requirements lock these values. Cloud-managed or macOS MDM requirements are not read by this service.")

    # ---------------------------------------------------------------- Providers index and recoverable setup cards (Pass 621)
    def provider_row(name, kind, open_id, disabled=False):
        return (f"""<button type="button" class="pw-row-open" aria-label="Open {name}"{(' disabled' if disabled else '')}>"""
                f"""<span class="pw-row-name"><b>{name}</b><small>{kind}</small></span></button>""")

    def in_use(name, on=True, disabled=False):
        cls = "switch" + (" on" if on else "") + (" disabled" if disabled else "")
        dis = ' aria-disabled="true"' if disabled else ""
        return f"""<span class="{cls}" role="switch" aria-checked="{str(on).lower()}" aria-label="Use {name}"{dis}></span>"""

    def index_table(antigravity="sign_in"):
        if antigravity == "install":
            anti_runtime, anti_ready, anti_account, anti_model = "Not found", pill("Not ready", "wait"), "—", """<b>—</b><small>First failing step: Installed</small>"""
        elif antigravity == "install_done":
            anti_runtime, anti_ready, anti_account, anti_model = "2.4.0 · found", pill("Ready", "good"), "Signed in · <b>p•••@example.com</b>", """<b>antigravity-pro</b><small>Effort High</small>"""
        else:
            anti_runtime, anti_ready, anti_account, anti_model = "2.4.0 · installed", pill("Installed · not usable", "wait"), "Sign in required", """<b>—</b><small>First failing step: Authenticated</small>"""
        anti_disabled = antigravity != "install_done"
        rows = [
            (provider_row("Codex", "External CLI", "provider-codex"), "0.14.2 · found", pill("Ready · session unverified", "good"), "Signed in · <b>w•••@example.com</b>", """<b>gpt-6-astra</b><small>Effort Medium (advertised)</small>""", in_use("Codex")),
            (provider_row("Claude Code", "External CLI", "provider-claude"), "2.1.318 · found", pill("Ready · session unverified", "good"), "Signed in · <b>p•••@example.com</b>", """<b>Sonnet 4.6</b><small>Effort High</small>""", in_use("Claude Code")),
            (provider_row("Pi", "External CLI", "provider-pi"), "0.9.4 · found", pill("Ready", "good"), "Signed in · <b>w•••@example.com</b>", """<b>example/atlas-coder-2</b><small>Thinking Off</small>""", in_use("Pi")),
            (provider_row("DeepSeek Harness", "Bundled runtime", "provider-deepseek"), "0.3.0-rc.4 · bundled", pill("Ready", "good"), "Connected", """<b>deepseek-chat</b><small>Reasoning effort High</small>""", in_use("DeepSeek Harness")),
            (provider_row("Antigravity", "External CLI", "provider-antigravity", anti_disabled), anti_runtime, anti_ready, anti_account, anti_model, in_use("Antigravity", antigravity == "install_done", anti_disabled)),
            (provider_row("OpenCode", "External server", "provider-opencode"), "2.2.5 · reachable", pill("Ready", "good"), "Work · compatible endpoint<small>and Personal · native login</small>", """<b>atlas-coder-2</b><small>Variant balanced · Work</small>""", in_use("OpenCode")),
            (provider_row("Custom adapter", "acme-agent 1.4.2", "provider-unknown"), "External · untested", pill("Limited", "wait"), "Declared only", """<b>acme-default</b><small>Default only · unverified</small>""", in_use("Custom adapter", False, True)),
        ]
        return pw_table(("Provider", "Runtime", "Readiness", "Account", "Default model", "In use"), rows, label="Providers")

    index_note = """<div class="pw-note"><span aria-hidden="true">ⓘ</span><span>Installed providers appear below. Badges show verified features; “Not verified” isn’t confirmed yet.</span></div>"""
    index_intro = """<p class="provider-sub">Choose a provider to configure its runtime, connections, models, behavior and usage. One readiness record per executable, profile, account and host is shared by Settings, Crew setup and the chat picker.</p>"""
    draft_note = """<div class="callout"><b>Draft preservation across Recheck</b><p>Unsaved Config, Behavior and Connections editable state survives Recheck and model refresh while Settings → Providers stays mounted: Config target/edit mode/values/preview/conflict, the Behavior account default and role-default form, and the Connections endpoint/binding form. Explicit Save, Clear, Discard, Use default, Cancel and Close still discard; leaving Settings clears the in-memory drafts. Nothing resets silently.</p></div>"""

    index_card_signin = (
        """<section class="pw-setup-card" aria-label="Antigravity setup">"""
        """<div class="pw-account-head"><h3>Antigravity setup</h3><span class="pill wait">Needs recheck</span><span class="pw-grow"></span><span class="pill muted">Authenticated</span></div>"""
        """<p>Another window may finish setting up Antigravity. Authenticated is failing: Session expired at 10:42. Sign in again in your browser. Use Sign in to fix it here, or Recheck once another window has finished; your unsent draft is kept and no second installation is started.</p>"""
        """<div class="pw-controls"><button type="button" class="primary">Sign in</button><button type="button">Recheck</button></div></section>"""
    )
    index = (
        index_intro
        + index_note
        + index_card_signin
        + index_table("sign_in")
        + """<div class="callout"><b>Readiness is shared</b><p>Settings, Crew setup and the chat picker show the same steps, first failing step and last probe. While setup is failing, the recoverable setup card owns the recovery action (Sign in, Locate executable or Repair Orbyn) and Recheck; the row’s Use and Open wait for Recheck.</p><div class="controls">""" + link("See the shared record", "provider-readiness-shared") + link("Wait and recover", "provider-setup-card", "primary") + """</div></div>"""
        + draft_note
        + controls(("Recheck all", "provider-readiness-states", "primary"), ("Add custom adapter", "provider-unknown"))
    )
    fix("providers-index", "Providers",
        """The entry point for the six priority harnesses and a truthful limited adapter. A recoverable setup card sits above the list when the first failing step is install, executable or sign-in: wait pill, failing step and detail, the applicable action and Recheck; Use/Open stay disabled while the card waits, while ready providers keep their actions. Readiness, account and default model are visible before opening a provider; one record is shared everywhere.""", index)

    setup_waiting = (
        """<section class="pw-setup-card" aria-label="Antigravity setup">"""
        """<div class="pw-account-head"><h3>Antigravity setup</h3><span class="pill wait">Needs recheck</span><span class="pw-grow"></span><span class="pill muted">Installed</span></div>"""
        """<p>Another window may finish setting up Antigravity. Installed is failing: Antigravity was not found. Another window may be installing it. Use Locate executable to fix it here, or Recheck once another window has finished; your unsent draft is kept and no second installation is started.</p>"""
        """<div class="pw-controls"><button type="button" class="primary">Locate executable</button><button type="button">Recheck</button></div></section>"""
    )
    setup_page = (
        index_intro
        + index_note
        + setup_waiting
        + index_table("install")
        + """<div class="callout"><b>Use and Open wait for Recheck</b><p>While setup is failing, the card owns the recovery action. Antigravity’s row shows <b>Use Antigravity</b> disabled and <b>Open Antigravity</b> disabled; ready providers such as Codex keep their actions enabled. The card offers Locate executable here because Antigravity is external; DeepSeek Harness offers Repair Orbyn instead.</p><div class="controls">""" + link("After Recheck", "provider-setup-card-rechecked", "primary") + link("Shared readiness record", "provider-readiness-shared") + """</div></div>"""
        + draft_note
        + controls(("All providers", "providers-index"), ("Readiness states", "provider-readiness-states"))
    )
    fix("provider-setup-card", "Antigravity · Recoverable setup card",
        """A recoverable setup card for an install/executable/sign-in failure: “Antigravity setup”, wait pill “Needs recheck”, the failing step and detail, the applicable action (Locate executable / Sign in / Repair Orbyn) and Recheck. Another window may finish setup; Use/Open stay disabled while the card waits; ready rows keep their actions. The unsent draft is kept and no second installation is started. Light, Dark and Dim.""", setup_page)

    setup_done = (
        """<section class="pw-setup-card" data-pw-setup-done="true" aria-label="Antigravity setup">"""
        """<div class="pw-account-head"><h3>Antigravity setup</h3><span class="pill good">Ready</span></div>"""
        """<p>Another window finished setting up Antigravity. Installed completed at 22:03. The existing provider actions are enabled; open or use Antigravity from the list. Your unsent draft is kept and no second installation is started.</p>"""
        """<div class="pw-controls"><button type="button">Recheck</button></div></section>"""
    )
    setup_done_page = (
        index_intro
        + index_note
        + setup_done
        + index_table("install_done")
        + """<div class="callout ok"><b>Recovered without a reload</b><p>Recheck reads the shared readiness record again (one probe joined by every consumer) and refreshes the provider list. The same mounted card becomes the recovered state: Ready, with the recovery message and Recheck only; Antigravity’s <b>Use</b> and <b>Open</b> actions are enabled without a page reload and nothing is written automatically.</p><div class="controls">""" + link("Waiting state", "provider-setup-card") + link("Shared readiness record", "provider-readiness-shared") + """</div></div>"""
        + draft_note
        + controls(("All providers", "providers-index"), ("Readiness states", "provider-readiness-states"))
    )
    fix("provider-setup-card-rechecked", "Antigravity · Setup card after Recheck",
        """The same mounted recoverable setup card after Recheck sees another window’s installation: pill Ready, “Another window finished setting up Antigravity. Installed completed at 22:03. The existing provider actions are enabled; open or use Antigravity from the list. Your unsent draft is kept and no second installation is started.” Recheck remains; Antigravity’s Use and Open are enabled without a reload or automatic write. Unsaved Config/Behavior/Connections drafts survive Recheck. Light, Dark and Dim.""", setup_done_page)

    setup_waiting_row = ("""<div class="pw-box"><b>Antigravity · External CLI</b><p>Runtime <b>Not found</b> · Readiness <b>Not ready</b> · Account — · Default model —</p>"""
                          """<p>First failing step: <b>Installed</b>. <b>Use Antigravity</b> and <b>Open Antigravity</b> wait for Recheck; ready providers such as Codex keep their actions enabled.</p>"""
                          """<div class="pw-tags"><span class="pill wait">Needs recheck</span><span class="pill muted">Installed</span></div></div>""")
    setup_waiting_narrow = (
        index_intro
        + index_note
        + setup_waiting
        + setup_waiting_row
        + draft_note
        + controls(("After Recheck", "provider-setup-card-rechecked-narrow", "primary"), ("All providers", "providers-index"))
    )
    fix("provider-setup-card-narrow", "Antigravity · Setup card · narrow",
        """Narrow 420 px gap for the recoverable setup card: the card stacks its header pills, failing step and detail, Locate executable and Recheck; the Antigravity row collapses to a compact facts box with Use/Open waiting for Recheck. Draft preservation and no second installation stay stated; no sideways scroll. Light, Dark and Dim.""", setup_waiting_narrow, narrow=True)

    setup_done_row = ("""<div class="pw-box"><b>Antigravity · External CLI</b><p>Runtime <b>2.4.0 · found</b> · Readiness <b>Ready</b> · Account <b>Signed in · p•••@example.com</b> · Default model <b>antigravity-pro</b> · Effort High</p>"""
                       """<p><b>Use Antigravity</b> and <b>Open Antigravity</b> are enabled without a reload; Recheck remains.</p><div class="pw-tags"><span class="pill good">Ready</span></div></div>""")
    setup_done_narrow = (
        index_intro
        + index_note
        + setup_done
        + setup_done_row
        + draft_note
        + controls(("Waiting state", "provider-setup-card-narrow", "primary"), ("All providers", "providers-index"))
    )
    fix("provider-setup-card-rechecked-narrow", "Antigravity · Setup card after Recheck · narrow",
        """Narrow 420 px gap for the recovered setup card: Ready pill, the “Another window finished…” message and Recheck; the Antigravity row collapses to a compact facts box with Use/Open enabled without a reload. Draft preservation and no second installation stay stated; no sideways scroll. Light, Dark and Dim.""", setup_done_narrow, narrow=True)

    # ---------------------------------------------------------------- DeepSeek Harness · Runtime and readiness
    deepseek_actions = refresh_models + recheck
    deepseek = (
        head("DSH", """Bundled runtime · Orbyn-owned ACP profile · Local service on this Mac""", "Ready", "good", deepseek_actions)
        + tabs("Runtime")
        + """<div class="summary-strip"><span>Last probe <b>11:58</b> · 2 min ago</span><span>Runtime source <b>Orbyn package (bundled)</b></span><span>Evidence <b>Live probe</b></span></div>"""
        + """<h3 class="provider-h">Readiness</h3>"""
        + steps([
            ("Installed", "pass", """Passed · Bundled runtime 0.3.0-rc.4 is present."""),
            ("Reachable", "pass", """Passed · The installed runtime reported no problem."""),
            ("Authenticated", "pass", """Passed · Connected via DEEPSEEK_API_KEY in Orbyn’s system keychain."""),
            ("Model available", "pass", """Passed · 2 models offered (default deepseek-chat)."""),
            ("Able to start a session", "pass", """Passed · A session started during discovery (ACP model discovery opens and closes one; no prompt was sent)."""),
        ])
        + """<p class="provider-sub" style="margin-top:8px">First failing step: <b>none</b>. All five steps passed.</p>"""
        + """<h3 class="provider-h">Role capabilities</h3>"""
        + caps([
            ("Follow-up", pill("Supported", "good")),
            ("Steer", pill("Supported", "good")),
            ("Stop", pill("Supported", "good")),
            ("Resume", pill("Supported", "good")),
            ("Skills", pill("Supported", "good")),
            ("Role fit", pill("Chat · Chief · Crew roles", "good")),
        ])
        + callout("One capability at a time", """A working chat model can still be unsuitable for a role. Each capability above is listed separately; a role is only offered a capability Orbyn confirmed for this runtime, version and host.""", "", link("Shared readiness record", "provider-readiness-shared"))
        + """<h3 class="provider-h">Runtime</h3>"""
        + facts([
            ("Version", """0.3.0-rc.4"""),
            ("Execution host", """Local service · this Mac"""),
            ("Profile", """Orbyn-owned ACP profile, preserved across upgrades"""),
            ("Runtime source", """Orbyn package (bundled)"""),
            ("Last probe", """11:58 · 2 min ago · Live probe"""),
            ("Last good probe", """11:58 · 2 min ago"""),
            ("Auth", """Connected · DEEPSEEK_API_KEY"""),
        ])
        + callout("No Locate executable for DeepSeek Harness", """The runtime resolves only from the signed Orbyn package. An external dsh on PATH, a saved path override or another app installation is ignored and never invoked. Existing external installations and user data stay untouched.""", "", link("Connections", "provider-deepseek-connections") + link("Readiness states", "provider-readiness-states") + glyph("refresh", "Recheck DeepSeek readiness", "provider-deepseek"))
    )
    fix("provider-deepseek", "DeepSeek Harness",
        """Bundled runtime rc.4: version 0.3.0-rc.4. Ready state: five stages passed, with Authenticated connected via DEEPSEEK_API_KEY stored in Orbyn’s system keychain. Role capabilities all Supported; Role fit Chat · Chief · Crew roles; Auth Connected · DEEPSEEK_API_KEY. Runtime source Orbyn package (bundled); No Locate callout links to Connections, Readiness states and Recheck.""", deepseek)

    # ---------------------------------------------------------------- DeepSeek Harness · Connections (built-in DEEPSEEK_API_KEY)
    deepseek_conn_logged_out = (
        head("DSH", """Bundled runtime · Orbyn-owned ACP profile · Local service on this Mac""", "Installed · not usable", "wait", recheck + """<button class="primary">Sign in</button>""")
        + tabs("Connections")
        + """<div class="summary-strip"><span>Account <b>Not connected</b></span><span>Backend <b>DeepSeek via Orbyn ACP profile</b></span><span>Endpoint <b>https://api.deepseek.com</b></span><span>Accounts <b>1</b></span></div>"""
        + """<h3 class="provider-h">Accounts</h3>"""
        + """<div class="task-detail"><div class="task-meta"><h3>DeepSeek Harness</h3>""" + pill("Not connected", "wait") + """<span class="grow"></span>""" + in_use("DeepSeek Harness", True, False) + """</div>"""
        + facts([
            ("Masked alias", """—"""),
            ("Backend", """DeepSeek via Orbyn ACP profile"""),
            ("Endpoint", """https://api.deepseek.com"""),
            ("Organization / project", """—"""),
            ("Credential", """API key required (DEEPSEEK_API_KEY)"""),
            ("Default model", """—"""),
        ])
        + """</div>"""
        + """<h3 class="provider-h">Sign in and connection</h3>"""
        + callout("API key required", """Not connected. Save your <code>DEEPSEEK_API_KEY</code> in Orbyn’s system keychain below to connect built-in DeepSeek Harness, or add a named account for an additional key or custom endpoint.""", "warn")
        + """<div class="task-detail"><div class="task-meta"><h3>API key</h3>""" + pill("Not asked", "muted") + """<span class="grow"></span><button class="primary">Choose…</button></div>"""
        + """<p class="provider-sub">Orbyn stores nothing until you choose. Saved in your system keychain as <code>DEEPSEEK_API_KEY</code> when enabled; saving or removing immediately triggers a readiness re-probe.</p></div>"""
        + """<h3 class="provider-h">Add an account</h3>"""
        + """<p class="provider-sub">Choose how the account authenticates. Orbyn stores credentials in the approved secret store or uses the provider’s own login; public settings never contain the secret. A named account keeps its own endpoint, secret keys and project scope.</p>"""
        + """<div class="controls"><button>API key</button><button>Named account</button>""" + link("Saved state", "provider-deepseek-connections-saved") + """</div>"""
    )
    fix("provider-deepseek-connections", "DeepSeek Harness · Connections · API key required",
        """DeepSeek Harness Connections tab when built-in DEEPSEEK_API_KEY is not saved: honest Not connected / API key required status, built-in KeyStorageRow for DEEPSEEK_API_KEY with Choose… opt-in flow that refreshes 5-stage readiness immediately on save/remove, plus Add an account (API key / Named account) keeping named deepseek:<slug> connections working. Light, Dark and Dim.""", deepseek_conn_logged_out)

    deepseek_conn_saved = (
        head("DSH", """Bundled runtime · Orbyn-owned ACP profile · Local service on this Mac""", "Ready", "good", recheck)
        + tabs("Connections")
        + """<div class="summary-strip"><span>Account <b>Connected</b></span><span>Backend <b>DeepSeek via Orbyn ACP profile</b></span><span>Endpoint <b>https://api.deepseek.com</b></span><span>Accounts <b>2</b></span></div>"""
        + """<h3 class="provider-h">Accounts</h3>"""
        + """<div class="task-detail"><div class="task-meta"><h3>DeepSeek Harness</h3>""" + pill("Connected", "good") + """<span class="grow"></span>""" + in_use("DeepSeek Harness", True, False) + """</div>"""
        + facts([
            ("Masked alias", """—"""),
            ("Backend", """DeepSeek via Orbyn ACP profile"""),
            ("Endpoint", """https://api.deepseek.com"""),
            ("Organization / project", """—"""),
            ("Credential", """DEEPSEEK_API_KEY (keychain or environment)"""),
            ("Default model", """deepseek-chat · Reasoning effort High"""),
        ])
        + """</div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>DeepSeek Work · router endpoint</h3>""" + pill("Connected", "good") + """<span class="grow"></span><button>Edit account</button><button>Remove…</button></div>"""
        + facts([
            ("Masked alias", """work-key"""),
            ("Backend", """Anthropic-compatible router"""),
            ("Endpoint", """https://work.deepseek.example"""),
            ("Organization / project", """—"""),
            ("Credential", """Orbyn secret store · DEEPSEEK_API_KEY"""),
            ("Binding", """Bound to work.deepseek.example · DEEPSEEK_API_KEY"""),
            ("Default model", """deepseek-chat · Reasoning effort High"""),
        ])
        + """</div>"""
        + """<h3 class="provider-h">Sign in and connection</h3>"""
        + """<div class="task-detail"><div class="task-meta"><h3>API key</h3>""" + pill("Saved", "good") + """<span class="grow"></span><button>Replace…</button><button>Remove…</button></div>"""
        + """<p class="provider-sub">Saved in your keychain. Saved in your system keychain as <code>DEEPSEEK_API_KEY</code> when enabled; replacing or removing immediately re-probes readiness.</p></div>"""
        + """<h3 class="provider-h">Add an account</h3>"""
        + """<div class="controls"><button>API key</button><button>Named account</button>""" + link("Not connected state", "provider-deepseek-connections") + """</div>"""
    )
    fix("provider-deepseek-connections-saved", "DeepSeek Harness · Connections · Connected",
        """DeepSeek Harness Connections tab after saving built-in DEEPSEEK_API_KEY in Orbyn’s system keychain: Ready header, Connected pill, KeyStorageRow showing Saved with Replace… and Remove… (immediately re-probing readiness on change), alongside a named deepseek:<slug> account with explicit endpoint binding. Light, Dark and Dim.""", deepseek_conn_saved)

    # ---------------------------------------------------------------- DeepSeek Harness · Repair Orbyn
    repair_actions = """<button>Copy diagnostics</button>""" + recheck + link("Repair Orbyn", "provider-deepseek-repair-dialog", "primary")
    repair = (
        head("DSH", """Bundled runtime · Orbyn-owned ACP profile · Local service on this Mac""", "Not ready", "bad", repair_actions)
        + tabs("Runtime")
        + """<div class="summary-strip"><span>Last good probe <b>None recorded</b></span><span>Last attempt <b>11:58</b></span><span>Failing at <b>Installed</b></span><span>Evidence <b>Live probe</b></span></div>"""
        + steps([
            ("Installed", "fail", """Failed · Orbyn’s bundled DeepSeek runtime is damaged (node/LICENSE is missing). Repair Orbyn to restore it.""", "First failing step"),
            ("Reachable", "unknown", """Not checked."""),
            ("Authenticated", "unknown", """Not checked."""),
            ("Model available", "unknown", """Not checked."""),
            ("Able to start a session", "unknown", """Not checked."""),
        ])
        + """<p class="provider-sub" style="margin-top:8px">First failing step: <b>Installed</b>.</p>"""
        + callout("DeepSeek Harness can’t start a session", """The bundled runtime needs repair. Your drafts, sessions and Orbyn profile are kept. Other providers stay available for Chat, Chief of Staff and Crew.""", "alert", link("Repair Orbyn", "provider-deepseek-repair-dialog", "primary") + """<button>Copy diagnostics</button><button>Recheck</button>""", "alert")
        + """<h3 class="provider-h">What Repair Orbyn does</h3>"""
        + """<ul class="key-list"><li>Restores the signed Orbyn runtime and validates its manifest before activation.</li><li>Keeps the Orbyn-owned ACP profile, saved sessions and unsent drafts.</li><li>Never runs an external installer, searches PATH, or falls back to a global DeepSeek CLI.</li><li>Leaves external installations and user data untouched.</li><li>Uses the app update or reinstall surface; this screen never runs an installer itself.</li></ul>"""
        + callout("Repair only. No Locate executable.", """DeepSeek Harness is bundled, so path picking is not offered. A missing or altered runtime is an Orbyn repair, not an engine installation. Other providers stay available while it is repaired.""", "", link("Readiness states", "provider-readiness-states") + link("Shared readiness record", "provider-readiness-shared"))
    )
    fix("provider-deepseek-repair", "DeepSeek Harness · Repair",
        """Round-31 Pass 638 aligned to app main 1362ef259 (ProviderPage RepairView + providerRuntimeArea + tests). Repair state: header Not ready, Copy diagnostics, Recheck, Repair Orbyn (Pass 640 Round-33 click-through: live app main a1016315e header shows Copy diagnostics, Recheck, Repair Orbyn; header Recheck added to repair + dialog/narrow frames); summary Last good probe None recorded, Last attempt 11:58, Failing at Installed, Evidence Live probe; Installed failed detail exact (node/LICENSE is missing form in frame; missing-runtime fixture and altered NOTICE detail captured via R33 route-intercepted fixtures; altered form: Orbyn’s bundled DeepSeek runtime is damaged (detail). Repair Orbyn to restore it.); later four stages Not checked.; footer First failing step: Installed.; alert title/body/actions app truth (Repair Orbyn/Copy diagnostics/Recheck; Other providers stay available...); What Repair Orbyn does 5 app bullets incl. Uses the app update or reinstall surface; Repair only callout actions Readiness states/Shared readiness record. Drift fixed vs prior last-good value/altered detail/Codex-list/extra bullet frame. Dialog state in provider-deepseek-repair-dialog; packaged capture blocked until W1 bundle.""", repair)
    deepseek_dialog = (
        """<div class="dialog-backdrop">"""
        + """<div class="provider-dialog" role="dialog" aria-modal="true" aria-label="Repair Orbyn">"""
        + """<div class="provider-dialog-head"><h3>Repair Orbyn</h3></div>"""
        + """<p>The bundled runtime needs repair. Repairing Orbyn restores the signed Orbyn runtime and validates its manifest before activation. Your drafts, sessions and the Orbyn-owned ACP profile are kept.</p>"""
        + """<ul class="key-list"><li>Restores the signed Orbyn runtime and validates its manifest before activation.</li><li>Keeps the Orbyn-owned ACP profile, saved sessions and unsent drafts.</li><li>Never runs an external installer, searches PATH, or falls back to a global DeepSeek CLI.</li><li>Leaves external installations and user data untouched.</li></ul>"""
        + """<p class="pw-muted">Repair uses Orbyn’s app update or reinstall surface. Other providers stay available while it is repaired.</p>"""
        + """<p>No Orbyn update is ready to install on this computer yet. Open app updates to download or reinstall Orbyn, then Recheck. This screen never runs an external installer or PATH runtime.</p>"""
        + """<div class="provider-dialog-foot"><button type="button" data-dialog-focus>Close</button><button type="button" class="primary">Open app updates</button></div></div></div>"""
    )
    repair_dialog = repair + deepseek_dialog
    fix("provider-deepseek-repair-dialog", "DeepSeek Harness · Repair · Repair Orbyn",
        """Round-31 Pass 638 new state aligned to app main 1362ef259 ProviderPage RepairDialog no-update branch: dialog aria-label/title Repair Orbyn (no question mark in update-unavailable branch; Repair Orbyn? confirm applies only when an update is ready, blocked with two-signed-version update UI). Body: The bundled runtime needs repair. Repairing Orbyn restores the signed Orbyn runtime and validates its manifest before activation. Your drafts, sessions and the Orbyn-owned ACP profile are kept. + 4 app bullets + Repair uses Orbyn’s app update or reinstall surface. Other providers stay available while it is repaired. + No Orbyn update is ready to install on this computer yet. Open app updates to download or reinstall Orbyn, then Recheck. This screen never runs an external installer or PATH runtime. Footer Close (focused) + Open app updates (primary, opens Settings → Maintenance; R33 live click-through round33-ui-clickthrough.md: Open app updates lands Maintenance update-unavailable; Close/Recheck/Open app updates exercised; page header Recheck added via repair base). Page behind is the repair state; no external installer/PATH. Packaged capture blocked; W1 bundle follow-up.""", repair_dialog)
    fix("provider-deepseek-repair-narrow", "DeepSeek Harness · Repair · narrow",
        """Narrow 420 px for the repaired DeepSeek state (Pass 640 Round-33: header Recheck added so actions match live a1016315e; wrap, summary strip and five readiness steps stack, alert/actions and bullets wrap, Repair only callout reachable; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-deepseek-repair.""", repair, narrow=True)
    fix("provider-deepseek-repair-dialog-narrow", "DeepSeek Harness · Repair · Repair Orbyn · narrow",
        """Narrow 420 px dialog for Repair Orbyn (update unavailable): title, body, bullets and footer Close/Open app updates stack and stay reachable; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-deepseek-repair-dialog.""", repair_dialog, narrow=True)

    # ---------------------------------------------------------------- Antigravity · installed but not usable
    anti_actions = """<button>Locate executable</button>""" + recheck + link("Sign in", "provider-antigravity-behavior", "primary")
    antigravity = (
        head("AG", """External CLI · chosen path ~/.local/bin/agy · v2.4.0""", "Installed · not usable", "wait", anti_actions)
        + tabs("Runtime")
        + """<div class="summary-strip"><span>Last probe <b>11:58</b></span><span>Failing at <b>Authenticated</b></span><span>Executable <b>~/.local/bin/agy</b> (yours)</span></div>"""
        + steps([
            ("Installed", "pass", """Passed · agy v2.4.0 found at the path you chose. Supported range 2.2 – 2.x."""),
            ("Reachable", "pass", """Passed · ACP handshake succeeded with agy acp. The standalone server is not used."""),
            ("Authenticated", "fail", """Failed · Session expired at 10:42. Sign in again in your browser.""", "First failing step"),
            ("Model available", "unknown", """Not checked · Models are read after sign-in."""),
            ("Able to start a session", "unknown", """Not checked."""),
        ])
        + callout("Installed does not mean usable", """The Antigravity app and ~/.local/bin/agy exist on this Mac, but Orbyn cannot authenticate, list models or start a session. Installed, reachable, authenticated, model available and able to start a session are separate steps.""", "warn", link("Sign in", "provider-antigravity-behavior", "primary") + """<button>Locate executable</button>""")
        + """<h3 class="provider-h">Role capabilities</h3>"""
        + caps([
            ("Follow-up", pill("Declared · not verified on 2.4.0", "wait")),
            ("Steer", pill("Unknown", "muted")),
            ("Stop", pill("Declared", "good")),
            ("Resume", pill("Unavailable", "muted")),
            ("Skills", pill("Unavailable", "muted")),
            ("Role fit", pill("Crew unavailable until sign-in", "wait")),
        ])
        + """<h3 class="provider-h">Runtime</h3>"""
        + facts([
            ("Executable", """~/.local/bin/agy · chosen by you"""),
            ("Execution host", """Local service · this Mac"""),
            ("Version", """2.4.0 · declared compatible"""),
            ("ACP entry", """agy acp"""),
            ("Last probe", """11:58 · 2 min ago"""),
            ("Quota", """Not reported until signed in"""),
        ])
        + callout("External providers can pick a path", """Locate executable is offered here because Antigravity is external. A path override that breaks is explained with alternatives; Orbyn never silently changes it. A repair reinstall is not offered for an authentication failure.""", "", link("Shared readiness record", "provider-readiness-shared") + link("After sign-in: Behavior", "provider-antigravity-behavior"))
    )
    fix("provider-antigravity", "Antigravity",
        """An installed app and executable are not a usable provider. Show the chosen executable, execution host, first failing step, role capabilities and recovery actions. Locate executable is only for external providers; installed-but-unusable must be visible for Antigravity and DeepSeek Harness.""", antigravity)

    # ---------------------------------------------------------------- Codex · Models and effort values
    codex_actions = refresh_models + recheck
    model_rows = [
        ("""<b>gpt-6-astra <span aria-label="Favorite">★</span></b>""", """Live list<small>Refreshed 11:52</small>""", """Text, image<small>Tools yes</small>""", """400,000""", """Default, Low, Medium, High, Max<small>Default: Medium</small>""", """<b>Work · Default model</b><small>Effort Medium (advertised)</small>"""),
        ("""<b>gpt-6-mini</b>""", """Live list<small>Refreshed 11:52</small>""", """Text, image<small>Tools yes</small>""", """200,000""", """Default, Low, Medium, High<small>Default: Low</small>""", """<b>Personal · Default model</b><small>Effort Low (advertised)</small>"""),
        ("""<b>atlas-custom-1</b> <span class="tag unknown">Custom</span>""", """Custom ID<small>Unverified</small>""", """Unknown<small>Until first response</small>""", """Unknown""", """Unknown<small>Not declared</small>""", """Not a default<small>Sent only after a successful request</small>"""),
        ("""<b>gpt-5-legacy</b> <span class="tag unavailable">Unavailable</span>""", """Stale<small>Last seen 14 Nov</small>""", """—""", """—""", """—""", """Saved choice preserved<small>Ask for a replacement before sending</small>"""),
    ]
    codex = (
        head("CX", """External CLI · 0.14.2 · Local service on this Mac""", "Ready", "good", codex_actions)
        + tabs("Models")
        + """<div class="summary-strip"><span>Account <b>Work · account login · w•••@example.com</b></span><span>Last refresh <b>11:52</b> (live)</span><span>Default effort <b>Medium (advertised)</b></span></div>"""
        + table(("Model", "Source", "Input & tools", "Context", "Reasoning values", "Default"), model_rows)
        + callout("No silent Medium override", """gpt-6-astra previously had Medium hard-coded. The selector now shows the model’s advertised default (Medium) and every supported effort value. The value sent is the one the user chose, and the advertised default is sent as the default sentinel.""", "warn")
        + callout("Stale and unavailable entries stay visible", """gpt-5-legacy is not in the last refresh. Its saved choice is preserved and a replacement is requested before sending. Orbyn does not substitute a different paid model on failure.""", "", link("Readiness states", "provider-readiness-shared"))
        + """<h3 class="provider-h">Custom model IDs</h3>"""
        + field("Model ID", "atlas-custom-1") + """<p class="provider-sub">Add a custom model ID only when the provider accepts it. A custom ID is unverified until a request succeeds; it never becomes a default automatically.</p>"""
        + controls(("Add custom model ID", "provider-codex"), ("Find a missing model", "provider-readiness-states"))
        + """<h3 class="provider-h">Accounts and defaults</h3>"""
        + facts([
            ("Work account", """Account login · w•••@example.com · default gpt-6-astra"""),
            ("Personal account", """API key · p•••@example.com · default gpt-6-mini"""),
            ("Favorites", """gpt-6-astra on Work; kept per account"""),
            ("Last refresh", """11:52 · live list · 2 accounts"""),
        ])
        + callout("Refresh does not spend tokens", """Refresh models asks the provider for its model list and sends no paid model traffic. A failed refresh keeps the last known list and its timestamp.""", "", """<button>Refresh models</button>""" + link("Connection and binding", "provider-opencode"))
    )
    fix("provider-codex", "Codex · Models",
        """List live models per account with source, inputs, tools, context limit, reasoning values and last refresh. Remove the silent Medium override for gpt-6-astra; show the advertised default. Preserve stale and custom entries visibly.""", codex)

    # ---------------------------------------------------------------- Claude Code · Behavior and prompt modifiers
    def np_head():
        return '<div class="pw-native-policy-head"><h3 class="pw-h">Permissions &amp; MCP</h3>' + pill("Read-only", "muted") + '<small class="pw-muted">Not editable here</small></div>'

    def np_section(owner, inner, *, locks_unknown="false", config_pointer="false", admin_managed="false", absent=False, reason="", reason_title="", notes=""):
        attrs = (' data-policy-section="mcp-permissions" data-owner="' + owner + '" data-read-only="true" data-locks-unknown="' + locks_unknown + '" data-config-pointer="' + config_pointer + '" data-admin-managed="' + admin_managed + '"')
        if absent:
            attrs += ' data-policy-absent="true"'
        body = np_head()
        if reason:
            body += '<div class="callout warn" role="note"><b>' + reason_title + '</b><p data-policy-reason="true">' + reason + '</p></div>'
        body += inner
        if notes:
            body += '<div data-policy-notes="true">' + notes + '</div>'
        return '<section class="pw-native-policy"' + attrs + '>' + body + '</section>'

    def np_pointer(note="Config edits model and effort only; MCP and permission settings are preserved there, not edited."):
        return ('<div class="pw-native-policy-pointer"><button type="button" class="pw-link-button" data-open-config="true">Open Config</button>'
                '<p class="pw-muted">' + note + '</p></div>')

    def np_row(kind, rows_html, attrs=""):
        return '<div data-policy-row="' + kind + '"' + attrs + '>' + rows_html + '</div>'

    mcp_claude_section = np_section("user",
        np_row("owner", pw_facts([("Owner", "You (user-owned profile)")])) + np_row("source", pw_facts([("Source", "Claude settings.json")]))
        + np_row("permissions",
            '<h4 class="pw-h">Permissions &amp; approval</h4>'
            + pw_facts([("Source", "Claude settings.json"), ("Default mode", "acceptEdits"), ("Allow rules", "4 rules"), ("Deny rules", "1 rule"), ("Ask rules", "2 rules"), ("Additional directories", "1 directory")]),
            ' data-permissions-configured="true"')
        + np_row("mcp",
            '<h4 class="pw-h">MCP servers</h4>'
            + pw_facts([("MCP servers", "2 servers"), ("Scope", "Project .mcp.json"), ("Source", "Project .mcp.json")])
            + '<ul class="pw-native-policy-list" aria-label="MCP servers reported by the provider"><li data-mcp-server="atlas-docs" data-transport="http"><b>atlas-docs</b><small>http</small></li><li data-mcp-server="design-files" data-transport="stdio"><b>design-files</b><small>stdio</small></li></ul>',
            ' data-mcp-count="2" data-mcp-scope="project" data-mcp-omitted="0"')
        + np_pointer(),
        notes='<p class="pw-muted">MCP is read from Project .mcp.json for the selected project; no project selected or no .mcp.json reads Not reported, and empty mcpServers reads 0 servers.</p><p class="pw-muted">Cloud-managed or macOS MDM requirements are not read by this service.</p>', config_pointer="true")

    mcp_absent_section = np_section("absent",
        '<p data-policy-absent="true">Not reported here. Edit MCP and permission settings in the provider&apos;s own configuration.</p>',
        absent=True)

    claude = (
        head("CC", """External CLI · 2.1.318 · Local service on this Mac""", "Ready · session unverified", "good", """<button>Locate executable</button>""" + recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Account <b>Claude Code · p•••@example.com</b></span><span>Effective model <b>Sonnet 4.6</b></span><span>Readback <b>not confirmed by the provider</b></span></div>"""
        + pw_facts([
            ("Effective selection", """Sonnet 4.6 · high"""),
            ("Saved account default", """generation sha256:b48ebaff"""),
            ("Readback", """not confirmed by the provider"""),
            ("Applies", """Next turn (a turn override applies now when no run is active)"""),
            ("Role fit", """Chat · Chief · Crew roles"""),
            ("Active login", """Signed in · p•••@example.com"""),
            ("Backend", """Anthropic API via Claude Code"""),
            ("Model alias", """Sonnet 4.6"""),
            ("Resolved model", """sonnet-4.6"""),
            ("Effective source", """Claude Code’s own settings; precedence is not read by Orbyn"""),
            ("Environment overrides", """Not reported by the service"""),
            ("Last read", """18:16 · live"""),
        ])
        + mcp_claude_section
        + """<h3 class="pw-h">Requested, sent and confirmed</h3>"""
        + pw_table(("Control", "Requested", "Sent", "Confirmed", "Offered", "Applies"), [
            ("""<b>Model</b><small>model</small>""", """Sonnet 4.6""", pw_code("model=sonnet-4.6"), pill("Unconfirmed", "wait"), """<small>Offered: Default, Sonnet 4.6, Opus 4.6 · Advertised default: Sonnet 4.6</small>""", """Next turn"""),
            ("""<b>Effort</b><small>effort</small>""", """High""", pw_code("effort=high"), pill("Unconfirmed", "wait"), """<small>Offered: Default, Low, Medium, High, Max · Advertised default: High</small>""", """Next turn"""),
        ], label="Requested, sent and confirmed values")
        + """<p class="pw-muted">Requested is the saved Orbyn-only account default; Sent and Confirmed come from the last actual turn for this connection and stay absent until a turn has run. Confirmed follows the engine’s declared readback; Unconfirmed means the provider did not report the applied value.</p>"""
        + """<h3 class="pw-h">Selection layers</h3>"""
        + selection_layers("Sonnet 4.6 · high", harness_selection="Sonnet 4.6 · High")
        + callout("Unconfirmed is a visible state, not a failure", """The provider did not report the applied value, so the value stays visible and reads Unconfirmed. Orbyn re-reads model controls after a model change and discards stale responses; it does not claim a value the provider did not confirm.""", "warn")
        + callout("Effort belongs to the current model", """Switching to another Claude model recomputes the offered effort values before anything is sent. A changed model drops the saved effort and options unless new ones are stated; a higher layer replaces all three, so a model switch never inherits a lower layer’s effort. A running attempt is not changed silently.""", "", link("Behavior contract", "provider-behavior"))
        + """<h3 class="pw-h">Prompt modifiers</h3>"""
        + pw_table(("Modifier", "Kind", "Requested", "Sent", "Confirmed"), [
            ("""<b>ultracode</b>""", """<b>Prompt text</b><small>Not a native setting</small>""", """Not set""", """Not sent""", pill("Not reportable", "muted")),
            ("""<b>ultrathink</b>""", """<b>Prompt text</b><small>Not a native setting</small>""", """Not set""", """Not sent""", pill("Not reportable", "muted")),
        ], label="Prompt modifiers")
        + callout("Keep prompt modifiers separate from native settings", """ultracode and ultrathink are prompt text and never appear as a confirmed effort or variant. Orbyn never injects them from a saved setting; they reach a model only when a person types them in a prompt.""", "warn")
        + callout("Only provider-native controls appear", """Effort is a provider-native enumeration. A thinking toggle, numeric budget, variant or service tier appears only where the model declares it. Permissions, MCP and tool controls appear only when the provider supports them. Not offered by this adapter: none listed.""", "warn", link("Project role defaults", "provider-role-defaults") + link("Shared readiness record", "provider-readiness-shared"))
    )
    fix("provider-claude", "Claude Code · Behavior",
        """Identify the active login, backend, alias and resolved model, then show requested/sent/confirmed values with Model and Offered columns and the five selection layers. Unconfirmed is visible; effort belongs to the current model and prompt modifiers stay separate from native settings. Round-25 Pass 634: Behavior gains the read-only Permissions & MCP section (W10 ProviderNativePolicy; W9 landing) — Project .mcp.json names/count/transport, permission mode + allow/deny/ask/additional-dir counts, Open Config only when config_pointer (model/effort only; MCP/permission keys preserved, not edited), no edits; existing behavior controls unchanged.""", claude)

    # ---------------------------------------------------------------- Pi · provider + model pair, Off and Minimal
    pi = (
        head("PI", """External CLI · 0.9.4 · Local service on this Mac""", "Ready", "good", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Account <b>Pi · w•••@example.com</b></span><span>Effective model <b>example/atlas-coder-2</b></span><span>Readback <b>declared by the capability matrix</b></span></div>"""
        + pw_facts([
            ("Effective selection", """example/atlas-coder-2 · max"""),
            ("Saved account default", """generation sha256:b2549f1"""),
            ("Readback", """declared by the capability matrix"""),
            ("Applies", """Next turn (a turn override applies now when no run is active)"""),
            ("Role fit", """Chat · Chief · Crew roles"""),
            ("Provider", """example"""),
            ("Endpoint", """Not reported by the service"""),
            ("Model", """atlas-coder-2"""),
            ("Pair", """Provider and model are selected together; changing one re-reads the other."""),
            ("Auth reference", """Provider’s own login; no secret in Orbyn"""),
            ("Last refresh", """18:16 · just now"""),
        ])
        + mcp_absent_section
        + """<h3 class="pw-h">Requested, sent and confirmed</h3>"""
        + pw_table(("Control", "Requested", "Sent", "Confirmed", "Offered", "Applies"), [
            ("""<b>Model</b><small>model</small>""", """example/atlas-coder-2""", """Not sent yet""", pill("Not checked", "muted"), """<small>Offered: Default, example/atlas-coder-2, example/atlas-mini · Advertised default: example/atlas-coder-2</small>""", """Next turn"""),
            ("""<b>Thinking effort</b><small>effort</small>""", """Max""", """Not sent — replacement requested""", pill("Not checked", "muted"), """<small>Offered: Default, Off, Minimal, Low, Medium, High · Advertised default: High</small>""", """Next turn"""),
        ], label="Requested, sent and confirmed values")
        + """<p class="pw-muted">Requested is the saved Orbyn-only account default; Sent and Confirmed come from the last actual turn for this connection and stay absent until a turn has run. Confirmed follows the engine’s declared readback; Unconfirmed means the provider did not report the applied value.</p>"""
        + """<h3 class="pw-h">Selection layers</h3>"""
        + selection_layers("example/atlas-coder-2 · max", harness_selection="example/atlas-coder-2 · High")
        + callout("Saved choice Max isn’t offered for example/atlas-coder-2", """<span class="pill wait">Replacement required</span> Max stays preserved and visible; Orbyn does not downgrade it to High and the service never silently falls back to the harness default. Choose an offered value below (or move to a model that offers it) and save; the choice is kept until you change it.""", "warn", """<button type="button">Choose a replacement</button>""" + """<button type="button">See thinking map</button>""")
        + callout("Off is not Default, and Minimal is not Low", """Default omits the value or sends the advertised default sentinel. Off sends the explicit disabled value. Minimal is preserved as its own value and never merged into Low. A provider that does not offer a value cannot receive it.""", "", link("Other providers", "provider-behavior-variant"))
        + """<h3 class="pw-h">Thinking for this model</h3>"""
        + pw_table(("Model on example", "Thinking values", "Exclusions"), [
            ("""<b>atlas-coder-2</b><small>Current</small>""", """Default · Off · Minimal · Low · Medium · High""", """Max excluded"""),
            ("""<b>atlas-mini</b>""", """Default · Off · Low · High""", """Minimal and Medium excluded"""),
            ("""<b>atlas-reasoner</b>""", """Default · Minimal · Low · Medium · High""", """Max excluded"""),
        ], label="Thinking values per model")
        + callout("A pair change re-reads the map", """Changing the provider or model re-reads the offered thinking values before anything is sent. A saved choice that the new pair does not offer is preserved visibly until replaced; stale model responses are discarded.""", "", """<button>Recheck thinking map</button>""" + link("Connection binding", "provider-connection-binding") + link("Project role defaults", "provider-role-defaults"))
    )
    fix("provider-pi", "Pi · Behavior",
        """Provider and model are one pair. Show requested/sent/confirmed values with Model and Offered columns and the five selection layers; keep Off and Minimal, respect per-model exclusions and preserve an unavailable saved Max visibly with Replacement required until it is replaced.""", pi)

    # ---------------------------------------------------------------- OpenCode · Connections and multiple accounts
    add_account = """<div class="controls"><button>Native login</button><button>API key</button><button>Cloud profile</button><button>Compatible endpoint</button></div>"""
    work_account = (
        """<div class="task-detail"><div class="task-meta"><h3>Work · compatible endpoint</h3>""" + pill("Active", "good") + """<span class="grow"></span><button>Test connection</button><button>Rename</button><button>Disconnect</button></div>"""
        + facts([
            ("Masked alias", """w•••@example.com"""),
            ("Backend", """OpenCode server"""),
            ("Protocol", """OpenAI-compatible chat completions"""),
            ("Endpoint", """https://api.example.com/v1"""),
            ("Organization", """Example Org"""),
            ("Project", """atlas-work"""),
            ("Credential", """Secret store alias work-key · bound to api.example.com"""),
            ("Default model", """atlas-coder-2 · variant balanced"""),
        ])
        + callout("Credential bound to this endpoint", """work-key is sent only to api.example.com. Changing the endpoint does not move the credential: Orbyn asks you to bind it explicitly before any request goes to the new address.""", "warn", link("See endpoint change", "provider-connection-binding", "primary"))
        + """<p class="provider-sub">Model controls for this account: <b>atlas-coder-2</b> · variants balanced, fast, deep · context 256k · $4/M input · $12/M output.</p></div>"""
    )
    personal_account = (
        """<div class="task-detail"><div class="task-meta"><h3>Personal · native login</h3>""" + pill("Connected", "good") + """<span class="grow"></span><button>Test connection</button><button>Disconnect</button></div>"""
        + facts([
            ("Masked alias", """p•••@example.com"""),
            ("Backend", """OpenCode server"""),
            ("Protocol", """OpenCode session"""),
            ("Endpoint", """Provider default"""),
            ("Organization / project", """—"""),
            ("Credential", """Native login session held by OpenCode"""),
            ("Default model", """atlas-coder-2 · variant balanced"""),
        ])
        + """<p class="provider-sub">The same model ID offers different controls and prices here: variants balanced, fast · context 128k · $2/M input · $6/M output.</p></div>"""
    )
    opencode = (
        head("OC", """External server · 1.2.0 · Local service on this Mac""", "Ready", "good", """<button>Test connection</button>""")
        + tabs("Connections")
        + callout("Accounts are separate choices", """The same model ID on two accounts can expose different variants, controls and prices. Orbyn keys capabilities by account, backend, endpoint, model and configuration generation; switching accounts never copies a default, variant or price.""", "", "")
        + work_account + personal_account
        + """<h3 class="provider-h">Add an account</h3>"""
        + """<p class="provider-sub">Choose how the account authenticates. Orbyn stores credentials in the approved secret store or uses the provider’s own login; public settings never contain the secret.</p>""" + add_account
        + callout("Not the same as the direct API", """An OpenCode session on a compatible endpoint is distinct from using that provider’s API directly, and a DeepSeek Harness session on a third-party model is distinct from the DeepSeek API. Each keeps its own backend, accounting and controls.""", "", link("Readiness", "provider-readiness-shared") + link("Variants and tiers", "provider-behavior-variant"))
    )
    fix("provider-opencode", "OpenCode · Connections",
        """Multiple accounts on one provider. Show the masked alias, backend, protocol, endpoint, organization or project and credential binding. The same model ID on two accounts keeps separate controls and prices. Never send a credential to a changed endpoint without explicit binding.""", opencode)

    # ---------------------------------------------------------------- Endpoint change and explicit credential binding
    binding = (
        head("OC", """Work · compatible endpoint · changing endpoint""", "Needs confirmation", "wait")
        + tabs("Connections")
        + callout("Send work-key to a new endpoint?", """The credential work-key is bound to api.example.com. The new endpoint is gateway.example.com. Orbyn will not send the credential to the new address until you bind it explicitly.""", "alert")
        + """<div class="task-detail"><h3>What changes if you bind</h3>"""
        + facts([
            ("Saved binding", """https://api.example.com/v1 · api.example.com"""),
            ("Entered endpoint", """https://gateway.example.com/v1 · gateway.example.com"""),
            ("Credential alias", """work-key · Orbyn secret store"""),
            ("Scope", """This account only; other accounts keep their bindings"""),
            ("Money spent", """None: binding and testing send no paid model traffic"""),
            ("Protocol", """OpenAI-compatible chat completions"""),
        ])
        + """<ul class="key-list"><li>Cancel keeps the saved endpoint api.example.com and leaves work-key untouched.</li><li>Use a different credential picks another saved secret for gateway.example.com.</li><li>Bind work-key explicitly moves the binding, then the next request may use it.</li></ul></div>"""
        + controls(("Cancel · keep api.example.com", "provider-opencode", "primary"), ("Use a different credential", "provider-opencode"), ("Bind work-key to gateway.example.com", "provider-opencode", "bad"))
        + callout("The previous binding is not silently replaced", """Orbyn writes the new binding only after the explicit choice. A failed test or refused authentication leaves the account failing with Sign in or another credential; it never falls back to a different credential or endpoint automatically.""", "", link("Back to connections", "provider-opencode") + link("Readiness states", "provider-readiness-states"))
    )
    fix("provider-connection-binding", "OpenCode · Endpoint change",
        """Never send a credential to a changed endpoint without explicit binding. Keep the saved endpoint, allow cancelling or choosing another credential, and state exactly what the binding changes and what it does not spend.""", binding)

    # ---------------------------------------------------------------- DeepSeek Harness · Behavior: requested, sent, confirmed
    behavior = (
        head("DSH", """Bundled runtime · Orbyn-owned ACP profile · Local service on this Mac""", "Ready", "good", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Account <b>DeepSeek Harness</b></span><span>Effective model <b>deepseek-chat</b></span><span>Readback <b>declared by the capability matrix</b></span></div>"""
        + pw_facts([
            ("Effective selection", """deepseek-chat · high"""),
            ("Saved account default", """generation sha256:a4dae2ca"""),
            ("Readback", """declared by the capability matrix"""),
            ("Applies", """Next turn (a turn override applies now when no run is active)"""),
            ("Role fit", """Chat only"""),
        ])
        + mcp_absent_section
        + """<h3 class="pw-h">Requested, sent and confirmed</h3>"""
        + pw_table(("Control", "Requested", "Sent", "Confirmed", "Offered", "Applies"), [
            ("""<b>Model</b><small>model</small>""", """deepseek-chat""", pw_code("model=deepseek-chat"), pill("deepseek-chat", "good"), """<small>Offered: Default, deepseek-chat, deepseek-reasoner · Advertised default: deepseek-chat</small>""", """Next turn"""),
            ("""<b>Reasoning effort</b><small>config:reasoning_effort</small>""", """High""", pw_code("effort=high"), pill("High", "good"), """<small>Offered: Default, Off, Low, Medium, High · Advertised default: High</small>""", """Next turn"""),
        ], label="Requested, sent and confirmed values")
        + """<p class="pw-muted">Requested is the saved Orbyn-only account default; Sent and Confirmed come from the last actual turn for this connection and stay absent until a turn has run. Confirmed follows the engine’s declared readback; Unconfirmed means the provider did not report the applied value. Service notes: The control claims for this runtime version are unverified.</p>"""
        + """<h3 class="pw-h">Selection layers</h3>"""
        + selection_layers("deepseek-chat · high", harness_selection="deepseek-chat · High")
        + callout("Model switch invalidates effort", """Switching models recomputes the offered values before anything is sent. A changed model drops the saved effort and options unless new ones are stated; a higher layer replaces all three, so a model switch never inherits a lower layer’s effort.""", "", "")
        + callout("Default and Off are different", """Default clears the saved value (or sends the advertised default sentinel). Off sends the explicit disabled value. The selector keeps them separate, and explicit Off is never collapsed into Default.""", "", link("Pi Off and Minimal", "provider-pi"))
        + callout("Only provider-native controls appear", """Effort is a provider-native enumeration. A thinking toggle, numeric budget, variant or service tier appears only where the model declares it. Permissions, MCP and tool controls appear only when the provider supports them. Not offered by this adapter: none listed.""", "warn", link("Config ownership", "provider-config") + link("Project role defaults", "provider-role-defaults"))
        + """<h3 class="pw-h">Account default</h3>"""
        + """<div class="pw-box"><b>Orbyn-only account default for DeepSeek Harness</b><p>Saves only Orbyn’s own default for this connection; provider files stay untouched. A changed model drops the saved effort and options unless you state new ones here. Effort Default clears it; Off stays explicit. The next turn uses the saved default unless a higher layer (turn override, pinned assignment or project role) applies.</p><div class="pw-inline-form"><label class="pw-field">Account default model<select><option>deepseek-chat</option><option>deepseek-reasoner</option></select></label><label class="pw-field">Account default reasoning effort<select><option>Default</option><option>Off</option><option>Low</option><option>Medium</option><option selected>High</option></select></label><div class="pw-controls"><button type="button" class="primary">Save account default</button><button type="button">Clear</button></div></div></div>"""
        + callout("Project role defaults", """A project role default applies when no turn override or pinned assignment exists: turn override → pinned assignment → project role → account default → harness default. Manage the compact project role table and add or replace a role default in its own frame.""", "", link("Edit project role defaults", "provider-role-defaults", "primary"))
    )
    fix("provider-behavior", "DeepSeek Harness · Behavior",
        """Show requested, sent and confirmed values with Model, Offered and Applies columns, then the five selection layers. Explicit Off is different from Default. Applying now, next turn or after restart is stated per control. The account default editor writes only Orbyn’s default; project role defaults are managed separately. Round-25 Pass 634: Behavior also shows the read-only Permissions & MCP absent copy (native_policy absent; Not reported here. Edit MCP and permission settings in the provider's own configuration.) — no edit controls.""", behavior)

    # ---------------------------------------------------------------- DeepSeek Harness · Behavior: stale write reload
    stale_behavior = (
        head("DSH", """Bundled runtime · Orbyn-owned ACP profile · Local service on this Mac""", "Ready", "good", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Account <b>DeepSeek Harness</b></span><span>Effective model <b>deepseek-chat</b></span><span>Readback <b>declared by the capability matrix</b></span></div>"""
        + pw_facts([
            ("Effective selection", """deepseek-chat · high"""),
            ("Saved account default", """generation sha256:changed · re-read after the refusal"""),
            ("Readback", """declared by the capability matrix"""),
            ("Applies", """Next turn (a turn override applies now when no run is active)"""),
            ("Role fit", """Chat only"""),
        ])
        + mcp_absent_section
        + """<h3 class="pw-h">Requested, sent and confirmed</h3>"""
        + pw_table(("Control", "Requested", "Sent", "Confirmed", "Offered", "Applies"), [
            ("""<b>Model</b><small>model</small>""", """deepseek-chat""", pw_code("model=deepseek-chat"), pill("deepseek-chat", "good"), """<small>Offered: Default, deepseek-chat, deepseek-reasoner · Advertised default: deepseek-chat</small>""", """Next turn"""),
            ("""<b>Reasoning effort</b><small>config:reasoning_effort</small>""", """High""", pw_code("effort=high"), pill("High", "good"), """<small>Offered: Default, Off, Low, Medium, High · Advertised default: High</small>""", """Next turn"""),
        ], label="Requested, sent and confirmed values")
        + """<p class="pw-muted">Requested is the saved Orbyn-only account default; Sent and Confirmed come from the last actual turn for this connection and stay absent until a turn has run. Confirmed follows the engine’s declared readback; Unconfirmed means the provider did not report the applied value.</p>"""
        + """<h3 class="pw-h">Selection layers</h3>"""
        + selection_layers("deepseek-chat · high", harness_selection="deepseek-chat · High")
        + """<h3 class="pw-h">Account default</h3>"""
        + """<div class="pw-box"><b>Orbyn-only account default for DeepSeek Harness</b><p>Saves only Orbyn’s own default for this connection; provider files stay untouched. A changed model drops the saved effort and options unless you state new ones here. Effort Default clears it; Off stays explicit.</p><div class="pw-inline-form"><label class="pw-field">Account default model<select><option selected>deepseek-chat</option><option>deepseek-reasoner</option></select></label><label class="pw-field">Account default reasoning effort<select><option>Default</option><option>Off</option><option>Low</option><option>Medium</option><option selected>High</option></select></label><div class="pw-controls"><button type="button" class="primary">Save account default</button><button type="button">Clear</button></div></div></div>"""
        + callout("Account default wasn’t saved", """The saved model choice changed since it was read. The new view is shown; review it and save again. Nothing was written by the refused save; the reloaded generation is now shown, and a second save sends the fresh expected generation.""", "alert", "", "alert")
        + """<p class="pw-muted">A 409 model_generation_stale re-reads the view and discards the refused write. A second save after reviewing the reloaded values succeeds; no silent overwrite and no preference write happens on the refusal.</p>"""
    )
    fix("provider-behavior-stale", "DeepSeek Harness · Behavior after a stale save",
        """A 409 model_generation_stale on Save account default writes nothing, re-reads the view and shows “Account default wasn’t saved · The saved model choice changed since it was read. The new view is shown; review it and save again.” The reloaded generation is visible and a second save sends the fresh expected generation.""", stale_behavior)
    # ---------------------------------------------------------------- OpenCode · Behavior: named variant and service tier
    variant = (
        head("OC", """External server · 2.2.5 · Local service on this Mac""", "Ready", "good", recheck)
        + tabs("Behavior")
        + """<div class="chips" role="group" aria-label="Account"><button type="button" class="chip ok" aria-pressed="true">Work</button><button type="button" class="chip" aria-pressed="false">Personal</button></div>"""
        + """<div class="summary-strip"><span>Account <b>Work · w•••@example.com</b></span><span>Effective model <b>atlas-coder-2</b></span><span>Readback <b>declared by the capability matrix</b></span></div>"""
        + pw_facts([
            ("Effective selection", """atlas-coder-2 · team-review"""),
            ("Saved account default", """generation sha256:b2717d92"""),
            ("Readback", """declared by the capability matrix"""),
            ("Applies", """Next turn (a turn override applies now when no run is active)"""),
            ("Role fit", """Chat · Chief · Crew roles"""),
        ])
        + mcp_absent_section
        + """<h3 class="pw-h">Requested, sent and confirmed</h3>"""
        + pw_table(("Control", "Requested", "Sent", "Confirmed", "Offered", "Applies"), [
            ("""<b>Model</b><small>model</small>""", """atlas-coder-2""", pw_code("model=atlas-coder-2"), pill("atlas-coder-2", "good"), """<small>Offered: Default, atlas-coder-2, atlas-mini · Advertised default: atlas-coder-2</small>""", """Next turn"""),
            ("""<b>Variant</b><small>effort</small>""", """team-review (not offered)""", pw_code("effort=team-review"), pill("Unconfirmed", "wait"), """<small>Offered: Default, balanced, fast, deep · Advertised default: balanced</small>""", """Next turn"""),
            ("""<b>Service tier</b><small>service_tier</small>""", """Default""", """Default (omitted or sentinel)""", pill("Standard", "good"), """<small>Offered: Default, Standard, priority · Advertised default: Standard</small>""", """Next turn"""),
        ], label="Requested, sent and confirmed values")
        + """<p class="pw-muted">Requested is the saved Orbyn-only account default; Sent and Confirmed come from the last actual turn for this connection and stay absent until a turn has run. Confirmed follows the engine’s declared readback; Unconfirmed means the provider did not report the applied value.</p>"""
        + """<h3 class="pw-h">Selection layers</h3>"""
        + selection_layers("atlas-coder-2 · team-review", harness_selection="atlas-coder-2 · balanced")
        + callout("Saved choice team-review isn’t offered for atlas-coder-2", """<span class="pill wait">Replacement required</span> team-review stays preserved and visible; Orbyn does not downgrade it to balanced and the service never silently falls back to the harness default. Choose an offered value below (or move to a model that offers it) and save; the choice is kept until you change it.""", "warn", """<button type="button">Choose a replacement</button>""" + """<button type="button">See thinking map</button>""")
        + callout("Controls and prices belong to the account", """On another account the same model ID can offer different variants, context and prices. Switching accounts does not copy a variant or tier. Prices are not reported by the service in this view.""", "warn", link("Compare accounts", "provider-opencode"))
        + callout("Variant is not effort", """Where the model also exposes a reasoning effort, that control stays separate from the variant and the service tier. Each field has its own requested, sent, confirmed and applies value.""", "", link("Pi thinking map", "provider-pi") + link("Project role defaults", "provider-role-defaults"))
    )
    fix("provider-behavior-variant", "OpenCode · Behavior",
        """Variant and service tier are separate fields with Model/Offered columns and the five selection layers. Preserve a saved variant the model no longer offers: show it as Unconfirmed with Replacement required, never silently downgraded; keep controls per account and model. Round-25 Pass 634: Behavior also shows the read-only Permissions & MCP absent copy (native_policy absent) — no edit controls.""", variant)

    # ---------------------------------------------------------------- Antigravity · Behavior after sign-in
    anti_behavior = (
        head("AG", """External CLI · ~/.local/bin/agy · v2.4.0""", "Ready", "good", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Account <b>Antigravity · p•••@example.com</b></span><span>Effective model <b>antigravity-pro</b></span><span>Readback <b>not confirmed by the provider</b></span></div>"""
        + pw_facts([
            ("Effective selection", """antigravity-pro · high"""),
            ("Saved account default", """generation sha256:4c30f789"""),
            ("Readback", """not confirmed by the provider"""),
            ("Applies", """Next turn (a turn override applies now when no run is active)"""),
            ("Role fit", """Chat only"""),
        ])
        + mcp_absent_section
        + """<h3 class="pw-h">Requested, sent and confirmed</h3>"""
        + pw_table(("Control", "Requested", "Sent", "Confirmed", "Offered", "Applies"), [
            ("""<b>Model</b><small>model</small>""", """antigravity-pro""", pw_code("model=antigravity-pro"), pill("antigravity-pro", "good"), """<small>Offered: Default, antigravity-pro, antigravity-fast · Advertised default: antigravity-pro</small>""", """Next turn"""),
            ("""<b>Thought level</b><small>effort</small>""", """High""", pw_code("effort=high"), pill("Unconfirmed", "wait"), """<small>Offered: Default, Low, Medium, High · Advertised default: High</small>""", """Next turn"""),
        ], label="Requested, sent and confirmed values")
        + """<p class="pw-muted">Requested is the saved Orbyn-only account default; Sent and Confirmed come from the last actual turn for this connection and stay absent until a turn has run. Confirmed follows the engine’s declared readback; Unconfirmed means the provider did not report the applied value.</p>"""
        + """<h3 class="pw-h">Selection layers</h3>"""
        + selection_layers("antigravity-pro · high", harness_selection="antigravity-pro · High")
        + callout("A CLI command is not an ACP option", """The CLI’s effort command does not establish that the ACP option applies. The matrix declares Confirmed, but the reasoning option has no stable option id, so the applied value cannot be read back; Orbyn shows Unconfirmed (lead decision) and re-reads after the next turn. It never presents the CLI value as confirmed.""", "warn")
        + callout("Effort is scoped to the current model", """Switching to antigravity-fast, which offers Default, Low and Medium, recomputes the offered values. High is not offered there, so it stays preserved and asks for a replacement before sending. Effort refreshes after every model switch.""", "warn", link("Sign-in state", "provider-antigravity", "primary") + link("Limits and quota", "usage-limits-providers"))
        + callout("What this adapter does not declare", """Antigravity exposes no provider-native MCP or tool controls through this ACP option. Orbyn shows what it can verify and does not copy controls from another engine. Quota appears in Limits only where the provider reports it.""", "", link("Role capabilities", "provider-antigravity"))
    )
    fix("provider-antigravity-behavior", "Antigravity · Behavior",
        """After sign-in, effort is scoped to the current model and refreshed after switching. The matrix declares Confirmed but there is no stable option id, so show Unconfirmed; never treat the CLI effort command as proof of the ACP option. Round-25 Pass 634: Behavior also shows the read-only Permissions & MCP absent copy (native_policy absent) — no edit controls.""", anti_behavior)

    # ---------------------------------------------------------------- Project role defaults (compact editor)
    role_defaults = (
        head("PI", """External CLI · 0.9.4 · Local service on this Mac""", "Ready", "good", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Account <b>Pi · w•••@example.com</b></span><span>Effective model <b>example/atlas-coder-2</b></span><span>Readback <b>declared by the capability matrix</b></span></div>"""
        + pw_facts([
            ("Project", """Atlas"""),
            ("Saved role defaults", """3"""),
            ("Layer preview", """reviewer · project role applied"""),
            ("Applies", """turn override → pinned assignment → project role → account default → harness default"""),
        ])
        + mcp_absent_section
        + """<h3 class="pw-h">Project role defaults</h3>"""
        + """<p class="pw-muted">A project role default applies when no turn override or pinned assignment exists: turn override → pinned assignment → project role → account default → harness default. A higher layer supplies its own model, effort and options. Values are validated against Pi’s model list.</p>"""
        + """<div class="pw-inline-form"><label class="pw-field">Role default project<select><option selected>Atlas</option><option>Beta</option></select></label><label class="pw-field">Layer preview role<select><option>No role (project role not applied)</option><option selected>reviewer</option><option>builder</option><option>chief</option></select></label></div>"""
        + pw_table(("Role", "Provider", "Saved selection", "Actions"), [
            ("""<b>reviewer</b> """ + pill("Layer preview", "good"), """example""", """atlas-coder-2 · high""", """<button type="button">Remove…</button>"""),
            ("""<b>builder</b> """ + pill("Replacement required", "wait"), """example""", """atlas-coder-2 · max""", """<button type="button">Remove…</button>"""),
            ("""<b>chief</b>""", """example""", """atlas-coder-2 · low""", """<button type="button">Remove…</button>"""),
        ], label="Project role defaults")
        + callout("Saved choice Max isn’t offered for example/atlas-coder-2", """<span class="pill wait">Replacement required</span> Max stays preserved and visible; Orbyn does not downgrade it to High and the service never silently falls back to the harness default. With Layer preview role set to builder, the behavior table shows the saved role layer as Unconfirmed and asks for a replacement; the choice is kept until changed.""", "warn", """<button type="button">Choose a replacement</button>""" + """<button type="button">See thinking map</button>""")
        + """<div class="pw-box"><b>Add or replace a role default</b><p>Saving replaces the selection for that role: example · Pi. A bad slug is refused before any request.</p><div class="pw-inline-form"><label class="pw-field">Role slug<input value="builder" spellCheck="false" placeholder="reviewer"></label><label class="pw-field">Role default model<select><option>atlas-coder-2</option><option>atlas-mini</option></select></label><label class="pw-field">Role default effort<select><option>Default</option><option>Off</option><option>Minimal</option><option>Low</option><option>Medium</option><option>High</option></select></label><div class="pw-controls"><button type="button" class="primary">Save role default</button></div></div></div>"""
        + """<p class="pw-muted">Turn overrides and pinned assignments belong to threads and Crew and stay read-only here. Saving or removing a role default re-reads the behavior view and the role list; nothing else changes. Changing the layer preview role adds the project role layer to the behavior read.</p>"""
        + callout("Layer preview shows a saved role as applied", """With reviewer selected, the project role layer is applied and the account default is not; the behavior table and selection layers show that readback. Clear the preview role to see the account default and harness default in effect.""", "", link("Back to Pi behavior", "provider-pi", "primary"))
    )
    fix("provider-role-defaults", "Pi · Project role defaults",
        """Compact project role-defaults editor at the end of Behavior: project selector and layer preview role, a role table (role, provider, saved selection, Remove), and an add-or-replace form for role slug, model and effort. A saved selection the model no longer offers stays preserved and reads Replacement required (here Max on atlas-coder-2); it is never silently downgraded. Turn overrides and pinned assignments stay read-only here.""", role_defaults)

    # ---------------------------------------------------------------- Config ownership
    def snapshot_box(generation, *, title="Previous version · snapshot available", sha="7c1e…9a2d", written="22:31", show_action=True):
        action = ("""<div class="pw-controls"><button type="button">Restore previous version</button><span class="pw-muted">Person-only · local-only · confirm names """ + written + """ · one snapshot · 7 days</span></div>""") if show_action else ""
        return (f"""<div class="pw-box"><b>{title}</b><p>One private snapshot per profile: the exact bytes Orbyn replaced in the last successful write or reset, including comments and unknown fields. <b>Written {written}</b> · <b>sha256 {sha}</b> · <b>restores over generation {generation}</b>. Kept for <b>7 days</b>; ignored after that and replaced by the next successful write. <b>Restore is Person-only and local-only</b>: it asks for confirmation naming this snapshot time, re-reads the profile, validates the snapshot and writes atomically. A stale generation returns <b>409 config_conflict</b> and writes nothing; a changed lock returns 409 config_locked; an expired or missing snapshot returns 404 no_previous_version, and a malformed snapshot returns 422 previous_unreadable. A successful restore removes the snapshot; it never runs automatically.</p>{action}</div>""")

    def confirm_frame(key, title, note, provider_title, provider_content, dialog_html):
        if key in MCP_REFRESH:
            provider_content = mcp_refresh(key, provider_content)
        body = panel(key, provider_title, provider_content, "providers") + f"""<div class="dialog-backdrop">{dialog_html}</div>"""
        add("Providers", key, title, note, body)

    def restore_dialog(time="22:31", sha="7c1e…9a2d", generation="sha256:codex-7f3a"):
        return ("""<div class="provider-dialog" role="dialog" aria-modal="true" aria-label="Restore the version from """ + time + """?">"""
                + """<div class="provider-dialog-head"><h3>Restore the version from """ + time + """?</h3></div>"""
                + """<p>The current profile (<b>~/.codex/config.toml</b>) will be replaced by the snapshot taken at <b>""" + time + """</b> (sha256 """ + sha + """). The snapshot is removed after a successful restore; a stale generation is refused without writing anything. Comments and unknown fields in the snapshot are restored exactly.</p>"""
                + """<p>Restore re-reads the profile and sends generation <b>""" + generation + """</b> as expected_generation. Nothing runs automatically.</p>"""
                + """<div class="provider-dialog-foot"><button type="button">Cancel</button><button type="button" class="danger">Restore version</button></div></div>""")

    def codex_top(edit=False, name="config", notice=""):
        own_orbyn = "" if edit else " checked"
        own_edit = " checked" if edit else ""
        note = "Edit a managed key below, then preview before writing. Nothing is written until you apply the preview." if edit else "Nothing is written in this view. Choose Edit supported profile to prepare a change."
        return (head("CX", """External CLI · 0.14.2 · Local service on this Mac""", "Ready", "good", recheck)
                + tabs("Config")
                + notice
                + callout("Ownership is an explicit choice", """Orbyn-only defaults is the safe default: Orbyn applies model, effort and variant in its own session and never edits provider files. Editing a supported profile is deliberate and always previewed before writing.""", "", "")
                + f"""<div class="history-boundary"><label><input type="radio" name="ownership-{name}"{own_orbyn}><span><b>Orbyn-only defaults</b><small>Provider files stay untouched; Orbyn applies the saved values itself.</small></span></label><label><input type="radio" name="ownership-{name}"{own_edit}><span><b>Edit supported profile</b><small>~/.codex/config.toml · supported · preview, validate, write atomically.</small></span></label></div>"""
                + f"""<p class="pw-muted">{note}</p>""")

    def codex_effective(model, effort, prior, restore, approval=("on-request", "Profile file", "—", "on-request", "—"), sandbox=("workspace-write", "Profile file", "—", "workspace-write", "—")):
        return ("""<h3 class="pw-h">Effective configuration</h3>"""
                + pw_facts([
                    ("Effective source", """Orbyn defaults + profile work"""),
                    ("Profile path", """~/.codex/config.toml"""),
                    ("Locks", """None reported"""),
                    ("Overrides", """Active profile work overrides base values"""),
                    ("Compatibility", """Supported TOML · preview and validate available"""),
                    ("Prior version", prior),
                    ("Restore", restore),
                ])
                + pw_table(("Key", "Effective", "Source", "Orbyn default", "Profile value", "Overridden or locked"), [
                    ("""<b>Model</b><small>model</small>""", f"""<b>{model[0]}</b>""", f"""{model[1]}""", f"""{model[2]}""", f"""{model[3]}""", f"""{model[4]}"""),
                    ("""<b>Reasoning effort</b><small>model_reasoning_effort</small>""", f"""<b>{effort[0]}</b>""", f"""{effort[1]}""", f"""{effort[2]}""", f"""{effort[3]}""", f"""{effort[4]}"""),
                    ("""<b>Approval policy</b><small>approval_policy</small>""", f"""<b>{approval[0]}</b>""", f"""{approval[1]}""", f"""{approval[2]}""", f"""{approval[3]}""", f"""{approval[4]}"""),
                    ("""<b>Sandbox mode</b><small>sandbox_mode</small>""", f"""<b>{sandbox[0]}</b>""", f"""{sandbox[1]}""", f"""{sandbox[2]}""", f"""{sandbox[3]}""", f"""{sandbox[4]}"""),
                ], label="Effective configuration")
                + """<ul class="pw-key-list"><li>The active profile work overrides base values; an edit goes to whichever sets the key.</li><li>MCP keys are preserved by Config ownership; they are not edited here and are never echoed in this view.</li></ul>""")

    def codex_edit(model_value="gpt-6-max", effort_value="medium", model_eff="gpt-6-mini", effort_eff="medium", path="~/.codex/config.toml", approval_value="on-request", sandbox_value="workspace-write", approval_eff="on-request", sandbox_eff="workspace-write"):
        def _sel(options, value):
            return "".join("<option" + (" selected" if o == value else "") + ">" + o + "</option>" for o in options)
        return ("""<h3 class="pw-h">Edit managed keys</h3>"""
                + f"""<div class="pw-box"><b>{path}</b><p>Only Orbyn-managed keys are shown; every other key, table and comment stays untouched and is never echoed here. Clear a value to remove that key from the profile.</p><div class="pw-inline-form">"""
                + f"""<label class="pw-field">Model (model)<input value="{model_value}" spellCheck="false"><small>Effective now: {model_eff}. Empty removes the key from the profile.</small></label>"""
                + f"""<label class="pw-field">Reasoning effort (model_reasoning_effort)<input value="{effort_value}" spellCheck="false"><small>Effective now: {effort_eff}. Empty removes the key from the profile.</small></label>"""
                + f"""<label class="pw-field">Approval policy (approval_policy)<select>{_sel(["Not set", "untrusted", "on-request", "never"], approval_value)}</select><small>Effective now: {approval_eff}. Choosing Not set sends null to clear the key.</small></label>"""
                + f"""<label class="pw-field">Sandbox mode (sandbox_mode)<select>{_sel(["Not set", "read-only", "workspace-write", "danger-full-access"], sandbox_value)}</select><small>Effective now: {sandbox_eff}. Choosing Not set sends null to clear the key.</small></label>"""
                + """</div></div>"""
                + """<div class="pw-controls"><button type="button" class="primary">Preview changes</button><button type="button">Reset to Orbyn defaults</button><button type="button" disabled>Open profile file</button><span class="pw-muted">Opening a file in an editor isn’t available from this service yet; the profile path is shown above.</span></div>""")

    def codex_preview():
        return ("""<h3 class="pw-h">Preview changes</h3>"""
                + """<div class="pw-box"><b>~/.codex/config.toml</b><p>1 managed key would change. Nothing is written yet.</p>"""
                + pw_table(("Key", "Profile before", "Profile after", "Effective before", "Effective after"), [
                    ("""<b>Model</b><small>model</small>""", """gpt-6-mini""", """<b>gpt-6-max</b>""", """gpt-6-mini""", """<b>gpt-6-max</b>"""),
                ], label="Preview changes")
                + """<div class="pw-tags"><span class="pill sm good">Comments preserved</span><span class="pill sm good">Unknown fields preserved</span></div><div class="pw-controls"><button type="button" class="primary">Apply changes</button><button type="button">Discard preview</button></div></div>""")

    rules_callouts = (
        callout("Write rules for a supported profile", """Re-read before writing. Detect conflicts and show both versions. Preserve comments and unknown fields. Validate. Write atomically. Recover the prior version on failure. No silent global edits. When editing is unsupported, offer Open native configuration instead and leave the file to the provider. Restore previous version restores the exact prior bytes after a re-read and validation; it is Person-only, never automatic, and a stale generation is refused with 409 config_conflict.""", "warn", link("Readiness states", "provider-readiness-states") + link("Shared readiness record", "provider-readiness-shared"))
        + callout("If the file changes on disk", """The Config tab reads the effective values and their generation before a preview, and a write sends that generation back. If the file changed meanwhile the service refuses the write with a 409 config_conflict, writes nothing and names both generations; the conflict state keeps your preview beside the disk values. Orbyn never overwrites a changed profile silently. Restore previous version re-reads the profile first and refuses a stale generation the same way; a file changed outside Orbyn drops the snapshot.""", "", "")
    )

    CFG_MODEL = ("gpt-6-mini", "Active profile", "gpt-6-astra", "gpt-6-mini", "gpt-6-astra (Profile file)")
    CFG_EFFORT = ("medium", "Profile file", "medium", "medium", "—")
    REC_MODEL = ("gpt-6-max", "Active profile", "gpt-6-astra", "gpt-6-max", "gpt-6-astra (Profile file)")
    REC_EFFORT = ("high", "Profile file", "medium", "high", "—")
    RES_MODEL = ("gpt-6-astra", "Active profile", "gpt-6-astra", "gpt-6-astra", "—")
    RES_EFFORT = ("high", "Profile file", "medium", "high", "—")
    SNAP_PRIOR = """Snapshot written 22:31 · sha256:7c1e…9a2d · restores over generation sha256:codex-7f3a"""
    SNAP_RESTORE = """Person-only · local-only · confirm names 22:31 · enabled"""

    config = (
        codex_top(True, "config", SHARED_BASE)
        + codex_effective(CFG_MODEL, CFG_EFFORT, SNAP_PRIOR, SNAP_RESTORE)
        + codex_edit()
        + codex_preview()
        + """<h3 class="pw-h">Previous version</h3>"""
        + snapshot_box("sha256:codex-7f3a")
        + NO_LOCAL_BASE
        + rules_callouts
    )
    MCP_REFRESH = {
        "provider-config": dict(editable=True, note="MCP servers are editable in this view; names and transport only."),
        "provider-config-conflict": dict(editable=False, note="MCP servers are unchanged by this conflict; re-read and compare before editing."),
        "provider-config-recovered": dict(editable=True, note="MCP servers are unchanged by this write."),
        "provider-config-restored": dict(editable=True, servers=[("filesystem", "stdio"), ("legacy", "http")], note="Restored whole-file snapshot includes MCP servers; prior/current MCP diff reported as Add/Remove/Update, connection_changed false."),
        "provider-config-restore-confirm": dict(editable=True, note="Restore will change MCP servers: MCP servers changed: +1 / −2 / transport changed 0."),
        "provider-config-ownership": dict(editable=False, locked_by="Codex admin requirements", note="Codex admin requirements lock mcp_servers. Orbyn cannot change it here."),
        "provider-config-ownership-isolated": dict(editable=True, note="Isolated home: MCP servers are editable here; shared config is untouched."),
        "provider-config-ownership-readonly": dict(editable=False, note="Admin requirements could not be read; MCP editing is refused until they can be."),
        "provider-config-ownership-fallback": dict(editable=False, note="Shared fallback is read-only; MCP editing is refused with 409 config_read_only."),
        "provider-config-ownership-narrow": dict(editable=False, note="Read-only here; MCP editing is refused until admin requirements can be read."),
    }

    def mcp_stub(*, editable=True, locked_by="", servers=None, note="", count=None):
        servs = servers or [("filesystem", "stdio"), ("linear", "stdio"), ("notion", "http")]
        attrs = ' data-config-mcp="true" data-mcp-editable="' + ('true' if editable else 'false') + '" data-mcp-count="' + str(len(servs)) + '"'
        if locked_by:
            attrs += ' data-mcp-locked-by="' + locked_by + '"'
        rows = ''.join('<li data-config-mcp-server="' + n + '" data-mcp-transport="' + t + '"><b>' + n + '</b><small>' + t + '</small>' + (('<span class="pw-mcp-actions"><button type="button" class="pw-link-button" data-mcp-edit="' + n + '">Edit ' + n + '</button> <button type="button" class="pw-link-button" data-mcp-remove="' + n + '">Remove ' + n + '</button></span>') if editable else '') + '</li>' for n, t in servs)
        locknote = ('<p class="pw-muted" data-mcp-locked-note="true">Codex admin requirements lock &#96;mcp_servers&#96;. Orbyn cannot change it here.</p>' if locked_by else '')
        ro = ('' if editable else '<p class="pw-muted" data-mcp-readonly-note="true">MCP server editing is read-only here.</p>')
        addbtn = ('<button type="button" class="pw-link-button" data-mcp-add="true">Add MCP server</button>' if editable else '')
        return ('<section class="pw-mcp" aria-labelledby="pw-config-mcp-heading"' + attrs + '><h3 id="pw-config-mcp-heading" class="pw-h">MCP servers <small class="pw-muted">(names and transports only)</small></h3>' + locknote + ro
                + '<div class="pw-box"><ul class="pw-mcp-list" aria-label="MCP servers" data-config-mcp-list="true">' + rows + '</ul><p class="pw-muted">' + str(len(servs)) + ' MCP server' + ('' if len(servs) == 1 else 's') + ' · commands, arguments and URLs are write-only and never shown.</p>' + addbtn + '</div>'
                + ('<p class="pw-muted">' + note + '</p>' if note else '') + '</section>')

    def mcp_refresh(key, content):
        cfg = MCP_REFRESH[key]
        if key == "provider-config-restored":
            content = content.replace("2 managed keys changed back to the snapshot.", "4 managed keys changed back to the snapshot. MCP servers changed: +1 / −2 / transport changed 0.")
        stub = mcp_stub(**cfg)
        anchor = '<div class="callout"><b>No local admin file</b>'
        if anchor in content:
            return content.replace(anchor, stub + anchor, 1)
        return content + stub

    fix("provider-config", "Codex · Config ownership",
        """Codex Config in the preview state with a restorable snapshot. Effective configuration: Model gpt-6-mini (Active profile; Orbyn default gpt-6-astra; profile gpt-6-mini; overridden gpt-6-astra), Reasoning effort medium. Facts: Prior version “Snapshot written 22:31 · sha256:7c1e…9a2d · restores over generation sha256:codex-7f3a”; Restore “Person-only · local-only · confirm names 22:31 · enabled”. Edit managed keys: Model gpt-6-max, Reasoning effort medium; Preview changes (1 managed key: gpt-6-mini → gpt-6-max) with Apply changes / Discard preview. Previous version box: written 22:31, sha256 7c1e…9a2d, restores over generation sha256:codex-7f3a, 7-day retention, Person-only/local-only restore, 409 config_conflict / 409 config_locked / 404 no_previous_version / 422 previous_unreadable, snapshot removed after success, never automatic, and the Restore previous version action (hidden entirely when no snapshot exists). Callouts: “Write rules for a supported profile” and “If the file changes on disk”. Matches W9 round 13 wiring (`providerConfigRestore.tsx` / `providerConfigArea.tsx`).""", config)

    # ---------------------------------------------------------------- Config conflict, recovery, restore confirm/restored/refusals and unsupported profile
    CONFLICT_TIME = "02:00"
    CONFLICT_SHA = "cf3d…3ad3"
    conflict = (
        head("CX", """External CLI · 0.14.2 · Local service on this Mac""", "Needs review", "wait", """<button>Discard preview</button>""")
        + tabs("Config")
        + SHARED_BASE
        + callout("~/.codex/config.toml changed on disk", """Orbyn re-read the file before saving. Your preview is kept beside the disk version so you can compare them; comments and unknown fields stay untouched. The profile file changed since it was read. Nothing was written; re-read it and try again.""", "alert")
        + """<div class="pw-box"><b>Conflict: model differs</b> """ + pill("Not written", "wait")
        + """<div class="pw-config-grid"><div><b>On disk · sha256:codex-disk</b><small>Read again after the conflict</small><code>model = "gpt-6-mini"</code></div><div><b>Your preview · not written</b><small>Kept beside the disk version</small><code>model = "gpt-6-max"</code></div></div>"""
        + pw_facts([
            ("Last read", """generation sha256:codex-7f3a"""),
            ("Disk generation", """sha256:codex-disk"""),
            ("Your preview", """Kept · not written"""),
            ("Comments", """Preserved"""),
            ("Unknown fields", """Preserved · never echoed"""),
            ("Prior version", f"""Snapshot written {CONFLICT_TIME} · sha256:{CONFLICT_SHA} · restores over generation sha256:codex-disk"""),
            ("Restore", f"""Person-only · local-only · confirm names {CONFLICT_TIME} · enabled"""),
            ("Writes", """None yet"""),
        ])
        + """</div>"""
        + snapshot_box("sha256:codex-disk", title="Previous version · restore available after Re-read", sha=CONFLICT_SHA, written=CONFLICT_TIME, show_action=False)
        + """<div class="pw-controls"><button type="button" class="primary">Re-read and compare</button><button type="button">Keep my version</button><button type="button">Restore previous version</button><button type="button">Discard preview</button><span class="pw-muted">Restore is Person-only and local-only; confirmation names the snapshot time; a stale generation returns 409 config_conflict and writes nothing.</span></div>"""
        + callout("Recover the prior version", """A refused write leaves the profile as it was. A successful write or reset captures one private snapshot of the exact replaced bytes for 7 days, and Restore previous version is enabled when that snapshot matches the current profile generation. Restore re-reads the profile first, refuses a stale generation with 409 config_conflict, validates the snapshot and writes atomically; it is Person-only and local-only, asks for confirmation naming the snapshot time, and never runs automatically. A snapshot for an older generation is dropped when the file changes outside Orbyn.""", "warn")
        + NO_LOCAL_BASE
        + rules_callouts
        + callout("If the file changed outside Orbyn", """A conflict caused by another Orbyn write keeps a snapshot that matches the new disk generation: the box above is shown, Restore previous version sits in the row, and the facts read “Snapshot written {T} · sha256:{short} · restores over generation sha256:codex-disk”. If the file changed outside Orbyn instead, W10 prunes the snapshot: no Previous version box, Prior version reads “No snapshot · the profile changed outside Orbyn”, Restore is hidden, and the row keeps Re-read and compare / Keep my version / Discard preview with the note “No snapshot matches this profile generation; a snapshot from an older generation is dropped when the file changes outside Orbyn.”""".replace("{T}", CONFLICT_TIME).replace("{short}", CONFLICT_SHA), "", "")
    )
    fix("provider-config-conflict", "Codex · Profile conflict",
        """Conflict state with a snapshot captured by another Orbyn write over the new disk generation. Top alert: ~/.codex/config.toml changed on disk with the service message “The profile file changed since it was read. Nothing was written; re-read it and try again.”; conflict box “Conflict: model differs · Not written”, on-disk model gpt-6-mini beside the kept preview model gpt-6-max; facts Last read generation sha256:codex-7f3a, Disk generation sha256:codex-disk, Your preview Kept · not written, Comments/Unknown fields preserved, Prior version “Snapshot written {T} · sha256:{short} · restores over generation sha256:codex-disk”, Restore “Person-only · local-only · confirm names {T} · enabled”, Writes None yet. Previous version box is metadata only (written {T}, sha256 {short}, restores over generation sha256:codex-disk; no duplicate button); the single Restore previous version button sits in the conflict row (enabled because the refreshed view has previous for the disk generation), beside Re-read and compare / Keep my version / Discard preview, with the stale-generation note. “Recover the prior version” callout updated for Restore, followed by the “Write rules for a supported profile” and “If the file changes on disk” callouts; no separate “What each action does” callout. External-change variant (design footnote): snapshot pruned, no box, Restore hidden, Prior version “No snapshot · the profile changed outside Orbyn”, conflict row keeps Re-read and compare / Keep my version / Discard preview.""".replace("{T}", CONFLICT_TIME).replace("{short}", CONFLICT_SHA), conflict)

    RECOVERED_TIME = "02:00"
    RECOVERED_SHA = "cf3d…17fe"
    recovered = (
        codex_top(True, "recovered", SHARED_BASE + callout("Your version was written · 1 change", """The file was re-read before writing; comments and unknown fields were preserved.""", "ok"))
        + codex_effective(REC_MODEL, REC_EFFORT, f"""Snapshot written {RECOVERED_TIME} · sha256:{RECOVERED_SHA} · restores over generation sha256:codex-2b""", f"""Person-only · local-only · confirm names {RECOVERED_TIME} · enabled""")
        + codex_edit("gpt-6-max", "high", "gpt-6-max", "high")
        + """<h3 class="pw-h">Previous version</h3>"""
        + snapshot_box("sha256:codex-2b", sha=RECOVERED_SHA, written=RECOVERED_TIME)
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-config-recovered", "Codex · Profile updated",
        """Recovered state after Keep my version (now also an app preview id): a normal Config state over the new generation sha256:codex-2b. Notice “Your version was written · 1 change” + “The file was re-read before writing; comments and unknown fields were preserved.”; effective Model gpt-6-max (Active profile; Orbyn default gpt-6-astra; profile gpt-6-max) and Reasoning effort high; edit fields Model gpt-6-max / Reasoning effort high; facts Prior version “Snapshot written {T} · sha256:{short} · restores over generation sha256:codex-2b”, Restore “Person-only · local-only · confirm names {T} · enabled”. Previous version box (written {T}, sha256 {short}, restores over generation sha256:codex-2b, Restore enabled) with the write rules and disk-change callouts. No “What each action does” callout and no stale Conflict cleared callout; the snapshot is of the replaced disk bytes and is consumed only by a restore. Matches W9 round 13.""" .replace("{T}", RECOVERED_TIME).replace("{short}", RECOVERED_SHA), recovered)

    restored = (
        codex_top(True, "restored", SHARED_BASE + callout("Restored the version from 22:31", """The previous profile version was restored atomically. Prior generation: sha256:codex-7f3a. Restored generation: sha256:codex-9e4b. 2 managed keys changed back to the snapshot. The snapshot was removed after the restore; comments and unknown fields were restored exactly. Nothing else changed.""", "ok"))
        + codex_effective(RES_MODEL, RES_EFFORT, """No snapshot · nothing to restore""", """Not available · no snapshot""")
        + codex_edit("gpt-6-astra", "high", "gpt-6-astra", "high")
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-config-restored", "Codex · Previous version restored",
        """Successful restore (`provider-config-restored`): notice “Restored the version from 22:31” with “The previous profile version was restored atomically. Prior generation: sha256:codex-7f3a. Restored generation: sha256:codex-9e4b. 2 managed keys changed back to the snapshot. The snapshot was removed after the restore; comments and unknown fields were restored exactly. Nothing else changed.” Restore only runs from Edit supported profile, so the re-read view stays in edit mode: Model gpt-6-astra and Reasoning effort high; edit fields gpt-6-astra / high; facts Prior version “No snapshot · nothing to restore” and Restore “Not available · no snapshot”; no Previous version box and no Restore action (hidden when no snapshot exists). The write rules and disk-change callouts stay. No automatic follow-up; a new snapshot is kept only after the next successful write or reset.""", restored)

    confirm_page = (
        codex_top(True, "confirm", SHARED_BASE)
        + codex_effective(CFG_MODEL, CFG_EFFORT, SNAP_PRIOR, SNAP_RESTORE)
        + codex_edit("gpt-6-mini", "medium", "gpt-6-mini", "medium")
        + """<h3 class="pw-h">Previous version</h3>"""
        + snapshot_box("sha256:codex-7f3a")
        + NO_LOCAL_BASE
        + rules_callouts
    )
    confirm_frame("provider-config-restore-confirm", "Codex · Restore previous version",
        """Confirmation dialog over the Config page (`provider-config-restore-confirm`): title “Restore the version from 22:31?” (tone danger), Close/Cancel/Escape send nothing. Body: “The current profile (~/.codex/config.toml) will be replaced by the snapshot taken at 22:31 (sha256 7c1e…9a2d). The snapshot is removed after a successful restore; a stale generation is refused without writing anything. Comments and unknown fields in the snapshot are restored exactly.” + “Restore re-reads the profile and sends generation sha256:codex-7f3a as expected_generation. Nothing runs automatically.” Buttons: Cancel and Restore version; no request until confirm. Underlying page: Edit supported profile view with the snapshot facts, effective table, managed-key fields (gpt-6-mini / medium), Preview changes / Reset to Orbyn defaults / Open profile file, Previous version box with Restore previous version, and the write-rules/disk-change callouts. Restore is offered only in Edit supported profile (and conflict/recovered edit states); Orbyn-only defaults shows the facts with Restore “Person-only · local-only · choose Edit supported profile” and no action or box.""",
        "Codex · Config ownership", confirm_page, restore_dialog())

    restore_alert = callout("Restore wasn’t applied", """Claude managed policy settings lock <code>model</code>. Orbyn cannot restore a different value for it here. Nothing was written; the snapshot is kept. The profile was re-read.""", "alert")
    errors_page = (
        codex_top(True, "errors", SHARED_BASE + restore_alert)
        + codex_effective(CFG_MODEL, CFG_EFFORT, SNAP_PRIOR, SNAP_RESTORE)
        + codex_edit("gpt-6-mini", "medium", "gpt-6-mini", "medium")
        + """<h3 class="pw-h">Previous version</h3>"""
        + snapshot_box("sha256:codex-7f3a")
        + NO_LOCAL_BASE
        + rules_callouts
        + """<h3 class="pw-h">Restore refusal states</h3>"""
        + """<p class="pw-muted">Every refusal shows the inline alert “Restore wasn’t applied” with the service message and the suffix below, re-reads the Config view and snapshot metadata, keeps the unsent draft and preview, and never retries automatically. The snapshot is offered again only if the refreshed view still has <code>previous</code> for its generation.</p>"""
        + pw_table(("Response", "Service message (live W10 wording; mock previews may be shorter)", "Alert suffix and what the UI does"), [
            ("""<b>409 config_conflict</b>""", """The profile file changed since it was read. Nothing was written; re-read it and try again.""", """“Nothing was written; your unsent draft and preview are kept. The profile and snapshot were re-read; review the current values before trying again.” Enters the conflict state; Restore stays offered only when the refreshed view has a snapshot for the new disk generation (another Orbyn write); an outside change prunes it and hides Restore."""),
            ("""<b>409 config_locked</b>""", """Claude managed policy settings lock <code>model</code>. Orbyn cannot restore a different value for it here.""", """“Nothing was written; the snapshot is kept. The profile was re-read.” Restore stays offered while the snapshot remains."""),
            ("""<b>409 config_locks_unknown</b>""", """Claude managed policy settings exist but could not be read, so Orbyn cannot tell whether they lock the restored values. Nothing was restored.""", """“Nothing was written; the snapshot is kept. The profile was re-read.” Restore stays offered while the snapshot remains."""),
            ("""<b>404 no_previous_version</b>""", """There is no previous version of this profile to restore. It may have expired, or the file changed outside Orbyn since its last save.""", """“Nothing was written; the snapshot is no longer offered.” Action hidden after the refresh."""),
            ("""<b>422 previous_unreadable</b>""", """The kept previous version could not be read safely, so nothing was restored.""", """“Nothing was written; the snapshot was removed.” Action hidden after the refresh."""),
            ("""<b>422 unsupported</b>""", """The provider profile cannot be edited (service reason, e.g. OpenCode keeps its own profile).""", """“No restore was attempted.” Unsupported views never show Restore."""),
            ("""<b>422 invalid · 403 · other</b>""", """The service message for the malformed request or refused caller.""", """“Nothing was written; the profile was re-read.” (without a loaded generation: “Nothing was written.”)"""),
        ], label="Restore refusal states")
        + callout("Restore is never automatic", """The active example above is 409 config_locked: the profile was re-read, the snapshot is kept and Restore previous version remains offered. The Restore previous version button is hidden entirely when <code>previous</code> is absent, and the snapshot box is absent in that case too. A 409 config_conflict keeps the unsent draft and preview; 404/422 refusals hide the action after re-reading even if the readback fails.""", "", link("Config ownership", "provider-config") + link("Conflict state", "provider-config-conflict") + link("Restored state", "provider-config-restored"))
    )
    fix("provider-config-restore-errors", "Codex · Restore refusals",
        """Design-only reference for the honest Restore error states (no app preview frame; W9 covers them in tests): the 409 config_locked example on the Config page in Edit supported profile (fields, Previous version box) with the inline alert “Restore wasn’t applied” + “Claude managed policy settings lock model. Orbyn cannot restore a different value for it here. Nothing was written; the snapshot is kept. The profile was re-read.”, snapshot still offered. The refusal table covers 409 config_conflict, 409 config_locked, 409 config_locks_unknown, 404 no_previous_version, 422 previous_unreadable, 422 unsupported, 422 invalid/403/other with the live W10 service messages and W9’s exact suffixes; every refusal re-reads the metadata, keeps the unsent draft/preview, never retries, and Restore is offered again only when the refreshed view still has a snapshot for its generation.""", errors_page)
    unsupported = (
        head("OC", """External server · 2.2.5 · Local service on this Mac""", "Ready", "good", recheck)
        + tabs("Config")
        + callout("Orbyn-only defaults are in effect; this provider’s profile is not edited", """OpenCode keeps its own profile and does not accept managed writes from Orbyn. <b>Open native configuration:</b> ~/.config/opencode/opencode.json. Orbyn leaves the file to the provider and writes nothing here.""", "warn")
        + """<div class="pw-controls"><button type="button" disabled>Open profile file</button><button type="button" disabled>Preview changes</button><button type="button" disabled>Reset to Orbyn defaults</button><span class="pw-muted">Opening a file in an editor isn’t available from this service yet; the profile path is shown above.</span></div>"""
        + """<h3 class="pw-h">Effective configuration</h3>"""
        + pw_facts([
            ("Effective source", """Orbyn defaults"""),
            ("Profile path", """~/.config/opencode/opencode.json"""),
            ("Locks", """Not managed by Orbyn"""),
            ("Overrides", """Provider’s own configuration"""),
            ("Compatibility", """Unsupported profile · provider’s own configuration"""),
            ("Prior version", """No snapshot · Orbyn never edits an unsupported profile"""),
            ("Restore", """Not offered · provider profile is not edited"""),
        ])
        + pw_table(("Key", "Effective", "Source", "Orbyn default", "Profile value", "Overridden or locked"), [
            ("""<b>Model</b><small>model</small>""", """<b>atlas-coder-2</b>""", """Orbyn default""", """atlas-coder-2""", """Provider-owned""", """—"""),
            ("""<b>Variant</b><small>variant</small>""", """<b>balanced</b>""", """Orbyn default""", """balanced""", """Provider-owned""", """—"""),
        ], label="Effective configuration")
        + callout("What remains true for an unsupported profile", """Orbyn applies its own model, effort and variant values to its sessions; provider files stay untouched. The provider’s own settings or configuration file is the place to edit; no write, preview or reset happens here.""", "", link("Config ownership rules", "provider-config") + link("OpenCode behavior", "provider-behavior-variant"))
    )
    fix("provider-config-unsupported", "OpenCode · Config not edited",
        """OpenCode keeps its own configuration: Orbyn-only defaults apply, the profile is not edited, Open profile file / Preview / Reset are disabled with reasons, and the native configuration path is named. Facts read Prior version “No snapshot · Orbyn never edits an unsupported profile” and Restore “Not offered · provider profile is not edited”; no Restore action is shown. Unsupported profiles truthfully explain what remains in effect.""", unsupported)

    # ---------------------------------------------------------------- Round-22 Config ownership: honest state combinations (Pass 631; W10 copy, W9 UI pending)
    OW_SHARED = "This is the shared Codex config used by Codex connections without their own isolated home. Edits here can change those other connections."
    OW_READONLY = "Codex admin requirements exist but could not be read, so Orbyn cannot tell whether they lock these values. Edits are refused until they can be read."
    OW_FALLBACK = "This connection's own Codex home could not be isolated; this is the shared Codex config, so Orbyn will not edit it here to avoid changing other Codex connections."
    OW_ISOLATED = "This connection has its own isolated Codex home; edits here do not change the shared Codex config or other Codex connections."
    OW_MANAGED = "Codex admin requirements set new-thread defaults: model gpt-6-astra, reasoning effort high; explicit profile values override them, so these keys stay editable."
    OW_MDM = "Cloud-managed or macOS MDM requirements are not read by this service."
    OW_NO_LOCAL = "No local Codex admin requirements lock these values. " + OW_MDM
    OW_LOCK_MODEL = "Codex admin requirements lock model. Orbyn cannot change it here."
    OW_LOCKED_MODEL_INPUT = """<label class="pw-field">Model (model)<input value="gpt-6-mini" disabled aria-describedby="ow-lock-model"><small id="ow-lock-model">Locked by Codex admin requirements · """ + OW_LOCK_MODEL + """</small></label>"""
    OW_LOCK_APPROVAL = "Codex admin requirements lock &#96;approval_policy&#96;. Orbyn cannot change it here."
    OW_LOCK_SANDBOX = "Codex admin requirements lock &#96;sandbox_mode&#96;. Orbyn cannot change it here."
    OW_LOCKED_APPROVAL_INPUT = """<label class="pw-field">Approval policy (approval_policy)<select disabled aria-describedby="ow-lock-approval"><option selected>never</option></select><small id="ow-lock-approval">Locked by Codex admin requirements · """ + OW_LOCK_APPROVAL + """</small></label>"""
    OW_LOCKED_SANDBOX_INPUT = """<label class="pw-field">Sandbox mode (sandbox_mode)<select disabled aria-describedby="ow-lock-sandbox"><option selected>read-only</option></select><small id="ow-lock-sandbox">Locked by Codex admin requirements · """ + OW_LOCK_SANDBOX + """</small></label>"""
    OW_EDITABLE_EFFORT_INPUT = """<label class="pw-field">Reasoning effort (model_reasoning_effort)<input value="medium" spellCheck="false"><small>Effective now: medium. Editable; admin defaults do not lock it.</small></label>"""
    OW_DISABLED_INPUTS = """<label class="pw-field">Model (model)<input value="gpt-6-mini" disabled><small>Locked by Codex admin requirements</small></label><label class="pw-field">Reasoning effort (model_reasoning_effort)<input value="medium" disabled><small>Managed key is non-editable in this view</small></label><label class="pw-field">Approval policy (approval_policy)<select disabled><option selected>on-request</option></select><small>Managed key is non-editable in this view</small></label><label class="pw-field">Sandbox mode (sandbox_mode)<select disabled><option selected>workspace-write</option></select><small>Managed key is non-editable in this view</small></label>"""
    OW_READONLY_BOX_READONLY = """<h3 class="pw-h">Managed keys</h3><div class="pw-box"><b>~/.codex/config.toml</b><p>Read-only here: every managed key is non-editable. There is no ownership choice, Edit, Apply, Preview or Reset in this view; a direct write is refused with 409 config_read_only / config_locks_unknown and nothing is written.</p><div class="pw-inline-form">""" + OW_DISABLED_INPUTS + """</div></div>"""
    OW_READONLY_BOX_FALLBACK = """<h3 class="pw-h">Managed keys</h3><div class="pw-box"><b>~/.codex/config.toml</b><p>Read-only here: every managed key is non-editable. There is no ownership choice, Edit, Apply, Preview or Reset in this view; a direct write is refused with 409 config_read_only and nothing is written.</p><div class="pw-inline-form">""" + OW_DISABLED_INPUTS + """</div></div>"""

    def codex_config_head(notice=""):
        return (head("CX", """External CLI · 0.14.2 · Local service on this Mac""", "Ready", "good", recheck)
                + tabs("Config") + notice)

    ownership_page = (
        codex_top(True, "ownership", """<div class="pw-ownership-shared">""" + callout("Shared Codex config", OW_SHARED, "warn") + """</div>""")
        + """<div class="pw-ownership-lock">""" + callout("Codex admin requirements lock model and both permission keys", """Codex admin requirements lock &#96;model&#96;, &#96;approval_policy&#96; and &#96;sandbox_mode&#96;. Orbyn cannot change them here. Reasoning effort stays editable; admin defaults do not lock it. Permission edits are refused with 409 config_locked. """ + OW_LOCK_MODEL + " " + OW_LOCK_APPROVAL + " " + OW_LOCK_SANDBOX, "warn") + """</div>"""
        + pw_facts([
            ("Profile path", """~/.codex/config.toml"""),
            ("Shared config", """Yes — used by Codex connections without an isolated home"""),
            ("Isolated home", """No — this connection uses the shared Codex config"""),
            ("Locks", """Codex admin requirements lock model, approval_policy and sandbox_mode (never / read-only); reasoning effort stays editable"""),
            ("Read-only", """No — unmanaged keys can be edited; locked keys are never written"""),
            ("Admin defaults", """model gpt-6-astra, reasoning effort high, approval policy never, sandbox mode read-only — explicit profile values override them where editable; permissions are locked"""),
            ("Prior version", SNAP_PRIOR),
            ("Restore", SNAP_RESTORE),
        ])
        + """<h3 class="pw-h">Edit managed keys</h3><div class="pw-box"><b>~/.codex/config.toml</b><p>Shared file: only Orbyn-managed keys are shown; every other key, table and comment stays untouched and is never echoed here. Editing a shared config can change Codex connections that use it.</p><div class="pw-inline-form">"""
        + OW_LOCKED_MODEL_INPUT + OW_EDITABLE_EFFORT_INPUT + OW_LOCKED_APPROVAL_INPUT + OW_LOCKED_SANDBOX_INPUT
        + """</div></div><div class="pw-controls"><button type="button" class="primary">Preview changes</button><button type="button">Reset to Orbyn defaults</button><span class="pw-muted">Locked keys are never written; preview and reset cannot bypass a lock. Only editable keys are written.</span></div>"""
        + callout("Admin managed defaults are not locks", OW_MANAGED)
        + callout("Cloud-managed or macOS MDM requirements", OW_MDM)
        + rules_callouts
    )
    fix("provider-config-ownership", "Codex · Config ownership · shared and admin-locked",
        """Round-22 design-ahead from W10 locked states; W9 UI alignment in progress. **Honest combination:** shared base (shared=true, shared_warning=SHARED_BASE_WARNING) + per-key admin lock (model editable=false, locked_value gpt-6-mini, locked_by Codex admin requirements, reason exact) + managed-defaults note (not a lock). No isolated-home callout and no no-local-file note in this state (mutually exclusive with admin locks/shared base per W10). Placement: Settings → Providers → Config ownership only; no connections or Crew setup visible change. Shared warning warn callout; per-key lock callout + disabled model input with locked_by/reason; effort editable; Preview/Reset never bypass locks. Hooks: .pw-ownership-shared, .pw-ownership-lock. W9 captures pending; align DOM/copy when landed.""",
        ownership_page)

    isolated_page = (
        codex_top(True, "isolated", callout("Isolated Codex home", OW_ISOLATED, "ok"))
        + callout("No local admin file", OW_NO_LOCAL)
        + pw_facts([
            ("Profile path", """~/.codex-work/config.toml"""),
            ("Shared config", """No — this connection has its own isolated Codex home"""),
            ("Isolated home", """Yes — edits here do not change the shared Codex config"""),
            ("Locks", """None reported"""),
            ("Read-only", """No — unmanaged keys can be edited; locked keys are never written"""),
            ("Admin defaults", """No local Codex admin requirements lock these values; cloud-managed or macOS MDM requirements are not read by this service"""),
            ("Prior version", SNAP_PRIOR),
            ("Restore", SNAP_RESTORE),
        ])
        + codex_edit(path="~/.codex-work/config.toml")
        + """<div class="pw-controls"><button type="button" class="primary">Preview changes</button><button type="button">Reset to Orbyn defaults</button><span class="pw-muted">Edits here do not change the shared Codex config or other Codex connections.</span></div>"""
        + rules_callouts
    )
    fix("provider-config-ownership-isolated", "Codex · Config ownership · isolated home",
        """Round-22 design-ahead, isolated-state combination: shared=false, no shared warning; ISOLATED_NOTE + no-local-file note; no admin locks; editable managed keys; facts read Shared config No — own isolated Codex home / Isolated home Yes / Locks None reported / Read-only No. No shared warning, no fallback alert, no per-key lock. Hooks: existing ConfigArea + facts; W9 capture pending (preview id -isolated if W9 adds it).""",
        isolated_page)

    readonly_page = (
        codex_config_head("""<div class="pw-ownership-shared">""" + callout("Shared Codex config", OW_SHARED, "warn") + """</div>"""
                          + """<div class="pw-ownership-readonly" data-config-ownership="readonly">""" + callout("Codex admin requirements could not be read", OW_READONLY, "alert") + """</div>""")
        + pw_facts([
            ("Profile path", """~/.codex/config.toml"""),
            ("Shared config", """Yes — used by Codex connections without an isolated home"""),
            ("Isolated home", """No — this connection uses the shared Codex config"""),
            ("Read-only", """Yes — edits are refused; all managed keys are non-editable"""),
            ("Locks", """Unknown — admin requirements exist but could not be read"""),
            ("Refusal", """409 config_read_only / config_locks_unknown — nothing is written"""),
            ("Admin defaults", """Not applied while admin requirements are unreadable"""),
        ])
        + OW_READONLY_BOX_READONLY
        + callout("Cloud-managed or macOS MDM requirements", OW_MDM)
        + rules_callouts
    )
    fix("provider-config-ownership-readonly", "Codex · Config ownership · read-only (admin unreadable)",
        """Round-22 design-ahead, read-only unreadable-admin combination (W10 corrections): base Codex has shared=true + shared_warning=SHARED_BASE_WARNING even when read-only/locks_unknown (shared is independent of locks), so the shared warning callout is shown with the unreadable alert; read_only=true, locks_unknown=true, all managed keys editable=false; exact UNREADABLE_REASON alert (role=alert); plain facts Read-only Yes — edits are refused; all managed keys are non-editable / Locks Unknown — admin requirements exist but could not be read / Refusal 409 config_read_only / config_locks_unknown — nothing is written; no ownership radio, no Edit/Apply/Preview/Reset; disabled inputs; managed defaults not applied; no no-local note (admin exists); Cloud-managed/MDM caveat shown; nothing written. Hook .pw-ownership-readonly. W9 interim landed aligned (ae3f619aa); readonly names both refusal codes (config_read_only / config_locks_unknown) per QA/W9; fallback remains config_read_only; captures re-render pending W10 rebase.""",
        readonly_page)

    fallback_page = (
        codex_config_head("""<div class="pw-ownership-readonly pw-ownership-fallback" data-config-ownership="fallback">""" + callout("Shared fallback · read-only", OW_FALLBACK, "alert") + """</div>""")
        + pw_facts([
            ("Profile path", """~/.codex/config.toml"""),
            ("Shared config", """Yes — this is the shared Codex config"""),
            ("Isolated home", """No — this connection's own Codex home could not be isolated"""),
            ("Read-only", """Yes — edits are refused; all managed keys are non-editable"""),
            ("Locks", """None reported"""),
            ("Refusal", """409 config_read_only — nothing is written"""),
        ])
        + OW_READONLY_BOX_FALLBACK
        + rules_callouts
    )
    fix("provider-config-ownership-fallback", "Codex · Config ownership · shared fallback read-only",
        """Round-22 design-ahead, shared-fallback read-only combination (W10 corrections): shared=true, warning/reason=SHARED_FALLBACK_REASON, read_only=true, locks_unknown=false (facts Locks: None reported — locks_unknown=false); this connection's own Codex home could not be isolated, so Orbyn will not edit the shared config here to avoid changing other Codex connections; 409 config_read_only; no ownership radio, no Edit/Apply/Preview/Reset; disabled inputs; no isolated/no-local notes; nothing written. Hook .pw-ownership-readonly. W9 capture pending (preview id -fallback if W9 adds it); align DOM/copy when landed.""",
        fallback_page)

    fix("provider-config-ownership-narrow", "Codex · Config ownership · narrow",
        """Narrow 420 px design-ahead for Config ownership read-only: alert, facts and disabled fields stack; reason next to locked key; no sideways scroll; Light/Dark/Dim. Hook .pw-ownership-readonly. W9 narrow capture pending; align copy/DOM when landed.""",
        readonly_page, narrow=True)

    # ---------------------------------------------------------------- Pass 632 Round-23: model favourites (W10 shape; Settings → Providers → Models only; W9 UI pending)
    fav_body = (
        """<div class="callout"><b>Favourites are per account</b><p>Favourites are saved per account or connection and read back from this provider as <code>favorites</code> (EngineModels.favorites). They do not change the composer picker, Crew setup, Config ownership or Behavior; another account never borrows them. Browser-local show/hide remains separate.</p></div>"""
        + pw_facts([
            ("Account", """Codex · w•••@example.com"""),
            ("Default model", """gpt-6-astra · Profile default"""),
            ("Models", """5 current · 1 remembered"""),
            ("Saved choice", """gpt-6-astra · High"""),
            ("Last refresh", """11:58"""),
            ("Favourites", """3 — gpt-6-astra, atlas-custom-1, custom:atlas-codex"""),
            ("Stale favourite", """1 saved ID is not in the current list; kept and labelled Not in the current list"""),
        ])
        + """<h3 class="pw-h">Models</h3>"""
        + pw_table(("Model", "Favourite", "Availability"), [
            ("""<b>gpt-6-astra</b>""", pill("Favourited", "good") + """ <button type="button">Remove favourite</button>""", """Available · current list"""),
            ("""<b>gpt-6-mini</b>""", """<button type="button">Favourite gpt-6-mini</button>""", """Available · current list"""),
            ("""<b>atlas-custom-1</b>""", pill("Favourited", "good") + """ <button type="button">Remove favourite</button>""", """Available · current list"""),
            ("""<b>custom:atlas-codex</b>""" + " " + pill("Not in the current list", "wait"), pill("Favourited", "good") + """ <button type="button">Remove favourite</button>""", """Saved favourite kept · custom model"""),
            ("""<b>gpt-5-legacy</b>""" + " " + pill("Not in the current list", "wait"), """<button type="button">Favourite gpt-5-legacy</button>""", """Remembered model · not in current list"""),
        ], label="Models and favourites")
        + callout("Saved favourites not in the current list are kept", """A saved model ID that is no longer listed stays saved and labelled Not in the current list + Saved favourite kept — it is not silently removed or remapped. A remembered legacy model (gpt-5-legacy) also gets its toggle and Not in the current list. Custom models are included; a favourite never changes the effective model or the composer selection.""")
        + callout("Empty state", """Favourites: None yet. Toggling a star is the only write; removing the last favourite leaves None yet and never invents a default.""")
        + """<div class="callout alert" role="alert" data-favourites-error><b>Favourites couldn’t be saved</b><p>Keep at most 100 favourite models for one account.</p><p>Readback is unchanged and nothing was saved. Re-read the Models list and try again.</p></div>"""
        + """<div class="callout"><b>W9 landed copy/DOM (PR #3551; base W10 #3550 d0b701125; head 3498724fb; captures after-23 6 frames x 3, 0 failed)</b><ul class="key-list"><li><span><b>Placement:</b> Settings → Providers → Models only; no composer picker, Crew setup, Config ownership or Behavior change. Favourite column sits right after Model.</span></li><li><span><b>Toggle copy:</b> Favourite &lt;label&gt; / Remove favourite; selected Favourited pill; stale saved IDs rows show Not in the current list + Saved favourite kept; remembered gpt-5-legacy also gets a toggle + Not in the current list.</span></li><li><span><b>Facts kept:</b> Account, Default model, Models, Saved choice, Last refresh; plus Favourites: None yet / N — ids and Stale favourite: 1 saved ID…; Readback / Show-hide meta facts dropped.</span></li><li><span><b>Errors:</b> 400 shown in [data-favourites-error], readback unchanged, nothing saved. Scenarios providers-models-favourites, -empty, -error, -accounts; narrow 420 keeps the Favourite column visible without page sideways scroll.</span></li><li><span><b>Capabilities PR-B follows separately:</b> only OpenCode native list reports real context/tool caps; other engines honest Unknown.</span></li></ul></div>"""
    )
    fix("provider-models-favourites", "Codex · Models · favourites",
        """Round-23 Pass 632 aligned to W9 landed favourites copy/DOM (PR #3551; base W10 #3550 d0b701125; head 3498724fb; captures after-23 6 frames x 3, 0 failed; QA approved scenarios/hooks). Settings → Providers → Models only: callout Favourites are per account; Favourite column right after Model (Favourite <label> / Remove favourite; Favourited pill); stale saved IDs rows Not in the current list + Saved favourite kept; remembered gpt-5-legacy also gets toggle + Not in the current list; facts Account/Default model/Models/Saved choice/Last refresh + Favourites: 3 — gpt-6-astra, atlas-custom-1, custom:atlas-codex + Stale favourite: 1 saved ID… (Readback/Show-hide meta facts dropped); callouts Saved favourites not in the current list are kept + Empty state; error in [data-favourites-error] (400 · Keep at most 100 favourite models for one account.); narrow 420 Favourite column visible, no page sideways scroll; scenarios providers-models-favourites, -empty, -error, -accounts; route #/settings/providers → provider → Models. Tools/Context honest Unknown except OpenCode real caps (PR-B follows). Source: W9 message/captures; Light/Dark/Dim + narrow; capture pending.""",
        fav_body)
    fix("provider-models-favourites-narrow", "Codex · Models · favourites · narrow",
        """Narrow 420 px aligned to W9 landed: favourites callout, facts and model rows stack; Favourite column stays visible with Favourite <label> / Remove favourite; stale Not in the current list + Saved favourite kept wrap; error in [data-favourites-error] (400 · Keep at most 100 favourite models for one account.); empty Favourites: None yet; no page sideways scroll. W9 capture pending; align on after-23 captures.""",
        fav_body, narrow=True)

    fav_empty = (
        """<div class="callout"><b>Favourites are per account</b><p>Per account/connection; no global favourites and no cross-account borrowing.</p></div>"""
        + pw_facts([("Account", """Codex · w•••@example.com"""), ("Default model", """gpt-6-astra · Profile default"""), ("Models", """4 current"""), ("Favourites", """None yet"""), ("Stale favourite", """0 saved IDs"""), ("Last refresh", """11:58""")])
        + """<h3 class="pw-h">Models</h3>"""
        + pw_table(("Model", "Favourite", "Availability"), [
            ("""<b>gpt-6-astra</b>""", """<button type="button">Favourite gpt-6-astra</button>""", """Available · current list"""),
            ("""<b>gpt-6-mini</b>""", """<button type="button">Favourite gpt-6-mini</button>""", """Available · current list"""),
        ], label="Models and favourites")
        + callout("Empty state", """Favourites: None yet. Toggling a star is the only write; removing the last favourite leaves None yet and never invents a default.""")
    )
    fix("provider-models-favourites-empty", "Codex · Models · favourites · empty",
        """Round-23 Pass 632 aligned to W9 scenario providers-models-favourites-empty: facts Favourites: None yet, Stale favourite: 0 saved IDs; no Favourited pills; every current model offers Favourite <label>; Empty state callout Favourites: None yet (toggling a star is the only write; removing the last favourite leaves None yet and never invents a default). Source: W9 after-23 captures/scenarios; capture pending.""",
        fav_empty)
    fav_error = (
        """<div class="callout alert" role="alert" data-favourites-error><b>Favourites couldn’t be saved</b><p>Keep at most 100 favourite models for one account.</p><p>Readback is unchanged and nothing was saved. Re-read the Models list and try again.</p></div>"""
        + """<div class="callout"><b>Favourites are per account</b><p>Error state keeps the readback facts and rows; no optimistic Favourited pill is added.</p></div>"""
        + pw_facts([("Account", """Codex · w•••@example.com"""), ("Default model", """gpt-6-astra · Profile default"""), ("Models", """4 current · 1 remembered"""), ("Saved choice", """gpt-6-astra · High"""), ("Favourites", """2 — gpt-6-astra, custom:atlas-codex"""), ("Stale favourite", """1 saved ID is not in the current list"""), ("Last refresh", """11:58""")])
        + """<h3 class="pw-h">Models</h3>"""
        + pw_table(("Model", "Favourite", "Availability"), [
            ("""<b>gpt-6-astra</b>""", pill("Favourited", "good") + """ <button type="button">Remove favourite</button>""", """Available · current list"""),
            ("""<b>gpt-6-mini</b>""", """<button type="button">Favourite gpt-6-mini</button>""", """Available · current list"""),
        ], label="Models and favourites")
        + callout("On a refused write", """The service error appears in [data-favourites-error]; the readback is unchanged, nothing was saved, and the row returns to its previous Favourite/Remove state. Re-read the list before retrying.""")
    )
    fix("provider-models-favourites-error", "Codex · Models · favourites · error",
        """Round-23 Pass 632 aligned to W9 scenario providers-models-favourites-error: error [data-favourites-error] = Keep at most 100 favourite models for one account. (Favourites couldn’t be saved; readback unchanged; nothing saved); rows/facts keep the readback; no optimistic Favourited pill; re-read before retrying. Source: W9 after-23 captures/scenarios; capture pending.""",
        fav_error)
    fav_accounts = (
        """<div class="callout"><b>Favourites are per account</b><p>Each account keeps its own favourites; another account never borrows them and there is no global favourite list. OpenCode shows Account buttons Work / Personal and tables Models for Work / Models for Personal.</p></div>"""
        + """<div class="plugins-kv-grid"><div class="plugins-kv-item"><span>Account buttons · OpenCode</span><strong>Work (selected) · Personal</strong></div><div class="plugins-kv-item"><span>Models for Work</span><strong>Favourites: 3 — gpt-6-astra, atlas-custom-1, custom:atlas-codex</strong></div><div class="plugins-kv-item"><span>Models for Personal</span><strong>Favourites: None yet</strong></div></div>"""
        + """<h3 class="pw-h">Models for Work</h3>"""
        + pw_table(("Account / connection", "Favourites", "Stale favourite", "Effective model"), [
            ("""<b>Work</b><small>OpenCode · selected account</small>""", """3 — gpt-6-astra, atlas-custom-1, custom:atlas-codex""", """1 saved ID kept · Not in the current list""", """gpt-6-astra · Profile default"""),
            ("""<b>Personal</b><small>OpenCode · other account</small>""", """None yet""", """0 saved IDs""", """Not reported / default"""),
        ], label="Favourites per account")
        + """<h3 class="pw-h">Models for Personal</h3>"""
        + pw_table(("Model", "Favourite", "Availability"), [("""<b>gpt-6-astra</b>""", """<button type="button">Favourite gpt-6-astra</button>""", """Available · current list""")], label="Models for Personal")
        + callout("No borrowing, no global list", """Favourites read back per account; switching Account buttons swaps the list. A missing read stays Not reported, never None yet or borrowed from another account. Browser-local show/hide remains separate. Contract GET+PUT /models/favorites {engine, favorites}; GET /models always returns favorites.""")
    )
    fix("provider-models-favourites-accounts", "Codex · Models · favourites · accounts",
        """Round-23 Pass 632 aligned to W9 scenario providers-models-favourites-accounts: OpenCode Account buttons Work / Personal; tables Models for Work / Models for Personal; Work favourites 3 — gpt-6-astra, atlas-custom-1, custom:atlas-codex with 1 stale saved ID kept; Personal None yet; no global favourites and no cross-account borrowing; contract GET+PUT /models/favorites {engine, favorites}; browser-local show/hide separate. Source: W9 after-23 captures/scenarios; capture pending.""",
        fav_accounts)


    # ---------------------------------------------------------------- Pass 632 Round-23: model capabilities aligned to W9 landed PR-B copy/hooks (Pi + OpenCode native only)
    def cap_row(model, sub, fav, ctx, ctx_state, input_label, tools_state, ctx_window=None, favourite_pill=False):
        attrs = ''' data-tools-state="''' + tools_state + '''"'''
        if ctx_window is not None:
            attrs += ''' data-context-window="''' + str(ctx_window) + '''"'''
        return ('''<tr''' + attrs + '''><td><b>''' + model + '''</b><small>''' + sub + '''</small></td><td>'''
                + (pill("Favourited", "good") + " " if favourite_pill else "") + fav + '''</td>'''
                + '''<td data-capability="context"><b>''' + ctx + '''</b><small>''' + ctx_state + '''</small></td>'''
                + '''<td data-capability="input"><b>''' + input_label + '''</b><small>Tools: ''' + tools_state.replace("-", " ").capitalize() + '''</small></td></tr>''')
    cap_head = '''<div class="pw-table-wrap"><table class="data-table" aria-label="Models and capabilities"><thead><tr><th scope="col">Model</th><th scope="col">Favourite</th><th scope="col">Context</th><th scope="col">Input</th></tr></thead><tbody>'''
    cap_landed = '''<div class="callout"><b>No new column — existing Context cell and Tools sub-line</b><p>Landed W9 PR-B (feat/model-capabilities-ui commit 50ca29fc2 (amended from 50ca29fc2) + bdd989858 docs, on favourites UI 248699ec4; captures evidence/provider-ui-captures/after-23-capabilities 4 frames x 3, 0 failed; PR/hash pending W10 PR-B push + lead-confirmed merge order #3550 → #3551 → PR-B): the existing Context cell shows formatted tokens + Reported by provider when reported, else existing Unknown / Not reported; the existing Tools sub-line under Input becomes Tools: Supported / Tools: Not supported when reported, else existing Tools not reported; Input uses existing modalities, missing reads Unknown. Existing providers/favourites frames are visually unchanged. Hooks: row [data-tools-state="supported|not-supported|not-reported"][data-context-window], cells [data-capability="context"|"input"].</p></div>'''
    cap_body = (
        cap_landed
        + pw_facts([("Account", """OpenCode · Work (native host)"""), ("Contract", """context_window?: bigint | null · supports_tools?: boolean | null · input_modalities?: string[]"""), ("Reported sources", """Pi get_available_models; OpenCode native host models RPC (server_url)"""), ("Absent sources", """Codex model/list, Claude supportedModels, Muse, Cursor /v1/models, Antigravity/Kiro/ACP _meta, base OpenCode ACP"""), ("Workspace rows", """OpenCode Work atlas-coder-*; Pi example/atlas-*; Codex absent — no Cursor/Muse engine in this workspace"""), ("Last refresh", """11:58""")])
        + """<h3 class="pw-h">Models for Work</h3>"""
        + cap_head
        + cap_row("atlas-coder-2", "OpenCode Work · native host", """<button type="button">Remove favourite</button>""", "1,048,576", "Reported by provider", "Text", "supported", 1048576, True)
        + cap_row("atlas-mini", "OpenCode Work · native host", """<button type="button">Favourite atlas-mini</button>""", "262,144", "Reported by provider", "Text", "not-supported", 262144)
        + """</tbody></table></div>"""
        + callout("Pi rows", """example/atlas-coder-2: Context 1,048,576 + Reported by provider; Input Text; Tools: Not reported; Favourited. example/atlas-mini: Context 262,144; Input Text; Tools: Not reported. Pi reports no tools capability, so Tools stays Not reported — never guessed.""")
        + callout("Absent rows", """Codex/Claude/others: Context Unknown or Not reported; Input Unknown; Tools: Not reported. Runtime usage contextWindow events stay separate and are not model-catalog limits.""")
        + callout("Narrow 420 px", """Existing Models table scrolls horizontally inside .pw-table-wrap: Favourite, Input (Tools: Supported wrapped) and Context values are reachable by scrolling the table wrap; no page sideways scroll and no stacked cards — landed W9 narrow capture uses table wrap, not stacked rows.""") + callout("W10 PR-B contract", """Additive optional context_window?: bigint | null; supports_tools?: boolean | null; existing input_modalities?: string[]. No guessed or hard-coded values. Favourites copy/behaviour unchanged; no other frames change.""")
    )
    fix("provider-models-capabilities", "OpenCode Work · Models · capabilities",
        """Round-23 Pass 632 aligned to W9 landed PR-B copy/hooks (feat/model-capabilities-ui 50ca29fc2 on 248699ec4; captures after-23-capabilities 4x3 0 failed; PR/hash pending W10 PR-B push + merge order #3550→#3551→PR-B; W10 PR-B base feat/provider-model-capabilities on c48ec405f). NO new column: existing Context cell shows 1,048,576 / 262,144 + Reported by provider; existing Tools sub-line under Input shows Tools: Supported / Tools: Not supported; Input Text; rows data-tools-state + data-context-window, cells data-capability=context/input. OpenCode native Work rows: atlas-coder-2 1,048,576 / Supported / Text + Favourited; atlas-mini 262,144 / Not supported / Text. Favourites unchanged; no other frames change. Source: W9 landed message/captures; Light/Dark/Dim + narrow; capture pending.""",
        cap_body)
    cap_pi = (
        cap_landed
        + pw_facts([("Account", """Pi · example compatible endpoint"""), ("Reported source", """get_available_models: contextWindow + input; no tools capability"""), ("Rows", """example/atlas-coder-2, example/atlas-mini"""), ("Last refresh", """11:58""")])
        + """<h3 class="pw-h">Models</h3>"""
        + cap_head
        + cap_row("example/atlas-coder-2", "Pi · get_available_models", """<button type="button">Remove favourite</button>""", "1,048,576", "Reported by provider", "Text", "not-reported", 1048576, True)
        + cap_row("example/atlas-mini", "Pi · get_available_models", """<button type="button">Favourite example/atlas-mini</button>""", "262,144", "Reported by provider", "Text", "not-reported", 262144)
        + """</tbody></table></div>"""
        + callout("Pi reports context but not tools", """Pi get_available_models reports per-model contextWindow (1,048,576 in the recorded Pi 1.0.0 fixture) and input modalities; it does not report a tools capability, so Tools stays Not reported — never guessed from context or runtime events. Context tokens show Reported by provider; Input Text; Tools: Not reported.""")
    )
    fix("provider-models-capabilities-pi", "Pi · Models · capabilities",
        """Round-23 Pass 632 aligned to W9 landed scenario provider-models-capabilities-pi (captures after-23-capabilities 4x3 0 failed): Pi rows example/atlas-coder-2 (Context 1,048,576 + Reported by provider; Input Text; Tools: Not reported; Favourited) and example/atlas-mini (Context 262,144; Input Text; Tools: Not reported); row data-tools-state=not-reported + data-context-window; cells data-capability=context/input; no new column; no tools capability reported; runtime usage separate. Source: W9 landed message/captures; capture pending.""",
        cap_pi)
    cap_absent = (
        cap_landed
        + pw_facts([("Account", """Codex · w•••@example.com"""), ("Honest absent", """model/list reports model/display name/default efforts only — no per-model context or tools capability"""), ("Other absent sources", """Claude supportedModels, Muse, Cursor /v1/models, Antigravity/Kiro/ACP _meta, base OpenCode ACP"""), ("Last refresh", """11:58""")])
        + """<h3 class="pw-h">Models</h3>"""
        + cap_head
        + cap_row("gpt-6-astra", "Codex · model/list", """<button type="button">Remove favourite</button>""", "Not reported", "No per-model context reported", "Unknown", "not-reported", None, True)
        + cap_row("gpt-6-mini", "Codex · model/list", """<button type="button">Favourite gpt-6-mini</button>""", "Unknown", "No per-model context reported", "Unknown", "not-reported")
        + """</tbody></table></div>"""
        + callout("Honest Unknown / Not reported", """Codex, Claude, Muse, Cursor, Antigravity/Kiro/ACP and base OpenCode ACP report no per-model context/tool capability: Context reads Unknown / Not reported, Input reads Unknown, Tools: Not reported. Never estimated from runtime usage contextWindow events or hard-coded; favourites copy/behaviour unchanged.""")
    )
    fix("provider-models-capabilities-absent", "Codex · Models · capabilities · absent",
        """Round-23 Pass 632 aligned to W9 landed scenario provider-models-capabilities-absent (captures after-23-capabilities 4x3 0 failed): Codex gpt-6-astra (Context Not reported; Input Unknown; Tools: Not reported; Favourited) and gpt-6-mini (Context Unknown; Input Unknown; Tools: Not reported); rows data-tools-state=not-reported without data-context-window; cells data-capability=context/input; no new column. Honest absent for Codex/Claude/Muse/Cursor/Antigravity/Kiro/ACP/base ACP; runtime usage separate. Source: W9 landed message/captures; capture pending.""",
        cap_absent)
    fix("provider-models-capabilities-narrow", "OpenCode Work · Models · capabilities · narrow",
        """Narrow 420 px OpenCode Work capabilities (amended to landed narrow): existing Models table horizontal scroll inside .pw-table-wrap — Favourite + Input (Tools: Supported wrapped) + Context values reachable by scrolling the table wrap; no page sideways scroll; no stacked cards. Rows data-tools-state + data-context-window, cells data-capability=context/input. Source: W9 landed narrow capture/drift (provider-models-capabilities-narrow 420 Work); capture pending.""",
        cap_body, narrow=True)


    # ---------------------------------------------------------------- Pass 634 Round-25: provider Permissions & MCP read-only section (aligned to W9 providerNativePolicy DOM; W10 ProviderNativePolicy)
    mcp_codex_frame = (
        head("CX", """External CLI · 0.14.2 · Local service on this Mac""", "Ready", "good", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Provider <b>Codex · Codex CLI</b></span><span>Reported <b>2 MCP servers · approval + sandbox</b></span><span>Ownership <b>You (user-owned profile) · read-only</b></span><span>Last read <b>11:58</b></span></div>"""
        + """<h3 class="provider-h">Behavior</h3><p class="provider-sub">Existing Behavior controls are unchanged; the read-only Permissions &amp; MCP section sits after facts and before Requested, sent and confirmed.</p>"""
        + np_section("user",
            np_row("owner", pw_facts([("Owner", "You (user-owned profile)")])) + np_row("source", pw_facts([("Source", "Codex config.toml")]))
            + np_row("permissions",
                '<h4 class="pw-h">Permissions &amp; approval</h4>'
                + pw_facts([("Source", "Codex config.toml"), ("Approval policy", "on-request"), ("Sandbox", "workspace-write")]),
                ' data-permissions-configured="true"')
            + np_row("mcp",
                '<h4 class="pw-h">MCP servers</h4>'
                + pw_facts([("MCP servers", "3 servers"), ("Scope", "Config file"), ("Source", "Codex config.toml")])
                + '<ul class="pw-native-policy-list" aria-label="MCP servers reported by the provider"><li data-mcp-server="filesystem" data-transport="stdio"><b>filesystem</b><small>stdio</small></li><li data-mcp-server="linear" data-transport="sse"><b>linear</b><small>sse</small></li><li data-mcp-server="notion" data-transport="http"><b>notion</b><small>http</small></li></ul>',
                ' data-mcp-count="3" data-mcp-scope="config" data-mcp-omitted="0"')
            + np_pointer("Config edits model, effort, Codex approval and sandbox permissions, and MCP servers; saved commands, arguments and URLs are never shown."),
            config_pointer="true", notes='<p class="pw-muted">Cloud-managed or macOS MDM requirements are not read by this service.</p>')
    )
    fix("provider-mcp-permissions", "Codex · Behavior · Permissions & MCP (read-only)",
        """Round-25 Pass 634 aligned to W9 providerNativePolicy DOM/classes + W10 final ProviderNativePolicy shape: Codex Behavior host gains read-only Permissions & MCP section (no new route; existing Behavior controls unchanged; section after Facts before Requested, sent and confirmed). Section: [data-policy-section=mcp-permissions] data-owner=user data-read-only=true data-locks-unknown=false data-config-pointer=true data-admin-managed=false; heading Permissions & MCP (h3) + Read-only pill + Not editable here; facts Owner You (user-owned profile), Source Codex config.toml; [data-policy-row=permissions][data-permissions-configured=true] with Source/Approval policy on-request/Sandbox workspace-write; [data-policy-row=mcp][data-mcp-count=2][data-mcp-scope=config][data-mcp-omitted=0] with MCP servers 2 servers/Scope Config file/Source + list li[data-mcp-server][data-transport] github stdio + postgres-dev http; notes cloud/MDM caveat; config_pointer true → Open Config button data-open-config + exact note Config edits model and effort only; MCP and permission settings are preserved there, not edited. Zero editable controls; no secrets/paths; no new route. Empty/absent/unknown variants per W10: mcp.server_count=0 → 0 servers; mcp absent → Not reported; permissions.configured=false → Not configured; admin/unknown values not shown. Align W9 fixtures/captures.""",
        mcp_codex_frame)
    mcp_claude_frame = (
        head("CC", """External CLI · 2.1.318 · Local service on this Mac""", "Ready · session unverified", "good", """<button>Locate executable</button>""" + recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Provider <b>Claude Code · 2.1.318</b></span><span>Reported <b>2 MCP servers · default mode + rule counts</b></span><span>Ownership <b>You (user-owned profile) · read-only</b></span><span>Last read <b>11:58</b></span></div>"""
        + """<h3 class="provider-h">Behavior</h3><p class="provider-sub">Existing Behavior controls are unchanged; the read-only Permissions &amp; MCP section sits after Facts and before Requested, sent and confirmed.</p>"""
        + mcp_claude_section
    )
    fix("provider-mcp-permissions-claude", "Claude Code · Behavior · Permissions & MCP (read-only)",
        """Round-25 Pass 634 aligned to W9 providerNativePolicy DOM + W10: Claude Behavior host read-only Permissions & MCP section — data-owner=user, data-read-only=true, data-locks-unknown=false, data-config-pointer=true, data-admin-managed=false; Owner You (user-owned profile), Source Claude settings.json; permissions row configured true: Source Claude settings.json, Default mode default, Allow rules 3 rules, Deny rules 1 rule, Ask rules 1 rule, Additional directories 0 directories; mcp row Scope Project .mcp.json, Source Project .mcp.json, 2 servers (github stdio, linear http), data-mcp-count=2 data-mcp-scope=project data-mcp-omitted=0; notes project scope + cloud/MDM caveat; Open Config button data-open-config + exact note (Config edits model and effort only; MCP and permission settings are preserved there, not edited) only because config_pointer true (user-owned settings.json; Project .mcp.json is never a pointer). No project/no .mcp.json → mcp absent → Not reported; empty mcpServers → 0 servers; permissions absent → Not reported; configured=false → Not configured. Existing provider-claude also gains this section. Align W9 fixtures/captures.""",
        mcp_claude_frame)
    mcp_locked_frame = (
        head("CX", """External CLI · 0.14.2 · Local service on this Mac""", "Ready · managed policy", "good", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Provider <b>Codex · Codex CLI</b></span><span>Reported <b>Admin policy · values not shown</b></span><span>Ownership <b>Your organization (admin/MDM policy) · read-only</b></span><span>Last read <b>11:58</b></span></div>"""
        + """<h3 class="provider-h">Behavior</h3><p class="provider-sub">Existing Behavior controls are unchanged; the read-only Permissions &amp; MCP section reports the admin/MDM lock and hides effective values.</p>"""
        + np_section("admin",
            np_row("owner", pw_facts([("Owner", "Your organization (admin/MDM policy)")]))
            + np_row("source", pw_facts([("Managed by", "Codex admin requirements")])),
            locks_unknown="false", config_pointer="false", admin_managed="true",
            reason="Managed by your organization (admin/MDM policy). MCP and permission settings are read-only here and their effective values are not shown.",
            reason_title="Managed by your organization")
        + """<div class="callout"><b>Values hidden, never inferred</b><p>Owner admin: permissions and mcp absent; source absent; admin_managed true; locks_unknown false; config_pointer false → no Open Config button. No editable controls; check the managed policy source or provider app.</p></div>"""
    )
    fix("provider-mcp-permissions-locked", "Claude Code · Behavior · Permissions & MCP locked (admin/MDM)",
        """Round-25 Pass 634 aligned to W9 providerNativePolicy DOM + W10 final freeze: owner admin/MDM readable — [data-policy-section=mcp-permissions] data-owner=admin data-read-only=true data-locks-unknown=false data-config-pointer=false data-admin-managed=true; heading Permissions & MCP + Read-only + Not editable here; reason callout title Managed by your organization with p[data-policy-reason=true] exact “Managed by your organization (admin/MDM policy). MCP and permission settings are read-only here and their effective values are not shown.”; facts Owner Your organization (admin/MDM policy), Managed by Claude managed policy settings; permissions/mcp rows absent (values not shown); no Open Config; no editable controls. Unknown variants (owner unknown, admin unreadable locks_unknown true; user config unreadable locks_unknown false) in provider-mcp-permissions-unknown. Align W9 fixture/captures.""",
        mcp_locked_frame)
    mcp_unknown_frame = (
        head("CX", """External CLI · 0.14.2 · Local service on this Mac""", "Ready · policy unreadable", "wait", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Provider <b>Codex · Codex CLI</b></span><span>Reported <b>Policy unreadable · values not shown</b></span><span>Ownership <b>Not determined · read-only</b></span><span>Last read <b>11:58</b></span></div>"""
        + """<h3 class="provider-h">Behavior</h3><p class="provider-sub">Existing Behavior controls are unchanged; the read-only Permissions &amp; MCP section reports why values cannot be shown.</p>"""
        + np_section("unknown",
            np_row("owner", pw_facts([("Owner", "Not determined")]))
            + np_row("source", pw_facts([("Managed by", "Codex admin requirements")])),
            locks_unknown="true", config_pointer="false", admin_managed="true",
            reason="Admin policy settings exist but could not be read, so MCP and permission settings cannot be reported.",
            reason_title="Permissions & MCP not reported")
        + """<div class="callout"><b>User-config unreadable variant</b><p data-policy-reason="user-unreadable">Owner unknown, admin_managed false, locks_unknown false, source Codex config.toml kept, config_pointer false; reason “The Codex config could not be read safely; MCP and permission settings are not reported.” No values, no zero/none/editable claims, no Open Config button.</p></div>"""
    )
    fix("provider-mcp-permissions-unknown", "Claude Code · Behavior · Permissions & MCP unknown",
        """Round-25 Pass 634 aligned to W9 providerNativePolicy DOM + W10 final freeze: admin policy unreadable/invalid → owner unknown, admin_managed true, locks_unknown true, config_pointer false; reason callout title Permissions & MCP not reported + p[data-policy-reason=true] exact “Admin policy settings exist but could not be read, so MCP and permission settings cannot be reported.”; facts Owner Not determined, Managed by Claude managed policy settings; permissions/mcp rows absent (values not shown); no Open Config; no editable controls. User-config unreadable variant: owner unknown, admin_managed false, locks_unknown false, source Claude settings.json, config_pointer false; exact reason “The Claude settings could not be read safely; MCP and permission settings are not reported.” Align W9 fixture/captures.""",
        mcp_unknown_frame)
    mcp_absent_frame = (
        head("PI", """External CLI · 0.9.4 · Local service on this Mac""", "Ready", "good", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Provider <b>Pi · example endpoint</b></span><span>Reported <b>Not reported here</b></span><span>Ownership <b>Absent · read-only</b></span><span>Last read <b>11:58</b></span></div>"""
        + """<h3 class="provider-h">Behavior</h3><p class="provider-sub">Existing Behavior controls are unchanged; Pi does not report a native MCP/permission policy.</p>"""
        + mcp_absent_section
    )
    fix("provider-mcp-permissions-absent", "Pi · Behavior · Permissions & MCP not reported",
        """Round-25 Pass 634 aligned to W9 providerNativePolicy DOM + W10: other provider (Pi) → native_policy absent; section [data-policy-section=mcp-permissions] data-owner=absent data-read-only=true data-locks-unknown=false data-config-pointer=false data-admin-managed=false + data-policy-absent=true; heading Permissions & MCP + Read-only pill + Not editable here; p[data-policy-absent=true] exact “Not reported here. Edit MCP and permission settings in the provider's own configuration.”; no facts/rows, no values, no Open Config, no editable controls; no inference of none/zero/defaults/other provider; existing Behavior controls unchanged. Align W9 fixture/captures.""",
        mcp_absent_frame)
    mcp_empty_frame = (
        head("CX", """External CLI · 0.14.2 · Local service on this Mac""", "Ready", "good", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Provider <b>Codex · Codex CLI</b></span><span>Reported <b>0 servers · Not configured</b></span><span>Ownership <b>You (user-owned profile) · read-only</b></span><span>Last read <b>11:58</b></span></div>"""
        + """<h3 class="provider-h">Behavior</h3><p class="provider-sub">Existing Behavior controls are unchanged; readable Codex config with no MCP or permission keys reads reported-empty, never absent.</p>"""
        + np_section("user",
            np_row("owner", pw_facts([("Owner", "You (user-owned profile)")]))
            + np_row("source", pw_facts([("Source", "Codex config.toml")]))
            + np_row("permissions", '<h4 class="pw-h">Permissions &amp; approval</h4>' + pw_facts([("Source", "Codex config.toml"), ("Approval policy", "Not configured"), ("Sandbox", "Not configured")]) + '<p class="pw-muted">Reported as not configured in Codex config.toml; Orbyn does not guess a policy value.</p>', ' data-permissions-configured="false"')
            + np_row("mcp", '<h4 class="pw-h">MCP servers</h4>' + pw_facts([("MCP servers", "0 servers"), ("Scope", "Config file"), ("Source", "Codex config.toml")]) + '<p class="pw-muted">No MCP servers are configured in Codex config.toml.</p>', ' data-mcp-count="0" data-mcp-scope="config" data-mcp-omitted="0"')
            + np_pointer("Config edits model, effort, Codex approval and sandbox permissions, and MCP servers; saved commands, arguments and URLs are never shown."),
            config_pointer="true", notes='<p class="pw-muted">Readable config with no keys reads 0 servers / Not configured; a missing Codex config.toml reads Not reported. Cloud-managed or macOS MDM requirements are not read by this service.</p>')
    )
    fix("provider-mcp-permissions-empty", "Codex · Behavior · Permissions & MCP empty (reported none)",
        """Round-25 Pass 634 aligned to W9 fixture/capture provider-mcp-permissions-empty (Codex): owner user, data-config-pointer=true, data-admin-managed=false, locks_unknown=false; Owner You (user-owned profile), Source Codex config.toml; [data-policy-row=permissions][data-permissions-configured=false] Source/Approval policy Not configured/Sandbox Not configured + “Reported as not configured in Codex config.toml; Orbyn does not guess a policy value.”; [data-policy-row=mcp][data-mcp-count=0][data-mcp-scope=config] 0 servers + “No MCP servers are configured in Codex config.toml.”; Open Config + exact note; notes. Reported-empty is not absent: missing config.toml → mcp/permissions absent → Not reported. Align W9 captures/hooks.""",
        mcp_empty_frame)
    fix("provider-mcp-permissions-narrow", "Codex · Behavior · Permissions & MCP · narrow",
        """Narrow 420 px Codex Behavior Permissions & MCP: summary strip; section heading + Read-only + Not editable here; facts and MCP server list (names/transports) wrap; Open Config button + exact note stay reachable; no editable controls; no page sideways scroll. Align W9 narrow capture.""",
        mcp_codex_frame, narrow=True)


    # ---------------------------------------------------------------- Pass 636 Round-27: Codex Config-tab permission editing (W10 freeze: approval_policy + sandbox_mode closed keys; MCP editing deferred)
    POLICY_PATH = "~/.codex/config.toml"
    POLICY_APPROVAL = ["Not set", "untrusted", "on-request", "never"]
    POLICY_SANDBOX = ["Not set", "read-only", "workspace-write", "danger-full-access"]
    POLICY_PREV = SNAP_PRIOR
    POLICY_RESTORE = SNAP_RESTORE

    def policy_select(label, key, options, value, *, disabled=False, note=""):
        opts = "".join("<option" + (" selected" if o == value else "") + ">" + o + "</option>" for o in options)
        dis = " disabled" if disabled else ""
        return ('<label class="pw-field">' + label + '<select' + dis + '>' + opts + '</select>'
                + ('<small>' + note + '</small>' if note else '') + '</label>')

    def policy_input(label, key, value, *, disabled=False, note="", placeholder="Not set in profile"):
        dis = " disabled" if disabled else ""
        val = ' value="' + value + '"' if value else ''
        return ('<label class="pw-field">' + label + '<input' + dis + val + ' placeholder="' + placeholder + '" spellCheck="false">'
                + ('<small>' + note + '</small>' if note else '') + '</label>')

    def policy_row(label, key, effective, source, default, profile, over):
        return ('<b>' + label + '</b><small>' + key + '</small>', effective, source, default, profile, over)

    def policy_effective(rows, *, prior=POLICY_PREV, restore=POLICY_RESTORE, locks="None reported", overrides="Active profile work overrides base values", path=POLICY_PATH):
        return ('<h3 class="pw-h">Effective configuration</h3>'
                + pw_facts([
                    ("Effective source", """Orbyn defaults + profile work"""),
                    ("Profile path", path),
                    ("Locks", locks),
                    ("Overrides", overrides),
                    ("Compatibility", """Supported TOML · preview and validate available"""),
                    ("Prior version", prior),
                    ("Restore", restore),
                ])
                + pw_table(("Key", "Effective", "Source", "Orbyn default", "Profile value", "Overridden or locked"), rows, label="Effective configuration")
                + """<ul class="pw-key-list"><li>The active profile work overrides base values; an edit goes to whichever sets the key.</li><li>MCP keys are preserved by Config ownership; they are not edited here and are never echoed in this view.</li></ul>""")

    def policy_box(inner, *, path=POLICY_PATH, intro="", note="", controls=True, controls_note="", preview_disabled=False):
        ctrls = ""
        if controls:
            pdis = " disabled" if preview_disabled else ""
            ctrls = ('<div class="pw-controls"><button type="button" class="primary"' + pdis + '>Preview changes</button><button type="button">Reset to Orbyn defaults</button><button type="button" disabled>Open profile file</button>'
                     + ('<span class="pw-muted">' + controls_note + '</span>' if controls_note else '') + '</div>')
        return ('<h3 class="pw-h">Edit managed keys</h3><div class="pw-box"><b>' + path + '</b><p>' + intro + '</p>'
                + ('<p class="pw-muted">' + note + '</p>' if note else '')
                + '<div class="pw-inline-form">' + inner + '</div></div>' + ctrls)

    # ---------------------------------------------------------------- Pass 636 Round-27: Codex Config-tab permission editing states (W10 freeze; W9 UI alignment pending)
    POLICY_EDIT_FIELDS = (
        policy_input("Model (model)", "model", "gpt-6-mini", note="Effective now: gpt-6-mini. Empty removes the key from the profile.")
        + policy_input("Reasoning effort (model_reasoning_effort)", "model_reasoning_effort", "medium", note="Effective now: medium. Empty removes the key from the profile.")
        + policy_select("Approval policy (approval_policy)", "approval_policy", POLICY_APPROVAL, "on-request", note="Allowed values: untrusted, on-request, never. Choose Not set to remove the key.")
        + policy_select("Sandbox mode (sandbox_mode)", "sandbox_mode", POLICY_SANDBOX, "workspace-write", note="Allowed values: read-only, workspace-write, danger-full-access. Choose Not set to remove the key.")
    )
    POLICY_EFFECTIVE_CURRENT = (
        policy_row("Model", "model", "gpt-6-mini", "Active profile", "gpt-6-astra", "gpt-6-mini", "gpt-6-astra (Profile file)")
        + policy_row("Reasoning effort", "model_reasoning_effort", "medium", "Profile file", "medium", "medium", "—")
        + policy_row("Approval policy", "approval_policy", "on-request", "Profile file", "—", "on-request", "—")
        + policy_row("Sandbox mode", "sandbox_mode", "workspace-write", "Profile file", "—", "workspace-write", "—")
    )
    codex_policy_edit = (
        codex_top(True, "policy-edit", SHARED_BASE)
        + policy_effective(POLICY_EFFECTIVE_CURRENT)
        + policy_box(POLICY_EDIT_FIELDS, intro="Only Orbyn-managed keys are shown; every other key, table and comment stays untouched and is never echoed here. Clear a value to remove that key from the profile.", controls_note="", preview_disabled=True)
        + """<h3 class="pw-h">Previous version</h3>""" + snapshot_box("sha256:codex-7f3a")
        + NO_LOCAL_BASE
        + rules_callouts
        + callout("What this edit covers", """Config edits model, reasoning effort and Codex approval and sandbox permissions only. MCP settings are preserved there, not edited; they are never echoed, added, removed or rotated in this view. Approval policy and sandbox mode are closed lists (untrusted/on-request/never and read-only/workspace-write/danger-full-access); any other value is refused before writing.""")
    )
    fix("provider-codex-policy-edit", "Codex · Config · permission editing (edit form)",
        """Round-27 Pass 636 design-ahead aligned to W10 freeze (Config tab Codex; approval_policy + sandbox_mode closed selects; MCP editing deferred; Behavior stays read-only with Codex pointer note). Edit form: ownership Edit supported profile; shared Codex config warning; effective table 4 keys (Model, Reasoning effort, Approval policy, Sandbox mode); edit box with Model/Reasoning effort inputs + Approval policy select (Not set/untrusted/on-request/never; pending never) + Sandbox mode select (Not set/read-only/workspace-write/danger-full-access; pending read-only); effective now notes; Preview changes / Reset to Orbyn defaults; previous version snapshot; No local admin file; rules; What this edit covers (MCP preserved, not edited; closed lists). No new route/contract/TS; existing Config DOM hooks unchanged (W9 UI pending). No secrets; writes only via Preview → Apply. W9 scenario/captures/DOM hooks pending; align copy/DOM when landed.""",
        codex_policy_edit)

    # validation errors — server/client refusal, nothing written
    codex_policy_validation = (
        codex_top(True, "policy-validation", SHARED_BASE)
        + """<div class="callout alert" role="alert"><b>Couldn't preview the change</b><p>Codex approval_policy must be one of: untrusted, on-request, never.</p><p>Nothing was written; the profile and its generation are unchanged. Fix the value and preview again.</p></div>"""
        + policy_effective(POLICY_EFFECTIVE_CURRENT)
        + policy_box(
            policy_input("Model (model)", "model", "gpt-6-mini", note="Effective now: gpt-6-mini. Kept; not the error.")
            + policy_input("Reasoning effort (model_reasoning_effort)", "model_reasoning_effort", "medium", note="Effective now: medium. Kept; not the error.")
            + policy_select("Approval policy (approval_policy)", "approval_policy", POLICY_APPROVAL, "never", note="Refused: not one of untrusted, on-request, never.")
            + policy_select("Sandbox mode (sandbox_mode)", "sandbox_mode", POLICY_SANDBOX, "read-only", note="Refused: not one of read-only, workspace-write, danger-full-access."),
            intro="Your edits are kept in the form so you can fix them; the request was refused before any write. Nothing was written and no snapshot changed.",
            controls=False)
        + """<h3 class="pw-h">Previous version</h3>""" + snapshot_box("sha256:codex-7f3a")
        + NO_LOCAL_BASE
        + rules_callouts
        + callout("Server validation messages (400 invalid_input)", """<ul class="key-list"><li><span><b>Unknown approval value:</b> Codex approval_policy must be one of: untrusted, on-request, never.</span></li><li><span><b>Unknown sandbox value:</b> Codex sandbox_mode must be one of: read-only, workspace-write, danger-full-access.</span></li><li><span><b>Unknown key:</b> Orbyn does not edit &#96;x&#96; in the Codex profile.</span></li><li><span><b>Empty value:</b> The value for &#96;approval_policy&#96; is empty. Clear the key instead. (use null to clear)</span></li><li><span><b>Duplicate key:</b> &#96;approval_policy&#96; is listed twice.</span></li></ul><p>Client may mirror the two allowed-list messages; the server refuses unknown keys/values, empty strings and duplicates. A structured value is a separate 409 refusal (see provider-codex-policy-structured).</p>""")
    )
    fix("provider-codex-policy-validation", "Codex · Config · permission editing · validation errors",
        """Round-27 Pass 636 design-ahead aligned to W10 freeze: Config tab Codex validation refusal — nothing written. Alert role=alert: The profile was not written + exact Codex approval_policy must be one of: untrusted, on-request, never. and Codex sandbox_mode must be one of: read-only, workspace-write, danger-full-access.; edits kept in form; effective table unchanged; no snapshot change. Callout lists exact 400 messages: unknown key Orbyn does not edit x in the Codex profile.; empty The value for approval_policy is empty. Clear the key instead.; duplicate approval_policy is listed twice.; allowed-list messages; client mirror allowed-list; structured 409 separate. No write occurred; no new route/contract; W9 UI/DOM/captures pending; align.""",
        codex_policy_validation)

    # preview / confirm for permission changes
    codex_policy_preview = (
        codex_top(True, "policy-preview", SHARED_BASE)
        + policy_effective(POLICY_EFFECTIVE_CURRENT)
        + """<h3 class="pw-h">Preview changes</h3><div class="pw-box"><b>~/.codex/config.toml</b><p>2 managed keys would change. Nothing is written yet.</p>"""
        + pw_table(("Key", "Profile before", "Profile after", "Effective before", "Effective after"), [
            ("""<b>Approval policy</b><small>approval_policy</small>""", """on-request""", """<b>never</b>""", """on-request""", """<b>never</b>"""),
            ("""<b>Sandbox mode</b><small>sandbox_mode</small>""", """workspace-write""", """<b>read-only</b>""", """workspace-write""", """<b>read-only</b>"""),
        ], label="Preview changes")
        + """<div class="pw-tags"><span class="pill sm good">Comments preserved</span><span class="pill sm good">Unknown fields preserved</span></div><div class="pw-controls"><button type="button" class="primary">Apply changes</button><button type="button">Discard preview</button></div></div>"""
        + """<p class="pw-muted">Model and reasoning effort are unchanged in this preview. Apply sends edits approval_policy=never and sandbox_mode=read-only with expected_generation from the re-read profile; a concurrent change is refused as 409 config_conflict and nothing is written.</p>"""
        + """<h3 class="pw-h">Previous version</h3>""" + snapshot_box("sha256:codex-7f3a")
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-codex-policy-preview", "Codex · Config · permission editing · preview / confirm",
        """Round-27 Pass 636 design-ahead aligned to W10 freeze: Config tab Codex preview/confirm for permission edits — 2 managed keys would change (Approval policy on-request → never; Sandbox mode workspace-write → read-only); effective before/after; Comments/Unknown fields/MCP preserved tags; Apply changes / Discard preview; nothing written until Apply; expected_generation + 409 config_conflict note. Existing Config DOM hooks unchanged; W9 UI/captures pending; align preview DOM/hooks/copy. No secrets; MCP preserved/not edited.""",
        codex_policy_preview)

    # applied + previous-version restore
    POLICY_EFFECTIVE_APPLIED = (
        policy_row("Model", "model", "gpt-6-mini", "Active profile", "gpt-6-astra", "gpt-6-mini", "gpt-6-astra (Profile file)")
        + policy_row("Reasoning effort", "model_reasoning_effort", "medium", "Profile file", "medium", "medium", "—")
        + policy_row("Approval policy", "approval_policy", "never", "Profile file", "—", "never", "—")
        + policy_row("Sandbox mode", "sandbox_mode", "read-only", "Profile file", "—", "read-only", "—")
    )
    POLICY_EDIT_APPLIED = (
        policy_input("Model (model)", "model", "gpt-6-mini", note="Effective now: gpt-6-mini. Empty removes the key from the profile.")
        + policy_input("Reasoning effort (model_reasoning_effort)", "model_reasoning_effort", "medium", note="Effective now: medium. Empty removes the key from the profile.")
        + policy_select("Approval policy (approval_policy)", "approval_policy", POLICY_APPROVAL, "never", note="Allowed values: untrusted, on-request, never. Choose Not set to remove the key.")
        + policy_select("Sandbox mode (sandbox_mode)", "sandbox_mode", POLICY_SANDBOX, "read-only", note="Allowed values: read-only, workspace-write, danger-full-access. Choose Not set to remove the key.")
    )
    codex_policy_applied = (
        codex_top(True, "policy-applied", SHARED_BASE + callout("Written · 2 changes", """The profile was updated atomically. Comments and unknown fields were preserved.""", "ok"))
        + policy_effective(POLICY_EFFECTIVE_APPLIED, prior="""Snapshot written 22:36 · sha256:9b3f…4e2a · restores over generation sha256:codex-7f3a""", restore="""Person-only · local-only · confirm names 22:36 · enabled""")
        + policy_box(POLICY_EDIT_APPLIED, intro="Readback after the write: approval policy never and sandbox mode read-only are effective from the active profile. Only Orbyn-managed keys are shown; MCP settings and other keys are untouched.", controls_note="Nothing further is written until you preview and apply again.")
        + """<h3 class="pw-h">Previous version</h3>""" + snapshot_box("sha256:codex-7f3a", title="Previous version · snapshot available", sha="9b3f…4e2a", written="22:36")
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-codex-policy-applied", "Codex · Config · permission editing · applied",
        """Round-27 Pass 636 design-ahead aligned to W10 freeze: Config tab Codex applied state after permission write — ok notice Your version was written · 2 changes; comments/unknown fields/MCP preserved; effective table readback Approval policy never, Sandbox mode read-only (source Profile file); edit form readback values; new previous-version snapshot written 22:36 · sha256 9b3f…4e2a · restores over generation sha256:codex-8a1c; Restore previous version enabled; no further writes. W9 UI/captures/hooks pending; align. No secrets; MCP preserved.""",
        codex_policy_applied)

    POLICY_EFFECTIVE_RESTORED = (
        policy_row("Model", "model", "gpt-6-astra", "Active profile", "gpt-6-astra", "gpt-6-astra", "—")
        + policy_row("Reasoning effort", "model_reasoning_effort", "high", "Profile file", "medium", "high", "—")
        + policy_row("Approval policy", "approval_policy", "untrusted", "Profile file", "—", "untrusted", "—")
        + policy_row("Sandbox mode", "sandbox_mode", "read-only", "Profile file", "—", "read-only", "—")
    )
    codex_policy_restore = (
        codex_top(True, "policy-restore", SHARED_BASE + callout("Restored the version from 22:31", """The previous profile version was restored atomically. Prior generation: sha256:codex-7f3a. Restored generation: sha256:codex-9e4b. 4 managed keys changed back to the snapshot. The snapshot was removed after the restore; comments and unknown fields were restored exactly. Nothing else changed.""", "ok"))
        + policy_effective(POLICY_EFFECTIVE_RESTORED, prior="""No snapshot · nothing to restore""", restore="""Not available · no snapshot""")
        + policy_box(
            policy_input("Model (model)", "model", "gpt-6-astra", note="Effective now: gpt-6-astra. Empty removes the key from the profile.")
            + policy_input("Reasoning effort (model_reasoning_effort)", "model_reasoning_effort", "high", note="Effective now: high. Empty removes the key from the profile.")
            + policy_select("Approval policy (approval_policy)", "approval_policy", POLICY_APPROVAL, "untrusted", note="Allowed values: untrusted, on-request, never. Choose Not set to remove the key.")
            + policy_select("Sandbox mode (sandbox_mode)", "sandbox_mode", POLICY_SANDBOX, "read-only", note="Allowed values: read-only, workspace-write, danger-full-access. Choose Not set to remove the key."),
            intro="Restored readback: model gpt-6-astra, reasoning effort high, approval policy untrusted and sandbox mode read-only are effective again. Restore re-reads the profile first and sends expected_generation; a stale generation, admin lock, unreadable admin file or fallback refuses without writing.",
            controls_note="Nothing further is written until you preview and apply again.")
        + callout("Restore confirmation and rules", """<b>Restore the version from 22:31?</b> The current profile (~/.codex/config.toml) is replaced by the snapshot taken at 22:31 (sha256 7c1e…9a2d); the snapshot is removed after a successful restore. Restore re-reads the profile and sends generation sha256:codex-7f3a as expected_generation; the restored generation is sha256:codex-9e4b; nothing runs automatically. A stale generation is refused without writing; current admin locks/unreadable/fallback still refuse restore; the structured value, if any, is restored exactly.""")
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-codex-policy-restore", "Codex · Config · permission editing · previous-version restore",
        """Round-27 Pass 636 design-ahead aligned to W10 freeze: Config tab Codex previous-version restore of approval/sandbox — ok notice Restored the version from 22:36; effective readback Approval policy on-request, Sandbox mode workspace-write; no snapshot after restore; Restore confirmation copy (snapshot 22:36 · sha256 9b3f…4e2a · expected_generation sha256:codex-8a1c; stale/lock/unreadable/fallback refusal; structured preserved); comments/unknown/MCP restored exactly; previous-version snapshot unchanged semantics. W9 UI/captures pending; align confirm dialog DOM/copy (existing provider-config-restore-confirm dialog may be reused). No secrets.""",
        codex_policy_restore)


    # ---------------------------------------------------------------- Pass 636 Round-27: Config permission editing — locked/admin, fallback, structured
    POLICY_LOCKED_EFFECTIVE = (
        policy_row("Model", "model", "gpt-6-mini", "Active profile", "gpt-6-astra", "gpt-6-mini", "gpt-6-astra (Profile file)")
        + policy_row("Reasoning effort", "model_reasoning_effort", "medium", "Profile file", "medium", "medium", "—")
        + policy_row("Approval policy", "approval_policy", "never", "Managed policy", "—", "—", "Locked by Codex admin requirements")
        + policy_row("Sandbox mode", "sandbox_mode", "read-only", "Managed policy", "—", "—", "Locked by Codex admin requirements")
    )
    codex_policy_locked = (
        codex_top(True, "policy-locked", SHARED_BASE + """<div class="pw-ownership-lock">""" + callout("Codex admin requirements lock approval_policy and sandbox_mode", """Both permission keys are non-editable. A preview or write that changes &#96;approval_policy&#96; is refused with 409 config_locked. The same applies to &#96;sandbox_mode&#96;. Model and reasoning effort keep their existing lock rules and stay editable unless directly locked.""", "warn") + """</div>""")
        + policy_effective(POLICY_LOCKED_EFFECTIVE, locks="Codex admin requirements lock approval_policy and sandbox_mode; model and reasoning effort stay editable", overrides="No permission overrides; admin requirements set the permission values")
        + policy_box(
            policy_input("Model (model)", "model", "gpt-6-mini", note="Editable; admin defaults do not lock it.")
            + policy_input("Reasoning effort (model_reasoning_effort)", "model_reasoning_effort", "medium", note="Editable; admin defaults do not lock it.")
            + policy_select("Approval policy (approval_policy)", "approval_policy", POLICY_APPROVAL, "never", disabled=True, note="Locked by Codex admin requirements")
            + policy_select("Sandbox mode (sandbox_mode)", "sandbox_mode", POLICY_SANDBOX, "read-only", disabled=True, note="Locked by Codex admin requirements"),
            intro="Admin requirements lock both permission keys; their values are not editable here. Model and reasoning effort remain editable and are written normally. Locked keys are never written.",
            controls_note="Locked keys are never written; preview and reset cannot bypass a lock. Only editable keys are written.")
        + callout("Refusals and limits", """<ul class="key-list"><li><span><b>Permission edit:</b> 409 config_locked with the exact sentence naming the key: Codex admin requirements lock &#96;approval_policy&#96;. Orbyn cannot change it here. (and the same form for &#96;sandbox_mode&#96;).</span></li><li><span><b>Admin file unreadable/invalid:</b> the whole file is refused as 409 config_locks_unknown — Codex admin requirements exist but could not be read, so Orbyn cannot tell whether they lock these values. Edits are refused until they can be read. Nothing was changed. No values are shown as editable and nothing is written.</span></li><li><span><b>Shared fallback / forced read-only:</b> 409 config_read_only; see provider-codex-policy-fallback.</span></li><li><span><b>Other editable keys:</b> a preview/write that changes only editable keys (model/effort) can still succeed; preview never bypasses a lock, and reset cannot write locked permission keys.</span></li></ul>""")
        + callout("Cloud-managed or macOS MDM requirements", OW_MDM)
        + rules_callouts
    )
    fix("provider-codex-policy-locked", "Codex · Config · permission editing · admin/MDM locked",
        """Round-27 Pass 636 design-ahead aligned to W10 freeze: Config tab Codex admin/MDM locked — both permission keys editable=false, locked_by Codex admin requirements; Approval policy locked_value never (direct admin value), Sandbox mode locked_value read-only (direct admin value); model/effort stay editable (admin defaults not locks); disabled selects with locked values never/read-only and notes Locked by Codex admin requirements; preview/reset cannot bypass locks; 409 config_locked exact sentence naming the key (Codex admin requirements lock the key. Orbyn cannot change it here.); admin unreadable whole-file 409 config_locks_unknown; shared fallback 409 config_read_only; editable keys still writable. W9 UI/hooks/captures pending; align.""",
        codex_policy_locked)

    POLICY_FALLBACK_EFFECTIVE = (
        policy_row("Model", "model", "gpt-6-mini", "Profile file", "gpt-6-astra", "gpt-6-mini", "—")
        + policy_row("Reasoning effort", "model_reasoning_effort", "medium", "Profile file", "medium", "medium", "—")
        + policy_row("Approval policy", "approval_policy", "on-request", "Profile file", "—", "on-request", "—")
        + policy_row("Sandbox mode", "sandbox_mode", "workspace-write", "Profile file", "—", "workspace-write", "—")
    )
    codex_policy_fallback = (
        codex_config_head("""<div class="pw-ownership-readonly pw-ownership-fallback" data-config-ownership="fallback">""" + callout("Shared fallback · read-only", OW_FALLBACK, "alert") + """</div>""")
        + policy_effective(POLICY_FALLBACK_EFFECTIVE, prior="No snapshot · nothing to restore", restore="Not available · shared fallback read-only", locks="None reported", overrides="No profile values; shared fallback is read-only")
        + """<h3 class="pw-h">Managed keys</h3><div class="pw-box"><b>~/.codex/config.toml</b><p>Read-only here: every managed key is non-editable, including approval policy and sandbox mode. There is no ownership choice, Edit, Apply, Preview or Reset in this view; a direct write is refused with 409 config_read_only and nothing is written.</p><div class="pw-inline-form">"""
        + policy_input("Model (model)", "model", "gpt-6-mini", disabled=True, note="Read-only here · 409 config_read_only.")
        + policy_input("Reasoning effort (model_reasoning_effort)", "model_reasoning_effort", "medium", disabled=True, note="Read-only here · 409 config_read_only.")
            + policy_select("Approval policy (approval_policy)", "approval_policy", POLICY_APPROVAL, "never", disabled=True, note="Locked by Codex admin requirements")
        + policy_select("Sandbox mode (sandbox_mode)", "sandbox_mode", POLICY_SANDBOX, "workspace-write", disabled=True, note="Read-only here · 409 config_read_only.")
        + """</div></div>"""
        + rules_callouts
        + callout("Refusal and reason", """409 config_read_only — This connection's own Codex home could not be isolated; this is the shared Codex config, so Orbyn will not edit it here to avoid changing other Codex connections. Nothing was changed.""")
        + callout("MCP settings", """MCP settings are preserved and never edited here; the shared fallback refusal covers every managed key. Config does not add, remove, rename or rotate MCP servers, commands, arguments, URLs, environment or headers.""")
    )
    fix("provider-codex-policy-fallback", "Codex · Config · permission editing · shared fallback read-only",
        """Round-27 Pass 636 design-ahead aligned to W10 freeze: Config tab Codex shared fallback read-only (connection's own Codex home could not be isolated; shared=true, read_only=true, locks_unknown=false) — alert Shared fallback · read-only + reason; all four managed keys disabled incl. approval_policy/sandbox_mode; no ownership choice/Edit/Apply/Preview/Reset; 409 config_read_only; facts; MCP preserved; no secrets. Existing config ownership fallback copy + new permission keys. W9 UI/hooks/captures pending; align.""",
        codex_policy_fallback)

    POLICY_STRUCTURED_EFFECTIVE = (
        policy_row("Model", "model", "gpt-6-mini", "Active profile", "gpt-6-astra", "gpt-6-mini", "gpt-6-astra (Profile file)")
        + policy_row("Reasoning effort", "model_reasoning_effort", "medium", "Profile file", "medium", "medium", "—")
        + policy_row("Approval policy", "approval_policy", "Not reported", "Provider default", "—", "—", "Locked by Codex config.toml · Structured value")
        + policy_row("Sandbox mode", "sandbox_mode", "workspace-write", "Profile file", "—", "workspace-write", "read-only (Profile base)")
    )
    codex_policy_structured = (
        codex_top(True, "policy-structured", SHARED_BASE + """<div class="callout" role="note"><b>Structured approval_policy preserved</b><p>Codex config.toml sets approval_policy to a structured value; Orbyn preserves it untouched and cannot edit it. Other managed keys remain editable; reset preserves the structured value.</p></div>""")
        + policy_effective(POLICY_STRUCTURED_EFFECTIVE, locks="Codex config.toml sets approval_policy to a structured value; that key is non-editable; other keys stay editable", overrides="Sandbox mode profile value overrides base; structured approval_policy is preserved untouched")
        + policy_box(
            policy_input("Model (model)", "model", "gpt-6-mini", note="Effective now: gpt-6-mini. Editable.")
            + policy_input("Reasoning effort (model_reasoning_effort)", "model_reasoning_effort", "medium", note="Effective now: medium. Editable.")
            + policy_select("Approval policy (approval_policy)", "approval_policy", ["Not set", "untrusted", "on-request", "never", "Structured value"], "Structured value", disabled=True, note="Locked by Codex config.toml; it cannot be edited here.")
            + policy_select("Sandbox mode (sandbox_mode)", "sandbox_mode", POLICY_SANDBOX, "workspace-write", note="Allowed values: read-only, workspace-write, danger-full-access. Choose Not set to remove the key."),
            intro="Approval policy is a structured TOML value; Orbyn cannot edit it and does not echo its contents. Sandbox mode and the other managed keys stay editable. Reset removes only managed keys and preserves the structured value.",
            controls_note="Structured approval_policy is never written; preview, apply and reset preserve it untouched. Only editable keys are written.")
        + callout("Structured value rules", """<ul class="key-list"><li><span><b>Read:</b> a structured approval_policy no longer fails the read; it is preserved untouched and shown as non-editable (locked_by=Codex config.toml, locked_value=Structured value; effective value absent).</span></li><li><span><b>Edit refusal:</b> 409 config_structured_value — The Codex profile sets &#96;approval_policy&#96; to a structured value Orbyn cannot edit. Edit it in the provider's own configuration.</span></li><li><span><b>Other keys:</b> sandbox mode and model/effort remain editable; reset removes only managed model/effort/approval/sandbox keys and preserves the structured value, MCP and comments.</span></li></ul>""")
        + """<h3 class="pw-h">Previous version</h3>""" + snapshot_box("sha256:codex-7f3a")
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-codex-policy-structured", "Codex · Config · permission editing · structured approval_policy",
        """Round-27 Pass 636 design-ahead aligned to W10 freeze: Config tab Codex structured approval_policy — read succeeds, preserved untouched, non-editable (locked_by Codex config.toml, locked_value Structured value; effective absent); alert The profile was not written + exact 409 structured refusal sentence; approval select disabled Structured value — not editable; sandbox + model/effort editable; reset preserves structured value/MCP/comments; W9 note Locked by Codex config.toml / Structured value — not editable; 409 config_structured_value; W9 UI/hooks/captures pending; align.""",
        codex_policy_structured)


    # ---------------------------------------------------------------- Pass 636 Round-27: Config permission editing — empty, missing + narrow coverage
    POLICY_UNSET_EFFECTIVE = (
        policy_row("Model", "model", "Not set", "Provider default", "—", "—", "—")
        + policy_row("Reasoning effort", "model_reasoning_effort", "Not set", "Provider default", "—", "—", "—")
        + policy_row("Approval policy", "approval_policy", "Not set", "Provider default", "—", "—", "—")
        + policy_row("Sandbox mode", "sandbox_mode", "Not set", "Provider default", "—", "—", "—")
    )
    POLICY_UNSET_FIELDS = (
        policy_input("Model (model)", "model", "", note="Effective now: provider default. Empty removes the key from the profile.")
        + policy_input("Reasoning effort (model_reasoning_effort)", "model_reasoning_effort", "", note="Effective now: provider default. Empty removes the key from the profile.")
        + policy_select("Approval policy (approval_policy)", "approval_policy", POLICY_APPROVAL, "Not set", note="Allowed values: untrusted, on-request, never. Choose Not set to remove the key.")
        + policy_select("Sandbox mode (sandbox_mode)", "sandbox_mode", POLICY_SANDBOX, "Not set", note="Allowed values: read-only, workspace-write, danger-full-access. Choose Not set to remove the key.")
    )
    codex_policy_empty = (
        codex_top(True, "policy-empty", "")
        + pw_facts([
            ("Profile path", POLICY_PATH),
            ("Profile exists", """Yes — readable"""),
            ("Generation", """hash from the readable profile"""),
            ("Locks", """None reported"""),
        ])
        + policy_effective(POLICY_UNSET_EFFECTIVE, prior="No snapshot · nothing to restore", restore="Not available · no snapshot", overrides="No profile values; provider defaults apply")
        + policy_box(POLICY_UNSET_FIELDS, intro="This profile exists and is readable, but none of the managed keys are set. Choose values and preview; choosing a value writes the active profile when it sets the key, otherwise base. Choosing Not set sends null to clear the key.", controls_note="Editable: the profile exists; saving a value updates it. Nothing is written until you apply the preview.")
        + """<h3 class="pw-h">Previous version</h3><div class="pw-box"><b>Previous version · no snapshot</b><p>No successful write or reset has recorded a snapshot for this profile. Restore previous version is not available until a write records one.</p></div>"""
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-codex-policy-empty", "Codex · Config · permission editing · empty (readable, keys unset)",
        """Round-27 Pass 636 design-ahead aligned to W10 freeze: Config tab Codex readable empty profile (exists=true, generation hash) — approval_policy/sandbox_mode + model/effort unset; select current Not set (profile ?? profile_base ?? ""); effective absent / source provider_default / profile absent; all four managed keys EDITABLE (correcting earlier read-only assumption); choosing value sends edits, Not set sends null; no missing note; reset/clear semantics; W9 UI/hooks/captures pending; align.""",
        codex_policy_empty)

    codex_policy_missing = (
        codex_top(True, "policy-missing", """<div class="callout" role="note"><b>The profile does not exist yet</b><p>The profile does not exist yet; saving a value creates it.</p><p>All four managed keys are editable with expected_generation absent; a readable empty config is different (exists true) and has no missing note.</p></div>""")
        + pw_facts([
            ("Profile path", POLICY_PATH),
            ("Profile exists", """No"""),
            ("Generation", """absent (expected_generation: "absent")"""),
            ("Locks", """None reported"""),
            ("Write mode", """Apply creates the file; a concurrent create is refused as 409 config_conflict"""),
            ("Prior version", """No snapshot · nothing to restore"""),
            ("Restore", """Not available · no snapshot"""),
        ])
        + policy_effective(POLICY_UNSET_EFFECTIVE, prior="No snapshot · nothing to restore", restore="Not available · no snapshot", overrides="No profile file; provider defaults apply")
        + policy_box(POLICY_UNSET_FIELDS, intro="No local Codex config file exists. All managed keys are editable and start Not set. Saving a value creates the profile; comments and unknown fields are preserved for an existing file.", note="The profile does not exist yet; saving a value creates it.", controls_note="Editable: Apply with expected_generation absent creates the file. Nothing is written until you apply the preview.")
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-codex-policy-missing", "Codex · Config · permission editing · missing (no local file)",
        """Round-27 Pass 636 design-ahead aligned to W10 freeze: Config tab Codex missing profile (exists=false, generation absent) — note exact The profile does not exist yet; saving a value creates it.; all four managed keys editable; selects Not set; effective absent/provider_default/profile absent; expected_generation absent; save creates file; concurrent create 409 config_conflict; no missing note for readable empty; W9 UI/hooks/captures pending; align.""",
        codex_policy_missing)

    # narrow coverage for new Config permission-editing states (fields/errors/preview table/disabled selects/missing note)
    fix("provider-codex-policy-narrow", "Codex · Config · permission editing · narrow",
        """Narrow 420 px: Config permission edit form — effective facts/table and fields (Model, Reasoning effort, Approval policy select, Sandbox mode select) stack; Preview/Reset controls and snapshot/restore wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-policy-edit.""",
        codex_policy_edit, narrow=True)
    fix("provider-codex-policy-validation-narrow", "Codex · Config · permission editing · validation · narrow",
        """Narrow 420 px: validation refusal — role=alert message and both exact allowed-list sentences wrap; edits kept; callout lists wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-policy-validation.""",
        codex_policy_validation, narrow=True)
    fix("provider-codex-policy-preview-narrow", "Codex · Config · permission editing · preview · narrow",
        """Narrow 420 px: preview/confirm — before/after differences wrap/stack; Apply/Discard reachable; preserved tags wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-policy-preview.""",
        codex_policy_preview, narrow=True)
    fix("provider-codex-policy-applied-narrow", "Codex · Config · permission editing · applied · narrow",
        """Narrow 420 px: applied state — written notice, readback table and previous-version restore stack/wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-policy-applied.""",
        codex_policy_applied, narrow=True)
    fix("provider-codex-policy-restore-narrow", "Codex · Config · permission editing · restore · narrow",
        """Narrow 420 px: previous-version restored — restored notice, readback and confirmation copy wrap; no snapshot row readable; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-policy-restore.""",
        codex_policy_restore, narrow=True)
    fix("provider-codex-policy-locked-narrow", "Codex · Config · permission editing · locked · narrow",
        """Narrow 420 px: admin/MDM locked — lock callout, disabled permission selects, editable model/effort fields and refusal list wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-policy-locked.""",
        codex_policy_locked, narrow=True)
    fix("provider-codex-policy-fallback-narrow", "Codex · Config · permission editing · fallback · narrow",
        """Narrow 420 px: shared fallback read-only — fallback alert, disabled fields and facts wrap; no controls; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-policy-fallback.""",
        codex_policy_fallback, narrow=True)
    fix("provider-codex-policy-structured-narrow", "Codex · Config · permission editing · structured · narrow",
        """Narrow 420 px: structured approval_policy — refusal alert, disabled approval select, editable sandbox/other fields and structured-value rules wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-policy-structured.""",
        codex_policy_structured, narrow=True)
    fix("provider-codex-policy-empty-narrow", "Codex · Config · permission editing · empty · narrow",
        """Narrow 420 px: readable empty profile — Not set fields/selects and facts wrap; editable; no missing note; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-policy-empty.""",
        codex_policy_empty, narrow=True)
    fix("provider-codex-policy-missing-narrow", "Codex · Config · permission editing · missing · narrow",
        """Narrow 420 px: missing profile — missing note (The profile does not exist yet; saving a value creates it.), Not set fields/selects and facts wrap; editable; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-policy-missing.""",
        codex_policy_missing, narrow=True)


    # ---------------------------------------------------------------- Pass 637 Round-28: Codex Config-tab MCP server editing (W10 #3592 frozen shape; W9 DOM/hooks plan; names/transport only; write-only command/args/url)
    MCP_SERVERS = [("filesystem", "stdio"), ("linear", "stdio"), ("notion", "http")]
    MCP_AFTER = [("docs", "http"), ("filesystem", "stdio"), ("notion-web", "http")]

    def mcp_section(inner, *, editable=True, locked_by="", structured=False, count=0):
        attrs = ' data-config-mcp="" data-mcp-editable="' + ('true' if editable else 'false') + '" data-mcp-count="' + str(count) + '"'
        if locked_by:
            attrs += ' data-mcp-locked-by="' + locked_by + '"'
        if structured:
            attrs += ' data-mcp-structured="true"'
        return '<div class="pw-box"' + attrs + '>' + inner + '</div>'

    def mcp_list(servers, *, editable=True, pending_remove="", locked_by="", structured=False, empty_text="", note=""):
        if not servers:
            return mcp_section('<h3 class="pw-h">MCP servers <small class="pw-muted">(names and transports only)</small></h3><div class="pw-box"><p class="pw-muted" data-mcp-empty="true">' + (empty_text or "No MCP servers are configured in Codex config.toml.") + '</p><p class="pw-muted">0 MCP servers · commands, arguments and URLs are write-only and never shown.</p></div>', editable=editable, locked_by=locked_by, structured=structured, count=0)
        items = []
        for name, transport in servers:
            if editable:
                acts = '<span class="pw-mcp-actions"><button type="button" class="pw-link-button" data-mcp-edit="' + name + '">Edit ' + name + '</button> <button type="button" class="pw-link-button" data-mcp-remove="' + name + '">Remove ' + name + '</button></span>'
            else:
                acts = ''
            items.append('<li data-config-mcp-server="' + name + '" data-mcp-transport="' + transport + '"><b>' + name + '</b><small>' + transport + '</small>' + acts + '</li>')
        lst = '<ul class="pw-mcp-list" aria-label="MCP servers" data-config-mcp-list="true">' + ''.join(items) + '</ul>'
        pend = ''
        if pending_remove:
            pend = '<div class="pw-box" data-mcp-pending="true"><b>Pending MCP changes</b> <span class="pill sm wait">Not written</span><ul class="pw-mcp-list" aria-label="Pending MCP changes"><li data-mcp-pending-action="remove" data-mcp-pending-name="' + pending_remove + '">Remove ' + pending_remove + ' <button type="button" class="pw-link-button" data-mcp-discard="' + pending_remove + '">Discard</button></li></ul></div>'
        count = str(len(servers)) + ' MCP server' + ('' if len(servers) == 1 else 's') + ' · commands, arguments and URLs are write-only and never shown.'
        return mcp_section('<h3 class="pw-h">MCP servers <small class="pw-muted">(names and transports only)</small></h3><div class="pw-box">' + lst + '<p class="pw-muted">' + count + '</p>' + pend + '</div>' + ('<p class="pw-muted">' + note + '</p>' if note else ''), editable=editable, locked_by=locked_by, structured=structured, count=len(servers))

    def mcp_add_button(editable=True, add=True):
        add_btn = ('<button type="button" class="pw-link-button" data-mcp-add="true">Add MCP server</button>' if add else '')
        return ('<div class="pw-controls">' + add_btn + '<button type="button" class="primary" data-config-preview>Preview changes</button><button type="button">Reset to Orbyn defaults</button><button type="button" disabled>Open profile file</button></div>')

    def mcp_form(*, mode="add", name_value="", existing="", rename_value="", transport="stdio", note="", error="", name_note=""):
        err = ('<p class="pw-error" role="alert" data-mcp-error="true">' + error + '</p>') if error else ''
        if mode == "edit":
            head = '<p><b>Editing MCP server</b> <span class="pw-muted">' + existing + ' · ' + transport + '</span></p>'
            name_field = '<div class="pw-field"><label>New name (optional)</label><input data-mcp-field="rename_to" aria-label="New name (optional)" value="' + rename_value + '" placeholder="Keep ' + existing + '" spellCheck="false" autoComplete="off"></div>'
            label = 'Edit MCP server ' + existing
        else:
            head = ''
            name_field = '<div class="pw-field"><label>MCP server name</label><input data-mcp-field="name" aria-label="MCP server name" value="' + name_value + '" spellCheck="false" autoComplete="off"' + name_note + '></div>'
            label = 'Add MCP server'
        if transport == "http":
            fields = '<div class="pw-field"><label>URL</label><input data-mcp-field="url" aria-label="URL" value="" spellCheck="false" autoComplete="off" placeholder="' + ('Leave blank to keep the saved URL' if mode == "edit" else 'Write-only; never shown again') + '"><small>1 to 2048 characters starting http:// or https://; required on add; command/args forbidden.</small></div>'
        else:
            fields = ('<div class="pw-field"><label>Command</label><input data-mcp-field="command" aria-label="Command" value="" spellCheck="false" autoComplete="off" placeholder="' + ('Leave blank to keep the saved command' if mode == "edit" else 'Write-only; never shown again') + '"><small>1 to 1024 printable characters; required on add; URL forbidden.</small></div>'
                      + '<div class="pw-field"><label>Arguments (one per line)</label><textarea data-mcp-field="args" aria-label="Arguments (one per line)" spellCheck="false" rows="3" placeholder="' + ('Leave blank to keep the saved arguments' if mode == "edit" else 'Write-only; never shown again') + '"></textarea><small>At most 32 arguments, each at most 512 printable characters; leave blank on edit to preserve.</small></div>')
        return ('<div class="pw-box pw-mcp-form" data-mcp-form="true" data-mcp-mode="' + mode + '" role="group" aria-label="' + label + '">' + head
                + name_field
                + '<div class="pw-field"><label>Transport</label><select data-mcp-field="transport" aria-label="Transport"><option' + (' selected' if transport == "stdio" else '') + '>stdio</option><option' + (' selected' if transport == "http" else '') + '>http</option></select><small>Closed list: stdio or http. Changing transport requires the new transport fields; old-transport fields are removed.</small></div>'
                + fields + '<p class="pw-muted">Write-only fields are never prefilled or shown after saving. Leave them blank to keep the saved command, arguments or URL.</p>' + err
                + '<div class="pw-controls"><button type="button" class="pw-link-button" data-mcp-save="true">Save server</button> <button type="button" class="pw-link-button" data-mcp-cancel="true">Cancel</button></div>'
                + ('<p class="pw-muted">' + note + '</p>' if note else '') + '</div>')

    def mcp_facts(edit="Editable", locks="None reported", prior=POLICY_PREV, restore=POLICY_RESTORE):
        return pw_facts([("Profile path", POLICY_PATH), ("MCP servers", edit), ("MCP readback", "Names and transport only"), ("Connection values", "Write-only · never shown"), ("Locks", locks), ("Prior version", prior), ("Restore", restore)])

    mcp_edit = (
        codex_top(True, "mcp-edit", SHARED_BASE)
        + mcp_facts("3 servers · names and transport only")
        + mcp_list(MCP_SERVERS, editable=True)
        + mcp_form(mode="add", transport="stdio")
        + mcp_add_button(True, add=False)
        + """<h3 class="pw-h">Previous version</h3>""" + snapshot_box("sha256:codex-7f3a")
        + NO_LOCAL_BASE
        + rules_callouts
        + callout("MCP edits are structured and secret-safe", """Add, edit/rename, remove and transport changes go through the same Config ownership preview → apply → CAS → whole-file snapshot flow. Readback, previews, logs and errors carry server names, transport and add/update/remove only; command, args, URL, env, headers and tokens are never shown or echoed. Leaving a connection field blank on edit preserves the stored value; entering a replacement changes it. Environment variables, headers and tokens are preserved untouched and are never editable here.""")
    )
    fix("provider-codex-mcp-edit", "Codex · Config · MCP server editing (list + add/edit)",
        """Round-28 Pass 637 design-ahead aligned to W10 #3592 frozen shape + W9 DOM/hooks plan (Config tab Codex MCP editing; no new route; ProviderConfigView.mcp; mcp_edits/mcp_changes; write-only command/args/url; env/headers preserved untouched; names/transport only). Section [data-config-mcp][data-mcp-editable=true]; list [data-config-mcp-list] rows [data-config-mcp-server][data-mcp-transport] filesystem stdio / linear http / notion http, only name/transport; controls [data-mcp-add][data-mcp-edit][data-mcp-remove]; Add form [data-mcp-form][data-mcp-mode=add] fields MCP server name, Transport (stdio/http), Command, Arguments (one per line), URL — all write-only and blank; [data-mcp-save]/[data-mcp-cancel]; Preview changes/Reset (reset preserves MCP)/Open profile file; previous version; rules. No command/args/url/env/headers/tokens rendered. W9 landed copy/hooks/captures pending; align exact button labels/order/hover and list examples.""",
        mcp_edit)

    mcp_preview = (
        codex_top(True, "mcp-preview", SHARED_BASE)
        + mcp_facts("4 MCP changes · names and transport only")
        + """<h3 class="pw-h">Preview changes</h3><div class="pw-box"><b>~/.codex/config.toml</b><p>4 MCP server changes would change. Nothing is written yet.</p>"""
        + """<table class="pw-table" aria-label="MCP server changes"><thead><tr><th scope="col">Server</th><th scope="col">Transport</th><th scope="col">Action</th><th scope="col">Connection</th></tr></thead><tbody>"""
        + """<tr><td><b>docs</b></td><td>http</td><td><b>Add</b></td><td>Replaced (not shown)</td></tr>"""
        + """<tr><td><b>filesystem</b></td><td>stdio</td><td><b>Update</b></td><td>Replaced (not shown)</td></tr>"""
        + """<tr><td><b>notion → notion-web</b></td><td>http</td><td><b>Update</b></td><td>Preserved</td></tr>"""
        + """<tr><td><b>linear</b></td><td>stdio</td><td><b>Remove</b></td><td>—</td></tr>"""
        + """</tbody></table>"""
        + """<div class="pw-tags"><span class="pill sm good">Comments preserved</span><span class="pill sm good">Unknown fields preserved</span><span class="pill sm good">Other MCP servers preserved</span><span class="pill sm good">env/headers untouched</span></div><div class="pw-controls"><button type="button" class="primary">Apply changes</button><button type="button">Discard preview</button></div></div>"""
        + """<p class="pw-muted">Preview lists names, transport and action only; connection_changed is true for docs (add) and filesystem (update), but no command, args or URL value is echoed; notion rename is Preserved (connection unchanged); removing linear reports no connection. The write carries mcp_edits with expected_generation; 409 config_conflict writes nothing. Scalar managed keys are unchanged in this preview.</p>"""
        + """<h3 class="pw-h">Previous version</h3>""" + snapshot_box("sha256:codex-7f3a")
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-codex-mcp-preview", "Codex · Config · MCP server editing · preview",
        """Round-28 Pass 637 design-ahead aligned to W10 #3592 frozen shape + W9 hook plan: preview table aria-label MCP server changes, columns Server/Transport/Action/Connection; rows: docs http Add Connection Replaced (not shown); filesystem stdio Update connection Replaced (not shown); notion-web (renamed from notion) http Update rename only Connection Preserved; linear stdio Remove Connection —. Only names/transport/actions + Preserved/Replaced (not shown); never command/args/url/env/headers. Tags Comments/Unknown fields/Other MCP servers preserved/env-headers untouched; Apply/Discard; 409 config_conflict; scalar keys unchanged; previous version. W9 landed copy/hooks/captures pending; align exact action labels/order (request order) and unchanged copy.""",
        mcp_preview)

    mcp_applied = (
        codex_top(True, "mcp-applied", SHARED_BASE + callout("Written · 4 changes", """The profile was updated atomically. Comments, unknown fields and other MCP servers were preserved; env/headers and other server fields were untouched.""", "ok"))
        + mcp_facts("3 servers · readback names and transport only", prior="""Snapshot written 23:36 · sha256:9b3f…4e2a · restores over generation sha256:codex-7f3a""", restore="""Person-only · local-only · confirm names 23:36 · enabled""")
        + mcp_list(MCP_AFTER, editable=True)
        + mcp_add_button(True, add=True)
        + """<p class="pw-muted">Readback after the write: docs added http, filesystem updated stdio, notion renamed to notion-web http; linear removed. Connection values are write-only and never shown; env/headers and other fields preserved.</p>"""
        + """<h3 class="pw-h">Previous version</h3>""" + snapshot_box("sha256:codex-7f3a", title="Previous version · snapshot available", sha="9b3f…4e2a", written="23:36")
        + NO_LOCAL_BASE
        + rules_callouts
        + callout("What stayed preserved", """Restore is a whole-file snapshot and includes MCP servers (restore mcp_changes report Add/Remove/Update names and transport, connection_changed false, never values). Reset removes only managed model/effort/approval/sandbox keys and never touches MCP. Preview/apply readback never returns command, args, URL, env, headers or tokens.""")
    )
    fix("provider-codex-mcp-applied", "Codex · Config · MCP server editing · applied",
        """Round-28 Pass 637 design-ahead aligned to W10 #3592 frozen shape: applied state — Written · 4 changes notice + atomic/comment/unknown/other-server preservation; readback list docs http, filesystem stdio, notion-web http (linear removed), names/transport only; previous version snapshot 23:36 sha 9b3f…4e2a restores over generation 7f3a; restore includes MCP (mcp_changes Add/Remove/Update, connection_changed false); reset scalar-only preserves MCP; no connection values. W9 exact notice title/count (mcp_changes vs scalar total) + timestamps/captures pending; align.""",
        mcp_applied)


    mcp_validation = (
        codex_top(True, "mcp-validation", SHARED_BASE)
        + mcp_facts("3 servers · unchanged")
        + mcp_list(MCP_SERVERS, editable=True)
        + mcp_form(mode="add", name_value="notion", transport="stdio", error="MCP server &#96;notion&#96; already exists.", note="Nothing was written; the profile and its generation are unchanged. Fix the edit and preview again.")
        + """<h3 class="pw-h">Previous version</h3>""" + snapshot_box("sha256:codex-7f3a")
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-codex-mcp-validation", "Codex · Config · MCP server editing · validation/bounds",
        """Round-28 Pass 637 aligned to W9 landed validation state: Add form with name notion, transport stdio, inline p[data-mcp-error] role=alert exact MCP server notion already exists., write-only fields blank + note; nothing written; list/facts unchanged; previous version. Landed state has no separate bounds callout (W9 after-28 capture); exact W10 bounds/duplicate/rename/transport/shape/reset copy is audited in brief/evidence and covered by W9 tests + mock API, not rendered in this frame. No command/args/URL values echoed. W9 landed captures matched; no delta.""",
        mcp_validation)

    mcp_remove = (
        codex_top(True, "mcp-remove", SHARED_BASE)
        + mcp_facts("3 servers · removing notion")
        + mcp_list(MCP_SERVERS, editable=True, pending_remove="linear")
        + mcp_add_button(True, add=False)
        + """<div class="callout"><b>Remove one server only</b><p>Removing <b>linear</b> deletes only that server's table. Other MCP servers, their commands, args, URLs, env, headers, top-level keys, comments and unknown fields are preserved untouched. Remove is an mcp_edit action carrying the server name only; a removal cannot set other fields. Preview shows Remove · linear; no connection value is shown or sent.</p></div>"""
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-codex-mcp-remove", "Codex · Config · MCP server editing · remove",
        """Round-28 Pass 637 design-ahead aligned to W10 #3592 + W9 hooks: remove state — MCP list names/transport only; notion Pending remove + Keep; Preview changes; removing deletes only that server's table; other servers/connection fields/env/headers/top-level keys/comments/unknown fields preserved; remove is name-only, removal+fields rejected; preview Remove notion only, no connection values. W9 remove confirm/undo affordance pending; align copy/hooks/captures.""",
        mcp_remove)

    mcp_rename = (
        codex_top(True, "mcp-rename", SHARED_BASE)
        + mcp_facts("3 servers · renaming filesystem to local-files")
        + mcp_list(MCP_SERVERS, editable=True, note="notion is being renamed to notion-web; its transport and connection fields are preserved untouched.")
        + mcp_form(mode="edit", existing="notion", rename_value="notion-web", transport="http", note="Rename changes only the name. URL, env, headers and other table fields stay untouched and are never shown. Leave the URL blank to preserve it; transport unchanged keeps http.")
        + mcp_add_button(True, add=False)
        + """<div class="callout"><b>Rename is previewable and atomic</b><p>Preview lists Update · filesystem to local-files, transport stdio, connection_changed false, Connection Preserved. Rename collision is refused before writing; only an update can rename, and rename_to equal to the current name is treated as no rename.</p></div>"""
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-codex-mcp-rename", "Codex · Config · MCP server editing · rename",
        """Round-28 Pass 637 design-ahead aligned to W10 #3592 + W9 hooks: rename — edit form [data-mcp-form][data-mcp-mode=edit] name local-files transport stdio; connection fields blank/write-only; rename changes name only, preserves command/args/URL/env/headers/other fields; rename collision; only update can rename; rename_to==name no rename; preview Update filesystem to local-files, connection_changed false, Connection Preserved; no connection values. W9 inline rename/edit affordance + copy/hooks/captures pending; align.""",
        mcp_rename)

    mcp_locked = (
        codex_top(True, "mcp-locked", SHARED_BASE + """<div class="pw-ownership-lock">""" + callout("MCP server editing is locked", """Codex admin requirements lock &#96;mcp_servers&#96;. Orbyn cannot change it here. Any MCP add, edit, rename, remove or transport change is refused with 409 config_locked; restoring a snapshot whose MCP servers differ is refused with the same lock (Orbyn cannot restore a different value for it here). Scalar managed keys keep their own lock rules.""", "warn") + """</div>""")
        + mcp_facts("3 servers · locked by admin", locks="Codex admin requirements lock mcp_servers", prior="No snapshot · nothing to restore", restore="Not available · no snapshot")
        + mcp_list(MCP_SERVERS, editable=False, locked_by="Codex admin requirements")
        + """<div class="callout"><b>Refusals and unknown admin state</b><ul class="key-list"><li><span><b>Any MCP edit:</b> 409 config_locked — Codex admin requirements lock &#96;mcp_servers&#96;. Orbyn cannot change it here.</span></li><li><span><b>Restore with different MCP:</b> 409 config_locked — Codex admin requirements lock &#96;mcp_servers&#96;. Orbyn cannot restore a different value for it here.</span></li><li><span><b>Admin unreadable/invalid (unknown):</b> whole file 409 config_locks_unknown — Codex admin requirements exist but could not be read, so Orbyn cannot tell whether they lock these values. Edits are refused until they can be read. Nothing was changed. MCP list remains names/transport read-only; no connection values.</span></li><li><span><b>Shared fallback / forced read-only:</b> 409 config_read_only (provider-codex-mcp-fallback).</span></li><li><span><b>Structured MCP:</b> 409 config_mcp_structured (provider-codex-mcp-structured).</span></li></ul></div>"""
        + callout("Cloud-managed or macOS MDM requirements", OW_MDM)
        + rules_callouts
    )
    fix("provider-codex-mcp-locked", "Codex · Config · MCP server editing · admin/MDM locked",
        """Round-28 Pass 637 design-ahead aligned to W10 #3592 + W9 hooks: admin/MDM locked — section [data-config-mcp][data-mcp-editable=false][data-mcp-locked-by="Codex admin requirements"]; list names/transport only, actions Read-only, no add/edit/remove; exact 409 config_locked Codex admin requirements lock mcp_servers. Orbyn cannot change it here.; restore differing MCP 409 config_locked Orbyn cannot restore a different value for it here.; admin unreadable/unknown 409 config_locks_unknown + Nothing was changed. (names/transport read-only, no connection values); fallback config_read_only; structured config_mcp_structured; scalar keys own locks. W9 unknown scenario may share this frame or separate -unknown; confirm mapping; align copy/hooks/captures.""",
        mcp_locked)

    mcp_fallback = (
        codex_config_head("""<div class="pw-ownership-readonly pw-ownership-fallback" data-config-ownership="fallback">""" + callout("Shared fallback · read-only", OW_FALLBACK, "alert") + """</div>""")
        + mcp_facts("3 servers · read-only", locks="None reported", prior="No snapshot · nothing to restore", restore="Not available · shared fallback read-only")
        + mcp_list(MCP_SERVERS, editable=False)
        + """<p class="pw-muted" data-mcp-readonly-note="true">MCP server editing is read-only here.</p>"""
        + """<div class="callout"><b>Refusal and reason</b><p>409 config_read_only — This connection's own Codex home could not be isolated; this is the shared Codex config, so Orbyn will not edit it here to avoid changing other Codex connections. Nothing was changed.</p></div>"""
        + callout("MCP settings", """MCP names and transport are shown read-only; commands, args, URLs, env, headers and tokens are never shown or echoed. Shared fallback is read-only for scalar keys and MCP alike; no ownership choice, MCP Add/Edit/Remove, Preview or Reset is offered.""")
        + rules_callouts
    )
    fix("provider-codex-mcp-fallback", "Codex · Config · MCP server editing · shared fallback read-only",
        """Round-28 Pass 637 design-ahead aligned to W10 #3592 + W9 hooks: shared fallback read-only — alert Shared fallback read-only + reason; MCP section editable=false; list names/transport only, actions Read-only; no MCP add/edit/remove/preview/reset; 409 config_read_only + Nothing was changed.; no snapshot; no connection values. W9 copy/DOM/hooks/captures pending; align.""",
        mcp_fallback)

    mcp_structured = (
        codex_top(True, "mcp-structured", SHARED_BASE + """<div class="callout" role="note"><b>MCP servers cannot be edited here</b><p>The Codex profile's &#96;mcp_servers&#96; has a shape Orbyn cannot edit. Edit MCP servers in the provider's own configuration.</p><p>MCP entries are preserved untouched; scalar managed keys remain editable. Reset preserves structured MCP; restore is whole-file and subject to admin/fallback rules.</p></div>""")
        + mcp_facts("Structured · non-editable", locks="Codex config.toml sets mcp_servers to a shape Orbyn cannot edit")
        + mcp_list([("broken", "unknown")], editable=False, structured=True)
        + """<div class="callout"><b>Structured MCP rules</b><ul class="key-list"><li><span><b>Refusal:</b> 409 config_mcp_structured — The Codex profile's &#96;mcp_servers&#96; has a shape Orbyn cannot edit. Edit MCP servers in the provider's own configuration.</span></li><li><span><b>Shapes:</b> mcp_servers not a table gives empty list/count 0; a server not a table or both/neither command+URL gives every table key listed, transport unknown where unparseable; mcp.structured true, editable false.</span></li><li><span><b>Other keys:</b> scalar model/effort/approval/sandbox edits remain allowed (own locks); reset removes only those scalar keys and preserves structured MCP.</span></li><li><span><b>No values:</b> names and transport only (unknown where unparseable); no command/args/URL/env/headers/tokens shown.</span></li></ul></div>"""
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-codex-mcp-structured", "Codex · Config · MCP server editing · structured",
        """Round-28 Pass 637 design-ahead aligned to W10 #3592 + W9 hooks: structured existing MCP — [data-config-mcp][data-mcp-editable=false][data-mcp-structured=true]; list names + transport unknown where unparseable (filesystem stdio, legacy-sse unknown), no add/edit/remove controls; exact 409 config_mcp_structured The Codex profile's mcp_servers has a shape Orbyn cannot edit. Edit MCP servers in the provider's own configuration.; shapes; entries preserved; scalar edits still allowed; reset preserves structured MCP; restore whole-file; no connection values. W9 copy/hooks/captures pending; align.""",
        mcp_structured)

    mcp_empty = (
        codex_top(True, "mcp-empty", "")
        + pw_facts([("Profile path", POLICY_PATH), ("Profile exists", """Yes — readable"""), ("MCP servers", """0 · editable"""), ("MCP readback", "Names and transport only"), ("Connection values", "Write-only · never shown"), ("Locks", """None reported"""), ("Prior version", """No snapshot · nothing to restore"""), ("Restore", """Not available · no snapshot""")])
        + mcp_list([], editable=True, empty_text="No MCP servers are configured in Codex config.toml.")
        + mcp_add_button(True, add=True)
        + """<p class="pw-muted">The profile exists and is readable; no MCP servers are configured. Adding the first server creates the mcp_servers table and is editable; choose stdio (command required) or http (URL required). A missing profile is also editable and shows the missing note; a readable empty config has no missing note.</p>"""
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-codex-mcp-empty", "Codex · Config · MCP server editing · empty (no servers)",
        """Round-28 Pass 637 design-ahead aligned to W10 #3592 + W9 hooks: readable Codex config with no MCP servers — [data-config-mcp][data-mcp-editable=true][data-mcp-structured=false]; mcp.servers [], count 0; labels No MCP servers are configured in Codex config.toml.; Add MCP server form editable; adding creates mcp_servers table; other keys/comments/unknown fields preserved; reset never touches MCP; no shared warning, no missing note (exists true); missing profile also editable with exact note The profile does not exist yet; saving a value creates it. — covered by provider-codex-mcp-missing (reserved) or fold into this frame if W9 captures only empty; no connection values. W9 copy/hooks/captures pending; align.""",
        mcp_empty)

    mcp_missing = (
        codex_top(True, "mcp-missing", """<div class="callout" role="note"><b>The profile does not exist yet</b><p>The profile does not exist yet; saving a value creates it.</p><p>MCP servers are editable; servers [] and count 0, expected_generation absent. A readable empty config (exists true) has no missing note.</p></div>""")
        + pw_facts([("Profile path", POLICY_PATH), ("Profile exists", """No"""), ("Generation", """absent (expected_generation: "absent")"""), ("MCP servers", """0 · editable"""), ("MCP readback", "Names and transport only"), ("Connection values", "Write-only · never shown"), ("Locks", """None reported"""), ("Prior version", """No snapshot · nothing to restore"""), ("Restore", """Not available · no snapshot""")])
        + mcp_list([], editable=True, empty_text="No MCP servers are configured because no local Codex config file exists.")
        + mcp_add_button(True, add=True)
        + """<p class="pw-muted">The profile does not exist yet; saving a value creates it. Adding an MCP server with expected_generation absent creates the file and mcp_servers table; a concurrent create is 409 config_conflict and writes nothing. Connection values stay write-only and are never echoed.</p>"""
        + NO_LOCAL_BASE
        + rules_callouts
    )
    fix("provider-codex-mcp-missing", "Codex · Config · MCP server editing · missing (no local file)",
        """Round-28 Pass 637 design-ahead aligned to W10 #3592 + W9 hooks: missing Codex profile (exists false, generation absent, expected_generation absent) — mcp.servers [], count 0, editable true, structured false; exact note The profile does not exist yet; saving a value creates it.; Add form editable; save creates file; concurrent create 409 config_conflict; no shared warning; readable empty has no missing note; names/transport only; write-only fields blank. W9 scenarios include -missing; reserved provider-codex-mcp-missing + -missing-narrow (QA recommended; W9 confirm capture or fold into -empty).""",
        mcp_missing)

    # narrow coverage for Round-28 MCP editing states
    for _key, _title, _note, _body in [
        ("provider-codex-mcp-narrow", "Codex · Config · MCP server editing · narrow", "Narrow 420 px: MCP list (names/transport, action buttons wrap) + Add MCP server form (name, transport, write-only command/args/URL fields, bounds notes, buttons) stack; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-mcp-edit.", mcp_edit),
        ("provider-codex-mcp-preview-narrow", "Codex · Config · MCP server editing · preview · narrow", "Narrow 420 px: MCP server changes table rows (Server/Transport/Action/Connection) wrap/stack; Apply/Discard reachable; preserved tags wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-mcp-preview.", mcp_preview),
        ("provider-codex-mcp-applied-narrow", "Codex · Config · MCP server editing · applied · narrow", "Narrow 420 px: applied MCP readback list, written notice and previous-version restore stack/wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-mcp-applied.", mcp_applied),
        ("provider-codex-mcp-validation-narrow", "Codex · Config · MCP server editing · validation · narrow", "Narrow 420 px: MCP validation error/alert, form and bounds callout wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-mcp-validation.", mcp_validation),
        ("provider-codex-mcp-locked-narrow", "Codex · Config · MCP server editing · locked · narrow", "Narrow 420 px: admin-locked MCP list/alert/refusals wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-mcp-locked.", mcp_locked),
        ("provider-codex-mcp-fallback-narrow", "Codex · Config · MCP server editing · fallback · narrow", "Narrow 420 px: shared fallback MCP list/alert/reason wrap; no controls; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-mcp-fallback.", mcp_fallback),
        ("provider-codex-mcp-structured-narrow", "Codex · Config · MCP server editing · structured · narrow", "Narrow 420 px: structured MCP note, list/rules wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-mcp-structured.", mcp_structured),
        ("provider-codex-mcp-empty-narrow", "Codex · Config · MCP server editing · empty · narrow", "Narrow 420 px: empty MCP list, add form and facts wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-mcp-empty.", mcp_empty),
        ("provider-codex-mcp-remove-narrow", "Codex · Config · MCP server editing · remove · narrow", "Narrow 420 px: Pending remove row/actions and remove note wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-mcp-remove.", mcp_remove),
        ("provider-codex-mcp-rename-narrow", "Codex · Config · MCP server editing · rename · narrow", "Narrow 420 px: rename form (name/transport) and rename note wrap; no sideways scroll; Light/Dark/Dim. Same copy/hooks as provider-codex-mcp-rename.", mcp_rename),
    ]:
        fix(_key, _title, _note, _body, narrow=True)


    # ---------------------------------------------------------------- Pass 638 Round-31: Settings -> Maintenance App updates unavailable (no update channel)
    def maint_updates():
        return (
            '<p class="provider-sub">Applies to this computer</p>'
            + '<div data-update-state="unavailable">'
            + '<h3 class="provider-h">App updates</h3><div class="pw-box">'
            + '<div class="pw-field"><b>App updates</b><small>Updates aren\'t set up for this build.</small></div>'
            + '<div class="pw-field"><b>Version</b><small>0.1.0 · not checked yet</small> <button type="button" disabled>Check for updates</button></div>'
            + '<p class="pw-muted" data-update-note="no-channel" role="note">This build has no update channel.</p>'
            + '</div>'
            + '<h3 class="provider-h">Update track</h3><div class="pw-box" role="radiogroup" aria-label="Update track" data-update-track="unavailable">'
            + '<div class="pw-field pw-muted" role="radio" data-track="stable" aria-checked="true" aria-disabled="true" tabindex="-1" style="opacity:.66"><b>Stable</b> <span class="pill good" style="display:inline-flex;width:auto;flex:none;align-self:flex-start">Current</span><br><small>Tested releases. Recommended.</small></div>'
            + '<div class="pw-field pw-muted" role="radio" data-track="nightly" aria-checked="false" aria-disabled="true" tabindex="-1" style="opacity:.66"><b>Nightly</b> <small>A build every night. Newer, and sometimes broken.</small></div>'
            + '</div>'
            + '<div class="pw-box"><div class="pw-field"><b>Background checks</b> <button type="button" role="switch" aria-checked="true" aria-label="Background checks" disabled>On</button><br><small>Look for updates while the app runs</small><br><small>On; with no update channel no check runs and no update is offered.</small></div>'
            + '</div>'
            + '</div>'
        )
    fix("update-unavailable", "Maintenance · App updates unavailable",
        """Round-32 Pass 639 aligned to W11 in-progress final Maintenance DOM (fix/update-no-channel-ui worktree diff 06:15; final head/tests/captures pending) + W10 expected API (unconfigured:true + blocked_reason This build has no update channel.) + W1 root cause (empty-string pubkey/endpoint -> Some(\"\") -> read_release Url::parse(\"\") error; legacy R31 UI showed error banner + Retry + 0.1.0 · up to date). W11 no-channel detection: app.unconfigured OR blocked_reason/error exact no-channel copy. App updates group section[data-update-state=unavailable]; row App updates / Updates aren't set up for this build.; row Version / 0.1.0 · not checked yet + disabled Check for updates; note p.set-muted[data-update-note=no-channel][role=note] This build has no update channel. (after Version; replaces error+Retry/up-to-date); Update track radiogroup[data-update-track=unavailable] Stable Current (role=radio data-track=stable aria-checked=true aria-disabled=true) + Nightly (data-track=nightly aria-checked=false aria-disabled=true), no Beta/Planned/banners; Background checks row + role=switch On disabled + note On; with no update channel no check runs and no update is offered.; no error banner/Retry/manifest/download/restart/update action; no design callout/What is not offered. Current f8d986f25 packaged app is pre-R32 (unconfigured:false, error copy, 0.1.0 · up to date, error banner + Retry, row not shown) — R32 W10/W11 fix required; record honestly. W11 final head/tests/hooks/captures + W10 final API still pending; amend if delta.""", maint_updates(), nav="maintenance")
    fix("update-unavailable-narrow", "Maintenance · App updates unavailable · narrow",
        """Narrow 420 px: round-32 no-channel Maintenance state (W11 in-progress DOM) stacks; App updates row + Version 0.1.0 · not checked yet + disabled Check + note This build has no update channel.; Update track Stable Current + Nightly both dimmed/disabled; Background checks On disabled + note; no sideways scroll; Light/Dark/Dim. Same copy/hooks as update-unavailable; W11 final head/tests/captures pending.""", maint_updates(), narrow=True, nav="maintenance")

    # ---------------------------------------------------------------- Chosen executable: notice and Locate dialog
    def dialog_frame(key, title, note, provider_title, provider_content, dialog_html):
        body = panel(key, provider_title, provider_content, "providers") + f"""<div class="dialog-backdrop">{dialog_html}</div>"""
        add("Providers", key, title, note, body)

    def locate_dialog(current_path, source_label, pills, path_value, explanation="", result_callout="", failure_callout="", use_default=True, engine_name="Antigravity"):
        pill_html = "".join(pills)
        expl = f"""<p>{explanation}</p>""" if explanation else ""
        use_default_attr = "" if use_default else " disabled"
        return ("""<div class="provider-dialog" role="dialog" aria-label="Locate executable">"""
                """<h3>Locate executable</h3>"""
                + f"""<p>Choose the executable {engine_name} should run. Orbyn validates the path, reports a missing or non-executable file instead of hiding it, and never switches paths silently. A connection inherits its base engine’s override until it saves its own.</p>"""
                + f"""<div class="pw-box"><b>Current executable</b><p>{current_path} · {source_label}</p><div class="pw-tags">{pill_html}</div>{expl}</div>"""
                + failure_callout + result_callout
                + f"""<div class="pw-field"><label>Executable path</label><input class="mono" value="{path_value}" spellCheck="false" aria-label="Executable path"><small>Use an absolute path. A missing or non-executable file is saved and explained; it is never replaced silently.</small></div>"""
                + """<p class="pw-muted"><b>Use default</b> clears the override and falls back to a base override, instance program or the product default. Changing an executable does not change models, effort or credentials.</p>"""
                + f"""<div class="provider-dialog-foot"><button type="button">Close</button><button type="button">Recheck</button><button type="button"{use_default_attr}>Use default</button><button type="button" class="primary">Save executable</button></div></div>""")

    # Saved and usable override: Runtime notice plus the Locate dialog with a chosen, working executable.
    exe_page = (
        head("AG", """External CLI · ~/.local/bin/agy · v2.4.0""", "Ready", "good", """<button>Change executable</button>""" + recheck)
        + tabs("Runtime")
        + callout("Using a chosen executable", """Antigravity runs from <b>~/.local/bin/agy</b> instead of the discovered path. The file was found and runs. A connection inherits its base engine’s override until it saves its own.""", "", """<span class="pill sm good">Executable found</span>""")
        + pw_facts([
            ("Runtime source", """Chosen executable"""),
            ("Executable", """~/.local/bin/agy"""),
            ("Version", """2.4.0"""),
            ("Last probe", """18:16 · 1 min ago"""),
        ])
        + callout("Chosen executable overrides discovery", """Use default clears the override and falls back to a base override, instance program or the product default. A broken override stays saved, is explained here, and is never replaced silently.""", "", link("Change state", "provider-executable-missing"))
    )
    exe_dialog = locate_dialog(
        "~/.local/bin/agy", "External executable · chosen by you",
        ["""<span class="pill sm good">Executable found</span>""", """<span class="pill sm wait">Chosen override</span>"""],
        "/Users/dev/.local/bin/agy", "The file was found and runs.",
        result_callout="""<div class="callout ok" role="note"><b>Executable saved</b><p>Recheck to probe the runtime, models and readiness with the chosen file.</p></div>""",
    )
    dialog_frame("provider-executable", "Locate executable · saved override",
        """Chosen executable, saved and usable: the Runtime page shows the “Using a chosen executable” notice with the Executable found pill and Change executable; the Locate executable dialog reads the current executable as chosen by you, shows Executable found and Chosen override, and confirms “Executable saved · Recheck to probe the runtime, models and readiness with the chosen file”. Use default clears the override; Close, Recheck, Use default and Save executable stay reachable. A connection inherits its base engine’s override until it saves its own.""",
        "Antigravity · Runtime", exe_page, exe_dialog)

    missing_page = (
        head("CX", """External CLI · 0.14.2 · Local service on this Mac""", "Not ready", "bad", """<button>Locate executable</button>""" + recheck)
        + tabs("Runtime")
        + callout("Chosen executable isn’t usable", """<b>~/bin/old-codex</b> is saved for Codex. No executable exists at /Users/dev/bin/old-codex. Orbyn keeps the saved choice, reports the problem in readiness and never falls back to another path silently; choose a different file or use the default.""", "alert", """<button type="button" class="primary">Locate executable</button>""")
        + pw_facts([
            ("Last probe", """18:15 · 1 min ago"""),
            ("Runtime source", """External executable"""),
            ("Executable", """~/bin/old-codex"""),
            ("First failing step", """Installed"""),
            ("Evidence", """Live probe"""),
        ])
        + """<h3 class="pw-h">Readiness</h3>"""
        + steps([("Installed", "fail", "Failed · No executable exists at /Users/dev/bin/old-codex.", "First failing step"), ("Reachable", "unknown", "Not checked."), ("Authenticated", "unknown", "Not checked."), ("Model available", "unknown", "Not checked."), ("Able to start a session", "unknown", "Not checked.")], label="Readiness steps")
    )
    missing_dialog = locate_dialog(
        "~/bin/old-codex", "External executable · chosen by you",
        ["""<span class="pill sm bad">Missing</span>""", """<span class="pill sm wait">Chosen override</span>"""],
        "/Users/dev/bin/old-codex", "No executable exists at /Users/dev/bin/old-codex.",
        result_callout="""<div class="callout warn" role="note"><b>Saved, but not usable yet</b><p>~/bin/old-codex was saved. No executable exists at /Users/dev/bin/old-codex. Readiness and the provider list now name the chosen path; fix it, choose another file, or use the default.</p></div>""", engine_name="Codex",
    )
    dialog_frame("provider-executable-missing", "Locate executable · missing override",
        """Saved but unusable override: the Codex Runtime page shows the “Chosen executable isn’t usable” alert naming ~/bin/old-codex, Not ready with the first failing step Installed, and Locate executable; the dialog shows Missing and Chosen override with “Saved, but not usable yet”. The saved choice is kept and explained; Orbyn never falls back to another path silently. Fix it, choose another file, or Use default.""",
        "Codex · Runtime", missing_page, missing_dialog)

    conflict_page = (
        head("AG", """External CLI · ~/.local/bin/agy · v2.4.0""", "Ready", "good", """<button>Change executable</button>""" + recheck)
        + tabs("Runtime")
        + callout("Using a chosen executable", """Antigravity runs from <b>~/.local/bin/agy</b> instead of the discovered path. The file was found and runs. A connection inherits its base engine’s override until it saves its own.""", "", """<span class="pill sm good">Executable found</span>""")
        + pw_facts([
            ("Runtime source", """Chosen executable"""),
            ("Executable", """~/.local/bin/agy"""),
            ("Version", """2.4.0"""),
            ("Last probe", """18:16 · 1 min ago"""),
        ])
    )
    conflict_dialog = locate_dialog(
        "~/.local/bin/agy", "External executable · chosen by you",
        ["""<span class="pill sm good">Executable found</span>""", """<span class="pill sm wait">Chosen override</span>"""],
        "/Users/dev/.local/bin/agy", "The current choice was reloaded from the service; no executable was changed.",
        failure_callout="""<div class="callout alert" role="alert"><b>Executable wasn’t saved</b><p>Another window changed the chosen executable. The current choice is reloaded; review it and try again.</p></div>""",
    )
    dialog_frame("provider-executable-conflict", "Locate executable · conflict",
        """Executable conflict: saving hits 409 executable_conflict, so the dialog says “Executable wasn’t saved · Another window changed the chosen executable. The current choice is reloaded; review it and try again.” The Current executable box shows the reloaded choice; the path field keeps the attempted path for review. Close, Recheck, Use default and Save executable stay available; nothing is switched silently.""",
        "Antigravity · Runtime", conflict_page, conflict_dialog)

    # ---------------------------------------------------------------- Provider Usage area
    # ---------------------------------------------------------------- Provider Usage area
    usage_tab_link = link("Open full Usage", "usage-overview", "primary") + link("Limits", "usage-limits") + link("Account billing", "usage-billing")
    provider_usage = (
        head("CX", """External CLI · 0.14.2 · Local service on this Mac""", "Ready", "good", """<button>Refresh usage</button>""")
        + tabs("Usage")
        + """<div class="summary-strip"><span>Account <b>Work · w•••@example.com</b></span><span>Reporting window <b>8–14 Dec 2026</b></span><span>Last refresh <b>11:58</b></span><span>Coverage <b>2 of 2 sources</b></span></div>"""
        + """<div class="stat-grid">"""
        + """<div class="stat"><small>Session totals · this account, this device</small><b>1,200</b><span>Measured tokens · 1 request · cache hit 60%</span></div>"""
        + """<div class="stat"><small>Limits · provider window</small><b>62% used</b><span>Weekly limit · resets Mon 09:00 · Reported by provider</span></div>"""
        + """<div class="stat"><small>Account cost</small><b>$0.0020</b><span>Reported charge · replaces the $0.0022 estimate for the same request · USD</span></div>"""
        + """<div class="stat"><small>Billing source</small><b>API key</b><span>Provider-reported · credits and taxes not supplied</span></div>"""
        + """</div>"""
        + table(("Reading", "Value", "Window", "Evidence"), [
            ("""<b>Session totals</b>""", """1,200 tokens · 1 request · 60% cache hit""", """This session""", tag("Measured", "measured")),
            ("""<b>Limits</b>""", """Weekly 62% used · resets Mon 09:00""", """Provider weekly window""", tag("Reported", "reported")),
            ("""<b>Account cost</b>""", """$0.0020 reported · $0.0022 estimated""", """Provider request + rate card""", tag("Reported", "reported") + " " + tag("Estimated", "estimated")),
            ("""<b>Billing source</b>""", """API key · provider-reported charges""", """8–14 Dec 2026""", tag("Measured", "measured")),
        ])
        + callout("Four separate readings", """Session tokens, limits, account cost and billing source keep their own windows and evidence. Never convert context occupancy into spend, add a provider statement to a local estimate, or infer remaining allowance from token totals.""", "", usage_tab_link)
        + callout("Unknown, estimated and unavailable", """A zero charge is not missing pricing. An endpoint that returns no usage shows Unavailable, not zero. Rate provenance and coverage are shown on Cost; provider reconciliation stays on Account billing.""", "", link("Coverage", "usage-coverage"))
    )
    fix("provider-usage", "Codex · Usage",
        """Keep session totals, limits, account cost and billing source separate. Always show the reporting window, last refresh, coverage and whether a value is measured, estimated or unavailable.""", provider_usage)

    # ---------------------------------------------------------------- Truthful limited unknown adapter
    unknown = (
        head("AC", """Custom ACP · acme-agent 1.4.2 · external · untested""", "Limited", "wait", """<button>Locate executable</button>""" + recheck)
        + tabs("Runtime", ("Runtime", "Connections", "Usage"))
        + """<div class="summary-strip"><span>Tested version <b>none</b></span><span>Declaration <b>ACP handshake + declared capabilities</b></span><span>Last probe <b>11:58</b></span></div>"""
        + steps([
            ("Installed", "pass", """Passed · Executable at ~/bin/acme-agent (chosen by you), v1.4.2."""),
            ("Reachable", "pass", """Passed · ACP handshake succeeded."""),
            ("Authenticated", "unknown", """Unknown · This adapter reports no authentication state."""),
            ("Model available", "unknown", """Default only · No model list is returned; acme-default is used unverified. Refresh models is not offered."""),
            ("Able to start a session", "unknown", """Declared, not verified on this version. Orbyn has not observed a successful session."""),
        ])
        + """<h3 class="provider-h">Declared capabilities</h3>"""
        + caps([
            ("Follow-up", pill("Declared", "good")),
            ("Steer", pill("Unknown", "muted")),
            ("Stop", pill("Declared", "good")),
            ("Resume", pill("Unavailable", "muted")),
            ("Skills", pill("Unavailable", "muted")),
            ("Readback", pill("None", "muted")),
            ("Billing mode", pill("Unknown", "muted")),
            ("Usage", pill("Unavailable", "muted")),
        ])
        + callout("What Orbyn hides for this adapter", """No provider-native reasoning controls are declared, so effort, variant and service tier stay hidden. There is no model list, so Refresh models is not shown. There is no native login, so Sign in is not shown. Locate executable and Recheck remain because the adapter is external.""", "", link("Readiness states", "provider-readiness-states"))
        + callout("No cost or usage claims", """Billing mode is unknown, so Orbyn shows no cost estimates and no rate card. Token counts are Unavailable, not zero. A provider with no such route says so rather than rendering a blank row.""", "warn", link("Usage readings", "usage-overview") + link("Limits", "usage-limits-providers"))
        + """<h3 class="provider-h">Adapter</h3>"""
        + facts([
            ("Adapter", """acme-agent 1.4.2"""),
            ("Protocol", """ACP"""),
            ("Provider", """Custom / untested"""),
            ("Executable", """~/bin/acme-agent · chosen by you"""),
            ("Execution host", """Local service · this Mac"""),
            ("Last probe", """11:58 · 2 min ago"""),
        ])
        + callout("No paid traffic during discovery", """Declared capabilities are not verified ones. Role fit is shown only for capabilities Orbyn has observed on this version; the unsupported roles and controls stay visible so the limitation is truthful.""", "", """<button>Remove adapter</button>""" + link("Add another provider", "providers-index"))
    )
    fix("provider-unknown", "Custom adapter · Limited support",
        """A truthful limited UI for an unknown or generic adapter. Claim only declared capabilities, label unknowns, hide controls it does not declare and never promise role readiness without evidence.""", unknown)
    # ---------------------------------------------------------------- Readiness states and copy
    state_cards = [
        ("""Ready""", "", "Ready", """All five steps passed. Last probe 11:58. Role capabilities are listed separately; a role is offered only what Orbyn confirmed for this runtime, version and host.""", """First failing step: none.""", """<button>Recheck</button>"""),
        ("""Stale or offline""", "warn", "Offline · last known", """Showing the result from 11:58. Values may have changed. Keep the last known state and timestamp; do not replace them with zeros or a generic warning.""", """First failing step: unknown while offline.""", """<button>Recheck</button>"""),
        ("""Expired session""", "alert", "Sign in", """Session expired at 10:42. Sign in again, then Recheck. Later steps stay Not checked. A reinstall is not offered for an authentication failure.""", """First failing step: Authenticated.""", """<button>Sign in</button>""" + """<button>Recheck</button>"""),
        ("""No models""", "warn", "No models", """Signed in, but the provider returned no model list. If it declares a working default, show the default as unverified rather than an empty list. A missing model list is different from a provider with no usable model.""", """First failing step: Model available.""", """<button>Refresh models</button>""" + """<button>Recheck</button>"""),
        ("""Incompatible executable""", "alert", "Incompatible", """Codex 0.9.0 is older than the supported 0.14+. The chosen override is explained and alternatives are offered; Orbyn never silently switches paths. Locate executable is offered for external providers only.""", """First failing step: Installed.""", """<button>Locate executable</button>""" + """<button>Recheck</button>"""),
        ("""Checking · one probe""", "", "Checking", """One probe is in flight. The last result and timestamp stay visible; no zeros are inferred. Settings, Crew setup and the chat picker share the probe, and late responses for a previous account are discarded.""", """First failing step: pending.""", """<button disabled>Recheck</button>"""),
        ("""Chat works, role limited""", "warn", "Role limited", """A working chat model can still be unsuitable for a role. Capabilities are labelled individually: follow-up, steer, stop, resume and skills. A role is offered only the verified capabilities.""", """First failing step: none; one role capability is unavailable.""", link("Role capabilities", "provider-antigravity")),
    ]
    state_body = ""
    for title, tone, status, body, step, actions in state_cards:
        tone_cls = {"warn": "wait", "alert": "bad"}.get(tone, "good")
        state_body += callout(title, f"""{body}<br><b style="font-weight:600">{step}</b>""", tone, actions)
    state_body += callout("Recovery actions are offered at the failing step", """Locate executable only for external providers. Bundled DeepSeek Harness never suggests external CLI sign-in (<code>dsh login</code>) or a path picker: sign-in and account recovery route to “Open connection settings”, and runtime damage routes to “Repair Orbyn”. Sign in, Refresh models and Recheck appear where they fix the failure. Background discovery never sends paid model traffic.""", "", link("DeepSeek repair", "provider-deepseek-repair") + link("Antigravity failure", "provider-antigravity") + link("Limited adapter", "provider-unknown"))
    fix("provider-readiness-states", "Provider readiness states",
        """Show the first failing step, keep later steps Not checked, and offer only the action that fixes the failure. Stale and offline views keep the last known result and timestamp. One in-flight probe is shared across views; never send paid model traffic during discovery.""", state_body)

    # ---------------------------------------------------------------- One readiness record across surfaces
    chat_picker = (
        """<div class="line"><div><b>Antigravity</b><small>Installed · not usable · session expired 10:42 · last probe 11:58</small></div><span class="pill wait">Sign in</span>""" + link("Sign in", "provider-antigravity", "primary") + link("Details", "provider-antigravity") + """</div>"""
        + """<div class="line"><div><b>Codex</b><small>Ready · gpt-6-astra · effort Medium (advertised)</small></div><span class="pill good">Ready</span>""" + link("Use", "provider-codex") + """</div>"""
    )
    shared = (
        """<p class="provider-sub">Settings, Crew setup and the chat picker read one readiness record for the same executable, profile, account and host. The failure, timestamp, role capability and next action stay identical; no view shows an older or friendlier result.</p>"""
        + """<div class="task-detail"><div class="task-meta"><h3>Settings → Providers</h3>""" + pill("Antigravity", "muted") + """</div>"""
        + """<div class="summary-strip"><span><b>Installed · not usable</b></span><span>First failing step <b>Authenticated</b></span><span>Last probe <b>11:58</b></span></div>"""
        + """<p>Executable ~/.local/bin/agy found and reachable. Session expired at 10:42. Models are not checked until sign-in.</p>"""
        + """<div class="controls">""" + link("Sign in", "provider-antigravity", "primary") + """<button>Locate executable</button><button>Recheck</button></div></div>"""
        + """<div class="task-detail"><div class="task-meta">""" + face("reviewer") + """<h3>Reviewer · Crew setup</h3>""" + pill("Role unavailable", "wait") + """</div>"""
        + """<p><b>Reviewer needs a connection.</b> Antigravity is installed, but its session expired at 10:42. Chief of Staff and other roles can continue without Reviewer; the unsent draft is kept.</p>"""
        + """<div class="controls">""" + link("Sign in", "provider-antigravity", "primary") + link("Use another provider", "provider-codex") + """</div></div>"""
        + """<div class="task-detail"><div class="task-meta"><h3>New chat · model picker</h3>""" + pill("Shared record", "muted") + """</div>"""
        + """<p class="provider-sub">Antigravity is listed but unavailable. Orbyn never reroutes to another provider silently; the picker keeps the failure and the action.</p>"""
        + """<div class="line"><div><b>Antigravity</b><small>Installed · not usable · session expired 10:42 · last probe 11:58</small></div><span class="pill wait">Sign in</span>""" + link("Sign in", "provider-antigravity", "primary") + link("Details", "provider-antigravity") + """</div>"""
        + """<div class="line"><div><b>Codex</b><small>Ready · gpt-6-astra · effort Medium (advertised)</small></div><span class="pill good">Ready</span>""" + link("Use", "provider-codex") + """</div></div>"""
        + callout("One record, one probe", """The record carries runtime source, version, execution host, last probe, first failing step and role capabilities. One in-flight probe is shared across views; late responses for a previous account are discarded after an account change. Installed alone never reads Ready.""", "", link("Readiness states", "provider-readiness-states") + link("DeepSeek repair", "provider-deepseek-repair") + link("Crew setup", "crew-setup") + link("Picker readiness", "picker-readiness") + link("Crew setup readiness", "crew-setup-readiness"))
    )
    fix("provider-readiness-shared", "One readiness record",
        """Settings, Crew setup and the chat picker read the same readiness record per executable, profile, account and host. Every surface shows the same failure, timestamp, capability and next action; one in-flight probe is shared.""", shared)

    # ---------------------------------------------------------------- Narrow provider page
    narrow = (
        head("AG", """External CLI · ~/.local/bin/agy · v2.4.0""", "Installed · not usable", "wait", link("Sign in", "provider-antigravity-behavior", "primary") + """<button>Locate executable</button>""")
        + tabs("Runtime")
        + """<div class="summary-strip"><span>Last probe <b>11:58</b></span><span>Failing at <b>Authenticated</b></span></div>"""
        + steps([
            ("Installed", "pass", """Passed · agy v2.4.0 at ~/.local/bin/agy (yours)."""),
            ("Reachable", "pass", """Passed · ACP handshake via agy acp."""),
            ("Authenticated", "fail", """Failed · Session expired at 10:42. Sign in again.""", "First failing step"),
            ("Model available", "unknown", """Not checked until sign-in."""),
            ("Able to start a session", "unknown", """Not checked."""),
        ])
        + """<h3 class="provider-h">Role capabilities</h3>"""
        + caps([
            ("Follow-up", pill("Declared · unverified", "wait")),
            ("Steer", pill("Unknown", "muted")),
            ("Stop", pill("Declared", "good")),
            ("Resume", pill("Unavailable", "muted")),
            ("Skills", pill("Unavailable", "muted")),
            ("Role fit", pill("Crew unavailable", "wait")),
        ])
        + callout("Installed does not mean usable", """The executable is found and reachable. Orbyn cannot authenticate, list models or start a session yet. Sign in, then Recheck; later steps stay Not checked until the earlier step passes.""", "warn")
        + facts([
            ("Executable", """~/.local/bin/agy · yours"""),
            ("Version", """2.4.0"""),
            ("Execution host", """Local service · this Mac"""),
            ("Last probe", """11:58"""),
        ])
        + controls(("Sign in", "provider-antigravity-behavior", "primary"), ("Locate executable", "provider-antigravity"))
        + callout("Shared record", """Crew setup and the chat picker show this same failure, timestamp and Sign in action.""", "", link("See the shared record", "provider-readiness-shared"))
    )
    fix("provider-narrow", "Antigravity · Narrow",
        """Narrow layout keeps the first failing step, the required action and role capabilities reachable. Tabs scroll in one row; readiness steps and facts stack; nothing clips or scrolls sideways.""", narrow, narrow=True)
