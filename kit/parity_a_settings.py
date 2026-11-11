"""Part A Settings frames: per-provider states (provider-*), ACP preview protocol (acp-*), install and Update all (install-*, updateall-*)."""
from parity_a_lib import ic, chip, btn, banner, back_ph, list_ph, srow, grp, prow, tile

OK = chip('ok', 'Ready')
UPD = chip('info', 'Update available')
OUT = chip('', 'Signed out')
NOTF = chip('', 'Not found')
CANT = chip('', 'Can’t start')
LIM = chip('', 'Limited support')
NV = chip('', 'Not verified')
UNM = chip('', 'Unmanaged')
PLN = '<span class="st planned">Planned</span>'
PREV = '<span class="st beta">Preview protocol</span>'

HONEST = ('Orbyn lists an engine when it finds its program on this computer. A label says what Orbyn has seen work on a real install and what it has not; '
          '“Not verified” is never a promise that a feature works.')


def lst(*rows):
    return '<div class="tbl">%s</div>' % ''.join(rows)


def pad(*parts):
    return '<div class="pad" style="gap:0px">%s</div>' % ''.join(parts)


def scrim(inner):
    return '<div class="scrim">%s</div>' % inner


def wrap(body, over=''):
    return '<div class="pa-wrap">%s%s</div>' % (body, over)


OPEN = btn('Open', 'ghost sm')


def provider_list():
    return (list_ph('Providers') + pad(
        banner('info', 'i-info', HONEST),
        grp('In use'),
        '<div style="display:flex;justify-content:flex-end;padding:2px 0 0">%s</div>' % btn('Update all', 'ghost sm'),
        lst(prow('C', 'Claude Code · Personal', '2.1.318 · 2.1.319 is available', OK + UPD, OPEN),
            prow('X', 'Codex', '0.166.0 · 0.167.0 is available', OK + UPD, OPEN),
            prow('O', 'OpenCode', '2.2.5 · over ACP', OK, OPEN),
            prow('G', 'Gemini CLI', '0.31 · over ACP', OUT, OPEN)),
        grp('Found on this computer'),
        lst(prow('Cu', 'Cursor', 'Starts over ACP. Not verified on a real install.', NV, OPEN),
            prow('fx', 'fx', 'Starts over ACP. Its Auto mode writes without asking.', UNM + NV, OPEN))))


def provider_list_more():
    return (list_ph('Providers') + pad(
        grp('Found on this computer'),
        lst(prow('K', 'Kimi Code', 'Starts over ACP when found. Tried so far with a test agent.', NV, OPEN)),
        grp('Found, can’t start'),
        lst(prow('A', 'Antigravity', 'Antigravity.app is installed, but it has no ACP server Orbyn can start.', CANT, OPEN)),
        grp('Not built yet'),
        lst(prow('Pi', 'Pi', 'Pi speaks its own protocol, not ACP. Orbyn has no driver for it yet.', PLN, ''),
            prow('Mu', 'Muse Code', 'Muse speaks its own protocol, not ACP. Orbyn has no driver for it yet.', PLN, '')),
        '<div class="pa-cap" style="padding-top:8px">Scrolled to the end of the list.</div>'))


def frames(T):
    out = []

    def st(sid, title, para, right, **kw):
        out.append(T.settings(sid, title, para, right, **kw))

    # ------------------------------------------------------------------ per-provider states
    st('provider-list', 'Settings · Providers: every engine and its state',
       'One list for the engines Orbyn runs. Each row carries a state in words; “Not verified”, “Limited support” and “Unmanaged” say what Orbyn has not seen or cannot control, so no row promises a feature it has not shown. Engines that are not found do not appear, except where a different program with the same name was found and refused.',
       provider_list())
    legend = ''.join('<div class="pa-leg" style="padding:7px 0;border-top:1px solid var(--line)"><span>%s</span><span class="t2">%s</span></div>' % (c, t) for c, t in [
        (OK, 'Orbyn started it and a turn ran.'),
        (UPD, 'A newer version exists and an installer Orbyn recognises owns this one.'),
        (OUT, 'The engine says it is not signed in. Orbyn shows the engine’s own sign-in command; it never handles the login.'),
        (NOTF, 'No program was found. The card keeps the vendor’s own install instructions.'),
        (CANT, 'The program or app exists but Orbyn cannot start it as an agent.'),
        (LIM, 'Runs, but an older version leaves out some of what Orbyn offers.'),
        (NV, 'Orbyn can start it, but launch, models or approvals have not been seen on a real install.'),
        (UNM, 'The engine can act without asking, so Orbyn cannot ask before it acts. The label says which mode.'),
        (PLN, 'Not built. Shown so the gap is visible.')])
    st('provider-list-more', 'Settings · Providers: the end of the list',
       'The rest of the list, scrolled: engines found but not tried, an app Orbyn cannot start as an agent, and engines that are not built. Not-built rows have no action: there is nothing to open.',
       provider_list_more())
    st('provider-states', 'Settings · Providers: what each label means',
       'The eight states and what Orbyn promises with each. The same chips appear in the list, in a provider’s detail and in the engine picker, with the same words. Amber is never used here; nothing on this page needs you in a hurry.',
       list_ph('Provider states') + pad(legend))
    st('provider-cursor', 'Settings · Providers: Cursor',
       'Cursor runs as the cursor-agent program over ACP. Each instance has its own sign-in; Orbyn shows the engine’s state and its sign-in command and never holds a password or key. An API key override per instance is Planned. Change account and Sign out stop that instance’s threads, so they say so first.',
       back_ph('Providers', 'Cursor · Personal') + pad(
           banner('', 'i-info', 'Orbyn has not seen cursor-agent launch, list models or ask for approvals on a real install. Treat it as not verified.'),
           srow('Version', 'cursor-agent 2026.11', NV),
           srow('Sign-in', 'This instance is signed in as sam@example.com', btn('Change account…', 'ghost sm') + btn('Sign out…', 'ghost sm')),
           srow('API key override', 'Use a key for this instance instead of the signed-in account. Orbyn would not store it.', PLN),
           srow('Starts as', 'cursor-agent acp', '<span class="tin mono" style="width:150px">cursor-agent acp</span>'),
           grp('Models'), '<div class="card" style="gap:4px"><span class="t3" style="font-size:12.5px">Models are listed once Orbyn has seen a session start. None have yet.</span></div>',
           '<div class="pa-cap" style="padding-top:10px">Change account and Sign out stop this instance’s running threads. The sub-agent threads it starts are read-only.</div>'))
    st('provider-cursor-signout', 'Settings · Providers: Cursor, sign out',
       'Signing an instance out stops its threads, so the confirmation names how many are running and what happens to them. The engine does the sign-out; Orbyn waits for it to finish.',
       back_ph('Providers', 'Cursor · Personal') + pad(srow('Sign-in', 'This instance is signed in as sam@example.com', btn('Sign out…', 'ghost sm'))),
       over=scrim('<div class="dlg" style="width:380px"><h4>Sign out of Cursor · Personal?</h4><p>2 threads are running on this instance. They stop now and can be resumed after you sign in again.</p><div class="acts"><span class="ghost">Cancel</span><span class="btn">Stop 2 threads and sign out</span></div></div>'))
    st('provider-grok', 'Settings · Providers: Grok, a different program found',
       'A program called grok exists but it is not xAI’s Grok CLI, and it has no agent mode. Orbyn refuses it, does not list Grok as an engine and says so, with where to get the real one. Nothing is started.',
       back_ph('Providers', 'Grok') + pad(
           banner('', 'i-info', 'Found a program named <span class="mono">grok</span> at /usr/local/bin/grok, but it is not xAI’s Grok CLI. Orbyn does not use it.'),
           srow('Grok Build', 'xAI’s own agent. Not found on this computer.', NOTF),
           srow('Install', 'Orbyn does not install it. Follow xAI’s own instructions, then check again.', btn('Open xAI’s instructions', 'ghost sm') + btn('Check again', 'ghost sm')),
           '<div class="pa-cap" style="padding-top:10px">Sign-in and keys stay with the engine. Orbyn does not handle them.</div>'))
    st('provider-antigravity', 'Settings · Providers: Antigravity',
       'The Antigravity app is installed but contains no ACP server for Orbyn to start, so it is not an engine here. The row says that plainly and offers nothing that would not work.',
       back_ph('Providers', 'Antigravity') + pad(
           banner('', 'i-info', 'Antigravity.app 2.29 is installed, but it has no ACP server Orbyn can start.'),
           srow('Status', 'Not an engine in Orbyn yet', CANT),
           srow('Updates', 'Antigravity updates with its own app.', ''),
           '<div class="pa-cap" style="padding-top:10px">Models, sessions and Windows are not verified.</div>'))
    st('provider-pi', 'Settings · Providers: Pi',
       'Pi speaks its own protocol, not ACP, so it needs a driver of its own that is not built. The row is drawn so the gap is visible and says what the driver would need; there is nothing to start, sign in to or install from here.',
       back_ph('Providers', 'Pi') + pad(
           banner('', 'i-info', 'Pi speaks its own protocol, not ACP. Orbyn has no driver for it yet.'),
           srow('Status', 'Not built', PLN),
           srow('Would need', 'Pi 0.80.5 or later, and its own protocol. Orbyn would pass your MCP apps to it.', ''),
           srow('Modes', 'Supervised, Auto-accept edits, Full access', PLN)))
    st('provider-muse', 'Settings · Providers: Muse Code',
       'Muse Code runs as muse serve with its own protocol, not ACP, and has no driver yet. Its two permission modes are listed so the gap is clear; login and keys stay with Muse.',
       back_ph('Providers', 'Muse Code') + pad(
           banner('', 'i-info', 'Muse Code speaks its own protocol, not ACP. Orbyn has no driver for it yet.'),
           srow('Status', 'Not built', PLN),
           srow('Modes', 'Supervised and Full access', PLN),
           '<div class="pa-cap" style="padding-top:10px">Muse’s login and keys stay with Muse. Orbyn will not handle them.</div>'))
    st('provider-fx', 'Settings · Providers: fx',
       'fx runs over ACP as fx acp. Its Auto mode writes without asking, so Orbyn labels it Unmanaged and says which mode. Its starting mode, Supervised ask mode, effort option and default model have not been seen on a real install.',
       back_ph('Providers', 'fx') + pad(
           banner('', 'i-info', 'fx’s Auto mode writes without asking, so Orbyn cannot ask before it acts. Use Supervised if you want to be asked.'),
           srow('Status', 'Starts over ACP', UNM + NV),
           srow('Modes', 'Supervised and Auto', ''),
           srow('Not verified', 'Starting mode, Supervised ask mode, effort option and the default model.', ''),
           srow('Starts as', 'fx acp', '<span class="tin mono" style="width:90px">fx acp</span>')))
    st('provider-extras', 'Settings · Providers: the other engines',
       'Kimi Code, DeepSeek, Command Code, Cline, Kilo Code and Hermes Agent start over ACP when found, and so far were tried only with a test agent. Cline’s effort flag and ZCode’s private protocol are not built. Each row says exactly that.',
       list_ph('More engines') + pad(
           banner('info', 'i-info', 'These start over ACP when Orbyn finds their program. Each was tried so far with a test agent, so launch, models and approvals are not verified.'),
           lst(prow('K', 'Kimi Code', 'kimi', NV, OPEN), prow('D', 'DeepSeek', 'dsh', NV, OPEN), prow('Cm', 'Command Code', 'command-code', NV, OPEN),
               prow('Cl', 'Cline', 'cline · its effort flag is not built', NV + PLN, OPEN), prow('Ki', 'Kilo Code', 'kilo', NV, OPEN),
               prow('H', 'Hermes Agent', 'hermes', NV, OPEN), prow('Z', 'ZCode', 'Uses a private protocol. Not built.', PLN))))
    st('provider-opencode', 'Settings · Providers: OpenCode, an older version',
       'OpenCode 1.x runs with Limited support: the label says Orbyn needs a newer version for everything it offers, and where. Version 2 is detected and used when present. Auto mode on OpenCode is Supervised, so the mode picker shows only Supervised, Auto-accept edits and Full access.',
       back_ph('Providers', 'OpenCode · over ACP') + pad(
           banner('', 'i-info', 'OpenCode 1.13 runs with limited support. Update to 1.14.19 or later for everything Orbyn offers.'),
           srow('Version', '1.13.2', LIM + btn('Update…', 'ghost sm')),
           srow('Modes', 'Supervised, Auto-accept edits, Full access. Auto equals Supervised on OpenCode.', ''),
           srow('Approvals', 'Allow once, or for this workspace, for .env files and similar.', '')))
    st('provider-list-narrow', 'Settings · Providers: in a narrow window',
       'In a window of 640 px the category column stays, rows drop their action button under the name and the state labels wrap under the description. Nothing is cut: names wrap, labels never truncate.',
       provider_list(), collapsed=True, width=640)

    # ------------------------------------------------------------------ ACP preview protocol (I31)
    out.append(T.chat('acp-label', 'ACP “Preview protocol”: where the label shows',
                      'Orbyn speaks ACP version 1. The label “Preview protocol” marks an engine that answered with a newer version and is running in version 1’s shape. It shows in three places and is the same words each time: the provider row, the engine picker and the thread header. It is a label, not a warning.',
                      '<div class="you">Run the tests.</div><div class="say">Running the tests now.</div>' + '<div class="steps">' +
                      '<div class="step">%s<span>Ran <span class="t2">npm test</span></span></div></div>' % ic('i-term') +
                      '<div class="card" style="gap:6px"><span class="t3" style="font-size:12px">Provider row</span><div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto;border:0;min-height:36px">%s<span>OpenCode <span class="t3">· 2.2.5</span></span><span style="display:flex;gap:6px">%s%s</span></div>'
                      '<span class="t3" style="font-size:12px;padding-top:6px">Engine picker row</span><div style="display:flex;gap:8px;align-items:center;height:32px"><b style="font-weight:400;color:var(--t1)">OpenCode</b>%s</div></div>' % (tile('O'), OK, PREV, PREV),
                      status='<i class="spin" aria-label="Working"></i>Working · 42s', chip_html='<span class="st beta" title="Preview protocol: this engine answered with a newer ACP version and runs as version 1">Preview protocol</span>', engine='DeepSeek V4'))
    out.append(T.chat('acp-fallback', 'ACP “Preview protocol”: Orbyn runs it as version 1',
                      'When an engine replies with version 2 but in version 1’s shape, Orbyn runs it as version 1 and says so once in the thread, in a quiet line that does not ask for anything. No setting changes and nothing is lost.',
                      '<div class="you">Run the tests.</div>' +
                      '<div class="banner info" style="margin:0">%s<div>This engine answered with ACP version 2 in version 1’s shape. Orbyn is running it as version 1.</div><div class="end">%s</div></div>' % (ic('i-info'), btn('Details', 'ghost sm')) +
                      '<div class="say">Running the tests now.</div><div class="steps"><div class="step">%s<span>Ran <span class="t2">npm test</span></span></div></div>' % ic('i-term'),
                      status='<i class="spin" aria-label="Working"></i>Working · 12s', chip_html='<span class="st beta">Preview protocol</span>', engine='DeepSeek V4'))
    out.append(T.chat('acp-refused', 'ACP “Preview protocol”: the engine speaks only version 2',
                      'An engine that replies in version 2’s own shape cannot run: Orbyn does not speak that version yet and no engine that does has been seen. The thread says which engine and what the person can do: pick another engine or update Orbyn later. Red is not used: nothing failed, it is not supported.',
                      '<div class="you">Run the tests.</div>' +
                      '<div class="banner" style="margin:0;align-items:flex-start">%s<div><b style="font-weight:500;color:var(--t1)">Orbyn can’t run this engine yet.</b><br><span class="t3">It speaks ACP version 2, and Orbyn speaks version 1. Nothing was started and nothing changed.</span></div><div class="end">%s%s</div></div>' % (ic('i-info'), btn('Choose another engine', 'btn sm'), btn('Details', 'ghost sm')) +
                      '<div class="say t3">Your message is kept in the composer.</div>',
                      status=ic('i-minus') + 'Not started', engine='DeepSeek V4'))
    st('acp-detail', 'ACP “Preview protocol”: in the provider’s detail',
       'The provider’s own page has a Protocol row with the version Orbyn offered and the version the engine answered, so the label can be traced. “Not verified” covers the version 2 path: no engine seen speaks it.',
       back_ph('Providers', 'OpenCode · over ACP') + pad(
           srow('Version', '2.2.5', OK),
           srow('Protocol', 'Orbyn offered ACP 1. OpenCode answered with 2 in version 1’s shape, so it runs as version 1.', PREV),
           srow('Version 2', 'Orbyn does not speak ACP 2’s own shape. No engine seen speaks it, so this path is not verified.', NV)))

    # ------------------------------------------------------------------ install, update, remove
    NOCANCEL = 'An update can’t be stopped once it starts: stopping an installer halfway could leave the engine half-written. You can close this page; it keeps going.'
    st('install-vendor', 'Settings · Providers: an engine that is not installed',
       'Orbyn does not install a native engine that is missing: before the program exists no installer provably owns it. The card shows the vendor’s own instructions and Check again; there is no Install button that would not work.',
       back_ph('Providers', 'Cursor') + pad(
           banner('', 'i-info', 'Cursor isn’t installed on this computer.'),
           srow('Install', 'Follow Cursor’s own instructions. Orbyn does not install it for you.', btn('Open Cursor’s instructions', 'ghost sm')),
           srow('After installing', 'Orbyn looks again when you come back, or on demand.', btn('Check again', 'btn sm'))))
    reg = lambda n, d, kind, b: ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto"><span>%s</span><span><b style="font-weight:400;color:var(--t1)">%s</b><br><small class="t3" style="font-size:12px">%s</small></span><span class="st">%s</span><span>%s</span></div>' % (tile(n[0]), n, d, kind, b))
    st('install-registry', 'Settings · Providers: install from the ACP registry',
       'Engines in the ACP registry can be installed here: a checksummed binary or an npx or uvx entry. The row says which, and Install runs only that. Removal is refused while a thread is running on the engine, with the reason.',
       list_ph('ACP registry') + pad(
           '<div class="field" style="gap:8px;max-width:360px">%s<span>Search the registry</span></div>' % ic('i-search'),
           lst(reg('Kimi Code', 'Checksummed binary · 38 MB', 'Binary', btn('Install', 'btn sm')),
               reg('Gemini CLI', 'Runs with npx · downloads when you start it', 'npx', btn('Install', 'btn sm')),
               reg('Goose', 'Runs with uvx · downloads when you start it', 'uvx', btn('Install', 'btn sm')),
               reg('OpenCode', 'Installed · 2.2.5', 'Installed', btn('Remove…', 'ghost sm')))))
    LOG = '<div class="pa-log"><span><b>$</b> npm install -g @openai/codex@latest</span><span>added 1 package</span><span>changed 2 packages in 4s</span></div>'
    st('install-running', 'Settings · Providers: an update is running',
       'While an update runs the card shows the installer command and its latest line. It has no Cancel: stopping an installer midway could leave a half-written engine, and the update keeps going if you close the page. Only the update timeout stops one that hangs.',
       back_ph('Providers', 'Codex') + pad(
           srow('Version', '0.166.0 · updating to 0.167.0', '<span style="display:flex;align-items:center;gap:8px"><i class="spin" aria-label="Updating"></i>Updating…</span>'),
           '<div style="padding:8px 0 2px">%s</div>' % LOG,
           '<div class="pa-cap" style="padding-top:8px">%s</div>' % NOCANCEL))
    st('install-done', 'Settings · Providers: the update finished',
       'When the installer finishes the card says the new version and for how long, and the old line goes. Your own copy of the engine is not touched if the update ran in a separate location.',
       back_ph('Providers', 'Codex') + pad(
           banner('info', 'i-check', 'Updated to 0.167.0 in 4 s.'),
           srow('Version', '0.167.0', OK),
           '<div style="padding:8px 0 2px">%s</div>' % LOG))
    st('install-failed', 'Settings · Providers: the update failed',
       'A failed update names the installer’s own last line, says the engine still has its old version, and offers Try again and Copy details. Red is used for the failure only.',
       back_ph('Providers', 'Codex') + pad(
           '<div class="banner err" style="margin:6px 0">%s<div>Couldn’t update Codex. It is still on 0.166.0.</div><div class="end">%s%s</div></div>' % (ic('i-alert'), btn('Try again', 'ghost sm'), btn('Copy details', 'ghost sm')),
           '<div style="padding:8px 0 2px"><div class="pa-log"><span><b>$</b> npm install -g @openai/codex@latest</span><span style="color:var(--red)">npm error EACCES: permission denied, mkdir ‘/usr/local/lib/node_modules’</span></div></div>',
           srow('Version', '0.166.0', OK)))
    st('install-remove', 'Settings · Providers: remove an engine',
       'Remove takes the engine out of Orbyn only: its own sign-in and sessions stay with the engine. It is refused while a thread is running on it, and the dialog says that instead of failing.',
       back_ph('Providers', 'Kimi Code') + pad(srow('Remove', 'Removes this engine from Orbyn. Its sign-in and sessions stay with the engine.', '<span style="color:var(--red)">Remove…</span>')),
       over=scrim('<div class="dlg" style="width:380px"><h4>Remove Kimi Code?</h4><p>It leaves Orbyn’s list. Its sign-in and sessions stay with the engine.</p><div class="acts"><span class="ghost">Cancel</span><span class="btn">Remove</span></div></div>'))
    st('install-remove-blocked', 'Settings · Providers: remove is refused while a thread runs',
       'If a thread is running on the engine Remove is not offered: the row says which thread and links to it.',
       back_ph('Providers', 'Kimi Code') + pad(
           srow('Remove', 'A thread is running on Kimi Code: “Fix login redirect”. Stop it, then remove it.', '<span class="t3">Remove…</span>' + btn('Open thread', 'ghost sm'))))
    st('updateall-confirm', 'Settings · Providers: Update all, before it runs',
       'Update all appears when two or more engines have a newer version and an installer Orbyn recognises. The dialog lists each engine with the command it will run, and lists what it will skip and why. The commands are examples here.',
       provider_list(), over=scrim(
           '<div class="dlg" style="width:460px"><h4>Update 2 engines?</h4><div class="pa-log"><span><b>Codex</b> 0.166.0 → 0.167.0</span><span>npm install -g @openai/codex@latest</span>'
           '<span style="margin-top:6px"><b>Claude Code</b> 2.1.318 → 2.1.319</span><span>brew upgrade claude-code</span></div>'
           '<p style="font-size:12px">Skipped: OpenCode (a shared binary), Gemini CLI (no installer Orbyn recognises).</p>'
           '<div class="acts"><span class="ghost">Cancel</span><span class="btn">Update 2 engines</span></div></div>'))
    st('updateall-running', 'Settings · Providers: Update all is running',
       'Engines update one after another. Each row shows its own command, its latest line and its result as it finishes. There is no Cancel for the same reason as a single update; the run continues if you close the page.',
       list_ph('Updating engines') + pad(
           lst(prow('X', 'Codex', '<span class="mono">changed 2 packages in 4s</span>', chip('ok', 'Updated to 0.167.0'), ''),
               prow('C', 'Claude Code', '<span class="mono">brew upgrade claude-code</span>', '<span class="st"><i class="spin" aria-label="Updating"></i>Updating…</span>', '')),
           '<div class="pa-cap" style="padding-top:8px">%s</div>' % NOCANCEL))
    st('updateall-partial', 'Settings · Providers: Update all, one engine failed',
       'When one engine fails the others still finish. The summary names the one that failed with its reason, and Try again updates only that one. Nothing that succeeded is run again.',
       list_ph('Updating engines') + pad(
           banner('err', 'i-alert', '1 of 2 engines couldn’t be updated.'),
           lst(prow('X', 'Codex', '0.167.0', chip('ok', 'Updated'), ''),
               prow('C', 'Claude Code', '<span style="color:var(--red)">brew: Permission denied</span> · still on 2.1.318', chip('err', 'Failed'), btn('Try again', 'ghost sm')))))
    st('updateall-offline', 'Settings · Providers: Update all with no network',
       'Offline, Update all is disabled and says why. The versions shown are from the last check and say when it was.',
       list_ph('Providers') + pad(
           banner('', 'i-cloudoff', 'You’re offline. Versions are from the last check at 09:12.', btn('Check again', 'ghost sm')),
           '<div style="padding:8px 0"><span class="btn" style="opacity:.4">Update all</span></div>', lst(prow('X', 'Codex', '0.166.0 · 0.167.0 was available at 09:12', UPD, ''))))
    st('updateall-none', 'Settings · Providers: nothing to update',
       'With fewer than two engines to update the Update all button is not shown. A single engine shows its own Update. When every engine is current the row says so.',
       list_ph('Providers') + pad(banner('', 'i-check', 'Every engine is up to date. Checked a minute ago.', btn('Check again', 'ghost sm')),
                                   lst(prow('C', 'Claude Code · Personal', '2.1.319', OK, ''), prow('X', 'Codex', '0.167.0', OK, ''))))
    st('updateall-narrow', 'Settings · Providers: Update all in a narrow window',
       'At 640 px the dialog is 420 px wide, the commands wrap and the buttons stack full width below 480 px.',
       provider_list(), collapsed=True, width=640,
       over=scrim('<div class="dlg" style="width:360px"><h4>Update 2 engines?</h4><div class="pa-log"><span><b>Codex</b> 0.166.0 → 0.167.0</span><span>npm install -g @openai/codex@latest</span></div><div class="acts"><span class="ghost">Cancel</span><span class="btn">Update 2 engines</span></div></div>'))
    return out
