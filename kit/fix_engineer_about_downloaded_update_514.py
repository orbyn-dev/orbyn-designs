#!/usr/bin/env python3
"""Settings > About: the card for a downloaded app update (Engineering #514), a new frame s-x-about-update-downloaded cloned from s-x-about.

App code (read only, orbyn-engineering origin/main): web/src/features/settings/sections/AboutSection.tsx `useDownloadedUpdate` and AboutSection: when app.phase is ready or installing the About
card adds the line "Update <latest> downloaded" under the name and, at its end, Later (small, quiet) and Restart to update (small, primary). Later hides the card's update part until the page
opens again; Restart is disabled while installing or when the build cannot apply (`!can_apply`); a failed restart prints the service's message under the card (`field-error`).
The coordinator asked for this frame as Planned; the code already has it, so by the rule "code decides" it is drawn as built and labelled After the beta like every update frame.
Run: python3 kit/fix_engineer_about_downloaded_update_514.py. Idempotent: does nothing when the frame is already there.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
if '<section id="s-x-about-update-downloaded">' in src:
    print('s-x-about-update-downloaded already present: nothing to do')
    sys.exit(0)


def sub(text, old, new, count):
    if text.count(old) != count:
        sys.exit('expected %d of %r, found %d' % (count, old[:80], text.count(old)))
    return text.replace(old, new)


m = re.search(r'<section id="s-x-about">.*?</section>', src, re.S)
assert m
sec = m.group(0)
sec = sub(sec, '<section id="s-x-about">', '<section id="s-x-about-update-downloaded">', 1)
sec = re.sub(r'<h2>.*?</h2><p>.*?</p>',
             '<h2>Settings · About: update downloaded<span class="sbb-label">After the beta</span></h2>'
             '<p>Built in #514. Once an app update is downloaded and verified, the About card says “Update 0.43.0 downloaded” under the version and offers Later and Restart to update. '
             'Later hides the update part of the card until the page opens again. Restart to update is the primary button; it is disabled while the update installs or when this build cannot apply it. '
             'If the restart fails, the service’s message shows under the card in red. The same restart is in Maintenance, and the sidebar Updates pill is unchanged.</p>', sec, count=1, flags=re.S)
sec = sub(sec, '<div class="kv"><span>Version</span><b>0.42.1</b></div>',
          '<div class="kv"><span>Version</span><b>0.42.1</b></div><div class="kv"><span>Update 0.43.0 downloaded</span></div>', 1)
sec = sub(sec, '</b></div></div></div><div class="srow"><div class="lab2"><b>Check for updates automatically</b>',
          '</b></div></div><span style="display:flex;gap:6px;align-items:center"><span class="ghost sm" style="background:none">Later</span>'
          '<span class="btn" style="height:26px;padding:0 10px;font-size:12px">Restart to update</span></span></div><div class="srow"><div class="lab2"><b>Check for updates automatically</b>', 1)
# s-x-about closes one </div> too early before </main> and one too late before </section> (the Settings slip); the new frame is written balanced
TAIL = '</div></div></div></div></div></div></main></div></div></section>'
assert sec.endswith(TAIL), 'unexpected tail'
sec = sec[:-len(TAIL)] + '</div></div></div></div></div></main></div></div></div></section>'
out = src.replace(m.group(0), m.group(0) + sec)
toc = '<a href="#s-x-about">Settings · About: platform, triage and licences</a>'
out = sub(out, toc, toc + '<a href="#s-x-about-update-downloaded">Settings · About: update downloaded</a>', 1)
mm = re.search(r'(\d+) screens, each drawn', out)
n = int(mm.group(1))
assert src.count('<section id=') == n and out.count('<section id=') == n + 1
out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + 1), 1)
open(PATH, 'w', encoding='utf-8').write(out)
print('About update card added: %d -> %d screens' % (n, n + 1))
