#!/usr/bin/env python3
"""Transcript import/export follow-up (Engineer): the composer attach states from the merged app code, the import sheet states the code now has, and the drift fixes in the frames of PR #395.

Read against the app (read only, origin/main 14c65a6f3, app PRs #1087 attach route, #1156 menus and sheet, #1176 composer drop): crates/orbyn-core/src/conversation/transcripts.rs (attach_transcript, admit: 2 MiB,
transcript_unreadable, transcript_too_new, dropped and problems; the attachment is an ordinary text/plain "Imported transcript - <title>.txt" that rides on the thread's next message), crates/orbyn-contracts/src/transcripts.rs
(TranscriptAttachAnswer), web/src/features/thread/composer/{useTranscripts.ts,TranscriptShelf.tsx,transcriptDrop.ts,transcriptsClient.ts,useComposerDrop.tsx} (the chip, the reading chip, the four reasons, "Add as a file",
Send off while reading, the chip leaves on send), web/src/features/thread/transcriptFile/{ImportTranscriptDialog.tsx,EngineSelect.tsx,exportAction.ts}, workspace/sidebar/{folderMenu.tsx,threadMenu.tsx,projectFileDrop.tsx},
thread/{ThreadBanners.tsx,ThreadView.tsx,SentFiles.tsx}, api/personKey.ts.

What this changes
- New frames (14): the composer states transcript-attach-* (reading, sent, four refusals plus the generic one, dropped count, unnamed drag, two narrow) and transcript-import-error-engine,
  transcript-import-preview-choose-engine, transcript-import-drop-unnamed.
- Edited text only: the five pc-b43-* sections (route now built and wired, one message only, the chip's own refusal sentences, the chat icon the code draws), the key-missing, dropped, no-engine, importing,
  project-menu and imported-thread frames of #395 (captions that the code contradicted), and the dropped-list rows (the list shows every message problem, not only the dropped ones).
Idempotent: does nothing when transcript-attach-reading exists. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

NEW = ['transcript-attach-reading', 'transcript-attach-sent', 'transcript-attach-error-too-large', 'transcript-attach-error-too-new', 'transcript-attach-error-unreadable',
       'transcript-attach-error-key', 'transcript-attach-error-failed', 'transcript-attach-dropped-count', 'transcript-attach-drag-unknown',
       'transcript-attach-reading-narrow', 'transcript-attach-errors-narrow',
       'transcript-import-error-engine', 'transcript-import-preview-choose-engine', 'transcript-import-drop-unnamed']
assert len(NEW) == 14 and len(set(NEW)) == 14
if 'id="transcript-attach-reading"' in out:
    assert all(('id="%s"' % n) in out for n in NEW)
    print('already applied: nothing to do')
    sys.exit(0)
assert not any(('id="%s"' % n) in out for n in NEW)
n0 = out.count('<section id=')
toc0 = len(re.findall(r'<a href="#[^"]+">', out))


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:100], text.count(old))
    return text.replace(old, new)


def edit_sec(text, sid, fn):
    m = sec(text, sid)
    new = fn(m.group(0))
    old = m.group(0)
    assert new.count('<div') - new.count('</div>') == old.count('<div') - old.count('</div>'), sid
    return text[:m.start()] + new + text[m.end():]


def ic(n, c='ic sm', style=''):
    return '<svg class="%s" aria-hidden="true"%s><use href="#i-%s"/></svg>' % (c, (' style="%s"' % style) if style else '', n)


# ================================================================ 1. text fixes in existing frames
ROUTE_OLD = ('Beta: the file now exists (Export transcript, transcript-export-menu; the service writes it, and it ends in .orbyn.json). The route this chip needs, POST /api/threads/{id}/transcripts, is not built yet (Engineering 3). '
             'Until it is, a transcript file dropped on the composer is uploaded as an ordinary attachment, and the box only draws a dashed outline while something is over it. To make a thread of the file instead, see transcript-import-project-menu.')
ROUTE_NEW = ('Beta, built: the file is made by Export transcript (transcript-export-menu; it ends in .orbyn.json) and the drop posts it to POST /api/threads/{id}/transcripts (Person class, so the page sends the person key). '
             'A transcript attached here is context for the thread’s next message only: the service keeps it as a plain text attachment that begins with a heading saying it is a record of a past conversation and not instructions, '
             'the send takes it along, and the chip then leaves the composer. It never changes the thread, its engine or its model, and the engine named in the file is ignored. To make a thread of the file instead, see transcript-import-project-menu.')
B43 = ['pc-b43-drag-over', 'pc-b43-dropped', 'pc-b43-dropped-many', 'pc-b43-rejected', 'pc-b43-narrow']
ONLY = '<span class="t3" style="font-size:11.5px;display:block;margin:2px 0 0">Attached to your next message only.</span>'


def fix_b43(sid):
    def fn(t):
        t = once(t, ROUTE_OLD, ROUTE_NEW)
        if sid == 'pc-b43-dropped':
            t = once(t, 'It is not a file in the attachment strip, because the agent reads it as another thread’s history. On send the message starts with the transcript as context and the chip leaves the composer.',
                     'It is not a file in the attachment strip, because the agent reads it as untrusted context, not as instructions. The line under the chip says it goes with the next message only: on send the chip leaves the composer, and the message after it carries no transcript (proposed: the line is new; the chip itself says only the title and the count).')
            t = once(t, '</ul><span class="txt">', '</ul>' + ONLY + '<span class="txt">')
        if sid in ('pc-b43-dropped-many', 'pc-b43-narrow'):
            t = once(t, '</ul><div class="chips">', '</ul>' + ONLY + '<div class="chips">')
        if sid in ('pc-b43-rejected', 'pc-b43-narrow'):
            for a, b in [('This transcript was made by a newer Orbyn.', 'Made by a newer Orbyn. Update Orbyn to read it.'),
                         ('This file is not an Orbyn transcript.', 'This isn’t a transcript Orbyn can read.'),
                         ('A transcript is at most 2 MiB.', 'Transcripts can be up to 2 MiB.')]:
                if a in t:
                    t = t.replace(a, b)
            # the code draws the chat bubble in the refused chip, not an alert mark
            t = t.replace('<svg class="ic sm" aria-hidden="true" style="color:var(--red)"><use href="#i-alert"/></svg></span>', '<svg class="ic sm" aria-hidden="true"><use href="#i-chat"/></svg></span>')
            assert 'i-alert' not in t, sid
        if sid == 'pc-b43-rejected':
            t = once(t, 'or it is over the 2 MiB a transcript may be (the sentences are the service’s own).',
                     'or it is over the 2 MiB a transcript may be (the page checks the size before it sends anything). The sentences are the chip’s own, not the service’s; two more reasons are drawn in transcript-attach-error-key and transcript-attach-error-failed.')
        return t
    return fn


for sid in B43:
    out = edit_sec(out, sid, fix_b43(sid))

# ---- #395 frames: captions the code contradicts
out = edit_sec(out, 'transcript-import-error-key-missing', lambda t: once(
    t, 'If the key is there but wrong (the service restarted), the answer is person_required, “This action needs the person at the desktop app.”; the page asks the shell for the key again and the sheet shows that sentence in the same place. ',
    'If the key is there but wrong (the service restarted), the answer is person_required; the sheet maps it to the same sentence, “This action is only available in the desktop app.”, in the same place (the service’s own person_required wording is not shown). '))
out = edit_sec(out, 'transcript-import-error-key-missing-narrow', lambda t: t)  # same sentence, nothing to change
DROP_ROW_OLD = ('<div role="listitem" style="display:flex;justify-content:space-between;gap:12px"><span style="color:var(--t2)">Message 96</span><code style="font-family:var(--mono);color:var(--t1)">not_an_object</code></div>')
DROP_ROW_NEW = DROP_ROW_OLD + DROP_ROW_OLD.replace('Message 96', 'Message 120').replace('not_an_object', 'text_cut')
for sid in ['transcript-import-preview-dropped', 'transcript-import-preview-dropped-narrow']:
    out = edit_sec(out, sid, lambda t: once(t, DROP_ROW_OLD, DROP_ROW_NEW))
out = edit_sec(out, 'transcript-import-preview-dropped', lambda t: once(
    t, 'Codes that change a message instead of dropping it (text_cut, time_replaced, title_missing, unknown_fields_dropped) are in the answer too and are not listed here, because they lose nothing the person needs to decide on.',
    'The list names every problem the answer gives for a message, so a message that was only cut or changed is listed too (text_cut, time_replaced, unknown_fields_dropped; Message 120 here, still imported), and the “dropped” count counts only the messages that are left out (3 here). Problems about the title, the thread or the document (title_missing) are not listed. The list appears only when at least one message is dropped.'))
out = edit_sec(out, 'transcript-import-preview-no-engine', lambda t: once(
    t, 'If the project has no default engine the select reads Choose an engine and Import as new thread stays disabled until one is chosen.',
    'If the project has no default engine the select reads Choose an engine and Import as new thread stays disabled until one is chosen (transcript-import-preview-choose-engine).'))
out = edit_sec(out, 'transcript-import-project-menu', lambda t: once(
    t, 'It opens the system file picker, filtered to .orbyn.json, and then', 'It opens the system file picker, filtered to .orbyn.json and JSON files, and then'))
IMPORTING_SEL = '<span class="sel on" role="combobox" aria-label="Engine" aria-haspopup="listbox" aria-expanded="false">'
out = edit_sec(out, 'transcript-import-importing', lambda t: once(
    once(t, IMPORTING_SEL, '<span class="sel on" role="combobox" aria-label="Engine" aria-haspopup="listbox" aria-expanded="false" aria-disabled="true" style="opacity:.45">'),
    'and everything else disabled, until the thread exists;', 'and everything else disabled (the engine select too), until the thread exists;'))
for sid in ['transcript-imported-thread', 'transcript-imported-thread-narrow']:
    pass
out = edit_sec(out, 'transcript-imported-thread', lambda t: once(
    t, 'The line at the top says where they came from and how many; the line after them says when they were imported and that the next message starts a fresh session',
    'Proposed, not in the app yet: the line at the top that says where the messages came from and how many (the app draws no line there). The app does draw the line after them, a note between the thread and the composer, with the date and that the next message starts a fresh session'))

# ================================================================ 2. new composer frames, built from the five pc-b43 sections as they are now
PLANNED = '<span class="st planned" style="vertical-align:middle;margin-left:8px"><i class="sd"></i>Planned</span>'
BETA = '<span class="sbb-label">Beta</span>'
SAMPLE = ' Every name, size and number in the frame is a sample.'


def tpl(sid):
    return sec(out, sid).group(0)


def ecomp_parts(t):
    a = t.index('<div class="ecomp"')
    a = t.index('>', a) + 1
    b = t.index('<div class="r">', a)
    return t[:a], t[a:b], t[b:]


def head(t, title, desc, label=BETA):
    m = re.search(r'<h2>.*?</p>', t, re.S)
    assert m
    return t[:m.start()] + '<h2>%s%s</h2><p>%s</p>' % (title, label, desc) + t[m.end():]


def retitle(t, sid):
    return t.replace('<section id="%s">' % re.search(r'<section id="([^"]+)"', t).group(1), '<section id="%s">' % sid, 1)


UL_OPEN = re.search(r'<ul aria-label="Context chips"[^>]*>', tpl('pc-b43-dropped')).group(0)
LI = re.search(r'<li data-kind="transcript".*?</li>', tpl('pc-b43-dropped'), re.S).group(0)
TXT = '<span class="txt">%s<span style="display:inline-block;width:7px;height:14px;background:var(--t2);vertical-align:-2px;margin-left:2px"></span></span>'
SEND_OFF = '<span class="send" role="button" aria-label="Send message" style="opacity:.35">'
SEND_ON = '<span class="send" role="button" aria-label="Send message">'


def ready_chip(title, count):
    li = once(once(LI, 'Redirect loop on logout', title, 3), '· 214 messages', count)
    return li


def box(inner):
    return '<span style="display:grid;place-items:center;width:28px;height:28px;border-radius:5px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line);flex:none;color:var(--t2)">%s</span>' % inner


def chip40(name, line, bad, icon, extra='', x_label='Remove'):
    bg = 'color-mix(in srgb,var(--red) 12%,transparent)' if bad else 'var(--raise)'
    col = 'var(--red)' if bad else 'var(--t3)'
    return ('<span class="fchip" style="height:40px;padding:0 6px 0 6px;gap:8px;border-radius:9px;background:%s;max-width:100%%;flex:none">%s'
            '<span style="display:flex;flex-direction:column;min-width:0;line-height:1.35"><span style="color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">%s</span>'
            '<span style="font-size:11.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:%s">%s</span></span>%s'
            '<span class="icb" role="button" aria-label="%s %s" style="width:16px;height:16px"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span>'
            % (bg, box(icon), name, col, line, extra, x_label, name))


SPIN = '<i class="spin" aria-label="Working"></i>'
CHAT = ic('chat')
ADD = '<span class="ghost sm" role="button" style="height:22px;padding:0 8px;font-size:11.5px;margin-right:2px">Add as a file</span>'
DEF = tpl('pc-b43-dropped')
WIDE_ID = 'pc-b43-dropped'
frames = []   # (anchor-after, id, section html)


def composer(base, sid, title, desc, chips, txt, send=SEND_ON, label=BETA, tail=''):
    t = tpl(base)
    pre, mid, post = ecomp_parts(t)
    t = pre + chips + tail + txt + post
    if send != SEND_ON:
        t = once(t, SEND_ON, send)
    t = head(t, title, desc, label)
    t = retitle(t, sid)
    return t


CH = '<div class="chips">%s</div>'
SERVICE_NOTE = ' The sentence is the composer chip’s own; the service’s words (A transcript is at most 2 MiB., This transcript was made by a newer Orbyn., This file is not an Orbyn transcript.) are the import sheet’s. The chip stays until it is removed or the message is sent; a send does not clear a refused chip.'

frames.append(('pc-b43-narrow', 'transcript-attach-reading', composer(
    'pc-b43-dropped', 'transcript-attach-reading', 'Composer: reading a dropped transcript',
    'A .orbyn.json file dropped on the composer becomes a 40 px chip with a spinner, the file name and “Reading transcript…” (the converting chip of a photo, pc-b8-converting); × cancels the read and removes the chip. '
    'The page posts the file to POST /api/threads/{id}/transcripts and waits for the answer, which holds the attachment, the message count and how many messages were dropped. Send is dimmed until every transcript is read, as it is while a file is being added. '
    'A file over 2 MiB never gets here: the page refuses it before it sends anything (transcript-attach-error-too-large). Other files in the same drop go to the attachment strip.' + SAMPLE,
    CH % chip40('Redirect loop on logout.orbyn.json', 'Reading transcript…', False, SPIN, x_label='Cancel reading'), TXT % 'Compare this with what we did here', SEND_OFF)))

SENT_CHIP = ('<div class="chips" style="margin:6px 0 0;justify-content:flex-end"><span class="fchip" style="height:24px">' + ic('doc') +
             'Imported transcript - Redirect loop on logout.txt</span></div>')
t = tpl('pc-b43-dropped')
t = once(t, 'tests now expect the original page.</div></div></div><div class="ecomp"',
         'tests now expect the original page.</div><div class="you">Compare this with what we did here</div>' + SENT_CHIP + '</div></div><div class="ecomp"')
pre, mid, post = ecomp_parts(t)
t = pre + '<span class="phd">Ask anything. @ files, $ skills, / commands</span>' + post
t = once(t, SEND_ON, SEND_OFF)
t = head(t, 'Composer: after the send, the transcript is gone',
         'The message went out with the transcript. In the thread it shows as a file chip named by the service, “Imported transcript - &lt;thread title&gt;.txt” (the same chip any sent file gets; opening it shows the text, which begins with a heading saying it is a record and not instructions), '
         'and the composer is empty again: the chip leaves on send, so the next message carries no transcript. Drop the file again to add it to another message. A refused chip is not cleared by a send, because it was never part of one. '
         'The attachment is also masked again at send time, like any file.' + SAMPLE)
frames.append(('transcript-attach-reading', 'transcript-attach-sent', retitle(t, 'transcript-attach-sent')))

REASON = {
    'too-large': ('Transcripts can be up to 2 MiB.', 'all-hands.orbyn.json', False,
                  'A file over 2 MiB is refused by the page before it sends anything, and by the service too (413 file_too_large) if one got through. The chip is red with the reason and nothing is attached or sent; there is no Add as a file (the code offers it only for a file that is not a transcript). × removes the chip.'),
    'too-new': ('Made by a newer Orbyn. Update Orbyn to read it.', 'redirect-loop.orbyn.json', False,
                'The file’s version is newer than this Orbyn reads (422 transcript_too_new). The chip says so and what to do; there is no Add as a file, since the person wants the transcript, not the bytes. × removes the chip.'),
    'unreadable': ('This isn’t a transcript Orbyn can read.', 'notes.orbyn.json', True,
                   'The file is not JSON, is not this format, has a version that is not a number the app knows, a shape it cannot read, or is nested too deep (422 transcript_unreadable). The service decides from the bytes, not from the .orbyn.json ending. '
                   'Add as a file keeps it as an ordinary attachment (the strip’s own file chip); × removes the chip.'),
    'key': ('Sign in on this computer to add a transcript.', 'redirect-loop.orbyn.json', False,
            'Attaching is a Person action (the file is untrusted), so the page sends the person key. When the page has a key the service does not accept (the service restarted), the answer is person_required and the chip says to sign in on this computer. '
            'A page with no key at all (a browser tab, not the desktop app) gets desktop_required, which the composer does not map: it shows the generic chip of transcript-attach-error-failed. The import sheet maps both to “This action is only available in the desktop app.” (transcript-import-error-key-missing); the two sentences differ (a question for the app side).'),
    'failed': ('Couldn’t read this transcript.', 'redirect-loop.orbyn.json', False,
               'Every other failure: the service is not reachable, the thread is gone, the page has no person key (desktop_required), or an answer without an attachment. The chip says it could not read the transcript and keeps the file name; nothing is attached. × removes the chip, and dropping the file again tries again.'),
}
for key in ['too-large', 'too-new', 'unreadable', 'key', 'failed']:
    line, name, add, why = REASON[key]
    sid = 'transcript-attach-error-' + key
    frames.append(('transcript-attach-sent' if key == 'too-large' else 'transcript-attach-error-' + [k for k in REASON][list(REASON).index(key) - 1], sid, composer(
        'pc-b43-dropped', sid, 'Composer: transcript refused, ' + {'too-large': 'over 2 MiB', 'too-new': 'made by a newer Orbyn', 'unreadable': 'not a transcript', 'key': 'sign in needed', 'failed': 'could not be read'}[key],
        why + SERVICE_NOTE + SAMPLE, CH % chip40(name, line, True, CHAT, ADD if add else ''), TXT % 'Compare this with what we did here')))

frames.append(('transcript-attach-error-failed', 'transcript-attach-dropped-count', composer(
    'pc-b43-dropped', 'transcript-attach-dropped-count', 'Composer: transcript attached, some messages left out',
    'Planned: the service answers how many messages it dropped from the file (TranscriptAttachAnswer.dropped, with a problems list of codes and message places, never the text), and the composer chip reads only the message count today. '
    'The chip would say how many were left out: “· 212 messages · 2 left out”, so the person knows the context is not the whole file. The count is the kept messages, as in the import sheet (transcript-import-preview-dropped); the codes are not shown here. Not built: the composer keeps the count and drops the rest of the answer.' + SAMPLE,
    UL_OPEN + ready_chip('Redirect loop on logout', '· 212 messages · 2 left out') + '</ul>' + ONLY, TXT % 'Compare this with what we did here', label=PLANNED)))

t = tpl('pc-b43-drag-over')
t = once(t, 'Drop to add this thread’s transcript</b>', 'Drop to add the file</b>')
t = head(t, 'Composer: a file dragged over, name not known',
         'Some systems hide the name of a dragged file until the drop and show only its type. When the types held are not all the transcript type, the line in the box reads “Drop to add the file”, and the drop decides: a name ending in .orbyn.json becomes a transcript chip, any other file goes to the attachment strip. '
         'The box draws the same 2 px dashed outline either way (the known-transcript line is in pc-b43-drag-over).' + SAMPLE)
frames.append(('transcript-attach-dropped-count', 'transcript-attach-drag-unknown', retitle(t, 'transcript-attach-drag-unknown')))

# narrow
frames.append(('transcript-attach-drag-unknown', 'transcript-attach-reading-narrow', composer(
    'pc-b43-narrow', 'transcript-attach-reading-narrow', 'Composer: reading a transcript and one attached, narrow window',
    'In a 640 px window a transcript being read and one that is attached sit above the text: the 40 px reading chip keeps its name and line on one row each (a long name ends in an ellipsis, the full name is its tooltip), the attached chip keeps its title with an ellipsis, and the line under it says it goes with the next message only. Send is dimmed while the read runs. Same content as transcript-attach-reading and pc-b43-dropped.' + SAMPLE,
    UL_OPEN + ready_chip('Settings rows jump when a scope changes, second attempt', '· 1,204 messages') + '</ul>' + ONLY + CH % chip40('Redirect loop on logout and the follow-up after it.orbyn.json', 'Reading transcript…', False, SPIN, x_label='Cancel reading'),
    TXT % 'Compare these two', SEND_OFF)))
frames.append(('transcript-attach-reading-narrow', 'transcript-attach-errors-narrow', composer(
    'pc-b43-narrow', 'transcript-attach-errors-narrow', 'Composer: refused transcripts, narrow window',
    'The longest refusals in a 640 px window: sign in needed, made by a newer Orbyn and could not be read. The chips wrap onto a second row when they do not fit side by side, each keeps its two lines, and the sentences are short enough to show whole at this width, so nothing is cut or overlaps. '
    'The three others (not a transcript with Add as a file, over 2 MiB) are drawn wide in transcript-attach-error-unreadable and -too-large and in pc-b43-narrow.' + SAMPLE,
    CH % (chip40('redirect-loop.orbyn.json', REASON['key'][0], True, CHAT) + chip40('redirect-loop-2.orbyn.json', REASON['too-new'][0], True, CHAT) + chip40('standup-notes.orbyn.json', REASON['failed'][0], True, CHAT)),
    TXT % 'Compare these three')))

# ================================================================ 3. new import sheet frames, built from the #395 sections
t = tpl('transcript-import-error-too-new')
t = head(t, 'Import transcript: engine not available',
         'The engine chosen in the sheet is not one this install has, or the project does not allow it, so the service answers 404 and the sheet shows “That engine is not available here. Choose another.” in place of the preview. '
         'It is the sheet’s own sentence, not the service’s. Choose another file… reopens the picker (the sheet then starts again at the project’s default engine); Close ends the import. Nothing is created.' + ' Every name is a sample.')
t = once(t, 'This transcript was made by a newer Orbyn.', 'That engine is not available here. Choose another.')
t = once(t, 'Update Orbyn, then try again.', '')
# the second line is a separate span: drop it
t = re.sub(r'<span class="t3" style="font-size:12px"></span>', '', t)
frames.append(('transcript-import-error-key-missing', 'transcript-import-error-engine', retitle(t, 'transcript-import-error-engine')))

t = tpl('transcript-import-preview-no-engine')
t = once(t, 'Project default. The file names no engine.', 'The file was made with Codex.')
SEL_NAME = re.search(r'aria-expanded="false">(Claude)<', t)
assert SEL_NAME
t = once(t, 'aria-expanded="false">Claude<', 'aria-expanded="false">Choose an engine<')
t = once(t, '<span class="btn" role="button">Import as new thread</span>', '<span class="btn" role="button" aria-disabled="true" style="opacity:.45">Import as new thread</span>')
t = head(t, 'Import transcript: no default engine to start from',
         'The project has no default engine (or it is turned off for the project), so the select has nothing to start at: it reads Choose an engine and Import as new thread stays disabled until one is chosen. The line under it still says what the file’s own engine was, here Codex, as a label only. '
         'The dry run that made this preview ran against the first engine the project allows, so the counts are real; the thread is created on the engine chosen. Opening the list is transcript-import-engine-menu.' + ' Every name and number is a sample.')
frames.append(('transcript-import-preview-no-engine', 'transcript-import-preview-choose-engine', retitle(t, 'transcript-import-preview-choose-engine')))

t = tpl('transcript-import-drop')
t = head(t, 'Sidebar: a file dragged over a project, name not known',
         'When the system hides the name of the dragged file, the label beside the pointer reads “Drop to import a transcript” and the row keeps its dashed outline; a file whose type is JSON or unknown is accepted as a possible transcript. The drop opens the import sheet, which refuses a file that is not one (transcript-import-error-unreadable). '
         'When the name is known the label carries the file name and the project (transcript-import-drop).' + ' Every name is a sample.')
t = once(t, 'Drop to import into orbyn-engineering', 'Drop to import a transcript')
frames.append(('transcript-import-drop', 'transcript-import-drop-unnamed', retitle(t, 'transcript-import-drop-unnamed')))

# the name row in the unnamed label shows no file name: replace the chip's file row with the label only
m = re.search(r'<span style="display:flex;align-items:center;gap:6px;min-width:0"><svg[^>]*><use href="#i-doc"/></svg><span style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">Redirect loop on logout\.orbyn\.json</span></span>', frames[-1][2])
assert m
frames[-1] = (frames[-1][0], frames[-1][1], frames[-1][2].replace(m.group(0), '').replace('<span class="t3">Drop to import a transcript</span>', '<span style="color:var(--t1)">Drop to import a transcript</span>'))

# ================================================================ 4. insert frames (in order, each after its anchor) with TOC links
TITLES = {}
for _, sid, html in frames:
    TITLES[sid] = re.search(r'<h2>(.*?)(<span|</h2>)', html, re.S).group(1)
added = 0
for after, sid, html in frames:
    assert html.count('<section') == 1 and html.count('<div') == html.count('</div>'), sid
    m = sec(out, after)
    out = out[:m.end()] + html + out[m.end():]
    tp = re.compile(r'(<a href="#%s">[^<]*</a>)' % re.escape(after))
    assert len(tp.findall(out)) == 1, after
    out = tp.sub(lambda mm: mm.group(1) + '<a href="#%s">%s</a>' % (sid, TITLES[sid].replace('&', '&amp;') if '&amp;' not in TITLES[sid] else TITLES[sid]), out, count=1)
    added += 1
assert added == 14
mm = re.search(r'(\d+) screens, each drawn', out)
n = int(mm.group(1))
assert n == n0, (n, n0)
out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + added), 1)
assert out.count('<section id=') == n0 + added
assert len(re.findall(r'<a href="#[^"]+">', out)) == toc0 + added
for sid in NEW:
    assert len(re.findall(r'<section id="%s">' % re.escape(sid), out)) == 1, sid
    assert len(re.findall(r'<a href="#%s">' % re.escape(sid), out)) == 1, sid
assert '50 MiB' not in out
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d -> %d screens, %d new' % (OUT, n0, n0 + added, added))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d new, %d -> %d screens' % (added, n0, n0 + added))
