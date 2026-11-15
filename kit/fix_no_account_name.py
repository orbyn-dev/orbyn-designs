#!/usr/bin/env python3
"""No account name anywhere, and the email-code alphabet rule (no 0 O 1 I L U).

Decisions of record (Products Research + Engineering 1's Engine check):
- An account has only its email address. No name field on sign-up, no name row
  or Edit name in Settings > Account, plain greeting "Good morning".
- Email codes are 8 characters from a 30-symbol alphabet with no 0, O, 1, I, L, U.
Edits text and removes rows only. No id is renamed. Idempotent.
Usage: python3 kit/fix_no_account_name.py [--list]  (--list prints changed section ids)
"""
import re, sys, os, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, 'artifacts')

SPLIT = re.compile(r'(?=<section[^>]*\bid=")')
SID = re.compile(r'<section[^>]*\bid="([^"]+)"')


def sub(pattern, repl, s, flags=0):
    return re.sub(pattern, repl, s, flags=flags)

INVITE_NOTE_OLD = 'pasting with or without dashes, in any case, works, and the field turns it into upper case with dashes.'
INVITE_NOTE_NEW = ('pasting with or without dashes, in any case, works, and the field turns it into upper case with dashes. '
                   'The field accepts upper or lower case and ignores hyphens and spaces, and look-alike characters are read as one (O as 0, I and L as 1). '
                   'A generated invite code never contains I, L, O or U (Crockford base32: digits 0 to 9 and letters A to Z without I, L, O, U); '
                   'it is a different alphabet from the 8-character email code (no 0, O, 1, I, L, U).')


def invites(s):
    """Invite samples must use Crockford base32 without I, L, O, U."""
    s = s.replace('K7QM-2XWH-9QXA-LC2D', 'K7QM-2XWH-9QXA-3C2D')
    s = s.replace('H2KY-7DQS-R8NU-3GLC', 'H2KY-7DQS-R8NV-3GKC')
    if INVITE_NOTE_NEW not in s:
        s = s.replace(INVITE_NOTE_OLD, INVITE_NOTE_NEW)
    return s



def planner(s):
    # 1. sign-up: no name field (two markups: filled and optional/empty)
    s = sub(r'<label>Name(?: \(optional\))?</label><div class="field"[^>]*>(?:What should we call you\?|Sam Rivera)</div>', '', s)
    # 2. Settings > Account: no Name row (also the not-saved variant and the loading skeleton)
    s = sub(r'<div class="kv" style="height:44px;border-bottom:1px solid var\(--line\)"><span>Name</span><b>[^<]*(?:<span class="pillx red">Not saved</span>)?</b></div>', '', s)
    # loading skeleton Name row: find the kv with the skeleton bar after label Name
    s = sub(r'<div class="kv" style="height:44px;border-bottom:1px solid var\(--line\)"><span>Name</span><b><i class="sk[^"]*"[^>]*></i></b></div>', '', s)
    s = sub(r'<div class="kv" style="height:44px;border-bottom:1px solid var\(--line\)"><span>Name</span><b>(?:<[^>]*>)*</b></div>', '', s)
    # 3. error banner: it was about saving the name; now a plain refresh failure
    s = s.replace('Couldn’t save your name. You’re still “Sam Rivera” on your other devices.<span class="end"><span class="ghost sm">Discard</span><span class="btn sm">Try again</span></span>',
                  'Couldn’t refresh your account. Showing what this device has.<span class="end"><span class="btn sm">Try again</span></span>')
    # 5. self as a person in lists
    s = s.replace('<span>Sam Rivera (you)</span><b>Owner</b>', '<span>sam@example.com (you)</span><b>Owner</b>')
    s = s.replace('<span class="pm-av">SR</span> Sam Rivera (you)<span class=k>Assigned</span>', '<span class="pm-av">S</span> You<span class=k>Assigned</span>')
    s = s.replace('<span>Assigned to</span><b>Sam Rivera</b>', '<span>Assigned to</span><b>You</b>')
    s = s.replace('<span>Archived by</span><b>Sam Rivera</b>', '<span>Archived by</span><b>You</b>')
    s = s.replace('Reproduce it</span><span class="meta">Sam</span>', 'Reproduce it</span><span class="meta">You</span>')
    s = s.replace('<span class="pm-av">SR</span><span><span style="color:var(--t1)">Yes, doing it after lunch.', '<span class="pm-av">S</span><span><span style="color:var(--t1)">Yes, doing it after lunch.')
    # 6. phone account row
    s = sub(r'(>)SA(</span><span class="what">)Sam Arden(</span><span class="meta">Synced</span>)', r'\1S\2sam@example.com\3', s)
    # 7. prose
    s = s.replace('The greeting is “Good morning, Sam”, or “Good morning” with no name. Morning is',
                  'The greeting is a plain “Good morning” for every account (an account has only its email address, so no name is shown). Morning is')
    s = s.replace('With no account name, which is the case in local-only use or before a name is set, the greeting is just “Good morning” and the sync pill reads “On this device”. With a name it is “Good morning, Sam” and “Synced · N devices” (one device: “Synced · this device”).',
                  'The greeting is a plain “Good morning” for every account: an account has only its email address, so no name is shown. In local-only use the sync pill reads “On this device”; when signed in it reads “Synced · N devices” (one device: “Synced · this device”).')
    s = s.replace('Today · no name, local only', 'Today · local only')
    # greeting (after the prose that quotes it)
    s = s.replace('Good morning, Sam', 'Good morning')
    # phone Today header avatar (account initials)
    s = s.replace('color:var(--t1)">SA</span></div><div class="sub">Saturday 7 November', 'color:var(--t1)">S</span></div><div class="sub">Saturday 7 November')
    # email-code alphabet statements
    s = s.replace('no 0, O, 1 or I', 'no 0, O, 1, I, L or U')
    s = s.replace('The code never has 0, O, 1 or I.', 'The code never has 0, O, 1, I, L or U.')
    return invites(s)


def account(s):
    s = sub(r'<div class="fld "><label>Name \(optional\)</label><div class="inp"><span class="ph">What should we call you\?</span></div></div>', '', s)
    s = sub(r'(<span class="avatar" style="background:var\(--c1\)">)SA(</span><div style="display:flex;flex-direction:column;line-height:1.3"><b style="font-weight:500;color:var\(--t1\)">)Sam Arden(</b><small class="t3" style="font-size:11.5px">)sam@example.com(</small>)',
            r'\1S\2sam@example.com\3Orbyn account\4', s)
    s = s.replace('<span class="sub">Sam Arden · Plus</span>', '<span class="sub">sam@example.com · Plus</span>')
    s = s.replace('<div class="sub">Sam Arden · Plus</div>', '<div class="sub">sam@example.com · Plus</div>')
    s = s.replace('<span class="sub">Sam Arden · sam@example.com</span>', '<span class="sub">sam@example.com</span>')
    s = s.replace('<h3>Good morning, Sam</h3>', '<h3>Good morning</h3>')
    s = s.replace('The only amber is what needs Sam:', 'The only amber is what needs you:')
    s = s.replace('<span class="avatar" style="background:var(--c1)">SA</span><span><span style="color:var(--t1)">Sam Arden</span><br><small class="t3">sam@example.com · organiser</small></span>',
                  '<span class="avatar" style="background:var(--c1)">S</span><span><span style="color:var(--t1)">sam@example.com</span><br><small class="t3">organiser</small></span>')
    s = s.replace('(the code never has 0, O, 1 or I)', '(the code never has 0, O, 1, I, L or U)')
    s = s.replace('no 0, O, 1 or I', 'no 0, O, 1, I, L or U')
    return invites(s)


def notes(s):
    s = s.replace('<span class="avatar" style="background:var(--c1)">SA</span><span>Sam</span>', '<span class="avatar" style="background:var(--c1)">S</span><span>sam@example.com</span>')
    s = s.replace('<b>Signed in as Sam</b><small>sam@example.com · one Orbyn account for all your apps</small>', '<b>Signed in as sam@example.com</b><small>One Orbyn account for all your apps</small>')
    return s


TRANSFORMS = {
    'planner-designs': planner,
    'account-designs': account,
    'notes-designs': notes,
}


def check():
    """Script-verify every code sample against the right alphabet. Exit 1 on a bad sample."""
    import glob
    bad = []
    inv = re.compile(r'(?<![A-Za-z0-9-])[A-Za-z0-9]{4}-[A-Za-z0-9]{4}-[A-Za-z0-9]{4}-[A-Za-z0-9]{4}(?![A-Za-z0-9-])')
    em = re.compile(r'(?<![A-Za-z0-9-])[A-Za-z0-9]{4}-[A-Za-z0-9]{4}(?![A-Za-z0-9-])')
    for path in sorted(glob.glob(os.path.join(ART, '*.html'))):
        name = os.path.basename(path)
        if name in ('engineer-designs.html', 'engineering-phase-0.html'):
            continue  # Engineer is edited in another PR
        txt = open(path, encoding='utf-8').read()
        for c in inv.findall(txt):
            if c.upper() == 'XXXX-XXXX-XXXX-XXXX':
                continue
            if re.search('[ILOUilou]', c):
                bad.append((name, 'invite', c))
        # strip invite samples before looking for 8-char email codes
        rest = inv.sub('', txt)
        for c in em.findall(rest):
            if c in ('XXXX-XXXX', 'ABCD-EFGH') or c.isdigit():
                continue
            if re.fullmatch(r'\d{4}-\d{4}', c):
                continue
            if re.search('[01OILUoilu]', c) and c.upper() == c and re.fullmatch(r'[A-Z0-9]{4}-[A-Z0-9]{4}', c) and name != 'engineering-phase-0.html':
                bad.append((name, 'email-code?', c))
    for b in bad:
        print('BAD', b)
    print('check:', 'FAIL' if bad else 'ok', len(bad))
    return 1 if bad else 0


def section_map(html):
    d = {}
    for part in SPLIT.split(html):
        m = SID.match(part)
        if m:
            d[m.group(1)] = part
    return d


def main():
    if '--check' in sys.argv:
        sys.exit(check())
    listing = '--list' in sys.argv
    changed_all = {}
    for name, fn in TRANSFORMS.items():
        path = os.path.join(ART, name + '.html')
        old = open(path, encoding='utf-8').read()
        new = fn(old)
        if new != old:
            if not listing:
                open(path, 'w', encoding='utf-8').write(new)
        om, nm = section_map(old), section_map(new)
        changed_all[name] = [k for k in nm if om.get(k) != nm[k]]
        print(f'{name}: {"changed" if new != old else "no change"}, {len(changed_all[name])} sections')
    out = os.path.join(ROOT, 'kit', '.no_account_name_changed.json')
    if listing:
        print(json.dumps(changed_all, indent=1))


if __name__ == '__main__':
    main()
