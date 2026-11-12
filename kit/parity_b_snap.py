"""Part B: Snap Shot (snapshot-*) and the Preview more menu (preview-more-*). build(B, s) -> list of (id, label, html)."""
import re
from parity_b_lib import *  # noqa: F401,F403
from parity_b_device import narrowize, ask
from shell2_frames import body_changes


def snap_chip(app='Safari', win='Acme · Sign in', meta='1280 × 800 · 14:32', extra=''):
    return ('<div class="pb-snap" style="margin:0 12px 8px"><span class="pbth"></span><div class="pbtx"><b>Snap Shot · %s</b><small>%s · %s</small></div>%s'
            '<span class="icb" role="button" aria-label="Remove attachment" title="Remove">%s</span></div>' % (app, win, meta, extra, svg('i-x')))


def with_chip(ecomp, chip_html):
    return ecomp.replace('<span class="phd">', chip_html + '<span class="phd">', 1)


def settings_frame(s, sid, title, desc, right_html, tpl_id='s-x-general-desktop', over=''):
    t = section_of(s, tpl_id).replace('id="%s"' % tpl_id, 'id="%s"' % sid, 1)
    t = re.sub(r'<h2>.*?</h2><p>.*?</p>', lambda m: '<h2>%s</h2><p>%s</p>' % (title, desc), t, count=1, flags=re.S)
    i = t.index('<div class="r">')
    old = balanced(t, i)
    t = t[:i] + '<div class="r">' + right_html + '</div>' + t[i + len(old):]
    if over:
        t = t.replace('</main></div></div></div></section>', over + '</main></div></div></div></section>', 1)
    return t


def srow(label, small, right=''):
    return '<div class="srow"><div class="lab2"><b>%s</b><small>%s</small></div>%s</div>' % (label, small, right)


PILL = '<span class="pillx" style="position:absolute;left:220px;top:218px">Agent is typing</span>'


def keys(*ks, rec=False):
    return '<span class="pb-keys%s">%s</span>' % (' rec' if rec else '', ''.join('<kbd>%s</kbd>' % k for k in ks))


def build(B, s):
    out = []
    add = lambda sid, label, html: out.append((sid, label, html))
    SIDE = left_bar(project_tree(files_rows(), True))
    TL = B.tl

    def F(sid, title, desc, pnl='', overlay='', tl=None, ecomp=None, narrow=False, panel_on=False, ph=None, side_off=False):
        sd = SIDE.replace('nav sub on', 'nav sub') if side_off else SIDE
        t = frame(B, sid, title, desc, sd, pnl, overlay, ph=ph if ph else ph_variant(B.ph, False, panel_on), tl=tl if tl is not None else TL, ecomp=ecomp if ecomp is not None else B.ecomp)
        return narrowize(t, 640, 700) if narrow else t

    # ================================================================ Snap Shot (H33, H34, K49)
    meta = snap_chip()
    add('snapshot-draft', 'Snap Shot: in the draft', F(
        'snapshot-draft', 'Snap Shot: a captured window in the draft',
        'Snap Shot (H33) captures the window under the pointer and adds it to the open thread’s draft as an attachment, with the app’s name and the window’s title as its label. The draft text is untouched; the person writes the question and sends. The thumbnail opens the full image and its details (next frame). Remove drops the attachment.',
        ecomp=with_chip(B.ecomp, meta)))

    detail = ('<div class="prpop" role="dialog" aria-label="Snap Shot details" style="left:300px;bottom:150px;width:330px;padding:12px 14px;display:flex;flex-direction:column;gap:6px">'
              '<div class="pb-snap" style="background:var(--bg)"><span class="pbth" style="width:120px;height:78px"></span><div class="pbtx"><b>Safari · Acme · Sign in</b><small>Captured 14:32:08</small></div></div>'
              + row('App name', 'Safari') + row('Window title', 'Acme · Sign in') + row('Time', 'Captured 14:32:08')
              + row('Accessibility data', 'Only when the setting is on: 14 elements read with the capture, sent as text', toggle(True)) + '</div>')
    add('snapshot-details', 'Snap Shot: details', F(
        'snapshot-details', 'Snap Shot: the attachment’s details',
        'A capture carries the window image, the app name, the window title and the time. Accessibility data travels only when Include accessibility data is on in Settings; then the details say how many elements were read, and the switch here removes them from this capture only. Nothing outside the captured window is included.',
        ecomp=with_chip(B.ecomp, meta), overlay=detail))

    wins = ('<div class="pb-scrim"></div>'
            '<div class="pb-win" style="left:120px;top:110px;width:430px;height:300px"><div class="t"><i></i><i></i><i></i><span class="t3" style="font-size:11.5px;margin-left:6px">Acme · Sign in</span></div>'
            '<div style="flex:1;display:grid;place-items:center"><div style="width:200px;display:flex;flex-direction:column;gap:8px"><span class="field" style="height:30px">Email</span><span class="field" style="height:30px">Password</span><span class="btn" style="justify-content:center">Sign in</span></div></div></div>'
            '<div class="pb-hint">Click the window to capture it<span class="t3" style="color:inherit;opacity:.7">·</span><kbd>Esc</kbd> to cancel<span style="opacity:.7">·</span><kbd>⇧</kbd> for a region</div>')
    add('snapshot-capturing', 'Snap Shot: choosing a window', F(
        'snapshot-capturing', 'Snap Shot: choosing a window',
        'The shortcut (both Shift keys by default, see Settings) dims the screen and outlines the window under the pointer. Click captures it, Escape cancels, and Shift while clicking captures a region instead. A short sound plays and the screen flashes once unless turned off in Settings. This overlay is drawn by the desktop app over every window, not only Orbyn’s.',
        overlay=wins))

    toast = ('<div class="pb-flash"></div><div class="pb-toast">%s<span>Captured <b style="font-weight:500">Safari</b> · added to the draft in Fix login redirect</span><span class="ghost sm">Undo</span></div>' % svg('i-check'))
    add('snapshot-captured', 'Snap Shot: captured', F(
        'snapshot-captured', 'Snap Shot: captured',
        'After a capture the screen flashes for 120 ms (not at all with Reduce motion or when Flash is off), the sound plays, and a toast confirms where the image went. Undo removes the attachment. The toast leaves after 6 seconds.',
        ecomp=with_chip(B.ecomp, meta), overlay=toast))

    notoast = ('<div class="pb-toast">%s<span>Captured <b style="font-weight:500">Safari</b> · no thread is open, so it is in a new draft</span><span class="ghost sm">Open draft</span></div>' % svg('i-check'))
    NOPH = re.sub(r'<h3>Fix login redirect</h3><span class="sub">.*?</span></span>', '<h3>New thread</h3>', B.ph, count=1, flags=re.S)
    add('snapshot-no-thread', 'Snap Shot: with no thread open', F(
        'snapshot-no-thread', 'Snap Shot: no thread is open',
        'With no thread open (or Orbyn in the background) the capture goes to a new draft on the project that was last used. The toast says so; Open draft brings Orbyn forward with the draft in the composer. Nothing is sent.',
        overlay=notoast, tl='<div class="tl"><div class="col"><div class="x2empty" style="padding:60px 20px"><h4>New thread</h4><span>Ask anything. A captured window is waiting in the draft.</span></div></div></div>',
        ecomp=with_chip(B.ecomp, meta), ph=NOPH, side_off=True))

    fail = ('<div class="pb-toast" style="max-width:440px;align-items:flex-start;box-shadow:0 10px 30px rgba(0,0,0,.14),0 0 0 1px var(--red)">'
            '<span style="color:var(--red)">%s</span><span style="display:flex;flex-direction:column;gap:6px"><span><b style="font-weight:500;color:var(--red)">Could not capture</b></span>'
            '<span class="t2">Screen Recording is not allowed for Orbyn. Allow it in System Settings, then try again.</span>'
            '<span style="display:flex;gap:8px"><span class="btn">Open System Settings</span><span class="ghost">Set up Snap Shot…</span></span></span></div>' % svg('i-alert'))
    add('snapshot-failed', 'Snap Shot: could not capture', F(
        'snapshot-failed', 'Snap Shot: could not capture',
        'A capture that cannot happen says why and what to do, in the toast. The common cause on macOS is Screen Recording not allowed. Other causes: the window closed before the click, or the window is protected by its app (“This window cannot be captured”). Nothing is added to the draft.',
        overlay=fail))

    def setup_dialog(title, intro, rows, foot_btns):
        return ('<div class="pb-scrim" style="background:color-mix(in srgb,var(--t1) 14%%,transparent)"></div>'
                '<div class="dlg" role="dialog" aria-label="%s" style="position:absolute;left:50%%;top:50%%;transform:translate(-50%%,-50%%);width:440px;z-index:7">'
                '<h3 style="margin:0;font-size:16px;font-weight:600">%s</h3><p style="margin:0;font-size:12.5px;color:var(--t3);line-height:1.5">%s</p>%s'
                '<div style="display:flex;gap:8px;justify-content:flex-end;margin-top:4px">%s</div></div>' % (title, title, intro, rows, foot_btns))

    mac_rows = (row('Screen Recording', 'macOS asks once. Needed to capture other apps’ windows.', pill('Granted', 'i-check'), 'i-scan')
                + row('Accessibility', 'Optional. Lets Orbyn read the window’s elements and attach them as text.', pill('Not granted', None, 'amber') + btn('Open System Settings', 'ghost'), 'i-eye')
                + row('Shortcut', 'Press both Shift keys', keys('⇧', '⇧'), 'i-keyboard') + row('Sound', 'Shutter', '<span class="sel">Shutter%s</span>' % svg('i-down'), 'i-wave'))
    add('snapshot-setup-mac', 'Snap Shot: setup on macOS', F(
        'snapshot-setup-mac', 'Snap Shot: setup on macOS',
        'The setup dialog (H34, macOS part) opens the first time Snap Shot is turned on, and from Settings › Set up. It lists what macOS must allow and the two choices that are Orbyn’s own. Screen Recording is required; Accessibility is optional and only adds element text. Snap Shots aren’t available on Linux, so this dialog does not exist there.',
        overlay=setup_dialog('Set up Snap Shot', 'Snap Shot captures a window and adds it to your draft. Orbyn needs two permissions from macOS.', mac_rows, btn('Not now', 'ghost') + btn('Done', 'btn'))))

    mac_denied = (row('Screen Recording', 'Not granted. Capture does not work until it is allowed. macOS needs Orbyn to restart after you allow it.', pill('Not granted', None, 'amber') + btn('Open System Settings', 'btn'), 'i-scan')
                  + row('Accessibility', 'Optional.', pill('Not granted', None, 'amber') + btn('Open System Settings', 'ghost'), 'i-eye')
                  + '<div class="banner" style="margin:6px 0">%s<div>After you allow Screen Recording, macOS may ask to quit and reopen Orbyn.</div></div>' % svg('i-info'))
    add('snapshot-setup-denied', 'Snap Shot: permission not granted', F(
        'snapshot-setup-denied', 'Snap Shot: Screen Recording not granted',
        'If Screen Recording is not granted the dialog says capture does not work yet and makes Open System Settings the primary action. Orbyn re-checks when the window gets focus again, so the row turns Granted without a manual refresh. Amber here marks something the person must do.',
        overlay=setup_dialog('Set up Snap Shot', 'Snap Shot cannot capture windows until macOS allows it.', mac_denied, btn('Done', 'btn'))))

    win_rows = (row('Permission', 'Windows needs no permission grant for Snap Shot.', chip('', 'Not verified'), 'i-shield')
                + row('Capture border', 'Windows draws a border around the window while it is captured. Orbyn cannot hide it.', chip('', 'Not verified'), 'i-scan')
                + row('Shortcut', 'Press both Shift keys', keys('⇧', '⇧'), 'i-keyboard') + row('Sound', 'Shutter', '<span class="sel">Shutter%s</span>' % svg('i-down'), 'i-wave')
                + row('Accessibility data', 'Read from the window when turned on in Settings.', chip('', 'Not verified'), 'i-eye'))
    add('snapshot-setup-windows', 'Snap Shot: setup on Windows', F(
        'snapshot-setup-windows', 'Snap Shot: setup on Windows',
        'On Windows no permission needs to be granted, but Windows shows a border around the window while it is captured, and the dialog says so. The whole Windows setup is marked Not verified: it has not been observed on a Windows machine, so each row states what is expected and no more.',
        overlay=setup_dialog('Set up Snap Shot', 'Snap Shot captures a window and adds it to your draft.', win_rows, btn('Done', 'btn'))))

    # ---- K49 settings: a Snap Shot group on General: desktop app
    snap_group = ('<div class="grp" style="padding:18px 0 4px">Snap Shot</div>'
                  + srow('Shortcut', 'Press this to capture a window.', keys('⇧', '⇧') + btn('Change', 'ghost'))
                  + srow('Sound', 'Played when a window is captured.', '<span class="sel">Shutter%s</span>%s' % (svg('i-down'), btn('Play', 'ghost')))
                  + srow('Flash', 'Flash the screen once when a window is captured.', toggle(True))
                  + srow('Animations', 'Animate the capture into the draft. Off with Reduce motion.', toggle(True))
                  + srow('Include accessibility data', 'Attach the window’s elements as text. Needs the Accessibility permission.', toggle(True))
                  + srow('Set up', 'Check permissions and the shortcut.', btn('Set up Snap Shot…', 'ghost')))

    def desktop_page(group):
        return ('<div class="ph"><h3 style="font-size:18px">General</h3></div><div class="pad" style="gap:0px"><div class="scope"><svg class="ic sm"><use href="#i-info"/></svg>Desktop app · applies to this computer</div>'
                + srow('Command line tool', 'Not installed. Installs orbyn into /usr/local/bin.', btn('Install', 'btn'))
                + srow('Accessibility', 'Granted by macOS', pill('Granted', 'i-check')) + srow('Screen Recording', 'Granted by macOS', pill('Granted', 'i-check'))
                + group + '</div>')

    add('snapshot-settings', 'Snap Shot: settings', settings_frame(
        s, 'snapshot-settings', 'Settings · General: Snap Shot',
        'Snap Shot settings (K49) are a group on General › Desktop app, so they appear only in the desktop app and apply to this computer. Shortcut (both Shift keys by default), Sound, Flash, Animations, Include accessibility data and a button that reopens the setup dialog. Each setting is read by the capture code; none is drawn for something that does nothing.',
        desktop_page(snap_group)))

    rec_group = snap_group.replace(keys('⇧', '⇧') + btn('Change', 'ghost'), keys('⇧', '⇧', rec=True) + '<span class="t3" style="font-size:12px">Press the new shortcut</span>' + btn('Cancel', 'ghost'))
    add('snapshot-settings-shortcut', 'Snap Shot: recording a shortcut', settings_frame(
        s, 'snapshot-settings-shortcut', 'Settings · General: Snap Shot, choosing a shortcut',
        'Change starts recording: the keys have a ring and the row says “Press the new shortcut”. Both Shift keys together, any key with a modifier, or a single function key work. Escape cancels; Return with no keys restores the default. The new shortcut applies when it is accepted.',
        desktop_page(rec_group)))

    conf_group = snap_group.replace(keys('⇧', '⇧') + btn('Change', 'ghost'), keys('⌘', '⇧', '4') + btn('Change', 'ghost')).replace(
        srow('Sound', 'Played', 'Played'), srow('Sound', 'Played', 'Played'))
    conf_group = conf_group.replace('<div class="srow"><div class="lab2"><b>Sound</b>', '<div class="banner err" style="margin:6px 0">%s<div>⌘⇧4 is already used by macOS for screenshots. Choose another shortcut.</div></div><div class="srow"><div class="lab2"><b>Sound</b>' % svg('i-alert'), 1)
    add('snapshot-settings-conflict', 'Snap Shot: shortcut conflict', settings_frame(
        s, 'snapshot-settings-conflict', 'Settings · General: Snap Shot, shortcut conflict',
        'A shortcut that the system or another Orbyn action already uses is refused with the name of what uses it. The old shortcut stays. Red because the choice failed.',
        desktop_page(conf_group)))

    lin = ('<div class="ph"><h3 style="font-size:18px">General</h3></div><div class="pad" style="gap:0px"><div class="scope"><svg class="ic sm"><use href="#i-info"/></svg>Desktop app · applies to this computer</div>'
           + srow('Command line tool', 'Not installed. Installs orbyn into ~/.local/bin.', btn('Install', 'btn'))
           + srow('Snap Shot', 'Snap Shots aren’t available on Linux.', ''))
    add('snapshot-settings-linux', 'Snap Shot: on Linux', settings_frame(
        s, 'snapshot-settings-linux', 'Settings · General: Snap Shot on Linux',
        'Linux is excluded from Snap Shot (H34): desktops there need a different capture path for each, which is not built and not planned for the beta. The group collapses to one row that says Snap Shots aren’t available on Linux, with no Planned label and no controls, so nobody looks for a setting that does nothing.',
        lin))

    add('snapshot-narrow', 'Snap Shot: narrow window', F(
        'snapshot-narrow', 'Snap Shot: narrow window',
        'In a 640 px window the attachment chip shows the thumbnail and one line, and the details open as a sheet over the composer.',
        ecomp=with_chip(B.ecomp, snap_chip(win='Acme', meta='14:32')), narrow=True))

    # ================================================================ Preview more menu (H35)
    def browser_panel(menu_on=False, zoom=None, moved=False, w=None, tabs=None):
        sec = section_of(s, 'panel-browser')
        pb = pick(sec, '<div class="pbody">')
        more = '<span class="icb%s" role="button" aria-haspopup="menu" aria-label="More" title="More">%s</span>' % (' on' if menu_on else '', svg('i-more'))
        pb = pb.replace('<svg class="ic sm"><use href="#i-down"/></svg></span></div><div class="site">', '<svg class="ic sm"><use href="#i-down"/></svg></span>' + more + '</div><div class="site">', 1)
        if zoom:
            pb = pb.replace('<span class="mono">localhost:5173/login?next=/settings</span>', '<span class="mono">localhost:5173/login?next=/settings</span><span class="pillx" style="margin-left:auto">%s</span>' % zoom, 1)
        pb = pb.replace('<div class="pbody">', '<div class="pbody x2-pbody">', 1)
        if w and w < 380:
            pb = pb.replace(PILL, '')
        return panel(strip(tabs or [('Changes', 'i-diff'), ('Browser', 'i-globe')], 'Browser'), pb, phd('Browser'), width=w)

    MORE = [('i-refresh', 'Hard reload', '', '⌘⇧R'), ('i-share', 'Open in a separate window', '', ''), ('i-panel', 'Move to the other panel', '', ''), '-',
            ('i-phone', 'Device toolbar', '', '✓'), ('i-sun', 'Appearance', '', '›'), ('i-eye', 'Zoom', '', '100%'), '-', ('i-trash', 'Clear cookies…', '', ''), ('i-trash', 'Clear cache…', '', '')]
    MORE_NOTE = ('Hard reload, Open in a separate window, Move to the other panel, Device toolbar, Appearance, Zoom, Clear cookies and Clear cache are the menu’s items (H35). '
                 'Open DevTools is not in it: a previewed page is streamed as pictures, so DevTools cannot inspect it; the parity list records that as not doable.')
    add('preview-more-menu', 'Preview: the more menu', F(
        'preview-more-menu', 'Preview: the more menu',
        'The ⋯ button at the end of the address row opens the Preview’s menu. ' + MORE_NOTE,
        browser_panel(True, w=None), menu(MORE, 'right:14px;top:160px;width:250px', 'Preview menu'), panel_on=True))

    sub = ('<div class="pb-sub" role="menu" aria-label="Appearance" style="right:270px;top:290px"><div class="mi" role="menuitem">Light</div><div class="mi" role="menuitem">Dark</div>'
           '<div class="mi on" role="menuitem">%sSystem</div></div>' % svg('i-check'))
    add('preview-more-appearance', 'Preview: appearance', F(
        'preview-more-appearance', 'Preview: appearance',
        'Appearance sets the page’s preferred colour scheme (prefers-color-scheme) to Light, Dark or the system’s, for this tab only. The page reloads its styles at once; the setting is kept with the tab.',
        browser_panel(True), menu(MORE, 'right:14px;top:160px;width:250px', 'Preview menu') + sub, panel_on=True))

    zm = ('<div class="pb-sub" role="group" aria-label="Zoom" style="right:270px;top:322px;width:200px;flex-direction:row;align-items:center;justify-content:space-between;padding:6px 8px">'
          '<span class="pb-zoom"><span role="button" aria-label="Zoom out">%s</span><span class="v">125%%</span><span role="button" aria-label="Zoom in">%s</span></span>%s</div>' % (svg('i-minus'), svg('i-plus'), btn('Reset', 'ghost', None, 'height:26px')))
    add('preview-more-zoom', 'Preview: zoom', F(
        'preview-more-zoom', 'Preview: zoom',
        'Zoom shows the current level with − and +; Reset returns to 100%. Steps are 25% from 50% to 300%. The level shows as a pill in the address row while it is not 100%, and is kept per page address. ⌘+ , ⌘− and ⌘0 do the same while the Preview has focus.',
        browser_panel(True, zoom='125%'), menu(MORE, 'right:14px;top:160px;width:250px', 'Preview menu') + zm, panel_on=True))

    cfm = ('<div class="pb-scrim" style="background:color-mix(in srgb,var(--t1) 14%%,transparent)"></div>'
           '<div class="dlg" role="dialog" aria-label="Clear cookies" style="position:absolute;left:50%%;top:50%%;transform:translate(-50%%,-50%%);width:400px;z-index:7">'
           '<h3 style="margin:0;font-size:16px;font-weight:600">Clear cookies for this preview?</h3>'
           '<p style="margin:0;font-size:12.5px;color:var(--t3);line-height:1.5">The page signs out and forgets what it stored in this browser profile. Other profiles and your own browser are not touched. The page reloads.</p>'
           '<div style="display:flex;gap:8px;justify-content:flex-end">%s%s</div></div>' % (btn('Cancel', 'ghost'), btn('Clear cookies', 'btn')))
    add('preview-more-clear-confirm', 'Preview: clear cookies', F(
        'preview-more-clear-confirm', 'Preview: clear cookies, confirm',
        'Clear cookies and Clear cache each ask once, name the profile they affect and say what happens (sign-out, reload). Clear cache has the same dialog with “Clear cache for this preview?” and says the page reloads without stored files. Neither touches the person’s own browser.',
        browser_panel(), cfm, panel_on=True))

    done = ('<div class="pb-toast">%s<span>Cookies cleared · the page reloaded</span></div>' % svg('i-check'))
    add('preview-more-clear-done', 'Preview: cleared', F(
        'preview-more-clear-done', 'Preview: cleared',
        'After clearing, a toast says what was cleared and that the page reloaded. If the clear fails the toast is red with the reason and Try again, and nothing is reloaded.',
        browser_panel(), done, panel_on=True))

    two = ('<div style="display:flex;min-height:0">%s%s</div>'
           % (panel(strip([('Changes', 'i-diff')], 'Changes'), body_changes(), phd('Changes'), width=320),
              panel(strip([('Browser', 'i-globe')], 'Browser'), pick(section_of(s, 'panel-browser'), '<div class="pbody">').replace(PILL, '').replace('<div class="pbody">', '<div class="pbody x2-pbody">', 1), phd('Browser', '<span class="t3" style="margin-left:8px">Moved here</span>'), width=320)))
    t = frame(B, 'preview-more-moved', 'Preview: moved to the other panel', 'Move to the other panel puts the live tab, with its page, scroll and recording, into the other panel next to the current one, using the two-panel layout of the side panel; the thread narrows to make room and the tab keeps running. The same item in the other panel moves it back, under the same name. The tab is never reloaded by the move, and closing the other panel returns the tab.',
              SIDE, '', '', ph=re.sub(r'<span class="sub">.*?</span></span>', '', ph_variant(B.ph, False, True), count=1, flags=re.S), tl=B.tl, ecomp=B.ecomp)
    t = narrowize(t, 1160, 700)
    t = t.replace('</main></div></div></div></section>', two + '</main></div></div></div></section>', 1)
    add('preview-more-moved', 'Preview: moved to the other panel', t)

    win2 = ('<div class="pb-win2" style="right:auto;left:250px;top:120px"><div class="pb-fh">%s<b style="font-weight:500">localhost:5173</b><span class="pb-sp"></span><span class="icb" aria-label="Move back" title="Move back to the panel">%s</span></div>'
            '<div class="pb-site" style="margin:10px"><div style="height:34px;display:flex;align-items:center;gap:8px;padding:0 12px;background:var(--main);border-bottom:1px solid var(--line)"><b style="font-weight:500;font-size:12px">Acme</b><span class="t3" style="font-size:11.5px;margin-left:auto">Sign in</span></div>'
            '<div style="flex:1;display:grid;place-items:center"><div style="width:200px;display:flex;flex-direction:column;gap:8px"><span class="field" style="height:30px">Email</span><span class="field" style="height:30px">Password</span><span class="btn" style="justify-content:center">Sign in</span></div></div></div></div>'
            % (svg('i-globe'), svg('i-panel')))
    add('preview-more-window', 'Preview: in a separate window', F(
        'preview-more-window', 'Preview: in a separate window',
        'Open in a separate window moves the live tab into its own desktop window without recreating it; the panel keeps a placeholder tab that says “Open in a window” with Bring back. Closing the window returns the tab. This is a desktop-only item: in the web app it is not shown.',
        panel(strip([('Changes', 'i-diff'), ('Browser', 'i-globe')], 'Browser'),
              '<div class="x2empty">%s<h4>Open in a window</h4><span>localhost:5173 is open in its own window.</span><div class="x2chips"><span class="btn">Bring back</span><span class="ghost">Focus window</span></div></div>' % svg('i-share', 'ic big'), phd('Browser')),
        win2, panel_on=True))

    add('preview-more-narrow', 'Preview: more menu, narrow', F(
        'preview-more-narrow', 'Preview: the more menu in a narrow panel',
        'In a 320 px panel the menu is 230 px wide and anchors to the button’s right edge; Zoom and Appearance open under their row instead of beside it.',
        browser_panel(True, w=320), menu(MORE, 'right:14px;top:160px;width:230px', 'Preview menu'), panel_on=True))
    return out
