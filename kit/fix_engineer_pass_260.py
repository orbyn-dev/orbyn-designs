#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Engineer page 1, pass 260: the K26 web half is drawn as the app draws it.

Every changed caption takes the pin "Pass 260 (app origin/main de465e21d)",
appended once at the end. A trailing space left by an older pass is trimmed
first so the pin sits after the full stop. Every target frame is read before it
is touched; a missing exact string prints the caption and exits 1, and nothing
is written.

Page 1 (artifacts/engineer-designs.html):

  pb-k26-profile        label stays Beta; only the stale future-tense sentence
                        is replaced with "Built in app pull requests #2030 and
                        #2144: ...". The stage is not touched.

  pb-k26-cadence        Planned -> Beta. The caption opening becomes
                        "Beta (jsdom-tested; app pull request #2144,
                        BackgroundPauseBlock.test.tsx 'prints the cadence
                        sentence and the fixed pause rules verbatim'; the
                        service half is #2030)." The stale web/not-built
                        sentences are removed, and the pin is appended. The
                        quiet line under the two interval rows becomes the
                        app's exact sentence: "Saver waits 3 times longer,
                        Performance half as long, never under one minute; a
                        time set to 0 turns that job off."

  pb-k26-pause-rules    Planned -> Beta. The caption opens with the same Beta
                        sentence, naming all four jsdom tests. The stage is
                        redrawn: group title, the exact description, then the
                        rows for the profile the frame draws (Balanced here,
                        so only "Screen locked"; Saver adds "On battery power"
                        and "Low Power Mode"). The group's Planned pill and the
                        Windows clause in the description are removed. The
                        caption says macOS only and that no real lock or
                        battery was observed.

  pb-k26-paused         Planned -> Beta. The stage is redrawn: the info banner
                        (role=status) with the exact locked-screen sentence on
                        top; Activity profile Saver; the group title, exact
                        description and three title-only rows; "Paused now" on
                        Screen locked; no per-row "Resumes ..." lines and no
                        group Beta pill. The caption names the two jsdom tests,
                        says Diagnostics is not built (Planned), and says
                        nothing was observed against a real lock or battery.

  pb-k26-unavailable    Planned -> Beta. The stage is redrawn for a browser
                        tab: group title, exact description, then only the
                        quiet line "Needs the desktop app"; no pause rows, no
                        pill and no banner. The caption names the two jsdom
                        tests.

Page 2 (artifacts/engineer-designs-2.html) is read and checked but has no
pass-260 edit, so it is never written. The crew page is read and scanned only:
any other frame that still says "pause rules ... built this sprint" or draws
three battery/low-power switches has its id printed and is not edited.

--out-page1 PATH / --out-page2 PATH read those copies instead of the
artifacts. Page 1 is written back to the page-1 path; page 2 is read and
checked but never written. --dry-run exercises every assertion and writes
nothing at all. A second run prints "already applied" and writes nothing. If an
exact string is missing, the caption is printed and the script exits 1 without
writing.

Size guard: after page 1 is written (artifacts/engineer-designs.html, or the
--out-page1 copy), its byte size must be < 16,600,000 or the script exits 1. A
size above 16,500,000 prints a warning. The size is printed in every path,
including a dry run and the already-applied second run.

Checks: page 1 and page 2 are balanced; the crew page carries a pre-existing
whole-document imbalance, which is asserted unchanged. Each edited section is
balanced. Section ids are unique and keep their order, and no new duplicate id
attribute is introduced (page 1 carries the pre-existing merge-strip-hint and
pf-plan duplicates, which are counted and left byte-identical). Page 2 is
balanced and duplicate-free. The bytes outside the target sections are proved
unchanged by reverting the replacements in memory.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE1 = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
PAGE2 = os.path.join(ROOT, 'artifacts', 'engineer-designs-2.html')
CREW = os.path.join(ROOT, 'artifacts', 'crew-designs.html')

PIN = 'Pass 260 (app origin/main de465e21d)'
PIN_SENTENCE = ' ' + PIN + '.'
PASS239 = 'Pass 239 (app origin/main bf6c67c97).'
LSQ = '\u2018'
RSQ = '\u2019'
LDQ = '\u201c'
RDQ = '\u201d'
MID = '\u00b7'
ANGLE = '\u203a'
EMDASH = '\u2014'

PAGE1_SIZE_LIMIT = 16_600_000
PAGE1_SIZE_WARN = 16_500_000
PAGE2_LIMIT = 1_000_000
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 34
EXPECTED_CREW_SECTIONS = 660

INTRO_STYLE = 'margin:0 0 6px;font-size:12.5px;max-width:560px;line-height:1.5'
NOTE_OPEN = '<p class="t3" style="' + INTRO_STYLE + '">'
LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'
PILL_PLANNED = '<span class="st planned">Planned</span>'
PILL_BETA = '<span class="st beta"><i class="sd"></i>Beta</span>'

# The shared Beta opening. The test names are the exact jsdom test names the
# app pull request #2144 added in BackgroundPauseBlock.test.tsx.
BETA_CADENCE = (
    'Beta (jsdom-tested; app pull request #2144, '
    'BackgroundPauseBlock.test.tsx ' + LSQ + 'prints the cadence sentence and '
    'the fixed pause rules verbatim' + RSQ + '; the service half is #2030).'
)
BETA_RULES = (
    'Beta (jsdom-tested; app pull request #2144, '
    'BackgroundPauseBlock.test.tsx ' + LSQ + 'prints the cadence sentence and '
    'the fixed pause rules verbatim' + RSQ + ', ' + LSQ + 'shows only the '
    'Screen locked row for Balanced' + RSQ + ', ' + LSQ + 'shows all three '
    'rows for Saver' + RSQ + ', ' + LSQ + 'says macOS only on the two '
    'Saver-only rows off macOS' + RSQ + '; the service half is #2030).'
)
BETA_PAUSED = (
    'Beta (jsdom-tested; app pull request #2144, '
    'BackgroundPauseBlock.test.tsx ' + LSQ + 'marks only the row whose rule '
    'holds now' + RSQ + ' and ' + LSQ + 'says why background work is paused, '
    'by rule' + RSQ + '; the service half is #2030).'
)
BETA_UNAVAILABLE = (
    'Beta (jsdom-tested; app pull request #2144, '
    'BackgroundPauseBlock.test.tsx ' + LSQ + 'in a browser tab shows Needs the '
    'desktop app, with no rows, controls or paused line' + RSQ + ' and ' + LSQ
    + 'draws no paused line for a browser tab' + RSQ + '; the service half is '
    '#2030).'
)

BETA_STATUS = (
    'Beta: the Activity profile choice and the two intervals are in the app.'
)
SAMPLE = 'Sample: the minutes are examples.'
NO_REAL = 'No real lock screen or battery was observed.'
NO_REAL_BATTERY = 'Nothing was observed against a real lock or battery.'

# The app's exact cadence sentence, drawn as the quiet line under the two
# interval rows.
APP_CADENCE = (
    'Saver waits 3 times longer, Performance half as long, never under one '
    'minute; a time set to 0 turns that job off.'
)
OLD_CADENCE = (
    'The profile scales these two times: Saver waits 3 times longer, '
    'Performance half as long, never under one minute. A time set to 0 turns '
    'that job off. The profile is not edited per row.'
)
CADENCE_OLD_P = NOTE_OPEN + OLD_CADENCE + '</p>'
CADENCE_NEW_P = NOTE_OPEN + APP_CADENCE + '</p>'
CADENCE_WEB = (
    ' The web settings page does not state this yet; this is how it will.'
)
CADENCE_TAIL = (
    ' Not in the app yet: saying this on the page (the web half of K26).'
)
CAP_CADENCE_NEW = (
    BETA_CADENCE + ' The profile scales the two intervals instead of keeping a '
    'table of its own (built in the service, pull request #2030): Saver 3 '
    'times longer, Performance half as long, never under one minute, and a '
    'stored 0 turns the job off. ' + BETA_STATUS + ' ' + SAMPLE + ' ' + PASS239
)

# The app's exact group description. It is drawn in all three rule frames.
DESC_APP = (
    'Background work waits while the screen is locked. Saver also waits on '
    'battery power or Low Power Mode. Running threads keep running. These '
    'rules are fixed by the profile, with no switches.'
)
DESC_APP_P = NOTE_OPEN + DESC_APP + '</p>'
DESC_RULES_OLD = (
    DESC_APP + ' On Windows nothing waits yet: it does not report power state.'
)
DESC_RULES_OLD_P = NOTE_OPEN + DESC_RULES_OLD + '</p>'
DESC_PAUSED_OLD = (
    'While a rule applies, git fetches, provider checks and update checks '
    'wait. Running threads keep running.'
)
DESC_PAUSED_OLD_P = NOTE_OPEN + DESC_PAUSED_OLD + '</p>'

GROUP_OLD_PLANNED = (
    '<div class="grp" style="padding:18px 0 4px;display:flex;align-items:center;'
    'gap:8px">Pause background work' + PILL_PLANNED + '</div>'
)
GROUP_OLD_BETA = (
    '<div class="grp" style="padding:18px 0 4px;display:flex;align-items:center;'
    'gap:8px">Pause background work' + PILL_BETA + '</div>'
)
GROUP_NEW = (
    '<div class="grp" style="padding:18px 0 4px;display:flex;align-items:center;'
    'gap:8px">Pause background work</div>'
)

SCREEN_ROW = '<div class="srow"><div class="lab2"><b>Screen locked</b></div></div>'
PAUSED_SCREEN_ROW = (
    '<div class="srow"><div class="lab2"><b>Screen locked</b></div>'
    '<span class="st warn"><i class="sd"></i>Paused now</span></div>'
)
BATTERY_ROW = (
    '<div class="srow"><div class="lab2"><b>On battery power</b></div></div>'
)
LOW_ROW = (
    '<div class="srow"><div class="lab2"><b>Low Power Mode</b></div></div>'
)
NEEDS_NOTE = NOTE_OPEN + 'Needs the desktop app</p>'
CHECK_ROW_OPEN = '<div class="srow"><div class="lab2"><b>Check providers for updates</b>'

ROW_OLD_SCREEN = (
    '<div class="srow"><div class="lab2"><b>When the screen is locked</b>'
    '<small>Resumes when you unlock</small></div><span class="st warn" '
    'style="margin-right:12px"><i class="sd"></i>Paused now</span>'
    '<span class="tgl on"></span></div>'
)
ROW_OLD_BATTERY = (
    '<div class="srow"><div class="lab2"><b>On battery</b><small>Resumes when '
    'the computer is plugged in</small></div><span class="tgl"></span></div>'
)
ROW_OLD_LOW = (
    '<div class="srow"><div class="lab2"><b>In low-power mode</b><small>Follows '
    'the system setting</small></div><span class="tgl on"></span></div>'
)
ROW_OLD_DISABLED_SCREEN = (
    '<div class="srow" style="opacity:.5" aria-disabled="true"><div '
    'class="lab2"><b>When the screen is locked</b><small>Needs the desktop '
    'app</small></div><span class="tgl on"></span></div>'
)
ROW_OLD_DISABLED_BATTERY = (
    '<div class="srow" style="opacity:.5" aria-disabled="true"><div '
    'class="lab2"><b>On battery</b><small>Needs the desktop app</small></div>'
    '<span class="tgl"></span></div>'
)
ROW_OLD_DISABLED_LOW = (
    '<div class="srow" style="opacity:.5" aria-disabled="true"><div '
    'class="lab2"><b>In low-power mode</b><small>Needs the desktop app</small>'
    '</div><span class="tgl on"></span></div>'
)

RULES_CHUNK_OLD = GROUP_OLD_PLANNED + DESC_RULES_OLD_P
RULES_CHUNK_NEW = GROUP_NEW + DESC_APP_P + SCREEN_ROW
PAUSED_CHUNK_OLD = (
    GROUP_OLD_BETA + DESC_PAUSED_OLD_P + ROW_OLD_SCREEN + ROW_OLD_BATTERY
    + ROW_OLD_LOW
)
PAUSED_CHUNK_NEW = (
    GROUP_NEW + DESC_APP_P + PAUSED_SCREEN_ROW + BATTERY_ROW + LOW_ROW
)
UNAVAILABLE_CHUNK_OLD = (
    GROUP_OLD_BETA + DESC_PAUSED_OLD_P + ROW_OLD_DISABLED_SCREEN
    + ROW_OLD_DISABLED_BATTERY + ROW_OLD_DISABLED_LOW
)
UNAVAILABLE_CHUNK_NEW = GROUP_NEW + DESC_APP_P + NEEDS_NOTE

BANNER_OLD = (
    '<div class="banner info" role="status" style="margin:10px 0 4px">'
    '<svg class="ic sm" aria-hidden="true"><use href="#i-pause"/></svg>'
    '<div>Background work is paused: the screen is locked. It resumes when you '
    'unlock.</div></div>'
)
BANNER_NEW = (
    '<div class="banner info" role="status" style="margin:10px 0 4px">'
    '<svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg>'
    '<div>Background work is paused: the screen is locked. It resumes when you '
    'unlock.</div></div>'
)
SEGX_BALANCED = (
    '<span class="segx"><span class="on">Balanced</span><span>Saver</span>'
    '<span>Performance</span></span>'
)
SEGX_SAVER = (
    '<span class="segx"><span>Balanced</span><span class="on">Saver</span>'
    '<span>Performance</span></span>'
)

RULES_HEAD = (
    'The app' + RSQ + 's background work now pauses by fixed rules (built in '
    'the service, pull request #2030): while the screen is locked for every '
    'profile, and on battery power or Low Power Mode for Saver. There are no '
    'switches.'
)
RULES_TAIL = (
    'Running threads keep running. macOS only; Windows reports no power state.'
)
RULES_BODY = RULES_HEAD + ' ' + RULES_TAIL
FRAME_RULES = (
    'The frame draws Balanced, so only Screen locked is shown; Saver adds On '
    'battery power and Low Power Mode, and off macOS those two rows say ' + LDQ
    + 'macOS only' + RDQ + '.'
)
CAP_RULES = ' '.join((
    BETA_RULES, RULES_BODY, FRAME_RULES, NO_REAL, BETA_STATUS, SAMPLE, PASS239))

PAUSED_BODY = (
    'While a rule applies the page says so at the top, and the rule that is '
    'holding the work is marked Paused now.'
)
DIAG = (
    'The same state in Maintenance ' + ANGLE + ' Diagnostics is not built '
    '(Planned).'
)
NOTHING_STOPPED = (
    'Nothing is stopped for good: when the rule no longer applies the next '
    'fetch and check run on their own.'
)
CAP_PAUSED = ' '.join((
    BETA_PAUSED, PAUSED_BODY, DIAG, NOTHING_STOPPED, BETA_STATUS,
    NO_REAL_BATTERY, SAMPLE))

UNAVAILABLE_BODY = (
    'In a browser tab there is no desktop shell, so the page draws the group '
    'title, the same description sentence, then only the line ' + LDQ
    + 'Needs the desktop app' + RDQ + '; no rows, no pill and no banner. The '
    'rest of the page works.'
)
CAP_UNAVAILABLE = ' '.join((
    BETA_UNAVAILABLE, UNAVAILABLE_BODY, BETA_STATUS, SAMPLE))

STALE_BUILT = (
    'Not in the app yet, and Engineering 1 builds it this sprint: a cadence of '
    'its own for each profile, and the pause rules (screen locked, on battery, '
    'low-power mode); the profile and interval values are stored with nothing '
    'reading them yet and there is no pause behaviour (parity K26).'
)
PROFILE_NEW = (
    'Built in app pull requests #2030 and #2144: the cadence note and the '
    'pause rules (pb-k26-cadence, pb-k26-pause-rules, pb-k26-paused, '
    'pb-k26-unavailable); the profile and interval values are read by the '
    'service.'
)
PAUSE_WEB_OLD = (
    'The web settings page does not show this yet, so this is how the page '
    'will say it.'
)
DIAG_OLD = 'The same state shows in Maintenance ' + ANGLE + ' Diagnostics.'

P1_IDS = (
    'pb-k26-profile',
    'pb-k26-cadence',
    'pb-k26-pause-rules',
    'pb-k26-paused',
    'pb-k26-unavailable',
)
FLIP_IDS = (
    'pb-k26-cadence',
    'pb-k26-pause-rules',
    'pb-k26-paused',
    'pb-k26-unavailable',
)

# Sanity checks on the strings and counts built above.
assert PIN == 'Pass 260 (app origin/main de465e21d)'
assert PIN.count('Pass') == 1 and PIN.count('app origin/main') == 1
assert PIN.endswith(')') and not PIN.endswith('.')
assert PIN_SENTENCE == ' ' + PIN + '.'
assert PIN_SENTENCE.count(PIN) == 1 and PIN_SENTENCE.endswith('.')
assert PASS239 == 'Pass 239 (app origin/main bf6c67c97).'
assert len(P1_IDS) == 5 and len(set(P1_IDS)) == 5
assert len(FLIP_IDS) == 4 and set(FLIP_IDS) == set(P1_IDS) - {'pb-k26-profile'}
assert not set(P1_IDS) & {'textgen-narrow'}
assert BETA_CADENCE.startswith('Beta (jsdom-tested; app pull request #2144, ')
assert BETA_CADENCE.endswith('the service half is #2030).')
assert BETA_CADENCE.count('BackgroundPauseBlock.test.tsx') == 1
assert BETA_CADENCE.count(LSQ) == 1 and BETA_CADENCE.count(RSQ) == 1
assert BETA_RULES.count(LSQ) == 4 and BETA_RULES.count(RSQ) == 4
assert BETA_PAUSED.count(LSQ) == 2 and BETA_PAUSED.count(RSQ) == 2
assert BETA_UNAVAILABLE.count(LSQ) == 2
assert 'marks only the row whose rule holds now' in BETA_PAUSED
assert 'says why background work is paused, by rule' in BETA_PAUSED
assert 'in a browser tab shows Needs the desktop app' in BETA_UNAVAILABLE
assert 'draws no paused line for a browser tab' in BETA_UNAVAILABLE
assert APP_CADENCE == (
    'Saver waits 3 times longer, Performance half as long, never under one '
    'minute; a time set to 0 turns that job off.')
assert APP_CADENCE.count(';') == 1 and APP_CADENCE.endswith('off.')
assert 'The profile scales these two times' in OLD_CADENCE
assert 'The profile is not edited per row.' in OLD_CADENCE
assert APP_CADENCE not in OLD_CADENCE
assert DESC_APP.startswith('Background work waits while the screen is locked.')
assert DESC_APP.endswith('with no switches.')
assert 'On Windows' not in DESC_APP
assert DESC_RULES_OLD.startswith(DESC_APP)
assert DESC_RULES_OLD.endswith('it does not report power state.')
assert DESC_PAUSED_OLD.startswith('While a rule applies')
assert GROUP_NEW.endswith('Pause background work</div>')
assert 'st ' not in GROUP_NEW and 'sbb-label' not in GROUP_NEW
assert PILL_PLANNED not in GROUP_NEW and PILL_BETA not in GROUP_NEW
assert SCREEN_ROW.count('class="srow"') == 1
assert PAUSED_SCREEN_ROW.count('Paused now') == 1
assert 'tgl' not in PAUSED_SCREEN_ROW and 'Resumes' not in PAUSED_SCREEN_ROW
assert BATTERY_ROW.endswith('</div></div>') and 'tgl' not in BATTERY_ROW
assert LOW_ROW.endswith('</div></div>') and 'tgl' not in LOW_ROW
assert NEEDS_NOTE.endswith('Needs the desktop app</p>')
assert 'tgl' not in RULES_CHUNK_NEW
assert 'tgl' not in PAUSED_CHUNK_NEW
assert 'Resumes' not in PAUSED_CHUNK_NEW
assert 'srow' not in UNAVAILABLE_CHUNK_NEW
assert 'tgl' not in UNAVAILABLE_CHUNK_NEW
assert 'banner' not in UNAVAILABLE_CHUNK_NEW
assert BANNER_NEW.count('role="status"') == 1
assert BANNER_NEW.count('#i-info') == 1 and '#i-pause' not in BANNER_NEW
assert SEGX_SAVER.count('<span class="on">Saver</span>') == 1
assert 'macOS only' in RULES_TAIL and 'macOS only' in FRAME_RULES
assert 'No real lock screen or battery was observed.' in CAP_RULES
assert CAP_RULES.endswith(PASS239)
assert CAP_RULES.count('Built') == 0 and CAP_RULES.count('Planned') == 0
assert 'The same state in Maintenance ' + ANGLE + ' Diagnostics is not built (Planned).' in CAP_PAUSED
assert NO_REAL_BATTERY in CAP_PAUSED
assert 'built this sprint' not in CAP_PAUSED
assert CAP_PAUSED.count('Planned') == 1
assert CAP_UNAVAILABLE.startswith(BETA_UNAVAILABLE)
assert 'no rows, no pill and no banner' in UNAVAILABLE_BODY
assert 'three switches' not in CAP_UNAVAILABLE
assert STALE_BUILT.startswith('Not in the app yet, and Engineering 1 builds it')
assert STALE_BUILT.endswith('(parity K26).')
assert PROFILE_NEW.startswith('Built in app pull requests #2030 and #2144:')
assert PROFILE_NEW.endswith('read by the service.')
assert PROFILE_NEW.count('pb-k26-') == 4
assert PAUSE_WEB_OLD.endswith('this is how the page will say it.')
assert DIAG_OLD.startswith('The same state shows in Maintenance ')
assert len(PIN.encode('utf-8')) == 36, len(PIN.encode('utf-8'))
assert len(PIN_SENTENCE.encode('utf-8')) == 38, len(PIN_SENTENCE.encode('utf-8'))


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
READ3 = CREW
assert os.path.realpath(READ1) != os.path.realpath(READ2), (
    'page 1 and page 2 are the same path')
assert os.path.realpath(READ1) != os.path.realpath(READ3), (
    'page 1 and crew are the same path')
assert os.path.realpath(READ2) != os.path.realpath(READ3), (
    'page 2 and crew are the same path')
assert os.path.exists(READ1), READ1
assert os.path.exists(READ2), READ2
assert os.path.exists(READ3), READ3
if DRY:
    WRITE1 = None
else:
    WRITE1 = READ1
assert WRITE1 is None or os.path.realpath(WRITE1) == os.path.realpath(READ1)


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), (
        path, os.path.getsize(path), len(data))


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def blen(text):
    return len(text.encode('utf-8'))


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (
        what or old[:120], n)
    out = s.replace(old, new, 1)
    assert out != s, what or old[:120]
    return out


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
            'link', 'meta', 'param', 'source', 'track', 'wbr'}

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


def id_attributes(text):
    return re.findall(r'\bid="([^"]+)"', text)


def duplicate_ids(text):
    seen, dups = set(), {}
    for value in id_attributes(text):
        if value in seen:
            dups[value] = dups.get(value, 1) + 1
        else:
            seen.add(value)
    return dups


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
    assert sec[h2_end:h2_end + 3] == '<p>', (
        sid, 'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + len('<p>'):p_end]
    assert cap, (sid, 'empty caption')
    return h2_end, p_end, cap


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


def add_pin(cap, sid):
    assert cap.count(PIN) == 0, (sid, 'pin already in the caption')
    if cap.endswith(' '):
        print('%s: trimming one trailing caption space before the pin' % sid)
        cap = cap[:-1]
    assert not cap.endswith(' '), (sid, 'caption still ends with a space')
    out = cap + PIN_SENTENCE
    assert out.count(PIN) == 1, sid
    assert out.endswith(PIN_SENTENCE), sid
    return out


def first_word(cap):
    m = re.match(r'([A-Za-z]+)', cap)
    return m.group(1) if m else ''


def p1_label(sec, sid):
    m = re.search(r'<span class="sbb-label">([^<]*)</span>', sec)
    if not m or m.group(1) not in ('Planned', 'Beta'):
        return None
    return m.group(1)


def h2_of(sec):
    start = sec.index('<h2>')
    end = sec.index('</h2>') + len('</h2>')
    return sec[start:end]


def missing(page, sid, cap, what, wanted, found):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted: %s' % wanted)
    print('found: %d' % found if isinstance(found, int) else 'found: %s' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def require(text, old, page, sid, cap, what):
    n = text.count(old)
    if n != 1:
        missing(page, sid, cap, what, old, n)


def outside_chunks(text, pieces):
    spans = []
    for label, piece in pieces:
        assert piece, label
        assert text.count(piece) == 1, (label, 'piece count', text.count(piece))
        start = text.index(piece)
        spans.append((start, start + len(piece), label))
    spans.sort()
    out, previous = [], 0
    for start, end, label in spans:
        assert start >= previous, (label, 'overlapping allowed spans')
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


class PadText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        data = re.sub(r'\s+', ' ', data).strip()
        if data:
            self.parts.append(data)


def pad_text(sec):
    start = sec.index('<div class="pad"')
    end = sec.index('</main>', start)
    p = PadText()
    p.feed(sec[start:end])
    return re.sub(r'\s+', ' ', ' '.join(p.parts)).strip()


def page1_size_guard(size, where):
    """Print the page-1 byte size; warning above 16.5 MB, exit 1 at 16.6 MB."""
    print('page 1 size %s: %d bytes (hard limit: < %d; warning above %d)'
          % (where, size, PAGE1_SIZE_LIMIT, PAGE1_SIZE_WARN))
    if size > PAGE1_SIZE_WARN:
        print('WARNING: page 1 is above the %d-byte warning line (%d bytes)'
              % (PAGE1_SIZE_WARN, size))
    if size >= PAGE1_SIZE_LIMIT:
        print('page 1 is too large: %d bytes, hard limit is < %d bytes'
              % (size, PAGE1_SIZE_LIMIT))
        sys.exit(1)


def iter_sections(text):
    starts = [m.start() for m in re.finditer(r'<section id="[^"]+">', text)]
    ids = section_ids(text)
    assert len(starts) == len(ids), (len(starts), len(ids))
    ends = starts[1:] + [len(text)]
    for sid, start, end in zip(ids, starts, ends):
        yield sid, text[start:end]


def scan_other_frames(text, page, exclude):
    """Print other frames that still carry the stale pause text or switches."""
    hits = []
    for sid, sec in iter_sections(text):
        if sid in exclude:
            continue
        low = sec.lower()
        stale = 'pause rules' in low and 'built this sprint' in low
        switches = (
            'battery' in low
            and ('low power' in low or 'low-power' in low)
            and sec.count('class="tgl') >= 3
        )
        if stale or switches:
            hits.append((sid, stale, switches))
    if not hits:
        print('%s: no other frame says "pause rules ... built this sprint" or '
              'draws three battery/low-power switches' % page)
        return
    for sid, stale, switches in hits:
        print('%s: other frame %s still has %s; printed, not edited'
              % (page, sid,
                 ' and '.join(filter(None, (
                     'stale pause-rules text' if stale else '',
                     'three battery/low-power switches' if switches else '')))))


# ---------------------------------------------------------------------------
# Read all three artifacts.
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
with open(READ1, 'rb') as f:
    assert f.read() == page1_bytes, 'page 1 did not read back byte for byte'
page1_sha = sha256(page1_bytes)
page1_len = len(page1_bytes)

page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
with open(READ2, 'rb') as f:
    assert f.read() == page2_bytes, 'page 2 did not read back byte for byte'
page2_sha = sha256(page2_bytes)
page2_len = len(page2_bytes)

crew_before = read_text(READ3)
crew_bytes = crew_before.encode('utf-8')
with open(READ3, 'rb') as f:
    assert f.read() == crew_bytes, 'crew page did not read back byte for byte'
crew_sha = sha256(crew_bytes)
crew_len = len(crew_bytes)

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not page1_before.startswith('<!doctype html>'), (
    'page 1 must not carry a skeleton')
assert page2_before.startswith('<!doctype html>'), 'not page 2'
assert crew_before.startswith('<!doctype html>') or crew_before.startswith(
    '<title>'), 'not the crew page'

ids1_before = section_ids(page1_before)
ids2_before = section_ids(page2_before)
ids_crew_before = section_ids(crew_before)
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS, (
    'page 1 section ids are not unique')
assert len(ids2_before) == EXPECTED_P2_SECTIONS, len(ids2_before)
assert len(set(ids2_before)) == EXPECTED_P2_SECTIONS, (
    'page 2 section ids are not unique')
assert len(ids_crew_before) == EXPECTED_CREW_SECTIONS, len(ids_crew_before)
assert len(set(ids_crew_before)) == EXPECTED_CREW_SECTIONS, (
    'crew section ids are not unique')
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == EXPECTED_P2_SECTIONS
assert page2_before.count('</section>') == EXPECTED_P2_SECTIONS
assert crew_before.count('<section id=') == EXPECTED_CREW_SECTIONS
assert crew_before.count('<section') == crew_before.count('</section>')
assert imbalance(page1_before) == (0, 0), (
    'page 1 is unbalanced before the edit', imbalance(page1_before))
assert imbalance(page2_before) == (0, 0), (
    'page 2 is unbalanced before the edit', imbalance(page2_before))
crew_imbalance_before = imbalance(crew_before)
print('crew page pre-existing imbalance (literal text and existing markup): '
      '%r; the crew page is read and scanned only' % (crew_imbalance_before,))
page1_size_guard(page1_len, 'input')
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)

ids1_attrs_before = id_attributes(page1_before)
ids2_attrs_before = id_attributes(page2_before)
ids_crew_attrs_before = id_attributes(crew_before)
dups1_before = duplicate_ids(page1_before)
assert dups1_before == {'merge-strip-hint': 11, 'pf-plan': 12}, dups1_before
assert duplicate_ids(page2_before) == {}, duplicate_ids(page2_before)
assert duplicate_ids(crew_before) == {}, duplicate_ids(crew_before)
assert ids2_attrs_before == list(dict.fromkeys(ids2_attrs_before)), (
    'page 2 has a duplicate id before the edit')
assert ids_crew_attrs_before == list(dict.fromkeys(ids_crew_attrs_before)), (
    'crew page has a duplicate id before the edit')

for _sid in P1_IDS:
    assert ids1_before.count(_sid) == 1, _sid
    assert page1_before.count('id="%s"' % _sid) == 1, (_sid, 'id count')
    assert ids2_before.count(_sid) == 0, (_sid, 'target on page 2')

old1 = {sid: read_section(page1_before, sid) for sid in P1_IDS}
old_caps1 = {sid: caption_of(old1[sid], sid)[2] for sid in P1_IDS}

print('page 1 target frames found in engineer-designs.html: %s'
      % ', '.join(P1_IDS))
print('page 2 has no K26 target frame; it is read and checked only')


def p1_frame_done(sid):
    sec = old1[sid]
    cap = old_caps1[sid]
    if cap.count(PIN) != 1 or not cap.endswith(PIN_SENTENCE):
        return False
    if sec.count(PIN) != 1:
        return False
    if sid == 'pb-k26-profile':
        return (p1_label(sec, sid) == 'Beta'
                and PROFILE_NEW in cap
                and STALE_BUILT not in cap)
    if sid == 'pb-k26-cadence':
        return (p1_label(sec, sid) == 'Beta'
                and cap.startswith(BETA_CADENCE)
                and CAP_CADENCE_NEW in cap
                and APP_CADENCE in sec
                and CADENCE_NEW_P in sec
                and OLD_CADENCE not in sec
                and CADENCE_WEB not in cap
                and CADENCE_TAIL not in cap)
    if sid == 'pb-k26-pause-rules':
        return (p1_label(sec, sid) == 'Beta'
                and cap.startswith(BETA_RULES)
                and CAP_RULES in cap
                and RULES_CHUNK_NEW in sec
                and DESC_APP_P in sec
                and SCREEN_ROW in sec
                and RULES_CHUNK_OLD not in sec
                and GROUP_OLD_PLANNED not in sec
                and PILL_PLANNED not in sec)
    if sid == 'pb-k26-paused':
        return (p1_label(sec, sid) == 'Beta'
                and cap.startswith(BETA_PAUSED)
                and CAP_PAUSED in cap
                and BANNER_NEW in sec
                and SEGX_SAVER in sec
                and PAUSED_CHUNK_NEW in sec
                and PAUSED_CHUNK_OLD not in sec
                and BANNER_OLD not in sec
                and 'Resumes when' not in sec
                and 'Follows the system setting' not in sec)
    if sid == 'pb-k26-unavailable':
        return (p1_label(sec, sid) == 'Beta'
                and cap.startswith(BETA_UNAVAILABLE)
                and CAP_UNAVAILABLE in cap
                and UNAVAILABLE_CHUNK_NEW in sec
                and NEEDS_NOTE in sec
                and UNAVAILABLE_CHUNK_OLD not in sec
                and 'class="banner' not in sec
                and 'Paused now' not in sec)
    raise AssertionError(sid)


p1_done_flags = {sid: p1_frame_done(sid) for sid in P1_IDS}
p1_any = any(p1_done_flags.values())
p1_done = all(p1_done_flags.values())
APPLIED = p1_done

print('Pass 260 state: page 1 %d/%d applied'
      % (sum(p1_done_flags.values()), len(P1_IDS)))

if p1_any and not p1_done:
    _sid = next(s for s in P1_IDS if not p1_done_flags[s])
    missing('page 1', _sid, old_caps1[_sid],
            'all five frames old or all already applied',
            'fully old or fully applied', 0)

if APPLIED:
    assert page1_before.count(PIN) == len(P1_IDS), page1_before.count(PIN)
    assert page1_before.count(PIN_SENTENCE) == len(P1_IDS)
    assert page2_before.count(PIN) == 0
    assert crew_before.count(PIN) == 0
    for _sid in FLIP_IDS:
        assert p1_label(read_section(page1_before, _sid), _sid) == 'Beta', _sid
    assert p1_label(read_section(
        page1_before, 'pb-k26-profile'), 'pb-k26-profile') == 'Beta'
    assert page1_before.count(LABEL_PLANNED) == 313, (
        page1_before.count(LABEL_PLANNED))
    assert page1_before.count(LABEL_BETA) == 635, page1_before.count(LABEL_BETA)
    assert page1_before.count(' (Planned)<span class="sbb-label">') == 24
    assert page1_before.count(' (Planned)</h2>') == 90
    assert page1_before.count(PASS239) == 2, page1_before.count(PASS239)
    assert page1_before.count(STALE_BUILT) == 0
    assert page1_before.count(CADENCE_WEB) == 0
    assert page1_before.count(CADENCE_TAIL) == 0
    assert page1_before.count(PAUSE_WEB_OLD) == 0
    assert page1_before.count(DIAG_OLD) == 0
    assert page1_before.count(OLD_CADENCE) == 0
    assert page1_before.count('Resumes when') == 0
    assert page1_before.count('Follows the system setting') == 0
    assert page1_before.count(BETA_CADENCE) == 1
    assert page1_before.count(BETA_RULES) == 1
    assert page1_before.count(BETA_PAUSED) == 1
    assert page1_before.count(BETA_UNAVAILABLE) == 1
    assert page1_before.count(APP_CADENCE) == 1
    assert page1_before.count(DESC_APP) == 3
    assert page1_before.count(GROUP_NEW) == 3
    assert page1_before.count(SCREEN_ROW) == 1
    assert page1_before.count(PAUSED_SCREEN_ROW) == 1
    assert page1_before.count(BATTERY_ROW) == 1
    assert page1_before.count(LOW_ROW) == 1
    assert page1_before.count(NEEDS_NOTE) == 1
    assert page1_before.count(PROFILE_NEW) == 1
    assert page1_before.count(CAP_RULES) == 1
    assert page1_before.count(CAP_PAUSED) == 1
    assert page1_before.count(CAP_UNAVAILABLE) == 1
    assert page1_before.count(CAP_CADENCE_NEW) == 1
    assert page1_before.count('<b>On battery power</b>') == 1
    assert page1_before.count('<b>Low Power Mode</b>') == 1
    assert page1_before.count('<b>Screen locked</b>') == 2
    assert page1_before.count('Needs the desktop app') == 3
    assert page1_before.count('macOS only') == 3, page1_before.count('macOS only')
    assert page1_before.count(NO_REAL) == 1
    assert page1_before.count(NO_REAL_BATTERY) == 1
    assert page1_before.count(DIAG) == 1
    assert duplicate_ids(page1_before) == dups1_before
    assert duplicate_ids(page2_before) == {}
    assert duplicate_ids(crew_before) == {}
    assert imbalance(page1_before) == (0, 0)
    assert imbalance(page2_before) == (0, 0)
    assert imbalance(crew_before) == crew_imbalance_before
    assert sha256(page2_bytes) == page2_sha
    assert sha256(crew_bytes) == crew_sha
    _paused_sec = read_section(page1_before, 'pb-k26-paused')
    _paused_cap = caption_of(_paused_sec, 'pb-k26-paused')[2]
    assert _paused_cap == CAP_PAUSED + PIN_SENTENCE, _paused_cap
    print('already applied: page 1 carries the pass-260 edits; nothing written')
    print('changed page 1 ids already present: %s' % ', '.join(P1_IDS))
    print('labels already Beta: %s; pb-k26-profile label kept Beta'
          % ', '.join(FLIP_IDS))
    print('pin counts already present: page 1 %d, page 2 0, crew 0'
          % len(P1_IDS))
    print('page 1 bytes: %d' % page1_len)
    print('page 2 bytes: %d (unchanged; no pass-260 edit)' % page2_len)
    print('crew bytes: %d (read and scanned only)' % crew_len)
    print('page 1 sha256: %s' % sha256(page1_before))
    print('page 2 sha256: %s (unchanged)' % sha256(page2_before))
    print('crew sha256: %s (unchanged)' % sha256(crew_before))
    scan_other_frames(page1_before, 'engineer-designs.html', set(P1_IDS))
    scan_other_frames(crew_before, 'crew-designs.html', set())
    print('pb-k26-paused final caption: %s' % _paused_cap)
    print('pb-k26-paused final stage text: %s' % pad_text(_paused_sec))
    page1_size_guard(page1_len, 'already applied')
    sys.exit(0)

# ---------------------------------------------------------------------------
# Old state: exact preflight. Every target frame is read above; these checks
# print the caption and exit 1 if any exact string is not where it is expected.
assert page1_before.count(PIN) == 0, page1_before.count(PIN)
assert page2_before.count(PIN) == 0, page2_before.count(PIN)
assert crew_before.count(PIN) == 0, crew_before.count(PIN)
# The exact target strings are required per frame below, so a missing string
# prints that frame's caption instead of stopping on a bare count assert.


def preflight_p1(sid):
    sec = old1[sid]
    cap = old_caps1[sid]
    if sid == 'pb-k26-profile':
        if p1_label(sec, sid) != 'Beta':
            missing('page 1', sid, cap, 'Beta h2 label', 'Beta',
                    p1_label(sec, sid))
        require(cap, STALE_BUILT, 'page 1', sid, cap,
                'stale future-tense sentence')
        if cap.count(PROFILE_NEW):
            missing('page 1', sid, cap, 'built sentence before the edit', 0,
                    cap.count(PROFILE_NEW))
    elif sid == 'pb-k26-cadence':
        if p1_label(sec, sid) != 'Planned':
            missing('page 1', sid, cap, 'Planned h2 label', 'Planned',
                    p1_label(sec, sid))
        if not cap.startswith('Planned. '):
            missing('page 1', sid, cap, 'known caption opening', 'Planned. ',
                    cap[:40])
        require(cap, CADENCE_WEB, 'page 1', sid, cap,
                'stale web sentence')
        require(cap, CADENCE_TAIL, 'page 1', sid, cap,
                'stale not-in-the-app sentence')
        require(cap, PASS239, 'page 1', sid, cap, 'pass-239 pin')
        require(sec, OLD_CADENCE, 'page 1', sid, cap,
                'old cadence note text')
        require(sec, CADENCE_OLD_P, 'page 1', sid, cap,
                'old cadence note paragraph')
        if cap.count(BETA_CADENCE):
            missing('page 1', sid, cap, 'Beta opening before the edit', 0,
                    cap.count(BETA_CADENCE))
        if sec.count(APP_CADENCE):
            missing('page 1', sid, cap, 'app cadence sentence before the edit',
                    0, sec.count(APP_CADENCE))
    elif sid == 'pb-k26-pause-rules':
        if p1_label(sec, sid) != 'Planned':
            missing('page 1', sid, cap, 'Planned h2 label', 'Planned',
                    p1_label(sec, sid))
        if not cap.startswith('Planned. '):
            missing('page 1', sid, cap, 'known caption opening', 'Planned. ',
                    cap[:40])
        require(cap, RULES_HEAD, 'page 1', sid, cap,
                'pause-rules caption body head')
        require(cap, RULES_TAIL, 'page 1', sid, cap,
                'pause-rules caption body tail')
        require(cap, PAUSE_WEB_OLD, 'page 1', sid, cap,
                'stale web sentence')
        require(cap, BETA_STATUS, 'page 1', sid, cap,
                'Beta status sentence')
        require(cap, SAMPLE, 'page 1', sid, cap, 'sample sentence')
        require(cap, PASS239, 'page 1', sid, cap, 'pass-239 pin')
        require(sec, RULES_CHUNK_OLD, 'page 1', sid, cap,
                'old group, Planned pill and description')
        if cap.count(BETA_RULES):
            missing('page 1', sid, cap, 'Beta opening before the edit', 0,
                    cap.count(BETA_RULES))
        if sec.count(RULES_CHUNK_NEW):
            missing('page 1', sid, cap, 'new pause-rules chunk before the edit',
                    0, sec.count(RULES_CHUNK_NEW))
        if sec.count(GROUP_NEW):
            missing('page 1', sid, cap, 'group without a pill before the edit', 0,
                    sec.count(GROUP_NEW))
        if sec.count(SCREEN_ROW):
            missing('page 1', sid, cap, 'Screen locked row before the edit', 0,
                    sec.count(SCREEN_ROW))
    elif sid == 'pb-k26-paused':
        if p1_label(sec, sid) != 'Planned':
            missing('page 1', sid, cap, 'Planned h2 label', 'Planned',
                    p1_label(sec, sid))
        if not cap.startswith('Planned. '):
            missing('page 1', sid, cap, 'known caption opening', 'Planned. ',
                    cap[:40])
        require(cap, PAUSED_BODY, 'page 1', sid, cap,
                'paused caption opening body')
        require(cap, DIAG_OLD, 'page 1', sid, cap,
                'old Diagnostics sentence')
        require(cap, STALE_BUILT, 'page 1', sid, cap,
                'stale built-this-sprint paragraph')
        require(cap, SAMPLE, 'page 1', sid, cap, 'sample sentence')
        require(sec, BANNER_OLD, 'page 1', sid, cap, 'old pause banner')
        require(sec, SEGX_BALANCED, 'page 1', sid, cap,
                'Balanced activity profile before the edit')
        require(sec, PAUSED_CHUNK_OLD, 'page 1', sid, cap,
                'old pause group, description and three switch rows')
        if cap.count(BETA_PAUSED):
            missing('page 1', sid, cap, 'Beta opening before the edit', 0,
                    cap.count(BETA_PAUSED))
        if sec.count(BANNER_NEW):
            missing('page 1', sid, cap, 'info-icon banner before the edit', 0,
                    sec.count(BANNER_NEW))
        if sec.count(SEGX_SAVER):
            missing('page 1', sid, cap, 'Saver selection before the edit', 0,
                    sec.count(SEGX_SAVER))
        if sec.count(PAUSED_CHUNK_NEW):
            missing('page 1', sid, cap, 'new paused chunk before the edit', 0,
                    sec.count(PAUSED_CHUNK_NEW))
    elif sid == 'pb-k26-unavailable':
        if p1_label(sec, sid) != 'Planned':
            missing('page 1', sid, cap, 'Planned h2 label', 'Planned',
                    p1_label(sec, sid))
        if not cap.startswith('Planned. '):
            missing('page 1', sid, cap, 'known caption opening', 'Planned. ',
                    cap[:40])
        require(cap, 'A web page cannot see the lock screen or the battery',
                'page 1', sid, cap, 'old browser-tab caption opening')
        require(cap, STALE_BUILT, 'page 1', sid, cap,
                'stale built-this-sprint paragraph')
        require(cap, SAMPLE, 'page 1', sid, cap, 'sample sentence')
        require(sec, UNAVAILABLE_CHUNK_OLD, 'page 1', sid, cap,
                'old group, description and three disabled rows')
        if cap.count(BETA_UNAVAILABLE):
            missing('page 1', sid, cap, 'Beta opening before the edit', 0,
                    cap.count(BETA_UNAVAILABLE))
        if sec.count(UNAVAILABLE_CHUNK_NEW):
            missing('page 1', sid, cap, 'new unavailable chunk before the edit',
                    0, sec.count(UNAVAILABLE_CHUNK_NEW))
        if sec.count(NEEDS_NOTE):
            missing('page 1', sid, cap, 'Needs the desktop app line before the '
                    'edit', 0, sec.count(NEEDS_NOTE))
        if 'class="banner' in sec:
            missing('page 1', sid, cap, 'banner before the edit', 0,
                    sec.count('class="banner'))
    else:
        raise AssertionError(sid)
    if cap.count(PIN) or sec.count(PIN):
        missing('page 1', sid, cap, 'pass-260 pin before the edit', 0,
                sec.count(PIN))
    return cap


for _sid in P1_IDS:
    preflight_p1(_sid)

assert page1_before.count(LABEL_PLANNED) == 317, (
    page1_before.count(LABEL_PLANNED))
assert page1_before.count(LABEL_BETA) == 631, page1_before.count(LABEL_BETA)
assert page1_before.count(' (Planned)<span class="sbb-label">') == 24
assert page1_before.count(' (Planned)</h2>') == 90

# ---------------------------------------------------------------------------
# Page 1 edits.
new1 = {}
new_caps1 = {}
for _sid in P1_IDS:
    _sec = old1[_sid]
    _cap = old_caps1[_sid]
    if _sid == 'pb-k26-profile':
        _new_sec = _sec
        _new_cap = sub1(_cap, STALE_BUILT, PROFILE_NEW,
                        'pb-k26-profile stale future-tense sentence')
        _new_cap = sub1(_new_cap, 'pause rules, which are built this sprint',
                        'pause rules, which are now built',
                        'pb-k26-profile present-tense clause')
    elif _sid == 'pb-k26-cadence':
        _new_sec = sub1(_sec, LABEL_PLANNED, LABEL_BETA,
                        'pb-k26-cadence h2 label')
        _new_sec = sub1(_new_sec, CADENCE_OLD_P, CADENCE_NEW_P,
                        'pb-k26-cadence quiet line')
        _new_cap = CAP_CADENCE_NEW
    elif _sid == 'pb-k26-pause-rules':
        _new_sec = sub1(_sec, LABEL_PLANNED, LABEL_BETA,
                        'pb-k26-pause-rules h2 label')
        _new_sec = sub1(_new_sec, RULES_CHUNK_OLD, RULES_CHUNK_NEW,
                        'pb-k26-pause-rules group, description and row')
        _new_cap = CAP_RULES
    elif _sid == 'pb-k26-paused':
        _new_sec = sub1(_sec, LABEL_PLANNED, LABEL_BETA,
                        'pb-k26-paused h2 label')
        _new_sec = sub1(_new_sec, BANNER_OLD, BANNER_NEW,
                        'pb-k26-paused banner icon')
        _new_sec = sub1(_new_sec, SEGX_BALANCED, SEGX_SAVER,
                        'pb-k26-paused activity profile')
        _new_sec = sub1(_new_sec, PAUSED_CHUNK_OLD, PAUSED_CHUNK_NEW,
                        'pb-k26-paused group, description and rows')
        _new_cap = CAP_PAUSED
    elif _sid == 'pb-k26-unavailable':
        _new_sec = sub1(_sec, LABEL_PLANNED, LABEL_BETA,
                        'pb-k26-unavailable h2 label')
        _new_sec = sub1(_new_sec, UNAVAILABLE_CHUNK_OLD,
                        UNAVAILABLE_CHUNK_NEW,
                        'pb-k26-unavailable group, description and note')
        _new_cap = CAP_UNAVAILABLE
    else:
        raise AssertionError(_sid)
    _new_cap = add_pin(_new_cap, _sid)
    _new_sec = set_caption(_new_sec, _sid, _cap, _new_cap)
    assert imbalance(_new_sec) == (0, 0), (
        _sid, 'edited page-1 section is unbalanced', imbalance(_new_sec))
    assert _new_sec.count(PIN) == 1, (_sid, 'pin count')
    assert _new_cap.endswith(PIN_SENTENCE), _sid
    new1[_sid] = _new_sec
    new_caps1[_sid] = _new_cap
    print('page 1 %s: %d -> %d bytes (label and stage/caption edited, pin '
          'appended)' % (_sid, blen(old1[_sid]), blen(_new_sec)))

# ---------------------------------------------------------------------------
# Assemble and verify page 1.
page1_after = page1_before
for _sid in P1_IDS:
    page1_after = sub1(page1_after, old1[_sid], new1[_sid],
                       'page 1 ' + _sid)
assert page1_after != page1_before
assert section_ids(page1_after) == ids1_before, (
    'page 1 section ids or order changed')
assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
assert id_attributes(page1_after) == ids1_attrs_before, (
    'page 1 id attributes changed or duplicated')
assert duplicate_ids(page1_after) == dups1_before, (
    'page 1 duplicate id attributes changed')
assert imbalance(page1_after) == (0, 0), (
    'page 1 is unbalanced after the edit', imbalance(page1_after))

_p1_pieces = [('page 1 ' + sid, new1[sid]) for sid in P1_IDS]
_p1_old_pieces = [('page 1 ' + sid, old1[sid]) for sid in P1_IDS]
assert outside_chunks(page1_after, _p1_pieces) == outside_chunks(
    page1_before, _p1_old_pieces), (
    'page 1 bytes outside the target sections changed')
_reverted1 = page1_after
for _sid in reversed(P1_IDS):
    _reverted1 = sub1(_reverted1, new1[_sid], old1[_sid],
                      'reverse page 1 ' + _sid)
assert _reverted1 == page1_before, (
    'page 1 changed outside the target sections')
assert page1_before.count('\n') == page1_after.count('\n'), (
    'page 1 newline count changed')
assert page1_before.count('\r') == page1_after.count('\r'), (
    'page 1 carriage-return count changed')
assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
    'page 1 trailing newline changed')

# Page 2 is not edited: prove it byte for byte.
assert page2_before.count(PIN) == 0
assert imbalance(page2_before) == (0, 0)
assert duplicate_ids(page2_before) == {}

# Crew is not edited: prove it byte for byte and scan it.
assert crew_before.count(PIN) == 0
assert imbalance(crew_before) == crew_imbalance_before
assert duplicate_ids(crew_before) == {}

# ---------------------------------------------------------------------------
# Exact content counts after the edits.
assert page1_after.count(PIN) == len(P1_IDS), page1_after.count(PIN)
assert page1_after.count(PIN_SENTENCE) == len(P1_IDS)
assert page2_before.count(PIN) == 0
assert crew_before.count(PIN) == 0
assert page1_after.count(PASS239) == 2, page1_after.count(PASS239)
assert page1_after.count(LABEL_PLANNED) == 313, (
    page1_after.count(LABEL_PLANNED))
assert page1_after.count(LABEL_BETA) == 635, page1_after.count(LABEL_BETA)
assert page1_after.count(' (Planned)<span class="sbb-label">') == 24
assert page1_after.count(' (Planned)</h2>') == 90
assert page1_after.count(STALE_BUILT) == 0
assert page1_after.count(CADENCE_WEB) == 0
assert page1_after.count(CADENCE_TAIL) == 0
assert page1_after.count(PAUSE_WEB_OLD) == 0
assert page1_after.count(DIAG_OLD) == 0
assert page1_after.count(OLD_CADENCE) == 0
assert page1_after.count('Resumes when') == 0
assert page1_after.count('Follows the system setting') == 0
assert page1_after.count(GROUP_OLD_PLANNED) == 0
assert page1_after.count(GROUP_OLD_BETA) == 0
assert page1_after.count(DESC_RULES_OLD_P) == 0
assert page1_after.count(DESC_PAUSED_OLD_P) == 0
assert page1_after.count(BANNER_OLD) == 0
assert page1_after.count(ROW_OLD_SCREEN) == 0
assert page1_after.count(ROW_OLD_BATTERY) == 0
assert page1_after.count(ROW_OLD_LOW) == 0
assert page1_after.count(ROW_OLD_DISABLED_SCREEN) == 0
assert page1_after.count(ROW_OLD_DISABLED_BATTERY) == 0
assert page1_after.count(ROW_OLD_DISABLED_LOW) == 0
assert page1_after.count(BETA_CADENCE) == 1
assert page1_after.count(BETA_RULES) == 1
assert page1_after.count(BETA_PAUSED) == 1
assert page1_after.count(BETA_UNAVAILABLE) == 1
assert page1_after.count(CAP_CADENCE_NEW) == 1
assert page1_after.count(CAP_RULES) == 1
assert page1_after.count(CAP_PAUSED) == 1
assert page1_after.count(CAP_UNAVAILABLE) == 1
assert page1_after.count(APP_CADENCE) == 1
assert page1_after.count(DESC_APP) == 3
assert page1_after.count(GROUP_NEW) == 3
assert page1_after.count(SCREEN_ROW) == 1
assert page1_after.count(PAUSED_SCREEN_ROW) == 1
assert page1_after.count(BATTERY_ROW) == 1
assert page1_after.count(LOW_ROW) == 1
assert page1_after.count(NEEDS_NOTE) == 1
assert page1_after.count(PROFILE_NEW) == 1
assert page1_after.count('<b>Screen locked</b>') == 2
assert page1_after.count('<b>On battery power</b>') == 1
assert page1_after.count('<b>Low Power Mode</b>') == 1
assert page1_after.count('Needs the desktop app') == 3
assert page1_after.count('macOS only') == 3, page1_after.count('macOS only')
assert page1_after.count(NO_REAL) == 1
assert page1_after.count(NO_REAL_BATTERY) == 1
assert page1_after.count(DIAG) == 1
assert page1_after.count(BANNER_NEW) == 1
assert page1_after.count(SEGX_SAVER) == 1
assert page1_after.count('<span class="st planned">Planned</span>') == (
    page1_before.count('<span class="st planned">Planned</span>') - 1)
assert page1_after.count(PILL_BETA) == page1_before.count(PILL_BETA) - 2

for _sid in P1_IDS:
    _sec = read_section(page1_after, _sid)
    _cap = caption_of(_sec, _sid)[2]
    assert _cap.count(PIN) == 1, _sid
    assert _cap.endswith(PIN_SENTENCE), _sid
    assert _cap == new_caps1[_sid], (_sid, 'caption differs from new_caps1')
    assert p1_label(_sec, _sid) == 'Beta', _sid
    if _sid == 'pb-k26-profile':
        assert STALE_BUILT not in _cap and PROFILE_NEW in _cap
    elif _sid == 'pb-k26-cadence':
        assert _cap.startswith(BETA_CADENCE)
        assert APP_CADENCE in _sec and OLD_CADENCE not in _sec
        assert 'Planned' not in _cap
    elif _sid == 'pb-k26-pause-rules':
        assert _cap.startswith(BETA_RULES)
        assert RULES_CHUNK_NEW in _sec
        assert SCREEN_ROW in _sec
        _rules_group = _sec[_sec.index(GROUP_NEW):
                            _sec.index(CHECK_ROW_OPEN)]
        assert _rules_group.count('<b>Screen locked</b>') == 1
        assert '<b>On battery power</b>' not in _rules_group
        assert '<b>Low Power Mode</b>' not in _rules_group
        assert 'class="tgl' not in _rules_group
        assert PILL_PLANNED not in _sec
    elif _sid == 'pb-k26-paused':
        assert _cap.startswith(BETA_PAUSED)
        assert CAP_PAUSED == _cap[:-len(PIN_SENTENCE)]
        assert BANNER_NEW in _sec and SEGX_SAVER in _sec
        assert PAUSED_CHUNK_NEW in _sec
        assert 'Resumes' not in _sec
        assert 'st beta' not in _sec[_sec.index(GROUP_NEW):
                                     _sec.index(CHECK_ROW_OPEN)]
        assert 'class="tgl' not in _sec[_sec.index(GROUP_NEW):
                                        _sec.index(CHECK_ROW_OPEN)]
    elif _sid == 'pb-k26-unavailable':
        assert _cap.startswith(BETA_UNAVAILABLE)
        assert UNAVAILABLE_CHUNK_NEW in _sec
        assert _sec.count(NEEDS_NOTE) == 1
        _group = _sec[_sec.index(GROUP_NEW):_sec.index(CHECK_ROW_OPEN)]
        assert '<div class="srow"' not in _group
        assert 'class="banner' not in _sec
        assert 'Paused now' not in _sec
        assert 'st beta' not in _group

assert duplicate_ids(page1_after) == dups1_before
assert duplicate_ids(page2_before) == {}
assert duplicate_ids(crew_before) == {}

page1_after_bytes = page1_after.encode('utf-8')
page1_after_len = len(page1_after_bytes)
page1_delta = page1_after_len - page1_len
assert page1_delta == sum(
    blen(new1[_sid]) - blen(old1[_sid]) for _sid in P1_IDS), page1_delta
page1_size_guard(page1_after_len, 'in memory before write')
page1_after_sha = sha256(page1_after_bytes)

# ---------------------------------------------------------------------------
# Report before writing (the dry run uses the same numbers).
print()
print('changed page 1 frames: %s' % ', '.join(P1_IDS))
print('labels flipped: %s; pb-k26-profile label kept Beta'
      % ', '.join(FLIP_IDS))
print('exact stage replacements: cadence 1; pause-rules 2 (group+description, '
      'Screen locked row); paused 4 (banner, Saver, group+description, three '
      'rows); unavailable 3 (group, description, Needs the desktop app)')
print('exact caption replacements: profile 1 sentence; cadence opening plus '
      'two stale sentences; pause-rules rewritten; paused rewritten; '
      'unavailable rewritten')
print('removed stale future-tense paragraphs (profile, paused, unavailable): '
      '3; cadence web sentence 1; cadence web-half tail 1; pause-rules web '
      'sentence 1; old Diagnostics sentence 1')
print('pass-260 pins: page 1 %d, page 2 0, crew 0' % len(P1_IDS))
print('page 1 target frame sizes: %s'
      % '; '.join('%s %d -> %d' % (_sid, blen(old1[_sid]),
                                   blen(new1[_sid])) for _sid in P1_IDS))
print('page 1 bytes: %d -> %d (%+d), hard limit %d, warning above %d'
      % (page1_len, page1_after_len, page1_delta, PAGE1_SIZE_LIMIT,
         PAGE1_SIZE_WARN))
print('page 2 bytes: %d (unchanged; no pass-260 edit)' % page2_len)
print('crew bytes: %d (read and scanned only)' % crew_len)
print('page 1 sha256: %s -> %s' % (page1_sha, page1_after_sha))
print('page 2 sha256: %s (unchanged)' % page2_sha)
print('crew sha256: %s (unchanged)' % crew_sha)
print('counts asserted: page 1 sections %d; page 2 sections %d; crew sections '
      '%d; target frames %d; label flips %d; pins %d; planned labels 317 -> '
      '313; beta labels 631 -> 635; pass-239 pins %d -> %d; paused rows 3; '
      'unavailable pause rows 0; duplicate ids page 1 %s, page 2 %s, crew %s'
      % (EXPECTED_P1_SECTIONS, EXPECTED_P2_SECTIONS, EXPECTED_CREW_SECTIONS,
         len(P1_IDS), len(FLIP_IDS), len(P1_IDS),
         page1_before.count(PASS239), page1_after.count(PASS239),
         dups1_before, duplicate_ids(page2_before), duplicate_ids(crew_before)))
print('unmatched exact strings: none')

scan_other_frames(page1_after, 'engineer-designs.html', set(P1_IDS))
scan_other_frames(crew_before, 'crew-designs.html', set())

_paused_sec = read_section(page1_after, 'pb-k26-paused')
print('pb-k26-paused final caption: %s' % new_caps1['pb-k26-paused'])
print('pb-k26-paused final stage text: %s' % pad_text(_paused_sec))

# ---------------------------------------------------------------------------
# Write, or prove nothing moved on a dry run.
if DRY:
    print('dry run: nothing written')
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a dry run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a dry run'
    with open(READ3, 'rb') as f:
        assert f.read() == crew_bytes, 'crew page changed on a dry run'
    page1_size_guard(page1_after_len, 'dry run (not written)')
else:
    write_text(WRITE1, page1_after)
    _written_size = os.path.getsize(WRITE1)
    assert _written_size == page1_after_len, (_written_size, page1_after_len)
    page1_size_guard(_written_size, 'after write')
    print('page 1 updated: %s' % WRITE1)
    print('page 2 not written: %s' % READ2)
    print('crew page not written: %s' % READ3)
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed although not edited'
    with open(READ3, 'rb') as f:
        assert f.read() == crew_bytes, 'crew page changed although not edited'
    assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
    assert sha256(open(READ2, 'rb').read()) == page2_sha
    assert sha256(open(READ3, 'rb').read()) == crew_sha
    print('page 1 size on disk: %d bytes' % os.path.getsize(WRITE1))
    print('page 2 size on disk: %d bytes' % os.path.getsize(READ2))
    print('crew size on disk: %d bytes' % os.path.getsize(READ3))
    print('second run: all five captions will print "already applied" and '
          'write nothing')
