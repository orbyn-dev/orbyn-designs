#!/usr/bin/env python3
"""Engineer Designs: the agent question card drawn as the real app draws it, in the 6 frames that draw it.

Code read (read only): orbyn-dev/orbyn-engineering main 7ae22190 --
  web/src/features/thread/QuestionCard.tsx (markup, labels, keys), QuestionCard.test.tsx,
  web/src/features/thread/composer/Composer.tsx (the card sits in the composer stack, above the composer box),
  web/src/styles/thread-home.css (.question-card, .question, .question-options, .question-key, .question-actions,
  .question-files, .question-attach), web/src/styles/thread-ask.css (.ask-label), web/src/styles/base.css (.btn, .btn-small,
  .btn-quiet, .btn-primary, .status-dot, input).

What the code draws (and the frames now draw): an amber card (warn border and soft warn background) with the label
"The agent asks" and a small amber dot; per question an optional bold header, the question as Markdown, numbered option
buttons (a key, the label, an optional description at the right, the picked one ringed), an "Other answer" box, an
"Attach a file" link; then Dismiss (quiet) and Submit answers (primary). There is no "Something else" row, no "Skip" and
no "Answer" button. The card is above the composer, not inside the transcript.

Only these sections change: question, question-rich-markdown, question-rich-image, question-rich-remote,
question-rich-inert, question-rich-narrow. Everything else in the file is left as it is.
Also: question-rich-remote loses the domain caption and its Planned pill (a remote image is just a link whose text is its
alt text, or Image); in the 5 rich frames the thread header says Waiting on you (as the question frame does) and the thread
has its first message, because the card now sits above the composer and not in the transcript.

Idempotent: a section already in its final form (it contains "Submit answers") is left as it is. From the repository root:
  python3 kit/fix_question_card_chrome.py
"""
import hashlib
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
IDS = ['question', 'question-rich-markdown', 'question-rich-image', 'question-rich-remote', 'question-rich-inert',
       'question-rich-narrow']
src = open(PATH, encoding='utf-8').read()

YOU = '<div class="you">Find out why login sends people back to /home instead of the page they were on.</div>'
WORKING = '<span class="status"><i class="spin" aria-label="Working"></i>Working · 42s</span>'
WAITING = '<span class="status" style="color:var(--amber-text)"><span class="dot amber"></span>Waiting on you</span>'


def bounds(text, sid):
    a = text.index('<section id="%s">' % sid)
    b = text.index('</section>', a) + len('</section>')
    return a, b


def once(sec, old, new, sid):
    assert sec.count(old) == 1, '%s: %r found %d times' % (sid, old[:80], sec.count(old))
    return sec.replace(old, new)


def option(n, label, desc='', picked=False):
    ring = ';box-shadow:inset 0 0 0 2px var(--t1)' if picked else ''
    d = ('<span style="justify-self:end;color:var(--t3);font-size:12px;text-align:right">%s</span>' % desc) if desc else ''
    return ('<div style="display:grid;grid-template-columns:16px auto minmax(0,1fr);align-items:center;column-gap:10px;'
            'padding:10px 14px;border-radius:14px;background:var(--main);color:var(--t1)%s">'
            '<span class="mono t3">%d</span><span>%s</span>%s</div>') % (ring, n, label, d)


def card(header, body, options):
    """The question card as QuestionCard.tsx draws it. header '' = no header (the question text is the legend)."""
    legend = ('<h5 style="margin:0;font-size:13px;font-weight:600;color:var(--t1)">%s</h5>' % header) if header else ''
    return (
        '<div class="ask" role="group" aria-label="Question from the agent" style="flex-direction:column;align-items:stretch;'
        'gap:12px;margin:0 28px 8px;max-width:660px;font-size:13px">'
        '<span class="lab" style="gap:8px"><span class="dot amber" style="width:6px;height:6px"></span>The agent asks</span>'
        '<div class="pc-q" style="border:0;padding:0;background:none;border-radius:0;gap:8px">%s%s'
        '<div style="display:flex;flex-direction:column;gap:6px;margin-top:0">%s</div>'
        '<div class="field" style="border:0;background:var(--main);min-height:36px;margin-top:-2px">Other answer</div></div>'
        '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin-top:6px">'
        '<span style="display:inline-flex;align-items:center;gap:4px;color:var(--t3);font-size:12px">'
        '<svg class="ic sm"><use href="#i-clip"/></svg>Attach a file</span></div>'
        '<div style="display:flex;justify-content:flex-end;gap:8px"><span class="ghost sm" style="background:transparent">Dismiss</span>'
        '<span class="btn sm">Submit answers</span></div></div>'
    ) % (legend, body, options)


DESC_QUESTION = (
    'The card sits above the composer, under the thread. It is labelled “The agent asks” with a small amber dot, lists the choices with a number each, '
    'and has an Other answer box and Attach a file under them. Number keys pick a choice, and Enter submits when the card or a choice has focus and every question has an answer. '
    'A typed answer replaces a picked choice. Dismiss tells the agent that no answer is coming; Submit answers sends the picks. The thread shows amber in the sidebar until it is answered.')

def rich(sid, sec):
    # the old card: <div class="pc-q"><h5>HEADER</h5>BODY<div style="display:flex;gap:8px;...">buttons</div></div>
    m = re.search(r'<div class="tl"><div class="col"><div class="pc-q"><h5>(.*?)</h5>(.*?)'
                  r'<div style="display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end"><span class="ghost">Something else</span>'
                  r'<span class="btn">Use next</span></div></div></div></div>(<div class="ecomp")', sec, flags=re.S)
    assert m, sid + ': old card not found'
    header, body = m.group(1), m.group(2)
    if sid == 'question-rich-remote':
        body, n = re.subn(r'<a ([^>]*)>login-redirect\.png</a> <span class="t3"[^>]*>images\.example\.com</span><span class="st planned".*?</span></p>',
                          r'<a \1>Login redirect mock-up</a></p>', body, flags=re.S)
        assert n == 1, 'remote caption not found'
    if sid == 'question-rich-markdown':
        opts = option(1, 'Use next', picked=True) + option(2, 'Go to /home')
    else:
        opts = option(1, 'Use next', picked=True)
    new = ('<div class="tl"><div class="col">' + YOU + '</div></div>'
           + card(header, body, opts) + m.group(3))
    sec = sec[:m.start()] + new + sec[m.end():]
    sec = once(sec, WORKING, WAITING, sid)
    return sec


def question(sec):
    sid = 'question'
    m = re.search(r'<div class="ask" style="flex-direction:column;align-items:stretch;gap:10px">.*?'
                  r'<span class="ghost">Skip</span><span class="btn">Answer</span></div></div>', sec, flags=re.S)
    assert m, 'question: old card not found'
    old = m.group(0)
    assert 'Something else…' in old and 'Where should people land when' in old
    sec = sec.replace(old, '')
    body = '<p style="margin:4px 0 0;color:var(--t2)">Where should people land when <span class="code">next</span> points outside the app?</p>'
    opts = option(1, 'The home page, /', 'Recommended', picked=True) + option(2, 'The page they were on before signing in')
    c = card('', body, opts)
    sec = once(sec, '</div></div><div class="ecomp">', '</div></div>' + c + '<div class="ecomp">', sid)
    m2 = re.match(r'(<section id="question"><h2>.*?</h2><p>)(.*?)(</p>)', sec, flags=re.S)
    return m2.group(1) + DESC_QUESTION + m2.group(3) + sec[m2.end():]


out = src
for sid in IDS:
    a, b = bounds(out, sid)
    sec = out[a:b]
    if 'Submit answers' in sec:
        continue  # already in its final form
    if sid == 'question':
        sec = question(sec)
    else:
        sec = rich(sid, sec)
        if sid == 'question-rich-remote':
            sec = once(sec, ' The domain shown next to the link is <span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>.', '', sid)
    out = out[:a] + sec + out[b:]

if out != src:
    open(PATH, 'w', encoding='utf-8').write(out)
print('engineer-designs.html md5', hashlib.md5(out.encode('utf-8')).hexdigest(), 'changed' if out != src else 'unchanged')
