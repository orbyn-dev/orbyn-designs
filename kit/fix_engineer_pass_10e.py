#!/usr/bin/env python3
"""Engineer pass 10e (2026-11-17): by-eye pass over Engineer ranks 41-80 of the worst-first ranking (rank-engineer-10), 40 frames, Light, Dark and Dim.
Compared with the real app (read only, orbyn-dev/orbyn-engineering origin/main: crates/orbyn-core/src/agents/provider_list.rs,
web/src/features/settings/providers/providerLabels.ts and ProviderStates.test.tsx, web/src/features/thread/ApprovalCard.tsx).

A  device-tool-versions-steps, device-setup-tools-android: a command the person copies broke after a dash ("xcodebuild -" / "downloadPlatform iOS",
   "system-images;android-" / "35;..."). The command tokens do not wrap now. A render scan over all sections found no other frame with a command
   split at a dash outside typed-shell frames (the long playwright command in tc-long-hover and tc-long-open wraps inside a shell block and is left alone).
B  mcpaccess-expired: the card header said "Supervised · closed"; the app card has no mode (ApprovalCard.tsx), the same leftover as the removed
   "Supervised · waiting". It says "Closed".
C  provider-extras: the More engines note read "These start when Orbyn finds their program."; providerLabels.ts says "These start over ACP when Orbyn finds their program."
D  provider-list-more: the Muse Code row said "Muse speaks its own protocol"; provider_list.rs says "Muse Code speaks its own protocol, not ACP."
E  provider-list-more: the refused Grok row was named "Grok", carried a Can't start label and an x.ai sentence. The code names it "Grok Build", labels it Not found
   (ProviderStates.test.tsx: getByText("Not found")) and ends the note "Get xAI's own Grok Build from xAI's official page." The x.ai clause in the description goes too.

Idempotent: python3 kit/fix_engineer_pass_10e.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def edit(item, sid, fn):
    global src
    a, b = span(sid)
    sec = src[a:b]
    new = fn(sec)
    if new != sec:
        src = src[:a] + new + src[b:]
        CHANGED.setdefault(item, set()).add(sid)


def rep(sec, old, new):
    """One exact replacement, asserted; already-new text is left alone."""
    if old in sec:
        if sec.count(old) != 1:
            sys.exit('expected 1 copy of %r, found %d' % (old[:60], sec.count(old)))
        return sec.replace(old, new)
    return sec


NW = '<span style="white-space:nowrap">%s</span>'

edit('A command wrap', 'device-tool-versions-steps',
     lambda sec: rep(sec, 'Or run: xcodebuild -downloadPlatform iOS</small>', 'Or run: ' + NW % 'xcodebuild -downloadPlatform iOS' + '</small>'))


ANDROID_OLD = 'sdkmanager "platform-tools" "emulator" "system-images;android-35;google_apis;arm64-v8a"</small>'
ANDROID_NEW = 'sdkmanager ' + NW % '"platform-tools"' + ' "emulator" ' + NW % '"system-images;android-35;google_apis;arm64-v8a"' + '</small>'


def android(sec):
    return rep(sec, ANDROID_OLD, ANDROID_NEW)


edit('A command wrap', 'device-setup-tools-android', android)

edit('B closed label', 'mcpaccess-expired', lambda sec: rep(sec, '<span class="pa-n">Supervised · closed</span>', '<span class="pa-n">Closed</span>'))

edit('C ACP note', 'provider-extras', lambda sec: rep(sec, 'These start when Orbyn finds their program.', 'These start over ACP when Orbyn finds their program.'))

edit('D Muse Code note', 'provider-list-more', lambda sec: rep(sec, 'Muse speaks its own protocol, not ACP.', 'Muse Code speaks its own protocol, not ACP.'))

GROK_OLD = ('<b style="font-weight:400;color:var(--t1)">Grok</b><br><small class="t3" style="font-size:12px">Found a program named grok at /usr/local/bin/grok, '
            'but it is not xAI’s Grok CLI. Orbyn does not use it. xAI’s own agent is Grok Build: follow xAI’s instructions on x.ai.</small></span>'
            '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end"><span class="st "><i class="sd"></i>Can’t start</span>')
GROK_NEW = ('<b style="font-weight:400;color:var(--t1)">Grok Build</b><br><small class="t3" style="font-size:12px">Found a program named grok at /usr/local/bin/grok, '
            'but it is not xAI’s Grok CLI. Orbyn does not use it. Get xAI’s own Grok Build from xAI’s official page.</small></span>'
            '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end"><span class="st "><i class="sd"></i>Not found</span>')
DESC_OLD = 'is refused here, with where to get the real one; the x.ai address is an example that Engineering confirms)'
DESC_NEW = 'is refused here, with where to get the real one)'


def list_more(sec):
    sec = rep(sec, GROK_OLD, GROK_NEW)
    return rep(sec, DESC_OLD, DESC_NEW)


edit('E Grok row', 'provider-list-more', list_more)

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values())) if CHANGED else []
for k, v in sorted(CHANGED.items()):
    print('%-32s %3d  %s' % (k, len(v), ' '.join(sorted(v))))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
