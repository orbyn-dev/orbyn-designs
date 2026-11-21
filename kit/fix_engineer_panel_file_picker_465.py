#!/usr/bin/env python3
"""Panel launcher: Open file... is built (Engineering issue #465, 2026-11-21), drawn by Luan (luannn010, designs PR #350).
His branch edited artifacts/engineer-designs.html by hand; the kit scripts patch that file, so his two edits to panel-launcher-menu are replayed here as exact old-to-new
replacements (his words kept), then carried to every other frame that draws the same launcher.

Reviewed against the app code (read only, orbyn-engineering origin/main): web/src/features/panels/PanelHost.tsx (`launcher`: RIGHT_TABS, then a separator and
"Open file...", shortcut from `commandShortcut(keymap.data?.rules, "filePicker.toggle")`, then Reset tab order once the order changed; LAUNCHER_COMMANDS gives Changes diff.toggle and
Browser preview.toggle), web/src/features/panels/strip/tabs.ts (RIGHT_TABS: Changes, Browser, Activity, Side chat, Tools), web/src/product/shell/shortcuts.ts (mod+p is
filePicker.toggle; formatShortcut gives the command key on macOS and Ctrl+P elsewhere; an empty rule gives an empty label), web/src/ui/Menu.tsx (a shortcut is drawn only when it is set),
crates/orbyn-core/src/settings/keybindings.rs (preview.toggle is mod+shift+j). His frame matches the code: order, separator, the key, Review and comments and Crew views still absent from the app
(so they keep their Planned pills). One thing his PR left behind, fixed here (each asserted by count):
  1. five other frames draw the same launcher with Open file... still Planned (panel-launcher-crew, workflow-launcher, device-launcher, device-launcher-disabled, explorer-non-git);
     they now show the key, exactly as panel-launcher-menu does;
  2. two descriptions still said Open file... is Planned (explorer-non-git, panel-tabs-narrow); they now say what the app lists.
Run: python3 kit/fix_engineer_panel_file_picker_465.py. Idempotent: does nothing when panel-launcher-menu already says "Open file… ⌘P".
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()

if 'Open file… ⌘P (Ctrl on Windows)' in src:
    print('Open file... is already built in the launcher frames: nothing to do')
    sys.exit(0)


def sub(text, old, new, count):
    if text.count(old) != count:
        sys.exit('expected %d of %r, found %d' % (count, old[:80], text.count(old)))
    return text.replace(old, new)


PILL = '<span class="st planned" style="margin-left:auto;height:18px;padding:0 7px;font-size:10.5px;"><i class="sd"></i>Planned</span>'
ROW = '<use href="#i-doc"/></svg>Open file…'
out = src
# his edit 2, carried to every launcher frame (his own frame is one of the six)
out = sub(out, ROW + PILL + '</div>', ROW + '<span class="k">⌘P</span></div>', 6)

# his edit 1: the panel-launcher-menu description
out = sub(out,
          'The + button opens one list of what can be opened. The app lists Changes, Browser, Activity, Side chat and Tools; Review and comments, Crew views and Open file… are Planned and carry a small Planned pill. '
          'Every tab here',
          'The + button opens one list of what can be opened. The app lists Changes, Browser, Activity, Side chat, Tools and Open file…; Review and comments and Crew views remain Planned and carry a small Planned pill. '
          'Open file… opens the existing file picker. Every tab here', 1)
out = sub(out, 'The shortcuts shown are the ones the app already has: Changes ⌘D and Browser ⌘⇧J (Ctrl on Windows); other entries show none.',
          'The shortcuts shown are the ones the app already has: Changes ⌘D, Browser ⌘⇧J and Open file… ⌘P (Ctrl on Windows); other entries show none. '
          'Each shortcut label follows the person’s configured binding; a removed binding shows no key.', 1)

# fix 2: the two other descriptions
out = sub(out, 'The launcher in the app lists Changes, Browser, Activity, Side chat and Tools; Review and comments, Crew views and Open file… are Planned.',
          'The launcher in the app lists Changes, Browser, Activity, Side chat, Tools and Open file…; Review and comments and Crew views are Planned.', 1)
out = sub(out, 'Changes, Browser, Activity, Side chat and Tools (Review and comments, the Crew views and Open file… are Planned); a file opened from the left bar is a tab too.',
          'Changes, Browser, Activity, Side chat, Tools and Open file… (Review and comments and the Crew views are Planned); a file opened from the left bar is a tab too.', 1)
assert out.count('<section id=') == src.count('<section id=')
open(PATH, 'w', encoding='utf-8').write(out)
print('Open file… built in 6 launcher frames, 3 descriptions updated')
