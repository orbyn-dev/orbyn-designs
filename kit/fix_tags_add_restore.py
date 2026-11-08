"""Planner Designs: Settings > Tags gets an Add tag row and a Deleted tags section.
p-set-tags, p-set-tags-empty updated; new p-set-tags-add-error, p-set-tags-deleted-empty, p-set-tags-restored.
Idempotent. Run from the repo root."""
import re, sys
P = 'artifacts/planner-designs.html'
s = open(P).read()
if 'id="p-set-tags-add-error"' in s:
    sys.exit(0)

def span(sid):
    a = s.index('<section id="%s"' % sid)
    return a, s.index('</section>', a) + len('</section>')

a, b = span('p-set-tags')
tpl = s[a:b]

def frame(sid, title, desc, r_inner, toast=''):
    t = tpl.replace('<section id="p-set-tags">', '<section id="%s">' % sid, 1)
    t = re.sub(r'<h2>[^<]*</h2><p>[^<]*</p>', '<h2>%s</h2><p>%s</p>' % (title, desc), t, count=1)
    i = t.index('<div class="r">')
    j = t.index('</main>')
    return t[:i] + '<div class="r">' + r_inner + '</div></div>' + toast + t[j:]

def row(col, name, n, last=False):
    bd = '' if last else 'border-bottom:1px solid var(--line)'
    return ('<div class="kv" style="height:44px;%s"><span style="display:flex;align-items:center;gap:8px;color:var(--t1)">'
            '<span class="sw" style="background:var(--%s)"></span>%s</span>'
            '<b style="font-weight:400;display:flex;gap:12px"><span class="t3">%s</span><span class="t2">Rename</span><span class="t2">Delete</span></b></div>') % (bd, col, name, n)

def drow(col, name, when, last=False):
    bd = '' if last else 'border-bottom:1px solid var(--line)'
    return ('<div class="kv" style="height:44px;%s"><span style="display:flex;align-items:center;gap:8px;color:var(--t2)">'
            '<span class="sw" style="background:var(--%s);opacity:.5"></span>%s</span>'
            '<b style="font-weight:400;display:flex;gap:12px"><span class="t3">Deleted %s</span><span class="t2">Restore</span></b></div>') % (bd, col, name, when)

def swatches(sel=0):
    out = ''
    for k in range(4):
        ring = ';box-shadow:0 0 0 2px var(--main),0 0 0 3.5px var(--t2)' if k == sel else ''
        out += '<span class="sw" style="width:14px;height:14px;border-radius:5px;background:var(--c%d)%s"></span>' % (k + 1, ring)
    return '<span style="display:flex;gap:8px;align-items:center" aria-label="Tag colour">%s</span>' % out

def add_row(name='', err=''):
    val = '<span style="color:var(--t1)">%s</span>' % name if name else '<span style="color:var(--t3)">New tag</span>'
    dis = '' if name and not err else ' dis'
    bc = 'var(--red)' if err else 'var(--line2)'
    inp = ('<div style="display:flex;align-items:center;height:36px;flex:1;min-width:0;padding:0 12px;border-radius:10px;'
           'border:1px solid %s;background:var(--main);font-size:13px">%s</div>') % (bc, val)
    fld = ('<div class="fld error" style="flex:1">%s<span class="err" style="font-size:12.5px">%s</span></div>' % (inp, err)) if err else inp
    return ('<div class="card" style="flex-direction:row;align-items:%s;gap:12px;padding:12px 14px">%s%s<span class="btn%s">Add</span></div>'
            % ('flex-start' if err else 'center', fld, swatches(), dis))

HEAD = '<div class="ph"><h3 style="font-size:18px">Tags</h3></div>'
LIST = ('<div class="card" style="gap:0;padding:0 14px">' + row('c1', 'Work', '14 tasks') + row('c3', 'Home', '5 tasks')
        + row('c2', 'Personal', '3 tasks') + row('c2', 'Family', '2 tasks', True) + '</div>')
NOTE = '<span class="t3" style="font-size:12.5px">Deleting a tag takes it off its tasks. The tasks stay.</span>'
DEL = ('<div class="bh"><b>Deleted tags</b><span></span></div><div class="card" style="gap:0;padding:0 14px">'
       + drow('c4', 'Errands', '3 Nov') + drow('c1', 'Garden', '29 Oct', True) + '</div>')

def page(add, body, deleted, extra=''):
    return HEAD + '<div class="pad">' + add + body + NOTE + deleted + extra + '</div>'

# 1 main frame
a, b = span('p-set-tags')
new_main = frame('p-set-tags', 'Settings · Tags',
    'The place to add, rename, recolour, delete and restore tags. The Add tag row sits on top: type a name, pick one of the four content colours, press Add (disabled until a name is typed). Each tag row has its colour (click the swatch to choose another), name, how many tasks use it, Rename and Delete. Rename edits the name in place. Delete takes the tag off its tasks and keeps the tasks; it asks nothing more because nothing is lost. Deleted tags are listed below with the date; Restore brings one back to the list. The Deleted tags section is hidden when there are none.',
    page(add_row(), LIST, DEL))
s = s[:a] + new_main + s[b:]

# 2 empty
a, b = span('p-set-tags-empty')
empty_card = ('<div class="card" style="gap:6px;padding:18px 14px;align-items:flex-start"><b style="font-weight:500">No tags yet.</b>'
              '<span class="t3" style="font-size:12.5px">Add one above, or from a task. It appears here, where you can rename it, change its colour or delete it.</span></div>')
new_empty = frame('p-set-tags-empty', 'Settings · Tags · Empty',
    'Before any tag exists the page says so. The Add tag row stays on top; the Deleted tags section is hidden.',
    HEAD + '<div class="pad">' + add_row() + empty_card + '</div>')
s = s[:a] + new_empty + s[b:]

# 3 new frames
F_ERR = frame('p-set-tags-add-error', 'Settings · Tags · Add, name taken',
    'Typing a name that already exists shows “You already have a tag called Work.” in red under the field. The field keeps what was typed; Add stays disabled until the name changes. Names are compared without regard to capitals.',
    page(add_row('Work', 'You already have a tag called Work.'), LIST, DEL))
F_NODEL = frame('p-set-tags-deleted-empty', 'Settings · Tags · No deleted tags',
    'With nothing deleted the Deleted tags section is not drawn at all, not even its heading.',
    page(add_row(), LIST, ''))
RESTORED_LIST = ('<div class="card" style="gap:0;padding:0 14px">' + row('c1', 'Work', '14 tasks') + row('c3', 'Home', '5 tasks')
                 + row('c2', 'Personal', '3 tasks') + row('c2', 'Family', '2 tasks') + row('c4', 'Errands', '3 tasks', True) + '</div>')
DEL1 = '<div class="bh"><b>Deleted tags</b><span></span></div><div class="card" style="gap:0;padding:0 14px">' + drow('c1', 'Garden', '29 Oct', True) + '</div>'
TOAST = '<div class="toast"><svg class="ic sm"><use href="#i-check"/></svg><span>Tag restored</span></div>'
F_RES = frame('p-set-tags-restored', 'Settings · Tags · Restored',
    'After Restore the tag moves from Deleted tags back into the list and a toast says “Tag restored”. The toast fades on its own after 4 seconds.',
    page(add_row(), RESTORED_LIST, DEL1), TOAST)
a, b = span('p-set-tags-empty')
s = s[:b] + F_ERR + F_NODEL + F_RES + s[b:]

# nav
m = re.search(r'<a href="#p-set-tags-empty">[^<]*</a>', s)
s = s[:m.end()] + ''.join('<a href="#%s">%s</a>' % x for x in [
    ('p-set-tags-add-error', 'Settings · Tags · Add, name taken'),
    ('p-set-tags-deleted-empty', 'Settings · Tags · No deleted tags'),
    ('p-set-tags-restored', 'Settings · Tags · Restored')]) + s[m.end():]
s = s.replace('203 screens', '206 screens', 1)
open(P, 'w').write(s)
print('done')
