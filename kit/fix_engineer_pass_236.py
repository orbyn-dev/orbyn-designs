#!/usr/bin/env python3
"""Engineer, pass 236: agent-device Install is one request with no progress (page 1).

Page 1 (artifacts/engineer-designs.html) is patched in place, inside three sections:

  device-setup-installing     the whole status panel (title, 62%, progress bar, current
                              line, command log, Copy log) is removed. In the
                              agent-device row the chip reads Installing… and its
                              disabled button reads Installing…, with no Show steps.
                              The disabled Checking… header becomes Check again: the
                              check is done, only the install is running. One note
                              says what Install does. The caption's opening is
                              rewritten, the stale Planned (H21) sentence is removed,
                              and the caption gains the built sentence and the pin.
  device-setup-failed         the red-border install panel (62%, log, Copy log) is
                              removed. The row keeps Missing and Try again, without
                              Show steps; under it a red role="alert" line and the
                              same note. The caption is replaced, and gains the built
                              sentence and the pin.
  device-setup-tools-android  the agent-device row loses Show steps (Install stays),
                              and the note follows the row. The caption's "comes last"
                              sentence gains ": it has Install only, no Show steps.";
                              the H21 sentence is removed, and the caption gains the
                              built sentence and the pin.

The section labels and the Devices panel chips both change from Planned to Beta, so no
Planned marker for these three ids is left. The page-1 TOC links carry no Planned
marker, so they are checked and left unchanged.

The pin "Pass 236 (app origin/main 1686ee8f3)" is the trailing sentence of each of the
three new captions: exactly one per section, three in the file after the first run. A
second run prints "already applied" and writes nothing. Every replacement is an exact
string replacement inside the three sections: all bytes outside them, and every
newline, are unchanged. The page shrinks, and the growth is asserted to stay under
1,000 bytes.

--out-page1 PATH reads and writes that copy instead of the artifact (the artifact is
not touched); --dry-run exercises every assertion and writes nothing at all.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE1 = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')

PIN = 'Pass 236 (app origin/main 1686ee8f3)'
BUILT = 'Built in pull request #2023 (app main 1686ee8f3).'
INSTALLING = 'device-setup-installing'
FAILED = 'device-setup-failed'
TOOLS = 'device-setup-tools-android'
SECTIONS = (INSTALLING, FAILED, TOOLS)
EXPECTED_SECTIONS = 1733
GROWTH_LIMIT = 1000
PAGE_LIMIT = 16_777_216

LABEL_OLD = '<span class="sbb-label">Planned</span>'
LABEL_NEW = '<span class="sbb-label">Beta</span>'
PANEL_LABEL_OLD = ('<span class="st planned" style="margin-left:8px;vertical-align:middle;'
                   'height:20px"><i class="sd"></i>Planned</span>')
PANEL_LABEL_NEW = ('<span class="st beta" style="margin-left:8px;vertical-align:middle;'
                   'height:20px"><i class="sd"></i>Beta</span>')
HEADER_OLD = ('<span class="ghost" role="button" aria-disabled="true" style="height:26px;'
              'padding:0 10px;font-size:12px;flex:none;opacity:.5">Checking…</span>')
HEADER_NEW = ('<span class="ghost" role="button" style="height:26px;padding:0 10px;'
              'font-size:12px;flex:none">Check again</span>')

NOTE = ('<p style="margin:0;color:var(--t2);font-size:12px;overflow-wrap:anywhere;'
        'line-height:1.4">Install downloads agent-device 0.21.44 from the npm registry, '
        'checks it against a pinned hash, and unpacks it into Orbyn’s own folder. '
        'Nothing is run and nothing is added to your PATH.</p>')
RED = ('<div role="alert" style="color:var(--red);font-size:12px">'
       'agent-device could not be installed. Try again.</div>')

CONTINUE = ('<span class="btn" role="button" style="height:28px;padding:0 12px;'
            'font-size:12px;flex:none">Continue</span>')
CONTINUE_OFF = ('<span class="ghost" role="button" aria-disabled="true" style="height:26px;'
                'padding:0 10px;font-size:12px;flex:none;opacity:.5">Continue</span>')

H21 = ('Planned (H21): the app builds the setup pages only against a dev mock (the setup '
       'client has no production implementation and the service has no tool check or '
       'install route), so it marks them Planned and this frame stays Planned '
       '(device-setup-unavailable shows production). ')

PANEL_INSTALLING = (
    '<div class="pb-snap pbwrap" role="status" style="flex-direction:column;'
    'align-items:stretch;gap:6px"><div style="display:flex;justify-content:space-between;'
    'gap:8px"><b style="font-weight:500;color:var(--t1)">Installing agent-device</b>'
    '<span class="t3">62%</span></div><div class="pb-prog" role="progressbar" '
    'aria-label="Install progress" aria-valuenow="62" aria-valuemin="0" '
    'aria-valuemax="100" style="flex:none"><i style="width:62%"></i></div>'
    '<small style="font-size:11.5px;color:var(--t2)">Downloading '
    'agent-device-0.9.3.tgz</small><div class="pb-log"><span>$ orbyn install '
    'agent-device</span><span><b>[=====&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;]</b> 62% '
    'Downloading agent-device-0.9.3.tgz</span></div><div style="display:flex;'
    'justify-content:flex-end"><span class="ghost" role="button" style="height:26px;'
    'padding:0 10px;font-size:12px;flex:none">Copy log</span></div></div>'
)
PANEL_FAILED = (
    '<div class="pb-snap pbwrap" role="alert" style="flex-direction:column;'
    'align-items:stretch;gap:6px;box-shadow:inset 0 0 0 1px var(--red)">'
    '<div style="display:flex;justify-content:space-between;gap:8px">'
    '<b style="font-weight:500;color:var(--t1)">Could not install agent-device</b>'
    '<span class="t3">62%</span></div><small style="font-size:11.5px;'
    'color:var(--t2)">Could not download. The connection dropped at 212 KB.</small>'
    '<div class="pb-log"><span>$ orbyn install agent-device</span><span>Error: '
    'Connection reset (ECONNRESET)</span></div><div style="display:flex;'
    'justify-content:flex-end"><span class="ghost" role="button" style="height:26px;'
    'padding:0 10px;font-size:12px;flex:none">Copy log</span></div></div>'
)

ROW_HEAD_FLEX = (
    '<div class="pb-row" style="flex:none"><span class="pb-ri"><svg class="ic sm" '
    'aria-hidden="true"><use href="#i-wrench"/></svg></span><div class="pb-rl">'
    '<b>agent-device</b><small>Installs into Orbyn’s own folder</small></div>'
)
ROW_HEAD_WRAP = (
    '<div class="pb-row" style="flex:none;flex-wrap:wrap"><span class="pb-ri">'
    '<svg class="ic sm" aria-hidden="true"><use href="#i-wrench"/></svg></span>'
    '<div class="pb-rl"><b>agent-device</b><small>Installs into Orbyn’s own folder'
    '</small></div>'
)
ROW_RR = '<div class="pb-rr">'
ROW_RR_WRAP = ('<div class="pb-rr" style="flex-basis:100%;padding-left:38px;'
               'flex-wrap:wrap">')
CHIP_CHECKING = '<span class="st "><i class="sd"></i>Checking…</span>'
CHIP_INSTALLING = '<span class="st "><i class="sd"></i>Installing…</span>'
CHIP_MISSING = '<span class="st warn"><i class="sd"></i>Missing</span>'
BTN_SHOW = ('<span class="ghost" role="button" style="height:26px;padding:0 10px;'
            'font-size:12px;flex:none">Show steps</span>')
BTN_INSTALL = ('<span class="ghost" role="button" style="height:26px;padding:0 10px;'
               'font-size:12px;flex:none">Install</span>')
BTN_TRY = ('<span class="ghost" role="button" style="height:26px;padding:0 10px;'
           'font-size:12px;flex:none">Try again</span>')
BTN_INSTALLING_OFF = ('<span class="ghost" role="button" aria-disabled="true" '
                      'style="height:26px;padding:0 10px;font-size:12px;flex:none;'
                      'opacity:.5">Installing…</span>')

ROW_INSTALLING_OLD = ROW_HEAD_FLEX + ROW_RR + CHIP_CHECKING + BTN_SHOW + '</div></div>'
ROW_INSTALLING_NEW = ROW_HEAD_FLEX + ROW_RR + CHIP_INSTALLING + BTN_INSTALLING_OFF + '</div></div>'
ROW_FAILED_OLD = ROW_HEAD_WRAP + ROW_RR_WRAP + CHIP_MISSING + BTN_SHOW + BTN_TRY + '</div></div>'
ROW_FAILED_NEW = ROW_HEAD_WRAP + ROW_RR_WRAP + CHIP_MISSING + BTN_TRY + '</div></div>'
ROW_TOOLS_OLD = ROW_HEAD_WRAP + ROW_RR_WRAP + CHIP_MISSING + BTN_SHOW + BTN_INSTALL + '</div></div>'
ROW_TOOLS_NEW = ROW_HEAD_WRAP + ROW_RR_WRAP + CHIP_MISSING + BTN_INSTALL + '</div></div>'

PREFIX_OLD = (
    'The one thing Orbyn installs is its own helper, agent-device, into Orbyn’s own '
    'folder; Xcode, runtimes and the Android tools are never installed by Orbyn. While '
    'it runs the row’s chip says Checking… and Install is gone; below the rows a panel '
    'shows the title, the percentage, a progress bar, the current line and the real '
    'command output (selectable), with Copy log. Leaving the tab does not stop the '
    'install; there is no Cancel on a running install (it cannot be stopped safely). '
    'The earlier “can be collapsed” log is not built. '
)
PREFIX_NEW = (
    'Install is one request with no progress: while it runs the agent-device chip says '
    'Installing… and the button is disabled and reads Installing…. Leaving the tab '
    'does not stop it. There is no log, percentage or Cancel. '
)
ROW_SENTENCE_OLD = 'The agent-device row is optional and comes last.'
ROW_SENTENCE_NEW = ('The agent-device row is optional and comes last: it has Install '
                    'only, no Show steps.')
CAPTION_FAILED = (
    'A failed install puts the chip back to Missing, the button reads Try again and one '
    'red line says agent-device could not be installed. The service sends one fixed '
    'sentence and no detail. agent-device is optional, so Continue stays available.'
)

# Sanity checks on the strings built above.
assert len(PREFIX_NEW) < len(PREFIX_OLD)
assert 'Checking…' in PREFIX_OLD and 'Checking…' not in PREFIX_NEW
assert 'Copy log' in PREFIX_OLD and 'Copy log' not in PREFIX_NEW
assert PIN not in BUILT
assert BUILT.count('2023') == 1
assert BUILT.endswith('(app main 1686ee8f3).') and PIN.endswith('(app origin/main 1686ee8f3)')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT1 = arg('--out-page1')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
assert os.path.exists(READ1), READ1
if DRY:
    WRITE1 = None
elif OUT1:
    WRITE1 = os.path.abspath(OUT1)
else:
    WRITE1 = PAGE1


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), (path, os.path.getsize(path), len(data))


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (what or old[:120], n)
    return s.replace(old, new, 1)


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
            'meta', 'param', 'source', 'track', 'wbr'}

    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.stack, self.bad = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        pass

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack:
            self.bad.append(('extra', tag))
        elif self.stack[-1] != tag:
            self.bad.append(('mismatch', tag, self.stack[-1]))
        else:
            self.stack.pop()


def imbalance(text):
    p = Balance()
    p.feed(text)
    p.close()
    return len(p.bad), len(p.stack)


def section_ids(text):
    return re.findall(r'<section id="([^"]+)">', text)


def read_section(text, sid):
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, (sid, 'section marker count', n)
    start = text.index(marker)
    end = text.index('</section>', start) + len('</section>')
    sec = text[start:end]
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, (sid, 'nested section')
    assert sec.count('</section>') == 1, (sid, 'nested section close')
    return sec


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    assert sec[h2_end:h2_end + 3] == '<p>', (sid, 'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + len('<p>'):p_end]
    assert cap, (sid, 'empty caption')
    assert '<' not in cap and '>' not in cap, (sid, 'caption has markup')
    return h2_end, p_end, cap


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


def verify_applied(sid, sec):
    """Every invariant that must hold after the edit and on a second run."""
    assert sec.startswith('<section id="%s">' % sid), sid
    assert sec.endswith('</section>'), sid
    assert sec.count(LABEL_NEW) == 1, (sid, 'Beta label', sec.count(LABEL_NEW))
    assert sec.count(LABEL_OLD) == 0, (sid, 'Planned label remains')
    assert sec.count(PANEL_LABEL_NEW) == 1, (sid, 'Beta panel chip')
    assert sec.count(PANEL_LABEL_OLD) == 0, (sid, 'Planned panel chip remains')
    assert sec.count('Planned') == 0, (sid, 'Planned remains', sec.count('Planned'))

    for bad in ('62%', 'pb-prog', 'pb-log', 'Copy log', 'Checking…',
                'role="progressbar"', 'Install progress'):
        assert bad not in sec, (sid, 'old install UI remains', bad)

    assert sec.count(NOTE) == 1, (sid, 'note count', sec.count(NOTE))
    assert sec.count(BUILT) == 1, (sid, 'built sentence count', sec.count(BUILT))
    assert sec.count(PIN) == 1, (sid, 'pin count', sec.count(PIN))
    assert sec.count(H21) == 0, (sid, 'H21 sentence remains')

    _, _, cap = caption_of(sec, sid)
    assert cap.count(BUILT) == 1, (sid, 'built sentence in caption')
    assert cap.count(PIN) == 1, (sid, 'pin in caption')
    assert cap.endswith(BUILT + ' ' + PIN + '.'), (sid, 'caption does not end with the built sentence and pin')

    if sid == INSTALLING:
        assert sec.count(HEADER_OLD) == 0 and sec.count(HEADER_NEW) == 1, sid
        assert sec.count(ROW_INSTALLING_OLD) == 0 and sec.count(ROW_INSTALLING_NEW) == 1, sid
        assert sec.count(CHIP_INSTALLING) == 1 and sec.count(BTN_INSTALLING_OFF) == 1, sid
        assert sec.count(BTN_SHOW) == 0, (sid, 'Show steps remains')
        assert sec.count(CONTINUE) == 1 and sec.count(CONTINUE_OFF) == 0, sid
        assert cap.startswith(PREFIX_NEW), (sid, 'caption opening')
        assert cap.count(PREFIX_OLD) == 0, (sid, 'old caption opening remains')
        assert 'The page follows the app (#1203)' in cap, sid
    elif sid == FAILED:
        assert sec.count(ROW_FAILED_OLD) == 0 and sec.count(ROW_FAILED_NEW) == 1, sid
        assert sec.count(RED) == 1, (sid, 'red line count')
        assert sec.count(CHIP_MISSING) == 1, (sid, 'Missing chip count')
        assert sec.count(BTN_TRY) == 1, (sid, 'Try again count')
        assert sec.count(BTN_SHOW) == 0, (sid, 'Show steps remains')
        assert sec.count(CONTINUE) == 1, sid
        assert cap.startswith(CAPTION_FAILED + ' ' + BUILT), (sid, 'failed caption opening')
        assert 'The page follows the app (#1203)' not in cap, sid
    else:
        assert sec.count(ROW_TOOLS_OLD) == 0, (sid, 'old agent row remains')
        assert sec.count(ROW_TOOLS_NEW + NOTE) == 1, (sid, 'agent row + note')
        assert sec.count(ROW_SENTENCE_NEW) == 1, (sid, 'new row sentence')
        assert sec.count(ROW_SENTENCE_OLD) == 0, (sid, 'old row sentence remains')
        assert sec.count('and Install on agent-device only') == 1, sid
        assert sec.count(CHIP_MISSING) == 4, (sid, 'Missing chip count')
        assert sec.count(BTN_INSTALL) == 1, (sid, 'Install button count')
        assert sec.count(BTN_SHOW) == 2, (sid, 'required Show steps count')
        assert sec.count(CONTINUE_OFF) == 1, sid
        assert cap.startswith('With nothing installed'), (sid, 'tools caption opening')
    assert imbalance(sec) == (0, 0), (sid, 'section is unbalanced', imbalance(sec))


def edit_installing(sid, sec):
    assert sec.count(LABEL_OLD) == 1, (sid, 'Planned label count')
    assert sec.count(PANEL_LABEL_OLD) == 1, (sid, 'Planned panel chip count')
    assert sec.count(HEADER_OLD) == 1, (sid, 'Checking header count')
    assert sec.count(ROW_INSTALLING_OLD) == 1, (sid, 'agent row count')
    assert sec.count(PANEL_INSTALLING) == 1, (sid, 'install panel count')
    assert sec.count(CONTINUE) == 1, (sid, 'Continue count')
    _, _, cap = caption_of(sec, sid)
    assert cap.count(PREFIX_OLD) == 1, (sid, 'old caption opening count')
    assert cap.count(H21) == 1, (sid, 'H21 count')

    out = sub1(sec, LABEL_OLD, LABEL_NEW, 'label')
    out = sub1(out, PANEL_LABEL_OLD, PANEL_LABEL_NEW, 'panel chip')
    out = sub1(out, HEADER_OLD, HEADER_NEW, 'checking header')
    out = sub1(out, ROW_INSTALLING_OLD, ROW_INSTALLING_NEW, 'agent row')
    out = sub1(out, PANEL_INSTALLING, NOTE, 'install panel')
    _, _, cap_now = caption_of(out, sid)
    assert cap_now == cap
    cap_new = sub1(cap_now, PREFIX_OLD, PREFIX_NEW, 'caption opening')
    cap_new = sub1(cap_new, H21, '', 'H21 sentence')
    cap_new = cap_new + ' ' + BUILT + ' ' + PIN + '.'
    out = set_caption(out, sid, cap_now, cap_new)
    verify_applied(sid, out)
    return out, cap, cap_new


def reverse_installing(sec, cap_old, cap_new):
    rev = sub1(sec, '<p>%s</p>' % cap_new, '<p>%s</p>' % cap_old, 'reverse caption')
    rev = sub1(rev, NOTE, PANEL_INSTALLING, 'reverse panel')
    rev = sub1(rev, ROW_INSTALLING_NEW, ROW_INSTALLING_OLD, 'reverse row')
    rev = sub1(rev, HEADER_NEW, HEADER_OLD, 'reverse header')
    rev = sub1(rev, PANEL_LABEL_NEW, PANEL_LABEL_OLD, 'reverse panel chip')
    rev = sub1(rev, LABEL_NEW, LABEL_OLD, 'reverse label')
    return rev


def edit_failed(sid, sec):
    assert sec.count(LABEL_OLD) == 1, (sid, 'Planned label count')
    assert sec.count(PANEL_LABEL_OLD) == 1, (sid, 'Planned panel chip count')
    assert sec.count(ROW_FAILED_OLD) == 1, (sid, 'agent row count')
    assert sec.count(PANEL_FAILED) == 1, (sid, 'failed panel count')
    assert sec.count(CONTINUE) == 1, (sid, 'Continue count')
    _, _, cap = caption_of(sec, sid)
    assert cap.count(H21) == 1, (sid, 'H21 count')
    assert cap.count(PIN) == 0, sid

    out = sub1(sec, LABEL_OLD, LABEL_NEW, 'label')
    out = sub1(out, PANEL_LABEL_OLD, PANEL_LABEL_NEW, 'panel chip')
    out = sub1(out, ROW_FAILED_OLD, ROW_FAILED_NEW, 'agent row')
    out = sub1(out, PANEL_FAILED, RED + NOTE, 'failed panel')
    _, _, cap_now = caption_of(out, sid)
    assert cap_now == cap
    cap_new = CAPTION_FAILED + ' ' + BUILT + ' ' + PIN + '.'
    out = set_caption(out, sid, cap_now, cap_new)
    verify_applied(sid, out)
    return out, cap, cap_new


def reverse_failed(sec, cap_old, cap_new):
    rev = sub1(sec, '<p>%s</p>' % cap_new, '<p>%s</p>' % cap_old, 'reverse caption')
    rev = sub1(rev, RED + NOTE, PANEL_FAILED, 'reverse panel')
    rev = sub1(rev, ROW_FAILED_NEW, ROW_FAILED_OLD, 'reverse row')
    rev = sub1(rev, PANEL_LABEL_NEW, PANEL_LABEL_OLD, 'reverse panel chip')
    rev = sub1(rev, LABEL_NEW, LABEL_OLD, 'reverse label')
    return rev


def edit_tools(sid, sec):
    assert sec.count(LABEL_OLD) == 1, (sid, 'Planned label count')
    assert sec.count(PANEL_LABEL_OLD) == 1, (sid, 'Planned panel chip count')
    assert sec.count(ROW_TOOLS_OLD) == 1, (sid, 'agent row count')
    _, _, cap = caption_of(sec, sid)
    assert cap.count(H21) == 1, (sid, 'H21 count')
    assert cap.count(ROW_SENTENCE_OLD) == 1, (sid, 'row sentence count')
    assert cap.count('and Install on agent-device only') == 1, sid

    out = sub1(sec, LABEL_OLD, LABEL_NEW, 'label')
    out = sub1(out, PANEL_LABEL_OLD, PANEL_LABEL_NEW, 'panel chip')
    out = sub1(out, ROW_TOOLS_OLD, ROW_TOOLS_NEW + NOTE, 'agent row + note')
    _, _, cap_now = caption_of(out, sid)
    assert cap_now == cap
    cap_new = sub1(cap_now, ROW_SENTENCE_OLD, ROW_SENTENCE_NEW, 'row sentence')
    cap_new = sub1(cap_new, H21, '', 'H21 sentence')
    cap_new = cap_new + ' ' + BUILT + ' ' + PIN + '.'
    out = set_caption(out, sid, cap_now, cap_new)
    verify_applied(sid, out)
    return out, cap, cap_new


def reverse_tools(sec, cap_old, cap_new):
    rev = sub1(sec, '<p>%s</p>' % cap_new, '<p>%s</p>' % cap_old, 'reverse caption')
    rev = sub1(rev, ROW_TOOLS_NEW + NOTE, ROW_TOOLS_OLD, 'reverse row + note')
    rev = sub1(rev, PANEL_LABEL_NEW, PANEL_LABEL_OLD, 'reverse panel chip')
    rev = sub1(rev, LABEL_NEW, LABEL_OLD, 'reverse label')
    return rev


def outside_chunks(text, sections):
    spans = []
    for sid in SECTIONS:
        sec = sections[sid]
        start = text.index(sec)
        assert text.count(sec) == 1, (sid, 'outside check section count')
        spans.append((start, start + len(sec)))
    spans.sort()
    out, previous = [], 0
    for start, end in spans:
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


def measure(text):
    sections = {sid: read_section(text, sid) for sid in SECTIONS}
    return {
        'sections': len(sections),
        'h2_beta': sum(sec.count(LABEL_NEW) for sec in sections.values()),
        'panel_beta': sum(sec.count(PANEL_LABEL_NEW) for sec in sections.values()),
        'planned': sum(sec.count('Planned') for sec in sections.values()),
        'panels': sum(sec.count(PANEL_INSTALLING) + sec.count(PANEL_FAILED)
                      for sec in sections.values()),
        'percent': sum(sec.count('62%') for sec in sections.values()),
        'progress': sum(sec.count('pb-prog') for sec in sections.values()),
        'logs': sum(sec.count('pb-log') for sec in sections.values()),
        'copy_log': sum(sec.count('Copy log') for sec in sections.values()),
        'checking': sum(sec.count('Checking…') for sec in sections.values()),
        'show_steps': sum(sec.count(BTN_SHOW) for sec in sections.values()),
        'notes': sum(sec.count(NOTE) for sec in sections.values()),
        'red': sum(sec.count(RED) for sec in sections.values()),
        'built': sum(sec.count(BUILT) for sec in sections.values()),
        'pin': sum(sec.count(PIN) for sec in sections.values()),
    }


def report(before_counts, after_counts, already, before_len, after_len, before_sha, after_sha):
    if already:
        print('already applied')
    print('sections edited (3): %s' % ', '.join(SECTIONS))
    print('h2 labels Planned -> Beta: 3')
    print('Devices panel chips Planned -> Beta: 3')
    print('Planned markers in the three sections: %d -> %d'
          % (before_counts['planned'], after_counts['planned']))
    print('install panels: %d -> %d' % (before_counts['panels'], after_counts['panels']))
    print('62%% in the three sections: %d -> %d'
          % (before_counts['percent'], after_counts['percent']))
    print('progress bars: %d -> %d' % (before_counts['progress'], after_counts['progress']))
    print('command logs: %d -> %d' % (before_counts['logs'], after_counts['logs']))
    print('Copy log: %d -> %d' % (before_counts['copy_log'], after_counts['copy_log']))
    print('Checking…: %d -> %d' % (before_counts['checking'], after_counts['checking']))
    print('Show steps buttons in the three sections: %d -> %d'
          % (before_counts['show_steps'], after_counts['show_steps']))
    print('note paragraphs: %d -> %d' % (before_counts['notes'], after_counts['notes']))
    print('red role="alert" lines: %d -> %d' % (before_counts['red'], after_counts['red']))
    print('built sentence count: %d -> %d' % (before_counts['built'], after_counts['built']))
    print('pin count: %d -> %d' % (before_counts['pin'], after_counts['pin']))
    print('TOC links for the three ids: 3 (unchanged); TOC Planned markers: 0')
    print('bytes before: %d' % before_len)
    print('bytes after: %d%s' % (after_len, ' (unchanged)' if already else ''))
    print('bytes delta: %+d' % (after_len - before_len))
    print('growth cap: after < before + %d: %s (headroom %+d)'
          % (GROWTH_LIMIT, after_len < before_len + GROWTH_LIMIT,
             before_len + GROWTH_LIMIT - after_len))
    print('sections outside the edit: %d byte-identical%s'
          % (EXPECTED_SECTIONS - 3, ' (unchanged)' if already else ''))
    print('sha256 before: %s' % before_sha)
    print('sha256 after: %s%s' % (after_sha, ' (unchanged)' if already else ''))


# ------------------------------------------------------------------------------------------------ read page 1
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
with open(READ1, 'rb') as f:
    assert f.read() == page1_bytes, 'page 1 did not read back byte for byte'
page1_sha = sha256(page1_bytes)
page1_len = len(page1_bytes)
assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not page1_before.startswith('<!doctype html>'), 'page 1 must not carry a skeleton'
ids_before = section_ids(page1_before)
assert len(ids_before) == EXPECTED_SECTIONS, len(ids_before)
assert len(set(ids_before)) == EXPECTED_SECTIONS, 'page 1 section ids are not unique'
assert page1_before.count('<section id=') == EXPECTED_SECTIONS
assert page1_before.count('</section>') == EXPECTED_SECTIONS
for sid in SECTIONS:
    assert ids_before.count(sid) == 1, sid
assert page1_len < PAGE_LIMIT, (page1_len, PAGE_LIMIT)

# The page-1 TOC links exist and carry no Planned marker; there is nothing to update
# in the TOC. The ids are checked so a stale marker cannot slip in unnoticed.
nav_match = re.search(r'<nav class="toc".*?</nav>', page1_before, re.S)
assert nav_match, 'page 1 has no TOC'
nav = nav_match.group(0)
TOC_LINKS = {
    TOOLS: '<a href="#device-setup-tools-android">Device: setup, tools for Android</a>',
    INSTALLING: '<a href="#device-setup-installing">Device: setup, installing agent-device</a>',
    FAILED: '<a href="#device-setup-failed">Device: setup, an install failed</a>',
}
for sid, link in TOC_LINKS.items():
    assert nav.count(link) == 1, (sid, 'TOC link count', nav.count(link))
    assert 'Planned' not in link, (sid, 'TOC link carries Planned')
    at = nav.index('href="#%s"' % sid)
    start = nav.rfind('<a ', 0, at)
    end = nav.index('</a>', at) + len('</a>')
    assert nav[start:end] == link, (sid, 'TOC link changed', nav[start:end])

# ------------------------------------------------------------------------------------------------ already applied
if PIN in page1_before:
    assert page1_before.count(PIN) == 3, ('pin count', page1_before.count(PIN))
    assert page1_before.count(BUILT) == 3, ('built sentence count', page1_before.count(BUILT))
    assert page1_before.count(NOTE) == 3, ('note count', page1_before.count(NOTE))
    assert page1_before.count(RED) == 1, ('red line count', page1_before.count(RED))
    for sid in SECTIONS:
        sec = read_section(page1_before, sid)
        assert sec.count(PIN) == 1, (sid, 'pin count in section')
        verify_applied(sid, sec)
        for old in (PANEL_INSTALLING, PANEL_FAILED, ROW_INSTALLING_OLD, ROW_FAILED_OLD,
                    ROW_TOOLS_OLD, PREFIX_OLD, H21):
            assert old not in sec, (sid, 'old text remains', old[:100])
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a re-run'
    assert os.path.getsize(READ1) == page1_len, 'page 1 size changed on a re-run'
    counts = measure(page1_before)
    report(counts, counts, True, page1_len, page1_len, page1_sha, page1_sha)
    print('second run: page 1 byte-identical (nothing written)')
    sys.exit(0)

# ------------------------------------------------------------------------------------------------ first run
assert page1_before.count(PIN) == 0, ('pin without applying', page1_before.count(PIN))
assert page1_before.count(BUILT) == 0, ('built sentence without applying', page1_before.count(BUILT))
assert page1_before.count(NOTE) == 0, ('note without applying', page1_before.count(NOTE))
assert page1_before.count(RED) == 0, ('red line without applying', page1_before.count(RED))
assert page1_before.count(CHIP_INSTALLING) == 0, 'Installing chip already present'
assert page1_before.count('agent-device could not be installed. Try again.') == 0

old = {sid: read_section(page1_before, sid) for sid in SECTIONS}
new, cap_old, cap_new = {}, {}, {}

newcommand = {
    INSTALLING: edit_installing,
    FAILED: edit_failed,
    TOOLS: edit_tools,
}
reverser = {
    INSTALLING: reverse_installing,
    FAILED: reverse_failed,
    TOOLS: reverse_tools,
}
for sid in SECTIONS:
    new[sid], cap_old[sid], cap_new[sid] = newcommand[sid](sid, old[sid])

# Each edited section reverses exactly: nothing else inside it moved.
for sid in SECTIONS:
    assert reverser[sid](new[sid], cap_old[sid], cap_new[sid]) == old[sid], (
        sid, 'section changed beyond the exact replacements')

page1_after = page1_before
for sid in SECTIONS:
    page1_after = sub1(page1_after, old[sid], new[sid], 'page 1 ' + sid)
assert page1_after != page1_before
assert section_ids(page1_after) == ids_before, 'section ids or order changed'
assert page1_after.count('<section id=') == EXPECTED_SECTIONS
assert page1_after.count('</section>') == EXPECTED_SECTIONS
assert page1_after.count(PIN) == 3, page1_after.count(PIN)
assert page1_after.count(BUILT) == 3, page1_after.count(BUILT)
assert page1_after.count(NOTE) == 3, page1_after.count(NOTE)
assert page1_after.count(RED) == 1, page1_after.count(RED)
assert page1_after.count(LABEL_OLD) == page1_before.count(LABEL_OLD) - 3, (
    'Planned labels outside the three sections changed')
assert page1_after.count(PANEL_LABEL_OLD) == page1_before.count(PANEL_LABEL_OLD) - 3, (
    'Planned panel chips outside the three sections changed')
assert page1_after.count('>Show steps</span>') == page1_before.count('>Show steps</span>') - 3
assert page1_after.count('62%') == page1_before.count('62%') - 4
assert page1_after.count('pb-log') == page1_before.count('pb-log') - 2
assert page1_after.count('Copy log') == page1_before.count('Copy log') - 3
assert page1_after.count('Checking…') == page1_before.count('Checking…') - 3
assert page1_after.count(H21) == page1_before.count(H21) - 3, (
    'H21 sentence outside the three sections changed')

# Nothing outside the three sections moved: the four outside chunks are equal, and
# reversing the three section replacements restores the input byte for byte.
assert outside_chunks(page1_after, new) == outside_chunks(page1_before, old), (
    'bytes outside the three sections changed')
reverted = page1_after
for sid in SECTIONS:
    reverted = sub1(reverted, new[sid], old[sid], 'reverse ' + sid)
assert reverted == page1_before, 'page 1 changed outside the three sections'
assert page1_before.count('\n') == page1_after.count('\n'), 'newline count changed'
assert page1_before.count('\r') == page1_after.count('\r'), 'carriage-return count changed'
assert page1_before.endswith('\n') == page1_after.endswith('\n'), 'trailing newline changed'
for sid in SECTIONS:
    verify_applied(sid, new[sid])

page1_after_bytes = page1_after.encode('utf-8')
page1_after_len = len(page1_after_bytes)
page1_delta = page1_after_len - page1_len
expected_delta = sum(len(new[sid].encode('utf-8')) - len(old[sid].encode('utf-8'))
                     for sid in SECTIONS)
assert page1_delta == expected_delta, (page1_delta, expected_delta)
assert len(page1_after) < len(page1_before) + GROWTH_LIMIT, (
    len(page1_after), len(page1_before), GROWTH_LIMIT)
assert page1_after_len < page1_len + GROWTH_LIMIT, (
    page1_after_len, page1_len, GROWTH_LIMIT)
assert page1_after_len < PAGE_LIMIT, (page1_after_len, PAGE_LIMIT)
page1_after_sha = sha256(page1_after_bytes)

before_counts = measure(page1_before)
after_counts = measure(page1_after)
assert before_counts['panels'] == 2, before_counts['panels']
assert after_counts['panels'] == 0, after_counts['panels']
assert after_counts['h2_beta'] == 3 and after_counts['panel_beta'] == 3
assert before_counts['percent'] == 4 and after_counts['percent'] == 0
assert before_counts['progress'] == 1 and after_counts['progress'] == 0
assert before_counts['logs'] == 2 and after_counts['logs'] == 0
assert before_counts['copy_log'] == 3 and after_counts['copy_log'] == 0
assert before_counts['checking'] == 3 and after_counts['checking'] == 0
assert before_counts['show_steps'] == 5 and after_counts['show_steps'] == 2
assert before_counts['notes'] == 0 and after_counts['notes'] == 3
assert before_counts['red'] == 0 and after_counts['red'] == 1
assert before_counts['built'] == 0 and after_counts['built'] == 3
assert before_counts['pin'] == 0 and after_counts['pin'] == 3
assert before_counts['planned'] == 16 and after_counts['planned'] == 0

# ------------------------------------------------------------------------------------------------ write
if DRY:
    print('dry run: nothing written')
elif WRITE1:
    write_text(WRITE1, page1_after)
    print('page 1 updated: %s' % WRITE1)
else:
    write_text(PAGE1, page1_after)
    print('page 1 updated: %s' % PAGE1)

if WRITE1:
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back byte for byte'
else:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed without being written'

report(before_counts, after_counts, False, page1_len, page1_after_len, page1_sha, page1_after_sha)
if WRITE1:
    assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
else:
    assert sha256(open(READ1, 'rb').read()) == page1_sha
print('page 1 sha256 after: %s' % page1_after_sha)
