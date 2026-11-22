#!/usr/bin/env python3
"""Cursor refusal card drawn as the app draws it, and the notice/refusal card radius (app origin/main 183fb4ef8, read only with `git show`).

1. The Cursor refusal card (ModeRefusedCard.tsx + cursorthread.css .ct-notice) is the same box as the unmanaged one (pass 96, kit/fix_engineer_unmanaged_refusal_tint_details.py `card`):
   neutral selected tint, CircleAlert in the text colour, <strong> title at weight 600 in the text colour, 10 px gaps, quiet line in --color-muted, role="group" with an aria-label.
   cursor-thread-mode-refused, -narrow, cursor-thread-mode-refused-auto-edits, -narrow drew the red tint, a red weight-500 title, an octagon, 8/4 px gaps, role="alert": redrawn.
   Cursor's words are unchanged (askBeforeFollowOn: "Cursor does not ask before acting, so it can’t run where approvals are required.").
2. Radius: .ct-notice uses var(--radius-xl) = 16 px (tokens.css); the frames drew 12 px. All 14 notice/refusal cards (first-run notice and refusal, Cursor, unmanaged and
   host-cursor-continue-failed frames) now use 16 px.
3. cursor-thread-acknowledged-details is not touched: app #1208 (e951455826) lets the Engine note wrap (3 lines, full text as title), which is what the frame draws.

Run: python3 kit/fix_engineer_cursor_refusal_card_radius.py [--out PATH]. Idempotent (second run prints "already applied"), all-or-none, counts asserted, bytes outside the changed
cards identical, ids / TOC / screen count unchanged.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else PATH
src = open(PATH, encoding='utf-8').read()

CURSOR_REFUSED = ['cursor-thread-mode-refused', 'cursor-thread-mode-refused-narrow', 'cursor-thread-mode-refused-auto-edits', 'cursor-thread-mode-refused-auto-edits-narrow']
UNMANAGED_REFUSED = ['unmanaged-thread-mode-refused', 'unmanaged-thread-mode-refused-narrow', 'unmanaged-thread-mode-refused-auto-edits', 'unmanaged-thread-mode-refused-auto-edits-narrow']
FIRST_RUN = ['cursor-thread-first-run', 'cursor-thread-first-run-narrow', 'host-cursor-continue-failed', 'host-cursor-continue-failed-narrow', 'unmanaged-thread-first-run', 'unmanaged-thread-first-run-narrow']
CARDS = CURSOR_REFUSED + UNMANAGED_REFUSED + FIRST_RUN  # 14
DETAILS = 'cursor-thread-acknowledged-details'  # must stay byte-identical

OLD_CARD_RE = re.compile(
    r'<div role="alert" style="display:flex;gap:8px;padding:12px 14px;border-radius:12px;background:var\(--red-bg\);font-size:13px;margin:0 28px 8px;max-width:660px">'
    r'<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;margin-top:2px;width:16px;height:16px;color:var\(--red\)">(?:<path d="[^"]*"/>){3}</svg>'
    r'<div style="display:flex;flex-direction:column;gap:4px;align-items:flex-start;min-width:0;flex:1">'
    r'<b style="color:var\(--red\);font-weight:500">(Cursor can’t start in (?:Supervised|Auto edits) mode)</b>'
    r'<span>(Cursor does not ask before acting, so it can’t run where approvals are required\.)</span>'
    r'<span style="color:var\(--t2\)">(Running without approvals applies to this thread only\. Orbyn does not remember it\.)</span>'
    r'<span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:6px">'
    r'<span class="btn" role="button">Run this thread without approvals</span><span class="ghost" role="button">Choose another engine</span></span></div></div>')
# lucide CircleAlert at 16 px, exactly as pass 96 drew it
CIRCLE_ALERT = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;margin-top:2px;width:16px;height:16px"><circle cx="12" cy="12" r="10"/><path d="M12 8v4"/><path d="M12 16h.01"/></svg>')
BOX = 'display:flex;align-items:flex-start;gap:10px;padding:12px 14px;border-radius:%dpx;background:var(--sel);font-size:13px;margin:0 28px 8px;max-width:660px'


def card(m, radius=16):
    title, sentence, quiet = m.group(1), m.group(2), m.group(3)
    return ('<div role="group" aria-label="%s" style="%s">' % (title, BOX % radius) + CIRCLE_ALERT +
            '<div style="display:flex;flex-direction:column;gap:10px;align-items:flex-start;min-width:0;flex:1">'
            '<b style="color:var(--t1);font-weight:600">%s</b><span style="color:var(--t1)">%s</span><span style="color:var(--t3)">%s</span>'
            '<span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><span class="btn" role="button">Run this thread without approvals</span><span class="ghost" role="button">Choose another engine</span></span></div></div>'
            % (title, sentence, quiet))


NEW_CARD_BOX = BOX % 16
OLD_CARD_BOX = BOX % 12


def span_of(text, sid):
    a = text.index('<section id="%s">' % sid)
    return a, text.index('</section>', a) + len('</section>')


if src.count(OLD_CARD_BOX) == 0 and 'role="alert" style="display:flex;gap:8px;padding:12px 14px;border-radius:12px' not in src:
    print('already applied: nothing to do')
    sys.exit(0)


def apply(text):
    out = text
    for sid in CURSOR_REFUSED:
        a, b = span_of(out, sid)
        h = out[a:b]
        assert len(OLD_CARD_RE.findall(h)) == 1, sid
        h2 = OLD_CARD_RE.sub(card, h)
        assert 'role="alert"' not in h2 and 'var(--red' not in h2[h2.index('<div role="group"'):h2.index('<div class="ecomp">')] and h2.count(NEW_CARD_BOX) == 1, sid
        out = out[:a] + h2 + out[b:]
    for sid in UNMANAGED_REFUSED + FIRST_RUN:  # the cards of pass 96 and the first-run notice: 12 px -> 16 px
        a, b = span_of(out, sid)
        h = out[a:b]
        assert h.count(OLD_CARD_BOX) == 1 and h.count(NEW_CARD_BOX) == 0, sid
        out = out[:a] + h.replace(OLD_CARD_BOX, NEW_CARD_BOX) + out[b:]
    return out


out = apply(src)


def undo(t):
    """Both versions reduced to one shape: every card drawn as its old self, the caption sentence gone."""
    for sid in CURSOR_REFUSED:
        a, b = span_of(t, sid)
        h = t[a:b]
        t = t[:a] + re.sub(r'<div role="(?:alert|group)" (?:aria-label="[^"]*" )?style="display:flex;.*?(?=<div class="ecomp">)', '', h, count=1, flags=re.S) + t[b:]
    for sid in UNMANAGED_REFUSED + FIRST_RUN:
        a, b = span_of(t, sid)
        t = t[:a] + t[a:b].replace(NEW_CARD_BOX, OLD_CARD_BOX) + t[b:]
    return t


assert undo(out) == undo(src), 'bytes outside the changed parts differ'
assert out.count(NEW_CARD_BOX) == 14 and out.count(OLD_CARD_BOX) == 0 and src.count(OLD_CARD_BOX) == 10
da, db = span_of(src, DETAILS)
na, nb = span_of(out, DETAILS)
assert src[da:db] == out[na:nb], 'details frame changed'
assert re.findall(r'<section id="([^"]+)"', src) == re.findall(r'<section id="([^"]+)"', out)
assert re.findall(r'<a href="#([^"]+)">', src) == re.findall(r'<a href="#([^"]+)">', out)
assert out.count('<section id=') == src.count('<section id=')
assert re.search(r'(\d+) screens, each drawn', out).group(1) == re.search(r'(\d+) screens, each drawn', src).group(1)
for sid in CURSOR_REFUSED:
    a, b = span_of(out, sid)
    h = out[a:b]
    assert h.count('<div') == h.count('</div>') and h.count('<span') == h.count('</span>'), sid
open(OUT, 'w', encoding='utf-8').write(out)
print('cursor refusal card + radius: %d Cursor refusal frames redrawn, %d cards at 16 px, details frame untouched' % (len(CURSOR_REFUSED), len(CARDS)))
