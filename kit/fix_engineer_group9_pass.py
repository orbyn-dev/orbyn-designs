#!/usr/bin/env python3
"""Engineer Designs, final by-eye pass, group 9: the 12 frames the recount (audit/status-counts-4.md) lists as left, all
account, update and sign-out frames except `usage`: update-current, update-notes, update-notes-library,
acct-signin-throttled, acct-signin-narrow, acct-password-other-device, signout-everywhere-done, signout-done,
signout-other-device-removed, usage, updateall-narrow, connect-planner.
Compared with the real app (orbyn-dev/orbyn-engineering origin/main 7855a3b5, read only: web/src/features/account/*,
web/src/features/platform/{ConnectPlanner,sample}.tsx, web/src/features/workspace/app-chrome/Updates.tsx,
web/src/features/usage/UsageView.tsx, web/src/features/settings/providers/UpdateAll.tsx).
Labels ("After the beta" and the closing sentence) are kept; nothing is redrawn except:
  - usage: Sessions tile and Share column instead of dollars (as usage-env-filter, #246)
  - connect-planner: the two rows the code's sample consent has (Update the tasks it created, Update any task)
  - text: no "only", "never", "every", "nothing else", "Shown once" where nothing backs them
Idempotent: a replacement already applied is skipped. Run from the repository root:
  python3 kit/fix_engineer_group9_pass.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()


def span(sid):
    m = re.search(r'<section id="%s"[^>]*>.*?</section>' % re.escape(sid), src, re.S)
    if not m:
        sys.exit('missing section ' + sid)
    return m.start(), m.end()


def edit(sid, *pairs):
    global src
    a, b = span(sid)
    sec = src[a:b]
    for old, new in pairs:
        if (new in sec) if old in new else (old not in sec and new in sec):
            continue
        if sec.count(old) != 1:
            sys.exit('expected exactly one %r in %s, found %d' % (old[:70], sid, sec.count(old)))
        sec = sec.replace(old, new)
    src = src[:a] + sec + src[b:]



edit('update-current',
     ('Update everything is the only update action in this dialog;', 'Update everything is the dialog’s one update action;'),
     ('The pill counts only what has an update.', 'The pill counts what has an update.'))
edit('acct-signin-narrow', ('the card fills the width and the actions stack; nothing else changes.',
                          'the category list folds away and the card is one column; the rest is as in the wide frame.'))
edit('acct-password-other-device', ('Every other device is signed out after a password change.',
                                    'Other devices are signed out after a password change.'))
edit('signout-everywhere-done', ('Every session of your account ended, this one too.',
                                 'Every session of your account has ended, this one too.'))
edit('signout-other-device-removed', ('keeps working locally, signed out. Shown once.', 'keeps working locally, signed out.'))
edit('updateall-narrow', ('At 640 px the dialog is 420 px wide, the commands wrap and the buttons stack full width below 480 px.',
                         'At 640 px the dialog is 360 px wide, the commands wrap and the buttons stay side by side.'))
edit('usage',
     ('Limits have their own tab, so opening Usage makes no provider call; a limit close to its cap is amber.',
      'Limits have their own tab; a limit close to its cap is amber.'),
     ('<div class="stat"><small>Estimated cost</small><b>$212</b></div>', '<div class="stat"><small>Sessions</small><b>318</b></div>'),
     ('<span>Tokens</span><span>Cost</span></div>', '<span>Tokens</span><span>Share</span></div>'),
     ('<span>11.2M</span><span>$168</span>', '<span>11.2M</span><span>61%</span>'),
     ('<span>5.9M</span><span>$36</span>', '<span>5.9M</span><span>32%</span>'),
     ('<span>1.3M</span><span>$8</span>', '<span>1.3M</span><span>7%</span>'))
edit('connect-planner',
     ('Engineering asks for list-scoped access and can never delete.',
      'Engineering asks for list-scoped access; Delete tasks is shown as Never, and Update any task is asked separately.'),
     ('It joins as a limited device and sees the lists you pick, and nothing else.',
      'It joins as a limited device and sees the lists you pick.'),
     ('<div class="kv"><span>Delete tasks</span><b class="t3">Never</b></div>',
      '<div class="kv"><span>Update the tasks it created</span><b>Allow</b></div>'
      '<div class="kv"><span>Update any task</span><b class="t3">Asked separately</b></div>'
      '<div class="kv"><span>Delete tasks</span><b class="t3">Never</b></div>'))

open(PATH, 'w', encoding='utf-8').write(src)
print('ok')
