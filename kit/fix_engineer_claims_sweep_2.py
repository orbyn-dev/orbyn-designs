#!/usr/bin/env python3
"""Engineer page: claims sweep 2 (2026-11-22). Honest-copy rule: no absolute promise (secure, safe, first, only, end-to-end, never, always, guaranteed, private,
automatically, instant, zero, 100%) unless the app code enforces it and a test proves it.

Every word of the list was found in every text node, title and aria-label of the page (word-boundary, case-insensitive, code samples excluded) and each hit was
classified; audit/claims-sweep-2.md has the table (frame id, old text, new text or kept + reason, evidence path:line). This script applies the CHANGES only: each
replaces a promise that no test proves (or that only the design makes) with what Orbyn itself does. Kept on purpose: the lead/engineer rulings ("Not seen asking
before it acts.", "Orbyn cannot ask before <Engine> acts."), the Cursor strings that mirror the app (cursor-thread-*), exact app quotes with a test, code samples, paths,
commands, option and button labels the app has (Only me), ordinals, numbers (100%, zero) and display rules.

Replacements run longest text first; every count is asserted. Idempotent: does nothing once the first new text is present and no old text is left. `--out PATH` writes to
PATH and leaves the artifact alone. Run from anywhere: python3 kit/fix_engineer_claims_sweep_2.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

# (old text, new text, how many places it is on the page when its turn comes)
PLAN = [
    ('Orbyn only ever uses the system keychain: never a file, never shown again, never in a log, and nothing leaves it except to the engine’s own service.', 'Orbyn keeps an API key in the system keychain and does not show it again. It goes to the engine’s own service.', 4),
    ('Orbyn would keep the key in the system keychain only: never in a file, never shown again and never written to a log.', 'Orbyn would keep the key in the system keychain and would not show it again.', 1),
    ('The Windows build has no traffic lights; Minimize, Maximize and Close sit at the right end of the title bar.', 'The Windows build has no traffic lights. Today it keeps the system’s native window frame (Frame::Native), so Minimize, Maximize and Close are in the system title bar above the web bar (windows-native-frame); drawing them at the right end of the web bar is Planned.', 1),
    ('Orbyn starts it when a thread needs it, on a port and with a password it makes up and never shows.', 'Orbyn starts it when a thread needs it, on a port and with a password it makes up and does not show.', 1),
    ('Orbyn shows the address in full, opens it in your browser and never sees what you enter there.', 'Orbyn shows the address in full and opens it in your browser; what you enter there goes to the site, not to Orbyn.', 1),
    ('It runs on this computer only, on a port and with a password Orbyn makes up and never shows.', 'It runs on this computer, on a port and with a password Orbyn makes up and does not show.', 1),
    ('It is a draft: it is never sent by itself, the person reads it, may remove it, and sends it.', 'It is a draft: the person reads it, may remove it, and sends it.', 1),
    ('where it never goes (a file, the screen after saving, a log, any service but Cursor’s)', 'where it would not go (a file, the screen after saving, a log, any service but Cursor’s)', 1),
    ('Today Orbyn shows the engine’s own sign-in command and never handles the login', 'Today Orbyn shows the engine’s own sign-in command and does not handle the login', 1),
    ('It is replaced by ●●●●●●●● in the file and in the comment. This is always on.', 'It is replaced by ●●●●●●●● in the file and in the comment. This cannot be turned off.', 1),
    ('Orbyn shows the engine’s own sign-in command; it never handles the login.', 'Orbyn shows the engine’s own sign-in command; it does not handle the login.', 1),
    ('so a capture never starts from anywhere but the person’s own click or key', 'so a capture starts from the person’s own click or key', 1),
    ('A window of a listed app is never captured, and the shell keeps nothing.', 'A window of a listed app is skipped, and the shell keeps nothing.', 1),
    ('The message the engine receives, and the thread, never hold the value.', 'The message the engine receives, and the thread, hold the mask instead of the value.', 1),
    ('It only reads them and never creates or changes anything in the repo.', 'It reads them; it does not create or change anything in the repo.', 1),
    ('They are deleted from this device and never reach your other devices.', 'They are deleted from this device and are not synced to your other devices.', 2),
    ('Orbyn and password managers are never captured. Add other apps here.', 'Orbyn and password managers are skipped. Add other apps here.', 5),
    ('Always allow covers the tool, never the script, and the card says so', 'Always allow covers the tool, not the script, and the card says so', 1),
    ('on a random local port with a password it generates and never shows', 'on a random local port with a password it generates and does not show', 1),
    ('Snap Shot never captures these apps. It says so and keeps nothing.', 'Snap Shot skips these apps. It says so and keeps nothing.', 2),
    ('Animate the capture into the draft. Always off with Reduce motion.', 'Animate the capture into the draft. Off when Reduce motion is on.', 5),
    ('Nothing pulses and nothing moves but the scroll, which is instant.', 'Nothing pulses and nothing moves but the scroll, which jumps with no animation.', 1),
    ('Snap Shot: a window that is never captured, in a narrow window', 'Snap Shot: a window of a skipped app, in a narrow window', 1),
    ('it never writes, creates or commits anything in the repository', 'it does not write, create or commit anything in the repository', 1),
    ('Always allow covers orbyn_thread_send only, never this script.', 'Always allow covers orbyn_thread_send, not this script.', 10),
    ('Sign in there; Orbyn waits here and never sees your password.', 'Sign in there; Orbyn waits here.', 3),
    ('Orbyn’s own windows and password managers are never captured.', 'Orbyn’s own windows and password managers are skipped.', 1),
    ('The audit reads your code. It never runs it or changes files.', 'The audit reads your code. It does not run it or change files.', 1),
    ('Settings · General: apps never captured, in a narrow window', 'Settings · General: apps to skip, in a narrow window', 1),
    ('so a Planner tab and an Engineering tab are never mistaken', 'so a Planner tab and an Engineering tab are easy to tell apart', 1),
    ('Cancel has the focus ring because it is the safe default.', 'Cancel has the focus ring because it is the default choice.', 1),
    ('the source line says Orbyn reads it and never writes it', 'the source line says Orbyn reads it and does not write it', 1),
    ('and Minimize, Maximize and Close sit at its right end.', 'and Minimize, Maximize and Close sit at its right end in the Planned integrated title bar; today the Windows build keeps the system’s native frame (Frame::Native, desktop/src-tauri/src/chrome.rs:33), which draws them above the web bar.', 1),
    ('the review is always labelled “Same engine as author”', 'the review is labelled “Same engine as author”', 4),
    ('Secrets are never in the repository or shown again.', 'Secret values are stored on this computer, not in the repository, and are not shown again.', 3),
    ('so another device never applies one automatically.', 'so no other device applies one.', 28),
    ('(they are deleted and never reach other devices)', '(they are deleted and are not synced to other devices)', 1),
    ('The PR comment never contains a local file path', 'The PR comment carries no local file path', 3),
    ('that Orbyn only reads there: it never creates', 'that Orbyn only reads there: it does not create', 1),
    ('Engine: ↵ always sends the line to the engine', 'Engine: ↵ sends the line to the engine', 18),
    ('Crew never guesses a tier from a model name', 'Crew does not guess a tier from a model name', 4),
    ('Inspect reads it locally and never runs it.', 'Inspect reads it locally and does not run it.', 1),
    ('Snap Shot: a window that is never captured', 'Snap Shot: a window of a skipped app', 2),
    ('Shell: ↵ always runs the line in the shell', 'Shell: ↵ runs the line in the shell', 18),
    ('Crew already blocks every format, always.', 'Crew already blocks these formats.', 10),
    ('It is never written to a file you share.', 'It is not written to a file you share.', 1),
    ('Settings · General: apps never captured', 'Settings · General: apps to skip', 1),
    ('Snap Shot: apps never captured, narrow', 'Snap Shot: apps to skip, narrow', 1),
    ('a title is trimmed to a safe file name', 'a title is trimmed to a valid file name', 1),
    ('Orbyn reads it and never writes it.', 'Orbyn reads it and does not write it.', 4),
    ('Snap Shot: never captured, narrow', 'Snap Shot: a skipped app, narrow', 1),
    ('Running threads are never paused.', 'Running threads keep running.', 4),
    ('sending the message again is safe', 'sending the message again does not repeat any work', 2),
    ('the apps that are never captured', 'the apps it skips', 1),
    ('The Quit menu item always quits.', 'The Quit menu item quits.', 3),
    ('because it is the safe direction', 'because it only turns protection back on', 1),
    ('Today Orbyn never stores a key.', 'Today Orbyn stores no key.', 6),
    ('Snap Shot: apps never captured', 'Snap Shot: apps to skip', 1),
    ('and that Orbyn never writes it', 'and that Orbyn does not write it', 1),
    ('Archive is instant, with Undo', 'Archive has no confirmation, with Undo', 1),
    ('Paths the gate never reviews.', 'Paths the gate skips.', 1),
    ('You can always take over', 'You can take over', 1),
    ('It goes only to Cursor.', 'It goes to Cursor.', 3),
    ('It goes only to Codex.', 'It goes to Codex.', 2),
    ('Apps never captured', 'Apps to skip', 9),
    ('Always included.', 'Included.', 1),
    ('Always on', 'On, locked', 10),
]

src = open(PATH, encoding='utf-8').read()


def pattern(old, new):
    if new.startswith(old):  # the new text still contains the old one: do not touch what is already done
        return re.compile(re.escape(old) + '(?!' + re.escape(new[len(old):]) + ')')
    return re.compile(re.escape(old))


if all(pattern(o, n).search(src) is None for o, n, c in PLAN):
    print('already applied: nothing to do')
    sys.exit(0)
out = src
for old, new, count in PLAN:
    pat = pattern(old, new)
    found = len(pat.findall(out))
    assert found == count, ('claims sweep 2: %d found, %d expected: %s' % (found, count, old[:80]))
    out = pat.sub(lambda m: new, out)
assert len(out) != len(src) or out != src
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d replacements)' % sum(c for o, n, c in PLAN))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('ok: %d replacements in %d entries' % (sum(c for o, n, c in PLAN), len(PLAN)))
