#!/usr/bin/env python3
"""Transcript export and import entry points, preview sheet, refusals and the imported thread (Engineer, Beta): 21 new frames, prefix transcript-; the pc-b43-* and pc-k36-* notes follow the code.

Frames come from kit/transcript_frames.py and are inserted after pc-k36-unreadable (and after its TOC link), in order; nothing else is regenerated.
Edited text only: the five pc-b43-* sections (file ending .orbyn.json, 2 MiB, the refusal sentences, the Beta note) and the two pc-k36-* notes (one sentence added).
Idempotent: a second run changes nothing. `--out PATH` writes the result to PATH and leaves the artifact alone."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()

import transcript_frames  # noqa: E402

IDS = ['transcript-export-menu', 'transcript-export-menu-sidebar', 'transcript-export-exporting', 'transcript-export-saved', 'transcript-export-failed',
       'transcript-import-project-menu', 'transcript-import-drop',
       'transcript-import-reading', 'transcript-import-preview', 'transcript-import-preview-dropped', 'transcript-import-importing', 'transcript-import-engine-menu', 'transcript-import-preview-no-engine',
       'transcript-import-error-too-large', 'transcript-import-error-too-new', 'transcript-import-error-unreadable', 'transcript-import-error-key-missing',
       'transcript-import-preview-dropped-narrow', 'transcript-import-error-key-missing-narrow',
       'transcript-imported-thread', 'transcript-imported-thread-narrow']
assert len(IDS) == 21 and len(set(IDS)) == 21
ANCHOR = 'pc-k36-unreadable'
frames = {f[0]: f for f in transcript_frames.build(src)}
assert sorted(frames) == sorted(IDS), set(frames) ^ set(IDS)

out = src
n0 = src.count('<section id=')


def edit_sec(text, sid, fn):
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S)
    assert m, sid
    return text[:m.start()] + fn(m.group(0)) + text[m.end():]


# ---------------------------------------------------------------- pc-b43-*: follow the code
B43_OLD = re.compile(r'Beta, built this sprint: a transcript file does not exist yet \(the export is core work\)\. Today a file dropped on the composer is uploaded as an ordinary attachment, and the box only draws a dashed outline while something is over it\. The file name and ending in the frames are placeholders until the export is built\.')
B43_NEW = ('Beta: the file now exists (Export transcript, transcript-export-menu; the service writes it, and it ends in .orbyn.json). The route this chip needs, POST /api/threads/{id}/transcripts, is not built yet (Engineering 3). '
           'Until it is, a transcript file dropped on the composer is uploaded as an ordinary attachment, and the box only draws a dashed outline while something is over it. To make a thread of the file instead, see transcript-import-project-menu.')
for sid in ['pc-b43-drag-over', 'pc-b43-dropped', 'pc-b43-dropped-many', 'pc-b43-rejected', 'pc-b43-narrow']:
    def fix(sec, sid=sid):
        if 'Beta: the file now exists' in sec:
            return sec
        assert len(B43_OLD.findall(sec)) == 1, sid
        sec = B43_OLD.sub(lambda m: B43_NEW, sec)
        if sid in ('pc-b43-rejected', 'pc-b43-narrow'):
            for a, b, n in [('redirect-loop.transcript', 'redirect-loop.orbyn.json', None), ('notes.transcript', 'notes.orbyn.json', None), ('all-hands.transcript', 'all-hands.orbyn.json', None),
                            ('Made by a newer Orbyn. Update Orbyn to read it.', 'This transcript was made by a newer Orbyn.', None),
                            ('This isn’t a transcript Orbyn can read.', 'This file is not an Orbyn transcript.', None),
                            ('Files can be up to 50 MiB.', 'A transcript is at most 2 MiB.', None),
                            ('or it is over the 50 MiB a file may be', 'or it is over the 2 MiB a transcript may be (the sentences are the service’s own)', None)]:
                sec = sec.replace(a, b)
            assert '50 MiB' not in sec and '.transcript' not in sec, sid
        return sec
    out = edit_sec(out, sid, fix)

# ---------------------------------------------------------------- pc-k36-*: one sentence
K36_ADD = ' A thread made from a transcript file is not this: its messages are in the thread itself (transcript-imported-thread).'
for sid in ['pc-k36-earlier', 'pc-k36-unreadable']:
    def fix(sec, sid=sid):
        if K36_ADD in sec:
            return sec
        m = re.search(r'(Every name and number in the frame is a sample\.)(</p>)', sec)
        assert m, sid
        return sec[:m.end(1)] + K36_ADD + sec[m.start(2):]
    out = edit_sec(out, sid, fix)

# ---------------------------------------------------------------- new frames
added = 0
prev = ANCHOR
for sid in IDS:
    _, title, desc, body = frames[sid]
    sec = '<section id="%s"><h2>%s<span class="sbb-label">Beta</span></h2><p>%s</p>%s</section>' % (sid, title, desc, body)
    assert sec.count('<section') == 1 and sec.count('<div') == sec.count('</div>'), sid
    pat = re.compile(r'<section id="%s">.*?</section>' % re.escape(sid), re.S)
    if pat.search(out):
        assert len(pat.findall(out)) == 1
        out = pat.sub(lambda m: sec, out, count=1)
        tp = re.compile(r'<a href="#%s">[^<]*</a>' % re.escape(sid))
        assert len(tp.findall(out)) == 1, sid
        out = tp.sub(lambda m: '<a href="#%s">%s</a>' % (sid, title), out, count=1)
    else:
        m = re.search(r'<section id="%s">.*?</section>' % re.escape(prev), out, re.S)
        assert m, prev
        out = out[:m.end()] + sec + out[m.end():]
        tp = re.compile(r'(<a href="#%s">[^<]*</a>)' % re.escape(prev))
        assert len(tp.findall(out)) == 1, prev
        out = tp.sub(lambda m: m.group(1) + '<a href="#%s">%s</a>' % (sid, title), out, count=1)
        added += 1
    prev = sid
mm = re.search(r'(\d+) screens, each drawn', out)
n = int(mm.group(1))
assert n0 == out.count('<section id=') - added
if added:
    assert n == n0, (n, n0)
    out = out.replace('%d screens, each drawn' % n, '%d screens, each drawn' % (n + added), 1)
for sid in IDS:
    assert len(re.findall(r'<section id="%s">' % re.escape(sid), out)) == 1, sid
    assert len(re.findall(r'<a href="#%s">' % re.escape(sid), out)) == 1, sid
if out == src:
    print('Transcript frames already applied: nothing to do')
    sys.exit(0)
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d -> %d screens, %d new' % (OUT, n0, n0 + added, added))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d new, %d -> %d screens' % (added, n0, n0 + added))
