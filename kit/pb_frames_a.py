"""Parity batch 2, part A: H2 custom search engine, H10 browser profiles settings page.

Code decides (orbyn-engineering origin/main, read only): ChatSection.tsx (Search engine select, six built-ins), browserModel.ts resolveAddress (an unknown engine falls back to DuckDuckGo),
crates/orbyn-core/src/browser/preview/profiles.rs and crates/orbynd/src/routes/preview.rs (list, create, clear and delete exist; no rename), StartView.tsx (the Profile choice on a new tab),
docs/parity.md rows H2 and H10, output/harness-crew/eng1-parity-triage-2026-11-21.md.
"""

SRC_H2 = ('Planned: the app offers six engines and a value it does not know falls back to DuckDuckGo; a custom address is not stored or read yet (parity H2). Sample: the address and the words are examples.')
SRC_H10 = ('Beta: the service lists, creates, clears and deletes named profiles (crates/orbyn-core browser profiles; the Browser panel’s start view already offers them on a new tab); the Settings page for them is not built yet (parity H10). '
           'Planned: Rename, which the service has no call for. Sample: names are examples.')


def frames(L):
    ic = L.ic
    out = []

    def add(sid, title, label, desc, body):
        out.append((sid, title, label, desc, body))

    # =============================================================== H2: custom search engine
    CH_LEAD = L.srow('Search engine', 'For the Browser panel’s address bar', '%s')
    TRY = 'https://find.example/?q=%s'
    RES = 'https://find.example/?q=orbyn%20designs'

    def addr_row(inp, small='Use %s where the search words go. Start with https:// or http://.'):
        return L.srow('Search address', small, inp)

    def preview_row(res, words='orbyn designs', mono=True):
        return L.srow('Preview', 'What typing “%s” in the address bar opens' % words,
                      '<span class="%st2" style="max-width:340px;word-break:%s;font-size:%spx;text-align:right;line-height:1.45">%s</span>' % ('mono ' if mono else '', 'break-all' if mono else 'normal', '11.5' if mono else '12.5', res))

    def tail_rows():
        return (L.srow('Open links in', '', '<span class="segx"><span>System browser</span><span class="on">Browser panel</span></span>') +
                L.srow('Open links from other apps here', 'macOS links open in the Browser panel', '<span class="tgl"></span>'))

    def chat_page(rows, pill=''):
        return L.rpage('Chat', rows, pill=pill)

    OPTS = ['DuckDuckGo', 'Google', 'Bing', 'Brave', 'Kagi', 'Startpage']
    menu_items = ''.join('<div class="mi%s" role="menuitemradio" aria-checked="%s">%s%s</div>' % (
        ' on' if o == 'DuckDuckGo' else '', 'true' if o == 'DuckDuckGo' else 'false', o, '<span class="k">✓</span>' if o == 'DuckDuckGo' else '') for o in OPTS)
    menu_items += '<div class="msep"></div><div class="mi" role="menuitemradio" aria-checked="false">Custom…<span class="k" style="font-family:var(--sans)">Your own address</span></div>'
    h2_menu = '<div class="menu" role="menu" aria-label="Search engine" style="right:28px;top:62px;width:250px">%s</div>' % menu_items
    add('pb-h2-menu', 'Settings · Chat: search engine menu with Custom', 'Planned',
        'Planned. The Search engine menu keeps the six engines the app has (DuckDuckGo, Google, Bing, Brave, Kagi, Startpage) and adds one more row after a divider: Custom…, which asks for an address. Choosing it shows the address field of the next frames. '
        'Nothing changes for a person who stays on a built-in engine. ' + SRC_H2,
        L.settings('Chat', chat_page(CH_LEAD % L.sel('DuckDuckGo', 170) + tail_rows()), menu=h2_menu))

    add('pb-h2-valid', 'Settings · Chat: custom search address', 'Planned',
        'Planned. With Custom chosen a Search address row appears under the menu. A valid address starts with https:// or http:// and holds %s once, where the search words go; the words are encoded the way the built-in engines encode them. '
        'Under the field a Preview row shows what typing “orbyn designs” in the address bar would open, so a typo is seen before it is used. It is saved as it is typed once it is valid. ' + SRC_H2,
        L.settings('Chat', chat_page(CH_LEAD % L.sel('Custom', 170) + addr_row(L.tin(TRY, 340, caret=True, focus=True)) + preview_row(RES) + tail_rows())))

    add('pb-h2-invalid-token', 'Settings · Chat: custom address without %s', 'Planned',
        'Planned. An address with no %s has nowhere to put the search words, so the field turns red, says what to add, and the Preview row says which engine is used meanwhile. The last valid address (or DuckDuckGo, the app’s fallback for an engine it does not know) stays in use until this is fixed; '
        'nothing is saved while it is invalid. ' + SRC_H2,
        L.settings('Chat', chat_page(CH_LEAD % L.sel('Custom', 170) +
                                     L.srow('Search address', 'Use %s where the search words go. Start with https:// or http://.',
                                            '<div style="display:flex;flex-direction:column;align-items:flex-end;width:340px">' + L.tin('https://find.example/?q=', 340, bad=True, caret=True, focus=True) +
                                            L.err('Add %s where the search words go.') + '</div>') +
                                     preview_row('Not used yet. Searches use DuckDuckGo until this is fixed.', mono=False) + tail_rows())))

    add('pb-h2-invalid-scheme', 'Settings · Chat: custom address without https://', 'Planned',
        'Planned. An address must start with https:// or http://; a bare host such as find.example/?q=%s is refused with that sentence so it is not mistaken for words. Same fallback as the frame before. ' + SRC_H2,
        L.settings('Chat', chat_page(CH_LEAD % L.sel('Custom', 170) +
                                     L.srow('Search address', 'Use %s where the search words go. Start with https:// or http://.',
                                            '<div style="display:flex;flex-direction:column;align-items:flex-end;width:340px">' + L.tin('find.example/?q=%s', 340, bad=True, caret=True, focus=True) +
                                            L.err('Start the address with https:// or http://.') + '</div>') +
                                     preview_row('Not used yet. Searches use DuckDuckGo until this is fixed.', mono=False) + tail_rows())))

    add('pb-h2-empty', 'Settings · Chat: Custom chosen, no address yet', 'Planned',
        'Planned. Custom is chosen and the field is empty: it shows the shape of an address as a placeholder, there is no error (nothing was typed wrong), and the Preview row says searches still use DuckDuckGo. Choosing a built-in engine again keeps the typed address for next time. ' + SRC_H2,
        L.settings('Chat', chat_page(CH_LEAD % L.sel('Custom', 170) + addr_row(L.tin('https://example.com/search?q=%s', 340, ph=True, caret=True, focus=True)) +
                                     preview_row('Not used yet. Searches use DuckDuckGo until an address is added.', mono=False) + tail_rows())))

    # address bar: the page a custom search opens
    results = ('<div class="site"><div style="height:34px;display:flex;align-items:center;gap:8px;padding:0 12px;background:var(--main);border-bottom:1px solid var(--line)"><b style="font-weight:500;font-size:12px">Find</b></div>'
               '<div style="padding:14px 14px;display:flex;flex-direction:column;gap:12px;font-size:12px">' + ''.join(
                   '<div style="display:flex;flex-direction:column;gap:2px"><b style="font-weight:500;color:var(--t1)">%s</b><span class="t3" style="font-size:11.5px">%s</span><span class="t2">%s</span></div>' % r
                   for r in [('Orbyn designs, every screen', 'orbyn.dev › designs', 'Light, Dark and Dim frames of the desktop app and the web.'),
                             ('Design review checklist', 'docs.example.com › review', 'What to check before a frame is called done.'),
                             ('Orbyn Engineering', 'orbyn.dev', 'An agent workspace for software work.')]) + '</div></div>')
    pan = L.panel(L.CHIPS.replace('localhost:5173', 'Find') + L.urlrow('find.example/?q=orbyn%20designs', hand='', pick=False, more=False) + results)
    tl = L.chat_tl(L.step('eye', 'Read 4 files') + L.step('edit', 'Edited <span class="t2">auth/redirect.ts</span><span class="num">+2 <span class="r">−1</span></span>'))
    add('pb-h2-address-bar', 'Browser panel: words in the address bar with a custom engine', 'Planned',
        'Planned. With Custom set to https://find.example/?q=%s, words typed in the Browser panel’s address bar (orbyn designs) open that engine’s results page, and the address bar then shows the address that was opened, with the words encoded. '
        'Addresses and localhost still open as themselves; only words go to the engine. If the saved address were invalid the panel would use DuckDuckGo, as it does for an unknown engine today. ' + SRC_H2,
        L.bwin(tl, pan, status='Done'))

    # =============================================================== H10: browser profiles settings page
    GRID = '260px 140px minmax(0,1fr)'

    def row(name, used=False, extra='', actions=None):
        status = ('<span class="pillx amber"><i style="width:6px;height:6px;border-radius:50%;background:currentColor"></i>Open in a tab</span>' if used else '<span class="t3">Not open</span>')
        acts = actions if actions is not None else ('<span style="display:flex;gap:6px;justify-content:flex-end"><span class="ghost sm" role="button">Rename</span><span class="ghost sm" role="button">Clear…</span><span class="ghost sm" role="button" style="color:var(--red)">Delete…</span></span>')
        return ('<div class="tr" style="grid-template-columns:%s"><span><b style="font-weight:500">%s</b>%s</span><span>%s</span><span>%s</span></div>' % (GRID, name, extra, status, acts))

    def tbl(rows):
        return ('<div class="tbl"><div class="tr h" style="grid-template-columns:%s"><span>Profile</span><span>Status</span><span style="display:flex;justify-content:flex-end"><span class="st planned" style="margin:0"><i class="sd"></i>Rename is Planned</span></span></div>%s</div>' % (GRID, rows))

    INTRO = ('<p class="t3" style="margin:0 0 4px;font-size:12.5px;line-height:1.5;max-width:560px">A profile keeps cookies, storage and history between Browser tabs, so a sign-in lasts. '
             'A tab with no profile starts clean and forgets everything when it closes. A profile is open in one tab at a time.</p>')

    def head_row(btn=True):
        return ('<div style="display:flex;align-items:center;padding:14px 0 8px"><span class="grp" style="padding:0;flex:1">Profiles</span>%s</div>' % ('<span class="btn" role="button">%sNew profile</span>' % ic('plus') if btn else ''))

    def bpage(body, pill=True, crumb=None):
        return L.rpage('Browser', body, pill=(L.BETA if pill else ''), crumb=crumb)

    PROFILES = row('Work') + row('Client demo', used=True) + row('Staging')
    add('pb-h10-list', 'Settings · Browser: profiles', 'Beta',
        'Beta. A new Settings page, Browser, in the Code group after Worktrees: the named profiles. Each row has its name, whether a tab has it open, and three actions: Rename (Planned: the service has no rename), Clear… and Delete…. '
        'Clear empties cookies, storage and history and keeps the name; Delete removes the profile and its folder. New profile is at the top right of the list. A profile that is open in a tab says so, and clearing or deleting it is refused until the tab is closed (pb-h10-in-use). ' + SRC_H10,
        L.settings('Browser', bpage(INTRO + head_row() + tbl(PROFILES)), browser=True))

    NAME_IN = '<span class="tin" style="width:240px;outline:2px solid var(--t1);outline-offset:1px">Research%s</span>' % L.caret()
    add('pb-h10-create', 'Settings · Browser: new profile', 'Beta',
        'Beta. New profile adds an editable row at the top of the list: a name field with Create and Cancel. The name is 1 to 64 characters (the service says so when it is not). Create makes the profile, which then shows in the list, in the Profile choice of a new Browser tab and with Not open. ' + SRC_H10,
        L.settings('Browser', bpage(INTRO + head_row(False) + tbl(
            '<div class="tr" style="grid-template-columns:%s"><span>%s</span><span class="t3">New</span><span style="display:flex;gap:6px;justify-content:flex-end"><span class="btn sm" role="button">Create</span><span class="ghost sm" role="button">Cancel</span></span></div>' % (GRID, NAME_IN) + PROFILES)), browser=True))

    LONG = 'Customer research for the long running enterprise project with a long name'
    add('pb-h10-create-invalid', 'Settings · Browser: name too long', 'Beta',
        'Beta. A name over 64 characters (or an empty one) is refused by the service with “A profile name is 1 to 64 characters.”; the field turns red, the sentence sits under it, Create stays pressable and tries again once the name is fixed, and nothing is added to the list. ' + SRC_H10,
        L.settings('Browser', bpage(INTRO + head_row(False) + tbl(
            '<div class="tr" style="grid-template-columns:500px minmax(0,1fr);align-items:start"><span style="display:flex;flex-direction:column">%s%s</span><span style="display:flex;gap:6px;justify-content:flex-end"><span class="btn sm" role="button">Create</span><span class="ghost sm" role="button">Cancel</span></span></div>'
            % (L.tin(LONG, 480, mono=False, bad=True, focus=True), L.err('A profile name is 1 to 64 characters.')) + PROFILES)), browser=True))

    rn = ('<div class="tr" style="grid-template-columns:%s"><span>%s</span><span class="t3">Not open</span><span style="display:flex;gap:6px;justify-content:flex-end"><span class="btn sm" role="button">Save</span><span class="ghost sm" role="button">Cancel</span></span></div>'
          % (GRID, L.tin('Work account', 240, mono=False, focus=True, caret=True)))
    add('pb-h10-rename', 'Settings · Browser: rename a profile', 'Planned',
        'Planned. Rename turns the name into a field with Save and Cancel. The folder, cookies and history stay; only the name changes, and a profile that is open in a tab can be renamed because nothing on disk moves. '
        'Planned because the service lists, creates, clears and deletes profiles but has no rename call. The name rule is the same as for a new profile. ' + SRC_H10,
        L.settings('Browser', bpage(INTRO + head_row() + tbl(rn + row('Client demo', used=True) + row('Staging'))), browser=True))

    dlg_clear = ('<div class="scrim"><div class="dlg" style="width:460px"><h4>Clear the profile Work?</h4><p>Its cookies, storage and history are removed, so you will be signed out of the sites it kept. The profile and its name stay. This can’t be undone.</p>'
                 '<div class="acts"><span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="danger">Clear profile</span></div></div></div>')
    add('pb-h10-clear-confirm', 'Settings · Browser: clear a profile', 'Beta',
        'Beta. Clear… asks first, in the app’s confirmation dialog: what goes (cookies, storage, history), what stays (the profile and its name) and that it can’t be undone. Cancel has the focus ring because it is the safe default. The button names the action: Clear profile. ' + SRC_H10,
        L.settings('Browser', bpage(INTRO + head_row() + tbl(PROFILES)), browser=True, scrim=dlg_clear))

    add('pb-h10-cleared', 'Settings · Browser: profile cleared', 'Beta',
        'Beta. After the service answers, a toast says which profile was cleared. The row is unchanged because the name stays. ' + SRC_H10,
        L.settings('Browser', bpage(INTRO + head_row() + tbl(PROFILES)), browser=True).replace('</main>', L.toast('Cleared the profile Work.', '<span class="ghost sm" role="button">Dismiss</span>') + '</main>', 1))

    add('pb-h10-in-use', 'Settings · Browser: profile open in a tab', 'Beta',
        'Beta. A browser locks its profile, so one tab holds it. The row of a profile that a tab has open says Open in a tab; pressing Clear… or Delete… on it is answered by the service with “Close the tab using this profile first.”, which shows as a banner above the list, and nothing is removed. '
        'On a new tab the same profile is dimmed in the Profile choice for the same reason. ' + SRC_H10,
        L.settings('Browser', bpage(INTRO + '<div class="banner err" style="margin:10px 0 0" role="alert">%s<div>Close the tab using this profile first.</div><div class="end"><span class="ghost sm" role="button">Dismiss</span></div></div>' % ic('alert') +
                                    head_row() + tbl(row('Work') + row('Client demo', used=True) + row('Staging'))), browser=True))

    dlg_del = ('<div class="scrim"><div class="dlg" style="width:460px"><h4>Delete the profile Staging?</h4><p>The profile, its name and everything it kept are removed from this computer. Tabs can no longer pick it. This can’t be undone.</p>'
               '<div class="acts"><span class="ghost" style="outline:2px solid var(--t1);outline-offset:2px">Cancel</span><span class="danger">Delete profile</span></div></div></div>')
    add('pb-h10-delete-confirm', 'Settings · Browser: delete a profile', 'Beta',
        'Beta. Delete… asks first and says what is removed. It is a separate action from Clear: Clear keeps the profile and its name, Delete removes both. ' + SRC_H10,
        L.settings('Browser', bpage(INTRO + head_row() + tbl(PROFILES)), browser=True, scrim=dlg_del))

    add('pb-h10-empty', 'Settings · Browser: no profiles yet', 'Beta',
        'Beta. Until a profile is made every Browser tab has none: it starts clean and forgets everything when it closes (the choice a new tab shows is “None, ends with the tab”). The page says so and offers New profile. The Profile choice on a new tab only appears once there is at least one. ' + SRC_H10,
        L.settings('Browser', bpage(INTRO + head_row(False) + '<div style="display:flex;flex-direction:column;align-items:center;gap:10px;padding:56px 0;text-align:center"><b style="font-weight:500;font-size:14px">No profiles yet</b>'
                                    '<span class="t3" style="font-size:12.5px;max-width:380px;line-height:1.5">Tabs start clean and forget everything when they close. Make a profile to keep a sign-in between tabs.</span><span class="btn" role="button">%sNew profile</span></div>' % ic('plus')), browser=True))

    add('pb-h10-error', 'Settings · Browser: profiles could not be read', 'Beta',
        'Beta. If the list cannot be read (the service is away or answered with an error) the page keeps its header and intro and says so where the list would be, with Try again. Nothing is drawn as an empty list, because an empty list would say there are no profiles. ' + SRC_H10,
        L.settings('Browser', bpage(INTRO + head_row(False) + '<div class="banner err" style="margin:6px 0" role="alert">%s<div>Couldn’t read the browser profiles. The service did not answer.</div><div class="end"><span class="ghost sm" role="button">%sTry again</span></div></div>' % (ic('alert'), ic('refresh'))), browser=True))

    # =============================================================== H16: take control and hand back
    SRC_H16 = ('Beta: the Hand button in the address row takes a page for the person and gives it back (the service holds the page for the human and lets others watch read-only). '
               'Planned: an agent acting on a preview page, so the agent-active and paused states and the footer are not in the app yet (parity H16; the device panel’s footer, device-agent-paused, is the pattern). Sample: names and page are examples.')
    cursor = ('<span style="position:absolute;left:232px;top:292px;width:24px;height:24px;border-radius:50%;border:2px solid var(--blue-solid);background:var(--sel);box-shadow:0 0 0 2px var(--main);z-index:2" aria-label="Agent pointer"></span>')

    def site_cur(left=232):
        return L.SITE.replace('</div></div></div>', '</div></div>' + cursor.replace('left:232px', 'left:%dpx' % left) + '</div>', 1)

    def h16(hand, foot, steps, status, narrow=False, site=None, extra_row='', still=False):
        pan = L.panel(L.CHIPS + L.urlrow('localhost:5173', lock=not narrow, hand=hand) + extra_row + (site or L.SITE), narrow=narrow, foot=foot)
        tl = L.chat_tl(steps)
        return L.bwin(tl, pan, status=status, still=still)

    S_OPEN = L.step('globe', 'Opened <span class="t2">localhost:5173</span>') + L.step('eye', 'Read the page')
    FOOT_ACTIVE = L.foot('', 'Claude Code is using this page', '<span class="ghost sm" role="button">Take control</span>', spin=True)
    FOOT_PAUSED = L.foot('pause', 'Paused. You are in control.', '<span class="btn sm" role="button">Hand back</span>')
    FOOT_BACK = L.foot('', 'Handed back. Claude Code is continuing.', '', spin=True)
    ST_WAIT = '<span class="dot amber"></span>Waiting for you'
    add('pb-h16-agent-active', 'Browser panel: an agent is using the page', 'Planned',
        'Planned. While an agent drives the page its pointer is drawn on it, the thread runs, and the panel’s footer says who is using the page, with Take control. The Hand button in the address row does the same thing. '
        'The page stays visible and stays the agent’s until the person takes it. ' + SRC_H16,
        h16(L.hand(False), FOOT_ACTIVE, S_OPEN + L.step('cursor', 'Clicked <span class="t2">Sign in</span>'), '<i class="spin" aria-label="Running"></i>Running', site=site_cur()))
    add('pb-h16-agent-paused', 'Browser panel: paused because you took control', 'Planned',
        'Planned. Taking control pauses the agent. The footer says “Paused. You are in control.” and offers Hand back (the words of the device panel’s paused footer); the Hand button shows pressed; the page takes the person’s clicks and keys. '
        'The agent’s next call on the page waits and the thread says “Waiting for you to hand the page back”; its header says Waiting for you and its row in the left bar shows no spinner. ' + SRC_H16,
        h16(L.hand(True), FOOT_PAUSED, S_OPEN + L.step('clock', 'Waiting for you to hand the page back'), ST_WAIT, still=True))
    add('pb-h16-handed-back', 'Browser panel: control handed back', 'Planned',
        'Planned. Hand back (or the pressed Hand button) returns the page. For a few seconds the footer says so with no button, the agent carries on from the page as the person left it, and the thread runs again. Then the footer returns to the agent-active one. ' + SRC_H16,
        h16(L.hand(False), FOOT_BACK, S_OPEN + L.step('cursor', 'Continued on the page you left'), '<i class="spin" aria-label="Running"></i>Running', site=site_cur()))
    tip = ('<div class="menu" role="tooltip" style="right:20px;top:150px;width:auto;padding:5px 9px;font-size:12px;color:var(--t1)">Give control back</div>')
    pan = L.panel(L.CHIPS + L.urlrow(hand=L.hand(True)) + L.SITE.replace('<span class="t3" style="font-size:11.5px;margin-left:auto">Sign in</span>', ''))
    add('pb-h16-human-hold', 'Browser panel: you hold the page', 'Beta',
        'Beta. With no agent on the page, Take control holds it for the person: the Hand button shows pressed, its label becomes Give control back, and the page takes input from this window only (other viewers watch read-only). Pressing it again gives control back. This is what the app does today; the footer and the agent states around it are Planned (the frames above). ' + SRC_H16,
        L.bwin(L.chat_tl(L.step('eye', 'Read 4 files') + L.step('edit', 'Edited <span class="t2">auth/redirect.ts</span><span class="num">+2 <span class="r">−1</span></span>')), pan, status='Done', extra=tip))
    pan = L.panel(L.CHIPS + L.urlrow(hand=L.hand(False)) + '<div style="padding:0 10px">' + L.err('Couldn’t take control. The service did not answer.', mt=0) + '</div>' + L.SITE)
    add('pb-h16-error', 'Browser panel: take control failed', 'Beta',
        'Beta. If the service does not take the request, the panel says so in a red line under the address row, the Hand button stays unpressed and the page stays as it was. The line goes away on the next successful action. ' + SRC_H16,
        L.bwin(L.chat_tl(L.step('eye', 'Read 4 files')), pan, status='Done'))
    add('pb-h16-agent-active-narrow', 'Browser panel in a 320 px panel: an agent is using the page', 'Planned',
        'Planned. In a 320 px panel the footer keeps its text and its button on one line; the address row keeps the page address, Pick, the Hand button and ⋯. ' + SRC_H16,
        h16(L.hand(False), FOOT_ACTIVE, S_OPEN + L.step('cursor', 'Clicked <span class="t2">Sign in</span>'), '<i class="spin" aria-label="Running"></i>Running', narrow=True, site=site_cur(196)))
    add('pb-h16-agent-paused-narrow', 'Browser panel in a 320 px panel: paused because you took control', 'Planned',
        'Planned. In a 320 px panel “Paused. You are in control.” and Hand back share one line. ' + SRC_H16,
        h16(L.hand(True), FOOT_PAUSED, S_OPEN + L.step('clock', 'Waiting for you to hand the page back'), ST_WAIT, narrow=True, still=True))

    # =============================================================== H36: typed size, aspect lock, handles after the toolbar hides
    SRC_H36 = ('Beta: the toolbar has the device choice, the size as text and Rotate, and with it open the page keeps its own shape in a box with draggable edges and corners (parity H36). '
               'Planned: typed width and height, the aspect-ratio lock, and the handles after the toolbar is hidden. Sizes are 100 to 4096 pixels (the service’s range). Sample: sizes are examples.')

    def num(v, w=54, bad=False, focus=False, caret=False, label=''):
        st = 'width:%dpx;justify-content:center;font-variant-numeric:tabular-nums;padding:0 6px' % w
        if bad:
            st += ';box-shadow:inset 0 0 0 1px var(--red);border-color:var(--red)'
        elif focus:
            st += ';outline:2px solid var(--t1);outline-offset:1px'
        return '<span class="tin" role="spinbutton" aria-label="%s" style="%s">%s%s</span>' % (label, st, v, L.caret() if caret else '')

    def dev_bar(choice, w, h, lock=False, bad_w=False, bad_h=False, focus=None, narrow=False):
        sel = ('<span class="sel" style="flex:1;min-width:0;justify-content:space-between" aria-label="Device">%s%s</span>' % (choice, ic('down', 'ic sm', 'color:var(--t3);flex:none')))
        fields = (num(w, bad=bad_w, focus=focus == 'w', caret=focus == 'w', label='Width') + '<span class="t3" aria-hidden="true">×</span>' + num(h, bad=bad_h, focus=focus == 'h', caret=focus == 'h', label='Height') +
                  L.icb('link', 'Lock aspect ratio', on=lock) + L.icb('refresh', 'Rotate'))
        if narrow:
            return ('<div role="toolbar" aria-label="Device toolbar" style="display:flex;flex-direction:column;gap:6px;padding:0 10px 8px"><div style="display:flex">%s</div>'
                    '<div style="display:flex;align-items:center;gap:6px">%s</div></div>' % (sel, fields))
        return ('<div role="toolbar" aria-label="Device toolbar" style="display:flex;align-items:center;gap:6px;padding:0 10px 8px">%s%s</div>' % (sel, fields))

    def page_box(w, h, handles=True, scale=None, hint=''):
        """the page in its box, centred in the stage; handles are the edges and the corners"""
        bw, bh = w, h
        grip = lambda css: '<span aria-hidden="true" style="position:absolute;background:var(--t3);border-radius:3px;%s"></span>' % css
        hs = ''
        if handles:
            hs = (grip('left:-4px;top:50%;margin-top:-15px;width:4px;height:30px') + grip('right:-4px;top:50%;margin-top:-15px;width:4px;height:30px') + grip('bottom:-4px;left:50%;margin-left:-15px;width:30px;height:4px') +
                  grip('left:-4px;bottom:-4px;width:9px;height:9px') + grip('right:-4px;bottom:-4px;width:9px;height:9px'))
        mini = ('<div style="height:26px;display:flex;align-items:center;gap:8px;padding:0 10px;border-bottom:1px solid var(--line)"><b style="font-weight:500;font-size:11px">Acme</b></div>'
                '<div style="flex:1;display:grid;place-items:center"><div style="width:%dpx;max-width:80%%;display:flex;flex-direction:column;gap:6px"><span class="field" style="height:26px;font-size:11px">Email</span>'
                '<span class="field" style="height:26px;font-size:11px">Password</span><span class="btn" style="justify-content:center;height:26px">Sign in</span></div></div>' % 150)
        box = ('<div style="position:relative;width:%dpx;height:%dpx;background:var(--main);box-shadow:0 0 0 1px var(--line2);border-radius:6px;display:flex;flex-direction:column;font-size:11px">'
               '<div style="position:absolute;inset:0;border-radius:6px;overflow:hidden;display:flex;flex-direction:column">%s</div>%s</div>' % (bw, bh, mini, hs))
        return ('<div class="site" style="background:var(--raise);box-shadow:none;align-items:center;justify-content:center;gap:10px">%s%s</div>' % (box, hint))

    def h36(bar, box, narrow=False, status='Done', err='', hide_bar=False):
        pan = L.panel(L.CHIPS + L.urlrow('localhost:5173', lock=not narrow, hand=L.hand(False)) + bar + (('<div style="padding:0 10px 6px">%s</div>' % err) if err else '') + box, narrow=narrow)
        return L.bwin(L.chat_tl(L.step('eye', 'Read 4 files')), pan, status=status)

    add('pb-h36-fields', 'Browser panel: device toolbar with typed size', 'Planned',
        'Planned. The device toolbar gets two number fields, width and height in pixels, between the device choice and Rotate, and a lock button for the aspect ratio. The fields show the page’s real size (the same numbers the toolbar writes today as “393 by 852”). '
        'Dragging an edge or a corner, picking a device or rotating changes them; typing in them resizes the page. The page keeps its shape in a box in the stage, with its edges and corners as handles. ' + SRC_H36,
        h36(dev_bar('Phone, 393 by 852', '393', '852'), page_box(200, 430)))
    add('pb-h36-editing', 'Browser panel: typing a width', 'Planned',
        'Planned. Typing in the width field resizes the page when Enter is pressed or the field loses focus (one resize, not one per key), and the device choice reads Custom once the size leaves the preset, as it does after a drag (today “Custom, 500 by 852”; the numbers now live in the fields). Arrow keys in a field step by 1, Shift by 10. ' + SRC_H36,
        h36(dev_bar('Custom', '500', '852', focus='w'), page_box(250, 430)))
    add('pb-h36-out-of-range', 'Browser panel: a size outside the range', 'Planned',
        'Planned. A size outside 100 to 4096 turns its field red and says so in one line under the toolbar. The page keeps its last valid size; Escape puts the previous number back, and leaving the field with a bad value does the same. ' + SRC_H36,
        h36(dev_bar('Phone, 393 by 852', '80', '852', bad_w=True, focus='w'), page_box(200, 430), err=L.err('Sizes run from 100 to 4096 pixels.', mt=0)))
    add('pb-h36-locked', 'Browser panel: aspect ratio locked', 'Planned',
        'Planned. With the lock on, the other number follows: the ratio of the moment it was locked (393 to 852) is kept while typing in a field or dragging an edge, and the lock button shows pressed. Typing 500 in the width gives 1084 in the height. '
        'Rotate swaps the numbers and the ratio. The lock is not remembered: it is off again when the toolbar is closed. ' + SRC_H36,
        h36(dev_bar('Custom', '500', '1084', lock=True, focus='w'), page_box(200, 434),
            ))
    hint = ('<span class="pillx" style="gap:8px;padding:0 6px 0 10px" role="status">500 by 852%s<span class="ghost sm" role="button" style="height:20px">Show device toolbar</span></span>' % '')
    pan = L.panel(L.CHIPS + L.urlrow(hand=L.hand(False)) + page_box(250, 410, hint=hint))
    add('pb-h36-toolbar-hidden', 'Browser panel: handles after the toolbar is hidden', 'Planned',
        'Planned. Hide device toolbar (in the page menu) keeps the page at the size it has, in its box, and now keeps its handles too, so it can still be dragged or stepped with the arrow keys. A pill under the box says what size it is and brings the toolbar back. '
        'Today the box stays after the toolbar is hidden but with no handles. ' + SRC_H36,
        L.bwin(L.chat_tl(L.step('eye', 'Read 4 files')), pan, status='Done'))
    add('pb-h36-narrow', 'Browser panel in a 320 px panel: device toolbar with typed size', 'Planned',
        'Planned. In a 320 px panel the device choice takes its own row and the fields, the lock and Rotate share the row under it. The box scales down to the room left. ' + SRC_H36,
        h36(dev_bar('Phone, 393 by 852', '393', '852', narrow=True), page_box(170, 390), narrow=True))

    return out
