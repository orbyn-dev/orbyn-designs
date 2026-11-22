#!/usr/bin/env python3
"""Unmanaged thread, follow-up to kit/fix_engineer_unmanaged_thread.py (lead rulings on #412). Edits 13 existing frames, adds none, renames no id.

1. The notice reads "Orbyn cannot ask before <Engine> acts." (Kiro in the frames). The words "does not ask before acting" and "Not seen asking before it acts." are gone from every
   unmanaged-thread-* frame (and the -narrow twins): the notice, the context-row note, the first-action note, the hover reason on the mode pick, the refusal card. The Cursor
   sentence "Its own sandbox applies." stays dropped.
2. The refusal (unmanaged-thread-mode-refused, -auto-edits, and the twins) is stated for EVERY engine whose capabilities say managed:false: a saved Supervised or Auto edits mode is
   refused and only "No approvals (Kiro)" is offered, as for Cursor (cursor-thread-mode-refused, cursor-thread-mode-picker). Planned: the code does not refuse for these engines today.
   The card keeps the Cursor pattern and its two actions.
3. The word Unmanaged stays beside the mode pick (already drawn: untouched).
4. engine-picker-thread-header and engine-picker-closed (#406) now draw the mode pick "No approvals (Kiro)" in the composer, as unmanaged-thread-open does. engine-picker-new-thread
   drew the word Unmanaged as a pick in the composer row and no mode pick: it now draws the mode pick there and the word in the row under the composer, where DraftView draws it
   (features/onboarding/DraftView/index.tsx, `unmanaged ? <span>Unmanaged</span>`). engine-picker-thread-history has no composer: nothing to change.

Code read (app 7d9e33752, read only): product/composer/access.ts (oneModeLabel "No approvals (X)": BUILT for an engine whose permission_modes offer no_approvals, i.e. Cursor;
neverAsks, refusedModes, refusalSentence), features/thread/composer/Composer.tsx (`accessViewOf(!unmanaged && neverAsks(engine), ...)`: the refusal is not wired to managed:false),
ComposerContext.tsx (the word Unmanaged, BUILT). The app's own strings (oneModeReason, refusalSentence, NoticeCard) still say "does not ask before acting": the frames now differ from
them on purpose, and the app change is Engineering's.

Run: python3 kit/fix_engineer_unmanaged_followup.py. Idempotent: does nothing when every frame already reads as below; all-or-none; counts asserted; bytes outside the 13 changed
sections are untouched (asserted).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
src = open(PATH, encoding='utf-8').read()

P = 'unmanaged-thread-'
KEYS = ['open', 'first-run', 'first-action', 'mode-refused', 'mode-refused-auto-edits']
UT = [P + k + s for k in KEYS for s in ('', '-narrow')]
EP = ['engine-picker-thread-header', 'engine-picker-closed', 'engine-picker-new-thread']
ALL = UT + EP
assert len(ALL) == 13

OLD_NOTE = 'Not seen asking before it acts.'
NEW_SENT = 'Orbyn cannot ask before Kiro acts.'
OLD_PHRASES = ['does not ask before acting', 'does not ask before it acts', OLD_NOTE]

SHIELD = '<svg class="ic sm"><use href="#i-shield"/></svg>'
SHIELD_AT = '<svg class="ic sm" aria-hidden="true"><use href="#i-shield"/></svg>'
MODE_PICK = '<span class="pick" aria-disabled="true" style="opacity:.62">' + SHIELD + 'No approvals (Kiro)</span>'
HIGH = '<span class="pick"><svg class="ic sm"><use href="#i-sparkle"/></svg>High</span>'
SEND_PLAIN = '<span class="send"><svg class="ic"><use href="#i-up"/></svg></span>'
UNMANAGED_WORD = '<span style="display:inline-flex;align-items:center;gap:6px;color:var(--amber-text)">' + SHIELD_AT + '<span>Unmanaged</span></span>'


def span(text, sid):
    a = text.index('<section id="%s">' % sid)
    return a, text.index('</section>', a) + len('</section>')


def swap(text, old, new, n, what):
    assert text.count(old) == n, (what, text.count(old), n, old[:70])
    return text.replace(old, new)


def edit_ut(sid, h):
    key = sid[len(P):].replace('-narrow', '')
    # the context-row note (and the first-action note) say the new sentence
    h = swap(h, '<span>%s</span>' % OLD_NOTE, '<span>%s</span>' % NEW_SENT, 2 if key == 'first-action' else 1, sid + ' note')
    if key == 'open':
        h = swap(h, 'Kiro does not ask before acting, so this thread has one mode.', 'Orbyn cannot ask before Kiro acts, so this thread has one mode.', 1, sid + ' tip')
        h = swap(h, 'Planned beside it: the note “%s” and the mode pick' % OLD_NOTE, 'Planned beside it: the note “%s” and the mode pick' % NEW_SENT, 1, sid + ' desc')
    elif key == 'first-run':
        h = swap(h, '<span style="color:var(--t1)">Kiro does not ask before acting.</span>', '<span style="color:var(--t1)">%s</span>' % NEW_SENT, 1, sid + ' notice')
        h = swap(h, 'The text is the notice’s first sentence; the Cursor sentence about its own sandbox is left out,',
                 'The text is one sentence, “%s” (the words take the engine’s name); the Cursor sentence about its own sandbox is left out,' % NEW_SENT, 1, sid + ' desc')
    elif key == 'first-action':
        h = swap(h, 'because the engine did not ask: that is the difference', 'because Orbyn cannot ask before this engine acts: that is the difference', 1, sid + ' desc')
    else:
        h = swap(h, '<span>Kiro does not ask before acting, so it can’t run where approvals are required.</span>',
                 '<span>Orbyn cannot ask before Kiro acts, so it can’t run where approvals are required.</span>', 1, sid + ' card')
        h = swap(h, 'and the engine does not ask, so the core refuses to start the run (the refusal the core already builds for an engine that offers one mode). ',
                 'and Orbyn cannot ask before the engine acts, so the core refuses to start the run. The refusal covers every engine marked unmanaged (managed:false), not only Cursor: '
                 'a saved Supervised or Auto edits mode is refused and only “No approvals (Kiro)” is offered, as in cursor-thread-mode-picker (not redrawn here). '
                 'Planned: the code does not refuse for these engines today; Engineering builds it. ', 1, sid + ' desc')
    return h


def edit_ep(sid, h):
    if sid in ('engine-picker-thread-header', 'engine-picker-closed'):
        h = swap(h, HIGH + SEND_PLAIN, HIGH + MODE_PICK + SEND_PLAIN, 1, sid + ' pick')
        if sid == 'engine-picker-thread-header':
            h = swap(h, ' Code read (app origin/main 2fe6bdfb6): thread/ThreadView.tsx (header), details/DetailsPopover.tsx.',
                     ' The composer shows the mode pick “No approvals (Kiro)”, dimmed, as in unmanaged-thread-open (Planned: the app draws that pick only for Cursor).'
                     ' Code read (app origin/main 2fe6bdfb6): thread/ThreadView.tsx (header), details/DetailsPopover.tsx.', 1, sid + ' desc')
        else:
            h = swap(h, 'Planned: the Not verified word beside it, which the code does not draw.',
                     'Planned: the Not verified word beside it, which the code does not draw, and the mode pick “No approvals (Kiro)”, dimmed, as in unmanaged-thread-open '
                     '(the app draws that pick only for Cursor).', 1, sid + ' desc')
    else:
        amber_pick = '<span class="pick" style="color:var(--amber-text)">' + SHIELD_AT + 'Unmanaged</span>'
        h = swap(h, amber_pick, MODE_PICK, 1, sid + ' pick')
        h = swap(h, '<div style="display:flex;gap:8px;align-items:center;justify-content:flex-end;padding:2px 22px 10px;font-size:12px"><span class="st"><i class="sd"></i>Not verified</span>',
                 '<div style="display:flex;gap:8px;align-items:center;justify-content:flex-end;padding:2px 22px 10px;font-size:12px">' + UNMANAGED_WORD + '<span class="st"><i class="sd"></i>Not verified</span>',
                 1, sid + ' row')
        h = swap(h, 'Planned: Not verified, which the code does not draw here.',
                 'The word sits in the row under the composer, where DraftView draws it. Planned: Not verified, which the code does not draw here, and the mode pick '
                 '“No approvals (Kiro)” in the composer, dimmed, as in unmanaged-thread-open (the app draws that pick only for Cursor).', 1, sid + ' desc')
    return h


def done(text, sid):
    a, b = span(text, sid)
    h = text[a:b]
    if sid in UT:
        return NEW_SENT in h or 'Orbyn cannot ask before' in h
    return 'No approvals (Kiro)</span>' in h


state = [done(src, s) for s in ALL]
if all(state):
    for s in UT:
        a, b = span(src, s)
        assert not any(p in src[a:b] for p in OLD_PHRASES), s
    print('unmanaged follow-up already applied: nothing to do')
    sys.exit(0)
assert not any(state), [s for s, d in zip(ALL, state) if d]

out = src
for sid in ALL:
    a, b = span(out, sid)
    h = out[a:b]
    new = edit_ut(sid, h) if sid in UT else edit_ep(sid, h)
    assert new != h and new.count('<div') == new.count('</div>'), sid
    out = out[:a] + new + out[b:]

# the ruled words are gone from every unmanaged-thread-* frame
for sid in UT:
    a, b = span(out, sid)
    for p in OLD_PHRASES:
        assert p not in out[a:b], (sid, p)


def strip_sections(t):
    for sid in ALL:
        a, b = span(t, sid)
        t = t[:a] + t[b:]
    return t


# bytes outside the 13 sections are identical
assert strip_sections(out) == strip_sections(src)
ids = re.findall(r'<section id="([^"]+)"', out)
assert len(ids) == len(set(ids)) and ids == re.findall(r'<section id="([^"]+)"', src)
open(PATH, 'w', encoding='utf-8').write(out)
print('unmanaged follow-up: %d frames changed' % len(ALL))
