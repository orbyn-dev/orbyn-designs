"""Final visual pass, step 3, group device-* (46 frames) (2026-11-13).
Idempotent; run from the repo root. Edits artifacts/engineer-designs.html only.

Frames: every Engineer section whose id starts "device-" (46): launcher, setup (hub .. done), tool versions, picker and device
states, input, agent use, tabs, float, the device tools drawer, permissions, narrow panel and window.

Defects found by the strict by-eye pass (every image opened, Light, Dark, Dim):
  V1  the eight setup frames (hub, platform, tools, installing, failed, access, done) sat in a thread where the agent had already
      opened the iPhone, taken a screenshot and tapped, while the setup says there is no device yet or that agent access is off
  V2  thread status contradicted the thread: the header said "Working" with a spinner while the agent was waiting for a permission
      (device-agent-permission), was paused by the person (device-agent-paused), or had finished with "I lost access" /
      "Devices are off" (device-agent-permission-revoked, device-agent-off); the open thread's row in the left bar spun in all of them
  V3  device-setup-platform-windows: the reason a platform is unavailable ("Needs a Mac with Xcode. This computer runs Windows.")
      read 2.5 to 3.6:1 because the whole card was faded by opacity
  V4  the iOS runtime row offered a primary "Update" button next to "Orbyn does not download or install this"; the Android rows
      for the same situation say "Show steps"; device-tool-versions-steps also said iOS 17.5 against 18.2 everywhere else
  V5  device-booting promised "Usually about 20 seconds", a number nothing measured (and the description said "20")
  V6  device-frozen and device-shutdown: the OS version in the device chip was cut to "i…" and "iOS 18…" beside a long status
  V7  device-agent-driving: the agent says "Tapping Email" while its cursor sits on the Password field
  V8  the device tools drawer and the platform table said "Drawn from the parity notes, not checked on a device" (a design-process
      phrase, in eight frames)
  V9  device-tools-accessibility: "Show elements" is on but the screen draws no outline on any element
"""
import re

P = 'artifacts/engineer-designs.html'
h = open(P, encoding='utf-8').read()


def span(i):
    s = h.index('<section id="%s"' % i)
    return s, h.index('</section>', s) + 10


def sec(i):
    s, e = span(i)
    return h[s:e]


def put(i, t):
    global h
    s, e = span(i)
    h = h[:s] + t + h[e:]


def sub(i, old, new, count=1):
    """Replace old by new inside section i; a no-op when the new text is already there."""
    t = sec(i)
    if old not in t:
        assert new in t, (i, old[:90])
        return
    put(i, t.replace(old, new) if count == 0 else t.replace(old, new, count))


def add_desc(i, sentence):
    t = sec(i)
    if sentence in t:
        return
    k = t.index('</p>')
    put(i, t[:k] + ' ' + sentence + t[k:])


# ------------------------------------------------------------------ CSS (V9)
MARK = '/* Final pass 3, device (2026-11-13)'
CSS = (MARK + ': Show elements outlines every element the device exposes; the reason a platform card is unavailable stays readable. */\n'
       '.pb-card.off{opacity:1}.pb-card.off>svg,.pb-card.off>b{opacity:.55}\n'
       '#device-tools-accessibility .pb-ttl,#device-tools-accessibility .pb-f,#device-tools-accessibility .pb-b,'
       '#device-tools-accessibility .pb-lnk{outline:1.5px dashed var(--t2);outline-offset:2px;border-radius:4px}\n')
if MARK not in h:
    k = h.index('</style>')
    h = h[:k] + CSS + h[k:]

# ------------------------------------------------------------------ V2 thread status in header and left bar
WORKING = '<span class="status"><i class="spin" aria-label="Working"></i>Working · 42s</span>'
ROW = '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><i class="spin" aria-label="Working"></i></span></div>'
STATUS = {
    'done': ('<span class="status"><svg class="ic sm" aria-hidden="true"><use href="#i-check"/></svg>Done · 1m 16s</span>',
             '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n">now</span></div>'),
    'waiting': ('<span class="status"><span class="dot amber"></span>Waiting for you · 8s</span>',
                '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"><span class="dot amber"></span></span></div>'),
    'paused': ('<span class="status"><svg class="ic sm" aria-hidden="true"><use href="#i-pause"/></svg>Waiting for you</span>',
               '<div class="nav sub on"><span class="nm">Fix login redirect</span><span class="n"></span></div>'),
}


def status(i, kind):
    t = sec(i)
    new_h, new_r = STATUS[kind]
    if WORKING not in t:
        assert new_h in t, i
        return
    assert ROW in t, i
    put(i, t.replace(WORKING, new_h, 1).replace(ROW, new_r, 1))


SETUP = ['device-setup-hub', 'device-setup-platform-windows', 'device-setup-tools-ios', 'device-setup-tools-android',
         'device-setup-installing', 'device-setup-failed', 'device-setup-access', 'device-setup-done']
for i in SETUP + ['device-agent-permission-revoked', 'device-agent-off']:
    status(i, 'done')
status('device-agent-permission', 'waiting')
status('device-agent-paused', 'paused')

# ------------------------------------------------------------------ V1 the thread behind the setup frames
STEPS = re.compile(r'<div class="steps">(?:<div class="step">.*?</div>)+</div><div class="say">.*?</div>', re.S)
SAY_SETUP = ('I need a device to look at the sign-in screen. Set one up in the Device tab, then ask me again.')
SAY_OFF = ('Agent access is off, so I cannot open the simulator. Turn on Agent access in the Device tab, '
           'or open the device yourself and I will read screenshots you attach.')
for i in SETUP:
    t = sec(i)
    say = SAY_OFF if i == 'device-setup-done' else SAY_SETUP
    new = '<div class="say">%s</div>' % say
    m = STEPS.search(t)
    if m:
        put(i, t[:m.start()] + new + t[m.end():])
    else:
        assert new in t, i
add_desc('device-setup-hub', 'The thread behind the setup frames says the agent needs a device first: no tool call appears '
         'before a device is set up and agent access is on.')

# ------------------------------------------------------------------ V3 (CSS above): the reason stays at the muted text colour
add_desc('device-setup-platform-windows', 'Only the name and the icon of the unavailable platform are dimmed; the reason stays readable.')

# ------------------------------------------------------------------ V4 the runtime row opens steps; it does not update anything
sub('device-tool-versions', '<span class="ghost">Update</span>', '<span class="ghost">Show steps</span>')
sub('device-tool-versions', 'A row with an update shows Update, which opens the vendor’s steps',
    'A row with an update shows Show steps, which opens the vendor’s steps')
sub('device-tool-versions-steps', '<span class="btn">Update</span>', '<span class="ghost">Hide steps</span>')
def rep(i, olds, new):
    t = sec(i)
    for o in olds:
        if o in t:
            put(i, t.replace(o, new))
            return
    assert new in t, (i, new)


# one wording for the runtime row in both frames: iOS 18.2 everywhere (the steps frame said 17.5); the longer button label
# would wrap the line to three lines, and the row name already says iOS Simulator runtime
rep('device-tool-versions-steps', ['Installed iOS 17.5 · latest iOS 18.4', 'Installed iOS 18.2 · latest iOS 18.4'], 'Installed 18.2 · latest 18.4')
rep('device-tool-versions', ['Installed iOS 18.2 · latest iOS 18.4'], 'Installed 18.2 · latest 18.4')
sub('device-tool-versions-steps', 'Update opens the vendor’s steps in the panel',
    'Show steps opens the vendor’s steps in the panel (open here, so the button reads Hide steps)')

# ------------------------------------------------------------------ V5 no number nothing measured
sub('device-booting', '<span>Usually about 20 seconds</span>', '<span>The last start took 18 seconds</span>')
sub('device-booting', 'After 400 ms the line “Usually 20 seconds” appears; nothing shows for faster starts.',
    'After 400 ms the line says how long this device’s last start took (the app measured it); nothing shows for the first start '
    'of a device or for faster starts.')

# ------------------------------------------------------------------ V6 the OS version leaves the chip when the status is long
for i in ('device-frozen', 'device-shutdown'):
    sub(i, '<b>iPhone 16</b><span class="t3">iOS 18.2</span>', '<b>iPhone 16</b>')
add_desc('device-frozen', 'With a long status the chip drops the OS version so the name is never cut.')

# ------------------------------------------------------------------ V7 the cursor is where the agent says it is tapping
sub('device-agent-driving', '<span class="pb-cur" style="left:96px;top:154px">', '<span class="pb-cur" style="left:96px;top:104px">')

# ------------------------------------------------------------------ V8 no design-process phrase in the product
for i in ['device-tools-appearance', 'device-tools-text', 'device-tools-accessibility', 'device-tools-location',
          'device-tools-permissions', 'device-tools-push', 'device-tools-push-android']:
    sub(i, 'Drawn from the parity notes, not checked on a device', 'Not seen on a real device yet')
sub('device-tools-platforms', 'Not verified means drawn from the parity notes, not yet checked on a device.',
    'Not verified means Orbyn has not yet seen this work on a real device.')

# ------------------------------------------------------------------ V9 description
add_desc('device-tools-accessibility', 'With Show elements on, each element is outlined on the screen.')

# ------------------------------------------------------------------ V2 descriptions
add_desc('device-agent-permission', 'While the request waits, the thread header says Waiting for you and the thread’s row in the left bar '
         'shows the amber dot, not a spinner.')
add_desc('device-agent-paused', 'While the person is in control the thread header says Waiting for you and its row in the left bar '
         'shows no spinner.')
add_desc('device-agent-permission-revoked', 'The agent has finished its turn, so the thread says Done.')
add_desc('device-agent-off', 'The agent has finished its turn, so the thread says Done.')

open(P, 'w', encoding='utf-8').write(h)
print('ok')
