"""Helpers for Part A of the unfinished-rows designs (Engineer Designs): app access approvals, per-provider states,
ACP preview protocol, provider install and Update all, orchestrator summaries. Used by fix_parity_part_a.py.
All colours are tokens; classes added here start with pa-."""
import re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from shell2_lib import balanced, pick  # noqa: E402


def ic(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#%s"/></svg>' % (cls, i)


def chip(kind, text, dot=True):
    d = '<i class="sd"></i>' if dot else ''
    return '<span class="st %s">%s%s</span>' % (kind, d, text)


def tile(letter):
    return '<span class="pl" style="background:var(--sel);color:var(--t1)">%s</span>' % letter


def section_of(s, sid):
    a = s.index('<section id="%s"' % sid)
    return s[a:s.index('</section>', a) + 10]


class Tpl:
    def __init__(self, s):
        self.set_t = section_of(s, 's-x-provider-detail-update')
        self.chat_t = section_of(s, 'approval')

    # ---- Settings window with a new right pane
    def settings(self, sid, title, para, right, nav_on='Providers', collapsed=False, width=None, over=''):
        t = self.set_t.replace('id="s-x-provider-detail-update"', 'id="%s"' % sid, 1)
        t = re.sub(r'<h2>.*?</h2><p>.*?</p>', lambda m: '<h2>%s</h2><p>%s</p>' % (title, para), t, count=1, flags=re.S)
        i = t.index('<div class="r">')
        old = balanced(t, i)
        t = t[:i] + '<div class="r">' + right + '</div>' + t[i + len(old):]
        if nav_on != 'Providers':
            t = t.replace('<div class="nav on" style="height:28px">Providers</div>', '<div class="nav" style="height:28px">Providers</div>', 1)
            t = t.replace('<div class="nav" style="height:28px">%s</div>' % nav_on, '<div class="nav on" style="height:28px">%s</div>' % nav_on, 1)
        if collapsed or width:
            t = self._narrow(t, width or 640, settings=True)
        if over:
            t = t.replace('</main></div></div></div></section>', over + '</main></div></div></div></section>', 1)
        return t

    # ---- Chat window (thread) with a new timeline
    def chat(self, sid, title, para, tl, status=None, panel=None, collapsed=False, width=None, chip_html='', composer=None, after_comp='', engine=None):
        t = self.chat_t.replace('id="approval"', 'id="%s"' % sid, 1)
        t = re.sub(r'<h2>.*?</h2><p>.*?</p>', lambda m: '<h2>%s</h2><p>%s</p>' % (title, para), t, count=1, flags=re.S)
        i = t.index('<div class="tl">')
        old = balanced(t, i)
        t = t[:i] + '<div class="tl"><div class="col">' + tl + '</div></div>' + t[i + len(old):]
        if status:
            t = re.sub(r'<span class="status">.*?</span></span><div class="acts">', lambda m: '<span class="status">%s</span></span><div class="acts">' % status, t, count=1, flags=re.S)
        if chip_html:
            t = t.replace('fix/login</span><span class="status">', 'fix/login</span>' + chip_html + '<span class="status">', 1)
        if engine:
            t = t.replace('>Opus 5.5<', '>%s<' % engine, 1)
        if composer is not None:
            j = t.index('<div class="ecomp">')
            t = t[:j] + composer + t[j + len(balanced(t, j)):]
        if after_comp:
            j = t.index('<div class="ecomp">')
            k = j + len(balanced(t, j))
            t = t[:k] + after_comp + t[k:]
        a = t.index('<aside class="panel">')
        b = t.index('</aside>', a) + 8
        t = t[:a] + (panel or '') + t[b:]
        if not panel:
            t = t.replace('class="icb on" role="button" aria-label="Show side panel"', 'class="icb" role="button" aria-label="Show side panel"')
        if collapsed or width:
            t = self._narrow(t, width or 640)
        return t

    def _narrow(self, t, width, settings=False):
        t = t.replace('<div class="app uni has-side">', '<div class="app uni has-side collapsed" style="width:%dpx;height:700px">' % width, 1)
        t = t.replace('aria-label="Hide sidebar"', 'aria-label="Show sidebar"', 1)
        a = t.index('<aside class="side')
        b = t.index('</aside>', a) + 8
        t = t[:a] + t[b:]
        t = re.sub(r'<div class="ebody" style="grid-template-columns:224px minmax\(0,1fr\)">', '<div class="ebody" style="grid-template-columns:minmax(0,1fr)">', t, count=1)
        if settings:
            # narrow: the category column folds away; the page itself is full width
            i = t.index('<div class="l">')
            t = t[:i] + t[i + len(balanced(t, i)):]
            t = t.replace('<div class="split">', '<div class="split" style="grid-template-columns:minmax(0,1fr)">', 1)
            t = t.replace('<div class="r">', '<div class="r" style="padding-top:44px">', 1)
        return t


def banner(kind, icon, text, actions=''):
    return ('<div class="banner %s" style="margin:6px 0">%s<div>%s</div><div class="end">%s</div></div>'
            % (kind, ic(icon), text, actions))


def back_ph(back, title, sub=''):
    return ('<div class="ph"><span class="t3" style="font-size:12.5px;display:inline-flex;align-items:center;gap:4px">%s%s</span>'
            '<h3 style="font-size:18px">%s</h3>%s</div>' % (ic('i-left'), back, title, sub))


def list_ph(title, sub=''):
    return '<div class="ph"><h3 style="font-size:18px">%s</h3>%s</div>' % (title, sub)


def srow(label, small, right=''):
    return ('<div class="srow"><div class="lab2"><b>%s</b><small>%s</small></div>%s</div>' % (label, small, right))


def grp(t):
    return '<div class="grp" style="padding:18px 0 4px">%s</div>' % t


def btn(t, kind='btn', icon=None, extra=''):
    i = ic(icon) if icon else ''
    return '<span class="%s"%s>%s%s</span>' % (kind, (' style="%s"' % extra) if extra else '', i, t)


def prow(letter, name, sub, chips='', right=''):
    """One provider row in the Providers list."""
    return ('<div class="tr" style="grid-template-columns:28px minmax(0,1fr) auto auto"><span>%s</span>'
            '<span><b style="font-weight:400;color:var(--t1)">%s</b><br><small class="t3" style="font-size:12px">%s</small></span>'
            '<span style="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end">%s</span><span>%s</span></div>'
            % (tile(letter), name, sub, chips, right))


PA_CSS = """
/* Part A: app access approvals, provider states, install and update, orchestrator summaries */
.pa-fields{display:flex;flex-direction:column;gap:8px}
.pa-f{display:flex;flex-direction:column;gap:4px}
.pa-f>span{font-size:12px;color:var(--t3)}
.pa-q{display:flex;align-items:center;gap:10px}
.pa-q .pa-n{margin-left:auto;font-size:12px;color:var(--t3)}
.pa-done{display:flex;align-items:center;gap:9px;height:26px;color:var(--t3);font-size:12.5px}
.pa-prog{height:6px;border-radius:3px;background:var(--sel);overflow:hidden;min-width:120px}
.pa-prog>i{display:block;height:100%;background:var(--t2);border-radius:3px}
.pa-log{background:var(--raise);border-radius:10px;padding:8px 12px;font:11.5px/1.65 var(--mono);color:var(--t2);display:flex;flex-direction:column}
.pa-log b{font-weight:400;color:var(--t1)}
.pa-leg{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.4fr);gap:8px 18px;align-items:center}
.pa-sum{border:1px solid var(--line2);border-radius:14px;padding:12px 14px;display:flex;flex-direction:column;gap:8px;background:var(--main)}
.pa-sum .pa-h{display:flex;align-items:center;gap:10px}
.pa-sum .pa-h b{font-weight:500;color:var(--t1)}
.pa-sum .pa-w{display:grid;grid-template-columns:18px minmax(0,1fr) auto;gap:10px;align-items:center;min-height:30px;border-top:1px solid var(--line)}
.pa-sum .pa-w:first-of-type{border-top:0}
.pa-sum .pa-w small{color:var(--t3);font-size:12px}
.pa-cap{font-size:11.5px;color:var(--t3);padding:2px 0}
"""
