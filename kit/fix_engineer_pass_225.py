#!/usr/bin/env python3
"""Engineer, pass 225: the Files explorer's untrusted-folder refusal, drawn from explorer-op-refused-session.

Read against orbyn-engineering origin/main 931d17153 (and the #1959 change, 620c98fd4, which adds
CoreError::FolderUntrustedFiles and the_file_action_refusals_use_their_own_sentences_and_codes).

  engineer-designs.html:
    R1 refused   explorer-op-refused-untrusted, directly after explorer-op-refused-session: the same
                 window, thread, open row-name field after it closes, approval card, "Waiting for you"
                 header, composer placeholder and toast pattern, with the service's own untrusted-folder
                 sentence. Only the title, caption and toast text differ.

Idempotent: does nothing once the pin "Pass 225 (app origin/main 931d17153)" is in engineer-designs.html.
--out-eng PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the one new section and its one table-of-contents entry identical; ids and
order of every existing section stable, and every existing section byte-identical."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
P_ENG = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')

SID = 'explorer-op-refused-untrusted'
TITLE = 'Create, rename or delete: the folder is not trusted'
SIB = 'explorer-op-refused-session'
SIB_TITLE = 'Create, rename or delete: the thread is running'
PIN = 'Pass 225 (app origin/main 931d17153)'

CAPTION = (
    'Planned: a thread or worktree whose folder the person has not trusted. The service refuses every create, rename and delete with '
    '“Trust this folder before changing files in it.” (CoreError::FolderUntrustedFiles in crates/orbyn-core/src/error.rs, code folder_untrusted, '
    'status 403; crates/orbyn-core/src/project/explorer/tests/write.rs the_file_action_refusals_use_their_own_sentences_and_codes asserts the sentence '
    'and the code; untrusted_unknown_and_running_targets_refuse_mutation covers the refusal itself) and nothing changes. The refusal is a toast, '
    '“Couldn’t rename it.” and the service’s sentence, the same pattern as explorer-op-refused-session; the field closes and the old name returns. '
    'The sentence is the service’s own: it ends with a full stop, and it tells the person what to do, but it does not name where a folder is trusted, '
    'so this frame draws no button or link for it. Opening a file and reading the tree still work in an untrusted folder; only create, rename and delete '
    'refuse. Web: no screen calls the file actions yet (R1), so this frame stays Planned like the others of this family. Read from the source with git show; '
    'the app was not run. App: orbyn-engineering #1959.'
)
OLD_TOAST = 'Couldn’t rename it. This worktree has an active session.'
NEW_TOAST = 'Couldn’t rename it. Trust this folder before changing files in it.'

# The caption is plain text: no markup, and no em dash.
assert '<' not in CAPTION and '>' not in CAPTION
assert '—' not in CAPTION and '–' not in CAPTION


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


def sec_map(text):
    return {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', text, re.S)}


def sec_ids(text):
    return re.findall(r'<section id="([^"]+)"', text)


E = open(P_ENG, encoding='utf-8').read()
before = sec_map(E)
before_ids = sec_ids(E)
before_toc = re.search(r'<nav class="toc".*?</nav>', E, re.S).group(0)
before_toc_links = re.findall(r'<a href="#[^"]+">[^<]*</a>', before_toc)

if PIN in E:
    assert E.count(PIN) == 1
    assert SID in sec_map(E), 'pin present but %s is missing' % SID
    assert ('<a href="#%s">%s</a>' % (SID, TITLE)) in before_toc
    print('already applied: nothing to do; sections %d, toc entries %d' % (len(before), len(before_toc_links)))
    sys.exit(0)

assert E.count(PIN) == 0
assert SID not in E and TITLE not in E, 'a section or title for pass 225 is already present without its pin'
assert SIB in before and len(re.findall(r'<section id="%s">' % re.escape(SIB), E)) == 1

SESS = before[SIB]
old_h2 = re.search(r'<h2>.*?</h2>', SESS, re.S).group(0)
assert old_h2.count(SIB_TITLE) == 1 and old_h2.count('sbb-label">Planned') == 1
new_h2 = old_h2.replace(SIB_TITLE, TITLE, 1)
assert new_h2.count(TITLE) == 1 and new_h2.count(SIB_TITLE) == 0
assert new_h2.count('sbb-label">Planned') == 1, 'the Planned chip and badge markup changed'

stage = SESS[SESS.index('<div class="stage">'):]
assert stage.endswith('</section>') and stage.count('<div class="stage">') == 1
assert stage.count('class="app ') == 1
assert stage.count(OLD_TOAST) == 1 and stage.count(NEW_TOAST) == 0
assert stage.count('<div class="ask apr" role="group" aria-label="Approval needed">') == 1

# The thread's own header is copied unchanged (title, branch, status and actions).
header = SESS[SESS.index('<div class="ph bar">'):SESS.index('<div class="tl">')]
assert header and stage.count(header) == 1 and 'Fix login redirect' in header

# The sibling's chat is the backdrop: the approval card, "Waiting for you" header and the
# composer placeholder stay exactly as drawn; only the toast text changes in the stage.
assert stage.count('Approval needed') == 1
assert stage.count('Waiting for you') == 1
assert stage.count('Waiting for approval') == 1
assert stage.count('Type a reply to decline with feedback') == 1

new_stage = stage.replace(OLD_TOAST, NEW_TOAST, 1)
assert new_stage.count(NEW_TOAST) == 1 and new_stage.count(OLD_TOAST) == 0
assert new_stage.count('Approval needed') == 1
assert new_stage.count('Waiting for you') == 1
assert new_stage.count('Waiting for approval') == 1
assert new_stage.count('class="ask apr"') == 1
assert new_stage.count('Type a reply to decline with feedback') == 1
assert new_stage.count(header) == 1, 'the thread header changed'
# Only the toast text differs from the sibling's picture.
assert new_stage.replace(NEW_TOAST, OLD_TOAST) == stage
assert new_stage.count('role="textbox"') == stage.count('role="textbox"'), 'the closed name field changed'

caption = CAPTION + ' ' + PIN + '.'
assert caption.count(PIN) == 1 and caption.count(CAPTION) == 1
NEW_SECTION = '<section id="%s">%s<p>%s</p>%s' % (SID, new_h2, caption, new_stage)
assert NEW_SECTION.count('<section id="') == 1 and NEW_SECTION.count('</section>') == 1
assert NEW_SECTION.count(' id="') == 1 and NEW_SECTION.count(PIN) == 1
assert NEW_SECTION.count('sbb-label">Planned') == 1
assert NEW_SECTION.count('<a ') == 0
assert NEW_SECTION.count('Approval needed') == 1 and NEW_SECTION.count('Waiting for you') == 1
assert NEW_SECTION.count('Waiting for approval') == 1

sess_link = '<a href="#%s">%s</a>' % (SIB, SIB_TITLE)
new_link = '<a href="#%s">%s</a>' % (SID, TITLE)
assert before_toc.count(sess_link) == 1 and before_toc.count(new_link) == 0
at = before_toc.index(sess_link) + len(sess_link)
new_toc = before_toc[:at] + new_link + before_toc[at:]
assert new_toc.count(new_link) == 1
assert new_toc.replace(new_link, '', 1) == before_toc, 'the table of contents changed beyond the new entry'
assert new_toc.count('<a ') == len(before_toc_links) + 1
at_link = before_toc_links.index(sess_link) + 1
assert re.findall(r'<a href="#[^"]+">[^<]*</a>', new_toc) == \
    before_toc_links[:at_link] + [new_link] + before_toc_links[at_link:]

m = re.search(r'<section id="%s">.*?</section>' % re.escape(SIB), E, re.S)
assert m
out = E[:m.end()] + NEW_SECTION + E[m.end():]
assert out.count(new_link) == 0 and out.count(before_toc) == 1
out = out.replace(before_toc, new_toc, 1)

after = sec_map(out)
after_ids = sec_ids(out)
after_toc = re.search(r'<nav class="toc".*?</nav>', out, re.S).group(0)
after_toc_links = re.findall(r'<a href="#[^"]+">[^<]*</a>', after_toc)

# Counts: exactly one section and one toc entry are new; nothing else is added or removed.
assert len(after) == len(before) + 1, (len(before), len(after))
assert len(after_toc_links) == len(before_toc_links) + 1
assert after_toc == new_toc
assert [i for i in after_ids if i != SID] == before_ids, 'order of existing sections changed'
assert after_ids.index(SID) == before_ids.index(SIB) + 1, 'the new section does not directly follow its sibling'
assert after[SID] == NEW_SECTION
for sid in before:
    assert after[sid] == before[sid], 'existing section changed: %s' % sid
assert out.count(PIN) == 1
assert out.count('<section id="%s">' % SID) == 1
assert out.count(new_link) == 1
# Removing the one new section and the one new toc entry gives the input byte for byte.
assert out.replace(NEW_SECTION, '', 1).replace(new_link, '', 1) == E, 'bytes outside the new section and toc entry changed'


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}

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


assert imbalance(E) == (0, 0), imbalance(E)
assert imbalance(out) == (0, 0), imbalance(out)
assert imbalance(NEW_SECTION) == (0, 0), imbalance(NEW_SECTION)

open(arg('--out-eng') or P_ENG, 'w', encoding='utf-8').write(out)
print('engineer pass 225: %s added after %s' % (SID, SIB))
print('sections: %d -> %d (+%d); toc entries: %d -> %d (+%d); existing sections byte-identical'
      % (len(before), len(after), len(after) - len(before), len(before_toc_links), len(after_toc_links),
         len(after_toc_links) - len(before_toc_links)))
print('new section: Approval needed %d; Waiting for you %d'
      % (NEW_SECTION.count('Approval needed'), NEW_SECTION.count('Waiting for you')))
