#!/usr/bin/env python3
"""Engineer page: the Secrets frames after app #1263 (terminal blocks are masked, so the Secrets page stops saying "Not applied yet") (audit/pass-119-secrets-masked.md).
Run after fix_engineer_block_frames_1259.py.

App read only (`git show origin/main:<path>`, clone HEAD never moved), origin/main 2ae48c360 (#1263 merged; 41c393fdd is the change):
web/src/features/settings/secrets/{SecretsSection,ProjectsOffDialog,PatternDialog}.tsx, crates/orbyn-core/src/host/blocks/store.rs (tests
`a_secret_printed_across_two_reads_is_never_stored_or_answered` and `a_secret_in_the_working_directory_is_redacted`), crates/orbyn-core/src/redaction/, docs/crew.md W4.
What the code says (it decides):
- The page has NO "Not applied yet" pill (the `Pending` component is gone) and no banner. The Terminal blocks row is the description "Replaced by a grey mask." and a switch.
  The What agents read row is "On by default. Switched off per project. Text you send and attached text files (up to 1 MiB) are masked; images, other attachments and what an engine
  reads on its own are not." with an empty right side. Agents ARE hidden by default (switched off per project from Manage).
- Intro: "...old rows included. What agents read is hidden too: your messages, follow-ups, steers, review text and attached text files reach the engine with each value as
  “[hidden: …]”, while your thread keeps what you typed and attached. Terminal blocks are masked as well: the command, its output and its working directory are hidden before they are
  kept and again when they are read."
- Recognised formats: "They apply to terminal blocks and to what agents read. Crew uses every format whatever is set here."
- Your patterns: "They apply to the Crew ledger when you read it, old rows included, and to what agents read and to terminal blocks."
- The turn-off dialog has no "Not applied yet" paragraph; its second paragraph is "From the next message, the engine reads text you send in this project unmasked."
- No thread header carries a "Redaction off" label (the words appear only in the Manage list), so redact-off-indicator stays Planned.
Changed: the 10 Secrets page frames (stage and caption; nine of them 30 px taller because the intro is longer), redact-off-indicator (caption), redact-block (caption). Pictures of redact-block, redact-revealed and redact-chip are not
changed (they draw the Planned grey chip, count line and Reveal here, as before). Idempotent: does nothing when redact-settings no longer draws the "Not applied yet" pill.
`--out PATH` writes to PATH and leaves the artifact alone."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def set_section(sid, new):
    global out
    m = sec(out, sid)
    out = out[:m.start()] + new + out[m.end():]


def split(sid):
    s = sec(out, sid).group(0)
    k = s.index('<div class="stage">')
    return s[:k], s[k:]


def stage_sub(sid, old, new, count=1):
    cap, st = split(sid)
    assert st.count(old) == count, ('stage', sid, old[:90], st.count(old))
    set_section(sid, cap + st.replace(old, new))


def cap_sub(sid, old, new, count=1):
    cap, st = split(sid)
    assert cap.count(old) == count, ('caption', sid, old[:90], cap.count(old))
    set_section(sid, cap.replace(old, new) + st)


PAGE_IDS = ['redact-settings', 'redact-off-project', 'redact-pattern-remove', 'redact-pattern-menu', 'redact-manage-projects', 'redact-pattern-add', 'redact-pattern-error',
            'redact-pattern-broad', 'redact-builtin-off', 'redact-settings-narrow']
CAPTION_ONLY = ['redact-off-indicator', 'redact-block']
CHANGED = PAGE_IDS + CAPTION_ONLY

if '<i class="sd"></i>Not applied yet</span>' not in sec(src, 'redact-settings').group(0):
    print('already applied: nothing to do')
    sys.exit(0)

ALL_IDS = re.findall(r'<section id="([^"]+)">', src)
TOC_BEFORE = re.findall(r'<a href="#([^"]+)"[^>]*>[^<]*</a>', src)
TOC_LINES_BEFORE = [l for l in src.split('\n') if 'href="#redact-settings"' in l]
SECTIONS_BEFORE = {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', src, re.S)}
STAGE_BEFORE = {i: split(i)[1] for i in CHANGED}

# ---------------------------------------------------------------- the picture (ten frames)
INTRO_OLD = ('Orbyn hides values that look like secrets in the Crew ledger and in what Crew stores. Your own patterns also mask ledger text when you read it, old rows included. '
             'Terminal blocks and what agents read follow later.</div>')
INTRO_NEW = ('Orbyn hides values that look like secrets in the Crew ledger and in what Crew stores. Your own patterns also mask ledger text when you read it, old rows included. '
             'What agents read is hidden too: your messages, follow-ups, steers, review text and attached text files reach the engine with each value as “[hidden: …]”, '
             'while your thread keeps what you typed and attached. Terminal blocks are masked as well: the command, its output and its working directory are hidden before they are kept '
             'and again when they are read.</div>')
BANNER = ('<div class="t3" style="font-size:12.5px;line-height:1.5;padding-bottom:6px">Hiding in terminal blocks and in what agents read is not applied yet. '
          'These choices are saved and take effect when those parts arrive. Crew already blocks these formats.</div>')
PILL = '<span class="st planned"><i class="sd"></i>Not applied yet</span>'
TERM_OLD = ('<span style="display:flex;align-items:center;gap:10px">' + PILL + '<span class="tgl on" role="switch" aria-checked="true"></span></span>')
TERM_NEW = '<span class="tgl on" role="switch" aria-checked="true"></span>'
AGENTS_OLD = '<small>On by default. Switched off per project.</small></div>' + PILL + '</div>'
AGENTS_NEW = ('<small>On by default. Switched off per project. Text you send and attached text files (up to 1 MiB) are masked; images, other attachments and what an engine reads on its own '
              'are not.</small></div><span></span></div>')
FORMATS_OLD = 'Not applied yet to terminal blocks and what agents read. Crew uses every format whatever is set here.</div>'
FORMATS_NEW = 'They apply to terminal blocks and to what agents read. Crew uses every format whatever is set here.</div>'
PATTERNS_OLD = 'Today they apply to the Crew ledger when you read it, old rows included. They do not apply to terminal blocks or what agents read yet.</div>'
PATTERNS_NEW = 'They apply to the Crew ledger when you read it, old rows included, and to what agents read and to terminal blocks.</div>'
DLG_OLD = '<p>Not applied yet: agents are not protected today in any project. This takes effect when hiding reaches what agents read.</p>'
DLG_NEW = '<p>From the next message, the engine reads text you send in this project unmasked.</p>'

for sid in PAGE_IDS:
    stage_sub(sid, INTRO_OLD, INTRO_NEW)
    stage_sub(sid, BANNER, '')
    stage_sub(sid, TERM_OLD, TERM_NEW)
    stage_sub(sid, AGENTS_OLD, AGENTS_NEW)
    stage_sub(sid, FORMATS_OLD, FORMATS_NEW)
    # the narrow frame is a short scrolling window that ends above Your patterns
    stage_sub(sid, PATTERNS_OLD, PATTERNS_NEW, 0 if sid == 'redact-settings-narrow' else 1)
stage_sub('redact-off-project', DLG_OLD, DLG_NEW)
# The intro grew from 4 lines (two paragraphs) to 5, so the page is 30 px longer: every page frame drawn at full height gets 30 px more (1230 -> 1260, 1170 -> 1200, 1215 -> 1245), so
# the bottom row (Add pattern) keeps the room it had; the pattern menu, anchored to the Stripe live key row, moves down with its row. The narrow window (840 px, scrolled) keeps its size.
for sid, old_h, new_h in [('redact-settings', 1230, 1260), ('redact-off-project', 1230, 1260), ('redact-pattern-remove', 1230, 1260), ('redact-pattern-menu', 1230, 1260),
                          ('redact-manage-projects', 1230, 1260), ('redact-pattern-add', 1170, 1200), ('redact-pattern-error', 1170, 1200), ('redact-pattern-broad', 1215, 1245),
                          ('redact-builtin-off', 1215, 1245)]:
    stage_sub(sid, '<div class="app uni has-side" style="height:%dpx">' % old_h, '<div class="app uni has-side" style="height:%dpx">' % new_h)
stage_sub('redact-pattern-menu', 'aria-label="Pattern actions" style="right:32px;top:1086px;width:170px"', 'aria-label="Pattern actions" style="right:32px;top:1116px;width:170px"')

# ---------------------------------------------------------------- captions
SENT_OLD = ' Terminal blocks and What agents read carry the app’s “Not applied yet”: nothing is hidden there until those parts are built.'
SENT_NEW = (' Terminal blocks are masked and What agents read is hidden by default (switched off per project), so the page draws no “Not applied yet” pill and no banner '
            '(web/src/features/settings/secrets/SecretsSection.tsx on app origin/main 2ae48c360, #1263).')
for sid in PAGE_IDS:
    if sid == 'redact-settings':
        continue
    cap_sub(sid, SENT_OLD, SENT_NEW)
cap_sub('redact-settings', SENT_OLD, SENT_NEW)
cap_sub('redact-settings', 'it reads “On by default. Switched off per project.” and has no button.',
        'it reads “On by default. Switched off per project. Text you send and attached text files (up to 1 MiB) are masked; images, other attachments and what an engine reads on its own '
        'are not.” and has no button.')
cap_sub('redact-off-project',
        'The default button is Cancel. The Manage list then shows',
        'The default button is Cancel. The dialog says when it takes effect: “From the next message, the engine reads text you send in this project unmasked.” The Manage list then shows')
cap_sub('redact-off-indicator',
        ' The chip is Planned: the code applies no hiding to what agents read yet, so there is nothing to switch off.',
        ' The chip is Planned: the app draws no “Redaction off” label in a thread header (the words appear only in the Manage list of Settings › Secrets), although what agents read is '
        'hidden by default and a project can be switched off from there.')
cap_sub('redact-block',
        ' The app’s Secrets settings page still says “Not applied yet” for terminal blocks; it has not caught up with the service.',
        ' The app’s Secrets settings page says the same (app #1263): terminal blocks are masked (the command, its output and its working directory) and the page draws no “Not applied yet”.')
cap_sub('redact-block', 'web/src/features/settings/secrets/SecretsSection.tsx on app origin/main cc70228fc.',
        'web/src/features/settings/secrets/SecretsSection.tsx on app origin/main 2ae48c360.')

# ---------------------------------------------------------------- asserts
assert re.findall(r'<section id="([^"]+)">', out) == ALL_IDS and len(ALL_IDS) == 1595
assert re.findall(r'<a href="#([^"]+)"[^>]*>[^<]*</a>', out) == TOC_BEFORE
assert [l for l in out.split('\n') if 'href="#redact-settings"' in l] == TOC_LINES_BEFORE
after = {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', out, re.S)}
assert list(after) == list(SECTIONS_BEFORE)
for sid, text in after.items():
    assert (text != SECTIONS_BEFORE[sid]) == (sid in CHANGED), ('changed set', sid)
# bytes outside the sections identical
strip = lambda t: re.sub(r'<section id="[^"]+">.*?</section>', '<S/>', t, flags=re.S)
assert strip(out) == strip(src)
for sid in CAPTION_ONLY:
    assert split(sid)[1] == STAGE_BEFORE[sid], ('stage changed', sid)
for sid in PAGE_IDS:
    assert split(sid)[1] != STAGE_BEFORE[sid]
    st = split(sid)[1]
    assert 'Not applied yet' not in st and 'not applied yet' not in st and 'follow later' not in st, sid
    assert st.count('class="st planned"') == 0, sid
    assert st.count('Terminal blocks</b><small>Replaced by a grey mask.</small>') == 1, sid
    assert st.count('<div') == st.count('</div>'), sid
    assert SENT_OLD not in split(sid)[0], sid
assert 'still says' not in split('redact-block')[0] and 'cc70228fc' not in split('redact-block')[0]
assert 'agents are not protected' not in out and 'applies no hiding to what agents read' not in out

if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote', OUT, len(out))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('changed %d sections (%d pictures, %d captions only): %s' % (len(CHANGED), len(PAGE_IDS), len(CAPTION_ONLY), ', '.join(CHANGED)))
