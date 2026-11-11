"""Part B, device panel frames (device-*). build(B, s) -> list of (id, nav label, html)."""
import re
from parity_b_lib import *  # noqa: F401,F403
from shell2_frames import body_changes

DEVS = 'device-'
TABS = [('Changes', 'i-diff'), ('iPhone 16', 'i-phone')]


def ask(label, q, why, acts):
    return ('<div class="ask"><div style="display:flex;flex-direction:column;gap:3px"><span class="lab"><span class="dot amber"></span>%s</span>'
            '<span class="q">%s</span><span class="why">%s</span></div><div class="acts" style="flex-wrap:wrap;justify-content:flex-end">%s</div></div>'
            % (label, q, why, acts))


def narrowize(t, width=800, height=700):
    t = t.replace('<div class="app uni has-side">', '<div class="app uni has-side collapsed" style="width:%dpx;height:%dpx">' % (width, height), 1)
    t = t.replace('aria-label="Hide sidebar"', 'aria-label="Show sidebar"', 1)
    a = t.index('<aside class="side')
    b = t.index('</aside>', a) + 8
    t = t[:a] + t[b:]
    t = re.sub(r'<div class="ebody" style="grid-template-columns:\d+px minmax\(0,1fr\)">', '<div class="ebody" style="grid-template-columns:minmax(0,1fr)">', t, count=1)
    return t


def build(B, s):
    out = []
    add = lambda sid, label, html: out.append((sid, label, html))
    SIDE = left_bar(project_tree(files_rows(), True))

    def P(body, tabs=TABS, active='iPhone 16', hdr=None, w=None, plus_on=False, name=None):
        return panel(strip(tabs, active, plus_on=plus_on), body, hdr if hdr is not None else phd(name or active), width=w)

    def F(sid, title, desc, pnl, overlay='', tl=DEV_TL, narrow=False, details_on=False, width=None, height=None, panel_on=True):
        ph = ph_variant(B.ph, details_on, panel_on)
        if narrow:
            ph = re.sub(r'<span class="sub">.*?</span></span>', '', ph, count=1, flags=re.S)
        t = frame(B, sid, title, desc, SIDE, pnl, overlay, ph=ph, tl=tl, ecomp=B.ecomp, width=width, height=height)
        return narrowize(t) if narrow else t

    run = lambda **k: dev_body(dev_bar(**k.pop('bar', {})), stage(screen(**k.pop('scr', {})), rail(**k.pop('rl', {}))), k.pop('foot', ''))

    # ---------------------------------------------------------------- launcher
    LAUNCH = [('i-diff', 'Changes', '', '⌘⇧G'), ('i-globe', 'Browser', '', '⌘⇧B'), ('i-phone', 'Device', '', '⌘⇧D'), ('i-activity', 'Activity', '', ''),
              ('i-side', 'Side chat', '', ''), ('i-chat', 'Review and comments', '', ''), ('i-plug', 'Tools', '', ''), ('i-users', 'Crew views', '', '›'),
              '-', ('i-doc', 'Open file…', '', '⌘P')]
    changes_stub = ('<div class="x2empty"><span>Changes</span></div>')
    add('device-launcher', 'Device: the + launcher entry', F(
        'device-launcher', 'Device: the + launcher entry',
        'Device sits beside Browser in the + launcher. Choosing it opens a Device tab. Until the tools are set up the tab opens the setup hub (next frames); afterwards it opens the last device. Devices work in the desktop app and in the local web app, wherever the computer that runs Orbyn’s service has the toolchain (Xcode for iOS, the Android tools for Android). Where it does not, the entry is shown disabled with the reason (next frame). A phone is excluded: the entry is not shown there. Today this entry is the disabled one in the parity list (H20).',
        panel(strip([('Changes', 'i-diff')], 'Changes', plus_on=True), body_changes(), phd('Changes')),
        menu(LAUNCH, 'right:100px;top:78px;width:230px', 'Open a tab')))

    m_dis = menu(LAUNCH, 'right:100px;top:78px;width:260px', 'Open a tab')
    m_dis = re.sub(r'<div class="mi" role="menuitem" tabindex="0">(<svg[^>]*><use href="#i-phone"/></svg>)Device<span class="k">[^<]*</span></div>',
                   lambda m: ('<div class="mi" role="menuitem" aria-disabled="true" style="opacity:.55;cursor:default">%sDevice</div>'
                              '<div class="mi" style="margin-top:-8px;padding-top:0;height:auto;color:var(--t3);font-size:11.5px;line-height:1.4;cursor:default;white-space:normal;align-items:flex-start">'
                              '<span style="width:14px;flex:none"></span><span>Needs Xcode or the Android tools on the computer that runs Orbyn’s service. This one has neither.</span></div>' % m.group(1)), m_dis, count=1)
    assert 'aria-disabled="true"' in m_dis
    add('device-launcher-disabled', 'Device: the entry where there is no toolchain', F(
        'device-launcher-disabled', 'Device: the entry where the toolchain is missing',
        'Where the computer that runs Orbyn’s service has neither Xcode nor the Android tools, Device stays in the + launcher but is disabled, with the reason under it in plain words. It is not hidden, so nobody looks for it. Choosing it does nothing; the reason names what to install, and the setup hub (reached from the Details popover’s Tools row) lists the steps. A phone does not show the entry at all.',
        panel(strip([('Changes', 'i-diff')], 'Changes', plus_on=True), body_changes(), phd('Changes')), m_dis))

    # ---------------------------------------------------------------- setup hub (H21)
    foot_btn = lambda *b: foot(*b)
    s1 = pbody(steps_head(1, ['Platform', 'Tools', 'Agent access']),
               h4('Choose a platform', 'Devices run on the computer that runs Orbyn’s service, this Mac. You can add the other platform later.'),
               '<div class="pb-cards">'
               '<div class="pb-card on">%s<b>iOS Simulator</b><small>iPhone and iPad simulators from Xcode. Needs a Mac.</small>%s</div>'
               '<div class="pb-card">%s<b>Android Emulator</b><small>Pixel and other virtual devices from the Android SDK.</small></div></div>'
               % (svg('i-phone', 'ic lg'), chip('ok', 'Available on this Mac'), svg('i-phone', 'ic lg')))
    add('device-setup-hub', 'Device: setup, platform (step 1 of 3)', F(
        'device-setup-hub', 'Device: setup, platform (step 1 of 3)',
        'The setup hub is three steps: Platform, Tools, Agent access. The Device tab shows it the first time and whenever a tool is missing. Step 1 picks the platform; a platform this computer cannot run is dimmed with the reason (the next frame). Nothing is started until the person continues, and Orbyn installs no toolchain: step 2 checks what is there and shows the vendor’s steps for what is not.',
        P(dev_body('', s1, foot_btn('<span class="pb-sp"></span>', btn('Continue', 'btn'))), tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    s1w = pbody(steps_head(1, ['Platform', 'Tools', 'Agent access']),
                h4('Choose a platform'),
                '<div class="pb-cards">'
                '<div class="pb-card off">%s<b>iOS Simulator</b><small>Needs a Mac with Xcode. This computer runs Windows.</small></div>'
                '<div class="pb-card on">%s<b>Android Emulator</b><small>Pixel and other virtual devices from the Android SDK.</small>%s</div></div>'
                % (svg('i-phone', 'ic lg'), svg('i-phone', 'ic lg'), chip('ok', 'Available')))
    add('device-setup-platform-windows', 'Device: setup, platform not available', F(
        'device-setup-platform-windows', 'Device: setup, a platform this computer cannot run',
        'On Windows or Linux the iOS card is dimmed and says why, and cannot be selected. The Android card is selected for the person. Nothing is hidden, so the person sees what would be possible elsewhere.',
        P(dev_body('', s1w, foot_btn('<span class="pb-sp"></span>', btn('Continue', 'btn'))), tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    def tool_row(name, small, right, icon='i-wrench'):
        return row(name, small, right, icon)

    s2 = pbody(steps_head(2, ['Platform', 'Tools', 'Agent access']),
               h4('Tools for the iOS Simulator', 'Orbyn checks what is installed. Required tools must be ready before a device can start.'),
               tool_row('Xcode command line tools', 'Version 16.2 · found at /Library/Developer', chip('ok', 'Ready')),
               tool_row('iOS Simulator runtime', 'iOS 18.2 · 7.9 GB', chip('ok', 'Ready')),
               tool_row('agent-device', 'Lets an agent tap, type and read the screen. Optional; installs into Orbyn’s own folder.', btn('Install', 'ghost')))
    add('device-setup-tools-ios', 'Device: setup, tools for iOS (step 2 of 3)', F(
        'device-setup-tools-ios', 'Device: setup, tools for iOS (step 2 of 3)',
        'Each tool is a row with its found version and a state: Ready, Missing (with the vendor’s steps) or Needs an update. Orbyn installs no toolchain: Xcode and its runtimes come from Apple, so a missing row shows the steps and a link. Required tools block Continue. agent-device, Orbyn’s own helper, is optional until step 3 and is the one thing Orbyn installs, into its own folder.',
        P(dev_body('', s2, foot_btn('%s' % '<span class="t3">2 of 3 ready · agent-device is optional</span>', '<span class="pb-sp"></span>', btn('Back', 'ghost'), btn('Continue', 'btn'))),
          tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    s2a = pbody(steps_head(2, ['Platform', 'Tools', 'Agent access']),
                h4('Tools for the Android Emulator'),
                tool_row('Platform tools (adb)', 'Not found on this computer', chip('', 'Missing') + btn('Show steps', 'ghost')),
                tool_row('Android Emulator', 'Not found on this computer', chip('', 'Missing') + btn('Show steps', 'ghost')),
                tool_row('System image: Pixel 8, Android 15', 'Not found on this computer', chip('', 'Missing') + btn('Show steps', 'ghost')),
                '<div class="pb-snap pbwrap">%s<div class="pbtx"><b>Steps from the Android developers (example)</b><small>Install with Android Studio’s SDK Manager, or run: sdkmanager "platform-tools" "emulator" "system-images;android-35;google_apis;arm64-v8a"</small></div>%s</div>'
                % (svg('i-term'), btn('Copy', 'ghost')))
    add('device-setup-tools-android', 'Device: setup, tools for Android', F(
        'device-setup-tools-android', 'Device: setup, tools for Android (nothing installed yet)',
        'With nothing installed every required row says Missing and offers Show steps, which opens the vendor’s own instructions with their domain. Orbyn downloads and installs none of these tools. The command can be copied and run in a terminal; Orbyn checks again when the window is focused, or on Check again. The exact commands are examples that Engineering confirms against the Android tools.',
        P(dev_body('', s2a, foot_btn('<span class="t3">0 of 3 ready</span>', '<span class="pb-sp"></span>', btn('Back', 'ghost'), btn('Check again', 'ghost'))),
          tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    s2i = pbody(steps_head(2, ['Platform', 'Tools', 'Agent access']),
                h4('Installing agent-device', 'Orbyn’s own helper. It goes into Orbyn’s folder and nothing else on this computer changes.'),
                row('Xcode command line tools', '16.2', chip('ok', 'Ready'), 'i-wrench'),
                row('iOS Simulator runtime', 'iOS 18.2', chip('ok', 'Ready'), 'i-wrench'),
                row('agent-device', '212 of 340 KB', progress(62), 'i-wrench'),
                '<div class="pb-log"><span>$ orbyn install agent-device</span><span><b>[=====     ]</b> 62% Downloading agent-device-0.9.3.tgz</span></div>')
    add('device-setup-installing', 'Device: setup, installing agent-device', F(
        'device-setup-installing', 'Device: setup, installing agent-device',
        'The one thing Orbyn installs is its own helper, agent-device, into Orbyn’s own folder; Xcode, runtimes and the Android tools are never installed by Orbyn. The running row shows a progress bar and the size; the log is the real command output, selectable, and can be collapsed. Leaving the tab does not stop the install; there is no Cancel on a running install (it cannot be stopped safely).',
        P(dev_body('', s2i, foot_btn('<span class="t3">2 of 3 ready</span>', '<span class="pb-sp"></span>', btn('Back', 'ghost'), '<span class="btn" style="opacity:.5">Continue</span>')),
          tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    s2f = pbody(steps_head(2, ['Platform', 'Tools', 'Agent access']),
                h4('Installing agent-device'),
                row('Xcode command line tools', '16.2', chip('ok', 'Ready'), 'i-wrench'),
                row('iOS Simulator runtime', 'iOS 18.2', chip('ok', 'Ready'), 'i-wrench'),
                row('agent-device', 'Could not download. The connection dropped at 212 KB.', chip('err', 'Failed') + btn('Try again', 'ghost'), 'i-wrench'),
                '<div class="pb-log"><span>$ orbyn install agent-device</span><span class="bad">Error: Connection reset (ECONNRESET)</span></div>')
    add('device-setup-failed', 'Device: setup, an install failed', F(
        'device-setup-failed', 'Device: setup, agent-device could not be installed',
        'A failed install keeps the rows before it Ready, says what failed in plain words, shows the real error line in the log, and offers Try again. agent-device is optional, so Continue stays available and agents simply cannot use devices until it is installed. Red is used only on the failed row’s chip and the log line.',
        P(dev_body('', s2f, foot_btn('<span class="t3">2 of 3 ready</span>', '<span class="pb-sp"></span>', btn('Copy log', 'ghost'), btn('Back', 'ghost'), btn('Continue', 'btn'))),
          tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    s3 = pbody(steps_head(3, ['Platform', 'Tools', 'Agent access']),
               h4('Agent access', 'Decide whether agents can use devices. This is off until you turn it on. Off means agents cannot use devices at all. You can change it any time in this tab’s menu.'),
               row('Let agents use devices', 'Agents can open a device, tap, type and take screenshots. They cannot install apps or change device settings without asking.', toggle(False), 'i-agent'),
               '<div class="pb-snap pbwrap">%s<div class="pbtx"><b>You can always take over</b><small>Touching the device pauses the agent until you hand it back.</small></div></div>' % svg('i-cursor'))
    add('device-setup-access', 'Device: setup, agent access (step 3 of 3)', F(
        'device-setup-access', 'Device: setup, agent access (step 3 of 3)',
        'The permission toggle (H27): it starts off, and Off means agents cannot use devices at all. When it is on, each request from an agent asks for Allow once, Allow for this thread or Deny (see Agent device permission). In Autopilot Full the lead may answer those requests, but only after the person has turned this on. The agent-device helper from step 2 is what an agent drives; without it this step says “agent-device is not installed” and stays off.',
        P(dev_body('', s3, foot_btn('<span class="pb-sp"></span>', btn('Back', 'ghost'), btn('Finish', 'btn'))),
          tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    sd = pbody(h4('Devices are ready', 'iOS Simulator is set up on this Mac.'),
               row('Xcode command line tools', '16.2', chip('ok', 'Ready'), 'i-wrench'),
               row('iOS Simulator runtime', 'iOS 18.2', chip('ok', 'Ready'), 'i-wrench'),
               row('Agent access', 'Off. Agents cannot use devices.', btn('Change', 'ghost'), 'i-agent'),
               '<div style="display:flex;gap:8px;margin-top:4px">%s</div>' % btn('Open iPhone 16', 'btn', 'i-play'))
    add('device-setup-done', 'Device: setup done', F(
        'device-setup-done', 'Device: setup finished',
        'When every required tool is Ready the hub becomes a short summary with one action: open the last device (or pick one). The summary is also what the tab menu › Setup reopens, so a tool can be fixed later without losing the open device.',
        P(dev_body('', sd), tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    # ---------------------------------------------------------------- tool versions (H31, N11)
    def ver_row(n, cur, latest, state):
        return row(n, 'Installed %s%s' % (cur, (' · latest %s' % latest) if latest else ''), state, 'i-wrench')

    tv = pbody(h4('Tool versions', 'Checked when the Device tab opens and once a day. Orbyn compares each tool with the version it was tested with.'),
               ver_row('Xcode command line tools', '16.2', '', chip('ok', 'Up to date')),
               ver_row('iOS Simulator runtime', 'iOS 18.2', 'iOS 18.4', chip('info', 'Update available') + btn('Update', 'ghost')),
               ver_row('agent-device', '0.9.3', '0.9.3', chip('ok', 'Up to date')))
    add('device-tool-versions', 'Device: tool versions', F(
        'device-tool-versions', 'Device: tool versions',
        'The version check (H31) lists each tool with what is installed and the latest tested version. A row with an update shows Update, which opens the vendor’s steps with a link and its domain (next frames). Orbyn does not download or install toolchains and has no auto install in the beta. Versions are checked when the Device tab opens and once a day. The agent-visible form of this list is the device tools in Tools (N11): device_list, device_open, device_screenshot and device_close.',
        P(dev_body('', tv, foot_btn('<span class="t3">Checked 14:02</span>', '<span class="pb-sp"></span>', btn('Check now', 'ghost', 'i-refresh'))),
          tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    tvc = pbody(h4('Tool versions'), row('Xcode command line tools', 'Checking…', '<i class="spin" aria-label="Checking"></i>', 'i-wrench'),
                row('iOS Simulator runtime', 'Checking…', '<i class="spin" aria-label="Checking"></i>', 'i-wrench'),
                row('agent-device', 'Checking…', '<i class="spin" aria-label="Checking"></i>', 'i-wrench'))
    add('device-tool-versions-checking', 'Device: tool versions, checking', F(
        'device-tool-versions-checking', 'Device: tool versions, checking',
        'Labels stay; versions load. A check that takes longer than 400 ms shows the spinner in each row; before that nothing changes.',
        P(dev_body('', tvc, foot_btn('<span class="t3">Checking…</span>', '<span class="pb-sp"></span>', '<span class="btn" style="opacity:.5">Check now</span>')),
          tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    tvo = pbody(banner('', 'i-cloudoff', 'Could not check for updates. You are offline, so these are the versions found on this computer.', ''),
                ver_row('Xcode command line tools', '16.2', '', chip('', 'Not checked')),
                ver_row('iOS Simulator runtime', 'iOS 18.2', '', chip('', 'Not checked')),
                ver_row('agent-device', '0.9.3', '', chip('', 'Not checked')))
    add('device-tool-versions-offline', 'Device: tool versions, offline', F(
        'device-tool-versions-offline', 'Device: tool versions, offline',
        'Offline, the installed versions still show and every state says Not checked; Update is hidden. Nothing is marked outdated without a check.',
        P(dev_body('', tvo, foot_btn('<span class="t3">Last checked yesterday 14:02</span>', '<span class="pb-sp"></span>', btn('Check now', 'ghost', 'i-refresh'))),
          tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    tvu = pbody(banner('', 'i-alert', 'The iOS Simulator runtime is older than the version Orbyn was tested with. Devices still start; some screens may look different.', ''),
                ver_row('iOS Simulator runtime', 'iOS 17.5', 'iOS 18.4', chip('info', 'Update available') + btn('Update', 'btn')),
                '<div class="pb-snap pbwrap">%s<div class="pbtx"><b>How to update the iOS Simulator runtime (example)</b><small>Open Xcode › Settings › Components, choose iOS 18.4 and select Get. Or run: xcodebuild -downloadPlatform iOS</small></div>%s</div>' % (svg('i-term'), btn('Copy', 'ghost')),
                row('Apple’s instructions', 'developer.apple.com · opens in your browser', btn('Open', 'ghost', 'i-share') + chip('', 'Example'), 'i-globe'),
                '<p class="t3" style="font-size:12px;margin:2px 0">Orbyn does not download or install this. Update it with Xcode, then check again.</p>')
    add('device-tool-versions-steps', 'Device: updating a tool, the vendor’s steps', F(
        'device-tool-versions-steps', 'Device: updating a tool, the vendor’s steps',
        'Update opens the vendor’s steps in the panel: what to do in plain words, the command to copy, and a link to the vendor’s official page with its domain. The exact commands and URLs are examples that Engineering confirms for each tool. Orbyn downloads nothing and shows no progress, because it does not run the update. A tool that is older than the tested version warns but does not block; one that is too old to run blocks the device and says so in the setup hub. Check again re-reads the versions.',
        P(dev_body('', tvu, foot_btn('<span class="t3">Checked 14:02</span>', '<span class="pb-sp"></span>', btn('Check again', 'ghost', 'i-refresh'))),
          tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    # ---------------------------------------------------------------- live device
    add('device-none', 'Device: no device', F(
        'device-none', 'Device: no device yet',
        'Tools are ready but no device exists. The empty state offers the two things that can happen: start one from the list Orbyn found, or create one. Creating a device runs the platform tool and shows its output; Orbyn does not create devices by itself.',
        P(dev_body(dev_bar('No device', '', 'Nothing running', 'idle', more=False), '<div class="x2empty">%s<h4>No device is running</h4><span>Pick one Orbyn found on this computer, or create a new one.</span><div class="x2chips"><span class="btn">Choose a device</span><span class="ghost">Create a device…</span></div></div>' % svg('i-phone', 'ic big')), tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    pick_menu = ('<div class="menu" role="menu" aria-label="Devices" style="left:566px;top:124px;width:310px">'
                 '<div class="mh2">iOS Simulator</div>'
                 '<div class="mi on" role="menuitem">%s<span class="pb-rl"><b>iPhone 16</b></span><span class="k">Running</span></div>'
                 '<div class="mi" role="menuitem">%s<span class="pb-rl"><b>iPhone 16 Pro Max</b></span><span class="k">Shut down</span></div>'
                 '<div class="mi" role="menuitem">%s<span class="pb-rl"><b>iPad Pro 13-inch</b></span><span class="k">Shut down</span></div>'
                 '<div class="msep"></div><div class="mh2">Android Emulator</div>'
                 '<div class="mi" role="menuitem">%s<span class="pb-rl"><b>Pixel 8 · API 35</b></span><span class="k">Shut down</span></div>'
                 '<div class="msep"></div>'
                 '<div class="mi" role="menuitem">%s Create a device…</div><div class="mi" role="menuitem">%s Setup and tools…</div></div>'
                 % (svg('i-phone'), svg('i-phone'), svg('i-phone'), svg('i-phone'), svg('i-plus'), svg('i-gear')))
    add('device-picker', 'Device: choose a device', F(
        'device-picker', 'Device: choose a device',
        'The device menu lists every device the platform tools report, grouped by platform, with its state (Running, Shut down). Choosing a shut down device starts it. Only one device per tab; open another tab for a second device. The list refreshes when the menu opens and says “Looking…” for the first 400 ms.',
        P(run(bar=dict(picker_on=True)), plus_on=False), pick_menu))

    add('device-booting', 'Device: starting', F(
        'device-booting', 'Device: starting',
        'Starting a device takes seconds to a minute. The status chip says Starting with a spinner and the screen area shows the same; the controls are dimmed. After 400 ms the line “Usually 20 seconds” appears; nothing shows for faster starts.',
        P(dev_body(dev_bar(status='Starting…', kind='boot'), stage(screen(kind='boot'), rail(agent=True)), foot('<span>Usually about 20 seconds</span>')))))

    add('device-running', 'Device: running', F(
        'device-running', 'Device: running',
        'The device is shown at its real aspect ratio, scaled to fit, with a control rail beside it. The header has the device, its state, Screenshot, Record and a menu (Shut down, Rename, Setup and tools, Agent access). Screenshot saves to the thread and to the composer as an attachment. The agent’s steps for this device appear in the thread as tool calls.',
        P(run())))

    add('device-frozen', 'Device: not responding', F(
        'device-frozen', 'Device: not responding',
        'If the device stops answering for 10 seconds the screen is replaced by a message that says so, with one action: Restart device. Input is disabled and the agent is told.',
        P(dev_body(dev_bar(status='Not responding', kind='idle'), stage(screen(kind='frozen'), rail(agent=True))))))

    add('device-crashed', 'Device: stopped', F(
        'device-crashed', 'Device: the simulator stopped',
        'If the simulator process exits, the chip is red and the overlay says what happened (exit code and how long ago) with Start it again. Red is used here because it failed; a device the person shut down is not red.',
        P(dev_body(dev_bar(status='Stopped', kind='bad'), stage(screen(kind='crash'), rail(agent=True))))))

    add('device-shutdown', 'Device: shut down', F(
        'device-shutdown', 'Device: shut down',
        'A shut down device shows a quiet screen and one action in the header menu: Start. Closing the tab does not shut the device down; the tab menu has Shut down.',
        P(dev_body(dev_bar(status='Shut down', kind='idle'), stage(screen(kind='off'), rail(agent=True)),
                   foot('<span>The device is not running</span>', '<span class="pb-sp"></span>', btn('Start', 'btn', 'i-play'))))))

    # ---------------------------------------------------------------- input (H23)
    add('device-input-touch', 'Device: touch and buttons', F(
        'device-input-touch', 'Device: touch and buttons',
        'Click is a touch, drag is a swipe, scroll scrolls. A ring shows where the touch is. The rail has Home (iOS) or Back, Home and Recents (Android), Rotate, Power, Type text and Device tools. Each button has a tooltip and the Simulator’s own shortcut (⌘⇧H for Home, ⌘← and ⌘→ for rotate), which work only while the device view has focus; outside it ⌘← and ⌘→ keep their normal meaning in text. ⌘⇧D opens the Device tab. Power locks the screen; a long press shuts the device down after asking.',
        P(run(scr=dict(touch=(100, 160)), rl=dict(active='Home')))))

    add('device-input-text', 'Device: type text', F(
        'device-input-text', 'Device: typing',
        'Type text opens a field under the device. What is typed goes into the focused field on the device, one character at a time, so paste works for long text. Return sends Enter. The device keyboard can also be used by clicking it; the device’s own keyboard shows when a field is focused.',
        P(dev_body(dev_bar(), stage(screen(kb=True, touch=(60, 132)), rail(kb=True)),
                   '<div class="pb-foot"><span class="field" style="flex:1;height:30px;color:var(--t1)">user@example.com</span>%s</div>' % btn('Send', 'btn')))))

    add('device-input-android', 'Device: Android controls', F(
        'device-input-android', 'Device: Android controls',
        'On Android the rail adds Back and Recents next to Home. Hardware keys (volume, power) are on Device tools. Rotating the device rotates the view; the rail stays on the right.',
        P(dev_body(dev_bar('Pixel 8', 'Android 15'), stage(screen(android=True), rail(android=True))), tabs=[('Changes', 'i-diff'), ('Pixel 8', 'i-phone')], active='Pixel 8')))

    # ---------------------------------------------------------------- agent driving (H27)
    drive_tl = thread(
        you('Open the sign-in screen on the iPhone simulator and check that the keyboard does not cover the button.'),
        steps(step('i-phone', 'Opened <span class="t2">iPhone 16 · iOS 18.2</span>'), step('i-cursor', 'Tapping <span class="t2">Email</span>', '<i class="spin" aria-label="Working"></i>')))
    add('device-agent-driving', 'Device: an agent is using it', F(
        'device-agent-driving', 'Device: an agent is using it',
        'While an agent drives, the screen shows its cursor and a chip names it (“Claude Code is using this device”). The control rail is dimmed. Touching the screen pauses the agent: the chip changes to “Paused” and Hand back returns control. The agent’s own screenshots and taps are listed in the thread.',
        P(dev_body(dev_bar(), stage(screen(agent=True), rail(agent=True)),
                   '<div class="pb-foot"><i class="spin" aria-label="Working"></i><span>Claude Code is using this device</span><span class="pb-sp"></span>%s</div>' % btn('Take over', 'ghost'))),
        tl=drive_tl))

    tools_tl = thread(
        you('Check how the sign-in screen looks on the iPhone simulator.'),
        steps(step('i-phone', '<span class="t2">device_list</span> <span class="t3">2 devices · iPhone 16 running, Pixel 8 shut down</span>'),
              step('i-phone', '<span class="t2">device_open</span> <span class="t3">iPhone 16 · iOS 18.2 · 3.1 s</span>'),
              step('i-eye', '<span class="t2">device_screenshot</span> <span class="t3">1170 × 2532 · added to the thread</span><a>Open</a>'),
              step('i-stop', '<span class="t2">device_close</span> <span class="t3">Released the device. It keeps running.</span>')),
        '<div class="pb-snap" style="margin-top:8px"><span class="pbth" style="width:64px;height:92px"></span><div class="pbtx"><b>device_screenshot</b><small>iPhone 16 · 14:31:55 · 1170 × 2532</small></div></div>',
        say('The Sign in button sits below the fold on this screen size.'))
    add('device-agent-tools', 'Device: the agent’s device tools', F(
        'device-agent-tools', 'Device: the agent’s device tools in the thread',
        'An agent drives devices through four tools (N11): device_list, device_open, device_screenshot and device_close. Each is one row in the thread, in the same tool-call style as every other tool, with a short result: how many devices, which one opened and how long it took, the picture’s size (the picture is added to the thread and opens in a viewer), and that close only releases the device. A failed call shows the reason on its row in red, for example “iPhone 16 is shut down. Start it from the Device tab.”',
        P(run(), tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device'), tl=tools_tl))

    add('device-agent-paused', 'Device: paused by you', F(
        'device-agent-paused', 'Device: paused because you took over',
        'Touching the device pauses the agent that was driving. The footer says so and offers Hand back. The agent’s next device call waits and the thread shows “Waiting for you to hand the device back”.',
        P(dev_body(dev_bar(), stage(screen(touch=(100, 150)), rail(active='Home')),
                   '<div class="pb-foot">%s<span>Paused. You are in control.</span><span class="pb-sp"></span>%s</div>' % (svg('i-pause'), btn('Hand back', 'btn'))))))

    # ---------------------------------------------------------------- tabs and float (H22)
    t2 = dtabs(['iPhone 16', 'Pixel 8'], 0)
    add('device-tabs', 'Device: several devices', F(
        'device-tabs', 'Device: several devices in tabs',
        'Each device has its own tab inside the Device tab, so an iPhone and a Pixel can be compared. A tab shows the device name and closes without shutting the device down. + opens another device from the picker. The thread header shows how many devices an agent has open.',
        P('<div class="pb-wrap">%s%s%s</div>' % (t2, dev_bar(), stage(screen(), rail())), tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    t2r = dtabs(['iPhone 16', 'Checkout flow'], 1, rename=1)
    add('device-tab-rename', 'Device: rename a tab', F(
        'device-tab-rename', 'Device: renaming a tab',
        'Double click a device tab, or choose Rename in its menu, to rename it inline (Return saves, Escape cancels). The name is Orbyn’s label for this thread only; the device’s own name does not change. Empty names go back to the device name.',
        P('<div class="pb-wrap">%s%s%s</div>' % (t2r, dev_bar('Pixel 8', 'Android 15'), stage(screen(android=True), rail(android=True))), tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    flt = ('<div class="pb-float" style="right:34px;top:96px"><div class="pb-fh">%s<b style="font-weight:500">iPhone 16</b><span class="pb-sp"></span>'
           '<span class="icb" role="button" aria-label="Dock into the panel" title="Dock into the panel">%s</span><span class="icb" role="button" aria-label="Close" title="Close">%s</span></div>'
           '<div class="pb-stage" style="padding:12px 10px">%s</div><span class="pb-grip"></span></div>' % (svg('i-phone'), svg('i-panel'), svg('i-x'), screen()))
    add('device-float', 'Device: floating over the chat', F(
        'device-float', 'Device: floating over the chat',
        'Float lifts the device out of the side panel into a small window over the thread, so it stays in view while the person reads. Drag the title to move it, drag the corner to resize (it keeps the device’s aspect ratio), Dock puts it back in the panel. The thread under it stays usable; the window never covers the composer by default and remembers its place per thread.',
        '', flt, panel_on=False))

    add('device-float-docked-hint', 'Device: float in the tab menu', F(
        'device-float-docked-hint', 'Device: the tab menu',
        'The device tab’s menu holds Float over chat, Rename, Setup and tools, Agent access and Shut down. Float is also the first button in the device header menu.',
        P(run(), tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device'),
        menu([('i-share', 'Float over chat', '', ''), ('i-edit', 'Rename', '', ''), ('i-sliders', 'Device tools', '', ''), '-', ('i-gear', 'Setup and tools…', '', ''), ('i-agent', 'Agent access…', '', ''), '-', ('i-stop', 'Shut down', '', '')],
             'right:14px;top:158px;width:220px', 'Device menu')))

    # ---------------------------------------------------------------- tools drawer (H26)
    def drawer(active, content):
        tabs = [('Appearance', 'i-sun'), ('Text', 'i-text'), ('Accessibility', 'i-eye'), ('Location', 'i-pin'), ('Permissions', 'i-shield'), ('Push', 'i-bell')]
        return ('<div class="pb-drawer" role="region" aria-label="Device tools"><div class="pb-dtabs" role="tablist">%s<span class="pb-sp"></span>'
                '<b class="pb-dn">%s</b><span class="icb" role="button" aria-label="Close tools" style="width:26px;height:26px">%s</span></div><div class="pb-dc">%s%s</div></div>'
                % (''.join('<span class="%s" role="tab" aria-label="%s" title="%s">%s</span>' % ('on' if n == active else '', n, n, svg(i, 'ic sm')) for n, i in tabs), active, svg('i-x'),
                   '<div style="display:flex;align-items:center;gap:8px;margin-bottom:2px">%s<span class="t3" style="font-size:11.5px">Drawn from the parity notes, not checked on a device</span></div>' % chip('', 'Not verified'), content))

    NV = ' Every control in the drawer is labelled Not verified until Engineering checks it against simctl (iOS) and adb (Android); a control a platform cannot do says “Not available on iOS” or “Not available on Android”.'

    def tools_frame(sid, title, desc, active, content, h=220, android=False):
        if android:
            body = dev_body(dev_bar('Pixel 8', 'Android 15'), stage(screen(android=True), rail(active='Tools', android=True)) + drawer(active, content).replace('class="pb-drawer"', 'class="pb-drawer" style="min-height:%dpx"' % h))
            return F(sid, title, desc + NV, P(body, tabs=[('Changes', 'i-diff'), ('Pixel 8', 'i-phone')], active='Pixel 8'))
        body = dev_body(dev_bar(), stage(screen(), rail(active='Tools')) + drawer(active, content).replace('class="pb-drawer"', 'class="pb-drawer" style="min-height:%dpx"' % h))
        return F(sid, title, desc + NV, P(body))

    add('device-tools-appearance', 'Device tools: appearance', tools_frame(
        'device-tools-appearance', 'Device tools: appearance',
        'Device tools open as a drawer over the bottom of the device panel. Appearance sets the device to Light or Dark and the Content size; it changes the simulated device, not Orbyn. Each change applies at once and shows what the device says now.',
        'Appearance',
        row('Appearance', 'The device’s own setting', seg(['Light', 'Dark'], 'Light')) + row('Increase contrast', '', toggle(False)) + row('Reduce motion', '', toggle(False))))

    add('device-tools-text', 'Device tools: text size', tools_frame(
        'device-tools-text', 'Device tools: text size',
        'Text size changes the device’s Dynamic Type or font scale in steps, with the current step named. The device re-lays out at once so wrapping and clipping can be checked.',
        'Text',
        row('Text size', 'Large · step 4 of 12', seg(['−', 'Default', '+'], 'Default')) + row('Bold text', '', toggle(False))))

    add('device-tools-accessibility', 'Device tools: accessibility', tools_frame(
        'device-tools-accessibility', 'Device tools: accessibility',
        'Accessibility shows what the device exposes to assistive tools: a Show elements switch outlines each element with its label and role over the screen, and a list below shows the tree an agent can read. Selecting a row highlights its element.',
        'Accessibility',
        row('Show elements', 'Outline every element the device exposes', toggle(True)) + row('Sign in · Button', 'Label “Sign in”, enabled, 192 × 32', '', 'i-eye') + row('Email · Text field', 'Label “Email”, empty', '', 'i-eye'), h=240))

    add('device-tools-location', 'Device tools: location', tools_frame(
        'device-tools-location', 'Device: location',
        'Location sets a fixed position for the device: pick a place from a short list or type coordinates. “None” turns it off. The device says it is simulated; the person’s real location is never used.',
        'Location',
        row('Place', 'Used by maps and location APIs on the device', '<span class="sel">Berlin, Germany%s</span>' % svg('i-down')) + row('Coordinates', '52.5200, 13.4050', btn('Set', 'ghost'))))

    add('device-tools-permissions', 'Device tools: permissions', tools_frame(
        'device-tools-permissions', 'Device tools: permissions',
        'Permissions lists the app on the device and each permission it asked for (Camera, Location, Notifications, Photos), with Grant, Deny and Reset. Reset makes the app ask again. Agents change these only when Agent access allows it, and each change appears in the thread.',
        'Permissions',
        row('Camera', 'Acme · asked once', seg(['Ask', 'Allow', 'Deny'], 'Ask')) + row('Notifications', 'Acme', seg(['Ask', 'Allow', 'Deny'], 'Allow')) + row('Location', 'Acme', seg(['Ask', 'Allow', 'Deny'], 'Deny')), h=240))

    add('device-tools-push', 'Device tools: push', tools_frame(
        'device-tools-push', 'Device tools: push notification',
        'Push sends a test notification to the app on the device: pick the app, edit the payload (JSON) and Send. Android sends a broadcast. The payload is kept per device. A send that fails shows the platform’s error line under the editor.',
        'Push',
        '<div class="pb-log"><span>{ "aps": { "alert": { "title": "Order shipped", "body": "Arrives Friday" } } }</span></div>'
        '<div style="display:flex;gap:8px;align-items:center;margin-top:4px"><span class="sel">Acme%s</span><span class="pb-sp"></span>%s</div>' % (svg('i-down'), btn('Send', 'btn')), h=250))

    add('device-tools-push-android', 'Device tools: push on Android', tools_frame(
        'device-tools-push-android', 'Device tools: push, not available on Android',
        'On an Android device the Push tab says “Not available on Android” and offers nothing to send: the push test goes through the iOS Simulator’s own tool. The tab stays in the drawer so the person sees why it does nothing, and the rest of the controls keep working.',
        'Push',
        row('Push notification', 'Sending a test notification to the app', chip('', 'Not available on Android'), 'i-bell') + '<div style="display:flex;gap:8px;align-items:center;margin-top:4px"><span class="sel" style="opacity:.55">Acme%s</span><span class="pb-sp"></span><span class="btn" style="opacity:.5">Send</span></div>' % svg('i-down'), h=200, android=True))

    pr = lambda a, b: '<span style="display:flex;flex-direction:column;gap:4px;align-items:flex-end">%s%s</span>' % (chip('', a), chip('', b))
    add('device-tools-platforms', 'Device tools: what each platform can do', F(
        'device-tools-platforms', 'Device tools: what each platform can do',
        'The drawer is the same on both platforms, but a control is drawn per platform and says plainly where a platform cannot do it. Push on Android is the clear case; the others are Not verified until Engineering checks each against simctl and adb. The table is what the drawer’s tabs promise, not a claim that each works.',
        P(dev_body('', pbody(h4('Device tools by platform', 'Not verified means drawn from the parity notes, not yet checked on a device.'),
                             row('Appearance', 'Light and Dark, content size', pr('iOS · Not verified', 'Android · Not verified'), 'i-sun'),
                             row('Text size', 'Dynamic Type or font scale', pr('iOS · Not verified', 'Android · Not verified'), 'i-text'),
                             row('Accessibility', 'Outline elements and read the tree', pr('iOS · Not verified', 'Android · Not verified'), 'i-eye'),
                             row('Location', 'A simulated place', pr('iOS · Not verified', 'Android · Not verified'), 'i-pin'),
                             row('Permissions', 'Grant, deny and reset per app', pr('iOS · Not verified', 'Android · Not verified'), 'i-shield'),
                             row('Push', 'A test notification', pr('iOS · Not verified', 'Not available on Android'), 'i-bell'),
                             row('Hardware keys', 'Back and Recents', pr('Not available on iOS', 'Android · Not verified'), 'i-phone'))),
          tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device')))

    # ---------------------------------------------------------------- agent permission (H27)
    perm = thread(
        you('Open the sign-in screen on the iPhone simulator and check that the keyboard does not cover the button.'),
        ask('Needs you', 'Let <b>Claude Code</b> use the <b>iPhone 16</b> simulator?',
            'It can open the device, tap, type and take screenshots. It cannot install apps without asking again.',
            btn('Deny', 'ghost') + btn('Allow once', 'ghost') + btn('Allow for this thread', 'btn')))
    add('device-agent-permission', 'Device: agent asks to use a device', F(
        'device-agent-permission', 'Device: an agent asks to use a device',
        'Agent access is off by default, and off means agents cannot use devices at all. When it is on, each request from an agent stops and asks. Allow once covers this turn; Allow for this thread covers the thread until it ends or is revoked; Deny tells the agent no and the turn continues without a device. The device does not start until the person allows it. In Autopilot Full the lead may answer these requests, but only after the person has turned Agent access on (next frame).',
        P(run(), tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device'), tl=perm))

    lead_tl = thread(
        you('Open the sign-in screen on the iPhone simulator and check that the keyboard does not cover the button.'),
        steps(step('i-shield', 'Lead allowed <span class="t2">iPhone 16</span> <span class="t3">for this thread · Autopilot Full · Agent access is on</span>'), step('i-phone', 'Opened <span class="t2">iPhone 16 · iOS 18.2</span>')))
    add('device-agent-permission-lead', 'Device: the lead answered the request', F(
        'device-agent-permission-lead', 'Device: the lead answered the request',
        'In Autopilot Full the lead may answer a device request instead of the person, but only after the person has turned Agent access on. The thread shows who answered and under which mode, and the same chip and revoke as a person’s answer. With Agent access off the lead cannot answer: the call fails as in Agent access is off. The decision is in the approval log.',
        P(run(), tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device'), tl=lead_tl))

    granted = F(
        'device-agent-permission-granted', 'Device: access granted',
        'After Allow for this thread the thread header shows a small “Device” chip with a dot while the agent holds the device, and its tooltip says who and until when (“Claude Code · this thread”). Clicking the chip opens the Device tab. The chip is the running-as indicator: it disappears when access ends.',
        P(run(), tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device'), tl=DEV_TL)
    granted = granted.replace('<span class="status">', '<span class="pillx" style="margin-left:6px" title="Claude Code · this thread">%s Device</span><span class="status">' % svg('i-phone'), 1)
    add('device-agent-permission-granted', 'Device: access granted', granted)

    rev_tl = thread(you('Open the sign-in screen on the iPhone simulator.'),
                    steps(step('i-phone', 'Opened <span class="t2">iPhone 16</span>'), step('i-x', '<span class="t2">device_screenshot</span> <span class="t3">Access to devices was turned off</span>')),
                    say('I lost access to the device, so I cannot take a screenshot. Turn access on in the Device tab if you want me to continue.'))
    revoked = F(
        'device-agent-permission-revoked', 'Device: access revoked',
        'Turning Agent access off, or choosing Revoke on the chip, takes effect at once: a running device call stops, the agent is told “Access to devices was turned off”, and the chip goes away. The device itself keeps running for the person.',
        P(run(), tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device'), tl=rev_tl)
    add('device-agent-permission-revoked', 'Device: access revoked', revoked)

    off_tl = thread(you('Open the sign-in screen on the iPhone simulator.'),
                    steps(step('i-x', '<span class="t2">device_open</span> <span class="t3">Agent access is off</span>')),
                    say('Devices are off for agents, so I cannot open the simulator. Turn on Agent access in the Device tab, or open the device yourself and I will read screenshots you attach.'))
    add('device-agent-off', 'Device: agent access is off', F(
        'device-agent-off', 'Device: agent access is off',
        'With Agent access off (the default) a device call fails with a plain message the agent can pass on. Nothing asks and nothing opens. The Device tab is unchanged; the person can still use the device by hand.',
        P(run(), tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device'), tl=off_tl))

    # ---------------------------------------------------------------- narrow
    add('device-narrow-panel', 'Device: narrow panel', F(
        'device-narrow-panel', 'Device: narrow panel (320 px)',
        'At 320 px the device shrinks to fit (never below 150 px wide), the rail moves under the device as a row, and the header drops Screenshot and Record into the ⋯ menu. Setup steps stack their cards in one column.',
        P('<div class="pb-wrap">%s<div class="pb-stage" style="flex-direction:column;align-items:center;gap:8px">%s%s</div></div>' % (
            '<div class="pb-bar"><span class="pb-dsel">%s<b>iPhone 16</b>%s</span><span class="pb-sp"></span>%s<span class="icb">%s</span></div>' % (svg('i-phone'), svg('i-down'), chip('', 'Running'), svg('i-more')),
            screen().replace('class="pb-phone"', 'class="pb-phone" style="width:150px;height:300px;border-radius:24px"'),
            rail().replace('flex-direction:column', '').replace('class="pb-rail"', 'class="pb-rail" style="flex-direction:row"').replace('<span class="pb-rsep"></span>', '')),
          w=320)))

    narrow = F(
        'device-narrow-window', 'Device: narrow window',
        'In an 800 px window the left bar is folded and the Device tab is the whole side panel at 320 px; the thread keeps its width. Below 600 px the panel becomes a sheet from the right with a back arrow, like the Browser.',
        P(run(), w=320, tabs=[('Changes', 'i-diff'), ('Device', 'i-phone')], active='Device', name='Device'), narrow=True)
    add('device-narrow-window', 'Device: narrow window', narrow)

    return out
