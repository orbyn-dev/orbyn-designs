"""Parity chat, part C: D27 (the attached file viewer's header: Copy contents, Save file, the view toggle) and K36 (an imported thread showing its earlier messages).

Code decides (orbyn-engineering origin/main, read only; docs/parity.md rows D27, K36):
- D27, web/src/features/panels/files/FileViewer.tsx: the bar above a file that is not drawn as the editor (Markdown and other previewable files, archives, Office files, a file too big to read in full) is: the path, Copy contents,
  Add file to message, Save file (a download link), Open in browser (HTML only) and Open in editor; Copy contents and Add file to message are off for a binary, media or truncated file. Copy contents writes the whole text and
  raises the toast "Contents copied", or "Couldn't copy. <reason>"; Save file has no toast today. The Preview, Source and Edit toggle sits under the bar; Edit's Save answers a changed file with "This file changed on disk.
  Reload it before saving." and any other failure as "Couldn't save. <reason>". A plain text file is drawn as the editor, which has no bar: Copy contents and Add file to message are in its ⋯ menu (useFileTabMenu.tsx).
  All of this is built; the only addition is the “Download started” toast on Save file, the one the lightbox Save already raises, which is Planned.
- K36, web/src/features/settings/maintenance/NativeSessions.tsx and Core native_sessions.rs: an import resumes the engine session in a trusted project and copies no messages, so the imported thread opens empty.
  Showing the earlier messages needs core to read them (Engineering 2 and 4), so the earlier messages are Planned.
"""

BETA, PLANNED = 'Beta', 'Planned'
SAMPLE = 'Every name and number in the frame is a sample.'


def frames(L):
    ic = L.ic
    out = []

    def add(sid, title, label, desc, body):
        out.append((sid, title, label, desc, body))

    # ====================================================================== D27
    PD = 'Built in the app (FileViewer.tsx); the frame only draws its states. ' + SAMPLE
    rd = lambda *rows: '<div style="padding:10px 16px 14px;display:flex;flex-direction:column;gap:8px">%s</div>' % ''.join(rows)  # noqa: E731
    h1 = lambda t: '<b style="font-size:15px;font-weight:500;color:var(--t1)">%s</b>' % t  # noqa: E731
    p = lambda t: '<span class="say">%s</span>' % t  # noqa: E731
    li = lambda t: '<span class="say" style="padding-left:14px;position:relative"><span style="position:absolute;left:2px">•</span>%s</span>' % t  # noqa: E731
    preview = rd(h1('Login redirect'), p('After sign-in, people land on the page they were on, as long as it is a page inside the app.'),
                 '<b style="font-size:13px;font-weight:500;color:var(--t1);margin-top:4px">How it works</b>',
                 li('The sign-in link carries <span class="code">next</span>.'), li('<span class="code">inside(next)</span> accepts paths that start with “/”.'), li('Anything else goes to “/”.'))
    source = ('<div class="src" style="padding:6px 12px"><i>1</i># Login redirect\n<i>2</i>\n<i>3</i>After sign-in, people land on the page\n<i>4</i>they were on, as long as it is a page\n<i>5</i>inside the app.\n<i>6</i>\n<i>7</i>## How it works\n'
              '<i>8</i>- The sign-in link carries `next`.\n<i>9</i>- `inside(next)` accepts paths that\n<i>10</i>  start with "/".\n<i>11</i>- Anything else goes to "/".</div>')
    edit_box = lambda extra='': ('<div style="padding:4px 12px 12px;display:flex;flex-direction:column;gap:8px"><div class="src" style="border:1px solid var(--line2);border-radius:10px;padding:8px 10px;white-space:pre-wrap;color:var(--t1)">'  # noqa: E731
                                 '# Login redirect\n\nAfter sign-in, people land on the page they were on, as long as it is a page inside the app. Paths outside the app go to the home page.%s</div>%s'
                                 '<div><span class="btn sm" role="button" style="height:28px">Save</span></div></div>' % (L.caret(), extra))

    def vpanel(bar, seg, body):
        return L.file_panel('README.md', bar + seg + body)

    def tview(panel, extra=''):
        return L.thread(L.tl('<div class="you">Document how the redirect works.</div>', L.steps(L.step_edit('README.md', 12, 0)),
                             '<div class="say">I added a short README that says where people land after sign-in and why.</div>'),
                        L.comp(ph='Ask anything. @ files, $ skills, / commands'), panel=panel, extra=extra)
    tip = '<span class="tipx" role="tooltip" style="position:absolute;right:20px;top:114px;z-index:7">Save file</span>'
    add('pc-d27-header', 'File viewer: the header and the view toggle', BETA,
        'A Markdown file opened from the thread. The bar above it: the path, then Copy contents, Add file to message, Save file (downloads the file as it is on disk) and Open in editor; an HTML file also has Open in browser. '
        'Under the bar the toggle is Preview, Source or Edit; Preview is shown first for a file that has one. Hovering a button names it. ' + PD,
        tview(vpanel(L.viewer_bar('README.md', hover='Save file'), L.seg3('Preview'), preview), tip))
    add('pc-d27-source', 'File viewer: Source', BETA,
        'Source shows the file’s text with line numbers; a line can be commented from here (the comment tool of the file’s Source view). The toggle remembers nothing: a file always opens in Preview, or in Source when it was opened at a line. ' + PD,
        tview(vpanel(L.viewer_bar('README.md'), L.seg3('Source'), source)))
    add('pc-d27-edit', 'File viewer: Edit', BETA,
        'Edit turns the text into a field with one Save button, which is off until something changed. Saving writes the file and goes back to Preview; no toast follows, the changed text is the proof. ' + PD,
        tview(vpanel(L.viewer_bar('README.md'), L.seg3('Edit'), edit_box())))
    add('pc-d27-copied', 'File viewer: contents copied', BETA,
        'Copy contents writes the file’s whole text to the clipboard and the app answers with the toast “Contents copied” (the button is off for the moment it takes). It copies the saved file, not an unsaved edit. ' + PD,
        tview(vpanel(L.viewer_bar('README.md', hover='Copy contents'), L.seg3('Preview'), preview), L.toast('Contents copied', 'ok')))
    add('pc-d27-copy-failed', 'File viewer: copy failed', BETA,
        'When the clipboard refuses, the toast says why in the system’s words: “Couldn’t copy. The clipboard is unavailable.” (or the reason the system gives). Nothing else changes and the button can be pressed again. ' + PD,
        tview(vpanel(L.viewer_bar('README.md', hover='Copy contents'), L.seg3('Preview'), preview), L.toast('Couldn’t copy. The clipboard is unavailable.', 'alert')))

    zrow = lambda ico, name, size='': ('<div class="file" style="cursor:default">%s<span class="nm">%s</span><span class="num">%s</span></div>' % (ic(ico), name, size))  # noqa: E731
    zip_body = ('<div style="display:flex;flex-direction:column;padding:6px 6px 0">%s%s%s%s%s</div>'
                % (zrow('folder', 'playwright/'), zrow('doc', 'playwright/trace.json', '48 kB'), zrow('image', 'playwright/shot-1.png', '612 kB'), zrow('image', 'playwright/shot-2.png', '590 kB'), zrow('doc', 'run.log', '12 kB')))
    add('pc-d27-copy-off', 'File viewer: nothing to copy', BETA,
        'A file with no text to copy (an archive, a picture, a binary file, or one too big to read in full) keeps the bar and dims Copy contents and Add file to message; Save file and Open in editor stay, and the size sits by the path. '
        'The buttons carry no reason today; their names say what they do. ' + PD,
        L.thread(L.tl('<div class="you">Attach the trace from the failed run.</div>', L.steps(L.step_read(1))), L.comp(ph='Ask anything. @ files, $ skills, / commands'),
                 panel=L.file_panel('trace.zip', L.viewer_bar('playwright-report/trace.zip', copy_dis=True, size='1.4 MB') + zip_body)))
    add('pc-d27-save-file', 'File viewer: Save file', PLANNED,
        'Save file downloads the file to the computer’s downloads folder, as it is on disk. It raises no toast today, so a press looks like nothing happened; Planned: the same toast the lightbox’s Save already shows, “Download started”. '
        'The toast is the only part of this frame that is not built. ' + SAMPLE,
        tview(vpanel(L.viewer_bar('README.md', hover='Save file'), L.seg3('Preview'), preview), L.toast('Download started', 'download')))
    err = '<p role="alert" style="margin:0;font-size:12.5px;color:var(--red)">This file changed on disk. Reload it before saving.</p>'
    add('pc-d27-save-error', 'File viewer: can’t save an edit', BETA,
        'Saving refused. When the file changed on disk after it was opened the line under the field says “This file changed on disk. Reload it before saving.”; any other failure reads “Couldn’t save.” followed by the reason. '
        'The text stays in the field so nothing typed is lost, and Save stays on. ' + PD,
        tview(vpanel(L.viewer_bar('README.md'), L.seg3('Edit'), edit_box(err))))

    # the editor's own tab menu (a plain text file has no bar)
    code = ('<div class="src" style="padding:6px 12px"><i>14</i><span class="k">export function</span> after(req) {\n<i>15</i>  const next = req.query.next\n<i>16</i>  return inside(next) ? next : <span class="s">"/"</span>\n<i>17</i>}</div>')
    ed_body = ('<div style="display:flex;align-items:center;gap:8px;padding:8px 12px"><span class="mono t2">auth/redirect.ts</span></div>' + code)
    menu = ('<div class="menu" role="menu" aria-label="Editor tab" style="right:10px;top:84px;width:276px;left:auto;z-index:8">'
            '<div class="mi" role="menuitem">%s Copy path<span class="k"></span></div><div class="mi" role="menuitem">%s Copy relative path<span class="k"></span></div><div class="msep"></div>'
            '<div class="mi on" role="menuitem">%s Copy contents<span class="k"></span></div><div class="mi" role="menuitem">%s Add file to message<span class="k"></span></div><div class="msep"></div>'
            '<div class="mi" role="menuitem">%s Open in an outside editor<span class="k">Cursor ›</span></div><div class="msep"></div><div class="mi" role="menuitem">%s Close tab<span class="k"></span></div></div>'
            % (ic('copy'), ic('copy'), ic('copy'), ic('clip'), ic('edit'), ic('x')))
    add('pc-d27-tab-menu', 'Editor tab menu: Copy contents', BETA,
        'A plain text file opens in the editor, which has no bar, so the same two actions are in the tab’s ⋯ menu: Copy contents (the saved file, with the same toast) and Add file to message. They appear only for a file open in the editor. '
        'This menu replaces the one drawn in “Editor: the tab’s more menu and the editor picker”, which has no Reveal in the left bar here: the app does not offer it yet. ' + PD,
        tview(L.file_panel('redirect.ts', ed_body, 'redirect.ts'), menu))
    # narrow: the file fills the window
    add('pc-d27-narrow', 'File viewer, narrow window', BETA,
        'In a 640 px window the file takes the whole width, with the same bar, toggle and toast. The path ends in an ellipsis (the full path is its tooltip) so the four buttons never move. ' + PD,
        L.app_narrow('<div class="ecol" style="grid-column:1/-1"><div class="ph bar"><h3>README.md</h3><span class="sub"><span class="hm">%sfix/login</span></span><div class="acts"><span class="icb" role="button" aria-label="Close side panel">%s</span></div></div>%s%s%s</div>'
                     % (ic('branch'), ic('x'), L.viewer_bar('docs/guides/auth/login-redirect-and-return-paths-for-every-sign-in-flow/README.md', hover='Copy contents'), L.seg3('Preview'), preview), extra=L.toast('Contents copied', 'ok')))

    # ====================================================================== K36
    PK = ('Planned: an import resumes the agent’s own session in the project and copies no messages, so an imported thread opens empty today. Showing the earlier messages needs core to read them from the provider’s history '
          '(Engineering 2 and 4); the web only draws them. Nothing is changed in the provider’s own history. ' + SAMPLE)
    tag = '<span class="pillx" style="height:20px">%sImported</span>' % ic('download', 'ic sm', 'width:12px;height:12px')

    def divider(text, action=''):
        return ('<div role="separator" style="align-self:stretch;display:flex;align-items:center;gap:10px;color:var(--t3);font-size:12px"><span style="flex:1;height:1px;background:var(--line)"></span>'
                '<span>%s</span>%s<span style="flex:1;height:1px;background:var(--line)"></span></div>' % (text, action))
    earlier = [
        '<div class="you">The logout page redirects back to itself in a loop.</div>',
        L.steps(L.step_read(3)),
        '<div class="say">The cookie is cleared after the redirect has already fired, so the next request still looks signed in. I would clear it first.</div>',
        '<div class="you">Do that, then check the sign-in page does the same.</div>',
        L.steps(L.step_edit('auth/logout.ts', 4, 1)),
    ]
    now = ['<div class="you">Add a test that fails without the fix.</div>', L.steps('<i class="spin" aria-label="Working"></i>Reading auth/logout.test.ts')]
    comp = L.comp(ph='Ask anything. @ files, $ skills, / commands')

    add('pc-k36-earlier', 'Imported thread: the earlier messages', PLANNED,
        'A thread imported from Claude Code opens with what was said before. The earlier messages are shown as they were, above a line that says where they came from and when, with no buttons because they cannot be edited or rewound. '
        'A long history shows the last messages and “Show earlier” loads more. Below the second line the thread is Orbyn’s: new messages, tool calls and the composer work as in any thread. ' + PK,
        L.thread(L.tl(divider('Claude Code · 312 earlier messages', '<span class="ghost sm" role="button" style="height:24px;padding:0 10px;font-size:11.5px">Show earlier</span>'), *earlier, divider('Imported 21 Nov · continues in Orbyn'), *now, gap=14), comp,
                 title='Redirect loop on logout', branch='main', sub=tag))
    unread = ('<div class="banner" role="status" style="align-self:stretch;flex-wrap:wrap">%s<span style="flex:1;min-width:240px">The earlier messages couldn’t be read. The session file has moved or changed. '
              'The agent still remembers them and carries on from where it stopped.</span><span class="ghost sm" role="button">Try again</span></div>' % ic('alert'))
    add('pc-k36-unreadable', 'Imported thread: earlier messages can’t be read', PLANNED,
        'When the provider’s history cannot be read (moved, changed or too new for Orbyn) the thread says so once, at the top, and carries on: the agent resumes from its own session, so the thread is usable. Try again reads the history once more. ' + PK,
        L.thread(L.tl(unread, divider('Imported 21 Nov · continues in Orbyn'), *now, gap=14), comp, title='Redirect loop on logout', branch='main', sub=tag))
    return out
