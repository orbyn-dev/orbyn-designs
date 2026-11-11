"""Fixes to the non-regenerated frames of the Account and sync QA slice. apply(s) -> s. Filled in as the by-eye pass finds defects."""
import re
from parity_d_lib import balanced


def css(s, old, new, count=1):
    n = s.count(old)
    assert n == count, (n, old[:80])
    return s.replace(old, new)


def in_section(s, sid, fn):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), s, re.S)
    assert m, sid
    return s[:m.start()] + fn(m.group(0)) + s[m.end():]


def apply(s):
    # A failed command block drew its red edge as an inset left shadow on a rounded box, which renders as a crescent. A uniform tinted border has no crescent.
    s = css(s, '.pd-blk.pd-fail{box-shadow:inset 2px 0 var(--red)}', '.pd-blk.pd-fail{border-color:color-mix(in srgb,var(--red) 45%,var(--line))}')
    # The code field's placeholder used the class "ph", which is the page header class and pushed the text down; it now has its own class.
    s = css(s, '</style>', '.ac-code .acph{color:var(--t3)}</style>', count=1)
    # The Secrets page is taller than its window: the Add pattern button was cut off at the bottom edge.
    for sid in ('redact-settings', 'redact-off-project', 'redact-pattern-add', 'redact-pattern-error', 'redact-pattern-broad', 'redact-builtin-off'):
        s = in_section(s, sid, lambda sec: sec.replace('style="height:1000px"', 'style="height:1090px"', 1))
    # The sync error status in the sidebar footer was red text (4.0:1 on the grey sidebar in Light); the text is ink and only the icon is red.
    s = css(s, '.ac-me .ac-st.bad{color:var(--red)}', '.ac-me .ac-st.bad{color:var(--t1)}.ac-me .ac-st.bad .ic{color:var(--red)}')
    # Decision of record: under the Autopilot field the Start a crew dialog says that hard limits apply in every mode and where approvals go.
    s = css(s, 'Without a profile the mode is Full, the default.', 'Without a profile the mode is Full, the default. Hard limits apply in every mode. Requests that still need approval come to you.', count=2)
    # The narrow-window sync icon sat next to the forward arrow, on top of the title; it is the last item at the right end of the title bar (a child of the window, not of the bar).
    s = css(s, '</style>', '.app.uni>.ac-tbc{position:absolute;right:12px;top:0;height:44px;margin-left:0;display:flex;align-items:center;gap:4px;z-index:7}</style>', count=1)
    # A heading with a Planned pill: the pill sat low against the text; the heading is a row with its items centred.
    s = css(s, '</style>', '.ac-card h4{display:flex;align-items:center;gap:8px;flex-wrap:wrap}</style>', count=1)
    return s


POP_START = '<div class="ac-pop" role="dialog" aria-label="Sync" style="left:10px;bottom:48px'
TAIL = '</main></div></div></div></section>'


def relocate_pop(html):
    """The sync popover opens from the footer in the left bar, but it was placed inside the main area (so it started 226 px too far right) or, in Settings frames, outside the window.
    Make it the last child of the window element, where left:10px;bottom:48px is measured from the left bar and the footer."""
    i = html.find(POP_START)
    if i < 0:
        return html
    el = balanced(html, i)
    html = html[:i] + html[i + len(el):]
    j = html.index('<div class="app')
    app = balanced(html, j)
    end = j + len(app)
    assert html[end - 6:end] == '</div>', html[end - 20:end]
    return html[:end - 6] + el + html[end - 6:]
