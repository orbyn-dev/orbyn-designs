"""Parity chat, part B: C19 (an image gallery inside a message, with a lightbox).

Code decides (orbyn-engineering origin/main, read only; docs/parity.md row C19):
- MarkdownMedia.tsx: every image or video of one message (the .md block the click landed in) opens one dialog (MediaDialog). Its bar: Previous, "N of M", Next (only with more than one), Zoom out, a percentage, Zoom in,
  Copy link or Copy path, Copy image, Save (a download for checkout and proxied images; Open in new tab for a remote one), Close. The arrow keys page, Escape closes, focus goes back to the thumbnail.
  A refused or failed load reads as a sentence: "Image unavailable · alt text". There is no thumbnail strip.
- SentFiles.tsx: a sent attachment is a text chip that opens its own single-image Lightbox, outside the message's gallery (the row's `remaining:`). The frames show the sent images joined to the gallery as thumbnails;
  that join and the thumbnails are what Eng 1 builds, so the gallery frames are Beta together with the lightbox that exists.
- Sent files that are not pictures (a log) stay chips and are not part of the gallery.
"""

BETA = 'Beta'
SAMPLE = 'Every name and picture in the frame is a sample.'


def shot(v, w, h, r=8, big=False):
    """a stand-in screenshot: fixed colours of its own (it is content, not chrome), shapes in percentages so it reads at any size; text only when big"""
    base = 'position:relative;display:block;width:%dpx;height:%dpx;border-radius:%dpx;overflow:hidden;flex:none;box-shadow:inset 0 0 0 1px rgba(128,128,128,.35)' % (w, h, r)
    el = lambda css, inner='': '<i style="position:absolute;%s">%s</i>' % (css, inner)  # noqa: E731
    if v % 4 == 0:  # a sign-in screen
        inner = (el('left:0;top:0;right:0;bottom:0;background:#eef0f4') + el('left:24%;top:12%;width:52%;height:76%;background:#fff;border-radius:6%;box-shadow:0 1px 4px rgba(0,0,0,.15)')
                 + (el('left:30%;top:20%;width:40%;font-style:normal;font-size:15px;font-weight:600;color:#1b1d24;font-family:var(--sans,system-ui)', 'Sign in') if big else el('left:30%;top:20%;width:24%;height:6%;background:#1b1d24;border-radius:3px'))
                 + el('left:30%;top:36%;width:40%;height:11%;background:#e3e5ea;border-radius:4px') + el('left:30%;top:52%;width:40%;height:11%;background:#e3e5ea;border-radius:4px')
                 + el('left:30%;top:70%;width:40%;height:12%;background:#2b2f3a;border-radius:4px'))
    elif v % 4 == 1:  # a log
        bars = ''.join(el('left:6%%;top:%d%%;width:%d%%;height:5%%;background:%s;border-radius:2px' % (10 + i * 9, wd, '#d6574f' if i in (3, 4) else '#8d93a1'))
                       for i, wd in enumerate([62, 48, 71, 80, 55, 66, 41, 74, 58, 69]))
        inner = el('left:0;top:0;right:0;bottom:0;background:#1c1e24') + bars
    elif v % 4 == 2:  # a network list
        rows = ''.join(el('left:5%%;top:%d%%;width:90%%;height:11%%;background:%s;border-radius:3px' % (8 + i * 15, '#e3e6ec' if i % 2 else '#ffffff')) + el('left:8%%;top:%d%%;width:3%%;height:6%%;background:%s;border-radius:50%%' % (10.5 + i * 15, '#d6574f' if i == 2 else '#4f9d69')) for i in range(6))
        inner = el('left:0;top:0;right:0;bottom:0;background:#eff1f5') + rows
    else:  # a phone
        inner = (el('left:0;top:0;right:0;bottom:0;background:linear-gradient(135deg,#6f7bd9,#46b3a3)') + el('left:34%;top:8%;width:32%;height:84%;background:#fff;border-radius:8%')
                 + el('left:39%;top:20%;width:22%;height:8%;background:#dfe2ea;border-radius:3px') + el('left:39%;top:34%;width:22%;height:8%;background:#dfe2ea;border-radius:3px') + el('left:39%;top:52%;width:22%;height:9%;background:#2b2f3a;border-radius:3px'))
    return '<span role="img" aria-label="%s" style="%s">%s</span>' % (['Sign-in screen', 'Error log', 'Network list', 'Phone screen'][v % 4], base, inner)


def frames(L):
    ic = L.ic
    out = []

    def add(sid, title, label, desc, body):
        out.append((sid, title, label, desc, body))

    PB = ('Beta: the dialog, its counter and the arrow keys are built (MarkdownMedia.tsx, one dialog per message). What is new is that the images sent with a message join that message’s gallery as thumbnails; '
          'today a sent attachment is a text chip that opens one image on its own. A file that is not a picture stays a chip. ' + SAMPLE)

    def thumb(v, w=132, h=96, ring=False, label=None, r=10):
        ring_css = 'outline:2px solid var(--t1);outline-offset:2px;' if ring else ''
        return ('<span class="md-image" role="button" tabindex="0" aria-label="Expand %s" style="display:block;border-radius:%dpx;cursor:zoom-in;%s">%s</span>'
                % (label or ['Sign-in screen', 'Error log', 'Network list', 'Phone screen'][v % 4], r, ring_css, shot(v, w, h, r)))

    def gallery(items, w=132, h=96, ring=None, gap=8, justify='flex-end'):
        return ('<div role="group" aria-label="Sent with this message" style="display:flex;flex-wrap:wrap;gap:%dpx;justify-content:%s;align-self:stretch">%s</div>'
                % (gap, justify, ''.join(thumb(v, w, h, ring == i) for i, v in enumerate(items))))

    def msg(text, *below):
        return '<div style="align-self:stretch;display:flex;flex-direction:column;align-items:flex-end;gap:8px"><div class="you">%s</div>%s</div>' % (text, ''.join(below))
    log_chip = lambda: '<div class="chips" style="justify-content:flex-end"><span class="fchip">%slogin-error.log<span class="t3">412 lines</span></span></div>' % ic('doc')  # noqa: E731
    reply = ('<div class="say">The sign-in screen redirects to /home, and the log shows the same request twice. Here is the one that redirects and the one that does not.</div>')
    idle = L.comp(ph='Ask anything. @ files, $ skills, / commands')

    # ---------------------------------------------------------------- the gallery in a message
    add('pc-c19-gallery-three', 'Message gallery: three images and a file', BETA,
        'Images sent with a message sit under it as thumbnails, in the order they were added, and a file that is not a picture (the log) stays a chip. Clicking any thumbnail opens the dialog on that image with “1 of 3”; '
        'the log opens as before. ' + PB,
        L.thread(L.tl(msg('Here are the broken sign-in screens and the log.', gallery([0, 2, 3]), log_chip()), reply), idle))

    md_img = lambda v, w=200, h=100: ('<span class="md-image" role="button" tabindex="0" aria-label="Expand %s" style="display:block;border-radius:10px;cursor:zoom-in;width:%dpx">%s</span>'  # noqa: E731
                                       % (['Sign-in screen', 'Error log', 'Network list', 'Phone screen'][v % 4], w, shot(v, w, h, 10)))
    add('pc-c19-gallery-mixed', 'Message gallery: each message has its own', BETA,
        'A gallery belongs to one message. The person’s message has its sent image (1 of 1); the agent’s reply has two pictures from the checkout, shown in the text as before, and they page as “1 of 2”. '
        'Paging never crosses from one message into another. ' + PB,
        L.thread(L.tl(msg('This is what I see on my phone.', gallery([3], 180, 108), log_chip()),
                      '<div class="say">I reproduced it. Before the change the page sent people to /home:</div>', md_img(0), '<div class="say">and after it keeps them where they were:</div>', md_img(2), gap=12), idle))

    many = [0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3]
    add('pc-c19-gallery-many', 'Message gallery: many images', BETA,
        'Twelve images wrap onto lines of equal thumbnails, never cropped to a strip and never hidden behind a “+8”; the dialog pages through all twelve. A thread keeps up to 100 attachments in all, and images up to 80 MiB in total. ' + PB,
        L.thread(L.tl(msg('All twelve screens from the test run.', gallery(many, 96, 72, justify='flex-end', gap=6)), reply), idle))

    # ---------------------------------------------------------------- the dialog (lightbox)
    def bar_btn(label, icon, dis=False):
        return '<span class="icb" role="button" aria-label="%s" title="%s"%s>%s</span>' % (label, label, ' aria-disabled="true" style="opacity:.4"' if dis else '', ic(icon, 'ic sm'))

    def readout(t):
        return '<span style="padding:0 4px;color:var(--t2);font-size:12px;font-variant-numeric:tabular-nums;white-space:nowrap" role="status">%s</span>' % t

    def lightbox(v, n=3, at=1, zoom=100, unavailable=None, toast=None, narrow=False):
        nav = ((bar_btn('Previous', 'left') + readout('%d of %d' % (at, n)) + bar_btn('Next', 'right')) if n > 1 else '')
        zbtn = unavailable is None
        bar = (nav + bar_btn('Zoom out', 'minus', not zbtn) + readout('%d%%' % zoom) + bar_btn('Zoom in', 'plus', not zbtn) + bar_btn('Copy link', 'link') + bar_btn('Copy image', 'copy', not zbtn)
               + '<span class="ghost sm" role="button" style="height:28px;padding:0 10px">%sSave</span>' % ic('download', 'ic sm') + bar_btn('Close', 'x'))
        if unavailable is not None:
            stage = '<span style="color:var(--t2);font-size:13.5px">%s</span>' % unavailable
        else:
            sc = zoom / 100.0
            stage = '<span style="display:block;transform:scale(%s)">%s</span>' % (sc, shot(v, 560, 360, 10, big=True))
        lights = ('<div class="lights" style="position:absolute;left:16px;top:16px;z-index:31;gap:8px">%s</div>'
                  % ''.join('<i style="width:12px;height:12px;background:%s;box-shadow:inset 0 0 0 .5px rgba(0,0,0,.14)"></i>' % c for c in ('#ff5f57', '#febc2e', '#28c840')))
        t = L.toast(toast) if toast else ''
        return ('<div role="dialog" aria-modal="true" aria-label="%s" style="position:absolute;inset:0;z-index:30;border-radius:inherit;background:var(--main);-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px);display:flex;flex-direction:column">'
                '<div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:flex-end;gap:4px;padding:12px;color:var(--t2)">%s</div>'
                '<div style="flex:1;min-height:0;display:grid;place-items:center;overflow:hidden">%s</div>%s</div>%s'
                % (['Sign-in screen', 'Error log', 'Network list', 'Phone screen'][v % 4] if unavailable is None else 'Image', bar, stage, t, lights))

    base3 = L.thread(L.tl(msg('Here are the broken sign-in screens and the log.', gallery([0, 2, 3]), log_chip()), reply), idle)

    def over(frame, lb):  # the dialog goes inside .app, after the body, so it covers the title bar and the panel
        k = frame.rindex('</div></div>')  # closes .app, .stage
        return frame[:k] + lb + frame[k:]

    def thread_with(lb, gal=(0, 2, 3), narrow=False, **kw):
        if narrow:
            return L.thread_narrow(L.tl(msg('Here are the broken sign-in screens and the log.', gallery(list(gal), 120, 88), log_chip()), reply), idle, overlay=lb, hide=True, **kw)
        return L.thread(L.tl(msg('Here are the broken sign-in screens and the log.', gallery(list(gal), *(96, 72) if len(gal) > 6 else (132, 96)), log_chip()), reply), idle, overlay=lb, hide=True)

    DLG = ('The dialog covers the whole window. Its bar, top right: Previous, “N of M” and Next (only when the message has more than one), Zoom out, the zoom, Zoom in, Copy link, Copy image, Save and Close. '
           'The arrow keys page, Escape closes. ')
    add('pc-c19-lightbox-open', 'Lightbox: opened on the first image', BETA, DLG + 'Opened from the first thumbnail: “1 of 3”, 100%. ' + PB, thread_with(lightbox(0, 3, 1)))
    add('pc-c19-lightbox-next', 'Lightbox: next, zoomed in, copied', BETA,
        DLG + 'Next went to the second image (“2 of 3”) and Zoom in set it to 150%; the zoom is kept per image. Copy image answered with the usual toast “Image copied”. Paging wraps from the last image to the first. ' + PB,
        thread_with(lightbox(2, 3, 2, 150, toast='Image copied')))
    add('pc-c19-lightbox-many', 'Lightbox: many images', BETA,
        DLG + 'The seventh of twelve. There is no strip of thumbnails: the counter and the arrow keys are how a long gallery is paged, so the bar stays the same size. ' + PB,
        thread_with(lightbox(2, 12, 7), gal=many))
    add('pc-c19-lightbox-unavailable', 'Lightbox: an image that can’t be shown', BETA,
        DLG + 'A load the service refuses or an image that cannot be decoded reads as one sentence in the stage, “Image unavailable · Network list” (the name is the picture’s alt text); zoom and Copy image turn off, '
        'Copy link and Save stay, and the arrows still page. ' + PB,
        thread_with(lightbox(2, 3, 2, unavailable='Image unavailable · Network list')))
    add('pc-c19-closed', 'Gallery after the lightbox closes', BETA,
        'Close, Escape or a click outside closes the dialog and focus goes back to the thumbnail it was opened from (a 2 px ring, here on the second), so the keyboard carries on where it was. ' + PB,
        L.thread(L.tl(msg('Here are the broken sign-in screens and the log.', gallery([0, 2, 3], ring=1), log_chip()), reply), idle))
    nar_comp = L.comp(ph='Add a note, or send as it is')
    add('pc-c19-gallery-narrow', 'Message gallery, narrow window', BETA,
        'Thumbnails wrap to the width of the window (here 120 by 88 px, three on a line); the file chip stays under them. ' + PB,
        L.thread_narrow(L.tl(msg('Here are the broken sign-in screens and the log.', gallery([0, 2, 3, 1], 120, 88), log_chip()), reply), nar_comp))
    add('pc-c19-lightbox-narrow', 'Lightbox, narrow window', BETA,
        DLG + 'In a 640 px window the bar still fits on one line; in a narrower one it wraps onto a second line from the right (flex-wrap), never off the edge. ' + PB,
        thread_with(lightbox(3, 4, 3, 100, narrow=True), gal=(0, 2, 3, 1), narrow=True))
    return out
