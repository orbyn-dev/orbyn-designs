"""Shared pieces for the T3 gaps frames (Group 4). Everything is copied from existing frames at build time, so no new component or style is introduced;
only inline styles made of the page's own tokens are used. Imported by kit/fix_engineer_t3_gaps.py."""
import re


class Lib:
    def __init__(self, src):
        self.src = src

        def sec(i):
            m = re.search(r'<section id="%s">.*?</section>' % re.escape(i), src, re.S)
            assert m, i
            return m.group(0)
        self.sec = sec
        t3 = sec('thread-prs-three')
        pr = sec('pr-list-running')
        nar = sec('welcome-agents-narrow')
        npj = sec('no-projects')
        self.TB = t3[t3.index('<div class="tb">'):t3.index('<div class="ebody"')]
        self.TB_N = nar[nar.index('<div class="tb">'):nar.index('<div class="ebody"')]
        self.ASIDE_T = t3[t3.index('<aside class="side">'):t3.index('</aside>') + 8]
        self.ASIDE_PR = pr[pr.index('<aside class="side">'):pr.index('</aside>') + 8]
        self.ASIDE_NP = npj[npj.index('<aside class="side">'):npj.index('</aside>') + 8]
        self.PANEL = t3[t3.index('<aside class="panel">'):t3.index('</aside>', t3.index('<aside class="panel">')) + 8]
        a = t3.index('<div class="ecomp">')
        self.COMPOSER = t3[a:t3.index('</div></div></div><aside class="panel">') + 12]
        self.PROJ = sec('s-projects')
        assert self.ASIDE_T.count('<aside') == 1 and self.PANEL.count('</aside>') == 1 and self.COMPOSER.endswith('</div></div>')

    # ------------------------------------------------------------------ atoms
    @staticmethod
    def ic(n, c='ic sm', style=''):
        return '<svg class="%s" aria-hidden="true"%s><use href="#i-%s"/></svg>' % (c, (' style="%s"' % style) if style else '', n)

    PLANNED = '<span class="st planned"><i class="sd"></i>Planned</span>'
    BETA = '<span class="st beta"><i class="sd"></i>Beta</span>'

    @staticmethod
    def av(initials, c):
        return '<span class="av2" style="background:var(--c%d)">%s</span>' % (c, initials)

    def avs(self, people):
        return '<span class="avs">%s</span>' % ''.join(self.av(i, c) for i, c in people)

    @staticmethod
    def label(name, c):
        return ('<span class="pillx" style="height:20px;padding:0 8px;gap:5px"><i style="width:7px;height:7px;border-radius:50%%;background:var(--c%d);flex:none"></i>%s</span>' % (c, name))

    # closed as not planned: its own glyph (a ring with a slash), only where the tracker reports it (GitHub); every other closed issue is plain Closed
    NP_SVG = '<svg class="ic sm" aria-hidden="true"%s viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M6.5 17.5l11-11"/></svg>'

    def state_ic(self, state, style='color:var(--t3)'):
        if state == 'open':
            return self.ic('rec', 'ic sm')
        if state == 'np':
            return self.NP_SVG % ((' style="%s"' % style) if style else '')
        return self.ic('ok', 'ic sm', style)

    STATE_WORD = {'open': 'Open', 'closed': 'Closed', 'np': 'Closed as not planned'}

    @classmethod
    def pillstate(cls, state):
        return '<span class="pillx">%s</span>' % cls.STATE_WORD[state]

    @staticmethod
    def mono(t):
        return '<span class="mono">%s</span>' % t

    @staticmethod
    def pl(mono):
        return '<span class="pl" style="background:var(--sel);color:var(--t1)">%s</span>' % mono

    # ------------------------------------------------------------------ shells
    def side_issues(self, active=None, thread_tags=None, on_thread=False):
        """left bar with the Issues row (Beta) after Pull requests; active: 'issues' | None"""
        s = self.ASIDE_T
        if not on_thread:
            s = s.replace('<div class="nav sub on">', '<div class="nav sub">', 1)
        row = ('<div class="nav%s"><svg class="ic"><use href="#i-hash"/></svg>Issues<span class="n">Beta</span></div>' % (' on' if active == 'issues' else ''))
        pr = '<div class="nav"><svg class="ic"><use href="#i-pr"/></svg>Pull requests</div>'
        assert s.count(pr) == 1
        s = s.replace(pr, pr + row)
        for name, tag in (thread_tags or {}).items():
            old = '<span class="nm">%s</span>' % name
            assert s.count(old) == 1, name
            s = s.replace(old, old + tag)
        return s

    def side_pr(self):
        s = self.ASIDE_PR
        pr = '<div class="nav on"><svg class="ic"><use href="#i-pr"/></svg>Pull requests</div>'
        assert s.count(pr) == 1
        return s.replace(pr, pr + '<div class="nav"><svg class="ic"><use href="#i-hash"/></svg>Issues<span class="n">Beta</span></div>')

    def wide(self, side, main, height=None, extra=''):
        st = ' style="height:%dpx"' % height if height else ''
        return ('<div class="stage"><div class="app uni has-side"%s>%s<div class="ebody" style="grid-template-columns:224px minmax(0,1fr)">%s<main class="emain ">%s%s</main></div></div></div>'
                % (st, self.TB, side, main, extra))

    def narrow(self, main, w=640, h=700, extra=''):
        return ('<div class="stage"><div class="app uni has-side collapsed" style="width:%dpx;height:%dpx">%s<div class="ebody" style="grid-template-columns:minmax(0,1fr)"><main class="emain ">%s%s</main></div></div></div>'
                % (w, h, self.TB_N, main, extra))

    @staticmethod
    def phones(*items):
        return '<div class="stage"><div class="phonepair">%s</div></div>' % ''.join(items)

    @staticmethod
    def phone(inner, title=None, sub=None, ttl_style='font-size:19px'):
        h = '<div class="phone app"><div class="top"><span>9:41</span><span>●●●</span></div>'
        if title:
            h += '<div class="ttl" style="%s">%s</div>' % (ttl_style, title)
        if sub:
            h += '<div class="sub">%s</div>' % sub
        return h + inner + '</div>'

    @staticmethod
    def section(sid, title, label, desc, body):
        lab = '<span class="sbb-label">%s</span>' % label if label else ''
        return '<section id="%s"><h2>%s%s</h2><p>%s</p>%s</section>' % (sid, title, lab, desc, body)

    def settings_body(self, base, inner, scrim=None):
        """a Settings window cloned from section `base` (everything before .r is kept); .r is rebuilt from `inner`; a scrim goes inside the window"""
        t = self.sec(base)
        tail = '</div></div></div></main></div></div></div></section>'
        assert t.endswith(tail), base
        k = t.find('<div class="r">')
        assert k > 0 and t.count('<div class="r">') == 1
        pre = t[:k]
        pre = pre[pre.find('<div class="stage">'):]
        out = pre + '<div class="r">' + inner + tail[:-len('</section>')]
        if scrim:
            cut = len(out) - len('</div></div>')
            out = out[:cut] + scrim + out[cut:]
        return out

    # ------------------------------------------------------------------ page heads
    def page_head(self, title, beta=True, acts=None):
        return ('<div class="ph bar"><h3>%s</h3><span class="sub">%s</span><div class="acts">%s</div></div>'
                % (title, self.BETA if beta else '', acts if acts is not None else
                   '<span class="upd">Updated 2 min ago</span><span class="icb" role="button" aria-label="Refresh">%s</span>' % self.ic('refresh')))

    # ------------------------------------------------------------------ thread pieces
    def thread_head(self, chips='', sub_extra='', title='Fix login redirect', branch='fix/login'):
        return ('<div class="ph bar"><h3><span style="white-space:nowrap">%s</span></h3><span class="sub"><span class="hm">%s%s</span>%s</span><div class="acts">%s'
                '<span class="dbtn" role="button" aria-haspopup="dialog" aria-pressed="false" aria-label="Details">%sDetails</span>'
                '<span class="icb" role="button" aria-label="Terminal">%s</span><span class="icb on" role="button" aria-label="Show side panel">%s</span></div></div>'
                % (title, self.ic('branch'), branch, sub_extra, chips, self.ic('info'), self.ic('term'), self.ic('panel')))

    CONV = ('<div class="tl"><div class="col"><div class="you">Find out why login sends people back to /home instead of the page they were on.</div>'
            '<div class="steps"><div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-eye"/></svg>Read 4 files</div>'
            '<div class="step"><svg class="ic sm" aria-hidden="true"><use href="#i-edit"/></svg>Edited <span class="t2">auth/redirect.ts</span><span class="num">+2 <span class="r">−1</span></span></div></div>'
            '<div class="say">The redirect ignored <code>next</code>. I changed it and the tests now expect the original page.</div></div></div>')

    def thread_main(self, chips='', pop='', sub_extra='', panel=None, title='Fix login redirect', branch='fix/login'):
        return ('<div class="ecol">%s%s%s</div>%s%s' % (self.thread_head(chips, sub_extra, title, branch), self.CONV, self.COMPOSER, panel or self.PANEL, pop))

    # ------------------------------------------------------------------ issue pieces
    # fields follow T3 Code's IssueSummary (displayKey, title, author, state with closeReason, updatedAt, assignees, labels, commentCount); GitHub is the only tracker that reports closed as not planned
    ISSUES = {
        'g412': dict(tr='GitHub', key='#412', title='Login sends people back to /home', state='open', labels=[('bug', 4), ('auth', 1)], who=[('RC', 1)], upd='4m', author='riley', cm=3),
        'g409': dict(tr='GitHub', key='#409', title='Project icon picker is not reachable by keyboard', state='open', labels=[('a11y', 3), ('design', 2)], who=[('MK', 2)], upd='2h', author='mika', cm=2),
        'g405': dict(tr='GitHub', key='#405', title='Usage cost filters reset on reload', state='open', labels=[('bug', 4)], who=[], upd='1d', author='sam', cm=0),
        'g398': dict(tr='GitHub', key='#398', title='Calendar feed token should expire', state='open', labels=[('security', 1)], who=[('SR', 2), ('RC', 1)], upd='2d', author='sam', cm=5),
        'g391': dict(tr='GitHub', key='#391', title='Settings rows jump when a scope changes', state='closed', labels=[('bug', 4)], who=[('RC', 1)], upd='5d', author='mika', cm=4),
        'g388': dict(tr='GitHub', key='#388', title='Build for Windows on ARM', state='np', labels=[('feature', 3)], who=[], upd='9d', author='sam', cm=6),
        'l87': dict(tr='Linear', key='ORB-87', title='Show Issues next to Pull requests', state='open', labels=[('design', 2)], who=[('MK', 2)], upd='3h', author='riley', cm=1),
        'l91': dict(tr='Linear', key='ORB-91', title='Icon picker search is slow', state='open', labels=[('design', 2)], who=[('MK', 2)], upd='2d', author='mika', cm=0),
        'l70': dict(tr='Linear', key='ORB-70', title='Export usage as CSV', state='closed', labels=[('feature', 3)], who=[('SR', 2)], upd='1w', author='sam', cm=2),
        'gl31': dict(tr='GitLab', key='#31', title='Runner goes offline after an update', state='open', labels=[('ci', 3)], who=[('SR', 2)], upd='1d', author='sam', cm=2),
        'az220': dict(tr='Azure DevOps', key='#220', title='Install page link returns 404', state='open', labels=[('docs', 1)], who=[], upd='4d', author='mika', cm=0),
        'fj18': dict(tr='Forgejo', key='#18', title='Mirror fails over SSH', state='closed', labels=[('bug', 4)], who=[('RC', 1)], upd='1w', author='riley', cm=3),
    }
    # tracker -> (mark, host, scope); a git host's tracker is addressed by repository, Linear by team
    TRK = {'GitHub': ('GH', 'github.com', 'orbyn-dev/orbyn-engineering'), 'Linear': ('LN', 'linear.app', 'Orbyn team'), 'GitLab': ('GL', 'gitlab.com', 'orbyn/runner'),
           'Azure DevOps': ('AZ', 'dev.azure.com', 'orbyn/docs'), 'Forgejo': ('FJ', 'git.orbyn.dev', 'orbyn/mirror')}
    TRK_MONO = {'GitHub': 'GH', 'GitLab': 'GL', 'Azure DevOps': 'AZ', 'Forgejo': 'FJ', 'Linear': 'LN', 'All trackers': '·'}
    GRID = '22px minmax(0,1fr) 128px 148px 64px 40px 40px'

    def cmt(self, n):
        if not n:
            return ''
        return '<span class="t3" style="display:inline-flex;align-items:center;gap:3px;font-size:12px" role="img" aria-label="%d comments">%s%d</span>' % (n, self.ic('chat', 'ic sm', 'width:12px;height:12px'), n)

    def issue_row(self, k, hover=False):
        d = self.ISSUES[k]
        muted = d['state'] != 'open'
        labs = ''.join(self.label(n, c) for n, c in d['labels'][:2])
        if len(d['labels']) > 2:
            labs += '<span class="t3" style="font-size:11.5px">+%d</span>' % (len(d['labels']) - 2)
        who = self.avs(d['who']) if d['who'] else '<span class="t3" style="font-size:12px">None</span>'
        return ('<div class="tr" style="grid-template-columns:%s%s"><span><span role="img" aria-label="%s">%s</span></span><span style="display:block;min-width:0"><b style="font-weight:500;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;display:block%s"><span class="t3" style="font-weight:400;margin-right:6px;font-variant-numeric:tabular-nums">%s</span>%s</b>'
                '<span class="t3" style="font-size:12px;display:block;overflow:hidden;white-space:nowrap;text-overflow:ellipsis">opened by %s</span></span><span style="display:flex;gap:4px;align-items:center;min-width:0;overflow:hidden">%s</span>'
                '<span>%s</span><span>%s</span><span>%s</span><span><span class="t3">%s</span></span></div>'
                % (self.GRID, ';background:var(--raise)' if hover else '', self.STATE_WORD[d['state']], self.state_ic(d['state']), ';color:var(--t3)' if muted else '', d['key'], d['title'], d['author'], labs,
                   self.pillstate(d['state']), who, self.cmt(d['cm']), d['upd']))

    def issue_head_row(self):
        return ('<div class="tr h" style="grid-template-columns:%s"><span></span><span>Issue</span><span>Labels</span><span>State</span><span>Assignees</span><span></span><span>Updated</span></div>' % self.GRID)

    def tracker_head(self, tracker, projects=1, state=None):
        mono, host, scope = self.TRK[tracker]
        return ('<div style="display:flex;align-items:center;gap:8px;padding:16px 4px 6px;font-size:12px;color:var(--t2)">%s<b style="font-weight:500;color:var(--t1)">%s</b><span class="t3">· %s</span><span class="t3">· %d project%s</span></div>'
                % (self.pl(mono), tracker, host, projects, '' if projects == 1 else 's'))

    def issue_section(self, tracker, keys, more=False, note=''):
        rows = ''.join(self.issue_row(k) for k in keys)
        body = ('<div class="tbl">%s</div>' % rows) if keys else ''
        more_h = '<div style="padding:6px 4px"><span class="ghost sm" role="button">Load more</span></div>' if more else ''
        return self.tracker_head(tracker) + note + body + more_h

    def issue_groups(self, groups):
        """groups: list of (tracker, [keys], dict(more=bool, note=html)); trackers are merged in one list, one section each, as T3 Code does."""
        secs = ''
        for g in groups:
            tr, keys = g[0], g[1]
            opt = g[2] if len(g) > 2 else {}
            secs += self.issue_section(tr, keys, opt.get('more', False), opt.get('note', ''))
        return '<div class="pad" style="padding-top:0"><div class="tbl">%s</div>%s</div>' % (self.issue_head_row(), secs)

    def issue_table(self, keys):
        return self.issue_groups([('GitHub', keys)])

    def issue_toolbar(self, tab='open', counts=('Open · 6', 'Closed · 14', 'All'), search='Search issues', tracker='All trackers', filters='Filters', extra_chips='', narrow=False):
        pills = ''.join('<span class="pill%s">%s</span>' % (' on' if i == ['open', 'closed', 'all'].index(tab) else '', t) for i, t in enumerate(counts))
        sch = ('<div class="fld sr"><div class="inp">%s<span class="%s">%s</span><kbd>/</kbd></div></div>'
               % (self.ic('search'), 'fph' if search.startswith('Search') else 'v', search))
        trk = '<span class="sel" aria-haspopup="menu" aria-label="Filter by tracker">%s&nbsp;%s%s</span>' % (self.pl(self.TRK_MONO.get(tracker, 'A')) if tracker in self.TRK_MONO else '', tracker, self.ic('down'))
        return ('<div class="tbx"><div class="tbp">%s</div><div class="tbr">%s%s<span class="sel">%s%s</span><span class="sel">Sort: Updated%s</span>%s</div></div>%s'
                % (pills, sch, trk, self.ic('sliders'), filters, self.ic('down'), self.PLANNED, extra_chips))

    def chip_row(self, chips):
        return '<div style="display:flex;gap:6px;padding:0 28px 8px;align-items:center;flex-wrap:wrap">%s</div>' % chips

    def center(self, icon, title, text, actions='', extra='', color='var(--t3)'):
        return ('<div style="flex:1;display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:8px;padding:0 28px 80px"><span style="color:%s">%s</span>'
                '<b style="font-weight:500;font-size:15px;color:var(--t1)">%s</b><span class="t3" style="max-width:460px">%s</span>%s%s</div>'
                % (color, self.ic(icon, 'ic'), title, text, extra, ('<div style="display:flex;gap:6px;margin-top:6px">%s</div>' % actions) if actions else ''))

    def issue_chip(self, state='open', text='#412', on=False, many=False):
        ic = self.state_ic(state, '')
        if many:
            ic = self.ic('hash')
        return ('<span class="prchip%s" role="button" aria-haspopup="dialog" aria-expanded="%s" aria-label="Linked issues">%s%s</span>'
                % (' on' if on else '', 'true' if on else 'false', ic, text))

    def issue_prr(self, k, hover=False):
        """a linked issue in the thread's popover: state glyph, key and title, then author, tracker mark and repository, comments and time (T3 Code's linked issue row)"""
        d = self.ISSUES[k]
        mono, host, scope = self.TRK[d['tr']]
        return ('<div class="prr" role="link" tabindex="0" aria-label="%s %s" style="grid-template-columns:minmax(0,1fr) auto%s"><span class="tt"><span role="img" aria-label="%s">%s</span><span class="n">%s</span><b>%s</b></span><span class="wt">%s<span class="t3" style="font-size:12px;margin-left:8px">%s</span></span>'
                '<span class="mt"><span>%s</span><span class="t3">%s</span><span class="t3">%s</span></span></div>'
                % (d['key'], d['title'], ';background:var(--raise)' if hover else '', self.STATE_WORD[d['state']], self.state_ic(d['state']), d['key'], d['title'],
                   self.cmt(d['cm']), d['upd'], d['author'], d['tr'], scope))

    def pop(self, inner, w=420, style='right:470px;top:38px', label='Linked issues'):
        return '<div class="prpop" role="dialog" aria-label="%s" style="width:%dpx;%s">%s</div>' % (label, w, style, inner)

    def thread_row(self, title, engine, branch, state, when='', rel=None, indent=0, current=False, rel_ic=None):
        res = {'running': '<span class="res blue"><i class="spin" aria-label="Working"></i>Running</span>',
               'needs': '<span class="res amber">Needs you</span>', 'failed': '<span class="res red">%s Failed</span>' % self.ic('x'),
               'done': '<span class="t3" style="font-size:12px">%s</span>' % when}[state]
        relh = ('<span class="pillx" style="height:20px">%s%s</span>' % (self.ic(rel_ic, 'ic sm', 'width:12px;height:12px') if rel_ic else '', rel)) if rel else ''
        cur = '<span class="t3" style="font-size:11.5px">This thread</span>' if current else ''
        return ('<div class="prr" role="link" tabindex="0" style="grid-template-columns:minmax(0,1fr) auto;padding-left:%dpx%s"><span class="tt">%s<b>%s</b>%s</span><span class="wt">%s</span>'
                '<span class="mt"><span>%s</span><span class="mono">%s</span>%s</span></div>'
                % (10 + indent * 22, ';background:var(--sel)' if current else '', relh, title, cur, res, engine, branch, ''))

    # ------------------------------------------------------------------ Changes panel of a thread across repositories
    def repo_changes_panel(self, groups, other=None, sel=None, hdr_repo=None, filt='Filter files'):
        """The Changes panel of changes-default with the file list grouped by repository, as the app's ChangedFiles does for a multi-repository thread: a header per
        repository (name, the thread's branch, +/- counts, its own Git menu button), the repository's files under it with paths relative to it, then an 'Other files' group
        for files no repository claims. groups: [dict(name, branch, files=[(letter, path, add, del)])]; sel: (group index or None for Other, file index); hdr_repo: the repository
        name shown before the path in the file header (a repository label tells two files of the same name apart)."""
        import re as _re
        tpl = self.sec('changes-default')
        a0 = tpl.index('<aside class="panel"')
        aside = tpl[a0:tpl.index('</aside>', a0) + 8]
        pre = aside[:aside.index('<div class="fl2">')]
        d2 = aside[aside.index('<div class="d2">'):aside.index('<div class="x2foot">')]
        fh = aside[aside.index('<div class="fh2">'):aside.index('<div class="d2">')]
        tot = [sum(f[2] for g in groups for f in g['files']), sum(f[3] for g in groups for f in g['files'])]
        for f in (other or []):
            tot[0] += f[2]
            tot[1] += f[3]
        pre = _re.sub(r'<span class="num x2n">\+\d+ <span class="r">−\d+</span></span>', '<span class="num x2n">+%d <span class="r">−%d</span></span>' % tuple(tot), pre, count=1)

        def row(f, on):
            return '<div class="fli%s"><span class="xm %s">%s</span><span class="nm">%s</span><span class="num">+%d −%d</span></div>' % (' on' if on else '', {'M': 'm', 'A': 'a'}.get(f[0], 'm'), f[0], f[1], f[2], f[3])

        def head(name, branch, a, d, menu=True):
            btn = ('<span class="icb" role="button" aria-haspopup="menu" aria-label="Git actions for %s" title="Git actions for %s">%s</span>' % (name, name, self.ic('more'))) if menu else ''
            br = ('<span class="mono t3" style="font-size:11.5px">%s</span>' % branch) if branch else ''
            return ('<div style="display:flex;align-items:center;gap:8px;padding:8px 8px 3px;min-width:0"><b style="font-weight:500;color:var(--t1);font-size:12.5px;flex:none">%s</b>%s'
                    '<span class="num" style="margin-left:auto">%s</span>%s</div>' % (name, br, ('+%d <span class="r">−%d</span>' % (a, d)) if a is not None else '', btn))
        body = '<div class="flf">%s<span class="t3">%s</span></div>' % (self.ic('search', 'ic sm'), filt)
        for gi, g in enumerate(groups):
            a, d = sum(f[2] for f in g['files']), sum(f[3] for f in g['files'])
            rows = ''.join(row(f, sel == (gi, fi)) for fi, f in enumerate(g['files']))
            body += '<div role="group" aria-label="%s changes">%s%s</div>' % (g['name'], head(g['name'], g['branch'], a, d), rows)
        if other:
            rows = ''.join(row(f, sel == (None, fi)) for fi, f in enumerate(other))
            body += '<div role="group" aria-label="Other changed files">%s%s</div>' % (head('Other files', None, None, None, False), rows)
        gi, fi = sel
        f = (other if gi is None else groups[gi]['files'])[fi]
        fhd = ('<div class="fh2"><span class="xm %s">%s</span>%s<span class="nm">%s</span><span class="num">+%d <span class="r">−%d</span></span>'
               '<span class="icb" role="button" aria-label="Open in editor" title="Open in editor">%s</span><span class="icb" role="button" aria-haspopup="menu" aria-label="Actions for %s" title="Actions for %s">%s</span></div>'
               % ({'M': 'm', 'A': 'a'}.get(f[0], 'm'), f[0], ('<span class="pillx" style="height:18px;font-size:11px;flex:none">%s</span>' % hdr_repo) if hdr_repo else '', f[1], f[2], f[3],
                  self.ic('edit'), f[1], f[1], self.ic('more')))
        return pre + '<div class="fl2">' + body + '</div>' + fhd + d2 + '</div></aside>'
