#!/usr/bin/env python3
"""Unmanaged thread frames read against orbyn-engineering #1205 "unmanaged-modes" (merged; app origin/main a67f53615). Edits 10 + 2 existing frames, adds none, renames no id.

What #1205 changes (core only, crates/orbyn-core): every silent ACP engine (Kiro, Factory Droid, Oh My Pi, Mistral Vibe, GLM, DeepSeek, fx: known.rs asks:false) reports
permission_modes=[no_approvals] (driver/acp/mod.rs); the one-time notice exists for any engine whose driver never asks (notice.rs has_notice); a saved Supervised or Auto edits
mode is refused at run start with 409 engine_mode_refused, allowed ["no_approvals"], AFTER the notice (engine_notice_required) and the saved mode stays (never_asks_tests.rs).
Kimi Code asks, so it stays managed. The web already drew the cards for any engine that answers those two codes (useEngineGate, NoticeCard, ModeRefusedCard, EngineNote).

What the web draws for such an engine (read only): a managed:false engine gets NO mode pick (Composer.tsx accessViewOf(!unmanaged && neverAsks(...)), ComposerBar.tsx,
ComposerContext.tsx, controlsMenu.ts): the context row draws the word Unmanaged with the note "Orbyn cannot ask before Kiro acts.", the model pick carries an Unmanaged label
(ModelPicker.tsx), no profile picker. So the dimmed "No approvals (Kiro)" pick stays Planned (frames unmanaged-thread-open*), and a first-action note row is not drawn (Planned).

Changes:
- unmanaged-thread-first-run, -narrow, unmanaged-thread-mode-refused, -narrow, unmanaged-thread-mode-refused-auto-edits, -narrow (6): Planned -> Beta (h2 and TOC), caption says
  built. The picture loses the dimmed mode pick (the app draws none for an unmanaged engine; the Planned pick lives on in unmanaged-thread-open) and the model pick gains the
  Unmanaged label the app draws. Wording is the app's (already the same); the caption drops the "Planned until unmanaged-modes merges" and "code raises only for Cursor" sentences.
- unmanaged-thread-open, -narrow, unmanaged-thread-first-action, -narrow (4): stay Planned (open-narrow: the hover reason moves 86 px right with the pick). Caption says what is built (the word, the note, the label on the model pick) and what
  is not (the mode pick and its hover reason; the first-action note row). The model pick gains the Unmanaged label. open-narrow said the note was Planned: it is built (#1171).
- acp-status-crew-start-refused, -narrow (2): caption only, the sentence "Planned; the code refuses only a no_approvals engine, Cursor" is now untrue. Stage identical.

Run: python3 kit/fix_engineer_unmanaged_modes_1205.py [--out PATH]. Idempotent (second run prints "already applied"), all-or-none, counts asserted, bytes outside the changed
sections identical (TOC link text of the six relabelled frames aside), ids / TOC links / section count unchanged.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else PATH
src = open(PATH, encoding='utf-8').read()

P = 'unmanaged-thread-'
BETA = [P + 'first-run', P + 'first-run-narrow', P + 'mode-refused', P + 'mode-refused-narrow', P + 'mode-refused-auto-edits', P + 'mode-refused-auto-edits-narrow']
PLANNED = [P + 'open', P + 'open-narrow', P + 'first-action', P + 'first-action-narrow']
CREW = ['acp-status-crew-start-refused', 'acp-status-crew-start-refused-narrow']
ALL = BETA + PLANNED + CREW
assert len(BETA) == 6 and len(PLANNED) == 4 and len(CREW) == 2 and len(set(ALL)) == 12

APP = 'a67f53615'
SHIELD = '<svg class="ic sm"><use href="#i-shield"/></svg>'
MODEL_PICK = '<span class="pick">Kiro · Default<svg class="ic sm"><use href="#i-down"/></svg></span>'
LABEL = '<span class="st warn" style="margin-left:6px;height:18px;padding:0 7px;font-size:11px">Unmanaged</span>'
MODEL_PICK_NEW = '<span class="pick">Kiro · Default' + LABEL + '<svg class="ic sm"><use href="#i-down"/></svg></span>'
MODE_PICK_RE = re.compile(r'<span class="pick" aria-disabled="true" style="opacity:\.62">' + re.escape(SHIELD) + r'(No approvals \(Kiro\)|Supervised|Auto edits)</span>')

NARROW_OPEN = ' In a 640 px window the pick keeps its label and the reason stays on one line.'
NARROW_CARD = ' In a 640 px window the card keeps the same layout.'

CODE_READ = ' Code read (app origin/main %s): web/src/features/thread/composer/{Composer,ComposerBar,ComposerContext,useEngineGate}.tsx, features/cursorthread/{NoticeCard,ModeRefusedCard,EngineNote}.tsx, product/composer/access.ts, product/engines/unmanaged.ts; crates/orbyn-core/src/agents/{driver/acp/mod.rs,engines/notice.rs}, conversation/runs/never_asks_tests.rs (#1205).' % APP

CONTEXT_ROW = ('Under the composer the context row draws the word Unmanaged (a shield-off icon, warning tone) with the note “Orbyn cannot ask before Kiro acts.” where the access control would be (built, #1170 and #1171), '
               'the model pick carries an Unmanaged label (built), and there is no profile picker.')
NO_PICK = ('The app draws no mode pick for an engine marked unmanaged (Composer.tsx: the pick is read only when the engine never asks and is not managed:false), so none is drawn here; the Planned dimmed pick '
           '“No approvals (Kiro)” is unmanaged-thread-open.')


def open_text(narrow):
    return ('Planned. A person opens a thread whose engine acts without Orbyn asking (Kiro here; the words take the engine’s name). Built (Beta), as the app draws it. ' + CONTEXT_ROW + ' '
            'Planned: the thread’s one mode, shown as the pick “No approvals (Kiro)”: dimmed, it cannot be opened, and a one-line reason shows on hover or focus. Since unmanaged-modes (#1205) a silent engine reports '
            'modes=[no_approvals], but the composer draws that pick only for an engine that never asks and is not managed:false, so for Kiro the pick and its hover reason are not built. '
            'There is no Supervised, Auto edits, Auto or Full access row: none describes this engine. No autopilot claim. A read-only history of such a thread is engine-picker-thread-history.'
            + (NARROW_OPEN if narrow else '') + CODE_READ)


def first_action_text(narrow):
    return ('Planned. Continue was pressed and the engine ran a command. The tool row reads like any other and no approval card appears, because Orbyn cannot ask before this engine acts: that is the difference from a managed thread. '
            'Once, under the first row, a neutral note carries the label and the ruled sentence (a plain line, not a warning). It is not repeated on later rows. The note row is not built: the web draws no first-action note for an engine like this '
            '(in the app today a notice row of this kind exists only for a terminal engine: “This engine runs in a terminal. Orbyn cannot review its actions.”). '
            'Built (Beta) in this picture: the word Unmanaged with the note in the context row and the Unmanaged label on the model pick. Planned: the mode pick “No approvals (Kiro)”, as in unmanaged-thread-open; the app draws none for an engine marked unmanaged.'
            + (NARROW_OPEN if narrow else '') + CODE_READ)


def first_run_text(narrow):
    return ('Beta. Built in the app (#1205 and the web cards): the person pressed Send and this engine has not run in this project yet. As for Cursor, one notice sits above the composer, asked once per project, with Continue and Choose another engine '
            '(not Cancel). Send is dimmed and the message stays in the box. The service now answers 409 engine_notice_required for every engine whose driver never asks, not only Cursor (notice.rs, has_notice), and the web draws the card for any engine '
            'that answers it (useEngineGate, NoticeCard). The text is one sentence, “Orbyn cannot ask before Kiro acts.” (the words take the engine’s name); the Cursor sentence about its own sandbox is said for Cursor only (unmanaged.ts). '
            'Continue writes the project’s acknowledgement and sends the message; after it, the thread’s Details Engine row shows that sentence under the engine name (EngineNote; no frame draws that row for an unmanaged engine yet, '
            'cursor-thread-acknowledged-details draws it for Cursor). Order at run start: this notice comes first; only after Continue can engine_mode_refused fire for a saved Supervised or Auto edits mode (unmanaged-thread-mode-refused). '
            + CONTEXT_ROW + ' ' + NO_PICK
            + (NARROW_CARD if narrow else '') + CODE_READ)


def refused_text(mode, narrow):
    return ('Beta. Built in the app (#1205): the thread or the default carries the mode ' + mode + '. Creating the thread still saves it; nothing refuses until a run starts. At run start the core refuses for every engine whose driver never asks '
            '(Kiro, Factory Droid, Oh My Pi, Mistral Vibe, GLM, DeepSeek and fx report modes=[no_approvals]; Kimi Code asks and is not refused): 409 engine_mode_refused with allowed=["no_approvals"], for a saved Supervised or Auto edits mode. '
            'The saved mode is left as it is, never changed silently. The first-run notice comes first (engine_notice_required, unmanaged-thread-first-run): in a project where this engine has not run yet, a person sees that notice, and after Continue, this refusal. '
            'The card’s words are the app’s (ModeRefusedCard.tsx): the title “Kiro can’t start in ' + mode + ' mode” (the mode named as the refusal names it: “Auto edits”, where the picker says “Auto-accept edits”), then for an engine other than Cursor '
            '“Orbyn cannot ask before Kiro acts.” and “It can’t run where approvals are required.” as two sentences, then the line that running without approvals applies to this thread only and is not remembered. '
            'The card sits inline above the composer, the message stays in the box and Send is dimmed. Two actions, as for Cursor: Run this thread without approvals (a person’s action, one turn, this thread only, sent through send-without-approvals; it still needs the notice) '
            'and Choose another engine (opens the engine picker, as in cursor-thread-refused-engine). ' + CONTEXT_ROW + ' ' + NO_PICK + ' '
            'Look, not behaviour: this frame tints the card red with a red title; the app draws it in the neutral selected tint with a title in the text colour, the same as the notice card (cursorthread.css, .ct-notice).'
            + (NARROW_CARD if narrow else '') + CODE_READ)


def text_for(sid):
    narrow = sid.endswith('-narrow')
    key = sid[len(P):].replace('-narrow', '')
    if key == 'open':
        return open_text(narrow)
    if key == 'first-action':
        return first_action_text(narrow)
    if key == 'first-run':
        return first_run_text(narrow)
    return refused_text('Supervised' if key == 'mode-refused' else 'Auto edits', narrow)


def span(text, sid):
    a = text.index('<section id="%s">' % sid)
    return a, text.index('</section>', a) + len('</section>')


def stage_of(h):
    return h[h.index('<div class="stage">'):]


def apply(out):
    for sid in ALL:
        a, b = span(out, sid)
        h = out[a:b]
        m = re.match(r'<section id="[^"]+"><h2>(.*?)</h2><p>(.*?)</p>(<div class="stage">.*)$', h, re.S)
        assert m, sid
        title, para, rest = m.group(1), m.group(2), m.group(3)
        if sid in CREW:
            old = '(Planned; the code refuses only a no_approvals engine, Cursor)'
            new = '(Beta; since #1205 the code refuses every engine that never asks, for a saved Supervised or Auto edits mode)'
            assert para.count(old) == 1, sid
            new_h = '<section id="%s"><h2>%s</h2><p>%s</p>%s' % (sid, title, para.replace(old, new), rest)
            assert stage_of(new_h) == stage_of(h)
        else:
            assert title.endswith(' (Planned)'), (sid, title)
            if sid in BETA:
                title = title[:-len(' (Planned)')] + ' (Beta)'
                assert rest.count(MODEL_PICK) == 1, sid
                rest = rest.replace(MODEL_PICK, MODEL_PICK_NEW)
                assert len(MODE_PICK_RE.findall(rest)) == 1, sid
                rest = MODE_PICK_RE.sub('', rest)
            else:
                assert rest.count(MODEL_PICK) == 1, sid
                assert len(MODE_PICK_RE.findall(rest)) == 1, sid
                rest = rest.replace(MODEL_PICK, MODEL_PICK_NEW)
                if sid == P + 'open-narrow':  # the label moves the mode pick right by 86 px: the hover reason follows it
                    assert rest.count('class="menu" role="tooltip" style="left:100px;') == 1, sid
                    rest = rest.replace('class="menu" role="tooltip" style="left:100px;', 'class="menu" role="tooltip" style="left:186px;')
            new_h = '<section id="%s"><h2>%s</h2><p>%s</p>%s' % (sid, title, text_for(sid), rest)
        assert new_h != h and new_h.count('<div') == new_h.count('</div>') and new_h.count('<span') == new_h.count('</span>'), sid
        out = out[:a] + new_h + out[b:]
    for sid in BETA:  # TOC: (Planned) -> (Beta), the link text of the six
        m = re.search(r'<a href="#%s">([^<]*) \(Planned\)</a>' % re.escape(sid), out)
        assert m, sid
        out = out[:m.start()] + '<a href="#%s">%s (Beta)</a>' % (sid, m.group(1)) + out[m.end():]
    return out


def strip(t):
    for sid in ALL:
        a, b = span(t, sid)
        t = t[:a] + t[b:]
    return t


def h2_of(text, sid):
    a = span(text, sid)[0]
    return text[a:text.index('</h2>', a)]


state = ['(Beta)' in h2_of(src, s) for s in BETA]
if all(state):
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(state)

out = apply(src)
# the second run is a no-op (the state is detected, nothing is rewritten)
# bytes outside the 12 sections are identical, apart from the six TOC link texts
toc_restored = out
for sid in BETA:
    toc_restored = re.sub(r'(<a href="#%s">[^<]*) \(Beta\)</a>' % re.escape(sid), r'\1 (Planned)</a>', toc_restored, count=1)
assert strip(toc_restored) == strip(src)
ids = re.findall(r'<section id="([^"]+)"', out)
assert ids == re.findall(r'<section id="([^"]+)"', src) and len(ids) == len(set(ids))
assert re.findall(r'<a href="#([^"]+)">', out) == re.findall(r'<a href="#([^"]+)">', src)
assert out.count('<section id=') == src.count('<section id=')
open(OUT, 'w', encoding='utf-8').write(out)
print('unmanaged modes #1205: %d frames changed (%d Beta, %d stay Planned, %d caption-only Crew-start-refused)' % (len(ALL), len(BETA), len(PLANNED), len(CREW)))
