"""Engineer Designs: panel default width 380, the '+' menu, the Details button and popover, offline Side chat.

Post-build step; idempotent. Works on the published HTML.
1. Default panel width is 380 (snap points 380, 520, 720); x-panel-resized ticks and notes follow.
2. New frame x-panel-plus-menu: closed panel tabs reopen from '+'; Terminal is the header button, not a launcher row.
3. Thread header gets a Details button (icon + label) beside Terminal and Show side panel; pressed while the card shows.
   New frame thread-details-popover (panel closed: the card opens as a popover under the button).
4. x-panel-offline marks Side chat offline too (agent replies need the network).
"""
import re

CSS = (".dbtn{display:inline-flex;align-items:center;gap:6px;height:28px;padding:0 9px;border-radius:8px;"
       "color:var(--t2);font-size:12.5px;white-space:nowrap;flex:none}.dbtn.on{background:var(--sel);color:var(--t1)}"
       ".ph h3{white-space:nowrap;min-width:0;overflow:hidden;text-overflow:ellipsis;flex:0 1 auto}.ph .sub{white-space:nowrap;min-width:0;overflow:hidden;flex:0 1 auto}"
       ".ph .status{white-space:nowrap}.ph .acts{flex:none}")

SECTION_RE = r'<section id="%s".*?</section>'


def _ic(n):
    return '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>' % n


def _section(e, sid):
    m = re.search(SECTION_RE % re.escape(sid), e, re.S)
    return m


def _balanced_div(s, start):
    """Return the end index (exclusive) of the <div ...> that starts at s[start]."""
    depth, i = 0, start
    for m in re.finditer(r"<(/?)div\b", s[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return start + m.end() + s[start + m.end():].find(">") + 1
    raise ValueError("unbalanced div")


def _dbtn(on):
    return ('<span class="dbtn%s" role="button" aria-haspopup="dialog" aria-pressed="%s" aria-label="Details">%sDetails</span>'
            % (" on" if on else "", "true" if on else "false", _ic("info")))


def _replace_section(e, sid, fn):
    m = _section(e, sid)
    if not m:
        return e
    return e[:m.start()] + fn(m.group(0)) + e[m.end():]


def _insert_after(e, after_id, new_html):
    m = _section(e, after_id)
    return e[:m.end()] + new_html + e[m.end():]


def fix(e):
    # 0. css
    if ".dbtn{" not in e:
        k = e.rfind("</style>")
        e = e[:k] + CSS + e[k:]

    # 1. default width 380
    def resized(t):
        t = t.replace("faint ticks at the three snap points: 360, 520 (the default) and 720 px",
                      "faint ticks at the three snap points: 380 (the default), 520 and 720 px")
        t = t.replace("Double-click the edge to return to 520 px.", "Double-click the edge to return to 380 px.")
        t = t.replace("right:360px", "right:380px").replace(">360</span>", ">380</span>")
        # the thread column is about 410 px wide here: drop the branch and status chips from the header so the title and buttons fit
        t = re.sub(r'<span class="status">(?:(?!</span>).)*?(?:<i class="spin"[^>]*></i>)?Working · 42s</span>', "", t, 1, re.S)
        t = re.sub(r'<span class="sub"><span class="hm">(?:(?!</span>).)*</span></span>', "", t, 1, re.S)
        if 'class="dwrap"' not in t:
            card = ('<div class="dwrap"><div class="dcard collapsed" role="group" aria-label="Thread details">'
                    '<div class="dh" role="button" tabindex="0" aria-expanded="false">Details' + _ic("right") + '</div></div></div>')
            t = t.replace('<div class="ptabs btabs">', card + '<div class="ptabs btabs">', 1)
            t = t.replace("</p><div class=\"stage\">",
                          " The card sits at the top of the panel, above the tabs, as in every layout with the panel open; it is shown collapsed here.</p><div class=\"stage\">", 1)
        return t
    e = _replace_section(e, "x-panel-resized", resized)
    e = e.replace("Panel width as set (360, 520 or 720 px).", "Panel width as set (380, 520 or 720 px).")

    # 4. offline Side chat
    def offline(t):
        if 'data-offline-mark' in t:
            return t
        old = '<span class="ptab"><svg class="ic sm" aria-hidden="true"><use href="#i-side"/></svg><span class="ptl">Side chat</span>'
        badge = ('<span class="ptab" style="position:relative"><svg class="ic sm" aria-hidden="true"><use href="#i-side"/></svg>'
                 '<svg data-offline-mark class="ic" aria-label="Offline" style="position:absolute;right:1px;top:13px;width:11px;height:11px;border-radius:50%;background:var(--main);color:var(--t2)"><use href="#i-cloudoff"/></svg>'
                 '<span class="ptl">Side chat</span>')
        t = t.replace(old, badge, 1)
        t = t.replace("here the Browser tab is open and marked, and says pages that need the network load when the device is back. Diff, Files and Activity keep working and are not marked,",
                      "here the Browser tab is open, and Browser and Side chat are marked: pages and agent replies need the network. An inactive tab shows only its icon in a narrow panel, so Side chat carries a small cloud-off badge on its icon. Browser says pages that need the network load when the device is back. Diff, Files and Activity keep working and are not marked,")
        return t
    e = _replace_section(e, "x-panel-offline", offline)

    # thread-details note
    def td(t):
        if "Details button" in t:
            return t
        add = (" The Details button in the thread header, beside Terminal and Show side panel, controls it and is pressed while the card is shown."
               " Placement: Console and Reading dock the card at the top of the side panel, above the tabs, while the panel is open;"
               " with the panel closed, Details opens the card as a popover under the button (thread-details-popover);"
               " in the medium and small layouts the card sits at the top of the overlay panel; in Ledger it is the details rail.")
        return t.replace("</p>", add + "</p>", 1)
    e = _replace_section(e, "thread-details", td)

    # 2. plus menu frame
    if 'id="x-panel-plus-menu"' not in e:
        m = _section(e, "x-panel-resized")
        t = m.group(0)
        t = t.replace('id="x-panel-resized"', 'id="x-panel-plus-menu"', 1)
        t = re.sub(r"<h2>.*?</h2><p>.*?</p>",
                   "<h2>Panel: opening a closed tab</h2><p>The plus in the tab row lists only the surfaces that are closed, here Browser and Activity, and Reset tab order at the bottom. Choosing one opens its tab and focuses it. There is no separate launcher: Terminal is the header button, which toggles the bottom drawer, and is not a panel tab or a row here.</p>", t, 1, re.S)
        t = t.replace('<aside class="panel" style="width:520px;position:relative;box-shadow:inset 2px 0 0 var(--t3)">', '<aside class="panel">', 1)
        t = re.sub(r'<span class="pillx" style="position:absolute;left:12px;top:50%[^>]*>520 px</span>', "", t, 1)
        t = re.sub(r'<span style="position:absolute;top:44px;bottom:0;width:0;border-left:1px dashed[^>]*></span><span style="position:absolute;bottom:92px;[^>]*>\d+</span>', "", t)
        t = re.sub(r'<div class="dwrap">.*?</div></div></div>(?=<div class="ptabs)', "", t, 1, re.S)
        for lab in ("Browser", "Activity"):
            t = re.sub(r'<span class="ptab[^"]*"><svg class="ic sm" aria-hidden="true"><use href="#i-[a-z]+"/></svg><span class="ptl">%s</span>.*?</span></span>' % lab, "", t, 1, re.S)
        menu = ('<div class="menu" role="menu" aria-label="Open a tab" style="right:100px;top:80px;width:200px">'
                '<div class="mi" role="menuitem" tabindex="0">' + _ic("globe") + 'Browser</div>'
                '<div class="mi" role="menuitem" tabindex="0">' + _ic("activity") + 'Activity</div>'
                '<div class="msep"></div>'
                '<div class="mi" role="menuitem" tabindex="0">' + _ic("refresh") + 'Reset tab order</div></div>')
        t = t.replace("</main>", menu + "</main>", 1)
        e = _insert_after(e, "x-panel-tabs-more", t)
        e = e.replace('<a href="#x-panel-tabs-more">Panel: tabs overflow</a>',
                      '<a href="#x-panel-tabs-more">Panel: tabs overflow</a><a href="#x-panel-plus-menu">Panel: opening a closed tab</a>', 1)

    # 3. Details button in every thread header group
    parts = re.split(r'(?=<section id=")', e)
    for k in range(1, len(parts)):
        p = parts[k]
        if 'aria-label="Details"' in p or 'aria-label="Terminal"' not in p:
            continue
        sid = re.match(r'<section id="([^"]+)"', p).group(1)
        on = ('class="dcard' in p) or sid in ("thread-details-ledger", "thread-details-popover")
        p2, n = re.subn(r'(<div class="acts">(?:(?!</div>).)*?)(<span class="icb[^"]*" role="button" aria-label="Terminal")',
                        lambda m: m.group(1) + _dbtn(on) + m.group(2), p, 1, re.S)
        parts[k] = p2
    e = "".join(parts)

    # popover frame
    if 'id="thread-details-popover"' not in e:
        card_m = re.search(r'<div class="dcard" role="group" aria-label="Thread details">', _section(e, "thread-details").group(0))
        td_sec = _section(e, "thread-details").group(0)
        card = td_sec[card_m.start():_balanced_div(td_sec, card_m.start())]
        t = _section(e, "x-panel-collapsed").group(0)
        t = t.replace('id="x-panel-collapsed"', 'id="thread-details-popover"', 1)
        t = re.sub(r"<h2>.*?</h2><p>.*?</p>",
                   "<h2>Thread details card, as a popover</h2><p>With the side panel closed, Details opens the card as a popover under the button, which is pressed while it is open. Escape or a click outside closes it, and focus returns to the Details button. With the panel open the card is docked at the top of the panel instead.</p>", t, 1, re.S)
        t = re.sub(r'<span class="dbtn( on)?"', '<span class="dbtn on"', t, 1)
        t = t.replace('aria-pressed="false" aria-label="Details"', 'aria-pressed="true" aria-label="Details"', 1)
        pop = '<div class="prpop" role="dialog" aria-label="Thread details" style="right:96px;top:50px;padding:0;background:none;box-shadow:none;width:392px">' + card + '</div>'
        t = t.replace("</main>", pop + "</main>", 1)
        e = _insert_after(e, "thread-details-reading", t)
        e = e.replace('<a href="#thread-details-reading">Thread details card, Reading layout</a>',
                      '<a href="#thread-details-reading">Thread details card, Reading layout</a><a href="#thread-details-popover">Thread details card, as a popover</a>', 1)
    return e
