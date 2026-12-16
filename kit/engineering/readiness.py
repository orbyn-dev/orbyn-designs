"""Provider readiness in the chat model picker and Crew setup (Pass 619 addition)."""

ROLE_ROWS = (
    ("chief", "Chief of Staff", "Coordinates work", "Claude SDK · Sonnet 4.6", "Medium", False),
    ("builder", "Builder", "Implements changes", "DeepSeek Harness · deepseek-chat", "High", True),
    ("reviewer", "Reviewer", "Reviews the diff", "Claude SDK · Sonnet 4.6", "Medium", False),
    ("qa", "QA", "Verifies the change", "Codex · gpt-6-astra", "Medium", False),
    ("researcher", "Researcher", "Finds supporting evidence", "OpenCode · atlas-coder-2", "High", False),
)


def readiness_frames(add, link, glyph, face, line, box, controls, chat, chat_nav, icon):
    def gap(title, sentence, *, hint="", error="", busy=False, engine="", step="", crew=False):
        cls = "eh-gap crew-setup-readiness" if crew else "eh-gap model-readiness"
        extra = f" data-engine=\"{engine}\"" if engine else ""
        hint_html = (" " + hint) if hint else ""
        err_html = f"""<small class="gap-error">{error}</small>""" if error else ""
        attrs = """ aria-busy="true" disabled""" if busy else ""
        return (f"""<div class="{cls}" role="status" data-step="{step}"{extra}><span class="eh-gap-text"><b>{title}</b>"""
                f"""<small>{sentence}{hint_html}</small>{err_html}</span><span class="eh-gap-end">"""
                f"""<button type="button" class="gap-recheck"{attrs}>Recheck</button></span></div>""")

    def model_row(name, desc, selected=False, tag=""):
        tag_html = f"""<span class="model-option-tag">{tag}</span>""" if tag else ""
        check = """<span class="model-check" aria-hidden="true">✓</span>""" if selected else ""
        return (f"""<div class="model-row" role="option" aria-selected="{str(selected).lower()}"><span class="model-row-text">"""
                f"""<span class="model-option-top"><b>{name}</b>{tag_html}</span><small>{desc}</small></span>{check}</div>""")

    def group(name, readiness_html="", rows=""):
        return (f"""<div class="model-group" role="group" aria-label="{name}"><div class="model-heading" aria-hidden="true">{name}</div>"""
                + readiness_html + rows + "</div>")

    def picker(groups, chips=("All", "Claude Code", "Codex", "Pi"), selected="All"):
        chips_html = "".join(
            f"""<button type="button" class="model-chip{" on" if c == selected else ""}" aria-pressed="{str(c == selected).lower()}">{c}</button>"""
            for c in chips)
        return ("""<div class="model-picker" role="dialog" aria-label="Choose a model">"""
                """<div class="model-search">""" + icon("search") + """<input type="search" aria-label="Search models" placeholder="Search models"></div>"""
                """<div class="model-chips" role="group" aria-label="Provider">""" + chips_html + """</div>"""
                """<div class="model-list"><div class="model-rows" role="listbox" aria-label="Models">""" + groups + """</div></div></div>""")

    def picker_frame(key, title, note, groups, *, chips, narrow=False):
        base = chat("narrow-chat") if narrow else chat("chat-live")
        add("Chat", key, title, note, base + picker(groups, chips=chips), narrow=narrow)

    # ---------------------------------------------------------------- Chat model picker: readiness rows
    claude_ready = gap("Ready · session unverified", "Orbyn has not confirmed a session start for this profile yet.", engine="claude", step="session_startable")
    codex_models = gap("Not ready · models available", "The engine reported no models.", hint="Recheck asks the engine for its model list again.", engine="codex", step="model_available")
    pi_signed_out = gap("Not ready · signed in", "The engine is signed out.", hint="Sign in with the engine's own app or Settings > Providers.", engine="pi", step="authenticated")
    claude_models = model_row("Sonnet 4.6", "Balanced for everyday coding.", selected=True) + model_row("Opus 4.6", "Deepest reasoning. Slower, and uses more tokens.")
    picker_groups = (
        group("Claude Code", claude_ready, claude_models)
        + group("Codex", codex_models)
        + group("Pi", pi_signed_out)
    )
    picker_frame("picker-readiness", "Model picker · Provider readiness",
        """Chat model picker with shared readiness: each engine group names the first failing stage, its sentence, the fix hint and Recheck. A native session start that is Unknown reads “Ready · session unverified” with its sentence and Recheck; a fully ready engine keeps the normal model list. Readiness rows appear only where no existing picker gap already covers the engine (missing program, signed-out ACP, host state); they never replace the model rows of a ready engine. Light, Dark and Dim; narrow in picker-readiness-narrow.""",
        picker_groups, chips=("All", "Claude Code", "Codex", "Pi"))

    # Recheck in flight and failed recheck: keep the last record instead of dropping the row
    claude_busy = gap("Ready · session unverified", "Orbyn has not confirmed a session start for this profile yet.", busy=True, engine="claude", step="session_startable")
    codex_error = gap("Not ready · models available", "The engine reported no models.", hint="Recheck asks the engine for its model list again.", error="Couldn’t recheck. Showing the last record from 11:58.", engine="codex", step="model_available")
    recheck_groups = (
        group("Claude Code", claude_busy, claude_models)
        + group("Codex", codex_error)
    )
    picker_frame("picker-readiness-recheck", "Model picker · Recheck and recheck error",
        """Recheck states in the picker. One probe in flight per engine keeps the row and shows the busy, disabled Recheck; a failed Recheck keeps the last known row and adds “Couldn’t recheck. Showing the last record from 11:58.” with Recheck available again. On success the row updates or disappears and the models become the normal list; late answers for an older generation are discarded. The cache and in-flight probe are shared with Crew setup and Settings. App follow-up: ModelReadiness currently returns null on an error, which would silently drop the warning; keep the last record and show the error line.""",
        recheck_groups, chips=("All", "Claude Code", "Codex"))

    narrow_groups = (
        group("Claude Code", claude_ready, claude_models)
        + group("Codex", codex_models)
    )
    picker_frame("picker-readiness-narrow", "Model picker · readiness narrow",
        """Narrow picker (300 px inside the narrow app): chips scroll sideways, titles and hints wrap, Recheck stays reachable and nothing scrolls sideways. The selected model matches the composer. Same readiness rows and copy as the desktop picker.""",
        narrow_groups, chips=("All", "Claude Code", "Codex"), narrow=True)

    # ---------------------------------------------------------------- Crew setup: Team setup readiness rows
    def team_table():
        rows = ""
        for role, name, duty, model, effort, isolated in ROLE_ROWS:
            if isolated:
                iso = f"""<span class="switch on" role="switch" aria-checked="true" aria-label="Isolated worktree for {name}"></span>"""
            else:
                iso = """<span class="cell-muted">Read-only</span>"""
            enabled = f"""<span class="switch on" role="switch" aria-checked="true" aria-label="Enable {name}"></span>"""
            rows += (f"""<tr><td><div class="role-cell">{face(role, "", 24, halo=True)}<b>{name}</b></div></td>"""
                     f"""<td>{duty}</td><td><span class="cell-select"><span>{model}</span></span></td>"""
                     f"""<td><span class="cell-select"><span>{effort}</span></span></td><td>{iso}</td><td>{enabled}</td></tr>""")
        return ("""<div class="team-table-wrap"><table class="team-role-table"><thead><tr>"""
                """<th scope="col">Role</th><th scope="col">Responsibility</th><th scope="col">Model</th>"""
                """<th scope="col">Effort</th><th scope="col">Isolated</th><th scope="col">Enabled</th></tr></thead><tbody>"""
                + rows + """</tbody></table></div>""")

    def team_body(readiness_html):
        return (chat_nav(True, destination="crew-team", selected="crew-team")
                + """<div class="workarea"><div class="team-bar"><span class="sub">Crew</span><span class="sep">/</span><span class="sub">Atlas</span><span class="sep">/</span><strong>Team setup</strong><span class="grow"></span><button type="button">Cancel</button></div>"""
                + """<div class="team-setup-scroll"><div class="team-setup">"""
                + """<div class="team-banner">""" + face("chief", "", 28, halo=True)
                + """<div class="banner-copy"><b>Chief of Staff proposal</b><small>Detected Claude SDK, Codex, DeepSeek Harness and OpenCode on this device. Review the suggested roles for Atlas.</small></div>"""
                + """<div class="banner-actions"><button type="button">Re-scan</button><button type="button" class="primary">Save team setup</button></div></div>"""
                + """<div class="team-card"><div class="team-card-head"><h3>Team roles</h3><span class="grow"></span><button type="button">+ Add role</button></div>"""
                + """<div class="team-goal"><b>Goal</b><span>Ship shared notification controls with keyboard access. Checks: tests, keyboard, docs.</span></div>"""
                + f"""<div class="crew-setup-readiness-list" aria-label="Provider readiness">{readiness_html}</div>"""
                + team_table()
                + """</div>"""
                + """<div class="team-card"><div class="team-card-head"><h3>Setup rules</h3></div><div class="team-rules"><div><b>Work mode</b>Local · isolated worktree for Builder</div><div><b>Checks</b>Tests · Keyboard · Docs</div><div><b>New chats</b>Start with Chief of Staff (Team)</div></div></div>"""
                + """</div></div></div>""")

    claude_setup = gap("Claude SDK · not ready (models available)", "The engine reported no models.", hint="Recheck asks the engine for its model list again.", engine="claude", step="model_available", crew=True)
    deepseek_setup = gap("DeepSeek Harness · not ready (runtime installed)", "The bundled runtime is missing or altered.", hint="Repair Orbyn from Settings > About and updates.", engine="deepseek", step="runtime_installed", crew=True)
    codex_setup = gap("Codex · session start unverified", "Orbyn has not confirmed a session start for this profile yet.", engine="codex", step="session_startable", crew=True)
    add("Crew", "crew-setup-readiness", "Team setup · Provider readiness",
        """Crew setup (Team setup) readiness rows from the same shared record: one row per unique enabled role provider that needs attention, above the role table. Claude SDK (models available), DeepSeek Harness (runtime installed → Repair Orbyn) and Codex (session start unverified) name the first failing stage, sentence, fix hint and Recheck. Reviewer shares Claude SDK’s single row; OpenCode is fully ready and adds no row. Copy matches the picker and provider-readiness-*. Light, Dark and Dim; narrow in crew-setup-readiness-narrow.""",
        team_body(claude_setup + deepseek_setup + codex_setup))

    claude_setup_busy = gap("Claude SDK · not ready (models available)", "The engine reported no models.", hint="Recheck asks the engine for its model list again.", busy=True, engine="claude", step="model_available", crew=True)
    deepseek_setup_error = gap("DeepSeek Harness · not ready (runtime installed)", "The bundled runtime is missing or altered.", hint="Repair Orbyn from Settings > About and updates.", error="Couldn’t recheck. Showing the last record from 11:58.", engine="deepseek", step="runtime_installed", crew=True)
    add("Crew", "crew-setup-readiness-recheck", "Team setup · Recheck and recheck error",
        """Crew setup recheck states: one provider’s Recheck is busy (row kept, one probe in flight); a failed Recheck keeps the last record with the error line and Recheck available again; another row stays unchanged. Success removes the row; a fully ready provider adds no row. Cache and in-flight probe are shared with the picker and Settings. App follow-up: keep the last record and error line instead of returning null on error.""",
        team_body(claude_setup_busy + deepseek_setup_error + codex_setup))

    def role_card(role, name, provider, model, effort, isolated):
        iso = (f"""<label>Isolated<span class="switch on" role="switch" aria-checked="true" aria-label="Isolated worktree for {name}"></span></label>"""
               if isolated else """<label>Isolated<span class="value">Read-only</span></label>""")
        return (f"""<div class="team-role-card"><header>{face(role, "", 24, halo=True)}<b>{name}</b><small>{provider}</small></header>"""
                f"""<label>Model<span class="value">{model}</span></label>"""
                f"""<label>Effort<span class="value">{effort}</span></label>"""
                + iso
                + f"""<label>Enabled<span class="switch on" role="switch" aria-checked="true" aria-label="Enable {name}"></span></label></div>""")

    narrow_body = (chat_nav(True, destination="crew-team", selected="crew-team")
                   + """<div class="workarea"><div class="bar"><span class="sub wide">Crew　 /　 Atlas</span><strong>Team setup</strong><span class="grow"></span><button type="button">Cancel</button></div>"""
                   + """<div class="scroll"><div class="measure form">"""
                   + """<div class="team-narrow-banner">""" + face("chief", "", 24, halo=True) + """<div><b>Chief of Staff proposal</b><small>Detected Claude SDK and Codex. Review the suggested roles for Atlas.</small></div></div>"""
                   + """<h3 class="provider-h">Team roles</h3>"""
                   + """<div class="crew-setup-readiness-list" aria-label="Provider readiness">""" + claude_setup + codex_setup + """</div>"""
                   + role_card("chief", "Chief of Staff", "Claude SDK", "Claude SDK · Sonnet 4.6", "Medium", False)
                   + role_card("builder", "Builder", "Claude SDK", "Claude SDK · Sonnet 4.6", "Medium", True)
                   + role_card("reviewer", "Reviewer", "Codex", "Codex · gpt-6-astra", "Medium", False)
                   + """<p class="provider-sub">Readiness rows stack above the role cards; titles and hints wrap, Recheck stays reachable, and one vertical scroll owner keeps the page and role edits in place. Light, Dark and Dim.</p>"""
                   + """</div></div></div>""")
    add("Crew", "crew-setup-readiness-narrow", "Team setup · readiness narrow",
        """Narrow Team setup: readiness rows stack above the role cards; titles and hints wrap, Recheck stays reachable, and one vertical scroll owner keeps the page and role edits in place. Role cards reuse the narrow Crew setup pattern. Light, Dark and Dim.""",
        narrow_body, narrow=True)
