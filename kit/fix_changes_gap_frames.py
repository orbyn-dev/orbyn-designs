"""Engineer Designs: gap frames for the Changes panel and line comments (2026-11-12).
Idempotent: does nothing once changes-file-menu exists. Run from the repo root. Edits artifacts/engineer-designs.html only.

New frames (ids fixed): changes-file-menu, changes-more-files, changes-turn-picker, changes-commit-picker, comment-pending.
Text corrections (ids unchanged): changes-default, changes-huge, changes-view-menu, changes-markdown-rendered, changes-find,
changes-split, changes-empty, changes-staged, changes-conflict; block-menu loses the key labels on Copy output and Run again
(the app binds none).
"""
import re
import sys

P = 'artifacts/engineer-designs.html'
s = open(P, encoding='utf-8').read()
if 'id="changes-file-menu"' in s:
    sys.exit(0)


def svg(i, cls='ic sm'):
    return '<svg class="%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (cls, i)


def sec(sid):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    assert m, sid
    return m


def edit(sid, pairs):
    """Replace exact strings inside one section; every old string must be present exactly once."""
    global s
    m = sec(sid)
    h = m.group(0)
    for old, new in pairs:
        assert h.count(old) == 1, (sid, old[:80], h.count(old))
        h = h.replace(old, new)
    s = s[:m.start()] + h + s[m.end():]


def set_p(sid, fn):
    """Rewrite the description paragraph of a section with fn(old_text) -> new_text."""
    global s
    m = sec(sid)
    h = m.group(0)
    pm = re.search(r'<h2>.*?</h2><p>(.*?)</p>', h, re.S)
    assert pm, sid
    h = h[:pm.start(1)] + fn(pm.group(1)) + h[pm.end(1):]
    s = s[:m.start()] + h + s[m.end():]


def add_after(anchor, sid, html, h2):
    global s
    m = sec(anchor)
    s = s[:m.end()] + html + s[m.end():]
    a = re.search(r'<a href="#%s">.*?</a>' % re.escape(anchor), s)
    assert a, anchor
    s = s[:a.end()] + '<a href="#%s">%s</a>' % (sid, h2) + s[a.end():]


def div_span(h, marker):
    """(start, end) of the first div that begins with marker, found by balanced div counting."""
    a = h.index(marker)
    depth = 0
    for m in re.finditer(r'<div\b|</div>', h[a:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return a, a + m.end()
    raise AssertionError('unbalanced')


def drop_div(h, marker):
    a, b = div_span(h, marker)
    return h[:a] + h[b:]


def clone(src, new_sid, h2, p):
    h = sec(src).group(0)
    h = h.replace('<section id="%s">' % src, '<section id="%s">' % new_sid, 1)
    return re.sub(r'<h2>.*?</h2><p>.*?</p>', lambda m: '<h2>%s</h2><p>%s</p>' % (h2, p), h, count=1, flags=re.S)


def rep(h, old, new, n=1):
    assert h.count(old) == n, (old[:80], h.count(old))
    return h.replace(old, new)


MORE = ('<span class="icb%s" role="button" aria-haspopup="menu" aria-label="File actions" title="File actions">' + svg('more') + '</span>')
OPEN_BTN = '<span class="icb" role="button" aria-label="Open in editor" title="Open in editor">'


def row(letter, name, cnt, on=False):
    return '<div class="fli%s"><span class="xm %s">%s</span><span class="nm">%s</span><span class="num">%s</span></div>' % (
        ' on' if on else '', letter.lower(), letter, name, cnt)


def menu(label, style, items):
    return '<div class="menu" role="menu" aria-label="%s" style="%s">%s</div>' % (label, style, items)


def mi(icon, text, k='', on=False, role='menuitem'):
    ic = svg(icon) if icon else '<span style="width:14px"></span>'
    return '<div class="mi%s" role="%s" tabindex="0">%s%s<span class="k">%s</span></div>' % (' on' if on else '', role, ic, text, k)


# ------------------------------------------------------------------ base: compare-menu without its menu (Branch scope)
BASE_P = '<p>x</p>'


def base(new_sid, h2, p):
    h = clone('changes-compare-menu', new_sid, h2, p)
    return drop_div(h, '<div class="menu"')


# 1. changes-file-menu --------------------------------------------------------------------------------------------
f = base('changes-file-menu', 'Changes: file menu',
         'The ⋯ on a file’s header opens that file’s actions: Open in editor and Copy path (the path as shown, relative to the project). '
         'Neither has a keyboard shortcut. Open in editor is also the icon beside the ⋯ for one click. The ⋯ stays pressed while the menu is open; Esc or a click outside closes it.')
f = rep(f, OPEN_BTN + svg('edit') + '</span></div><div class="d2">',
        OPEN_BTN + svg('edit') + '</span>' + (MORE % ' on') + '</div><div class="d2">')
f = rep(f, '</aside></main>', '</aside>' + menu('File actions', 'right:14px;top:300px;width:190px',
                                              mi('edit', 'Open in editor') + mi('copy', 'Copy path')) + '</main>')
FILE_MENU = f

# 2. changes-more-files -------------------------------------------------------------------------------------------
f = base('changes-more-files', 'Changes: more files',
         'The file list shows its first 50 rows. Here it is scrolled to its end (rows 45 to 50), where one neutral row says “12 more files not shown.” and Show 12 more files adds them to the list. '
         'There is no loading bar: the row is replaced by the files. A file that is picked and the matches of a find always open, even past the first 50. The total beside the scope counts all 62 files.')
rows = [('M', 'web/src/features/thread/ThreadAutomations.tsx', '+5 −2', False), ('M', 'web/src/features/thread/ThreadList.tsx', '+3 −3', False),
        ('M', 'web/src/login/LoginForm.test.tsx', '+11 −4', False), ('M', 'web/src/login/LoginForm.tsx', '+9 −5', False),
        ('A', 'web/src/login/useNext.ts', '+14 −0', False), ('M', 'web/src/styles/tokens.css', '+2 −2', False)]
fl = ('<div class="fl2">' + ''.join(row(*r) for r in rows)
      + '<div class="x2banner" style="margin:6px 0 2px"><span>12 more files not shown.</span><span class="sp"></span>'
        '<span class="ghost" style="height:24px;padding:0 9px">Show 12 more files</span></div></div>')
a, b = div_span(f, '<div class="fl2">')
f = f[:a] + fl + f[b:]
f = rep(f, '<span class="num x2n">+4 <span class="r">−3</span></span>', '<span class="num x2n">+212 <span class="r">−97</span></span>')
f = rep(f, OPEN_BTN + svg('edit') + '</span></div><div class="d2">', OPEN_BTN + svg('edit') + '</span>' + (MORE % '') + '</div><div class="d2">')
MORE_FILES = f

# 3. changes-turn-picker ------------------------------------------------------------------------------------------
f = base('changes-turn-picker', 'Changes: pick a turn',
         'Choosing Turn in the scope menu opens this list: each turn of the thread with its number, the time it ended, +/− and how many files it changed; the current one is checked. '
         'Choosing one changes the scope in place and the header shows that turn’s totals (+2 −2 here). The pair row compares the thread after turn 1 with the thread after turn 2.')
f = rep(f, 'aria-label="Scope: Branch">Branch', 'aria-label="Scope: Turn">Turn')
f = rep(f, '<span class="num x2n">+4 <span class="r">−3</span></span>', '<span class="num x2n">+2 <span class="r">−2</span></span>')
f = rep(f, 'aria-label="Compare main to origin/main"><span class="mono">main</span>', 'aria-label="Compare turn 1 to turn 2"><span class="mono">turn 1</span>')
f = rep(f, '<span class="mono">origin/main</span>', '<span class="mono">turn 2</span>')
a, b = div_span(f, '<div class="fl2">')
f = f[:a] + ('<div class="fl2"><div class="flf">' + svg('search') + '<span class="t3">Filter files</span></div>'
             + row('M', 'auth/redirect.test.ts', '+2 −2', True) + '</div>') + f[b:]
TEST_DIFF = ('<div class="d2"><div class="hh2">@@ tests</div>'
             '<div class="l del"><i>8</i><b>−</b><code>  expect(after({})).toBe(&quot;/home&quot;)</code></div>'
             '<div class="l add"><i>8</i><b>+</b><code>  expect(after({})).toBe(&quot;/&quot;)</code></div>'
             '<div class="l del"><i>12</i><b>−</b><code>  expect(after(next)).toBe(&quot;/home&quot;)</code></div>'
             '<div class="l add"><i>12</i><b>+</b><code>  expect(after(next)).toBe(&quot;/billing&quot;)</code></div></div>')
a, b = div_span(f, '<div class="fh2">')
c, d = div_span(f, '<div class="d2">')
fh = f[a:b].replace('auth/redirect.ts', 'auth/redirect.test.ts').replace('+2 <span class="r">−1</span>', '+2 <span class="r">−2</span>')
f = f[:a] + fh + TEST_DIFF + f[d:]
check = svg('check')
turns = (mi('check', 'Turn 2', '14:31 · +2 −2 · 1 file', True, 'menuitemradio') + mi('', 'Turn 1', '14:12 · +2 −1 · 1 file', False, 'menuitemradio'))
f = rep(f, '</aside></main>', '</aside>' + menu('Turn', 'right:20px;top:112px;width:330px', '<div class="mh2">Turns in this thread</div>' + turns) + '</main>')
TURN_PICKER = f.replace(OPEN_BTN + svg('edit') + '</span></div>', OPEN_BTN + svg('edit') + '</span>' + (MORE % '') + '</div>')

# 4. changes-commit-picker ----------------------------------------------------------------------------------------
f = base('changes-commit-picker', 'Changes: pick a commit',
         'With the Commit scope the picker lists the commits on the branch, newest first: short hash, subject, author and time; the current one is checked. '
         'Choosing one changes the scope in place. The pair row shows the commit against its parent (a3f9c21^ → a3f9c21).')
f = rep(f, 'aria-label="Scope: Branch">Branch', 'aria-label="Scope: Commit">Commit')
f = rep(f, 'aria-label="Compare main to origin/main"><span class="mono">main</span>', 'aria-label="Compare a3f9c21^ to a3f9c21"><span class="mono">a3f9c21^</span>')
f = rep(f, '<span class="mono">origin/main</span>', '<span class="mono">a3f9c21</span>')


def commit(h, subj, who, fill, when, on=False):
    return ('<div class="mi%s" role="menuitemradio" tabindex="0">%s<span class="mono">%s</span><span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis">%s</span>'
            '<span class="pl" style="background:var(%s)" title="%s">%s</span><span class="k" style="min-width:56px;text-align:right">%s</span></div>'
            % (' on' if on else '', svg('check') if on else '<span style="width:14px"></span>', h, subj, fill, who, who, when))


commits = (commit('a3f9c21', 'Use next for the redirect', 'JS', '--c1', '14:20', True)
           + commit('7be0d44', 'Add tests for inside()', 'JS', '--c1', '13:58')
           + commit('51c88af', 'Fix login form focus', 'MK', '--c2', 'yesterday')
           + commit('e90b3a7', 'Update dependencies', 'RL', '--c4', 'Mon'))
f = rep(f, '</aside></main>', '</aside>' + menu('Commit', 'right:20px;top:112px;width:380px', '<div class="mh2">Commits on fix/login</div>' + commits) + '</main>')
f = rep(f, OPEN_BTN + svg('edit') + '</span></div><div class="d2">', OPEN_BTN + svg('edit') + '</span>' + (MORE % '') + '</div><div class="d2">')
COMMIT_PICKER = f

# 5. comment-pending ----------------------------------------------------------------------------------------------
f = clone('comment-thread', 'comment-pending', 'Comments: waiting to be sent',
          'A comment is not sent when it is written: it waits for the next message and says so under the comment, “Sent with your next message”. '
          'Once the message goes out the line reads “Sent to the agent” (see the thread frame). Until then it is a plain comment on its line, with no reply.')
a, b = div_span(f, '<div class="cmt2">')
f = f[:a] + ('<div class="cmt2"><span><b>You</b> · Also allow relative paths like <span class="code">./settings</span>.</span>'
             '<span class="t3">Sent with your next message</span></div>') + f[b:]
COMMENT_PENDING = f

add_after('changes-default', 'changes-file-menu', FILE_MENU, 'Changes: file menu')
add_after('changes-file-menu', 'changes-more-files', MORE_FILES, 'Changes: more files')
add_after('changes-scope-menu', 'changes-turn-picker', TURN_PICKER, 'Changes: pick a turn')
add_after('changes-turn-picker', 'changes-commit-picker', COMMIT_PICKER, 'Changes: pick a commit')
add_after('comment-thread', 'comment-pending', COMMENT_PENDING, 'Comments: waiting to be sent')

# ------------------------------------------------------------------ text corrections on existing frames
set_p('changes-default', lambda t: t + ' Each file’s header has a ⋯ menu with Open in editor and Copy path. The file list shows its first 50 rows and then “Show N more files”; a file that is picked and the matches of a find always open, even past the first 50.')
set_p('changes-huge', lambda t: rep(t, 'Large generated files (lock files, build output) start collapsed with the same row.',
      'Lock files and other generated files (package-lock.json, pnpm-lock.yaml, yarn.lock, Cargo.lock, *.min.*) start collapsed by name when they are over 200 lines, with the same row.'))
set_p('changes-view-menu', lambda t: t + ' Collapse all files closes every file and leaves nothing open until a file is picked from the list.')
set_p('changes-markdown-rendered', lambda t: t + ' Rendered is offered in the Working tree and Thread scopes only: Branch reads only the working copy, so Rendered there could show the wrong content.')
set_p('changes-find', lambda t: t + ' A search with no hits says “No matches” in the find bar and the arrows are inactive.')
set_p('changes-split', lambda t: rep(t, 'the Split item is disabled with its reason.', 'the Split item is disabled and says “Needs about 640 px”.'))
set_p('changes-empty', lambda t: ('A scope with no changes says “No changes in {scope}.” in one line, for any scope, and offers the nearest useful scope as a link: here “Show Branch changes”. It is not an error.'))
edit('changes-empty', [('<span class="ghost">Show Branch changes</span>', '<span class="link" role="link" tabindex="0">Show Branch changes</span>')])
# Rendered is offered in Working tree and Thread only: these two frames show the toggle, so they sit in the Thread scope
for sid in ('changes-markdown-rendered', 'changes-wide'):
    edit(sid, [('aria-label="Scope: Branch">Branch', 'aria-label="Scope: Thread">Thread')])
set_p('changes-staged', lambda t: t + ' Shown when the service reports index state; until then Orbyn shows one list.')
set_p('changes-conflict', lambda t: t + ' Shown when the service reports conflict status.')
edit('block-menu', [('Copy output<span class="k">⌘C</span>', 'Copy output<span class="k"></span>'),
                    ('Run again<span class="k">⌘R</span>', 'Run again<span class="k"></span>')])

open(P, 'w', encoding='utf-8').write(s)
