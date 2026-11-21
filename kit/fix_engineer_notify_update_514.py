#!/usr/bin/env python3
"""Maintenance: download and restart are separate steps (Engineering issue #514, built), drawn by Luan (luannn010, designs PR #349).
His branch edited artifacts/engineer-designs.html by hand; the kit scripts patch that file, so his two new sections (s-x-maint-updates-notify and s-x-maint-updates-notify-edge,
12 cards) are kept exactly as he drew them in kit/engineer_notify_update_514.html and inserted after s-x-maint-updates-states, with his three edits to that section's
Update found card, two TOC links and the screen count +2.

Reviewed against the app code (read only, orbyn-engineering origin/main): web/src/features/settings/maintenance/Maintenance.tsx (MaintenanceSection: the banners and their order,
the Version row text per phase, Download update / Retry download as a small default Button, Restart to update as a small primary Button, the spinner beside it while installing,
UpdateTrack, Background checks), web/src/features/settings/rows/SettingsBanner.tsx (a plain banner has the cloud-off icon, an error banner the triangle-alert),
crates/orbyn-core/src/operations/updates.rs (phases Available, Downloading, Preparing, Ready, Installing; revoke_app_consent sets update_error "The available update changed.
Review the new version before downloading." with no failed phase; a failed install that the shell kept reads phase Ready; Update everything and automatic mode select both phases),
web/src/features/workspace/app-chrome/Updates.tsx (the pill and the Update everything dialog), web/src/features/settings/sections/AboutSection.tsx (the downloaded card with Later and
Restart to update). The flow is built, so the frames say so. His frames match the code in order, strings and states; four things did not (each asserted by count):
  1. Download update (and Retry download) is a secondary button in the app and Restart to update the primary one; he drew Download update primary (4 places; the disabled ones too);
  2. a plain banner carries the cloud-off icon in the app (the Offline frame in the states section uses it), not the info icon (3 banners);
  3. "The available update changed" is the service's update_error and the app shows it in an error banner, not a plain one (1 banner, red with the alert icon);
  4. while installing, the spinner sits beside the disabled Restart to update (the row's status text is plain "0.42.1 · Installing 0.43.0…"), not inside the description;
and two things in the copy: the label "Draft · #514" and "static proposal, not a running updater" no longer hold (labelled After the beta like every update frame, described as built),
and his states paragraph had dropped the explanation of the Not set up card and of the Update track, which is restored (reworded for the Download update step).
The sidebar Updates pill (Orbyn mark, App 1 · Engines n · Library 1) and the Update everything dialog (the app row says "Restarts the app") are unchanged: the dialog's one action downloads and restarts.
Run: python3 kit/fix_engineer_notify_update_514.py. Idempotent: does nothing when s-x-maint-updates-notify is already in the page.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()

if '<section id="s-x-maint-updates-notify">' in src:
    print('s-x-maint-updates-notify already present: nothing to do')
    sys.exit(0)

data = open(os.path.join(HERE, 'engineer_notify_update_514.html'), encoding='utf-8').read()
m = re.fullmatch(r'(<section id="s-x-maint-updates-notify">.*?</section>)(<section id="s-x-maint-updates-notify-edge">.*?</section>)', data, re.S)
assert m and data.count('<section') == 2
notify, edge = m.groups()


def sub(text, old, new, count):
    if text.count(old) != count:
        sys.exit('expected %d of %r, found %d' % (count, old[:80], text.count(old)))
    return text.replace(old, new)


# 1. the primary button is Restart to update only
notify = sub(notify, '<span class="btn">Download update</span>', '<span class="ghost sm">Download update</span>', 1)
edge = sub(edge, '<span class="btn">Download update</span>', '<span class="ghost sm">Download update</span>', 1)
edge = sub(edge, '<span class="btn dis" aria-disabled="true">Download update</span>', '<span class="ghost sm dis" aria-disabled="true">Download update</span>', 2)
# 2. plain banners: cloud-off
ICON_INFO = '<svg class="ic sm"><use href="#i-info"/></svg>'
ICON_CLOUD = '<svg class="ic sm"><use href="#i-cloudoff"/></svg>'
edge = sub(edge, '<div class="banner " style="margin:10px 0">' + ICON_INFO + '<div>You’re offline.', '<div class="banner " style="margin:10px 0">' + ICON_CLOUD + '<div>You’re offline.', 1)
edge = sub(edge, '<div class="banner " style="margin:10px 0">' + ICON_INFO + '<div>Wait for active runs', '<div class="banner " style="margin:10px 0">' + ICON_CLOUD + '<div>Wait for active runs', 2)
# 3. the changed release is an error banner
edge = sub(edge, '<div class="banner " style="margin:10px 0">' + ICON_INFO + '<div>The available update changed.',
           '<div class="banner err" style="margin:10px 0"><svg class="ic sm"><use href="#i-alert"/></svg><div>The available update changed.', 1)
assert edge.count('#i-info') == 0
# 4. installing: plain status text, the spinner beside the disabled button
edge = sub(edge, '<small><span role="status" style="display:inline-flex;gap:8px;align-items:center"><i class="spin" aria-hidden="true"></i>0.42.1 · Installing 0.43.0…</span></small></div><span class="btn dis" aria-disabled="true">Restart to update</span>',
           '<small>0.42.1 · Installing 0.43.0…</small></div><span role="status" style="display:inline-flex;gap:8px;align-items:center"><i class="spin" aria-hidden="true"></i><span class="btn dis" aria-disabled="true">Restart to update</span></span>', 1)
# copy: built, not a draft
notify = sub(notify, '<span class="sbb-label">Draft · #514</span>', '<span class="sbb-label">After the beta</span>', 1)
edge = sub(edge, '<span class="sbb-label">Draft · #514</span>', '<span class="sbb-label">After the beta</span>', 1)
notify = sub(notify, '<p>A configured desktop in Notify mode checks without downloading. Download update starts a background download only. Completion is reported after verification and staging, then Restart to update installs the staged release and restarts. The current Version row, Update track and shared tokens are unchanged. These cards are a static proposal, not a running updater.</p>',
             '<p>Built in #514. A configured desktop in Notify mode (the default) checks without downloading. Download update starts a background download only and the row says Downloading, then Preparing once the file is received and verified. '
             'When the release is staged the row reads “0.43.0 is downloaded” and Restart to update installs it and restarts the app. A failed download keeps the row and offers Retry download under an error banner. '
             'The sidebar Updates pill and the Update everything dialog are unchanged: that dialog’s one action downloads and restarts in one go. The Version row, Update track and shared tokens are unchanged.</p>', 1)
edge = sub(edge, 'A changed release requires another explicit Download update action.',
           'A changed release shows the service’s sentence in an error banner and needs another explicit Download update action.', 1)

# his three edits to the states section's Update found card, and its paragraph with the explanations his edit dropped
states = re.search(r'<section id="s-x-maint-updates-states">.*?</section>', src, re.S)
assert states
old_states = states.group(0)
st = old_states
st = sub(st, 'Checking, a newer version found but not downloaded (the Version row reads “checked 09:12”, with Check for updates still enabled), downloading, an update ready, a failed check, offline and a build with no update feed. '
         'The app has no separate idle state:',
         'Checking, an update found, downloading, ready, failed check, offline and no update feed. In Notify mode, Update found offers Download update; it does not install or restart. '
         'The app has no separate idle state:', 1)
st = sub(st, 'and has no button; when the download is done it becomes “Restart to update”. Every state also shows',
         'and has no button; when the download is done it becomes “Restart to update”. The next two frames show the rest of that flow (notify download, notify recovery). Every state also shows', 1)
st = sub(st, 'In the sidebar, an update that is ready adds the neutral Updates available pill above Settings (see Updates).',
         'In the sidebar, an update that is found or downloaded adds the neutral Updates available pill above Settings (see Updates).', 1)
st = sub(st, '>Update found</span>', '>Notify · Update found</span>', 1)
st = sub(st, '<small>0.42.1 · checked 09:12</small></div><span class="ghost sm">Check for updates</span>', '<small>0.42.1 · 0.43.0 is available</small></div><span class="ghost sm">Download update</span>', 1)
out = src.replace(old_states, st + notify + edge)

# TOC and count
toc_old = '<a href="#s-x-maint-updates-states">Settings · Maintenance: app updates, every state</a>'
out = sub(out, toc_old, toc_old + '<a href="#s-x-maint-updates-notify">Settings · Maintenance: notify download</a><a href="#s-x-maint-updates-notify-edge">Settings · Maintenance: notify recovery</a>', 1)
mm = re.search(r'(\d+) screens, each drawn', out)
assert mm
n = int(mm.group(1))
assert src.count('<section id=') == n and out.count('<section id=') == n + 2, (n, src.count('<section id='))
out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + 2), 1)
open(PATH, 'w', encoding='utf-8').write(out)
print('notify update flow added: %d -> %d screens' % (n, n + 2))
