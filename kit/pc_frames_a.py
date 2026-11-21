"""Parity chat, part A: B8 (a photo being converted or shrunk), B43 (a transcript file dragged into the composer) and B61 (marks on mid-turn messages).

Code decides (orbyn-engineering origin/main, read only; docs/parity.md rows B8, B43, B61; output/harness-crew/eng1-parity-triage-2026-11-21.md):
- B8: the composer keeps an image up to 10 MiB and any other file up to 50 MiB and refuses the rest ("Images can be up to 10 MiB."); there is no conversion anywhere (HEIC appears only in project icons).
  A chip with no kept id turns Send off. So every B8 state is Planned: Eng 2's core converts and shrinks at upload, the web only shows the state.
- B43: dropping files on the composer uploads them as plain attachments (Composer.tsx onDrop) and the box draws a dashed outline (data-dragging). A transcript file is not produced anywhere yet (export is core work),
  so the drag-over wording, the chip and the refusals are Planned. The thread link chip already exists (x-chat-mention-thread-chip).
- B61: the wire is done (POST steer returns message_id and state, CUSTOM steer.state carries delivered, queued or failed, a refused steer puts the text back in the queue) but the timeline draws no mark under the
  message (only the lifecycle line "The engine refused a message mid-turn, so it moved to the queue."). Eng 1 builds the marks from these frames, so they are Beta.
"""

BETA, PLANNED = 'Beta', 'Planned'
SAMPLE = 'Every name, size and number in the frame is a sample.'

NAME_A, NAME_B = 'IMG_4021.HEIC', 'IMG_4022.PNG'


def frames(L):
    ic = L.ic
    out = []

    def add(sid, title, label, desc, body):
        out.append((sid, title, label, desc, body))

    base_tl = lambda *more: L.tl(  # noqa: E731
        '<div class="you">Find out why login sends people back to /home instead of the page they were on.</div>',
        L.steps(L.step_read(), L.step_edit()),
        '<div class="say">The redirect ignored <code>next</code>. I changed it and the tests now expect the original page.</div>', *more)

    # ====================================================================== B8
    P8 = ('Planned: nothing converts or shrinks a photo today. The composer keeps an image up to 10 MiB and refuses a bigger one with “Images can be up to 10 MiB.”, and a HEIC photo from a phone goes through as it is. '
          'Core converts HEIC to JPEG and shrinks an oversized photo at upload (Engineering 2); the web only shows the state, so the chip needs no percentage. Send stays off until every chip is ready, as it does while a file is being added. ' + SAMPLE)
    note_log = L.small_chip('doc', 'login-error.log')
    conv = L.pchip(L.spin_lead(), NAME_A, L.meta('Converting photo…'), L.xb('Cancel converting %s' % NAME_A))
    shrink = L.pchip(L.spin_lead(), NAME_B, L.meta('Shrinking photo · 14 MB…'), L.xb('Cancel shrinking %s' % NAME_B))
    add('pc-b8-converting', 'Photo chip: converting and shrinking', PLANNED,
        'A HEIC photo is being turned into a JPEG, and a PNG over the size limit is being made smaller. Each is a 40 px chip with a spinner where the picture will be, the file name and one line saying what is happening; × cancels. '
        'The send arrow is dimmed meanwhile. ' + P8,
        L.thread(base_tl(), L.comp(chips=conv + shrink + note_log, txt='Why does it fail on my phone only?' + L.caret(), send='off')))

    done_a = L.pchip(L.photo(0), 'IMG_4021.jpg', L.meta('Converted to JPEG · 2.1 MB'), L.xb('Remove IMG_4021.jpg'), title='IMG_4021.HEIC, converted to JPEG')
    done_b = L.pchip(L.photo(1), 'IMG_4022.png', L.meta('Shrunk from 14 MB to 4.8 MB'), L.xb('Remove IMG_4022.png'))
    add('pc-b8-done', 'Photo chip: converted', PLANNED,
        'Both photos are ready: the chip shows the picture, the new name and size, and one line on what was done, so nobody is surprised that the file sent is not the file picked. The send arrow turns on. '
        'The chip never offers the original back; the converted photo is the one that is sent. ' + P8,
        L.thread(base_tl(), L.comp(chips=done_a + done_b + note_log, txt='Why does it fail on my phone only?' + L.caret())))

    failed = L.pchip(L.alert_lead(), NAME_A, L.meta('Couldn’t convert this photo. It may be damaged.', red=True), L.retry_btn(NAME_A) + L.xb('Remove %s' % NAME_A), tone='err')
    add('pc-b8-failed', 'Photo chip: couldn’t convert', PLANNED,
        'One photo could not be read. Its chip turns red with the reason in one sentence, Retry (↻) and Remove (×); the other photo is fine. Send stays off until the failed chip is retried or removed, the same rule as a file that is refused today. '
        'A photo that is still too big after shrinking reads “Still over 10 MiB after shrinking. Pick a smaller photo.” in the same place. ' + P8,
        L.thread(base_tl(), L.comp(chips=failed + done_b, txt='Why does it fail on my phone only?' + L.caret(), send='off')))

    conv_n = L.pchip(L.spin_lead(), NAME_A, L.meta('Converting photo…'), L.xb('Cancel converting %s' % NAME_A))
    failed_n = L.pchip(L.alert_lead(), NAME_B, L.meta('Couldn’t convert this photo.', red=True), L.retry_btn(NAME_B) + L.xb('Remove %s' % NAME_B), tone='err')
    done_n = L.pchip(L.photo(2), 'IMG_4023.jpg', L.meta('Converted to JPEG · 1.7 MB'), L.xb('Remove IMG_4023.jpg'))
    add('pc-b8-narrow', 'Photo chips, narrow window', PLANNED,
        'The three states in a 640 px window: the chips wrap onto lines, never off the edge. ' + P8,
        L.thread_narrow(L.tl('<div class="you">Here are three screenshots from my phone.</div>'), L.comp(chips=conv_n + failed_n + done_n, ph='Add a note, or send as it is', send='off')))

    # ====================================================================== B43
    P43 = ('Planned: a transcript file does not exist yet (the export is core work). Today a file dropped on the composer is uploaded as an ordinary attachment, and the box only draws a dashed outline while something is over it. '
           'The file name and ending in the frames are placeholders until the export is built. A thread link dropped from the left bar already becomes the chip of x-chat-mention-thread-chip. ' + SAMPLE)
    dz = ('<div role="status" style="position:absolute;inset:0;border-radius:16px;background:var(--main);display:flex;align-items:center;justify-content:center;gap:10px;color:var(--t1);font-size:13.5px">'
          '%s<b style="font-weight:500">%s</b></div>')
    dash = 'outline:2px dashed var(--t1);outline-offset:-2px'
    add('pc-b43-drag-over', 'Composer: a transcript dragged over', PLANNED,
        'A transcript file is held over the composer. The box draws the same 2 px dashed outline it draws for any file, and a line in the middle says what dropping will do: “Drop to add this thread’s transcript”. '
        'When the app cannot tell what is held (some systems hide the name until the drop) it says “Drop to add the file” and the drop decides. ' + P43,
        L.thread(base_tl(), L.comp(chips=L.small_chip('doc', 'login-error.log'), txt='Compare this with what we did here', style=dash,
                                   lead='', hide=True, over=dz % (ic('chat', 'ic'), 'Drop to add this thread’s transcript'))))

    tchip = lambda title, n: ('<li data-kind="transcript" style="display:inline-flex;align-items:center;gap:4px;max-width:100%%;height:24px;padding:0 4px 0 8px;border-radius:6px;background:var(--raise);font-size:12px;color:var(--t1)">'  # noqa: E731
                              '<svg class="ic" aria-hidden="true" style="width:12px;height:12px"><use href="#i-chat"/></svg><span title="%s" style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span>'
                              '<span style="color:var(--t3)">· %s</span><span role="button" tabindex="0" aria-label="Remove %s" style="display:grid;place-items:center;height:16px;padding:0 2px;color:var(--t3)"><svg class="ic" aria-hidden="true" style="width:12px;height:12px"><use href="#i-x"/></svg></span></li>'
                              % (title, title, n, title))
    ul = lambda *items: '<ul aria-label="Context chips" style="display:flex;flex-wrap:wrap;gap:4px;margin:-2px 0 -4px -6px;padding:0;list-style:none">%s</ul>' % ''.join(items)  # noqa: E731
    add('pc-b43-dropped', 'Composer: a transcript dropped, as a chip', PLANNED,
        'The transcript is a chip above the text, the same 24 px row as a thread chip: a speech bubble, the thread’s title, how many messages it holds, and a remove cross. It is not a file in the attachment strip, because the agent reads it as another thread’s history. '
        'On send the message starts with the transcript as context and the chip leaves the composer. ' + P43,
        L.thread(base_tl(), L.comp(lead=ul(tchip('Redirect loop on logout', '214 messages')), txt='Compare this with what we did here' + L.caret())))

    add('pc-b43-dropped-many', 'Composer: several transcripts dropped', PLANNED,
        'Several files dropped together give one chip each, in the order they were dropped; a title that is too long ends in an ellipsis and the full title is its tooltip. '
        'Each chip is removed on its own. Files that are not transcripts in the same drop go to the attachment strip as usual. ' + P43,
        L.thread(base_tl(), L.comp(chips=L.small_chip('doc', 'login-error.log'),
                                   lead=ul(tchip('Redirect loop on logout', '214 messages'), tchip('Calendar feed token expiry', '58 messages'), tchip('Settings rows jump when a scope changes, second attempt', '1,204 messages')),
                                   txt='Which of these fixed it?' + L.caret())))

    def refused(name, why, action=''):
        return L.pchip(L.alert_lead(), name, L.meta(why, red=True), action + L.xb('Remove %s' % name), tone='err')
    ask = '<span class="ghost sm" role="button" style="height:22px;padding:0 8px;font-size:11.5px;margin-right:2px">Add as a file</span>'
    add('pc-b43-rejected', 'Composer: a transcript that can’t be used', PLANNED,
        'A dropped file that looks like a transcript but cannot be read says why, in the chip, and nothing else changes. Three reasons: it was made by a newer Orbyn (the person updates), it is damaged or not a transcript at all (it can still be added as a plain file), '
        'or it is over the 50 MiB a file may be. Remove (×) drops the chip. ' + P43,
        L.thread(base_tl(), L.comp(chips=refused('redirect-loop.transcript', 'Made by a newer Orbyn. Update Orbyn to read it.')
                                   + refused('notes.transcript', 'This isn’t a transcript Orbyn can read.', ask)
                                   + refused('all-hands.transcript', 'Files can be up to 50 MiB.'),
                                   ph='Add a note, or send as it is', send='off')))

    tn = L.comp(lead=ul(tchip('Settings rows jump when a scope changes, second attempt', '1,204 messages')), chips=refused('notes.transcript', 'This isn’t a transcript Orbyn can read.'), txt='Compare these two' + L.caret())
    add('pc-b43-narrow', 'Transcript chips, narrow window', PLANNED,
        'A dropped transcript and a refused one in a 640 px window. A title longer than the line ends in an ellipsis and the full title is its tooltip; the refusal is a short sentence, so it is never cut. ' + P43,
        L.thread_narrow(L.tl('<div class="you">Find out why login sends people back to /home.</div>'), tn))

    # ====================================================================== B61
    PB = ('Beta: the wire is done (steering a turn answers with the message id and “delivered” or “queued”, and a CUSTOM steer.state event reports delivered, queued or failed, as each steer settles), '
          'but the timeline draws no mark under the message today. Eng 1 builds these marks. Pending is the web’s own state, shown from the moment of sending until the service answers. ' + SAMPLE)

    def mark(kind):
        m = {'pending': ('<i class="spin" aria-label="Sending"></i>', 'Sending…', ''),
             'delivered': (ic('check', 'ic sm', 'color:var(--green)'), 'Delivered', ''),
             'queued': (ic('clock'), 'Queued for the next turn', ''),
             'failed': (ic('alert', 'ic sm', 'color:var(--red)'), 'Not delivered · moved to the queue', ' red')}[kind]
        return '<span class="res%s" role="status" style="font-size:11.5px">%s%s</span>' % (m[2], m[0], m[1])

    def mid(text, kind):
        return ('<div style="align-self:stretch;display:flex;flex-direction:column;align-items:flex-end;gap:4px"><div class="you">%s</div>%s</div>' % (text, mark(kind)))
    work = L.steps(L.step_read(), L.step_edit(), '<i class="spin" aria-label="Working"></i>Reading auth/callback.ts')

    def turn(*rows):
        return L.tl('<div class="you">Find out why login sends people back to /home, and check the sign-up page too.</div>', work, *rows, gap=14)
    run_comp = L.comp(ph='Ask anything. @ files, $ skills, / commands', send='stop', running=True)

    add('pc-b61-pending', 'Mid-turn message: sending', BETA,
        'A message sent into a running turn (⌘↵ or the Steer button of a queued row) shows at once in the timeline with “Sending…” and a spinner under it, until the service says where it went. '
        'The composer stays in its running state. ' + PB,
        L.thread(turn(mid('Also check the signup redirect', 'pending')), run_comp, running=True))
    add('pc-b61-delivered', 'Mid-turn message: delivered', BETA,
        'The engine took the message into the turn in progress: the mark becomes a tick and “Delivered”, and stays. It is the only mark that means the agent has read it. ' + PB,
        L.thread(turn(mid('Also check the signup redirect', 'delivered')), run_comp, running=True))
    add('pc-b61-queued', 'Mid-turn message: held for the next turn', BETA,
        'Some engines cannot take a message in the middle of a turn. The service holds it and answers “queued”: the mark reads “Queued for the next turn” with a clock, and the same text waits in the queue row above the composer until the turn ends. '
        'The row’s buttons are the ones in Subagents and queued messages (steer, edit, send now, remove). ' + PB,
        L.thread(turn(mid('Also check the signup redirect', 'queued')), run_comp, mid=L.queue_row('Also check the signup redirect', steer=False), running=True))
    note = '<span class="t3" style="font-size:12px;align-self:center;text-align:center">The engine refused a message mid-turn, so it moved to the queue.</span>'
    add('pc-b61-failed', 'Mid-turn message: not delivered, back in the queue', BETA,
        'The engine refused the message. The mark turns red, “Not delivered · moved to the queue”, the existing timeline line says the same, and the text is back in the queue row where it can be steered again, edited, sent when the turn ends or removed. '
        'Nothing is lost and nothing is sent twice. ' + PB,
        L.thread(turn(mid('Also check the signup redirect', 'failed'), note), run_comp, mid=L.queue_row('Also check the signup redirect'), running=True))
    add('pc-b61-several', 'Mid-turn messages: one mark each', BETA,
        'Each message carries its own mark, by its id: the first was delivered, the second is still sending, the third was refused and is back in the queue. Marks update in place as each steer settles, in any order. ' + PB,
        L.thread(L.tl('<div class="you">Find out why login sends people back to /home, and check the sign-up page too.</div>', L.steps(L.step_read(), L.step_edit()),
                      mid('Also check the signup redirect', 'delivered'), mid('Use the same rule for the OAuth callback', 'pending'), mid('Skip the admin pages', 'failed'), gap=12),
                 run_comp, mid=L.queue_row('Skip the admin pages'), running=True))
    add('pc-b61-narrow', 'Mid-turn message marks, narrow window', BETA,
        'A delivered and a refused message in a 640 px window. The mark sits under the bubble at the right edge and wraps rather than being cut. ' + PB,
        L.thread_narrow(L.tl('<div class="you">Find out why login sends people back to /home.</div>', L.steps(L.step_read(), '<i class="spin" aria-label="Working"></i>Reading auth/callback.ts'),
                             mid('Also check the signup redirect', 'delivered'), mid('Skip the admin pages', 'failed'), gap=12),
                        run_comp, mid=L.queue_row('Skip the admin pages'), running=True))
    return out
