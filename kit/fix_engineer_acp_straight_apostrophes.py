#!/usr/bin/env python3
"""Engineer page: the ACP start_issue sentences use the service's straight apostrophes (lead ruling "code decides").

The service writes the two sentences (orbyn-core agents/driver/acp/mod.rs, origin/main): "<name> isn't signed in. Run <command>, then try again." /
"<name> isn't signed in. Sign in with its own app, then try again." and "Couldn't run <name>. <reason>." with straight apostrophes. The app shows them as sent
(since #1198 the banner is start_issue.message alone). Pass 88 kept typographic ones; this changes only those two sentences, wherever a frame draws or quotes them
(row notes, banners, picker notes, caption quotes). Left as they are: the web's own wording (the path form "Couldn’t run <path>." of ProviderDetail.tsx, the Couldn’t run chip),
"Claude Code isn’t signed in." of english-signedout, and every other sentence.

Idempotent: does nothing once applied. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted; the bytes outside the changed sections are asserted
identical; no frame, id or TOC line changes."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()

NAME = '(?:Kiro|Factory Droid|Kimi Code|Oh My Pi|GLM|Mistral Vibe|&lt;Name&gt;)'
A = re.compile('(' + NAME + ') isn’t signed in\\.')
B = re.compile('Couldn’t run (' + NAME + ')\\.')
SEC_RE = re.compile(r'<section id="([^"]+)">(.*?)</section>', re.S)

# frame id: (isn't signed in, Couldn't run, of them inside the picture)
EXPECT = {"engine-new-list": (2, 2, 1), "engine-new-list-narrow": (2, 2, 1), "engine-new-signin": (3, 1, 1), "engine-new-error": (2, 6, 5),
          "engine-new-kiro-signed-out": (3, 1, 1), "engine-new-droid-error": (2, 2, 1), "engine-acp-list-signed-out": (8, 1, 6), "engine-acp-list-failed": (2, 7, 6),
          "engine-acp-list-failed-narrow": (2, 3, 2), "acp-status-list-mixed": (4, 2, 3), "acp-status-list-signed-out-narrow": (8, 1, 6),
          "engine-acp-kiro-states": (4, 3, 4), "engine-acp-droid-states": (4, 3, 4), "engine-acp-omp-states": (4, 3, 4), "engine-acp-vibe-states": (4, 3, 4),
          "engine-acp-glm-states": (4, 3, 4), "engine-acp-kimi-states": (4, 3, 4), "engine-picker-open-states": (4, 2, 3), "engine-picker-open-narrow": (3, 2, 2),
          "acp-status-picker-states": (4, 4, 5), "acp-status-picker-states-narrow": (3, 2, 2)}

if not A.search(src) and not B.search(src):
    print('already applied: nothing to do')
    sys.exit(0)

n_sections = len(re.findall(r'<section id=', src))
assert n_sections == len(SEC_RE.findall(src))
assert src.count('isn’t signed in') == 77 and src.count('Couldn’t run') == 75
toc = re.findall(r'<a href="#[^"]+">[^<]*</a>', src)
assert not any(A.search(t) or B.search(t) for t in toc)

changed, pictures = {}, set()


def stage_of(sec):
    i = sec.find('class="stage"')
    return sec[i:] if i >= 0 else ''


def fix(sec):
    return B.sub(lambda m: "Couldn't run %s." % m.group(1), A.sub(lambda m: "%s isn't signed in." % m.group(1), sec))


def swap(m):
    sid, old = m.group(1), m.group(0)
    if not (A.search(old) or B.search(old)):
        return old
    new = fix(old)
    assert sid in EXPECT, sid
    na, nb, ns = len(A.findall(old)), len(B.findall(old)), len(A.findall(stage_of(old))) + len(B.findall(stage_of(old)))
    assert (na, nb, ns) == EXPECT[sid], (sid, na, nb, ns)
    changed[sid] = old
    if stage_of(old) != stage_of(new):
        pictures.add(sid)
    return new


out = SEC_RE.sub(swap, src)
assert set(changed) == set(EXPECT)
assert not A.search(out) and not B.search(out)
assert out.count('isn’t signed in') == 1 and out.count('Couldn’t run') == 75 - 56
assert 'Claude Code isn’t signed in. ↵ would run it' in out
assert out.count('isn\'t signed in.') == 76 and out.count("Couldn't run ") == 56
assert len(out.encode('utf-8')) == len(src.encode('utf-8')) - 2 * (76 + 56)  # each fix swaps one 3-byte ’ for a 1-byte '

# bytes outside the changed sections are identical
def strip(text):
    return SEC_RE.sub(lambda m: '<section id="%s"></section>' % m.group(1) if m.group(1) in changed else m.group(0), text)


assert strip(src) == strip(out)
assert [m.group(1) for m in SEC_RE.finditer(src)] == [m.group(1) for m in SEC_RE.finditer(out)]
assert len(re.findall(r'<section id=', out)) == n_sections
assert re.findall(r'<a href="#[^"]+">[^<]*</a>', out) == toc
# every other character of a changed section is untouched: undoing the fix gives the old text back
for m in SEC_RE.finditer(out):
    if m.group(1) in changed:
        back = re.sub("(" + NAME + ") isn't signed in\\.", lambda x: x.group(1) + ' isn’t signed in.', m.group(0))
        back = re.sub("Couldn't run (" + NAME + ")\\.", lambda x: 'Couldn’t run ' + x.group(1) + '.', back)
        assert back == changed[m.group(1)], m.group(1)
for sid in sorted(set(changed) - pictures):
    old = stage_of(changed[sid])
    assert old == stage_of([m.group(0) for m in SEC_RE.finditer(out) if m.group(1) == sid][0]), sid
print('changed %d frames (%d pictures, %d caption-only), 0 TOC lines, %d + %d sentences' % (len(changed), len(pictures), len(changed) - len(pictures), 76, 56))
print('pictures:', ' '.join(sorted(pictures)))
print('caption-only:', ' '.join(sorted(set(changed) - pictures)))
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
else:
    open(PATH, 'w', encoding='utf-8').write(out)
