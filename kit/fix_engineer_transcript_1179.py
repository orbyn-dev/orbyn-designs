#!/usr/bin/env python3
"""Transcript composer copy after app PR #1179 (Engineer): the frames follow the merged code.

Read against the app (read only, origin/main b953d8732, PR #1179 "composer transcript attach copy matches the frames"):
web/src/features/thread/composer/{TranscriptShelf.tsx,useTranscripts.ts,TranscriptShelf.test.tsx,useTranscripts.test.tsx}, web/src/styles/composer.css (.transcript-note),
web/src/features/thread/transcriptFile/ImportTranscriptDialog.tsx (refusalFor).

What the code now does, and what changes in the frames
- A kept transcript chip is followed by the line "Attached to your next message only." (TranscriptShelf, only when at least one chip is kept; not for a reading or refused chip). It was a design addition marked
  "proposed"; it is built, so pc-b43-dropped loses that marking. The line is in pc-b43-dropped, -dropped-many, -narrow, transcript-attach-dropped-count and transcript-attach-reading-narrow (all Beta except the dropped-count frame,
  whose Planned mark is the left-out count, not the line).
- desktop_required AND person_required both give "This action is only available in the desktop app." in the composer, the sentence the import sheet already showed for both. The composer no longer says
  "Sign in on this computer to add a transcript." and desktop_required no longer falls to the generic "Couldn’t read this transcript.". So transcript-attach-error-key (drawn for person_required with the old sentence)
  keeps its id, is retitled "desktop app only" and stands for both codes; transcript-attach-errors-narrow takes the new sentence; transcript-attach-error-failed drops desktop_required from its causes.
- Import sheet frames already show the same sentence for both codes; their captions are made to say the composer agrees now.
Text only: no frame is added or removed, so the screen count and the TOC entries are unchanged (one TOC title changes). Idempotent: does nothing when transcript-attach-error-key is already titled for the desktop app.
`--out PATH` writes to PATH and leaves the artifact alone. All counts asserted; bytes outside the edited sections and the one TOC title are asserted identical."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

NEW_TITLE = 'Composer: transcript refused, desktop app only'
OLD_TITLE = 'Composer: transcript refused, sign in needed'
OLD_SIGN = 'Sign in on this computer to add a transcript.'
if NEW_TITLE in out:
    assert OLD_TITLE not in out and out.count(OLD_SIGN) == 1
    print('already applied: nothing to do')
    sys.exit(0)
assert out.count(OLD_TITLE) == 2  # the TOC link and the heading
n0 = out.count('<section id=')
toc0 = len(re.findall(r'<a href="#[^"]+">', out))
screens0 = re.search(r'(\d+) screens, each drawn', out).group(0)

EDITED = ['pc-b43-dropped', 'pc-b43-narrow', 'pc-b43-rejected', 'transcript-attach-sent', 'transcript-attach-error-key', 'transcript-attach-error-failed',
          'transcript-attach-dropped-count', 'transcript-attach-errors-narrow', 'transcript-import-error-key-missing', 'transcript-import-error-key-missing-narrow']
assert len(EDITED) == len(set(EDITED)) == 10


def sec(text, sid):
    ms = list(re.finditer(r'<section id="%s">.*?</section>' % re.escape(sid), text, re.S))
    assert len(ms) == 1, (sid, len(ms))
    return ms[0]


def once(text, old, new, count=1):
    assert text.count(old) == count, (old[:100], text.count(old))
    return text.replace(old, new)


def edit_sec(text, sid, fn):
    m = sec(text, sid)
    old = m.group(0)
    new = fn(old)
    assert new != old, sid
    assert new.count('<div') - new.count('</div>') == old.count('<div') - old.count('</div>'), sid
    assert new.count('<section') == 1 and new.count('</section>') == 1, sid
    return text[:m.start()] + new + text[m.end():]


DESK = 'This action is only available in the desktop app.'
OLD_SIGN = 'Sign in on this computer to add a transcript.'

# ---- the note line: built, no longer proposed
out = edit_sec(out, 'pc-b43-dropped', lambda t: once(
    t, 'The line under the chip says it goes with the next message only: on send the chip leaves the composer, and the message after it carries no transcript (proposed: the line is new; the chip itself says only the title and the count).',
    'The line under the chip, “Attached to your next message only.”, says it goes with the next message only (built, app PR #1179; it shows under the kept chips and not under a chip being read or refused): on send the chip leaves the composer, and the message after it carries no transcript. The chip itself says only the title and the count.'))
out = edit_sec(out, 'pc-b43-narrow', lambda t: once(
    t, 'A title longer than the line ends in an ellipsis and the full title is its tooltip; the refusal is a short sentence, so it is never cut.',
    'A title longer than the line ends in an ellipsis and the full title is its tooltip, with “Attached to your next message only.” under the kept chip (built); the refusal is a short sentence, so it is never cut.'))
out = edit_sec(out, 'pc-b43-rejected', lambda t: once(
    t, 'two more reasons are drawn in transcript-attach-error-key and transcript-attach-error-failed.',
    'two more are drawn in transcript-attach-error-key (“%s”, for a page with no person key and for one whose key the service does not accept) and transcript-attach-error-failed (anything else).' % DESK))
out = edit_sec(out, 'transcript-attach-sent', lambda t: once(
    t, 'and the composer is empty again: the chip leaves on send, so the next message carries no transcript.',
    'and the composer is empty again: the chip leaves on send, with the line “Attached to your next message only.” that stood under it, so the next message carries no transcript.'))
out = edit_sec(out, 'transcript-attach-dropped-count', lambda t: once(
    t, 'Not built: the composer keeps the count and drops the rest of the answer.',
    'Not built: the composer keeps the count and drops the rest of the answer. Only the left-out count is planned; the line under the chip, “Attached to your next message only.”, is built.'))

# ---- the refusal that was drawn for person_required with the old sentence
KEY_P = ('Attaching is a Person action (the file is untrusted), so the page sends the person key, and two answers mean the service has no person key it accepts: desktop_required (the page has no key at all, a browser tab and not the desktop app) '
         'and person_required (it has a key the service does not accept, as after a restart). The composer maps both to one sentence, “%s”, the sentence the import sheet already showed for both (transcript-import-error-key-missing); '
         'app PR #1179 made the two agree. This frame was drawn for person_required with “%s” and kept its id: it now stands for both codes. '
         'The chip is red with no Add as a file, nothing is attached or sent, and × removes it. The chip stays until it is removed or the message is sent; a send does not clear a refused chip.' % (DESK, OLD_SIGN))
SAMPLE = ' Every name, size and number in the frame is a sample.'


def key_frame(t):
    t = once(t, OLD_SIGN, DESK)  # the chip, before the caption (which quotes the old sentence) goes in
    m = re.search(r'<h2>' + re.escape(OLD_TITLE) + r'(<span class="sbb-label">Beta</span></h2><p>)(.*?)(</p>)', t, re.S)
    assert m
    t = t[:m.start()] + '<h2>' + NEW_TITLE + m.group(1) + KEY_P + SAMPLE + m.group(3) + t[m.end():]
    return t


out = edit_sec(out, 'transcript-attach-error-key', key_frame)
out = once(out, '<a href="#transcript-attach-error-key">%s</a>' % OLD_TITLE, '<a href="#transcript-attach-error-key">%s</a>' % NEW_TITLE)
out = edit_sec(out, 'transcript-attach-error-failed', lambda t: once(
    t, 'the service is not reachable, the thread is gone, the page has no person key (desktop_required), or an answer without an attachment.',
    'the service is not reachable, the thread is gone, an answer without an attachment, or a code the composer has no sentence for. A missing or refused person key is not one of them: it has its own sentence (transcript-attach-error-key).'))


def narrow(t):
    t = once(t, 'The longest refusals in a 640 px window: sign in needed, made by a newer Orbyn and could not be read.',
             'Three refusals in a 640 px window: desktop app only, made by a newer Orbyn and could not be read.')
    t = once(t, 'The three others (not a transcript with Add as a file, over 2 MiB)', 'The two others (not a transcript with Add as a file, over 2 MiB)')
    return once(t, OLD_SIGN, DESK)


out = edit_sec(out, 'transcript-attach-errors-narrow', narrow)

# ---- import sheet frames
out = edit_sec(out, 'transcript-import-error-key-missing', lambda t: once(
    once(t, 'in the same place (the service’s own person_required wording is not shown). The words are the service’s own (the sheet shows its message as it comes); the second line is the sheet’s.',
         'in the same place (the service’s own person_required wording is not shown). The composer chip now says the same sentence for both codes (transcript-attach-error-key), so a transcript dropped on the composer and one chosen here refuse alike. '
         'The sentence is the sheet’s own, mapped from the two codes; there is no second line.'),
    'Choose another file… is not offered,', 'Choose another file… is not offered,'))
out = edit_sec(out, 'transcript-import-error-key-missing-narrow', lambda t: once(
    t, 'Same content as transcript-import-error-key-missing.', 'Same content as transcript-import-error-key-missing; the composer chip uses the same sentence (transcript-attach-error-key).'))

# ---- checks: counts, and nothing outside the edited sections or the one TOC title moved
assert out.count('<section id=') == n0
assert len(re.findall(r'<a href="#[^"]+">', out)) == toc0
assert re.search(r'(\d+) screens, each drawn', out).group(0) == screens0
assert out.count(OLD_SIGN) == 1 and OLD_TITLE not in out  # the one left is quoted in transcript-attach-error-key's caption
assert out.count(DESK) >= 5
for sid in EDITED:
    assert len(re.findall(r'<section id="%s">' % re.escape(sid), out)) == 1


def mask(text):
    for sid in EDITED:
        text = re.sub(r'<section id="%s">.*?</section>' % re.escape(sid), '<section id="%s">MASK</section>' % sid, text, flags=re.S)
    return text.replace(NEW_TITLE, OLD_TITLE)


assert mask(src) == mask(out), 'bytes outside the edited sections changed'
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
    print('wrote %s: %d screens, %d sections edited' % (OUT, n0, len(EDITED)))
else:
    open(PATH, 'w', encoding='utf-8').write(out)
    print('applied: %d screens, %d sections edited' % (n0, len(EDITED)))
