#!/usr/bin/env python3
"""Engineer page: Account specifics (pass 109, 2026-11-22). Lead ruling: Account is a held area and its Engine facts are not ours to check, so a specific stays only
when docs/account.md or the app code states it (the caption then cites the file); everything else becomes design intent ("is meant to") or loses the number.
Also: Code Mode "never" / "nothing is written" claims with no test behind them are softened (ids in audit/pass-109-account-specifics.md), pb-k26 frames whose rule the
app does not build are relabelled Planned (h2 label, lead word of the caption, TOC ' (Planned)' suffix), and the two generators that would bring back the old password
sentence are fixed (kit/account.py, kit/acct_frames.py). audit/pass-109-account-specifics.md has every before/after sentence and its citation.

App read through `git show origin/main:<path>` on repo/orbyn-engineering (never moved); docs/account.md cited by section.
Each edit is (section id, old text, new text, places) and runs only inside that section. Counts are asserted. Idempotent: does nothing once every new text is present and no
old text is left. Bytes outside the changed sections are asserted identical (the TOC may change only by the ' (Planned)' suffix of RELABEL), the section ids (in order) and the
section count too. Every edited section is caption-only: the .stage of each is asserted byte-identical. `--out PATH` writes the page to PATH and leaves everything else alone.
Run from anywhere: python3 kit/fix_engineer_account_specifics.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None

VIA_OLD = 'one click, nothing is written, and the card’s buttons, decision and rules never read via.'
VIA_NEW = ('one click, and nothing is meant to be written. The decision never carries via (Approval.test.tsx, “the decision never carries via”); '
           'the card’s buttons and rules are not meant to read it.')
LINK_OLD = 'The link is drawn only for a run id of letters, digits, _ and - (up to 64) and never for an approval with no via.'
LINK_NEW = 'The link is drawn only for a run id of letters, digits, _ and - and not for an approval with no via (openRun.test.tsx: “is not drawn for an approval without via, or an unusable run id”).'

EDITS = [
    # ---- recovery code (docs/account.md "Sensitive account actions" line 557: "ten codes, shown once, plain base32, input ignores case, the hyphen and spaces"; TwoFactorCard.tsx:70) ----
    ('acct-2fa-recovery',
     'A recovery code is XXXXX-XXXXX, ten plain letters and digits (A–Z and 2–7) with a hyphen after five. Ten are made when two-factor is set up, each works once and is shown once. '
     'The field takes upper or lower case and ignores the hyphen and spaces. After signing in with one, Orbyn says how many are left. ',
     'A recovery code is XXXXX-XXXXX, ten plain base32 letters and digits with a hyphen after five (docs/account.md, Sensitive account actions: “ten codes, shown once, plain base32”). '
     'The line in the picture, “one of the ten recovery codes you saved when you set up two-factor. Each code works once.”, is the app’s own text (TwoFactorCard.tsx). '
     'The field takes upper or lower case and ignores the hyphen and spaces (docs/account.md; codes.ts, stripCode). '
     'After signing in with one, the app is meant to say how many are left: that line is design intent, the app has no such text. ', 1),
    # ---- digits: three tries, "2 tries left", no skip (docs/account.md, D-list "New device approval", lines 113-123 and "Sign-in approval" line 592) ----
    ('acct-device-enter-digits',
     'Nothing is filled in for the person, there is no skip, and Continue turns on at six digits.',
     'Nothing is filled in for the person, there is no skip (docs/account.md, New device approval: “no skip”, and finish is never automatic), and Continue turns on at six digits.', 1),
    ('acct-device-codes-mismatch',
     'The number of tries left is the Engine’s; the screen never says which digit was wrong.',
     'The rule is three tries, and the first wrong entry says “2 tries left” (docs/account.md, New device approval; the app counts its own tries too). The screen is not meant to say which digit was wrong.', 1),
    ('acct-device-codes-mismatch',
     'The trusted device is not told which digits were typed.',
     'The trusted device is not meant to be told which digits were typed.', 1),
    ('acct-device-digits-locked',
     'When the tries run out the request closes on both devices.',
     'When the three tries run out this device shows “Too many tries. This request is closed.” (docs/account.md, Sign-in approval) and the request is meant to close on both devices.', 1),
    ('acct-device-digits-locked',
     'The trusted device’s dialog closes too.',
     'The trusted device’s dialog is meant to close too.', 1),
    # ---- Confirm it's you throttled: no "hour" in the app or docs; the wait is the server's answer, shown by retryText ----
    ('acct-reauth-throttled',
     'After too many tries in an hour the dialog says so with a retry time that counts down live (minutes, then “in under a minute”).',
     'After too many wrong passwords the dialog says “Too many attempts. Try again in 12 minutes.” with a retry time that counts down live (minutes, then “in under a minute”; ConfirmItsYou.tsx, codes.ts retryText). '
     'The wait comes from the server’s answer; no window such as “in an hour” is stated by the app or docs/account.md.', 1),
    # ---- deletion refusal in the sync-paused frames: the app turns Resume off (pauseCopy.ts:24, devices.test.tsx); the Engine's refusal is not stated in docs/account.md ----
    ('sync-paused-reason',
     'Deletion scheduled turns Resume sync off (the Engine refuses until the deletion period ends);',
     'Deletion scheduled turns Resume sync off (pauseCopy.ts: “Resume sync is not available while deletion is scheduled.”);', 1),
    ('sync-paused-reason-deletion',
     'because the Engine refuses to resume until the deletion period ends.',
     'because the app says “Resume sync is not available while deletion is scheduled.” (pauseCopy.ts, devices.test.tsx). Whether the Engine also refuses a resume is not stated in docs/account.md, so that part is design intent.', 1),
    # ---- sign-out: Cancel takes focus (SignOutDialogs.tsx data-dialog-focus on Cancel, Dialog.tsx:34 focuses it; devices.test.tsx "focuses Cancel in the sign-out dialogs, so Enter does not sign out") ----
    ('signout-confirm',
     'The default button is Cancel.',
     'Cancel takes focus when the dialog opens, so Enter does not sign out (SignOutDialogs.tsx, data-dialog-focus; devices.test.tsx: “focuses Cancel in the sign-out dialogs”).', 1),
    ('signout-everywhere',
     'The default button is Cancel.',
     'Cancel takes focus when the dialog opens, so Enter does not sign out (SignOutDialogs.tsx, data-dialog-focus; devices.test.tsx: “focuses Cancel in the sign-out dialogs”).', 1),
    # ---- sign out everywhere: the confirmation rule is the app's (docs/account.md, Sensitive account actions); no "7 days" in the app or docs; the refusal is the app's dialog (SignOutDialogs.tsx) ----
    ('signout-everywhere',
     'that confirmation covers this one action and is used up by its first use.',
     'that confirmation covers this one action and is used up by its first use (docs/account.md, Sensitive account actions).', 1),
    ('signout-everywhere',
     'A device that is still waiting for approval can’t use it. During the 7 days between asking for deletion and the deletion it is refused (signout-everywhere-blocked).',
     'A device that is still waiting for approval is not meant to be able to use it. While deletion is scheduled the dialog only explains and signs no one out (signout-everywhere-blocked; SignOutDialogs.tsx).', 1),
    ('acct-reauth-before-signout-everywhere',
     'the confirmation is used up by its first use.',
     'the confirmation is used up by its first use (docs/account.md, Sensitive account actions).', 1),
    ('signout-everywhere-blocked',
     'While an account is waiting to be deleted (the 7 days after deletion was asked for) the server refuses Sign out everywhere.',
     'While an account is waiting to be deleted the app does not sign everyone out: the dialog only explains (SignOutDialogs.tsx) and the row says “Off while your account is waiting to be deleted.” (SignedInPage.tsx). '
     'Whether the server also refuses is not stated in docs/account.md, so that part is design intent, and so is any length of the waiting period.', 1),
    ('signout-everywhere-done',
     'the account refuses this device’s next request (a 401 the app doesn’t show),',
     'the account is meant to refuse this device’s next request with a 401, which the app answers the way it answers every 401 and does not show (docs/account.md, Unauthorized),', 1),
    ('signout-other-device-removed',
     'with the same 401,',
     'with the same 401 (docs/account.md, the Unauthorized row and “Not in it”),', 1),
    # ---- Code Mode (Beta): "never" / "nothing is written" with no test behind them are softened; those a test enforces are kept and cite it ----
    ('codemode-approval-script', 'so a 64 KiB script never pushes Allow off the screen.',
     'so a long script is not meant to push Allow off the screen (Approval.test.tsx: “keeps the buttons where they were”).', 1),
    ('codemode-approval-script-narrow', 'scroll sideways inside the box, never the page.', 'scroll sideways inside the box, not the page.', 1),
    ('codemode-search', 'Search has no effect of its own and never asks.', 'Search is not meant to have an effect of its own or to ask.', 1),
    ('codemode-describe', 'is listed under Not available, never as an error.',
     'is listed under Not available (LookupBlocks.test.tsx), and is not meant to be an error.', 1),
    ('codemode-run-error-syntax', 'TypeScript type errors never stop a run; only code that does not parse does.',
     'TypeScript type errors are not meant to stop a run; only code that does not parse does (tests.rs: a_syntax_error_is_refused_before_any_run_exists).', 1),
]
for sid in ['codemode-approval', 'codemode-approval-script', 'codemode-approval-several', 'codemode-approval-expired', 'codemode-approval-narrow',
            'codemode-approval-script-narrow', 'codemode-paused', 'codemode-paused-narrow']:
    EDITS.append((sid, VIA_OLD, VIA_NEW, 1))
    EDITS.append((sid, LINK_OLD, LINK_NEW, 1))

# ---- pb-k26 frames whose rule the app does not build (nothing reads the lock, battery, low-power state or a per-profile cadence): Beta -> Planned ----
RELABEL = ['pb-k26-cadence', 'pb-k26-pause-rules', 'pb-k26-paused', 'pb-k26-unavailable']
for sid in RELABEL:
    EDITS.append((sid, '<span class="sbb-label">Beta</span></h2><p>Beta. ', '<span class="sbb-label">Planned</span></h2><p>Planned. ', 1))

# generators that would bring back the old password sentence (app SignUpCard.tsx:239); the pages were fixed in pass 107 by kit/fix_password_stays_sentence.py
OLD_PW, NEW_PW = 'Your password never leaves this device.', 'Your password stays on this computer.'
GENERATORS = ['account.py', 'acct_frames.py']

SPLIT = re.compile(r'(?=<section id=")')
ID = re.compile(r'<section id="([^"]+)"')
TOC = re.compile(r'<nav class="toc".*?</nav>', re.S)


def stage(p):
    k = p.find('<div class="stage"')
    assert k >= 0
    depth = 0
    for m in re.finditer(r'<(/?)div\b', p[k:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return p[k:k + p[k:].index('>', m.start()) + 1]
    raise AssertionError('unbalanced stage')


src = open(PATH, encoding='utf-8').read()
parts = SPLIT.split(src)
ids = [ID.match(p).group(1) for p in parts[1:]]
assert len(ids) == len(set(ids)), 'duplicate section ids'
index = {i: n + 1 for n, i in enumerate(ids)}
for sid, old, new, count in EDITS:
    assert sid in index, 'no section ' + sid


def applied(sid, old, new):
    p = parts[index[sid]]
    return new in p and old not in p.replace(new, '')


def toc_entry(sid, s):
    m = re.search(r'<a href="#%s">([^<]*)</a>' % re.escape(sid), s)
    assert m, 'no TOC entry for ' + sid
    return m


toc_done = all(toc_entry(s, src).group(1).endswith(' (Planned)') for s in RELABEL)
gen_src = {g: open(os.path.join(HERE, g), encoding='utf-8').read() for g in GENERATORS}
gen_done = all(OLD_PW not in t and t.count(NEW_PW) >= 1 for t in gen_src.values())
if all(applied(*e[:3]) for e in EDITS) and toc_done and gen_done:
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(applied(*e[:3]) for e in EDITS) and not toc_done and not any(NEW_PW in t for t in gen_src.values()), 'half applied'

out_parts = list(parts)
for sid, old, new, count in EDITS:
    p = out_parts[index[sid]]
    found = p.count(old)
    assert found == count, 'account specifics: %d found, %d expected in %s: %s' % (found, count, sid, old[:80])
    out_parts[index[sid]] = p.replace(old, new)
for sid in RELABEL:
    m = toc_entry(sid, out_parts[0])
    out_parts[0] = out_parts[0][:m.start(1)] + m.group(1) + ' (Planned)' + out_parts[0][m.end(1):]
out = ''.join(out_parts)

changed = sorted({sid for sid, o, n, c in EDITS})
new_parts = SPLIT.split(out)
assert len(new_parts) == len(parts)
assert [ID.match(p).group(1) for p in new_parts[1:]] == ids
assert out.count('<section id="') == src.count('<section id="') == len(ids)
# TOC: identical once the relabelled entries' suffix is taken away
strip = re.sub(r'(<a href="#(?:%s)">[^<]*?) \(Planned\)</a>' % '|'.join(RELABEL), r'\1</a>', TOC.search(out).group(0))
assert strip == TOC.search(src).group(0) and len(TOC.findall(src)) == 1
a0, b0 = parts[0], new_parts[0]
assert re.sub(r'(<a href="#(?:%s)">[^<]*?) \(Planned\)</a>' % '|'.join(RELABEL), r'\1</a>', b0) == a0
for n, (a, b) in enumerate(zip(parts, new_parts)):
    if n == 0:
        continue
    sid = ids[n - 1]
    if sid in changed:
        assert a != b
        assert stage(a) == stage(b), 'stage changed in a caption-only section ' + sid
    else:
        assert a == b, 'bytes changed outside the edited sections at part %d' % n

gen_out = {}
for g, t in gen_src.items():
    assert t.count(OLD_PW) >= 1 and NEW_PW not in t, g
    gen_out[g] = t.replace(OLD_PW, NEW_PW)
    assert gen_out[g].count(NEW_PW) == t.count(OLD_PW) and gen_out[g].replace(NEW_PW, OLD_PW) == t

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, '(%d edits in %d sections, %d TOC entries; generators not touched)' % (len(EDITS), len(changed), len(RELABEL)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    for g, t in gen_out.items():
        open(os.path.join(HERE, g), 'w', encoding='utf-8').write(t)
    print('ok: %d edits in %d sections, %d TOC entries, %d generators' % (len(EDITS), len(changed), len(RELABEL), len(gen_out)))
