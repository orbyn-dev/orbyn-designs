"""Final visual pass, Components (2026-11-12). Idempotent; run from the repo root.
Edits artifacts/components.html only. Sections (plus the avatar chips in status): buttons, inputs, menus, dialogs, toasts, states, shells,
terminal-input, library-rows, panel-header, tool-call-rows, model-picker, thread-row, tool-list-rows,
error-row, time-duration, logo-family (the 17 not covered by the 1K pass)."""
P = 'artifacts/components.html'
h = open(P, encoding='utf-8').read()


def span(i):
    s = h.index('<section id="%s"' % i)
    return s, h.index('</section>', s) + 10


def sub(i, old, new, count=1):
    """Replace old by new inside section i; no-op when already done."""
    global h
    s, e = span(i)
    t = h[s:e]
    if old not in t:
        assert new in t, (i, old[:70])
        return
    h = h[:s] + t.replace(old, new, count) + h[e:]


# ---- CSS (one block, after the 1K block)
CSS_MARK = '/* final pass components */'
CSS = (CSS_MARK +
       # D1 inputs: the page-header class .ph (padding 22px 28px 6px, flex) also matched the placeholder span
       '.fld .inp .ph,.pe-tin.ph{display:inline;padding:0;gap:0;align-items:normal}'
       # the textarea keeps its text at the top (.fld .inp centred it)
       '.fld .inp.tarea{align-items:flex-start;padding-top:10px}'
       # D2 menus: the app tooltip class .tip is position:absolute; the specimen needs an in-flow tooltip
       '.cmp-tip{background:var(--btn);color:var(--btnt);font-size:11.5px;padding:5px 8px;border-radius:7px;width:max-content}'
       # D3 time-duration: the 16 px rounded .app wrapper clipped the ends of the last row's bottom rule
       '.cmp-demo .app:has(>.tbl){overflow:visible;border-radius:0}'
       # D4 model-picker: no edge in Dark and Dim (shadow black on black)
       '.cmp-demo .mpick{outline:1px solid var(--line2);outline-offset:-1px}'
       # D5 panel-header: the 44 px header floated on the page with no surface; show it on its panel surface
       '#panel-header .app{background:var(--main);border-radius:12px;overflow:hidden;box-shadow:0 0 0 1px var(--line2)}'
       '#panel-header .cmp-demo{background:transparent}'
       # D6 buttons: white text on the orange-to-rose accent gradient measured 2.85:1 in Dark
       '.app[data-th="dark"] span.btn.accent{color:#0a0a0a}'
       # D7 status: white initials on the green, blue and purple avatar fills measured 3.30 to 3.96:1; near-black passes on all three (5.0 to 6.0)
       'span.avatar{color:#0a0a0a}')
K1K = '/* final pass 1k */'
assert K1K in h
if CSS_MARK in h:           # re-run: rewrite our block in place
    a = h.index(CSS_MARK)
    h = h[:a] + CSS + h[h.index(K1K):]
else:
    h = h.replace(K1K, CSS + K1K, 1)

# ---- buttons: the dimmed primary said "Saving" at 2.65:1; the busy Saving state is drawn in States, this one is the saved/disabled primary
sub('buttons', '<span class="btn dis">Saving</span>', '<span class="btn dis">Saved</span>')

# ---- menus: tooltip no longer covers the Theme header
sub('menus', '<span class="tip">Pinned · ⌘⇧P</span>', '<span class="cmp-tip">Pinned · ⌘⇧P</span>')

# ---- toasts: no invented progress number
sub('toasts', 'Exporting lyric-video.mp4 · 42%', 'Exporting lyric-video.mp4')
sub('toasts', 'Exporting lyric-video.mp4…', 'Exporting lyric-video.mp4')

# ---- library-rows: no orphan word on the secret row
sub('library-rows', 'secret · value on this computer', 'secret · on this computer')

# ---- tool-call-rows: a plan update is not 0.0 s
sub('tool-call-rows', '<span class="du">0.0s</span>', '<span class="du">0.1s</span>', 2)
sub('tool-call-rows', 'aria-label="Updated plan · 2 of 5 done 0.0s"', 'aria-label="Updated plan · 2 of 5 done 0.1s"')

sub('tool-call-rows', '<span>30 px, icon 16 px, verb in ink, object in muted, time right-aligned</span>',
    '<span>26 px (44 px on the phone), icon 13 px, verb and icon in muted, object in mono, time right-aligned</span>')

# ---- model-picker: quota claims only for Codex; the Claude line talks about tokens
sub('model-picker', 'Deepest reasoning. Slower and uses more of your limit.', 'Deepest reasoning. Slower, and uses more tokens.')

# ---- error-row: the spec says the icon is red
sub('error-row', '<div class="banner err" role="alert" style="width:420px"><svg class="ic sm" aria-hidden="true">',
    '<div class="banner err" role="alert" style="width:420px"><svg class="ic sm" aria-hidden="true" style="color:var(--red)">')

# ---- time-duration: wider table so "3m 12s" does not wrap alone
sub('time-duration', '<div class="tbl" style="width:520px">', '<div class="tbl" style="width:640px">')

open(P, 'w', encoding='utf-8').write(h)
print('ok')
