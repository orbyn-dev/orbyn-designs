"""Transcript export and import: the entry points, the preview sheet, the refusals and the imported thread (Engineer, Beta): 21 new frames, prefix transcript-.

Code decides (orbyn-engineering origin/main, read only; app PR #1073): docs/attachments-transcripts.md "Transcript export and import (B43)", crates/orbyn-contracts/src/transcripts.rs
(TranscriptDocument, TranscriptProblem, TranscriptImportAnswer: `dry_run`, `title`, `message_count`, `dropped`, `problems` with `kind`, `index`, `code`, never the text),
crates/orbyn-core/src/conversation/transcripts.rs (the refusal sentences: "A transcript is at most 2 MiB.", "This transcript was made by a newer Orbyn.", "This file is not an Orbyn transcript.";
a dry run needs an engine: `?engine=` or the file's own, else "engine: name the engine for this thread."), crates/orbynd/src/http/access.rs (person key: "This action is only available in the
desktop app." when the page has no key, "This action needs the person at the desktop app." when it is wrong), web/src/api/personKey.ts (`POST /api/threads/import` sends the key; export is Local),
web/src/features/crew/runpage/download.ts + RunPage.tsx (a file the web saves is a Blob and an anchor, no dialog, and the toast reads "Download started"),
web/src/features/thread/ThreadHeaderMenu.tsx, workspace/sidebar/threadMenu.tsx, folderMenu.tsx (the menus the entries join), generated/Thread.ts (`source`, `imported_at`).
Frames come back as (id, title, description, body) tuples for the section builder."""
import re


def build(src):
    def sec(i):
        m = re.search(r'<section id="%s">.*?</section>' % re.escape(i), src, re.S)
        assert m, i
        return m.group(0)

    def sub(text, old, new, count=1):
        assert text.count(old) == count, (old[:90], text.count(old))
        return text.replace(old, new)

    def ic(n, c='ic sm', style=''):
        return '<svg class="%s" aria-hidden="true"%s><use href="#i-%s"/></svg>' % (c, (' style="%s"' % style) if style else '', n)

    out = []

    def add(sid, title, desc, body):
        assert body.count('<div') == body.count('</div>'), sid
        out.append((sid, title, desc, body))

    # ------------------------------------------------------------ bases
    hm = sec('thread-header-menu')
    a = hm.index('<div class="stage">')
    mi = hm.index('<div class="menu" role="menu" aria-label="Thread menu"')
    BASE = hm[a:mi]                                   # the app, no menu; the caller closes .app and .stage
    assert hm[mi:].endswith('</div></div></section>')
    BASE = sub(BASE, '<main class="emain', '<main style="position:relative" class="emain')
    CLOSE = '</div></div>'
    HEADER_MENU = hm[mi:-len('</div></div></section>')]
    assert HEADER_MENU.count('<div') == HEADER_MENU.count('</div>')

    TITLE = 'Redirect loop on logout'
    FILE = TITLE + '.orbyn.json'

    # ------------------------------------------------------------ export
    COPYROW = '<div class="mi" role="menuitem">' + ic('copy') + 'Copy folder path<span class="k"></span></div>'
    EXPORT_ROW = '<div class="mi on" role="menuitem">' + ic('download') + 'Export transcript<span class="k"></span></div>'
    hmenu = sub(HEADER_MENU, COPYROW, COPYROW + EXPORT_ROW)
    # the menu closes the .app (one div) in the source; the stage div is closed by the section builder's tail
    mhtml = hmenu
    add('transcript-export-menu', 'Thread header menu: Export transcript',
        'The … menu in the thread header gets Export transcript, between Copy folder path and Archive. It saves this thread as a file named after the thread title plus .orbyn.json: Redirect loop on logout.orbyn.json here. '
        'It is a read (Local class): the service answers the file and writes nothing, so there is no dialog and no person key. The web hands the file to the browser, as the Run page does for its page (a Blob and a download link), so the app asks for no name and no folder; where it lands is the system’s download setting. '
        'The messages and the title are redacted by the service whatever the Terminal and Agents switches say, and the project folder and home folder in the text become &lt;project&gt; and ~. Tool calls, reasoning and attachments are not in the file. '
        'The row is always enabled, even while the thread runs (the file holds the messages so far). Proposed: the menu entry is new; the file, the ending and the toast wording are the app’s. Every name is a sample.',
        BASE + mhtml + CLOSE)

    tm = sec('thread-menu')
    ta = tm.index('<div class="stage">')
    t_body = tm[ta:tm.rindex('</section>')]
    un = t_body.index('<div class="undo-notice"')
    t_body = t_body[:un] + '</div></div>'
    COPYS = '<div class="mi "><svg class="ic sm"><use href="#i-copy"/></svg>Copy<span class="k">›</span></div>'
    t_body = sub(t_body, COPYS, COPYS + '<div class="mi on"><svg class="ic sm"><use href="#i-download"/></svg>Export transcript<span class="k"></span></div>')
    add('transcript-export-menu-sidebar', 'Sidebar thread menu: Export transcript',
        'The same entry in the menu of a sidebar thread row (right-click, or the ⋯ on the row), after Copy and before Project settings, so a thread can be exported without opening it. It does the same as the header menu entry (transcript-export-menu). '
        'Proposed: the menu entry is new. Every name is a sample.',
        t_body)

    def toast(inner, extra=''):
        return BASE + '<div class="toast" role="status">%s</div>' % inner + CLOSE

    add('transcript-export-exporting', 'Export transcript: exporting',
        'The menu closes at once and a toast says the file is being made. The export reads the thread’s messages and redacts them, so a long thread takes a moment; the toast stays until the file is handed over. '
        'Proposed: the web has no in-flight toast today (its toasts are one line with an optional icon and button), so “Exporting transcript…” with the small spinner is new. No message text is shown anywhere.',
        toast('<i class="spin" aria-label="Working" style="width:13px;height:13px;border-width:2px;border-color:var(--line2);border-top-color:var(--t1)"></i><span>Exporting transcript…</span>'))
    add('transcript-export-saved', 'Export transcript: saved',
        'The toast reads “Download started”, the wording the Run page toast uses when it hands its file over, and goes after four seconds like any toast. The file is named after the thread title plus .orbyn.json (Redirect loop on logout.orbyn.json); '
        'a title is trimmed to a safe file name. The web cannot see where the system put it, so the toast does not claim a folder.',
        toast(ic('check') + '<span>Download started</span>'))
    add('transcript-export-failed', 'Export transcript: failed',
        'If the service cannot make the file (it is not running, or the thread is gone) the toast says so and offers Try again. Nothing is saved, and the thread is not changed. Proposed: the sentence and the Try again button are new; the toast supports a button (View is the usual one).',
        toast(ic('x', 'ic sm', 'color:var(--red)') + '<span>Couldn’t export the transcript.</span><span class="ta"><span class="ghost sm" role="button">Try again</span></span>'))

    # ------------------------------------------------------------ import entry points
    ENG = ('<div class="nav pr"><svg class="ic sm chv" aria-hidden="true"><use href="#i-down"/></svg><svg class="ic pi" aria-hidden="true" style="color:var(--c1)"><use href="#i-term"/></svg>orbyn-engineering')
    assert BASE.count(ENG) == 1
    HOV = ENG.replace('class="nav pr"', 'class="nav pr hov"')
    pm = ('<div class="menu" role="menu" aria-label="Project menu" style="left:224px;top:372px;width:220px">'
          '<div class="mi" role="menuitem">' + ic('edit') + 'New thread<span class="k"></span></div>'
          '<div class="mi on" role="menuitem">' + ic('doc') + 'Import transcript…<span class="k"></span></div>'
          '<div class="mi" role="menuitem">' + ic('copy') + 'Copy path<span class="k"></span></div>'
          '<div class="mi" role="menuitem">' + ic('gear') + 'Project settings<span class="k"></span></div></div>')
    add('transcript-import-project-menu', 'Project menu: Import transcript…',
        'Right-click a project row in the sidebar. The menu is the app’s folder menu (New thread, Copy path, Project settings, and Grouping when the folder holds several projects) with Import transcript… after New thread. '
        'It lives here because an import creates a thread in a project (the service needs the project; the engine comes from the sheet). It opens the system file picker, filtered to .orbyn.json, and then the preview sheet (transcript-import-reading and after). '
        'There is no entry in the Add project button (that button adds a folder, not a thread), none in Settings and none in the New thread page; a transcript dropped on a project row does the same (transcript-import-drop). '
        'Proposed: the menu entry is new. Every name is a sample.',
        sub(BASE, ENG, HOV) + pm + CLOSE)

    DROP_ROW = ENG.replace('class="nav pr"', 'class="nav pr hov" style="outline:2px dashed var(--t2);outline-offset:-2px"')
    chip = ('<div role="status" style="position:absolute;left:232px;top:352px;z-index:6;max-width:300px;background:var(--main);box-shadow:0 8px 24px rgba(0,0,0,.18),0 0 0 1px var(--line2);border-radius:10px;padding:8px 12px;font-size:12px;color:var(--t1);display:flex;flex-direction:column;gap:2px">'
            '<span style="display:flex;align-items:center;gap:6px;min-width:0">' + ic('doc') + '<span style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">' + FILE + '</span></span>'
            '<span class="t3">Drop to import into orbyn-engineering</span></div>')
    add('transcript-import-drop', 'Sidebar: a transcript dragged over a project',
        'A .orbyn.json file held over a project row in the sidebar. The row gets the 2 px dashed outline the composer draws for a dragged file (pc-b43-drag-over), and a small label beside the pointer names what dropping does: the file name and “Drop to import into orbyn-engineering”. '
        'Dropping opens the same preview sheet as the menu entry. Only a project row is a target, because an import needs a project; a file dropped on the composer stays the composer’s (pc-b43-dropped: attach as context), and anywhere else the drop does nothing. '
        'When the app cannot tell what is held (some systems hide the name until the drop) the label says “Drop to import a transcript” and the sheet refuses a file that is not one (transcript-import-error-unreadable). Proposed: the drop target is new.',
        sub(BASE, ENG, DROP_ROW) + chip + CLOSE)

    # ------------------------------------------------------------ the sheet
    def kv(k, v, vstyle=''):
        return ('<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;font-size:13px;min-height:24px"><span class="t3">%s</span>'
                '<span style="color:var(--t1);text-align:right;min-width:0;%s">%s</span></div>' % (k, vstyle, v))

    def filerow(size='184 KB'):
        return ('<div class="field" style="height:auto;min-height:40px;gap:10px;color:var(--t1);padding:8px 12px">' + ic('doc') +
                '<span style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:13px">' + FILE + '</span>'
                '<span class="t3" style="margin-left:auto;font-size:12px;white-space:nowrap">' + size + '</span></div>')

    def engine(note, name='Claude', open_=False, none=False):
        sel = ('<span class="sel on" role="combobox" aria-label="Engine" aria-haspopup="listbox" aria-expanded="%s">%s%s</span>'
               % ('true' if open_ else 'false', name, ic('down')))
        return ('<div style="display:flex;flex-direction:column;gap:2px">'
                '<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;font-size:13px;min-height:28px"><span class="t3">Engine</span>%s</div>'
                '<span style="font-size:12px;color:var(--t3);text-align:right">%s</span></div>' % (sel, note))

    def problems(rows):
        r = ''.join('<div role="listitem" style="display:flex;justify-content:space-between;gap:12px"><span style="color:var(--t2)">Message %d</span>'
                    '<code style="font-family:var(--mono);color:var(--t1)">%s</code></div>' % row for row in rows)
        return ('<div style="display:flex;flex-direction:column;gap:6px"><div style="display:flex;align-items:center;gap:8px;font-size:13px;color:var(--t1)"><span class="pillx amber">%d dropped</span>'
                '<span class="t3" style="font-size:12px">Their text is not shown. The rest imports.</span></div>'
                '<div role="list" aria-label="Dropped messages" style="border-radius:10px;background:var(--raise);padding:8px 12px;display:flex;flex-direction:column;gap:4px;font-size:12px">%s</div></div>'
                % (len(rows), r))

    SUB = '<p style="font-size:12.5px">Into orbyn-engineering, as a new thread.</p>'
    CANCEL = '<span class="ghost" role="button">Cancel</span>'
    GO = '<span class="btn" role="button">Import as new thread</span>'
    DIS = ' aria-disabled="true" style="opacity:.45"'

    def sheet(inner, acts, narrow=False, base=None, extra=''):
        w = 'width:calc(100%% - 32px);max-width:440px' if narrow else 'width:440px'
        dlg = ('<div class="scrim"><div class="dlg" style="%s;position:relative" role="dialog" aria-label="Import transcript"><h4>Import transcript</h4>%s%s<div class="acts">%s</div>%s</div></div>'
               % (w.replace('%%', '%'), SUB, inner, acts, extra))
        return dlg

    def wide(sh):
        t = BASE
        k = t.rindex('</main>')
        return t[:k] + sh + t[k:] + CLOSE

    READING = ('<div role="status" style="display:flex;align-items:center;gap:8px;font-size:13px;color:var(--t1)"><i class="spin" aria-label="Working" style="width:13px;height:13px;border-width:2px;border-color:var(--line2);border-top-color:var(--t1)"></i>Reading file…</div>')
    add('transcript-import-reading', 'Import transcript: reading the file',
        'The system file picker returns a file (or one is dropped) and the sheet opens at once with its name and size and “Reading file…”. The page sends the file to the service as a dry run (POST /api/threads/import?dry_run=true, with the person key), which checks it and writes nothing. '
        'Import as new thread is disabled until the answer is in; Cancel closes the sheet and nothing is kept. The chip “Reading transcript…” of the composer (pc-b43) is the same wording for the same wait. Proposed: the sheet is new; its fields are the answer’s own.',
        wide(sheet(filerow() + READING, CANCEL + '<span class="btn" role="button"%s>Import as new thread</span>' % DIS)))

    PREVIEW = (kv('Title', TITLE) + kv('Messages', '214'))
    add('transcript-import-preview', 'Import transcript: preview',
        'What the dry run found: the title, how many messages would come in, and the engine. Nothing has been created yet. Import as new thread makes the thread (POST without dry_run) and opens it; Cancel closes the sheet. '
        'The engine select starts at the project’s default engine and is sent as ?engine=; the file’s own engine is only a label, so when it differs the line under the select says so (here the file was made with Codex). '
        'The sheet shows no message text, only the title the service read from the file. Proposed: the sheet is new; the fields are the answer’s title, message_count and dropped.',
        wide(sheet(filerow() + '<div style="display:flex;flex-direction:column;gap:2px">' + PREVIEW + '</div>' + engine('Project default. The file was made with Codex.'), CANCEL + GO)))

    ROWS = [(7, 'unknown_role'), (31, 'text_empty'), (96, 'not_an_object')]
    PD = ('<div style="display:flex;flex-direction:column;gap:2px">' + kv('Title', TITLE) + kv('Messages', '211') + '</div>')
    add('transcript-import-preview-dropped', 'Import transcript: preview with dropped messages',
        'When the file has bad messages the sheet says how many are dropped and why, one line each: the message’s place in the file and the problem code the service gives (unknown_role, text_empty, not_an_object; also text_missing and message_limit). '
        'The text is never shown, because the answer does not carry it. The rest imports: Messages counts only what will be kept (211 here, of 214 in the file). Import as new thread stays enabled. '
        'Codes that change a message instead of dropping it (text_cut, time_replaced, title_missing, unknown_fields_dropped) are in the answer too and are not listed here, because they lose nothing the person needs to decide on. Proposed: the sheet and the list are new.',
        wide(sheet(filerow() + PD + problems(ROWS) + engine('Project default. The file was made with Claude.'), CANCEL + GO)))

    add('transcript-import-importing', 'Import transcript: importing',
        'After Import as new thread the sheet stays up with the button reading Importing… and a spinner, and everything else disabled, until the thread exists; then it closes and the new thread opens (transcript-imported-thread). The request cannot be cancelled once sent, so Cancel is disabled. '
        'Nothing runs: no agent is started, and the thread’s first run starts a fresh session. If the import is refused the sheet shows the reason in place of the preview (transcript-import-error-too-large and the frames after it).',
        wide(sheet(filerow() + '<div style="display:flex;flex-direction:column;gap:2px">' + PREVIEW + '</div>' + engine('Project default. The file was made with Codex.'),
                   '<span class="ghost" role="button"%s>Cancel</span><span class="btn" role="button"%s><i class="spin" aria-hidden="true" style="border-color:rgba(128,128,128,.45);border-top-color:currentColor"></i>Importing…</span>' % (DIS, ' aria-disabled="true" aria-busy="true"'))))

    eng_menu = ('<div class="menu" role="listbox" aria-label="Engine" style="right:22px;top:254px;width:210px">'
                '<div class="mi on" role="option" aria-selected="true">' + ic('check2') + 'Claude<span class="k">Project default</span></div>'
                '<div class="mi" role="option" aria-selected="false"><span style="width:14px;flex:none"></span>Codex<span class="k"></span></div></div>')
    add('transcript-import-engine-menu', 'Import transcript: choosing the engine',
        'The engine select lists the engines this install has and the project allows (the service answers 404 for any other). The project’s default is checked and says so; the file’s own engine gets no mark, because it is only a label. '
        'Choosing one changes what the thread runs on from its first message; the messages already in the file are not re-run.',
        wide(sheet(filerow() + '<div style="display:flex;flex-direction:column;gap:2px">' + PREVIEW + '</div>' + engine('Project default. The file was made with Codex.', open_=True) + '<div aria-hidden="true" style="height:72px"></div>', CANCEL + GO, extra=eng_menu)))

    add('transcript-import-preview-no-engine', 'Import transcript: the file names no engine',
        'A file with no engine of its own (the member is missing or empty) still imports: the select starts at the project’s default engine, and the line says the file names none. Without the select the service would refuse it with “engine: name the engine for this thread.”, '
        'so the sheet always sends an engine. If the project has no default engine the select reads Choose an engine and Import as new thread stays disabled until one is chosen.',
        wide(sheet(filerow() + '<div style="display:flex;flex-direction:column;gap:2px">' + PREVIEW + '</div>' + engine('Project default. The file names no engine.'), CANCEL + GO)))

    # ------------------------------------------------------------ refusals
    def refusal(msg, more):
        sec2 = ('<div class="banner err" role="alert" style="align-items:flex-start">' + ic('alert', 'ic sm', 'flex:none;color:var(--red);margin-top:1px') +
                '<div style="display:flex;flex-direction:column;gap:2px"><span>%s</span>%s</div></div>' % (msg, ('<span class="t3" style="font-size:12px">%s</span>' % more) if more else ''))
        return sec2

    def errframe(narrow=False, msg='', more='', again=True, size='184 KB'):
        acts = ('<span class="ghost" role="button">Choose another file…</span>' if again else '') + '<span class="btn" role="button">Close</span>'
        return sheet(filerow(size) + refusal(msg, more), acts, narrow=narrow)

    TOO_LARGE = ('A transcript is at most 2 MiB.', '')
    NEWER = ('This transcript was made by a newer Orbyn.', 'Update Orbyn, then try again.')
    UNREAD = ('This file is not an Orbyn transcript.', 'It may be damaged, or made by another app.')
    NOKEY = ('This action is only available in the desktop app.', '')
    SVC = 'The words are the service’s own (the sheet shows its message as it comes); the second line is the sheet’s. '
    add('transcript-import-error-too-large', 'Import transcript: over 2 MiB',
        'A file over 2 MiB is refused before it is read in full (413 file_too_large): “A transcript is at most 2 MiB.” The file row above it shows the size that was too much (3.4 MiB). ' + SVC +
        'Choose another file… reopens the picker; Close ends the import. Nothing is created. Export keeps its own file under the limit (it leaves out the oldest messages, which a file says in omitted_earlier), so a file Orbyn wrote imports.',
        wide(errframe(msg=TOO_LARGE[0], more=TOO_LARGE[1], size='3.4 MiB')))
    add('transcript-import-error-too-new', 'Import transcript: made by a newer Orbyn',
        'The file’s version is newer than this Orbyn reads (422 transcript_too_new): “This transcript was made by a newer Orbyn.” The person updates and tries again. ' + SVC + 'It is the same reason the composer chip gives (pc-b43-rejected).',
        wide(errframe(msg=NEWER[0], more=NEWER[1])))
    add('transcript-import-error-unreadable', 'Import transcript: not an Orbyn transcript',
        'A file that is not JSON, is not this format, or has the wrong shape is refused (422 transcript_unreadable): “This file is not an Orbyn transcript.” The service decides from the bytes, never from the file ending, so a renamed file is read too. ' + SVC + 'Nothing is created.',
        wide(errframe(msg=UNREAD[0], more=UNREAD[1])))
    add('transcript-import-error-key-missing', 'Import transcript: only in the desktop app',
        'Importing is a Person action (the file is untrusted), so the page sends the person key. A page with no key (a browser tab, not the desktop app) gets 403 desktop_required: “This action is only available in the desktop app.” '
        'The key is checked before the file is read, so this appears at once, on the dry run, before any preview. Choose another file… is not offered, since another file would meet the same refusal. '
        'If the key is there but wrong (the service restarted), the answer is person_required, “This action needs the person at the desktop app.”; the page asks the shell for the key again and the sheet shows that sentence in the same place. ' + SVC,
        wide(errframe(msg=NOKEY[0], again=False)))

    # ------------------------------------------------------------ narrow sheet frames
    np = sec('pc-b43-narrow')
    na = np.index('<div class="stage">')
    nph = np.index('<div class="tl">')
    NHEAD = np[na:nph]
    NHEAD = sub(NHEAD, '<main class="emain ">', '<main class="emain " style="position:relative">')
    NHEAD = re.sub(r'<h3>.*?</h3>', '<h3><span style="white-space:nowrap">Fix login redirect</span></h3>', NHEAD, count=1, flags=re.S)
    NTL = '<div class="tl"><div class="col" style="gap:16px"><div class="you">Find out why login sends people back to /home.</div></div></div>'

    def narrow(sh):
        return NHEAD + NTL + '</div>' + sh + '</main></div></div></div>'

    NR = [(7, 'unknown_role'), (31, 'text_empty'), (96, 'not_an_object')]
    add('transcript-import-preview-dropped-narrow', 'Import transcript: preview with dropped messages, narrow window',
        'In a 640 px window the sheet keeps its 440 px (it is the window’s width less 16 px on each side only when the window is under 472 px); the rows keep their label left and value right and the codes stay on one line. Same content and states as transcript-import-preview-dropped.',
        narrow(sheet(filerow() + PD + problems(NR) + engine('Project default. The file was made with Claude.'), CANCEL + GO, narrow=True)))
    add('transcript-import-error-key-missing-narrow', 'Import transcript: only in the desktop app, narrow window',
        'The sheet is 440 px wide here, as in a wide window (a window under 472 px makes it the window less 16 px a side); the refusal sentence fits on one line, and a longer one would wrap in the banner and is never cut. Same content as transcript-import-error-key-missing.',
        narrow(errframe(narrow=True, msg=NOKEY[0], again=False)))

    # ------------------------------------------------------------ the imported thread
    k36 = sec('pc-k36-earlier')
    ka = k36.index('<main class="emain ">')
    kb = k36.index('<aside', ka)
    MAIN = k36[ka:kb]
    ta2 = MAIN.index('<div class="tl">')
    te = MAIN.index('<div class="ecomp">')
    TOP = ('<div role="separator" style="align-self:stretch;display:flex;align-items:center;gap:10px;color:var(--t3);font-size:12px"><span style="flex:1;height:1px;background:var(--line)"></span>'
           '<span>Orbyn transcript · 214 messages</span><span style="flex:1;height:1px;background:var(--line)"></span></div>')
    MID = ('<div role="separator" style="align-self:stretch;display:flex;align-items:center;gap:10px;color:var(--t3);font-size:12px"><span style="flex:1;height:1px;background:var(--line)"></span>'
           '<span>Imported 22 Nov · new messages start a fresh session</span><span style="flex:1;height:1px;background:var(--line)"></span></div>')
    TL = ('<div class="tl"><div class="col" style="gap:14px">' + TOP +
          '<div class="you">The logout page redirects back to itself in a loop.</div>'
          '<div class="say">The cookie is cleared after the redirect has already fired, so the next request still looks signed in. I would clear it first.</div>'
          '<div class="you">Do that, then check the sign-in page does the same.</div>'
          '<div class="say">Done: the cookie is cleared before the redirect, and the sign-in page already did it in that order.</div>' + MID + '</div></div>')
    wide_main = MAIN[:ta2] + TL + MAIN[te:]
    wide_main = sub(wide_main, '<main class="emain ">', '<main class="emain ">')
    k_a = k36.index('<div class="stage">')
    k_head = k36[k_a:ka]
    k_tail = k36[kb:k36.rindex('</section>')]
    add('transcript-imported-thread', 'Imported thread: from a transcript file',
        'Import as new thread opens the new thread. Its header carries the Imported pill (the thread has source “orbyn-transcript” and imported_at), and the messages are in the thread itself, as ordinary log events, so they are read-only history: no buttons, no rewind, and they are searchable. '
        'The line at the top says where they came from and how many; the line after them says when they were imported and that the next message starts a fresh session (the agent has not read them: the first run begins a new session, and attaching the transcript as context is the composer’s job, pc-b43-dropped). '
        'There are no tool calls or reasoning in a transcript file (version 1 carries messages only). The thread works in the project’s own folder and the engine chosen in the sheet; the composer is as in any thread. '
        'Unlike a thread imported from Claude Code (pc-k36-earlier) there is no Show earlier: nothing is read from a provider’s history. Every name and number is a sample.',
        k_head + wide_main + k_tail)

    # narrow version
    ph = re.search(r'<div class="ph bar">.*?</div></div>(?=<div class="tl">)', MAIN, re.S).group(0)
    ph = sub(ph, '<span class="icb" role="button" aria-label="Terminal"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg></span><span class="icb on" role="button" aria-label="Show side panel"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>', '')
    ecomp = MAIN[te:MAIN.rindex('</div></div>') + len('</div></div>')]
    ecomp = ecomp[:ecomp.rindex('</div>')]       # drop ecol's closer; narrow builds its own
    nb = np[na:np.index('<div class="ph bar">')]
    nb = sub(nb, '<main class="emain ">', '<main class="emain ">')
    add('transcript-imported-thread-narrow', 'Imported thread: from a transcript file, narrow window',
        'In a 640 px window the sidebar is a drawer and the thread takes the width: the Imported pill stays in the header line, and the two marker lines keep their text on one line each. Same content as transcript-imported-thread.',
        nb + ph + TL + ecomp + '</div></main></div></div></div>')

    return out
