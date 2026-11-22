#!/usr/bin/env python3
"""Engineer page: ONE vocabulary, Beta / Planned (lead ruling, 2026-11-22), and the review-comments send button.

1. "After the beta" becomes "Planned" everywhere a frame uses it (status pills, headings, captions, tooltips); the rules and the classes (a pill, a title, b prose, c css/comment) are in
   kit/after_beta_vocab_lib.py. "come(s) after the beta" reads "is/are Planned"; "Planned, after the beta" reads "Planned". The CSS comment that mentions the phrase (class c) is left.
   Where the change leaves two identical Planned marks in one heading they are merged to one: devices-rename and devices-this-device-detail (the Planned status pill stays) and
   update-tracks-switch / -nightly / -back (the "(Planned)" in the title goes, in the heading and the TOC; the pill stays).
2. Built but hidden: the pill reads Planned and a caption pill reads "built, hidden" (updater-signed-refused, updater-signed-refused-narrow, s-x-maint-updates-notify,
   s-x-about-update-downloaded: built, and drawn only for the build that has an update feed).
3. Review tab: "Send all to engine" sent every draft, even the ones a Filter by file hides. The frames now draw "Send N to engine" (N = the drafts the filter shows; singular "Send 1 to engine"),
   Planned until the app change (Eng 1) merges: a second Planned pill in the heading and one caption sentence. review-forge-filtered draws the filter hiding two of three drafts.

Idempotent: does nothing once no section carries "After the beta" and the Send N captions are there. `--out PATH` writes to PATH and leaves the artifact alone; `--log PATH` writes the change log (json).
All counts asserted; the bytes outside the changed sections are asserted identical (TOC and screen count included: no frame is added or removed)."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import after_beta_vocab_lib as L  # noqa: E402

PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
LOGP = sys.argv[sys.argv.index('--log') + 1] if '--log' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

if not any(re.search(r'[Aa]fter the beta', m.group(2)) for m in re.finditer(r'<section id="([^"]+)">(.*?)</section>', src, re.S)) and 'Planned until Eng 1’s app change merges' in src:
    print('already applied: nothing to do')
    sys.exit(0)

SEC_RE = re.compile(r'<section id="([^"]+)">(.*?)</section>', re.S)
n_sections = len(SEC_RE.findall(src))
assert n_sections == len(re.findall(r'<section id=', src))
TOC_RE = re.compile(r'<a href="#([^"]+)">(.*?)</a>', re.S)
toc_before = TOC_RE.findall(src.split('<nav class="toc"', 1)[1].split('</nav>', 1)[0])
hits_before = len(re.findall(r'[Aa]fter the beta', src))
assert hits_before == 196, hits_before   # 193 "After the beta" + 3 "after the beta"; one more is the CSS comment (class c)

changed = set()
EXTRA = []   # (sid, kind, old, new) for the edits that are not a plain phrase change


def edit_sec(sid, fn):
    global out
    ms = [m for m in SEC_RE.finditer(out) if m.group(1) == sid]
    assert len(ms) == 1, (sid, len(ms))
    m = ms[0]
    new = fn(m.group(0))
    if new != m.group(0):
        changed.add(sid)
        out = out[:m.start()] + new + out[m.end():]


def edit(sid, old, new, count=1, kind='edit'):
    def f(s):
        assert s.count(old) == count, (sid, old[:100], s.count(old))
        EXTRA.append((sid, kind, old[:160], new[:160]))
        return s.replace(old, new)
    edit_sec(sid, f)


def sids():
    return [m.group(1) for m in SEC_RE.finditer(out)]


# ---------------------------------------------------------------- 1. the vocabulary
def _conv(m):
    new = L.convert(m.group(0), m.group(1), 'section')
    if new != m.group(0):
        changed.add(m.group(1))
    return new


out = SEC_RE.sub(_conv, out)
phrase_changes = len(L.LOG)
assert phrase_changes == 195, phrase_changes   # 192 + 3, every hit in a section (the 196th is the CSS comment)

# two identical Planned marks in one heading: merge
PILL_ST = re.compile(r'(<span class="st planned"[^>]*><i class="sd"></i>Planned</span>)<span class="sbb-label">Planned</span>')
for sid in ('devices-rename', 'devices-this-device-detail'):
    def f(s, sid=sid):
        assert len(PILL_ST.findall(s)) == 1, sid
        EXTRA.append((sid, 'merge', 'Planned pill + Planned pill (was After the beta)', 'one Planned pill'))
        return PILL_ST.sub(r'\1', s)
    edit_sec(sid, f)

for sid, title in (('update-tracks-switch', 'Settings · Maintenance: switching to Nightly'),
                   ('update-tracks-nightly', 'Settings · Maintenance: on the Nightly track'),
                   ('update-tracks-back', 'Settings · Maintenance: back to Stable')):
    edit(sid, '<h2>%s (Planned)<span class="sbb-label">Planned</span></h2>' % title, '<h2>%s<span class="sbb-label">Planned</span></h2>' % title, kind='merge')
    old_toc = '<a href="#%s">%s (Planned)</a>' % (sid, title)
    assert out.count(old_toc) == 1, sid
    out = out.replace(old_toc, '<a href="#%s">%s</a>' % (sid, title))
    EXTRA.append((sid, 'merge-toc', old_toc, '<a href="#%s">%s</a>' % (sid, title)))

# ---------------------------------------------------------------- 2. built, hidden
CAP = '<span class="sbb-label" style="color:var(--t2);border-color:var(--line2)">built, hidden</span>'
for sid in ('updater-signed-refused', 'updater-signed-refused-narrow', 's-x-maint-updates-notify', 's-x-about-update-downloaded'):
    def f(s, sid=sid):
        i = s.index('</h2>')
        head = s[:i]
        assert head.endswith('<span class="sbb-label">Planned</span>'), sid
        EXTRA.append((sid, 'caption', 'pill Planned', 'pill Planned + caption "built, hidden"'))
        return head + CAP + s[i:]
    edit_sec(sid, f)

# ---------------------------------------------------------------- 3. Send N to engine (Planned until the app change merges)
OLD_BTN = '<span class="btn" style="height:24px;padding:0 10px;font-size:11.5px">Send all to engine</span>'


def btn(n):
    return OLD_BTN.replace('Send all to engine', 'Send %d to engine' % n)


PLAN = ('Planned until Eng 1’s app change merges: the button reads Send N to engine, N being the drafts the filter shows, and sends only those; '
        'today the app reads Send all to engine and sends every draft, the ones a filter hides too.')


def add_planned(sid, sentence=PLAN):
    def f(s):
        h = '<span class="sbb-label">Beta</span></h2><p>'
        assert s.count(h) == 1, sid
        s = s.replace(h, '<span class="sbb-label">Beta</span><span class="sbb-label">Planned</span></h2><p>')
        i = s.index('</p>')
        EXTRA.append((sid, 'planned', 'pill Beta', 'pills Beta + Planned; caption: ' + sentence[:60]))
        return s[:i] + ' ' + sentence + s[i:]
    edit_sec(sid, f)


def button(sid, n, count=1):
    edit(sid, OLD_BTN, btn(n), count=count, kind='send')


# review-comments-drafts and -mixed: two drafts
edit('review-comments-drafts', '(not sent yet, with Send all to engine)', '(not sent yet, with Send 2 to engine)', kind='send')
edit('review-comments-drafts', 'the agent gets them when Send all to engine is pressed.', 'the agent gets them when Send 2 to engine is pressed.', kind='send')
button('review-comments-drafts', 2)
add_planned('review-comments-drafts', PLAN + ' With a file chosen in Filter by file the count follows the drafts shown (review-forge-filtered).')
edit('review-comments-mixed', '(not sent yet, with Send all to engine)', '(not sent yet, with Send 2 to engine)', kind='send')
button('review-comments-mixed', 2)
add_planned('review-comments-mixed')

# narrow: one draft
edit('review-comments-narrow', 'and Send all to engine moves to its own row.', 'and Send 1 to engine moves to its own row.', kind='send')
button('review-comments-narrow', 1)
add_planned('review-comments-narrow')

# the send dialog: its title says all
OLD_T = 'Review and comments: send all as one message'
NEW_T = 'Review and comments: send the shown drafts as one message'
edit('review-comments-send-confirm', '<h2>%s<span class="sbb-label">Beta</span></h2>' % OLD_T, '<h2>%s<span class="sbb-label">Beta</span></h2>' % NEW_T, kind='send')
assert out.count('<a href="#review-comments-send-confirm">%s</a>' % OLD_T) == 1
out = out.replace('<a href="#review-comments-send-confirm">%s</a>' % OLD_T, '<a href="#review-comments-send-confirm">%s</a>' % NEW_T)
EXTRA.append(('review-comments-send-confirm', 'send-toc', OLD_T, NEW_T))
edit('review-comments-send-confirm', 'Send all to engine confirms the behaviour before it happens: all drafts go as one message',
     'Send 2 to engine confirms the behaviour before it happens: the drafts shown go as one message', kind='send')
button('review-comments-send-confirm', 2)
add_planned('review-comments-send-confirm')
button('review-comments-send-confirm-message', 2)
add_planned('review-comments-send-confirm-message')

# the pull request's threads and the states around it: one draft
for sid in ('review-forge-threads', 'review-forge-loading', 'review-forge-error'):
    button(sid, 1)
    add_planned(sid)

# the filter: three drafts, the filter shows one
OLD_F = '<span>Drafts · 1</span><span class="btn" style="height:24px;padding:0 10px;font-size:11.5px">Send all to engine</span></div>'
DRAFT = ('<div style="margin:0 12px 8px;padding:8px 10px;border-radius:8px;border:1px solid var(--line)"><div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:11.5px">'
         '<span class="mono" style="color:var(--t1)">auth/redirect.ts:31</span><span style="font-size:10.5px;padding:1px 6px;border-radius:6px;border:1px solid var(--line2);color:var(--t2)">Not sent</span>'
         '<span style="font-size:10.5px;padding:1px 6px;border-radius:6px;border:1px solid var(--line2);color:var(--t2);white-space:nowrap">Draft</span></div>'
         '<div style="font-size:12.5px;margin-top:3px;line-height:1.4">Log the refused target.</div>'
         '<div style="display:flex;flex-wrap:wrap;gap:4px;margin-top:6px"><span style="font-size:12px;padding:2px 8px;border-radius:7px;color:var(--t2)">Edit</span>'
         '<span style="font-size:12px;padding:2px 8px;border-radius:7px;color:var(--t2)">Delete</span></div></div>')
edit('review-forge-filtered', OLD_F, '<span>Drafts · 3</span><span class="btn" style="height:24px;padding:0 10px;font-size:11.5px">Send 1 to engine</span></div>' + DRAFT, kind='send')
edit('review-forge-filtered', 'width:380px;height:470px', 'width:380px;height:590px')
edit('review-forge-filtered',
     'and Drafts · 1 shows none (its Send all to engine stays and sends every draft, as the code builds it).',
     'and Drafts · 3 shows one, with Send 1 to engine: the two drafts the filter hides stay drafts and are not sent (their count stays in the head, as the others do).', kind='send')
add_planned('review-forge-filtered', PLAN + ' With the filter showing no draft the button is disabled and reads Send 0 to engine.')
edit('review-forge-narrow', 'No drafts, so no Send all row.', 'No drafts, so no Send row.', kind='send')

# ---------------------------------------------------------------- checks
left = re.findall(r'[Aa]fter the beta', out)
assert len(left) == 1 and 'a muted "After the beta" line inside the terminal drawer' in out, len(left)   # the CSS comment (class c)
assert out.count('Send all to engine') == 9 and 'send all as one' not in out   # only the nine Planned captions say what the app reads today
secs_after = [m.group(1) for m in SEC_RE.finditer(out)]
assert len(secs_after) == n_sections
toc_after = TOC_RE.findall(out.split('<nav class="toc"', 1)[1].split('</nav>', 1)[0])
assert [t[0] for t in toc_after] == [t[0] for t in toc_before] and len(toc_after) == len(toc_before)
# the bytes outside the changed sections: the page minus the changed sections and the TOC is the same
def outside(text):
    t = SEC_RE.sub(lambda m: '' if m.group(1) in changed else m.group(0), text)
    return re.sub(r'<nav class="toc".*?</nav>', '', t, count=1, flags=re.S)
assert outside(src) == outside(out), 'bytes outside the changed sections differ'
print('engineer after-beta vocab: %d sections changed, %d phrase changes, %d other edits' % (len(changed), phrase_changes, len(EXTRA)))
if LOGP:
    json.dump({'phrase': L.LOG, 'extra': EXTRA, 'changed': sorted(changed)}, open(LOGP, 'w'), ensure_ascii=False)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
else:
    open(PATH, 'w', encoding='utf-8').write(out)
