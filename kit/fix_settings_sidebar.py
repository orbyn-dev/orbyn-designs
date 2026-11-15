"""Planner Settings opens in place: the sidebar becomes "< Settings" plus the sections, and Back restores the main navigation.

Replaces the old layout (main sidebar with Settings on, then a second Settings list inside the sheet).
The sidebar keeps its style: same width, search box, icon and label rows. Run from the repo root."""
import re
import sys

p = 'artifacts/planner-designs.html'
s = open(p, encoding='utf-8').read()
o = s

ICONS = {"Account": "user", "Planning": "clock", "Notifications": "bell", "Connected apps": "link",
         "Calendars": "cal", "Tags": "hash", "Privacy": "shield"}
BACK = ('<div class="nav back" role="button" aria-label="Back to the main navigation" '
        'style="color:var(--t1);font-weight:500;margin-bottom:6px"><svg class="ic"><use href="#i-left"/></svg>Settings</div>')
ASIDE_ON = re.compile(r'<aside class="side">(?:(?!</aside>).)*?<div class="nav on" style="margin-top:auto"><svg class="ic"><use href="#i-gear"/></svg>Settings</div></aside><main class="sheet">', re.S)


def close_div(t, i):
    """Index just past the </div> that closes the <div ...> starting at i."""
    depth, j = 0, i
    for m in re.compile(r'<div\b|</div>').finditer(t, i):
        depth += 1 if m.group(0) == '<div' else -1
        if depth == 0:
            return m.end()
    raise ValueError('unbalanced div at %d' % i)


def nav_item(m):
    cls, inner = m.group(1) or '', m.group(2)
    label = re.sub(r'<[^>]+>', '', inner).split('Planned')[0].strip()
    ic = ICONS.get(label)
    if not ic:
        return m.group(0)
    return f'<div class="nav{cls}"><svg class="ic"><use href="#i-{ic}"/></svg>{inner}</div>'


def rebuild(left):
    body = re.sub(r'^<div class="l">|</div>$', '', left)
    body = re.sub(r'<div class="nav( on)?">((?:(?!</div>).)*?(?:<span[^>]*>(?:<i[^>]*></i>)?[^<]*</span>)?)</div>', lambda m: nav_item(m), body)
    body = body.replace('<div class="search">', '<div class="search" style="margin-bottom:4px">', 1)
    return f'<aside class="side">{BACK}{body}</aside><main class="sheet">'


out, pos, n, skipped = [], 0, 0, []
for m in ASIDE_ON.finditer(s):
    after = m.end()
    if not s.startswith('<div class="split"><div class="l">', after):
        # A card over a Privacy page (sign-in approval, Advanced protection): same sidebar, Privacy on.
        sec = s.rfind('<section id="', 0, m.start())
        skipped.append(sec)
        left = '<div class="l"><div class="search"><svg class="ic sm"><use href="#i-search"/></svg>Find a setting</div>' + ''.join(
            f'<div class="nav{" on" if t == "Privacy" else ""}">{t}</div>' for t in ICONS) + '</div>'
        out.append(s[pos:m.start()])
        out.append(rebuild(left))
        pos = after
        n += 1
        continue
    split_end = close_div(s, after)
    l_start = after + len('<div class="split">')
    l_end = close_div(s, l_start)
    r_start = l_end
    r_end = close_div(s, r_start)
    assert s[r_end:split_end] == '</div>', s[r_end:split_end + 40]
    r_inner = s[r_start + len('<div class="r">'):r_end - len('</div>')]
    out.append(s[pos:m.start()])
    out.append(rebuild(s[l_start:l_end]))
    out.append(r_inner)
    pos = split_end
    n += 1
out.append(s[pos:])
s = ''.join(out)

s = s.replace('Settings stays a compact modal: categories on the left, grouped rows with dividers on the right.',
              'Settings opens in place: the sidebar becomes ‹ Settings with the categories in the same style, '
              'and Back (or Esc) returns to the main navigation and the view you came from. Grouped rows with dividers fill the sheet.')
for i in skipped:
    print('card over Privacy:', o[i:i + 40] if i >= 0 else '?')
print('frames changed:', n)
if s != o:
    open(p, 'w', encoding='utf-8').write(s)
else:
    print('no change')
    sys.exit(1)
