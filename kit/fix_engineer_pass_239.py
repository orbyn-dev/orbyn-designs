#!/usr/bin/env python3
"""Engineer, pass 239: background work pauses by fixed rules and the profile scales the
two intervals (page 1); the dashboard's project menu counts (crew).

Page 1 (artifacts/engineer-designs.html) is patched in place, inside two sections:

  pb-k26-pause-rules  (Planned, label unchanged) the group heading's Beta pill becomes
                      Planned, using the page's existing
                      <span class="st planned">Planned</span> markup. The intro
                      paragraph and the three switch rows (screen locked, on battery,
                      low-power mode) become one paragraph with the fixed rules:
                      locked every profile, Saver also on battery and Low Power Mode,
                      no switches, Windows reporting no power state. Check providers
                      for updates and Keep the computer awake stay. The caption's
                      opening is rewritten, the stale (parity K26) sentence is replaced
                      with the web half, and the caption gains the pin.
  pb-k26-cadence      (Planned, label unchanged) the "Cadence per profile" heading, its
                      intro and the whole three-row table become the two interval rows
                      copied from pb-k26-pause-rules (Git fetch 5 minutes, Provider
                      health 10 minutes), then one note on how the profile scales them.
                      The caption's opening is rewritten, the stale (parity K26)
                      sentence is replaced with the web half, and the caption gains the
                      pin.

Crew (artifacts/crew-designs.html), inside one section:

  dash-filters        the caption's project-menu sentence is replaced (a count beside
                      the name, no count for a project the read has no row for or a
                      count that fails, one muted line for a truncated answer; built,
                      pull request #2022) and the pin is appended. The stage is not
                      changed, and a missing exact string prints the caption and exits
                      1 without writing.

The pin "Pass 239 (app origin/main bf6c67c97)" is the trailing sentence of the three
captions: twice on page 1 (once per section) and once in crew-designs. A second run
prints "already applied" and writes nothing. Every change is an exact string
replacement inside the three sections: all bytes outside them, and every newline, stay
unchanged. Page 1 is asserted to grow by less than 2,000 bytes and crew-designs by
less than 1,000 bytes.

--out-page1 PATH and --out-crew PATH read and write those copies instead of the
artifacts; passing both leaves the artifacts untouched. --dry-run exercises every
assertion and writes nothing at all.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE1 = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
CREW = os.path.join(ROOT, 'artifacts', 'crew-designs.html')

PIN = 'Pass 239 (app origin/main bf6c67c97)'
PAUSE = 'pb-k26-pause-rules'
CADENCE = 'pb-k26-cadence'
DASH = 'dash-filters'
PAGE1_SECTIONS = (PAUSE, CADENCE)
CREW_SECTIONS = (DASH,)
EXPECTED_PAGE1_SECTIONS = 1733
EXPECTED_CREW_SECTIONS = 660
PAGE1_GROWTH_LIMIT = 2000
CREW_GROWTH_LIMIT = 1000
PAGE1_LIMIT = 16_777_216
CREW_LIMIT = 8_388_608

LABEL_PLANNED = '<span class="sbb-label">Planned</span>'
LABEL_BETA = '<span class="sbb-label">Beta</span>'
PILL_BETA = '<span class="st beta"><i class="sd"></i>Beta</span>'
# The exact markup of a Planned pill already on page 1 (94 of them before this pass).
PILL_PLANNED = '<span class="st planned">Planned</span>'

INTRO_STYLE = 'margin:0 0 6px;font-size:12.5px;max-width:560px;line-height:1.5'
GROUP = ('<div class="grp" style="padding:18px 0 4px;display:flex;align-items:center;'
         'gap:8px">')

PAUSE_INTRO_OLD = ('<p class="t3" style="' + INTRO_STYLE + '">While a rule applies, git '
                   'fetches, provider checks and update checks wait. Running threads keep '
                   'running.</p>')
ROW_SCREEN = ('<div class="srow"><div class="lab2"><b>When the screen is locked</b>'
              '<small>Resumes when you unlock</small></div><span class="tgl on"></span>'
              '</div>')
ROW_BATTERY = ('<div class="srow"><div class="lab2"><b>On battery</b>'
               '<small>Resumes when the computer is plugged in</small></div>'
               '<span class="tgl"></span></div>')
ROW_LOW = ('<div class="srow"><div class="lab2"><b>In low-power mode</b>'
           '<small>Follows the system setting</small></div><span class="tgl on"></span>'
           '</div>')
PAUSE_TEXT = ('Background work waits while the screen is locked. Saver also waits on '
              'battery power or Low Power Mode. Running threads keep running. These rules '
              'are fixed by the profile, with no switches. On Windows nothing waits yet: '
              'it does not report power state.')
PAUSE_INTRO_NEW = '<p class="t3" style="' + INTRO_STYLE + '">' + PAUSE_TEXT + '</p>'
PAUSE_CHUNK_OLD = PAUSE_INTRO_OLD + ROW_SCREEN + ROW_BATTERY + ROW_LOW
PAUSE_CHUNK_NEW = PAUSE_INTRO_NEW

GIT_ROW = ('<div class="srow"><div class="lab2"><b>Git fetch interval</b>'
           '<small>Background git fetch period</small></div><span class="numin">'
           '<span class="box">5</span><span class="t3">minutes</span></span></div>')
PROVIDER_ROW = ('<div class="srow"><div class="lab2"><b>Provider health interval</b>'
                '<small>How often providers are checked</small></div><span class="numin">'
                '<span class="box">10</span><span class="t3">minutes</span></span></div>')
CHECK_ROW = ('<div class="srow"><div class="lab2"><b>Check providers for updates</b>'
             '</div><span class="tgl on"></span></div>')
AWAKE_ROW = ('<div class="srow"><div class="lab2"><b>Keep the computer awake during runs'
             '</b><small>Desktop app. The display can still sleep.</small></div>'
             '<span class="tgl on"></span></div>')

CADENCE_GROUP_OLD = GROUP + 'Cadence per profile' + PILL_BETA + '</div>'
CADENCE_INTRO_OLD = ('<p class="t3" style="' + INTRO_STYLE + '">Each profile keeps its own '
                     'times. Choosing a profile above switches all three at once; a time '
                     'you change here belongs to that profile only.</p>')
CADENCE_TABLE_OLD = (
    '<div class="tbl"><div class="tr h" style="grid-template-columns:minmax(0,1fr) 150px '
    '170px"><span>Profile</span><span>Git fetch</span><span>Provider health</span></div>'
    '<div class="tr" style="grid-template-columns:minmax(0,1fr) 150px 170px">'
    '<span style="display:flex;align-items:center;gap:8px"><b style="font-weight:500">'
    'Balanced</b><span class="st beta"><i class="sd"></i>In use</span></span><span>'
    '<span class="numin"><span class="box">5</span><span class="t3">min</span></span>'
    '</span><span><span class="numin"><span class="box">10</span><span class="t3">min'
    '</span></span></span></div><div class="tr" style="grid-template-columns:'
    'minmax(0,1fr) 150px 170px"><span style="display:flex;align-items:center;gap:8px">'
    '<b style="font-weight:500">Saver</b></span><span><span class="numin">'
    '<span class="box">15</span><span class="t3">min</span></span></span><span>'
    '<span class="numin"><span class="box">30</span><span class="t3">min</span></span>'
    '</span></div><div class="tr" style="grid-template-columns:minmax(0,1fr) 150px 170px">'
    '<span style="display:flex;align-items:center;gap:8px"><b style="font-weight:500">'
    'Performance</b></span><span><span class="numin"><span class="box">1</span>'
    '<span class="t3">min</span></span></span><span><span class="numin">'
    '<span class="box">2</span><span class="t3">min</span></span></span></div></div>'
)
CADENCE_NOTE_TEXT = ('The profile scales these two times: Saver waits 3 times longer, '
                     'Performance half as long, never under one minute. A time set to 0 '
                     'turns that job off. The profile is not edited per row.')
CADENCE_NOTE = '<p class="t3" style="' + INTRO_STYLE + '">' + CADENCE_NOTE_TEXT + '</p>'
CADENCE_CHUNK_OLD = CADENCE_GROUP_OLD + CADENCE_INTRO_OLD + CADENCE_TABLE_OLD
CADENCE_CHUNK_NEW = GIT_ROW + PROVIDER_ROW + CADENCE_NOTE

BETA_SENTENCE = ('Beta: the Activity profile choice and the two intervals are in the app.')
STALE_TAIL = ('Not in the app yet, and Engineering 1 builds it this sprint: a cadence of '
              'its own for each profile, and the pause rules (screen locked, on battery, '
              'low-power mode); the profile and interval values are stored with nothing '
              'reading them yet and there is no pause behaviour (parity K26).')
PAUSE_PREFIX_OLD = ('Planned. Three switches say when background work waits: the screen '
                    'is locked, the computer runs on battery, or the system is in '
                    'low-power mode. They are independent, and any one that applies '
                    'pauses the work. Running threads keep running. The pause rules are '
                    'not in the app: nothing reads the lock, battery or low-power state '
                    'yet.')
PAUSE_PREFIX_NEW = ('Planned. The app’s background work now pauses by fixed rules (built '
                    'in the service, pull request #2030): while the screen is locked for '
                    'every profile, and on battery power or Low Power Mode for Saver. '
                    'There are no switches. The web settings page does not show this yet, '
                    'so this is how the page will say it. Running threads keep running. '
                    'macOS only; Windows reports no power state.')
PAUSE_TAIL_NEW = ('Not in the app yet: the page showing the pause (the web half of K26).')
CADENCE_PREFIX_OLD = ('Planned. The two intervals become a table with one row per '
                      'profile: the git fetch period and the provider health period each '
                      'profile uses. The profile in use is marked; the rest are editable '
                      'without switching to them. The app stores one pair of intervals '
                      'today and nothing reads the profile, so this is new work.')
CADENCE_PREFIX_NEW = ('Planned. The profile scales the two intervals instead of keeping '
                      'a table of its own (built in the service, pull request #2030): '
                      'Saver 3 times longer, Performance half as long, never under one '
                      'minute, and a stored 0 turns the job off. The web settings page '
                      'does not state this yet; this is how it will.')
CADENCE_TAIL_NEW = ('Not in the app yet: saying this on the page (the web half of K26).')
SAMPLE = 'Sample: the minutes are examples.'

CREW_OLD = ('each with its merge count (a repo with none says 0 merges and opens the '
            'empty page), and All projects.')
CREW_NEW = ('each with its merge count beside the name (a project the count read has no '
            'row for shows no count, All projects shows none, a count that fails to load '
            'draws no count and no error, and a truncated answer adds one muted line '
            'under the list; built, pull request #2022), and All projects.')

# Sanity checks on the strings built above. No replacement may carry a newline, and the
# two captions must reach the same sentence the page keeps between their opening and
# their new tail.
assert '\n' not in ''.join(str(x) for x in (
    PIN, PAUSE_TEXT, GIT_ROW, PROVIDER_ROW, CADENCE_NOTE_TEXT, BETA_SENTENCE,
    STALE_TAIL, PAUSE_PREFIX_OLD, PAUSE_PREFIX_NEW, PAUSE_TAIL_NEW,
    CADENCE_PREFIX_OLD, CADENCE_PREFIX_NEW, CADENCE_TAIL_NEW, SAMPLE, CREW_OLD,
    CREW_NEW))
assert PIN.count('Pass 239') == 1 and PIN.endswith('bf6c67c97)')
assert '#2030' in PAUSE_PREFIX_NEW and '#2030' in CADENCE_PREFIX_NEW
assert '#2022' in CREW_NEW
assert 'K26' in PAUSE_TAIL_NEW and 'K26' in CADENCE_TAIL_NEW
assert '3 times longer' in CADENCE_NOTE_TEXT and 'stored 0' in CADENCE_PREFIX_NEW
assert PAUSE_PREFIX_NEW.startswith('Planned. ') and '(app origin/main' not in PAUSE_PREFIX_NEW
assert CADENCE_PREFIX_NEW.startswith('Planned. ')
assert CREW_NEW.count('All projects') == 2 and CREW_NEW.endswith('and All projects.')
assert PILL_BETA != PILL_PLANNED and 'st planned' in PILL_PLANNED
assert PAUSE_CHUNK_OLD != PAUSE_CHUNK_NEW and CADENCE_CHUNK_OLD != CADENCE_CHUNK_NEW


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT1 = arg('--out-page1')
OUTC = arg('--out-crew')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READC = os.path.abspath(OUTC) if OUTC else CREW
assert os.path.exists(READ1), READ1
assert os.path.exists(READC), READC
if DRY:
    WRITE1 = WRITEC = None
else:
    WRITE1 = os.path.abspath(OUT1) if OUT1 else PAGE1
    WRITEC = os.path.abspath(OUTC) if OUTC else CREW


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


def stage_of(sec, sid):
    marker = '<div class="stage">'
    assert sec.count(marker) == 1, (sid, 'stage count', sec.count(marker))
    return sec[sec.index(marker):]


def h2_label(sec, sid):
    m = re.search(r'<span class="sbb-label">([^<]*)</span>', sec)
    assert m and m.group(1) in ('Planned', 'Beta'), (sid, 'h2 label')
    return m.group(1)


def outside_chunks(text, sections):
    spans = []
    for sid, sec in sections.items():
        assert text.count(sec) == 1, (sid, 'outside check section count', text.count(sec))
        start = text.index(sec)
        spans.append((start, start + len(sec)))
    spans.sort()
    out, previous = [], 0
    for start, end in spans:
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


def verify_pause(sec):
    assert h2_label(sec, PAUSE) == 'Planned', PAUSE
    assert sec.count(LABEL_PLANNED) == 1 and sec.count(LABEL_BETA) == 0, PAUSE
    assert sec.count(PILL_PLANNED) == 1, (PAUSE, 'Planned pill', sec.count(PILL_PLANNED))
    assert sec.count(PILL_BETA) == 0, (PAUSE, 'Beta pill remains')
    assert sec.count(PAUSE_INTRO_NEW) == 1, (PAUSE, 'new intro', sec.count(PAUSE_INTRO_NEW))
    for old in (PAUSE_INTRO_OLD, ROW_SCREEN, ROW_BATTERY, ROW_LOW):
        assert old not in sec, (PAUSE, 'old pause text remains', old[:100])
    assert sec.count(GIT_ROW) == 1, (PAUSE, 'git interval row')
    assert sec.count(PROVIDER_ROW) == 1, (PAUSE, 'provider interval row')
    assert sec.count(CHECK_ROW) == 1, (PAUSE, 'Check providers row')
    assert sec.count(AWAKE_ROW) == 1, (PAUSE, 'Keep the computer awake row')
    assert sec.count('class="tgl') == 2, (PAUSE, 'switch count', sec.count('class="tgl'))

    _, _, cap = caption_of(sec, PAUSE)
    assert cap.count(PIN) == 1, (PAUSE, 'pin count')
    assert cap.count(PAUSE_PREFIX_NEW) == 1, (PAUSE, 'new caption opening')
    assert cap.count(PAUSE_PREFIX_OLD) == 0, (PAUSE, 'old caption opening remains')
    assert cap.count(STALE_TAIL) == 0, (PAUSE, 'stale tail remains')
    assert cap.count(PAUSE_TAIL_NEW) == 1, (PAUSE, 'new tail')
    assert cap.count(BETA_SENTENCE) == 1, (PAUSE, 'Beta sentence')
    assert cap.count(SAMPLE) == 1, (PAUSE, 'sample sentence')
    assert cap.startswith(PAUSE_PREFIX_NEW + ' ' + BETA_SENTENCE), (PAUSE, 'caption start')
    assert cap.endswith(PAUSE_TAIL_NEW + ' ' + SAMPLE + ' ' + PIN + '.'), (
        PAUSE, 'caption end')
    assert imbalance(sec) == (0, 0), (PAUSE, 'section is unbalanced', imbalance(sec))


def verify_cadence(sec):
    assert h2_label(sec, CADENCE) == 'Planned', CADENCE
    assert sec.count(LABEL_PLANNED) == 1 and sec.count(LABEL_BETA) == 0, CADENCE
    assert sec.count(CADENCE_CHUNK_OLD) == 0, (CADENCE, 'old cadence chunk remains')
    assert sec.count('<div class="tbl">') == 0, (CADENCE, 'table remains')
    assert sec.count(GIT_ROW) == 1, (CADENCE, 'git interval row')
    assert sec.count(PROVIDER_ROW) == 1, (CADENCE, 'provider interval row')
    assert sec.count(CADENCE_NOTE) == 1, (CADENCE, 'new note')
    assert sec.count(CHECK_ROW) == 1, (CADENCE, 'Check providers row changed')
    assert sec.count(AWAKE_ROW) == 1, (CADENCE, 'Keep the computer awake row changed')
    assert sec.count('class="tgl') == 2, (CADENCE, 'switch count', sec.count('class="tgl'))

    _, _, cap = caption_of(sec, CADENCE)
    assert cap.count(PIN) == 1, (CADENCE, 'pin count')
    assert cap.count(CADENCE_PREFIX_NEW) == 1, (CADENCE, 'new caption opening')
    assert cap.count(CADENCE_PREFIX_OLD) == 0, (CADENCE, 'old caption opening remains')
    assert cap.count(STALE_TAIL) == 0, (CADENCE, 'stale tail remains')
    assert cap.count(CADENCE_TAIL_NEW) == 1, (CADENCE, 'new tail')
    assert cap.count(BETA_SENTENCE) == 1, (CADENCE, 'Beta sentence')
    assert cap.count(SAMPLE) == 1, (CADENCE, 'sample sentence')
    assert cap.startswith(CADENCE_PREFIX_NEW + ' ' + BETA_SENTENCE), (
        CADENCE, 'caption start')
    assert cap.endswith(CADENCE_TAIL_NEW + ' ' + SAMPLE + ' ' + PIN + '.'), (
        CADENCE, 'caption end')
    assert imbalance(sec) == (0, 0), (CADENCE, 'section is unbalanced', imbalance(sec))


def verify_dash(sec):
    assert sec.count(PIN) == 1, (DASH, 'pin count')
    assert sec.count(CREW_OLD) == 0, (DASH, 'old project-menu sentence remains')
    assert sec.count(CREW_NEW) == 1, (DASH, 'new project-menu sentence')
    _, _, cap = caption_of(sec, DASH)
    assert cap.count(CREW_NEW) == 1, (DASH, 'new sentence not in caption')
    assert cap.count(CREW_OLD) == 0, (DASH, 'old sentence in caption')
    assert cap.endswith(' ' + PIN + '.'), (DASH, 'caption pin')
    assert cap.count(PIN) == 1, (DASH, 'caption pin count')
    assert sec.count('<div class="stage">') == 1, (DASH, 'stage count')
    assert imbalance(sec) == (0, 0), (DASH, 'section is unbalanced', imbalance(sec))


def edit_pause(sid, sec):
    assert h2_label(sec, sid) == 'Planned', (sid, 'h2 label')
    assert sec.count(PILL_BETA) == 1, (sid, 'Beta pill count')
    assert sec.count(PAUSE_CHUNK_OLD) == 1, (sid, 'pause intro and switches')
    _, _, cap = caption_of(sec, sid)
    assert cap.count(PAUSE_PREFIX_OLD) == 1, (sid, 'old caption opening')
    assert cap.count(STALE_TAIL) == 1, (sid, 'stale tail')
    assert cap.count(PIN) == 0, sid

    out = sub1(sec, PILL_BETA, PILL_PLANNED, 'pause pill')
    out = sub1(out, PAUSE_CHUNK_OLD, PAUSE_CHUNK_NEW, 'pause intro and switches')
    _, _, cap_now = caption_of(out, sid)
    assert cap_now == cap
    cap_new = sub1(cap_now, PAUSE_PREFIX_OLD, PAUSE_PREFIX_NEW, 'pause caption opening')
    cap_new = sub1(cap_new, STALE_TAIL, PAUSE_TAIL_NEW, 'pause stale tail')
    cap_new = cap_new + ' ' + PIN + '.'
    out = set_caption(out, sid, cap_now, cap_new)
    verify_pause(out)
    return out, cap, cap_new


def edit_cadence(sid, sec):
    assert h2_label(sec, sid) == 'Planned', (sid, 'h2 label')
    assert sec.count(CADENCE_CHUNK_OLD) == 1, (sid, 'cadence heading, intro and table')
    _, _, cap = caption_of(sec, sid)
    assert cap.count(CADENCE_PREFIX_OLD) == 1, (sid, 'old caption opening')
    assert cap.count(STALE_TAIL) == 1, (sid, 'stale tail')
    assert cap.count(PIN) == 0, sid

    out = sub1(sec, CADENCE_CHUNK_OLD, CADENCE_CHUNK_NEW, 'cadence chunk')
    _, _, cap_now = caption_of(out, sid)
    assert cap_now == cap
    cap_new = sub1(cap_now, CADENCE_PREFIX_OLD, CADENCE_PREFIX_NEW,
                   'cadence caption opening')
    cap_new = sub1(cap_new, STALE_TAIL, CADENCE_TAIL_NEW, 'cadence stale tail')
    cap_new = cap_new + ' ' + PIN + '.'
    out = set_caption(out, sid, cap_now, cap_new)
    verify_cadence(out)
    return out, cap, cap_new


def edit_dash(sid, sec):
    _, _, cap = caption_of(sec, sid)
    n = cap.count(CREW_OLD)
    if n != 1:
        # The brief for this section: show the caption and stop before writing.
        print('missing exact string in section %s: expected 1, found %d' % (sid, n))
        print('wanted: %s' % CREW_OLD)
        print('caption: %s' % cap)
        sys.exit(1)
    assert sec.count(PIN) == 0, (sid, 'pin without applying')
    cap_new = cap.replace(CREW_OLD, CREW_NEW, 1)
    assert cap_new != cap and CREW_OLD not in cap_new
    cap_new = cap_new + ' ' + PIN + '.'
    out = set_caption(sec, sid, cap, cap_new)
    assert stage_of(out, sid) == stage_of(sec, sid), (sid, 'stage changed')
    verify_dash(out)
    return out, cap, cap_new


def measure_page1(text):
    sections = {sid: read_section(text, sid) for sid in PAGE1_SECTIONS}
    pauses, cadences = sections[PAUSE], sections[CADENCE]
    caps = {sid: caption_of(sections[sid], sid)[2] for sid in PAGE1_SECTIONS}
    return {
        'sections': len(section_ids(text)),
        'planned_labels': sum(sections[sid].count(LABEL_PLANNED) for sid in PAGE1_SECTIONS),
        'pin': text.count(PIN),
        'pause_pin': pauses.count(PIN),
        'cadence_pin': cadences.count(PIN),
        'pause_beta_pill': pauses.count(PILL_BETA),
        'pause_planned_pill': pauses.count(PILL_PLANNED),
        'pause_old_intro': pauses.count(PAUSE_INTRO_OLD),
        'pause_new_intro': pauses.count(PAUSE_INTRO_NEW),
        'switch_rows': sum(pauses.count(r) for r in (ROW_SCREEN, ROW_BATTERY, ROW_LOW)),
        'cadence_old_chunk': cadences.count(CADENCE_CHUNK_OLD),
        'cadence_table': cadences.count('<div class="tbl">'),
        'cadence_note': cadences.count(CADENCE_NOTE),
        'cadence_interval_rows': (cadences.count(GIT_ROW) + cadences.count(PROVIDER_ROW)),
        'stale_tail': sum(caps[sid].count(STALE_TAIL) for sid in PAGE1_SECTIONS),
        'old_prefix': sum(caps[sid].count(p) for sid, p in
                          ((PAUSE, PAUSE_PREFIX_OLD), (CADENCE, CADENCE_PREFIX_OLD))),
        'new_prefix': sum(caps[sid].count(p) for sid, p in
                          ((PAUSE, PAUSE_PREFIX_NEW), (CADENCE, CADENCE_PREFIX_NEW))),
        'new_tail': sum(caps[sid].count(p) for sid, p in
                        ((PAUSE, PAUSE_TAIL_NEW), (CADENCE, CADENCE_TAIL_NEW))),
        'beta_sentence': sum(caps[sid].count(BETA_SENTENCE) for sid in PAGE1_SECTIONS),
        'sample': sum(caps[sid].count(SAMPLE) for sid in PAGE1_SECTIONS),
    }


def measure_crew(text):
    sec = read_section(text, DASH)
    cap = caption_of(sec, DASH)[2]
    return {
        'sections': len(section_ids(text)),
        'pin': text.count(PIN),
        'old_phrase': cap.count(CREW_OLD),
        'new_phrase': cap.count(CREW_NEW),
        'dash_sections': text.count('<section id="%s">' % DASH),
        'stage': sec.count('<div class="stage">'),
    }


PAGE1_BEFORE_COUNTS = {
    'sections': EXPECTED_PAGE1_SECTIONS,
    'planned_labels': 2,
    'pin': 0,
    'pause_pin': 0,
    'cadence_pin': 0,
    'pause_beta_pill': 1,
    'pause_planned_pill': 0,
    'pause_old_intro': 1,
    'pause_new_intro': 0,
    'switch_rows': 3,
    'cadence_old_chunk': 1,
    'cadence_table': 1,
    'cadence_note': 0,
    'cadence_interval_rows': 0,
    'stale_tail': 2,
    'old_prefix': 2,
    'new_prefix': 0,
    'new_tail': 0,
    'beta_sentence': 2,
    'sample': 2,
}
PAGE1_AFTER_COUNTS = dict(
    PAGE1_BEFORE_COUNTS,
    pin=2,
    pause_pin=1,
    cadence_pin=1,
    pause_beta_pill=0,
    pause_planned_pill=1,
    pause_old_intro=0,
    pause_new_intro=1,
    switch_rows=0,
    cadence_old_chunk=0,
    cadence_table=0,
    cadence_note=1,
    cadence_interval_rows=2,
    stale_tail=0,
    old_prefix=0,
    new_prefix=2,
    new_tail=2,
)
CREW_BEFORE_COUNTS = {
    'sections': EXPECTED_CREW_SECTIONS,
    'pin': 0,
    'old_phrase': 1,
    'new_phrase': 0,
    'dash_sections': 1,
    'stage': 1,
}
CREW_AFTER_COUNTS = dict(CREW_BEFORE_COUNTS, pin=1, old_phrase=0, new_phrase=1)


def report_page1(before_counts, after_counts, already, before_len, after_len,
                 before_sha, after_sha):
    print('page 1 sections edited (2): %s' % ', '.join(PAGE1_SECTIONS))
    print('page 1 Planned h2 labels: %d -> %d'
          % (before_counts['planned_labels'], after_counts['planned_labels']))
    print('page 1 pause group pill: Beta %d -> %d, Planned %d -> %d'
          % (before_counts['pause_beta_pill'], after_counts['pause_beta_pill'],
             before_counts['pause_planned_pill'], after_counts['pause_planned_pill']))
    print('page 1 switch rows in pause rules: %d -> %d'
          % (before_counts['switch_rows'], after_counts['switch_rows']))
    print('page 1 cadence table: %d -> %d'
          % (before_counts['cadence_table'], after_counts['cadence_table']))
    print('page 1 cadence interval rows: %d -> %d'
          % (before_counts['cadence_interval_rows'], after_counts['cadence_interval_rows']))
    print('page 1 stale (parity K26) sentences: %d -> %d'
          % (before_counts['stale_tail'], after_counts['stale_tail']))
    print('page 1 captions with the old opening: %d -> %d'
          % (before_counts['old_prefix'], after_counts['old_prefix']))
    print('page 1 captions with the new opening: %d -> %d'
          % (before_counts['new_prefix'], after_counts['new_prefix']))
    print('page 1 captions with the new web-half tail: %d -> %d'
          % (before_counts['new_tail'], after_counts['new_tail']))
    print('page 1 pin count: %d -> %d' % (before_counts['pin'], after_counts['pin']))
    print('page 1 bytes before: %d' % before_len)
    print('page 1 bytes after: %d%s' % (after_len, ' (unchanged)' if already else ''))
    print('page 1 bytes delta: %+d' % (after_len - before_len))
    print('page 1 growth cap: after < before + %d: %s (headroom %+d)'
          % (PAGE1_GROWTH_LIMIT, after_len < before_len + PAGE1_GROWTH_LIMIT,
             before_len + PAGE1_GROWTH_LIMIT - after_len))
    print('page 1 sections outside the edit: %d byte-identical%s'
          % (EXPECTED_PAGE1_SECTIONS - len(PAGE1_SECTIONS),
             ' (unchanged)' if already else ''))
    print('page 1 sha256 before: %s' % before_sha)
    print('page 1 sha256 after: %s%s' % (after_sha, ' (unchanged)' if already else ''))


def report_crew(before_counts, after_counts, already, before_len, after_len,
                before_sha, after_sha):
    print('crew sections edited (1): %s' % ', '.join(CREW_SECTIONS))
    print('crew old project-menu sentence: %d -> %d'
          % (before_counts['old_phrase'], after_counts['old_phrase']))
    print('crew new project-menu sentence: %d -> %d'
          % (before_counts['new_phrase'], after_counts['new_phrase']))
    print('crew pin count: %d -> %d' % (before_counts['pin'], after_counts['pin']))
    print('crew stage markup: unchanged')
    print('crew bytes before: %d' % before_len)
    print('crew bytes after: %d%s' % (after_len, ' (unchanged)' if already else ''))
    print('crew bytes delta: %+d' % (after_len - before_len))
    print('crew growth cap: after < before + %d: %s (headroom %+d)'
          % (CREW_GROWTH_LIMIT, after_len < before_len + CREW_GROWTH_LIMIT,
             before_len + CREW_GROWTH_LIMIT - after_len))
    print('crew sections outside the edit: %d byte-identical%s'
          % (EXPECTED_CREW_SECTIONS - len(CREW_SECTIONS),
             ' (unchanged)' if already else ''))
    print('crew sha256 before: %s' % before_sha)
    print('crew sha256 after: %s%s' % (after_sha, ' (unchanged)' if already else ''))


# ------------------------------------------------------------------------------------------------ read both files
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
with open(READ1, 'rb') as f:
    assert f.read() == page1_bytes, 'page 1 did not read back byte for byte'
page1_sha = sha256(page1_bytes)
page1_len = len(page1_bytes)

crew_before = read_text(READC)
crew_bytes = crew_before.encode('utf-8')
with open(READC, 'rb') as f:
    assert f.read() == crew_bytes, 'crew did not read back byte for byte'
crew_sha = sha256(crew_bytes)
crew_len = len(crew_bytes)

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not page1_before.startswith('<!doctype html>'), 'page 1 must not carry a skeleton'
assert crew_before.startswith('<title>Orbyn Crew Designs</title>'), 'not crew-designs'
ids1_before = section_ids(page1_before)
ids_crew_before = section_ids(crew_before)
assert len(ids1_before) == EXPECTED_PAGE1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_PAGE1_SECTIONS, 'page 1 section ids not unique'
assert len(ids_crew_before) == EXPECTED_CREW_SECTIONS, len(ids_crew_before)
assert len(set(ids_crew_before)) == EXPECTED_CREW_SECTIONS, 'crew section ids not unique'
assert page1_before.count('<section id=') == EXPECTED_PAGE1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_PAGE1_SECTIONS
for sid in PAGE1_SECTIONS:
    assert ids1_before.count(sid) == 1, sid
for sid in CREW_SECTIONS:
    assert ids_crew_before.count(sid) == 1, sid
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)
assert crew_len < CREW_LIMIT, (crew_len, CREW_LIMIT)

# The page's own Planned pill markup is the one the pause group heading takes.
assert page1_before.count(PILL_PLANNED) > 0, 'no existing Planned pill to copy'
if PIN not in page1_before:
    assert page1_before.count(PAUSE_PREFIX_NEW) == 0
    assert page1_before.count(CADENCE_PREFIX_NEW) == 0
if PIN not in crew_before:
    assert crew_before.count(CREW_NEW) == 0

# ------------------------------------------------------------------------------------------------ applied state
P1_APPLIED = PIN in page1_before
CREW_APPLIED = PIN in crew_before
if P1_APPLIED:
    assert page1_before.count(PIN) == len(PAGE1_SECTIONS), (
        'page 1 pin count', page1_before.count(PIN))
if CREW_APPLIED:
    assert crew_before.count(PIN) == len(CREW_SECTIONS), (
        'crew pin count', crew_before.count(PIN))

old1 = {sid: read_section(page1_before, sid) for sid in PAGE1_SECTIONS}
old_crew = {sid: read_section(crew_before, sid) for sid in CREW_SECTIONS}

# The crew brief: if its exact sentence is missing, print the surrounding caption
# and stop before anything is written, rather than failing on a count.
if not CREW_APPLIED:
    _, _, crew_cap = caption_of(old_crew[DASH], DASH)
    n = crew_cap.count(CREW_OLD)
    if n != 1:
        print('missing exact string in section %s: expected 1, found %d' % (DASH, n))
        print('wanted: %s' % CREW_OLD)
        print('caption: %s' % crew_cap)
        sys.exit(1)

if P1_APPLIED:
    for sid in PAGE1_SECTIONS:
        assert old1[sid].count(PIN) == 1, (sid, 'pin count in section')
    verify_pause(old1[PAUSE])
    verify_cadence(old1[CADENCE])
else:
    assert page1_before.count(PIN) == 0, 'pin without applying'
    counts1_before = measure_page1(page1_before)
    assert counts1_before == PAGE1_BEFORE_COUNTS, counts1_before
    for sid in PAGE1_SECTIONS:
        assert old1[sid].count(PIN) == 0, (sid, 'pin without applying in section')

if CREW_APPLIED:
    verify_dash(old_crew[DASH])
else:
    assert crew_before.count(PIN) == 0, 'crew pin without applying'
    counts_crew_before = measure_crew(crew_before)
    assert counts_crew_before == CREW_BEFORE_COUNTS, counts_crew_before

# ------------------------------------------------------------------------------------------------ already applied
if P1_APPLIED and CREW_APPLIED:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a re-run'
    with open(READC, 'rb') as f:
        assert f.read() == crew_bytes, 'crew changed on a re-run'
    assert os.path.getsize(READ1) == page1_len, 'page 1 size changed on a re-run'
    assert os.path.getsize(READC) == crew_len, 'crew size changed on a re-run'
    print('already applied')
    counts1 = measure_page1(page1_before)
    counts_crew = measure_crew(crew_before)
    assert counts1 == PAGE1_AFTER_COUNTS, counts1
    assert counts_crew == CREW_AFTER_COUNTS, counts_crew
    report_page1(counts1, counts1, True, page1_len, page1_len, page1_sha, page1_sha)
    report_crew(counts_crew, counts_crew, True, crew_len, crew_len, crew_sha, crew_sha)
    print('second run: page 1 and crew-designs byte-identical (nothing written)')
    sys.exit(0)

if P1_APPLIED:
    print('page 1 already applied: nothing written')
if CREW_APPLIED:
    print('crew-designs already applied: nothing written')

# ------------------------------------------------------------------------------------------------ page 1 edits
if not P1_APPLIED:
    counts1_before = measure_page1(page1_before)
    new1, cap1_old, cap1_new = {}, {}, {}
    new1[PAUSE], cap1_old[PAUSE], cap1_new[PAUSE] = edit_pause(PAUSE, old1[PAUSE])
    new1[CADENCE], cap1_old[CADENCE], cap1_new[CADENCE] = edit_cadence(
        CADENCE, old1[CADENCE])

    # Each edited section reverses exactly: nothing else inside it moved.
    for sid in PAGE1_SECTIONS:
        rev = sub1(new1[sid], '<p>%s</p>' % cap1_new[sid], '<p>%s</p>' % cap1_old[sid],
                   'reverse caption ' + sid)
        if sid == PAUSE:
            rev = sub1(rev, PAUSE_CHUNK_NEW, PAUSE_CHUNK_OLD, 'reverse pause chunk')
            rev = sub1(rev, PILL_PLANNED, PILL_BETA, 'reverse pause pill')
        else:
            rev = sub1(rev, CADENCE_CHUNK_NEW, CADENCE_CHUNK_OLD, 'reverse cadence chunk')
        assert rev == old1[sid], (sid, 'section changed beyond the exact replacements')

    page1_after = page1_before
    for sid in PAGE1_SECTIONS:
        page1_after = sub1(page1_after, old1[sid], new1[sid], 'page 1 ' + sid)
    assert page1_after != page1_before
    assert section_ids(page1_after) == ids1_before, 'page 1 section ids or order changed'
    assert page1_after.count('<section id=') == EXPECTED_PAGE1_SECTIONS
    assert page1_after.count('</section>') == EXPECTED_PAGE1_SECTIONS
    assert page1_after.count(PIN) == len(PAGE1_SECTIONS), page1_after.count(PIN)
    assert page1_after.count(PAUSE_PREFIX_NEW) == 1
    assert page1_after.count(CADENCE_PREFIX_NEW) == 1
    assert page1_after.count(STALE_TAIL) == page1_before.count(STALE_TAIL) - 2, (
        'stale tail changed outside the two sections')
    assert page1_after.count(PAUSE_CHUNK_OLD) == 0
    assert page1_after.count(CADENCE_CHUNK_OLD) == 0
    assert page1_after.count(PILL_PLANNED) == page1_before.count(PILL_PLANNED) + 1, (
        'Planned pill changed outside the pause section')

    # Nothing outside the two sections moved: the three outside chunks are equal, and
    # reversing the two section replacements restores the input byte for byte.
    assert outside_chunks(page1_after, new1) == outside_chunks(page1_before, old1), (
        'page 1 bytes outside the two sections changed')
    reverted = page1_after
    for sid in PAGE1_SECTIONS:
        reverted = sub1(reverted, new1[sid], old1[sid], 'reverse page 1 ' + sid)
    assert reverted == page1_before, 'page 1 changed outside the two sections'
    assert page1_before.count('\n') == page1_after.count('\n'), (
        'page 1 newline count changed')
    assert page1_before.count('\r') == page1_after.count('\r'), (
        'page 1 carriage-return count changed')
    assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
        'page 1 trailing newline changed')
    verify_pause(new1[PAUSE])
    verify_cadence(new1[CADENCE])

    page1_after_bytes = page1_after.encode('utf-8')
    page1_after_len = len(page1_after_bytes)
    page1_delta = page1_after_len - page1_len
    expected_delta = sum(len(new1[sid].encode('utf-8')) - len(old1[sid].encode('utf-8'))
                         for sid in PAGE1_SECTIONS)
    assert page1_delta == expected_delta, (page1_delta, expected_delta)
    assert page1_after_len < page1_len + PAGE1_GROWTH_LIMIT, (
        page1_after_len, page1_len, PAGE1_GROWTH_LIMIT)
    assert page1_after_len < PAGE1_LIMIT, (page1_after_len, PAGE1_LIMIT)
    counts1_after = measure_page1(page1_after)
    assert counts1_after == PAGE1_AFTER_COUNTS, counts1_after
    page1_after_sha = sha256(page1_after_bytes)
else:
    page1_after = page1_before
    page1_after_bytes = page1_bytes
    page1_after_len = page1_len
    counts1_before = counts1_after = measure_page1(page1_before)
    page1_after_sha = page1_sha

# ------------------------------------------------------------------------------------------------ crew edits
if not CREW_APPLIED:
    counts_crew_before = measure_crew(crew_before)
    new_crew, cap_crew_old, cap_crew_new = {}, {}, {}
    new_crew[DASH], cap_crew_old[DASH], cap_crew_new[DASH] = edit_dash(
        DASH, old_crew[DASH])

    # The stage is untouched, so putting the old caption back restores the section.
    rev = sub1(new_crew[DASH], '<p>%s</p>' % cap_crew_new[DASH],
               '<p>%s</p>' % cap_crew_old[DASH], 'reverse crew caption')
    assert stage_of(rev, DASH) == stage_of(old_crew[DASH], DASH)
    assert rev == old_crew[DASH], (DASH, 'section changed beyond the caption')

    crew_after = sub1(crew_before, old_crew[DASH], new_crew[DASH], 'crew ' + DASH)
    assert crew_after != crew_before
    assert section_ids(crew_after) == ids_crew_before, 'crew section ids or order changed'
    assert crew_after.count(CREW_NEW) == 1
    assert crew_after.count(PIN) == len(CREW_SECTIONS), crew_after.count(PIN)
    assert crew_after.count('<section id="%s">' % DASH) == 1

    # Nothing outside dash-filters moved, and reversing the section restores the file.
    assert outside_chunks(crew_after, new_crew) == outside_chunks(crew_before, old_crew), (
        'crew bytes outside dash-filters changed')
    reverted = sub1(crew_after, new_crew[DASH], old_crew[DASH], 'reverse crew section')
    assert reverted == crew_before, 'crew changed outside dash-filters'
    assert crew_before.count('\n') == crew_after.count('\n'), (
        'crew newline count changed')
    assert crew_before.count('\r') == crew_after.count('\r'), (
        'crew carriage-return count changed')
    assert crew_before.endswith('\n') == crew_after.endswith('\n'), (
        'crew trailing newline changed')
    verify_dash(new_crew[DASH])

    crew_after_bytes = crew_after.encode('utf-8')
    crew_after_len = len(crew_after_bytes)
    crew_delta = crew_after_len - crew_len
    expected_delta = (len(new_crew[DASH].encode('utf-8'))
                      - len(old_crew[DASH].encode('utf-8')))
    assert crew_delta == expected_delta, (crew_delta, expected_delta)
    assert crew_after_len < crew_len + CREW_GROWTH_LIMIT, (
        crew_after_len, crew_len, CREW_GROWTH_LIMIT)
    assert crew_after_len < CREW_LIMIT, (crew_after_len, CREW_LIMIT)
    counts_crew_after = measure_crew(crew_after)
    assert counts_crew_after == CREW_AFTER_COUNTS, counts_crew_after
    crew_after_sha = sha256(crew_after_bytes)
else:
    crew_after = crew_before
    crew_after_bytes = crew_bytes
    crew_after_len = crew_len
    counts_crew_before = counts_crew_after = measure_crew(crew_before)
    crew_after_sha = crew_sha

# ------------------------------------------------------------------------------------------------ write
if DRY:
    print('dry run: nothing written')
else:
    if not P1_APPLIED:
        write_text(WRITE1, page1_after)
        print('page 1 updated: %s' % WRITE1)
    else:
        print('page 1 already applied: nothing written')
    if not CREW_APPLIED:
        write_text(WRITEC, crew_after)
        print('crew-designs updated: %s' % WRITEC)
    else:
        print('crew-designs already applied: nothing written')

# The bytes on disk are the ones just computed, and nothing else moved.
if DRY:
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a dry run'
    with open(READC, 'rb') as f:
        assert f.read() == crew_bytes, 'crew changed on a dry run'
else:
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back byte for byte'
    with open(WRITEC, 'rb') as f:
        assert f.read() == crew_after_bytes, 'crew did not write back byte for byte'
    assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
    assert sha256(open(WRITEC, 'rb').read()) == crew_after_sha
    assert os.path.getsize(WRITE1) == page1_after_len
    assert os.path.getsize(WRITEC) == crew_after_len

report_page1(counts1_before, counts1_after, P1_APPLIED, page1_len, page1_after_len,
             page1_sha, page1_after_sha)
report_crew(counts_crew_before, counts_crew_after, CREW_APPLIED, crew_len,
            crew_after_len, crew_sha, crew_after_sha)
print('outside the three target sections: both files byte-identical')
print('page 1 sha256: %s' % page1_after_sha)
print('crew sha256: %s' % crew_after_sha)
