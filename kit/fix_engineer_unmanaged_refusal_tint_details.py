#!/usr/bin/env python3
"""Unmanaged refusal card drawn as the app draws it, and one new frame: Details for an unmanaged engine (app origin/main 0c5817adc, read only with `git show`).

1. The refusal card (ModeRefusedCard.tsx + cursorthread.css .ct-notice) is the same box as the notice card: the neutral selected tint (--color-selected), the CircleAlert icon
   (a circle, not the octagon the frames drew) in the text colour, a title in <strong> at weight 600 in the text colour, 10 px between icon and body and 10 px between the body's
   lines (no extra 6 px above the buttons), the quiet line in the muted colour (--color-muted, the frame's --t3), role="group" with an aria-label (not role="alert"). The four frames
   unmanaged-thread-mode-refused, -narrow, unmanaged-thread-mode-refused-auto-edits, -narrow drew a red tint (--red-bg), a red title at weight 500 and an octagon: redrawn, and the
   caption sentence "Look, not behaviour: this frame tints the card red ..." is removed. The captions of unmanaged-thread-first-run and -narrow said no frame draws the unmanaged Engine row: they now name the new frame. cursor-thread-mode-refused (Cursor) is not touched.
2. New frame unmanaged-thread-details, after unmanaged-thread-mode-refused-auto-edits-narrow, in the style of cursor-thread-acknowledged-details. What the app draws for a managed:false
   ACP thread (DetailsPopover.tsx, EngineNote.tsx, DetailsRows, thread-panels.css): the Engine row (label Engine, the engine name in the text colour, a note under it that is the notice
   sentence "Orbyn cannot ask before Kiro acts." once the project answered the notice, the model name before). No approvals or mode row exists in Details. The note is a <small> that the popover
   clips to 190 px with an ellipsis on one line (thread-panels.css .details-popover .drow .dv small; no tooltip).

Run: python3 kit/fix_engineer_unmanaged_refusal_tint_details.py [--out PATH]. Idempotent (second run prints "already applied"), all-or-none, counts asserted, bytes outside the four card
blocks and the new section / TOC link / screen count identical, every old id and TOC anchor stable.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else PATH
src = open(PATH, encoding='utf-8').read()

P = 'unmanaged-thread-'
REFUSED = [P + 'mode-refused', P + 'mode-refused-narrow', P + 'mode-refused-auto-edits', P + 'mode-refused-auto-edits-narrow']
NEW_ID = P + 'details'
AFTER = P + 'mode-refused-auto-edits-narrow'
APP = '0c5817adc'

# ------------------------------------------------------------------ 1. the refusal card
CARD_RE = re.compile(
    r'<div role="alert" style="display:flex;gap:8px;padding:12px 14px;border-radius:12px;background:var\(--red-bg\);font-size:13px;margin:0 28px 8px;max-width:660px">'
    r'<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;margin-top:2px;width:16px;height:16px;color:var\(--red\)">(?:<path d="[^"]*"/>){3}</svg>'
    r'<div style="display:flex;flex-direction:column;gap:4px;align-items:flex-start;min-width:0;flex:1">'
    r'<b style="color:var\(--red\);font-weight:500">(Kiro can’t start in (?:Supervised|Auto edits) mode)</b>'
    r'<span>(Orbyn cannot ask before Kiro acts\. It can’t run where approvals are required\.)</span>'
    r'<span style="color:var\(--t2\)">(Running without approvals applies to this thread only\. Orbyn does not remember it\.)</span>'
    r'<span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:6px">'
    r'<span class="btn" role="button">Run this thread without approvals</span><span class="ghost" role="button">Choose another engine</span></span></div></div>')
# lucide CircleAlert, as ModeRefusedCard draws it (16 px); the frames' own i-info is a 13 px circle with a different glyph
CIRCLE_ALERT = ('<svg class="ic" aria-hidden="true" viewBox="0 0 24 24" style="flex:none;margin-top:2px;width:16px;height:16px"><circle cx="12" cy="12" r="10"/><path d="M12 8v4"/><path d="M12 16h.01"/></svg>')


def card(m):
    title, sentence, quiet = m.group(1), m.group(2), m.group(3)
    return ('<div role="group" aria-label="%s" style="display:flex;align-items:flex-start;gap:10px;padding:12px 14px;border-radius:12px;background:var(--sel);font-size:13px;margin:0 28px 8px;max-width:660px">'
            % title + CIRCLE_ALERT +
            '<div style="display:flex;flex-direction:column;gap:10px;align-items:flex-start;min-width:0;flex:1">'
            '<b style="color:var(--t1);font-weight:600">%s</b><span style="color:var(--t1)">%s</span><span style="color:var(--t3)">%s</span>'
            '<span style="display:flex;gap:8px;align-items:center;flex-wrap:wrap"><span class="btn" role="button">Run this thread without approvals</span><span class="ghost" role="button">Choose another engine</span></span></div></div>'
            % (title, sentence, quiet))


STALE = '(EngineNote; no frame draws that row for an unmanaged engine yet, cursor-thread-acknowledged-details draws it for Cursor)'
FRESH = '(EngineNote; unmanaged-thread-details draws that row, cursor-thread-acknowledged-details draws it for Cursor)'
LOOK_NOTE = (' Look, not behaviour: this frame tints the card red with a red title; the app draws it in the neutral selected tint with a title in the text colour, the same as the notice card '
             '(cursorthread.css, .ct-notice).')


def span_of(text, sid):
    a = text.index('<section id="%s">' % sid)
    return a, text.index('</section>', a) + len('</section>')


def h2_of(text, sid):
    a = span_of(text, sid)[0]
    return text[a:text.index('</h2>', a)]


# ------------------------------------------------------------------ 2. the new frame
CODE_READ = (' Code read (app origin/main %s): web/src/features/thread/details/DetailsPopover.tsx, features/cursorthread/{EngineNote,NoticeCard,api}.ts(x), product/ui/DetailRows.tsx, product/engines/unmanaged.ts, '
             'styles/detailsCard.css, styles/thread-panels.css; crates/orbyn-core/src/agents/engines/notice.rs (#1205).' % APP)

DETAILS_TITLE = 'Unmanaged thread: Details with the Engine row (%s)'


def details_section(base, first_run):
    """The new section, made from cursor-thread-acknowledged-details with asserted swaps."""
    h = base
    m = re.match(r'<section id="cursor-thread-acknowledged-details"><h2>[^<]*</h2><p>.*?</p>(<div class="stage">.*)$', h, re.S)
    assert m
    stage = m.group(1)
    # composer: the model pick with the Unmanaged label replaces the (Planned) mode pick "Auto"; the dimmed "No approvals (Cursor)" pick goes (the app draws no mode pick for managed:false)
    auto = '<span class="pick">Auto<svg class="ic sm"><use href="#i-down"/></svg></span>'
    kiro = ('<span class="pick">Kiro · Default<span class="st warn" style="margin-left:6px;height:18px;padding:0 7px;font-size:11px">Unmanaged</span>'
            '<svg class="ic sm"><use href="#i-down"/></svg></span>')
    dim = '<span class="pick" aria-disabled="true" style="opacity:.62"><svg class="ic sm"><use href="#i-shield"/></svg>No approvals (Cursor)</span>'
    assert stage.count(auto) == 1 and stage.count(dim) == 1
    stage = stage.replace(auto, kiro).replace(dim, '')
    # the context row under the composer, exactly as unmanaged-thread-first-run draws it
    fa = first_run.index('<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;padding:2px 22px 12px')
    fb = first_run.index('</div></main>', fa)
    ctx = first_run[fa:fb]
    assert ctx.count('Unmanaged') == 1 and ctx.count('Orbyn cannot ask before Kiro acts.') == 1 and ctx.endswith('</span></div>')
    pop = '<div class="prpop" role="dialog" aria-label="Thread details"'
    assert stage.count(pop) == 1
    stage = stage.replace(pop, ctx + pop)
    # the Engine row: the name in the row's own ink (the app draws the plain name, not t2) and the notice sentence under it, on one line and clipped as the popover clips it
    row = ('<span class="dv"><span class="row1"><span class="t2">Cursor</span></span><small style="white-space:normal">'
           'Cursor does not ask before acting. Its own sandbox applies.</small></span>')
    assert stage.count(row) == 1
    stage = stage.replace(row, '<span class="dv"><span class="row1">Kiro</span><small>Orbyn cannot ask before Kiro acts.</small></span>')
    assert 'Cursor' not in stage, 'Cursor left in the new stage'
    return stage


DETAILS_TEXT = (
    'Beta. Built in the app (#1205, #1170, #1171): the Details popover of a thread whose engine acts without Orbyn asking (Kiro here; the words take the engine’s name), after the person pressed Continue on the first-run notice '
    '(unmanaged-thread-first-run). Every thread’s Details has an Engine row (DetailsPopover.tsx, EngineNote.tsx), between the other rows and Open in an outside editor: the label Engine, the engine’s name in the row’s own ink, and one line under it. '
    'Until the project has answered the notice that line is the model name; once it has, it is the notice sentence, “Orbyn cannot ask before Kiro acts.” (Cursor keeps its own sentence, cursor-thread-acknowledged-details). '
    'It is a note, not a button, and it is drawn for the engine’s name as plain text. The line is clipped to 190 px on one line with an ellipsis in the popover (no tooltip); this sentence is 173 px and fits, so it reads in full. '
    'Details draws no approvals, mode or access row for any engine: an unmanaged engine has no mode pick (unmanaged-thread-first-run), so there is nothing to show there. The Unmanaged word with its note under the composer and the Unmanaged label on the model pick are as in the first-run frame. '
    'The other Details rows are as in thread-details; the popover shows only the rows turned on in Settings, so Branch, Changes and Open in an outside editor stand for them here. A thread on another engine is cursor-thread-details-other-engine.'
    + CODE_READ)


def apply(text):
    out = text
    for sid in REFUSED:
        a, b = span_of(out, sid)
        h = out[a:b]
        assert len(CARD_RE.findall(h)) == 1, sid
        assert h.count(LOOK_NOTE) == 1, sid
        h2 = CARD_RE.sub(card, h).replace(LOOK_NOTE, '')
        new_card = re.search(r'<div role="group" aria-label="Kiro can’t start.*?(?=<div class="ecomp">)', h2, re.S).group(0)
        assert 'role="alert"' not in h2 and 'var(--red' not in new_card and 'var(--sel)' in new_card and new_card.count('font-weight:600') == 1, sid
        out = out[:a] + h2 + out[b:]
    for sid in (P + 'first-run', P + 'first-run-narrow'):  # their caption said no frame draws the unmanaged Engine row: now one does
        a, b = span_of(out, sid)
        assert out[a:b].count(STALE) == 1, sid
        out = out[:a] + out[a:b].replace(STALE, FRESH) + out[b:]
    ba, bb = span_of(out, 'cursor-thread-acknowledged-details')
    fa, fb = span_of(out, P + 'first-run')
    stage = details_section(out[ba:bb], out[fa:fb])
    assert stage.endswith('</section>')
    sec = '<section id="%s"><h2>%s</h2><p>%s</p>%s' % (NEW_ID, DETAILS_TITLE % 'Beta', DETAILS_TEXT, stage)
    nb = span_of(out, AFTER)[1]
    out = out[:nb] + '\n' + sec + out[nb:]
    anchor = '<a href="#%s">' % AFTER
    assert out.count(anchor) == 1
    k = out.index('</a>', out.index(anchor)) + 4
    out = out[:k] + '<a href="#%s">%s</a>' % (NEW_ID, DETAILS_TITLE % 'Beta') + out[k:]
    m = re.search(r'(\d+) screens, each drawn', out)
    n0 = int(m.group(1))
    assert n0 == src.count('<section id=') and out.count('<section id=') == src.count('<section id=') + 1
    return out.replace('%d screens, each drawn' % n0, '%d screens, each drawn' % (n0 + 1), 1)


if NEW_ID in re.findall(r'<section id="([^"]+)"', src):
    print('already applied: nothing to do')
    sys.exit(0)

out = apply(src)

# --- checks: bytes outside the four card blocks and the three additions are identical
CARD_ANY = re.compile(r'<div role="(?:alert" style="display:flex;gap:8px|group" aria-label="Kiro can’t start).*?(?=<div class="ecomp">)', re.S)


def undo(t):
    for sid in REFUSED:
        a, b = span_of(t, sid)
        h = t[a:b]
        assert len(CARD_ANY.findall(h)) == 1, sid
        t = t[:a] + CARD_ANY.sub('', h).replace(LOOK_NOTE, '') + t[b:]
    for sid in (P + 'first-run', P + 'first-run-narrow'):
        a, b = span_of(t, sid)
        t = t[:a] + t[a:b].replace(FRESH, STALE) + t[b:]
    return t


na, nb = span_of(out, NEW_ID)
rest = out[:na - 1] + out[nb:]  # the "\n" before the new section goes with it
rest = rest.replace('<a href="#%s">%s</a>' % (NEW_ID, DETAILS_TITLE % 'Beta'), '', 1)
n0 = int(re.search(r'(\d+) screens, each drawn', src).group(1))
rest = rest.replace('%d screens, each drawn' % (n0 + 1), '%d screens, each drawn' % n0, 1)
assert undo(rest) == undo(src), 'bytes outside the changed parts differ'
old_ids = re.findall(r'<section id="([^"]+)"', src)
new_ids = re.findall(r'<section id="([^"]+)"', out)
assert [i for i in new_ids if i != NEW_ID] == old_ids and len(new_ids) == len(set(new_ids))
assert new_ids[new_ids.index(AFTER) + 1] == NEW_ID
old_links = re.findall(r'<a href="#([^"]+)">', src)
new_links = re.findall(r'<a href="#([^"]+)">', out)
assert [i for i in new_links if i != NEW_ID] == old_links and new_links.index(NEW_ID) == new_links.index(AFTER) + 1
for sid in REFUSED + [NEW_ID]:
    a, b = span_of(out, sid)
    h = out[a:b]
    assert h.count('<div') == h.count('</div>') and h.count('<span') == h.count('</span>'), sid
open(OUT, 'w', encoding='utf-8').write(out)
print('unmanaged refusal tint + details: %d refusal frames redrawn, 1 new frame (%s, Beta); %d -> %d screens' % (len(REFUSED), NEW_ID, n0, n0 + 1))
