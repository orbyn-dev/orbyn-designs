#!/usr/bin/env python3
"""Engineer Settings frames match the app's Settings model (2026-11-16).
Compared with the real app (orbyn-dev/orbyn-engineering origin/main, read only): web/src/features/settings/SettingsPage.tsx and
web/src/styles/pages.css (.settings-page, .settings-side, .settings-nav, .settings-head, the max-width 599px rules).

The app: Settings fill the MAIN AREA of the window (the app sidebar stays, its footer has the plain Settings row). Left column: the search
field, then the section list in four groups: (no label) General, Account, Appearance, Chat, Diffs & pull requests, Keybindings;
"Agents": Providers, Tools and connectors, Threads, Scheduled tasks, Crew, Secrets; "Code": Projects, Source control, Worktrees;
(no label, no gap before it) Maintenance, Labs, About, Archive. Right: a header with the section title and a "Close settings" icon button, then the body.
Account exists only while the sign-in gate is on; Crew only while Crew is on (the sidebar's Crew row has the same flag).

Changed in every frame that draws the Settings page (227 with a section list, 11 narrow ones):
  1  Secrets moved from the end of "Code" into "Agents" (after Crew); the 8 px gap before Maintenance is gone (the app has none).
  2  Account is drawn only in the frames about the Account gate (they stay "After the beta"); every other frame draws the gate off, as the sidebar
     footer of those frames always did (settings-account-gate-off already drew it; its sentence about "every other frame" is rewritten).
  3  The header carries a Close settings icon button at the right edge, after the title (and after the in-section back link where a sub page is drawn).
  4  Narrow windows (the 11 *-narrow frames, drawn 640 px wide with no list): the app's rules below 600 px put the search field and the section list
     in a block above the section, the list as one row that scrolls sideways and no group labels; drawn at 560 px.
No Back row in any Engineer frame (that is Planner/Notes, designs PR #244). Escape closes Settings (said once, on s-general).

Idempotent: python3 kit/fix_engineer_settings_model.py edits artifacts/engineer-designs.html in place; a second run changes nothing.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()
N_SECTIONS = src.count('<section id="')
CHANGED = {}

ITEM = '<div class="nav%s" style="height:28px">%s</div>'
GRP = '<div class="grp" style="padding:12px 8px 4px">%s</div>'
GROUPS = [
    (None, ['General', 'Account', 'Appearance', 'Chat', 'Diffs & pull requests', 'Keybindings']),
    ('Agents', ['Providers', 'Tools and connectors', 'Threads', 'Scheduled tasks', 'Crew', 'Secrets']),
    ('Code', ['Projects', 'Source control', 'Worktrees']),
    (None, ['Maintenance', 'Labs', 'About', 'Archive']),
]
NARROW = {'redact-settings-narrow': 'Secrets', 'profile-narrow': 'Crew', 'provider-list-narrow': 'Providers', 'updateall-narrow': 'Providers',
          'host-picker-narrow': 'Source control', 'scopes-narrow': 'Maintenance', 'update-tracks-narrow': 'Maintenance',
          'acct-settings-narrow': 'Account', 'acct-signin-narrow': 'Account', 'acct-reauth-narrow': 'Account', 'devices-narrow': 'Account'}
SEARCH = '<div class="search"><svg class="ic sm"><use href="#i-search"/></svg>Find a setting</div>'
CLOSE_BTN = ('<span class="icb" role="button" aria-label="Close settings" title="Close settings">'
             '<svg class="ic" aria-hidden="true"><use href="#i-x"/></svg></span>')
CLOSE = '<span class="acts">' + CLOSE_BTN + '</span>'


def nav(active, account, narrow=False):
    out = []
    for label, items in GROUPS:
        if label and not narrow:
            out.append(GRP % label)
        for it in items:
            if it == 'Account' and not account:
                continue
            out.append(ITEM % (' on' if it == active else '', it))
    return ''.join(out)


def span(sid):
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    return a, src.index('</section>', a) + len('</section>')


def put(sid, new, item):
    global src
    a, b = span(sid)
    if src[a:b] != new:
        src = src[:a] + new + src[b:]
        CHANGED.setdefault(item, set()).add(sid)


IDS = re.findall(r'<section id="([^"]+)"', src)
L_RE = re.compile(r'(<div class="split"[^>]*><div class="l"[^>]*>)(.*?)(</div><div class="r")', re.S)

for sid in IDS:
    a, b = span(sid)
    sec = src[a:b]
    if sid in NARROW:
        active = NARROW[sid]
        account = active == 'Account'
        if 'sn-narrow' not in sec:
            old = '<div class="split" style="grid-template-columns:minmax(0,1fr)"><div class="r" style="padding-top:44px">'
            if old not in sec:
                sys.exit('narrow split not found in ' + sid)
            sec = sec.replace(old, '<div class="split sn-narrow"><div class="l">' + SEARCH + '<div class="sn-row">' + nav(active, account, True)
                              + '</div></div><div class="r">', 1)
            # 560 px wide (the app's narrow layout starts below 600) and 140 px taller: the search field and the section row take the room the title bar had
            sec, n = re.subn(r'(<div class="app[^"]*" style="width:)640px;height:(\d+)px', lambda m: m.group(1) + '560px;height:%dpx' % (int(m.group(2)) + 140), sec, count=1)
            if n != 1:
                sys.exit('narrow app size not found in ' + sid)
            note = ' Below 600 px the app puts the search field and the section list above the section: the list is one row that scrolls sideways, with no group labels.'
            if note not in sec:
                i = sec.index('</p>')
                sec = sec[:i] + note + sec[i:]
        put(sid, sec, 'narrow list')
    m = L_RE.search(sec)
    if m and 'sn-narrow' not in sec:
        left = m.group(2)
        on = re.search(r'<div class="nav on"[^>]*>([^<]*)</div>', left)
        if not on:
            sys.exit('no active item in ' + sid)
        active = on.group(1).replace('&amp;', '&')
        account = active == 'Account'
        sm = re.match(r'(<div class="search">.*?</div>)<div style="height:8px"></div>', left, re.S)
        if not sm:
            sys.exit('search not found in ' + sid)
        new_left = sm.group(1) + '<div style="height:8px"></div>' + nav(active, account)
        sec = sec[:m.start(2)] + new_left + sec[m.end(2):]
        put(sid, sec, 'list')
        a, b = span(sid)
        sec = src[a:b]
    # header: Close settings
    if ('class="split' in sec) and 'aria-label="Close settings"' not in sec and (sid in NARROW or L_RE.search(sec)):
        hm = re.search(r'<div class="r"[^>]*><div class="ph">', sec)
        if not hm:
            sys.exit('no header in ' + sid)
        end = sec.index('</div>', hm.end())
        seg = sec[hm.end():end]
        if '<div class="acts">' in seg:
            # the header already has an actions group (Edit, Planned...): Close settings is its last button
            sec = sec[:end] + CLOSE_BTN + sec[end:]
        elif '<div' in seg:
            sys.exit('unexpected header in ' + sid)
        else:
            sec = sec[:end] + CLOSE + sec[end:]
        put(sid, sec, 'close')

# descriptions
GEN_NOTE = ' The header carries the section title and a Close settings button, and Escape closes Settings.'
a, b = span('s-general')
sec = src[a:b]
if GEN_NOTE not in sec:
    i = sec.index('</p>')
    put('s-general', sec[:i] + GEN_NOTE + sec[i:], 'note')

a, b = span('settings-account-gate-off')
sec = src[a:b]
OLD = ' The Settings list in every other frame shows Account because those frames draw the account gate on (development builds against the local stack; the beta ships with accounts off). Shown here on General; every other Settings page looks the same without the Account item.'
NEW = ' Only the Account frames (After the beta) draw the gate on and list Account; every other Settings frame draws this gate-off list, as the beta ships. Shown here on General; every other Settings page looks the same.'
if OLD in sec:
    put('settings-account-gate-off', sec.replace(OLD, NEW), 'note')
elif NEW not in sec:
    sys.exit('gate-off sentence not found')

# shared style (head)
CSS_ANCHOR = '</style>'
CSS_MARK = '/* Engineer Settings match the app (2026-11-16) */'
CSS_NEW = (CSS_MARK + '\n'
           '.split>.r>.ph .acts{margin-left:auto;margin-right:0;align-self:center}\n'
           '.split>.r>.ph .acts .icb{width:28px;height:28px;margin:0;border-radius:8px}\n'
           '.split.sn-narrow{grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr)}\n'
           '.split.sn-narrow>.l{border-right:0;border-bottom:1px solid var(--line);padding:56px 10px 8px;gap:8px}\n'
           '.split.sn-narrow>.l .search{flex:none}\n'
           '.split.sn-narrow .sn-row{display:flex;flex-direction:row;gap:2px;overflow-x:auto;scrollbar-width:none}\n'
           '.split.sn-narrow .sn-row .nav{flex:none;white-space:nowrap;width:auto}\n'
           '.split.sn-narrow>.r .ph{padding:12px 16px 4px}\n'
           '.app.uni .split.sn-narrow>.r>.ph .acts{margin-right:0}\n'
           '.app.uni.win .split>.r>.ph .acts{margin-right:150px}\n')
if CSS_MARK not in src:
    i = src.index('<section id="')
    j = src.rindex(CSS_ANCHOR, 0, i)
    src = src[:j] + CSS_NEW + src[j:]
    CHANGED.setdefault('css', set()).add('head')

# the narrow section list is one row that scrolls sideways; the open section is scrolled into view, as the app does
SCRIPT_MARK = '/* settings narrow row */'
SCRIPT = ('<script>' + SCRIPT_MARK + 'document.querySelectorAll(".sn-row").forEach(function(r){var o=r.querySelector(".on");'
          'if(o)r.scrollLeft=Math.max(0,o.offsetLeft-r.offsetLeft-12)});</script>\n')
if SCRIPT_MARK not in src:
    j = src.rindex('</script>') + len('</script>')
    src = src[:j] + '\n' + SCRIPT + src[j:].lstrip('\n')
    CHANGED.setdefault('css', set()).add('head')

if src.count('<section id="') != N_SECTIONS:
    sys.exit('section count changed')
open(PATH, 'w', encoding='utf-8').write(src)
changed_all = sorted(set().union(*CHANGED.values()) - {'head'})
for k, v in sorted(CHANGED.items()):
    print('%-12s %3d' % (k, len(v)))
print('engineer sections changed this run: %d of %d' % (len(changed_all), N_SECTIONS))
if os.environ.get('SM_IDS'):
    json.dump(changed_all, open(os.environ['SM_IDS'], 'w'), indent=1)
