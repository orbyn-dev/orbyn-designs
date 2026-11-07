"""Engineer Designs: make the side panel's Maximise control and the thread header group consistent in every frame.
1. Every panel tab row ends with Maximise panel (Restore in the maximised frame), then Close side panel.
2. Every thread header ends with Terminal (toggles the bottom drawer; pressed while it is open) and Show side panel
   (plain when the panel is closed, pressed when it is open).
Idempotent: frames that already have them are left alone."""
import re

SYMBOLS = ('<symbol id="i-max" viewBox="0 0 24 24"><path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7"/></symbol>'
           '<symbol id="i-restore" viewBox="0 0 24 24"><path d="M20 10h-6V4M4 14h6v6M14 10l7-7M10 14l-7 7"/></symbol>')


def _ic(n):
    return '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>' % n


def _btn(n, label, on=False):
    return '<span class="icb%s" role="button" aria-label="%s">%s</span>' % (" on" if on else "", label, _ic(n))


CLOSE = '<span class="icb" role="button" aria-label="Close side panel">'


def fix(e):
    if 'id="i-max"' not in e:
        k = e.index('<symbol id="i-side"')
        e = e[:k] + SYMBOLS + e[k:]
    # 1. Maximise before Close in each panel tab row
    out, pos, n_max = [], 0, 0
    while True:
        i = e.find(CLOSE, pos)
        if i < 0:
            out.append(e[pos:]); break
        j = e.rfind('<span class="end"', 0, i)
        seg = e[j:i] if j >= 0 and i - j < 700 else None
        out.append(e[pos:i])
        if seg is not None and "Maximise panel" not in seg and "Restore side panel" not in seg:
            out.append(_btn("max", "Maximise panel")); n_max += 1
        out.append(CLOSE)
        pos = i + len(CLOSE)
    e = "".join(out)
    # 2. header group, per app frame
    parts = re.split(r'(?=<div class="app)', e)
    n_hdr = 0
    pat = re.compile(r'(<div class="ph"><h3>[^<]*</h3><span class="sub"><span class="hm">(?:(?!<div class="acts">).)*?)<div class="acts"></div>', re.S)
    for k in range(1, len(parts)):
        chunk = parts[k]
        # stop at the end of this section so a following non-app block is not touched
        panel_open = '<aside class="panel"' in chunk.split("</section>")[0]
        drawer = '<div class="drawer"' in chunk.split("</section>")[0]
        new, c = pat.subn(lambda m: m.group(1) + '<div class="acts">' + _btn("term", "Terminal", drawer) + _btn("panel", "Show side panel", panel_open) + '</div>', chunk)
        parts[k] = new; n_hdr += c
    return "".join(parts), {"maximise": n_max, "header_groups": n_hdr}
