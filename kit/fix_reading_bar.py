"""Engineer Designs: Reading layout uses the single 44px unified bar (Anh, 2026-11-08).
shell-reading and thread-details-reading: traffic lights, sidebar toggle, back/forward on the left; the thread title with
the branch chip and status; Git, Details, Terminal, panel and More on the right; one centre line. No window-title bar
with "Orbyn · <thread title>", no second header row, no repeated large heading. Git and Details share one style
(unfilled); a button is filled only while the panel it opens is open.
Idempotent: does nothing if the css marker exists. Run from the repo root."""
import sys
P = 'artifacts/engineer-designs.html'
s = open(P).read()
if '/* Reading bar (2026-11-08)' in s:
    sys.exit(0)

CSS = '''/* Reading bar (2026-11-08): one 44px bar. Title and chips left of the actions, all on the bar's centre line. */
.app.uni.no-side>.tb{padding-right:360px;box-sizing:border-box}
.app.uni.no-side>.tb .ttl{display:flex;align-items:center;gap:10px;min-width:0;flex:1;margin-left:8px;font-size:13.5px;color:var(--t3)}
.app.uni.no-side>.tb .ttl b{font-weight:500;color:var(--t1);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-width:0;flex:0 1 auto}
.app.uni.no-side>.tb .ttl .hm,.app.uni.no-side>.tb .ttl .status{flex:none;white-space:nowrap}
.app.uni.no-side>.tbr{top:8px;height:28px;gap:2px}
'''
anchor = '/* Browser-style panel tabs (2026-11-07)'
assert anchor in s
s = s.replace(anchor, CSS + '\n' + anchor, 1)

OLD_TT = '<span class="tt"><b>Orbyn</b> · Fix login redirect</span></div><div class="tbr"><span class="ghost"><svg class="ic sm"><use href="#i-diff"/></svg>Diff <span class="num">+4 <span class="r">−3</span></span></span></div>'
TITLE = ('<span class="ttl"><b>Fix login redirect</b><span class="hm"><svg class="ic sm"><use href="#i-branch"/></svg>fix/login</span>'
         '<span class="status"><i class="spin" aria-label="Working"></i>Working · 42s</span></span></div>')


def actions(details_on):
    d = ' on' if details_on else ''
    return ('<div class="tbr">'
            '<span class="dbtn" role="button" aria-label="Git"><svg class="ic sm" aria-hidden="true"><use href="#i-git"/></svg>Git</span>'
            '<span class="dbtn%s" role="button" aria-haspopup="dialog" aria-pressed="%s" aria-label="Details"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>Details</span>'
            '<span class="icb" role="button" aria-label="Terminal"><svg class="ic sm" aria-hidden="true"><use href="#i-term"/></svg></span>'
            '<span class="icb on" role="button" aria-label="Hide side panel"><svg class="ic sm" aria-hidden="true"><use href="#i-panel"/></svg></span>'
            '<span class="icb" role="button" aria-label="More actions"><svg class="ic sm" aria-hidden="true"><use href="#i-more"/></svg></span>'
            '</div>' % (d, 'true' if details_on else 'false'))


OLD_HEAD = ('<div class="tl" style="padding-top:30px"><div class="col" style="max-width:560px;gap:16px;margin:0 0 0 110px">'
            '<div class="hm" style="gap:10px"><span class="hm"><svg class="ic sm"><use href="#i-branch"/></svg>fix/login</span>'
            '<span class="status"><i class="spin" aria-label="Working"></i>Working · 42s</span></div>'
            '<div style="font-size:26px;font-weight:500;letter-spacing:-.02em;color:var(--t1);line-height:1.2">Fix login redirect</div>')
NEW_HEAD = '<div class="tl" style="padding-top:28px"><div class="col" style="max-width:560px;gap:16px;margin:0 0 0 110px">'

NOTE_SHELL = (' The title bar is the same single 44px bar as the other layouts: traffic lights, sidebar toggle, back and forward on the left, '
              'then the thread title with its branch and status, and Git, Details, Terminal, the side panel and More on the right, all on one centre line. '
              'The thread title is not repeated as a heading and there is no second header row. Git and Details look the same; a button is filled only while the panel it opens is open. '
              'What Reading changes is below the bar: a narrower centred text column and larger body type.')
NOTE_DET = (' The title bar is the same single 44px bar as Reading and the other layouts; Details is filled because its card is open.')

for sid, details_on, note in (('shell-reading', False, NOTE_SHELL), ('thread-details-reading', True, NOTE_DET)):
    a = s.index('<section id="%s"' % sid)
    b = s.index('</section>', a)
    t = s[a:b]
    assert OLD_TT in t and OLD_HEAD in t, sid
    t = t.replace(OLD_TT, TITLE + actions(details_on), 1).replace(OLD_HEAD, NEW_HEAD, 1)
    i = t.index('</p>')
    t = t[:i] + note + t[i:]
    s = s[:a] + t + s[b:]

open(P, 'w').write(s)
