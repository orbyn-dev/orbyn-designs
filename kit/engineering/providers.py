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


def provider_frames(add, panel, link, glyph, face, line, box, controls, code_lines, field, icon):
    def fix(key, title, note, content, narrow=False):
        add("Providers", key, title, note, panel(key, title, content, "providers"), narrow=narrow)

    recheck = """<button>Recheck</button>"""
    refresh_models = """<button>Refresh models</button>"""

    # ---------------------------------------------------------------- Providers index
    index_rows = [
        ("""<b>Codex</b><small>External CLI</small>""", """0.14.2 · found""", pill("Ready", "good"), """Work · account login""", """<b>gpt-6-astra</b><small>Effort Medium (advertised)</small>"""),
        ("""<b>Claude Code</b><small>External CLI</small>""", """2.1.318 · found""", pill("Ready", "good"), """Personal · Claude login""", """<b>Sonnet 4.6</b><small>Effort High</small>"""),
        ("""<b>Pi</b><small>External CLI</small>""", """0.9.4 · found""", pill("Ready", "good"), """Work · compatible endpoint""", """<b>example/atlas-coder-2</b><small>Thinking Off</small>"""),
        ("""<b>DeepSeek Harness</b><small>Bundled runtime</small>""", """0.3.0-rc.2 · signed""", pill("Ready", "good"), """Work · native account""", """<b>deepseek-chat</b><small>Effort High</small>"""),
        ("""<b>Antigravity</b><small>External CLI</small>""", """2.4.0 · installed""", pill("Installed · not usable", "wait"), """Sign in required""", """<b>—</b><small>First failing step: Authenticated</small>"""),
        ("""<b>OpenCode</b><small>External server</small>""", """1.2.0 · reachable""", pill("Ready", "good"), """Work · compatible endpoint<small>and Personal · native login</small>""", """<b>atlas-coder-2</b><small>Variant balanced · Work</small>"""),
        ("""<b>Custom adapter</b><small>acme-agent 1.4.2</small>""", """External · untested""", pill("Limited", "wait"), """Declared only""", """<b>acme-default</b><small>Default only · unverified</small>"""),
    ]
    index = (
        """<p class="provider-sub">Choose a provider to configure its runtime, connections, models, behavior and usage. One readiness record per executable, profile, account and host is shared by Settings, Crew setup and the chat picker.</p>"""
        + table(("Provider", "Runtime", "Readiness", "Account", "Default model"), index_rows)
        + callout("Readiness is shared", """Settings, Crew setup and the chat picker show the same steps, first failing step and last probe. Locate executable appears only for external providers; DeepSeek Harness is bundled and offers Repair Orbyn instead.""", "", link("See the shared record", "provider-readiness-shared"))
        + callout("Installed is not usable", """Antigravity’s app and executable exist on this Mac, but Orbyn cannot authenticate, list models or start a session. Its row shows the first failing step and the Sign in action.""", "warn", link("Open Antigravity", "provider-antigravity", "primary") + link("Readiness states", "provider-readiness-states"))
        + controls(("Recheck all", "provider-readiness-states", "primary"), ("Add custom adapter", "provider-unknown"))
    )
    fix("providers-index", "Providers",
        """The entry point for the six priority harnesses and a truthful limited adapter. Readiness, account and default model are visible before opening a provider. Installed is not usable; read the same record everywhere.""", index)

    # ---------------------------------------------------------------- DeepSeek Harness · Runtime and readiness
    deepseek_actions = refresh_models + recheck
    deepseek = (
        head("DSH", """Bundled runtime · Orbyn-owned ACP profile · Local service on this Mac""", "Ready", "good", deepseek_actions)
        + tabs("Runtime")
        + """<div class="summary-strip"><span>Last probe <b>11:58</b> · 2 min ago</span><span>Runtime source <b>Orbyn package (signed)</b></span><span>Used by <b>Crew setup</b> and the <b>chat picker</b></span></div>"""
        + """<h3 class="provider-h">Readiness</h3>"""
        + steps([
            ("Installed", "pass", """Passed · Bundled runtime 0.3.0-rc.2 is present and its integrity check passed."""),
            ("Reachable", "pass", """Passed · ACP handshake on --profile acp with Atlas as the project folder."""),
            ("Authenticated", "pass", """Passed · Native DeepSeek account, masked alias w•••@example.com."""),
            ("Model available", "pass", """Passed · deepseek-chat (default) and deepseek-reasoner are offered by this runtime."""),
            ("Able to start a session", "pass", """Passed · A session started at 11:57 and accepted a follow-up. No paid traffic was sent during discovery."""),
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
            ("Version", """0.3.0-rc.2 (dsh-v0.3.0-rc.2)"""),
            ("Execution host", """Local service · this Mac"""),
            ("Profile", """Orbyn-owned ACP profile, preserved across upgrades"""),
            ("Runtime source", """Orbyn package · signed and verified"""),
            ("Last probe", """11:58 · 2 min ago"""),
            ("Auth", """Native DeepSeek account · w•••@example.com"""),
        ])
        + callout("No Locate executable for DeepSeek Harness", """The runtime resolves only from the signed Orbyn package. An external dsh on PATH, a saved path override or another app installation is ignored and never invoked. Existing external installations and user data stay untouched.""", "", link("See repair state", "provider-deepseek-repair") + glyph("refresh", "Recheck DeepSeek readiness", "provider-deepseek"))
    )
    fix("provider-deepseek", "DeepSeek Harness",
        """Bundled runtime. Distinguish installed, reachable, authenticated, model available and able to start a session. Show role capabilities and the first failing step. Never search PATH, call an external installer or fall back to a global CLI.""", deepseek)

    # ---------------------------------------------------------------- DeepSeek Harness · Repair Orbyn
    repair_actions = """<button>Copy diagnostics</button>""" + link("Repair Orbyn", "provider-deepseek", "primary")
    repair = (
        head("DSH", """Bundled runtime · Orbyn-owned ACP profile · Local service on this Mac""", "Not ready", "bad", repair_actions)
        + tabs("Runtime")
        + """<div class="summary-strip"><span>Last good probe <b>11:42</b></span><span>Last attempt <b>11:58</b></span><span>Failing at <b>Installed</b></span></div>"""
        + steps([
            ("Installed", "fail", """Failed · one bundled runtime file is missing and one differs from the signed manifest.""", "First failing step"),
            ("Reachable", "unknown", """Not checked · ACP cannot start until the runtime is repaired."""),
            ("Authenticated", "unknown", """Not checked · The saved account is kept and verified after repair."""),
            ("Model available", "unknown", """Not checked."""),
            ("Able to start a session", "unknown", """Not checked."""),
        ])
        + callout("DeepSeek Harness can’t start a session", """The bundled runtime needs repair. Your drafts, sessions and Orbyn profile are kept. Codex, Claude Code, Pi and OpenCode stay available for Chat, Chief of Staff and Crew.""", "alert", link("Repair Orbyn", "provider-deepseek", "primary") + """<button>Copy diagnostics</button>""", "alert")
        + """<h3 class="provider-h">What Repair Orbyn does</h3>"""
        + """<ul class="key-list"><li>Restores the signed Orbyn runtime and validates its manifest before activation.</li><li>Keeps the Orbyn-owned ACP profile, saved sessions and unsent drafts.</li><li>Never runs an external installer, searches PATH, or falls back to a global DeepSeek CLI.</li><li>Leaves external installations and user data untouched.</li><li>Runs one shared probe so every view sees the same result.</li></ul>"""
        + callout("Repair only. No Locate executable.", """DeepSeek Harness is bundled, so path picking is not offered. A missing or altered runtime is an Orbyn repair, not an engine installation. Other providers stay available while it is repaired.""", "", link("Ready state", "provider-deepseek") + link("Readiness states", "provider-readiness-states"))
    )
    fix("provider-deepseek-repair", "DeepSeek Harness · Repair",
        """When the bundled runtime is missing or altered, show the first failing step and Repair Orbyn. Keep other providers and chats available. Never run an external installer, PATH lookup or fallback runtime.""", repair)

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
    claude = (
        head("CC", """External CLI · 2.1.318 · Local service on this Mac""", "Ready", "good", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Active login <b>Personal · Claude login (native)</b></span><span>Backend <b>Anthropic API via Claude Code</b></span><span>Alias <b>Sonnet 4.6</b> → resolved <b>sonnet-4.6</b></span></div>"""
        + facts([
            ("Effective source", """Claude Code settings · managed policy → project → user"""),
            ("Environment overrides", """None detected for model or effort"""),
            ("Model alias", """Sonnet 4.6"""),
            ("Resolved model", """sonnet-4.6 (reported by the CLI)"""),
            ("Last read", """11:58 · 2 min ago"""),
            ("Role fit", """Chat · Chief · Builder · Reviewer · QA · Researcher"""),
        ])
        + """<h3 class="provider-h">Native effort</h3>"""
        + table(("Control", "Requested", "Sent", "Confirmed", "Applies"), [
            ("""<b>Effort</b><small>Offered for Sonnet 4.6: Default, Low, Medium, High, Max</small>""", """High""", """effort=high""", pill("High", "good"), """Next turn"""),
        ])
        + callout("Effort belongs to the current model", """Switching to another Claude model recomputes the offered effort values before anything is sent. A saved value the new model does not offer stays visible and asks for a replacement; it is never silently clamped. A running attempt is not changed silently.""", "", link("Behavior contract", "provider-behavior"))
        + """<h3 class="provider-h">Prompt modifiers</h3>"""
        + table(("Modifier", "Kind", "Requested", "Sent", "Confirmed"), [
            ("""<b>ultracode</b>""", """Prompt text<small>Not a native setting</small>""", """On""", """Included in prompt text""", """Not reportable"""),
            ("""<b>ultrathink</b>""", """Prompt text<small>Not a native setting</small>""", """Off""", """Not sent""", """Not reportable"""),
        ])
        + callout("Keep prompt modifiers separate from native settings", """ultracode and ultrathink are prompt text and never appear as a confirmed effort or variant. An earlier mapping translated ultracode into an effort argument and treated ultrathink as prompt text; that mapping is removed so the two cannot be confused.""", "warn")
        + """<h3 class="provider-h">Connections and backend</h3>"""
        + table(("Connection", "State", "Backend", "Credential and note"), [
            ("""<b>Personal · Claude login</b><small>Native login</small>""", pill("Active", "good"), """Anthropic API via Claude Code""", """Session held by Claude Code; Orbyn stores no credential for native login."""),
            ("""<b>Work · API key</b><small>Direct API</small>""", pill("Stored", "muted"), """Direct Anthropic API""", """Key alias work-key in the Orbyn secret store; bound to api.example.com."""),
            ("""<b>Cloud profile</b><small>Supported cloud backend</small>""", pill("Configured", "muted"), """Supported cloud backend""", """Orbyn reads the profile alias only; the provider holds the credential."""),
        ])
        + callout("Precedence is checked on every read", """The active login, backend, alias and resolved model come from Claude Code. A direct API key or cloud backend is shown with its own alias and never copied from another account.""", "", link("Add another account", "provider-opencode") + link("Shared readiness record", "provider-readiness-shared"))
    )
    fix("provider-claude", "Claude Code · Behavior",
        """Identify the active login, direct API or supported cloud backend, alias, resolved model and precedence. Show effort applicable to that model and keep prompt modifiers separate from native settings.""", claude)

    # ---------------------------------------------------------------- Pi · provider + model pair, Off and Minimal
    pi = (
        head("PI", """External CLI · 0.9.4 · Compatible endpoint""", "Ready", "good", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Pair <b>example / atlas-coder-2</b></span><span>Auth reference <b>Work · API key via secret store</b></span><span>Thinking map <b>read from the model</b></span></div>"""
        + facts([
            ("Provider", """example"""),
            ("Endpoint", """https://api.example.com/v1"""),
            ("Model", """atlas-coder-2"""),
            ("Pair", """Provider and model are selected together; changing one re-reads the other."""),
            ("Auth reference", """Work · API key via secret store (not in public settings)"""),
            ("Last refresh", """11:52 · 2 min ago"""),
        ])
        + """<h3 class="provider-h">Thinking for this model</h3>"""
        + table(("Control", "Requested", "Sent", "Confirmed", "Applies"), [
            ("""<b>Thinking</b><small>Offered: Default, Off, Minimal, Low, Medium, High</small>""", """Off""", """thinking=off""", pill("Off", "good"), """Next turn"""),
        ])
        + callout("Off is not Default, and Minimal is not Low", """Default omits the value or sends the advertised default sentinel. Off sends the explicit disabled value. Minimal is preserved as its own value and never merged into Low. A provider that does not offer a value cannot receive it.""", "", link("Other providers", "provider-behavior-variant"))
        + """<h3 class="provider-h">Saved choice not offered by this model</h3>"""
        + callout("Saved choice Max isn’t offered for atlas-coder-2 on this provider", """Max stays preserved and visible. Orbyn will not downgrade it to High. Choose a replacement before sending, or move to a model that offers Max. The choice is kept until you change it.""", "warn", link("Choose replacement", "provider-pi", "primary") + link("See thinking map", "provider-pi"))
        + table(("Model on example", "Thinking values", "Exclusions"), [
            ("""<b>atlas-coder-2</b><small>Current</small>""", """Default · Off · Minimal · Low · Medium · High""", """Max excluded"""),
            ("""<b>atlas-mini</b>""", """Default · Off · Low · High""", """Minimal and Medium excluded"""),
            ("""<b>atlas-reasoner</b>""", """Default · Minimal · Low · Medium · High""", """Max excluded"""),
        ])
        + callout("A pair change re-reads the map", """Changing the provider or model re-reads the offered thinking values before anything is sent. A saved choice that the new pair does not offer is preserved visibly until replaced; stale model responses are discarded.""", "", """<button>Recheck thinking map</button>""" + link("Connection binding", "provider-connection-binding"))
    )
    fix("provider-pi", "Pi · Behavior",
        """Provider and model are one pair. Show thinking values per model, preserve Off and Minimal, respect per-model exclusions and keep an unavailable saved choice visible until it is replaced.""", pi)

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
        + """<div class="summary-strip"><span>Account <b>Work · native</b></span><span>Model <b>deepseek-chat</b></span><span>Readback <b>model controls reported by ACP</b></span></div>"""
        + table(("Control", "Requested", "Sent", "Confirmed", "Applies"), [
            ("""<b>Reasoning effort</b><small>Offered: Default, Off, Low, Medium, High, Max</small>""", """High""", """reasoning_effort=high""", pill("High", "good"), """Next turn"""),
            ("""<b>Reasoning budget</b><small>Range 1,024 – 16,384 for this model</small>""", """8,192 tokens""", """budget=8192""", pill("Unconfirmed", "wait"), """Next turn"""),
            ("""<b>MCP servers</b><small>Only offered when the provider supports tool controls</small>""", """Project servers (2)""", """Not sent yet""", pill("Not checked", "muted"), """After restart"""),
        ])
        + callout("Unconfirmed is a visible state, not a failure", """The provider did not report the applied reasoning budget, so the value stays visible and reads Unconfirmed. Orbyn re-reads model controls after a model change and discards stale responses; it does not claim a value the provider did not confirm.""", "warn")
        + callout("Model switch invalidates effort", """The saved effort Max was set on deepseek-reasoner. deepseek-chat offers Default, Off, Low, Medium and High, not Max. Max is preserved and visible; Orbyn requests a replacement before sending instead of silently sending High.""", "warn", link("Choose a replacement", "provider-pi", "primary") + link("Behavior variants", "provider-behavior-variant"))
        + callout("Default and Off are different", """Default omits the value or sends the advertised default sentinel. Off sends the explicit disabled value. The selector keeps them as separate options, and explicit Off is never collapsed into Default.""", "", link("Pi Off and Minimal", "provider-pi"))
        + callout("Only provider-native controls appear", """Effort is a provider-native enumeration. A thinking toggle, numeric budget, variant or service tier appears only where the model declares it. Permissions, MCP and tool controls appear only when the provider supports them. No unsupported control is shown as available.""", "", link("Config ownership", "provider-config"))
        + controls(("Re-read controls", "provider-behavior", "primary"), ("Review model options", "provider-codex"))
    )
    fix("provider-behavior", "DeepSeek Harness · Behavior",
        """Show requested, sent and confirmed values separately. Explicit Off is different from Default. Applying now, next turn or after restart is stated per control. A model switch invalidates effort instead of silently substituting max for high.""", behavior)
    # ---------------------------------------------------------------- OpenCode · Behavior: named variant and service tier
    variant = (
        head("OC", """Work · compatible endpoint · api.example.com""", "Ready", "good", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Account <b>Work · compatible endpoint</b></span><span>Model <b>atlas-coder-2</b></span><span>Readback <b>variant reported; custom unconfirmed</b></span></div>"""
        + table(("Control", "Requested", "Sent", "Confirmed", "Applies"), [
            ("""<b>Variant</b><small>Named, plus user-defined IDs. Preserved through storage and execution.</small>""", """team-review<small>Custom ID</small>""", """variant=team-review""", pill("Unconfirmed", "wait"), """Next turn"""),
            ("""<b>Service tier</b><small>A separate field, not part of the variant</small>""", """priority""", """service_tier=priority""", pill("priority", "good"), """Next turn"""),
        ])
        + field("Custom variant ID", "team-review")
        + """<p class="provider-sub">Custom variant IDs are stored and sent as entered. An endpoint may ignore an unknown variant; Orbyn re-reads the offered options before sending and labels a value Unconfirmed when the endpoint does not report the applied one.</p>"""
        + controls(("Save variant", "provider-behavior-variant", "primary"), ("Remove custom variant", "provider-behavior-variant"))
        + callout("Controls and prices belong to the account", """On Personal (p•••@example.com) the same model atlas-coder-2 offers variants balanced and fast, with context 128k and different prices. Switching accounts does not copy a variant or tier. Work keeps variant balanced, fast or deep plus custom IDs.""", "warn", link("Compare accounts", "provider-opencode"))
        + callout("Variant is not effort", """Where the model also exposes a reasoning effort, that control stays separate from the variant and the service tier. Each field has its own requested, sent, confirmed and applies value.""", "", link("Pi thinking map", "provider-pi") + link("Config ownership", "provider-config"))
    )
    fix("provider-behavior-variant", "OpenCode · Behavior",
        """Variant and service tier are separate fields. Preserve user-defined variant IDs, show custom variants as unconfirmed when the endpoint does not report them, and keep controls per account and model.""", variant)

    # ---------------------------------------------------------------- Antigravity · Behavior after sign-in
    anti_behavior = (
        head("AG", """External CLI · ~/.local/bin/agy · v2.4.0""", "Ready", "good", recheck)
        + tabs("Behavior")
        + """<div class="summary-strip"><span>Account <b>Personal · Antigravity sign-in</b></span><span>Model <b>antigravity-pro</b></span><span>Readback <b>effort not reported by ACP</b></span></div>"""
        + table(("Control", "Requested", "Sent", "Confirmed", "Applies"), [
            ("""<b>Effort</b><small>Offered for antigravity-pro: Default, Low, Medium, High</small>""", """High""", """effort=high""", pill("Unconfirmed", "wait"), """Next turn"""),
        ])
        + callout("A CLI command is not an ACP option", """The CLI’s effort command does not establish that the ACP option applies. ACP did not return the applied effort, so Orbyn shows Unconfirmed and re-reads after the next turn. It never presents the CLI value as confirmed.""", "warn")
        + callout("Effort is scoped to the current model", """Switching to antigravity-fast, which offers Default, Low and Medium, recomputes the offered values. High is not offered there, so it stays preserved and asks for a replacement before sending. Effort refreshes after every model switch.""", "warn", link("Sign-in state", "provider-antigravity", "primary") + link("Limits and quota", "usage-limits-providers"))
        + callout("What this adapter does not declare", """Antigravity exposes no provider-native MCP or tool controls through this ACP option. Orbyn shows what it can verify and does not copy controls from another engine. Quota appears in Limits only where the provider reports it.""", "", link("Role capabilities", "provider-antigravity"))
    )
    fix("provider-antigravity-behavior", "Antigravity · Behavior",
        """After sign-in, effort is scoped to the current model and refreshed after switching. ACP does not report the applied effort, so show Unconfirmed; never treat the CLI effort command as proof of the ACP option.""", anti_behavior)

    # ---------------------------------------------------------------- Config ownership
    config_preview = code_lines([
        """// Keep this comment: team review settings""",
        """{""",
        """  "model": "example/atlas-coder-2",""",
        """-  "variant": "balanced",""",
        """+  "variant": "team-review",""",
        """  "provider": { "example": { "options": { "baseURL": "https://api.example.com/v1" } } },""",
        """  "x-unknown-field": { "keep": true }""",
        """}""",
    ])
    config = (
        head("OC", """Work · compatible endpoint · api.example.com""", "Ready", "good", """<button>Reset to Orbyn defaults</button>""")
        + tabs("Config")
        + callout("Ownership is an explicit choice", """Orbyn-only defaults is the safe default: Orbyn applies model, effort and variant in its own session and never edits provider files. Editing a supported profile is deliberate and always previewed before writing.""", "", "")
        + """<div class="history-boundary"><label><input type="radio" name="ownership" checked><span><b>Edit supported profile</b><small>~/.config/opencode/opencode.json · supported · preview, validate, write atomically.</small></span></label><label><input type="radio" name="ownership"><span><b>Orbyn-only defaults</b><small>Provider files stay untouched; Orbyn applies the saved values itself.</small></span></label></div>"""
        + """<h3 class="provider-h">Effective configuration</h3>"""
        + facts([
            ("Effective source", """Orbyn defaults + profile work"""),
            ("Profile path", """~/.config/opencode/opencode.json"""),
            ("Locks", """model and variant managed by the Work account default"""),
            ("Overrides", """None in user settings"""),
            ("Compatibility", """Supported profile · preview and validate available"""),
            ("Prior version", """v3 · saved 11:52 · recoverable"""),
        ])
        + """<h3 class="provider-h">Preview changes</h3>"""
        + """<div class="box"><b>~/.config/opencode/opencode.json</b><p>Comments and unknown fields are preserved. Orbyn validates before writing. A failed validation or write leaves the file unchanged and keeps the prior version available.</p>""" + config_preview + """</div>"""
        + controls(("Preview changes", "provider-config", "primary"), ("Reset to Orbyn defaults", "provider-config"), ("Open profile file", "provider-config-conflict"))
        + callout("Write rules for a supported profile", """Re-read before writing. Detect conflicts and show both versions. Preserve comments and unknown fields. Validate. Write atomically. Recover the prior version on failure. No silent global edits. When editing is unsupported, offer Open native configuration instead and leave the file to the provider.""", "", link("See a conflict", "provider-config-conflict") + link("Readiness", "provider-readiness-shared"))
    )
    fix("provider-config", "OpenCode · Config ownership",
        """Orbyn-only defaults are the safe default. Deliberately edit a supported profile only with preview, effective source, locks and overrides; preserve comments and unknown fields, validate, write atomically and recover the prior version.""", config)

    # ---------------------------------------------------------------- Config conflict and recovery
    conflict = (
        head("OC", """Work · compatible endpoint · api.example.com""", "Needs review", "wait", """<button>Discard preview</button>""")
        + tabs("Config")
        + callout("opencode.json changed on disk at 11:57", """Orbyn re-read the file before saving. Nothing was written. Your preview is kept beside the disk version so you can compare them; comments and unknown fields stay untouched.""", "alert")
        + """<div class="task-detail"><div class="task-meta"><h3>Conflict: variant differs</h3>""" + pill("Not written", "wait") + """</div><div class="task-grid">"""
        + """<div><b>On disk · 11:57</b><small>Changed by another window</small>""" + code_lines([
            """{""",
            """  "model": "example/atlas-coder-2",""",
            """  "variant": "fast",""",
            """  "x-unknown-field": { "keep": true }""",
            """}""",
        ]) + """</div>"""
        + """<div><b>Your preview · 11:58</b><small>Not written to disk</small>""" + code_lines([
            """{""",
            """  "model": "example/atlas-coder-2",""",
            """  "variant": "team-review",""",
            """  "x-unknown-field": { "keep": true }""",
            """}""",
        ]) + """</div></div></div>"""
        + facts([
            ("Last read", """11:54"""),
            ("Disk changed", """11:57"""),
            ("Comments", """Preserved"""),
            ("Unknown fields", """Preserved (x-unknown-field)"""),
            ("Prior Orbyn version", """v3 · 11:52 · restore available"""),
            ("Writes", """None yet"""),
        ])
        + controls(("Re-read and compare", "provider-config-conflict", "primary"), ("Keep my version", "provider-config"), ("Restore previous version", "provider-config"), ("Discard preview", "provider-config"))
        + callout("Recover the prior version", """If a write fails or validation rejects the file, the profile stays as it was and the last Orbyn-written version v3 can be restored. Restoring is a separate confirmed action; it never runs automatically.""", "", link("Back to config ownership", "provider-config"))
    )
    fix("provider-config-conflict", "OpenCode · Profile conflict",
        """Re-read before writing. Keep the user’s edits and the file on disk, show both, and offer restore of the prior version. Comments and unknown fields stay untouched; no write happens on a conflict.""", conflict)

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
    state_body += callout("Recovery actions are offered at the failing step", """Locate executable only for external providers. DeepSeek Harness offers Repair Orbyn and no path picker. Sign in, Refresh models and Recheck appear where they fix the failure. Background discovery never sends paid model traffic.""", "", link("DeepSeek repair", "provider-deepseek-repair") + link("Antigravity failure", "provider-antigravity") + link("Limited adapter", "provider-unknown"))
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
