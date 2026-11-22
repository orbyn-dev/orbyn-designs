#!/usr/bin/env python3
"""Engineer page: the ACP start issue as the app now draws it (read only: app origin/main 9bf683476).

App changes checked in the web code:
- #1194 (5f259dc23): providerLabels.ts LABEL_TEXT gained signed_out "Signed out" and start_failed "Start failed". ProviderTable draws every label of the service's provider list
  as a plain chip (set-pill dot) after the Status cell, in the service's order (provider_list.rs entry_of): Unmanaged, then Signed out or Start failed, then Not verified.
  The Status cell is separate: it reads Signed out (auth logged_out, which a signed_out start issue sets) with the sign-in command, else Ready. So an ACP row that is signed out
  shows the word twice (status and label) and a failed one shows Ready beside Start failed. Both are drawn here as the code draws them; see the PR questions.
- #1198 (517dafd1c): the detail banner shows start_issue.message alone (cut at 300 characters), with no "Couldn't run <path>." before it. Without a start_issue the old
  path + problem form stays. The Login row reads Not signed in with Copy sign-in command (ProviderDetail.tsx).
- Not built: the Version row note, and any start state in the picker (ModelPicker.tsx) or on the Welcome row (welcomeModel.ts); no ACP engine has a detail page
  (providerDetailFamily.ts: claude, codex, opencode). Those frames stay Planned.
- Mode refusal for a managed:false engine (unmanaged-modes): the service refuses only an engine whose modes are exactly No approvals (never_asks, Cursor); an ACP engine with
  managed:false offers every mode (permission_modes::offered), so it is not refused. Those frames are untouched, still Planned.

Idempotent: does nothing once the new wording is in. `--out PATH` writes to PATH and leaves the artifact alone. All counts asserted; the bytes outside the changed sections
(and outside the changed TOC lines) are asserted identical; no frame is added or removed, so the screen count is unchanged."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
OUT = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
src = open(PATH, encoding='utf-8').read()
out = src

if 'orbyn-engineering #1187, #1194, #1198' in src:
    print('already applied: nothing to do')
    sys.exit(0)

SEC_RE = re.compile(r'<section id="([^"]+)">(.*?)</section>', re.S)
n_sections = len(re.findall(r'<section id=', src))
assert n_sections == len(SEC_RE.findall(src))
changed = set()
toc_changed = set()
pictures = set()


def edit_sec(sid, fn):
    global out
    ms = [m for m in SEC_RE.finditer(out) if m.group(1) == sid]
    assert len(ms) == 1, (sid, len(ms))
    m = ms[0]
    new = fn(m.group(0))
    if new != m.group(0):
        changed.add(sid)
        out = out[:m.start()] + new + out[m.end():]


def edit(sid, old, new, count=1):
    def f(s):
        assert s.count(old) == count, (sid, old[:100], s.count(old))
        return s.replace(old, new)
    edit_sec(sid, f)


def toc_set(sid, planned):
    global out
    sec = [m.group(0) for m in SEC_RE.finditer(out) if m.group(1) == sid][0]
    h2 = re.match(r'<section id="[^"]+"><h2>(.*?)</h2>', sec).group(1)
    base = re.sub(r'<span class="sbb-label">[^<]*</span>', '', h2)
    base = re.sub(r' \(Planned\)$', '', base)
    new = '<a href="#%s">%s</a>' % (sid, base + (' (Planned)' if planned else ''))
    ms = list(re.finditer(r'<a href="#%s">[^<]*</a>' % re.escape(sid), out))
    assert len(ms) == 1, (sid, len(ms))
    if ms[0].group(0) != new:
        toc_changed.add(sid)
        out = out[:ms[0].start()] + new + out[ms[0].end():]


def set_label(sid, new):
    def f(sec):
        m = re.match(r'(<section id="[^"]+"><h2>)(.*?)(</h2><p>)(Beta|Planned)(\. )', sec)
        assert m, sid
        h2 = re.sub(r'<span class="sbb-label">[^<]*</span>', '', m.group(2))
        h2 = re.sub(r' \(Planned\)$', '', h2)
        return m.group(1) + h2 + '<span class="sbb-label">%s</span>' % new + m.group(3) + new + m.group(5) + sec[m.end():]
    edit_sec(sid, f)
    toc_set(sid, new == 'Planned')


# ---------------------------------------------------------------- pictures: the chips of a list row
CHIP = '<span class="st %s"><i class="sd"></i>%s</span>'
ROW_RE = re.compile(r'(<span style="display:flex;gap:6px;flex-wrap:wrap;[^"]*">)((?:<span class="st[^"]*"><i class="sd"></i>[^<]*</span>|<span class="mono[^>]*>[^<]*</span>)+)(</span>)')


def rows_of(sec):
    st = sec.index('class="stage"')
    return [m for m in ROW_RE.finditer(sec) if m.start() > st]


def opening(m, wrap):
    """The chip row's opening tag; `wrap` caps its width so the chips wrap onto a second line instead of squeezing the note (the row's note keeps a readable width)."""
    return m.group(1) if not wrap else m.group(1)[:-2] + ';max-width:%dpx">' % wrap


def chips_signed_out(sid, wrap=None):
    """A signed-out ACP row: the Signed out status (auth logged_out) and the command, then the labels Unmanaged, Signed out, Not verified."""
    n = [0]

    def f(sec):
        parts, last = [], 0
        for m in rows_of(sec):
            inner = m.group(2)
            if CHIP % ('', 'Not verified') not in inner or CHIP % ('', 'Signed out') not in inner:
                continue
            assert inner.count('Signed out') == 1
            new = inner.replace(CHIP % ('', 'Not verified'), CHIP % ('', 'Signed out') + CHIP % ('', 'Not verified'))
            parts.append(sec[last:m.start(1)] + opening(m, wrap) + new)
            last = m.end(2)
            n[0] += 1
        return ''.join(parts) + sec[last:]
    edit_sec(sid, f)
    return n[0]


def chips_failed(sid, wrap=None):
    """A failed ACP row: the Status cell reads Ready (auth is untouched by a failed start), then the labels Unmanaged, Start failed, Not verified."""
    n = [0]

    def f(sec):
        parts, last = [], 0
        for m in rows_of(sec):
            inner = m.group(2)
            mm = re.match(r'<span class="st (?:err)?"><i class="sd"></i>Start failed</span>', inner)
            if not mm:
                continue
            assert CHIP % ('', 'Not verified') in inner
            rest = inner[mm.end():].replace(CHIP % ('', 'Not verified'), CHIP % ('', 'Start failed') + CHIP % ('', 'Not verified'))
            parts.append(sec[last:m.start(1)] + opening(m, wrap) + CHIP % ('ok', 'Ready') + rest)
            last = m.end(2)
            n[0] += 1
        return ''.join(parts) + sec[last:]
    edit_sec(sid, f)
    return n[0]


# ---------------------------------------------------------------- the captions' start issue paragraph
SENT = ('Sentences: “&lt;Name&gt; isn’t signed in. Run &lt;command&gt;, then try again.” (no command: “&lt;Name&gt; isn’t signed in. Sign in with its own app, then try again.”) '
        'and “Couldn’t run &lt;Name&gt;. &lt;reason&gt;.”, the reason being “The agent did not answer its handshake” or “The agent did not open a session”. The sentence is Orbyn’s own, never agent output; '
        'the forms with the program’s path and an exit code need the spawn layer and are Planned, not drawn.')
SHORT_NEW = ('Start issue (merged, orbyn-engineering #1187, #1194, #1198; app origin/main 9bf683476): the service sends start_issue and the labels signed_out and start_failed. '
             'The web draws the row note (the message), the Signed out status with its command, the Signed out and Start failed chips (providerLabels.ts, #1194), the detail banner with the message alone '
             '(#1198: no “Couldn’t run &lt;path&gt;.” before it) and the Login row. Planned: the Version row note and any start state in the picker or on the Welcome row (neither reads start_issue). ' + SENT)
LONG_NEW = ('Start issue (merged, orbyn-engineering #1187, #1194, #1198; app origin/main 9bf683476): EngineStatus.start_issue {kind: signed_out | failed, message, at} and the labels signed_out and start_failed are in the service; '
            'for signed_out the auth becomes logged_out. ' + SENT + ' What Settings · Providers draws from it today (ProviderTable.tsx, ProviderDetail.tsx, providerLabels.ts): the row’s note is the message in place of the program name; '
            'a signed-out engine reads the Signed out status with its sign-in command when it has one; the labels (Unmanaged, then Signed out or Start failed, then Not verified, a plain chip each) follow the status, '
            'so a signed-out ACP row says Signed out twice and a failed one reads Ready beside Start failed (the status cell does not read start_issue); '
            'the detail shows the message alone in the error banner with Check again (#1198), and the Login row reads Not signed in with Copy sign-in command. '
            'Planned, because the web does not draw it: the Version row note, and any start state in the engine picker or on the Welcome row. No ACP engine has a detail page in the app yet (providerDetailFamily.ts).')

SI_RE = re.compile(r'Start issue \(merged, orbyn-engineering #1187\):.*', re.S)
n_long = n_short = 0
for m in list(SEC_RE.finditer(out)):
    sid, body = m.group(1), m.group(2)
    cm = re.search(r'<p>(.*?)</p>', body, re.S)
    if not cm:
        continue
    hits = SI_RE.findall(cm.group(1))
    if not hits:
        continue
    assert len(hits) == 1, sid
    if hits[0].startswith('Start issue (merged, orbyn-engineering #1187): EngineStatus.start_issue'):
        new = LONG_NEW
        n_long += 1
    else:
        new = SHORT_NEW
        n_short += 1
    def swap(s, new=new):
        i = s.index('<p>') + 3
        j = s.index('</p>', i)
        return s[:i] + SI_RE.sub(lambda _m: new, s[i:j]) + s[j:]
    edit_sec(sid, swap)
assert (n_long, n_short) == (8, 13), (n_long, n_short)
assert not SI_RE.search(out)

# ---------------------------------------------------------------- list frames the web now draws (Beta)
ENGINE_HOST = ' The Engine host group under the rows is Planned, as its chip says (the host runs no ACP family yet; see enginehost-list).'

# engine-acp-list-signed-out: already Beta; the Signed out chip is now drawn beside the status
assert chips_signed_out('engine-acp-list-signed-out', 300) == 6
pictures.add('engine-acp-list-signed-out')
edit('engine-acp-list-signed-out',
     'Beta: the app draws the note, the Signed out status and the command. The new Signed out label itself is not drawn (providerLabels.ts has no word for it, so the app adds an empty chip beside the status); this frame leaves that chip out.',
     'Beta: the app draws the note, the Signed out status and the command, then the labels as plain chips (Unmanaged, Signed out, Not verified, in the service’s order). '
     'The Signed out label (providerLabels.ts, #1194) repeats the status word, so an ACP row says Signed out twice; Codex, which has no start issue here, shows the status alone.')

# engine-acp-list-failed
set_label('engine-acp-list-failed', 'Beta')
assert chips_failed('engine-acp-list-failed', 300) == 6
pictures.add('engine-acp-list-failed')
edit('engine-acp-list-failed', 'A failed start of an ACP engine is the agreed shape: a start issue of kind failed', 'A failed start of an ACP engine is a start issue of kind failed')
edit('engine-acp-list-failed', 'a provider label (here Start failed; the service sends start_failed, and the app has no word for it yet). The row’s note is the issue message, in one line;',
     'a provider label (here Start failed, a plain chip: providerLabels.ts, #1194). The row’s note is the issue message, in one line; the Status cell still reads Ready, because it does not read start_issue, and the engine stays in its group (here More engines);')
edit('engine-acp-list-failed', 'Below, the engine host group for the Codex and ACP families, Planned (the Rust hub has claude and cursor slots only).',
     'Below, the engine host group for the Codex and ACP families is Planned (the Rust hub has claude and cursor slots only): its chip says so, and the rest of the frame is built.')

# engine-acp-list-failed-narrow
set_label('engine-acp-list-failed-narrow', 'Beta')
assert chips_failed('engine-acp-list-failed-narrow', 200) == 2
pictures.add('engine-acp-list-failed-narrow')
edit('engine-acp-list-failed-narrow', 'the labels never truncate and Try again stays on its row.',
     'the labels never truncate and Try again stays on its row. A failed row reads Ready (the Status cell does not read start_issue), then Unmanaged, Start failed and Not verified as plain chips.' + ENGINE_HOST)

# acp-status-list-mixed
set_label('acp-status-list-mixed', 'Beta')
assert chips_signed_out('acp-status-list-mixed', 300) == 2
assert chips_failed('acp-status-list-mixed', 300) == 1
pictures.add('acp-status-list-mixed')
edit('acp-status-list-mixed',
     'Signed out is built for an ACP engine (a start issue of kind signed_out sets auth to logged out, orbyn-engineering #1187). Planned: the Start failed label, which the app has no word for (providerLabels.ts), so a failed engine reads Ready there today; a row’s note',
     'Signed out and Start failed are built (orbyn-engineering #1187, #1194): a signed-out row reads the Signed out status and then the label chip Signed out; a failed row reads Ready (the Status cell does not read start_issue) and then Start failed, a plain chip; a row’s note')
edit('acp-status-list-mixed', 'Factory Droid Signed out (no command: its key comes from its environment), Oh My Pi Start failed,', 'Factory Droid Signed out (no command: its key comes from its environment), Oh My Pi Ready with Start failed,')

# acp-status-list-signed-out-narrow: Planned for its arrangement, the chips follow the code
assert chips_signed_out('acp-status-list-signed-out-narrow') == 6
pictures.add('acp-status-list-signed-out-narrow')
edit('acp-status-list-signed-out-narrow', 'style="width:560px;height:930px"', 'style="width:560px;height:970px"')
edit('acp-status-list-signed-out-narrow', 'which the app draws as the status and the row note.',
     'which the app draws as the status, the row note and the Signed out label chip (so the word shows twice, as in engine-acp-list-signed-out).')

# engine-new-list, -list-narrow, -error: the Start failed chip is a plain chip in the app, not red
for sid, n in (('engine-new-list', 1), ('engine-new-list-narrow', 1), ('engine-new-error', 5)):
    edit(sid, '<span class="st err"><i class="sd"></i>Start failed</span>', '<span class="st "><i class="sd"></i>Start failed</span>', n)
    pictures.add(sid)
edit('engine-new-error', 'Each row of the five ACP engines reads the new start-failed sentence and the label Start failed (ProviderLabel start_failed).',
     'Each row of the five ACP engines reads the start-failed sentence and the label Start failed (ProviderLabel start_failed), a plain chip like Can’t start in the app (providerLabels.ts, #1194). '
     'The frame stays Planned: the app lists a failed ACP engine under its own group (More engines) with the Status Ready, not under Found, can’t start, and Pi, Muse Code and OpenCode serve are not in the code.')

# ---------------------------------------------------------------- caption fixes
edit('engine-new-signin', 'Kiro’s row note is the issue message (start_issue, Planned);', 'Kiro’s row note is the issue message (start_issue: the app draws it);')
edit('engine-new-signin', 'the frame stays Planned for the other engines (Pi, Muse Code, OpenCode serve) and their hints.',
     'the frame stays Planned for the other engines (Pi, Muse Code, OpenCode serve) and their hints. The app adds a Signed out label chip beside the status; this frame draws the status only.')
edit('engine-new-kiro-signed-out', 'The Version row’s note is the issue message.',
     'The Version row’s note is the issue message: a design (Planned), the app’s Version row draws no note. The banner shows the message alone, as the app does since #1198.')
edit('engine-new-droid-error', 'The banner is the new start-failed sentence, not the path form.',
     'The banner is the start-failed sentence alone, with no “Couldn’t run &lt;path&gt;.” in front of it (the app, #1198; the path form stays only for an engine with no start issue).')
for sid in ('engine-acp-kiro-states', 'engine-acp-droid-states', 'engine-acp-omp-states', 'engine-acp-vibe-states', 'engine-acp-glm-states', 'engine-acp-kimi-states'):
    edit(sid, 'are the agreed start issue (Planned):', 'come from the start issue the service now sends (orbyn-engineering #1187); the banner shows its sentence alone (#1198):')
    edit(sid, 'the issue message when it is signed out or failed to start.',
         'the issue message when it is signed out or failed to start; that note is a design (Planned), the app’s Version row draws none.')

# ---------------------------------------------------------------- checks
for sid in ('engine-acp-list-failed', 'engine-acp-list-failed-narrow', 'acp-status-list-mixed', 'engine-acp-list-signed-out'):
    assert 'class="sbb-label">Beta<' in [m.group(0) for m in SEC_RE.finditer(out) if m.group(1) == sid][0]
assert 'no word for them' not in out and 'has no word for' not in out
assert 'which doubles the failed sentence' not in out
assert 'The new Signed out label itself is not drawn' not in out
assert out.count('orbyn-engineering #1187, #1194, #1198; app origin/main 9bf683476') == 21


def strip(text):
    text = SEC_RE.sub(lambda m: '<section id="%s"></section>' % m.group(1) if m.group(1) in changed else m.group(0), text)
    return re.sub(r'<a href="#([^"]+)">[^<]*</a>', lambda m: '<a href="#%s"></a>' % m.group(1) if m.group(1) in toc_changed else m.group(0), text)


assert strip(src) == strip(out)
assert [m.group(1) for m in SEC_RE.finditer(src)] == [m.group(1) for m in SEC_RE.finditer(out)]
assert len(re.findall(r'<section id=', out)) == n_sections


def stage(text, sid):
    s = [m.group(2) for m in SEC_RE.finditer(text) if m.group(1) == sid][0]
    return s[s.index('class="stage"'):]


# caption-only frames: the stage HTML is identical
for sid in sorted(changed - pictures):
    assert stage(src, sid) == stage(out, sid), sid
print('changed %d frames (%d pictures, %d caption-only), %d TOC lines:' % (len(changed), len(pictures), len(changed - pictures), len(toc_changed)))
print('pictures:', ' '.join(sorted(pictures)))
print('caption-only:', ' '.join(sorted(changed - pictures)))
print('TOC:', ' '.join(sorted(toc_changed)))
if OUT:
    open(OUT, 'w', encoding='utf-8').write(out)
else:
    open(PATH, 'w', encoding='utf-8').write(out)
