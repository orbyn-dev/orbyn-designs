#!/usr/bin/env python3
"""The 10 input-* and 11 attention-* frames are TARGET DESIGN: "After the beta".

Products Research ruling (matches the terminal-blocks ruling in plan.md): in the beta a terminal block is a command the
app itself runs. Interactive shells (the smart input) and CLI-agent attention in an interactive terminal tab come after
the beta. Same label markup and CSS as kit/fix_claims_sweep_b1.py / b2.py (#236, #237): ids, layout and content are
unchanged; each frame gets the muted "After the beta" label beside its heading and one closing sentence.

Idempotent: a frame that already has the label is skipped. Run from the repository root:
  python3 kit/fix_input_attention_after_beta.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')

INPUT = ('input-single input-multiline input-history input-history-empty input-completions input-completions-flag '
         'input-completions-loading input-completions-none input-paste input-narrow').split()
ATTENTION = ('attention-thread attention-answer attention-answer-yesno attention-password attention-cleared '
             'attention-badge attention-many attention-toast attention-notification attention-notification-password '
             'attention-narrow').split()
S_INPUT = 'Target design: the beta runs app-run blocks, not an interactive shell.'
S_ATTENTION = 'Target design: the beta has no interactive terminal tabs.'

src = open(PATH, encoding='utf-8').read()
if '.sbb-label' not in src:
    sys.exit('label CSS missing: sweep B must be on main first')


def label(sid, sentence):
    global src
    marker = '<section id="%s"' % sid
    if src.count(marker) != 1:
        sys.exit('section %s found %d times' % (sid, src.count(marker)))
    a = src.index(marker)
    b = src.index('</section>', a) + len('</section>')
    sec = src[a:b]
    if 'sbb-label' in sec:
        return 0
    if 'After the beta' in sec or 'Target design' in sec:
        sys.exit('%s already says After the beta / Target design' % sid)
    h_end = sec.index('</h2>')
    if sec[h_end:h_end + len('</h2><p>')] != '</h2><p>':
        sys.exit('no description paragraph after the heading in %s' % sid)
    p_end = sec.index('</p>', h_end)
    sec = (sec[:h_end] + '<span class="sbb-label">After the beta</span>' + sec[h_end:p_end]
           + ' <span class="sbb-note">' + sentence + '</span>' + sec[p_end:])
    src = src[:a] + sec + src[b:]
    return 1


n = sum(label(s, S_INPUT) for s in INPUT) + sum(label(s, S_ATTENTION) for s in ATTENTION)
open(PATH, 'w', encoding='utf-8').write(src)
print('ok: %d target frames carry the label (%d newly)' % (len(INPUT) + len(ATTENTION), n))
