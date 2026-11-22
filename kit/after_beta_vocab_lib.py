"""Shared by fix_engineer_after_beta_vocab.py and fix_crew_after_beta_vocab.py: ONE vocabulary, Beta / Planned (lead ruling, 2026-11-22).

convert(text, sid, field) rewrites every "After the beta" / "after the beta" in one piece of page text:
  a-pill   an element whose whole text is the phrase (status pill or label)            -> Planned
  a-title  a heading, TOC link, title or aria-label (inside a tag or a heading/link)   -> Planned
  b        prose that uses the phrase as a status label                                -> Planned (no promise of a time)
Wording rules: "come(s) after the beta" -> "are/is Planned"; "Planned, after the beta" -> "Planned".
Every change is appended to LOG as (sid, field, kind, old context, new context). Nothing else is touched.
"""
import re

LOG = []

_RX = re.compile(r'(?P<pl>Planned, )?(?P<cm>comes? )?[Aa]fter the beta')


def _inside_tag(text, pos):
    return text.rfind('<', 0, pos) > text.rfind('>', 0, pos)


def _in_open(text, pos, tag, close):
    return text.rfind('<' + tag, 0, pos) > text.rfind(close, 0, pos)


def _plain(t):
    t = re.sub(r'(?:<[^>]*>)+', ' › ', t)
    t = re.sub(r'^[^<>]*>', '', t)       # the end of a tag cut by the window
    t = re.sub(r'<[^>]*$', '', t)        # the start of a tag cut by the window
    return re.sub(r'\s+', ' ', t)


def _ctx(text, a, b, new=None, n=34):
    """Readable context for the change log: the text (tags removed) around the phrase, old and new."""
    left = _plain(text[max(0, a - 400):a])
    right = _plain(text[b:b + 400])
    left = re.split(r'[Aa]fter the beta', left)[-1][-n:]       # the neighbours that change too are their own rows
    right = re.split(r'[Aa]fter the beta', right)[0][:n]
    return left, right


def convert(text, sid, field):
    out = []
    last = 0
    for m in _RX.finditer(text):
        a, b = m.span()
        if m.group('cm'):
            new = ('are' if m.group('cm').startswith('come ') else 'is') + ' Planned'
        else:
            new = 'Planned'
        if text[b:b + 2] == '</' and not _in_open(text, a, 'h2', '</h2>') and not _in_open(text, a, 'h4', '</h4>') and not _in_open(text, a, 'a ', '</a>') and not _in_open(text, a, 'p', '</p>') and not _in_open(text, a, 'li', '</li>') and not _in_open(text, a, 'small', '</small>') or (text[a - 1:a] == '>' and text[b:b + 2] == '</'):
            kind = 'a-pill'
        elif _inside_tag(text, a) or _in_open(text, a, 'h2', '</h2>') or _in_open(text, a, 'h4', '</h4>') or _in_open(text, a, 'a ', '</a>'):
            kind = 'a-title'
        else:
            kind = 'b'
        old = m.group(0)
        left, right = _ctx(text, a, b)
        LOG.append((sid, field, kind, left + old + right, left + new + right))
        out.append(text[last:a])
        out.append(new)
        last = b
    out.append(text[last:])
    return ''.join(out)
