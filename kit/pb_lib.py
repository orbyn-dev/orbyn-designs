"""Shared pieces for the browser, devices and settings parity frames (pb-*). Everything is cloned from existing frames at build time (settings windows, the
browser panel of x-browser-device, the thread banners); only inline styles made of the page's own tokens are used, so no component or style is added.
Imported by kit/fix_engineer_parity_browser.py."""
import re
from t3gap_lib import Lib


class PB(Lib):
    def __init__(self, src):
        super().__init__(src)
        bd = self.sec('x-browser-device')
        self.BD = bd
        self.SIDE_B = bd[bd.index('<aside class="side'):bd.index('</aside>') + 8]
        a = bd.index('<div class="ecol">')
        b = bd.index('<aside class="panel"')
        chat = bd[a:b]
        self.CHAT_HEAD = chat[:chat.index('<div class="tl">')]
        self.CHAT_COMP = chat[chat.index('<div class="ecomp">'):]
        assert self.CHAT_COMP.endswith('</div></div>') or True
        self.TABS = bd[bd.index('<aside class="panel"'):bd.index('<div class="phd2">')]
        self.TAB_MENU = ('<span class="pha"><span class="icb" role="button" aria-label="Tab menu" title="Tab menu"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span></span>')
        assert self.TAB_MENU in bd

    # ------------------------------------------------------------------ small atoms
    def pill(self, kind):
        return {'beta': self.BETA, 'planned': self.PLANNED}[kind]

    def err(self, text, mt=6):
        return ('<div role="alert" style="display:flex;align-items:flex-start;gap:6px;color:var(--red);font-size:12px;margin-top:%dpx;line-height:1.4">%s<span>%s</span></div>'
                % (mt, self.ic('alert', 'ic sm', 'flex:none;margin-top:1px'), text))

    def note(self, text, mt=6, color='var(--t3)'):
        return '<div style="font-size:12px;color:%s;margin-top:%dpx;line-height:1.4">%s</div>' % (color, mt, text)

    @staticmethod
    def caret():
        return '<span style="width:1px;height:15px;background:var(--t1);margin-left:1px;flex:none"></span>'

    def tin(self, text, w=None, mono=True, bad=False, focus=False, ph=False, caret=False):
        st = []
        if w:
            st.append('width:%dpx' % w)
        if bad:
            st.append('box-shadow:inset 0 0 0 1px var(--red);border-color:var(--red)')
        if focus and not bad:
            st.append('outline:2px solid var(--t1);outline-offset:1px')
        if ph:
            st.append('color:var(--t3)')
        inner = (self.caret() + text) if (ph and caret) else (text + (self.caret() if caret else ''))
        return '<span class="tin%s"%s>%s</span>' % (' mono' if mono else '', (' style="%s"' % ';'.join(st)) if st else '', inner)

    # ------------------------------------------------------------------ settings windows
    def set_nav(self, html, name, browser=False):
        html = re.sub(r'<div class="nav on" style="height:28px">', '<div class="nav" style="height:28px">', html, count=1)
        if browser:
            w = '<div class="nav" style="height:28px">Worktrees</div>'
            assert html.count(w) == 1
            html = html.replace(w, w + '<div class="nav" style="height:28px">Browser</div>')
        old = '<div class="nav" style="height:28px">%s</div>' % name
        assert html.count(old) == 1, name
        return html.replace(old, '<div class="nav on" style="height:28px">%s</div>' % name)

    def crumb(self, parts, mt=18):
        """Settings breadcrumb: ancestors grey, a chevron, the current page bold (the Crew escape pages' crumb)."""
        out = ''
        for i, p in enumerate(parts):
            if i == len(parts) - 1:
                out += '<b style="color:var(--t1);font-weight:500">%s</b>' % p
            else:
                out += '<span role="link" tabindex="0" style="color:var(--t3)">%s</span>%s' % (p, self.ic('right', 'ic xs'))
        return ('<div role="navigation" aria-label="Breadcrumb" style="display:flex;align-items:center;gap:6px;padding:%dpx 28px 0;font-size:12.5px;color:var(--t3)">%s</div>' % (mt, out))

    def rpage(self, title, body, pill='', crumb=None, back=None, gap=0, tpad=None):
        """the .r column of a Settings window: optional crumb row, header with title (and a Beta or Planned pill), then the page body"""
        head = ''
        if crumb:
            head += self.crumb(crumb)
        ph_style = ' style="padding-top:6px"' if crumb else ''
        lead = ''
        if back:
            lead = ('<span role="link" tabindex="0" style="color:var(--t3);font-size:12.5px;display:inline-flex;align-items:center;gap:4px">%s%s</span>' % (self.ic('left'), back))
        h = ('%s<div class="ph"%s>%s<h3 style="font-size:18px">%s</h3>%s<span class="acts"><span class="icb" role="button" aria-label="Close settings" title="Close settings">%s</span></span></div>'
             % (head, ph_style, lead, title, pill, self.ic('x', 'ic')))
        return h + '<div class="pad" style="gap:%dpx">%s</div>' % (gap, body)

    def settings(self, nav, inner, base='s-x-chat-links', browser=False, scrim=None, menu=None, height=None):
        html = self.settings_body(base, inner, scrim)
        html = self.set_nav(html, nav, browser)
        if menu:
            assert html.count('</main>') == 1
            html = html.replace('</main>', menu + '</main>', 1)
        if height:
            assert html.count('style="height:784px"') == 1
            html = html.replace('style="height:784px"', 'style="height:%dpx"' % height, 1)
        return html

    def srow(self, title, small='', right='', first=False):
        return ('<div class="srow"><div class="lab2"><b>%s</b>%s</div>%s</div>' % (title, ('<small>%s</small>' % small) if small else '', right))

    def sel(self, text, w=170):
        return '<span class="sel" style="min-width:%dpx;justify-content:space-between">%s%s</span>' % (w, text, self.ic('down', 'ic sm', 'color:var(--t3)'))

    def toast(self, text, actions=''):
        return '<div class="toast" role="status">%s<span>%s</span>%s</div>' % (self.ic('check2', 'ic sm', 'color:var(--green);flex:none'), text, ('<span class="ta">%s</span>' % actions) if actions else '')

    # ------------------------------------------------------------------ thread window with the Browser panel
    def chat_tl(self, steps, you='Find out why login sends people back to /home instead of the page they were on.', say=''):
        return ('<div class="tl"><div class="col"><div class="you">%s</div><div class="steps">%s</div>%s</div></div>' % (you, steps, ('<div class="say">%s</div>' % say) if say else ''))

    def step(self, icon, text, extra=''):
        return '<div class="step">%s%s%s</div>' % (self.ic(icon), text, extra)

    def chat(self, tl, status='<i class="spin" aria-label="Running"></i>Running'):
        head = self.CHAT_HEAD
        old = '<span class="status"><i class="spin" aria-label="Running"></i>Running</span>'
        assert old in head
        head = head.replace(old, '<span class="status">%s</span>' % status)
        return head + tl + self.CHAT_COMP

    HAND = ('<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><path d="M8 13V6.5a1.5 1.5 0 0 1 3 0V11M11 10.5V5a1.5 1.5 0 0 1 3 0v6M14 10.5V6.5a1.5 1.5 0 0 1 3 0V14'
            'M8 13l-1.7-2.3a1.5 1.5 0 0 0-2.4 1.8L7.2 17A5.5 5.5 0 0 0 11.500 20H13a4.500 4.500 0 0 0 4.500-4.500V11"/></svg>')

    def hand(self, pressed=False, label=None):
        label = label or ('Give control back' if pressed else 'Take control')
        return ('<span class="icb%s" role="button" aria-pressed="%s" aria-label="%s" title="%s"%s>%s</span>'
                % (' on' if pressed else '', 'true' if pressed else 'false', label, label, ' style="background:var(--sel);color:var(--t1)"' if pressed else '', self.HAND))

    def icb(self, icon, label, on=False):
        return ('<span class="icb%s" role="button" aria-label="%s" title="%s"%s>%s</span>' % (' on' if on else '', label, label, ' style="background:var(--sel);color:var(--t1)"' if on else '', self.ic(icon)))

    def urlrow(self, url='localhost:5173', lock=True, extra='', hand=None, pick=True, more=True):
        tools = (self.icb('cursor', 'Pick an element') if pick else '') + (hand if hand is not None else self.hand()) + (self.icb('more', 'More page actions') if more else '')
        return ('<div style="display:flex;align-items:center;gap:6px;padding:8px 10px"><span class="icb" role="button" aria-label="Back">%s</span><span class="icb" role="button" aria-label="Reload">%s</span>'
                '<div class="urlb">%s<span class="mono">%s</span></div>%s%s</div>'
                % (self.ic('left'), self.ic('refresh'), self.ic('lock') if lock else '', url, extra, tools))

    CHIPS = ('<div style="display:flex;gap:6px;padding:0 10px 4px"><span class="fchip" style="background:var(--sel);color:var(--t1)">localhost:5173<span class="icb" role="button" aria-label="Close page" '
             'style="width:16px;height:16px"><svg class="ic sm" aria-hidden="true"><use href="#i-x"/></svg></span></span><span class="icb" role="button" aria-label="New page" style="width:24px;height:24px">'
             '<svg class="ic sm" aria-hidden="true"><use href="#i-plus"/></svg></span></div>')

    SITE = ('<div class="site"><div style="height:34px;display:flex;align-items:center;gap:8px;padding:0 12px;background:var(--main);border-bottom:1px solid var(--line)"><b style="font-weight:500;font-size:12px">Acme</b>'
            '<span class="t3" style="font-size:11.5px;margin-left:auto">Sign in</span></div><div style="flex:1;display:grid;place-items:center"><div style="width:220px;display:flex;flex-direction:column;gap:8px">'
            '<span class="field" style="height:30px">Email</span><span class="field" style="height:30px">Password</span><span class="btn" style="justify-content:center">Sign in</span></div></div></div>')

    def panel(self, inner, narrow=False, pill='', foot=''):
        w = ' style="width:320px"' if narrow else ''
        tabs = self.TABS.replace('<aside class="panel"', '<aside class="panel"%s' % w, 1)
        return ('%s<div class="phd2"><b>Browser</b>%s%s</div><div class="pbody"><div style="display:flex;flex-direction:column;padding-top:6px;min-height:0;flex:1;padding-top:0">%s</div></div>%s</aside>'
                % (tabs, pill, self.TAB_MENU, inner, foot))

    def foot(self, icon, text, right='', spin=False, color=None):
        lead = '<i class="spin" aria-label="Working"></i>' if spin else self.ic(icon)
        st = ' style="color:%s"' % color if color else ''
        return '<div class="pb-foot">%s<span%s>%s</span><span class="pb-sp"></span>%s</div>' % (lead, st, text, right)

    def bwin(self, tl, panel, status='<i class="spin" aria-label="Running"></i>Running', height=None, extra='', still=False):
        """thread window (left bar in the Threads view, the conversation, then the Browser panel)"""
        main = '%s%s' % (self.chat(tl, status), panel)
        side = self.SIDE_B
        if 'spin' not in status:
            old = '<span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span>'
            assert side.count(old) == 1
            side = side.replace(old, '<span class="nm">Fix login redirect</span><span class="n">%s</span>' % ('<span class="dot amber"></span>' if 'Waiting' in status else ''))
        return self.wide(side, main, height=height, extra=extra)
