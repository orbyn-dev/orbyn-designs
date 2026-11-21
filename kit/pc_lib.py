"""Shared pieces for the parity chat frames (batch 1: B8, B43, B61, C19, D27, K36; ids pc-*). Everything is copied from existing frames at build time (shell, left bar,
side panel, composer layout) or made of the page's own tokens and classes inline; no new component or style is introduced. Imported by kit/fix_engineer_parity_chat.py.

What each atom follows in the app (orbyn-engineering origin/main, read only):
- attachment chip and its failure: web/src/features/thread/composer/AttachmentStrip.tsx (name, red failure text, Retry, Remove; Send stays off while any chip has no kept id)
- composer drop outline: web/src/styles/rich-content.css (.composer-box[data-dragging], 2 px dashed)
- queued row and steer: web/src/features/thread/QueuedMessages.tsx; marks follow SteerDelivery (pending is the client's own, delivered, queued, failed)
- media dialog (the lightbox): web/src/features/content/markdown/MarkdownMedia.tsx (Previous, "N of M", Next, Zoom out, %, Zoom in, Copy link, Copy image, Save, Close)
- attached file viewer bar: web/src/features/panels/files/FileViewer.tsx (path, Copy contents, Add file to message, Save file, Open in editor; Preview, Source, Edit toggle)
"""
import re

from t3gap_lib import Lib as Base

RUNNING = '<span class="status"><i class="spin" aria-label="Running"></i>Running</span>'


class PC(Base):
    # ------------------------------------------------------------------ small atoms
    def xb(self, label, tip=None):
        return ('<span class="icb" role="button" aria-label="%s" style="width:16px;height:16px"%s>%s</span>'
                % (label, (' title="%s"' % tip) if tip else '', self.ic('x')))

    def photo(self, variant=0, w=28, h=28, r=5, extra=''):
        """a stand-in for a picture: a colour wash of the page's own project colours (content, not chrome)"""
        a, b = [(3, 1), (2, 4), (1, 3), (4, 2), (3, 2), (2, 1)][variant % 6]
        return ('<span aria-hidden="true" style="display:block;width:%dpx;height:%dpx;border-radius:%dpx;flex:none;background:linear-gradient(135deg,var(--c%d),var(--c%d));box-shadow:inset 0 0 0 1px var(--line)%s"></span>'
                % (w, h, r, a, b, extra))

    def pchip(self, lead, name, meta, trail='', tone=None, title=None):
        """a photo chip: 40 px high, a 28 px lead (picture, spinner or alert), name and one line under it"""
        bg = 'var(--raise)' if tone is None else 'color-mix(in srgb,var(--red) 12%,transparent)'
        return ('<span class="fchip" style="height:40px;padding:0 6px 0 6px;gap:8px;border-radius:9px;background:%s;max-width:100%%;flex:none"%s>%s'
                '<span style="display:flex;flex-direction:column;min-width:0;line-height:1.35"><span style="color:var(--t1);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">%s</span>%s</span>%s</span>'
                % (bg, (' title="%s"' % title) if title else '', lead, name, meta, trail))

    @staticmethod
    def lead_box(inner, w=28):
        return '<span style="display:grid;place-items:center;width:%dpx;height:%dpx;border-radius:5px;background:var(--main);box-shadow:inset 0 0 0 1px var(--line);flex:none;color:var(--t2)">%s</span>' % (w, w, inner)

    @staticmethod
    def meta(text, red=False):
        return '<span style="font-size:11.5px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:%s">%s</span>' % ('var(--red)' if red else 'var(--t3)', text)

    def spin_lead(self):
        return self.lead_box('<i class="spin" aria-label="Working"></i>')

    def alert_lead(self):
        return self.lead_box(self.ic('alert', 'ic sm', 'color:var(--red)'))

    def retry_btn(self, name):
        return '<span class="icb" role="button" aria-label="Retry %s" style="width:22px;height:22px">%s</span>' % (name, self.ic('refresh'))

    def small_chip(self, icon, name, extra=''):
        return '<span class="fchip">%s%s%s%s</span>' % (self.ic(icon), name, extra, self.xb('Remove %s' % name))

    # ------------------------------------------------------------------ composer
    PICKS = ('<span class="pick">Opus 5.5%s</span><span class="pick">%sHigh</span><span class="pick">%sSupervised</span>')

    def row_r(self, send='ok', running=False):
        """the control row of the composer; send: 'ok' | 'off' (dimmed, as while a file is still being added) | 'stop'"""
        dim = ' style="opacity:.6"' if running else ''
        picks = ('<span class="pick"%s>Opus 5.5%s</span><span class="pick"%s>%sHigh</span><span class="pick"%s>%sSupervised</span>'
                 % (dim, self.ic('down'), dim, self.ic('sparkle'), dim, self.ic('shield')))
        if send == 'stop':
            s = '<span class="send" role="button" aria-label="Stop">%s</span>' % self.ic('stop', 'ic')
        elif send == 'queue':
            s = '<span class="send" role="button" aria-label="Queue">%s</span>' % self.ic('up', 'ic')
        else:
            s = '<span class="send" role="button" aria-label="Send message"%s>%s</span>' % (' style="opacity:.35"' if send == 'off' else '', self.ic('up', 'ic'))
        return '<div class="r"><span class="icb on" role="button" aria-label="Attach files">%s</span>%s%s</div>' % (self.ic('clip', 'ic'), picks, s)

    def comp(self, chips='', txt=None, ph='Ask anything. @ files, $ skills, / commands', send='ok', running=False, style='', over='', lead='', hide=False):
        field = ('<span class="txt">%s</span>' % txt) if txt else ('<span class="phd">%s</span>' % ph)
        inner = '%s%s%s%s' % (lead, ('<div class="chips">%s</div>' % chips) if chips else '', field, self.row_r(send, running))
        if hide:  # the overlay replaces the content, so the content is not drawn behind it
            inner = '<div style="display:contents;visibility:hidden">%s</div>' % inner
        return '<div class="ecomp"%s>%s%s</div>' % ((' style="%s"' % style) if style else '', inner, over)

    @staticmethod
    def caret():
        return '<span style="display:inline-block;width:7px;height:14px;background:var(--t2);vertical-align:-2px;margin-left:2px"></span>'

    # ------------------------------------------------------------------ timeline pieces
    def tl(self, *rows, gap=16):
        return '<div class="tl"><div class="col" style="gap:%dpx">%s</div></div>' % (gap, ''.join(rows))

    def steps(self, *items):
        return '<div class="steps">%s</div>' % ''.join('<div class="step">%s</div>' % i for i in items)

    def step_read(self, n=4):
        return '%sRead %d file%s' % (self.ic('eye'), n, '' if n == 1 else 's')

    def step_edit(self, path='auth/redirect.ts', plus=2, minus=1):
        return '%sEdited <span class="t2">%s</span><span class="num">+%d <span class="r">−%d</span></span>' % (self.ic('edit'), path, plus, minus)

    def you(self, text, align_extra=''):
        return '<div class="you">%s</div>' % text

    # ------------------------------------------------------------------ shells
    def app_wide(self, main, overlay='', side=None, height=None, extra='', hide=False):
        st = ' style="height:%dpx"' % height if height else ''
        return ('<div class="stage"><div class="app uni has-side"%s>%s<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)%s">%s<main class="emain ">%s%s</main></div>%s</div></div>'
                % (st, self.TB, ';visibility:hidden' if hide else '', side or self.ASIDE_T, main, extra, overlay))

    def app_narrow(self, main, w=640, h=700, overlay='', extra='', hide=False):
        return ('<div class="stage"><div class="app uni has-side collapsed" style="width:%dpx;height:%dpx">%s<div class="ebody" style="grid-template-columns:minmax(0,1fr)%s"><main class="emain ">%s%s</main></div>%s</div></div>'
                % (w, h, self.TB_N, ';visibility:hidden' if hide else '', main, extra, overlay))

    def thread(self, tl, comp, mid='', running=False, panel=None, extra='', overlay='', title='Fix login redirect', branch='fix/login', sub='', hide=False):
        head = self.thread_head('', RUNNING if running else sub, title, branch)
        side = None
        if title != 'Fix login redirect':  # the left bar names the open thread
            old = '<span class="nm">Fix login redirect</span>'
            assert self.ASIDE_T.count(old) == 1
            side = self.ASIDE_T.replace(old, '<span class="nm">%s</span>' % title)
        main = '<div class="ecol">%s%s%s%s</div>%s' % (head, tl, mid, comp, panel if panel is not None else self.PANEL)
        return self.app_wide(main, overlay=overlay, side=side, extra=extra, hide=hide)

    def thread_narrow(self, tl, comp, mid='', running=False, extra='', overlay='', w=640, h=700, title='Fix login redirect', hide=False):
        head = ('<div class="ph bar"><h3><span style="white-space:nowrap">%s</span></h3><span class="sub"><span class="hm">%sfix/login</span>%s</span><div class="acts">'
                '<span class="dbtn" role="button" aria-haspopup="dialog" aria-pressed="false" aria-label="Details">%sDetails</span></div></div>'
                % (title, self.ic('branch'), RUNNING if running else '', self.ic('info')))
        return self.app_narrow('<div class="ecol">%s%s%s%s</div>' % (head, tl, mid, comp), w=w, h=h, overlay=overlay, extra=extra, hide=hide)

    def toast(self, text, icon=None):
        return '<div class="toast" role="status">%s%s</div>' % (self.ic(icon) if icon else '', text)

    # ------------------------------------------------------------------ queued row (QueuedMessages.tsx)
    def queue_row(self, text, label='Queued · sends when this turn ends', steer=True, style=''):
        ico = ('<svg class="ic sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 10l5 5-5 5"/><path d="M4 4v7a4 4 0 0 0 4 4h12"/></svg>')
        send = ('<svg class="ic sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.536 21.686a.5.5 0 0 0 .937-.024l6.5-19a.496.496 0 0 0-.635-.635l-19 6.5a.5.5 0 0 0-.024.937l7.93 3.18a2 2 0 0 1 1.112 1.11z"/><path d="m21.854 2.147-10.94 10.939"/></svg>')
        btn = lambda label_, i: '<span class="icb" role="button" aria-label="%s">%s</span>' % (label_, i)  # noqa: E731
        return ('<div class="card" style="margin:0 22px 8px;flex-direction:row;align-items:center;gap:10px;flex:none%s"><span class="t3" style="font-size:12px;line-height:1.3;max-width:116px">%s</span>'
                '<span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span>%s%s%s%s</div>'
                % (style, label, text, btn('Add to the running turn', ico) if steer else '', btn('Edit', self.ic('edit')), btn('Send now', send), btn('Remove', self.ic('x'))))

    # ------------------------------------------------------------------ the file viewer (FileViewer.tsx)
    def icb(self, label, icon, dis=False, on=False):
        return ('<span class="icb%s" role="button" aria-label="%s" title="%s"%s>%s</span>'
                % (' on' if on else '', label, label, ' aria-disabled="true" style="opacity:.4"' if dis else '', self.ic(icon)))

    def viewer_bar(self, path, copy_dis=False, hover=None, html=False, size=None):
        btns = (self.icb('Copy contents', 'copy', copy_dis) + self.icb('Add file to message', 'clip', copy_dis) + self.icb('Save file', 'download')
                + (self.icb('Open in browser', 'globe') if html else '') + self.icb('Open in editor', 'edit'))
        if hover:
            btns = btns.replace('<span class="icb" role="button" aria-label="%s"' % hover, '<span class="icb" role="button" aria-label="%s" style="background:var(--raise);color:var(--t1)"' % hover, 1)
        sz = ('<span class="num">%s</span>' % size) if size else ''
        return ('<div style="display:flex;align-items:center;gap:2px;padding:6px 8px 6px 12px;border-bottom:1px solid var(--line)"><span class="mono t2" style="min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-right:auto">%s</span>%s%s</div>'
                % (path, sz, btns))

    @staticmethod
    def seg3(on, kinds=('Preview', 'Source', 'Edit')):
        return ('<div style="padding:8px 12px 4px"><span class="segx" role="radiogroup" aria-label="View">%s</span></div>'
                % ''.join('<span class="%s" role="radio" aria-checked="%s">%s</span>' % ('on' if k == on else '', 'true' if k == on else 'false', k) for k in kinds))

    def file_panel(self, tab, body, name=None):
        """the side panel with one file tab open; body goes into .pbody"""
        t = self.PANEL
        name = name or tab
        tabs = ('<div class="ptabs btabs ico" role="tablist" aria-label="Panel tabs"><span class="ptab" role="tab" tabindex="0" aria-selected="false" aria-label="Changes" title="Changes">%s</span>'
                '<span class="ptab on" role="tab" tabindex="0" aria-selected="true" aria-label="%s" title="%s">%s</span><span class="ptab" role="tab" tabindex="0" aria-selected="false" aria-label="Browser" title="Browser">%s</span>'
                '<span class="padd" aria-label="Open a tab">%s</span><span class="end" style="margin-left:auto;display:flex"><span class="icb" role="button" aria-label="Maximise panel">%s</span><span class="icb" role="button" aria-label="Close side panel">%s</span></span></div>'
                % (self.ic('diff'), name, name, self.ic('doc'), self.ic('globe'), self.ic('plus'), self.ic('max'), self.ic('x')))
        head = '<div class="phd2"><b>%s</b><span class="pha"><span class="icb" role="button" aria-label="Tab menu" title="Tab menu">%s</span></span></div>' % (name, self.ic('more'))
        panel = '<aside class="panel">%s%s<div class="pbody" style="padding:0">%s</div></aside>' % (tabs, head, body)
        assert t.startswith('<aside class="panel"')
        return panel
