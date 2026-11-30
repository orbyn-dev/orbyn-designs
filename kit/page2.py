"""Page 2 of the Engineer designs.

A small helper, no CLI. PAGE1 is the frozen first review page; PAGE2 is the second
page for frames added after PAGE1 reached the artifact size cap.

ensure_page2() builds PAGE2 from PAGE1's head, icon sprites and header on first use,
and gives it the skeleton the publishing platform adds around page 1. Page 1 itself
stays without the skeleton: the platform wraps it.

upgrade_page2_skeleton() upgrades a page 2 built before the skeleton was carried in
the file. add_group() and insert_section() change an HTML string and return it, so a
pass can write the file once at the end. add_group(title), with no html argument,
reads and writes PAGE2 directly.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE1 = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
PAGE2 = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs-2.html')

# Exactly the skeleton the publishing platform puts around page 1. An extra page
# file is not wrapped by the tool, so page 2 carries these bytes itself.
SKELETON_HEAD = (
    '<!doctype html><html><head><meta charset=utf8>'
    '<meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover">'
    '<style>:root{color-scheme:light;box-sizing:border-box;'
    'padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
    'html{scroll-padding-top:env(safe-area-inset-top,0px)}'
    'body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;'
    'background:#fff;color:#000}img{max-width:100%}'
    '[hidden]:not([hidden=until-found i]){display:none!important}</style></head><body>\n'
)
SKELETON_TAIL = '\n\n</body></html>'

TITLE2 = 'Orbyn Engineer Designs 2'
INTRO2 = ('More screens for Orbyn Engineer Designs. Same tokens, sidebar, settings pane, rows and dialogs as page 1; '
          'frame ids are unique across both pages. Light, Dark and Dim.')
PAGE1_LINK = '<a href="engineer-designs.html">Page 1: Engineer Designs</a>'
NOTE2 = ('Sample data, not a real workspace. Each screen is drawn at 1160 by 700 in the Orbyn house-style tokens; '
         'Light, Dark and Dim. On a narrow screen, scroll each window sideways.')

NAV_OPEN = '<nav class="toc"'
NAV_CLOSE = '</nav>'
NOTE_OPEN = '<p class="note">'
GROUP_OPEN = '<p class="group-h">'
SECTION_RE = r'<section id="([^"]+)">.*?</section>'


def _read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def _write(path, html):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)


def _sub1(s, old, new, what):
    assert s.count(old) == 1, (what, s.count(old))
    return s.replace(old, new)


def read_sections(html):
    """Section id -> its whole <section> HTML, in document order (a dict keeps it)."""
    return {m.group(1): m.group(0) for m in re.finditer(SECTION_RE, html, re.S)}


def section_ids(html):
    return [m.group(1) for m in re.finditer(SECTION_RE, html, re.S)]


def _assert_skeleton(html):
    """The page-2 file carries the platform skeleton, whole, once, at its ends."""
    assert html.startswith(SKELETON_HEAD), 'page 2 does not start with the skeleton'
    assert html.endswith(SKELETON_TAIL), 'page 2 does not end with the skeleton tail'
    assert not html.endswith('\n'), 'page 2 has a trailing newline after </html>'
    assert html.count('<!doctype html>') == 1, html.count('<!doctype html>')
    assert html.count('</body></html>') == 1, html.count('</body></html>')


def upgrade_page2_skeleton():
    """Wrap PAGE2 in the platform skeleton if it does not have one.

    Idempotent: a file that already starts with a doctype is left alone. Returns
    the page-2 text that is now on disk.
    """
    if not os.path.exists(PAGE2):
        return ensure_page2()
    html = _read(PAGE2)
    if html.startswith('<!doctype html>'):
        return html
    out = SKELETON_HEAD + html + SKELETON_TAIL
    _assert_skeleton(out)
    _write(PAGE2, out)
    return out


def ensure_page2():
    """Return PAGE2's text with the platform skeleton, building it on first use."""
    if os.path.exists(PAGE2):
        html = _read(PAGE2)
        if not html.startswith('<!doctype html>'):
            html = upgrade_page2_skeleton()
        _assert_skeleton(html)
        return html

    page1 = _read(PAGE1)
    nav_start = page1.index(NAV_OPEN)
    nav_end = page1.index(NAV_CLOSE, nav_start) + len(NAV_CLOSE)
    first_group = page1.index(GROUP_OPEN)
    last_section_end = page1.rindex('</section>') + len('</section>')

    # Everything before the table of contents: title, styles, both icon sprites,
    # the header and the intro. The original nav is replaced whole.
    prefix = page1[:nav_start]
    between = page1[nav_end:first_group]
    footer = page1[last_section_end:]

    prefix = _sub1(prefix, '<title>Orbyn Engineer Designs</title>',
                   '<title>%s</title>' % TITLE2, 'title')
    prefix = _sub1(prefix, '<h1>Orbyn Engineer Designs</h1>',
                   '<h1>%s</h1>' % TITLE2, 'h1')
    assert prefix.count('<p class="lede">') == 1
    lede = re.search(r'<p class="lede">.*?</p>', prefix, re.S)
    assert lede, 'lede'
    prefix = prefix[:lede.start()] + '<p class="lede">%s</p>' % INTRO2 + prefix[lede.end():]

    nav = '<nav class="toc" aria-label="Screens">%s</nav>' % PAGE1_LINK

    assert footer.count(NOTE_OPEN) == 1
    note = re.search(r'<p class="note">.*?</p>', footer, re.S)
    assert note, 'note'
    footer = footer[:note.start()] + '<p class="note">%s</p>' % NOTE2 + footer[note.end():]

    html = prefix + nav + between + footer
    assert html.count('<title>%s</title>' % TITLE2) == 1
    assert html.count('<h1>%s</h1>' % TITLE2) == 1
    assert html.count(nav) == 1
    assert read_sections(html) == {}
    assert html.count('<script') == page1.count('<script')
    html = SKELETON_HEAD + html + SKELETON_TAIL
    _assert_skeleton(html)
    _write(PAGE2, html)
    return html


def write_page2(html):
    _assert_skeleton(html)
    _write(PAGE2, html)


def add_group(title, html=None):
    """Append a group heading before the page-2 footer note.

    With no html argument, read and write PAGE2 directly; otherwise return the new
    string. A no-op when the last group heading already has this title.
    """
    write = html is None
    if html is None:
        html = upgrade_page2_skeleton()
    _assert_skeleton(html)
    groups = re.findall(r'<p class="group-h">(.*?)</p>', html)
    if groups and groups[-1] == title:
        return html
    at = html.index(NOTE_OPEN)
    new = html[:at] + '<p class="group-h">%s</p>\n  ' % title + html[at:]
    assert new.count('<p class="group-h">%s</p>' % title) == 1
    _assert_skeleton(new)
    if write:
        write_page2(new)
    return new


def insert_section(html, section, after_id=None, toc_title=None):
    """Insert one section, and its TOC link, into page 2.

    If after_id is a section on page 2, the section and link go right after it.
    Otherwise (a page-1 sibling, or None) they go at the end of the last group.
    Idempotent by section id: an identical section with its one TOC link is a no-op.
    """
    _assert_skeleton(html)
    m = re.match(r'<section id="([^"]+)">', section)
    assert m, 'section id'
    sid = m.group(1)
    assert section.count(' id="') == 1, sid
    if toc_title is None:
        h = re.search(r'<h2>(.*?)<span class="sbb-label">', section, re.S)
        assert h, sid
        toc_title = h.group(1)

    sections = read_sections(html)
    link = '<a href="#%s">%s</a>' % (sid, toc_title)

    if sid in sections:
        assert sections[sid] == section, sid
        assert html.count(link) == 1, sid
        return html

    if after_id is not None and after_id in sections:
        span = re.search(r'<section id="%s">.*?</section>' % re.escape(after_id), html, re.S)
        assert span, after_id
        at = span.end()
    else:
        # A page-1 sibling, or no sibling: end of the last group, before the note.
        assert after_id is None or after_id not in sections
        at = html.index(NOTE_OPEN)
        assert re.search(r'<p class="group-h">', html[:at]), 'no group before the footer note'

    new = html[:at] + section + html[at:]

    # TOC: after the sibling's link when it is on page 2, otherwise at the end.
    ns = new.index(NAV_OPEN)
    ne = new.index(NAV_CLOSE, ns)
    nav = new[ns:ne]
    assert nav.count(link) == 0, sid
    if after_id is not None and after_id in sections:
        sibling = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(after_id), nav)
        assert sibling, after_id
        nav = nav[:sibling.end()] + link + nav[sibling.end():]
    else:
        nav = nav + link
    new = new[:ns] + nav + new[ne:]

    after_sections = read_sections(new)
    assert len(after_sections) == len(sections) + 1, sid
    assert after_sections[sid] == section, sid
    assert new.count('<a href="#%s">' % sid) == 1, sid
    ids = list(after_sections)
    if after_id is not None and after_id in sections:
        assert ids[ids.index(after_id) + 1] == sid, (after_id, sid)
    else:
        assert ids[-1] == sid, sid
    _assert_skeleton(new)
    return new
