#!/usr/bin/env python3
"""Engineer, pass 218: the Browser design gaps from audit/lowest-parity-families-2026-11-30.md (H37, H8, H17, H5), each drawn as the app draws it.

Read against the app (origin/main 7d73663d9, via git fetch and git show only; see audit/pass-218-browser-gaps.md for every claim, test title and verdict).

  engineer-designs.html, 18 new frames:
    H37 start page (StartView.tsx):      x-browser-start, -recent, -servers, -profile, -private.
    H8  recording (BrowserRecording.tsx): x-browser-recording, -active, -stopping, -saved, -limit, -limit-saved.
    H17 bridge (PageBridge.tsx):          x-browser-chooser-one, -chooser-many, -downloads, -bridge-failed.
    H5  mini player (PreviewFloat.tsx):   browser-float, browser-float-agent, browser-float-connecting.
  2 existing frames get one sentence each, no redraw: x-browser-empty (a design the app does not draw; points to x-browser-start) and
    panel-browser (the recording cue and the float are drawn as built in the new frames).

Idempotent: does nothing once the pin "Pass 218 (app origin/main 7d73663d9)" is in engineer-designs.html. --out-eng PATH writes there and leaves the artifact alone.
All counts asserted; bytes outside the changed and new sections identical; ids of existing sections and their order stable; each new section sits after its closest
sibling and has a table of contents entry."""
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), 'artifacts')
P_ENG = os.path.join(ART, 'engineer-designs.html')


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


E = open(P_ENG, encoding='utf-8').read()
PIN = 'Pass 218 (app origin/main 7d73663d9)'
if PIN in E:
    print('already applied: nothing to do')
    sys.exit(0)


def sub1(s, old, new):
    assert s.count(old) == 1, (old[:100], s.count(old))
    return s.replace(old, new)


S = {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', E, re.S)}
TOC = re.search(r'<nav class="toc".*?</nav>', E, re.S).group(0)


def caption_of(s):
    return re.search(r'<p>.*?</p>', s, re.S)


def set_caption(s, fn):
    cap = caption_of(s)
    return s[:cap.start()] + fn(cap.group(0)) + s[cap.end():]


# ------------------------------------------------------------------------------------------------ the panel, as pb-h36-fields draws it
BASE = S['pb-h36-fields']
HEAD_END = BASE.index('<div class="pbody">')
CHAT_HEAD = BASE[BASE.index('<div class="stage">'):HEAD_END]
CHAT_HEAD = CHAT_HEAD.replace('class="pick" style="opacity:.6"', 'class="pick"')  # the dimmed pickers fall below 4.5:1; the new frames draw them undimmed
assert 'opacity:.6' not in CHAT_HEAD
TAIL = '</div></div></aside></main></div></div></div></section>'


def ic(name, extra=''):
    return '<svg class="ic sm" aria-hidden="true"%s><use href="#i-%s"/></svg>' % (extra, name)


EYE_OFF = ('<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><path d="M10.733 5.076a10.744 10.744 0 0 1 11.205 6.575 1 1 0 0 1 0 .696 10.747 10.747 0 0 1-1.444 2.49"/>'
           '<path d="M14.084 14.158a3 3 0 0 1-4.242-4.242"/><path d="M17.479 17.499a10.75 10.75 0 0 1-15.417-5.151 1 1 0 0 1 0-.696 10.75 10.75 0 0 1 4.446-5.143"/><path d="m2 2 20 20"/></svg>')
HAND = re.search(r'<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><path d="M8 13V6.5.*?</svg>', BASE, re.S).group(0)
STOP_SQ = '<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><rect x="6" y="6" width="12" height="12" rx="1.500"/></svg>'
REC_CIRCLE = '<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/></svg>'
MAX2 = ('<svg class="ic sm" aria-hidden="true" viewBox="0 0 24 24"><path d="M15 3h6v6"/><path d="m21 3-7 7"/><path d="m3 21 7-7"/><path d="M9 21H3v-6"/></svg>')


def icb(label, svg, dim=False, pressed=None, small=False):
    st = ''
    if dim:
        st += 'opacity:.4;'
    if small:
        st += 'width:16px;height:16px;'
    return '<span class="icb" role="button"%s aria-label="%s"%s%s>%s</span>' % (
        '' if pressed is None else ' aria-pressed="%s"' % ('true' if pressed else 'false'),
        label, '' if label.startswith('Close') else ' title="%s"' % label, ' style="%s"' % st if st else '', svg)


def tabstrip(chips):
    out = '<div role="tablist" aria-label="Browser tabs" style="display:flex;align-items:center;gap:6px;padding:0 10px 4px;flex-wrap:wrap">'
    for title, sel in chips:
        out += ('<span class="fchip"%s role="tab" aria-selected="%s">%s%s</span>'
                % (' style="background:var(--sel);color:var(--t1)"' if sel else '', 'true' if sel else 'false', title, icb('Close tab', ic('x'), small=True)))
    return out + icb('New tab', ic('plus')) + icb('New private tab', EYE_OFF) + '</div>'


def bar(url=None, held=False):
    on = url is not None
    addr = ('<div class="urlb"><span class="mono">%s</span></div>' % url) if on else '<div class="urlb"><span class="t4" style="font-size:12px">Search or enter URL</span></div>'
    out = '<div class="browser-bar" style="display:flex;align-items:center;gap:6px;padding:8px 10px">'
    out += icb('Back', ic('left'), dim=not on) + icb('Forward', ic('right'), dim=True) + icb('Reload', ic('refresh'), dim=not on) + addr
    if on:
        out += icb('Pick an element', ic('cursor')) + icb('Give control back' if held else 'Take control', HAND, pressed=held) + icb('More page actions', ic('more'))
    return out + '</div>'


SITE = ('<div class="site"><div style="height:34px;display:flex;align-items:center;gap:8px;padding:0 12px;background:var(--main);border-bottom:1px solid var(--line)">'
        '<b style="font-weight:500;font-size:12px">Acme</b><span class="t3" style="font-size:11.5px;margin-left:auto">Sign in</span></div>'
        '<div style="flex:1;display:grid;place-items:center"><div style="width:200px;display:flex;flex-direction:column;gap:8px"><span class="field" style="height:30px">Email</span>'
        '<span class="field" style="height:30px">Password</span><span class="btn" style="justify-content:center">Sign in</span></div></div>%s</div>')
CURSOR = '<span style="position:absolute;left:150px;top:150px;color:var(--t1)">%s</span>' % ic('cursor')


def site(cursor=False):
    return SITE % (CURSOR if cursor else '')


def wrap(inner):
    return '<div class="pbody"><div style="display:flex;flex-direction:column;min-height:0;flex:1;padding-top:0">%s' % inner


# ---- start page
def start(inner_p, extras=''):
    return (wrap(tabstrip([]) + bar() + '<div class="browser-start" style="flex:1;display:flex;flex-direction:column;align-items:center;gap:8px;padding:40px 18px;color:var(--t3);text-align:center;min-height:0;position:relative">'
                '<h3 style="margin:0;font-size:15px;font-weight:500;color:var(--t1)">No preview yet</h3><p style="margin:0;font-size:12.5px">%s</p>%s</div>' % (inner_p, extras)))


SENTENCE = 'Type a URL above, or run a dev script. Browser-ready localhost servers will show up here automatically.'


def lst(label, rows):
    out = '<ul aria-label="%s" style="display:flex;flex-direction:column;gap:4px;width:100%%;margin:8px 0 0;padding:0;list-style:none">' % label
    for row in rows:
        out += '<li style="display:flex;align-items:center;gap:6px">%s</li>' % row
    return out + '</ul>'


BTN = '<span role="button" style="flex:1;min-width:0;padding:6px 10px;border:1px solid var(--line2);border-radius:9px;color:var(--t1);font-size:12.5px;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span>'


def srv(port, proc, stop):
    return BTN % ('localhost:%s <span>%s</span>' % (port, proc)) + (icb('Stop localhost:%s' % port, STOP_SQ) if stop else '')


# ---- recording strip (BrowserRecording.tsx)
def cbx(label, checked=False, title=None, disabled=False):
    box = '<span role="checkbox" aria-checked="%s" style="width:14px;height:14px;border-radius:4px;border:1.5px solid var(--t3);display:inline-block;flex:none%s"></span>' % ('true' if checked else 'false', ';opacity:.4' if disabled else '')
    return '<label style="display:flex;align-items:center;gap:6px"%s>%s%s</label>' % (' title="%s"' % title if title else '', box, label)


def fps(value=5, disabled=False):
    return ('<label style="display:flex;align-items:center;gap:6px">Max FPS <span class="sel" role="combobox" aria-label="Recording maximum FPS" style="height:24px;font-size:12px%s">%s%s</span></label>'
            % (';opacity:.5' if disabled else '', value, ic('down')))


def rec_button(text, icon, busy=False, disabled=False):
    return '<span class="ghost" role="button" style="height:26px;padding:0 10px;font-size:12px%s"%s>%s%s</span>' % (';color:var(--t3)' if disabled else '', ' aria-disabled="true"' if disabled else '', icon, text)


REC_OPTIONS = fps() + cbx('Show clicks') + cbx('Show navigation keys', title='Navigation keys only, on focused buttons and links.')
REC_STATUS = '<span role="status" style="color:var(--t3)"><i class="recdot" aria-hidden="true" style="margin-right:6px"></i>Recording…</span>'


def result(frames, path):
    return ('<div role="status" style="display:flex;align-items:center;flex-wrap:wrap;gap:6px;margin-top:6px"><span>Saved %s %s.</span>'
            '<label style="display:flex;align-items:center;gap:6px;flex:1 1 180px;min-width:0">Recording folder <span class="field" style="height:24px;flex:1;min-width:80px;font-size:12px;color:var(--t1);padding:0 8px"><span class="mono" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span></span></label></div>'
            % (frames, 'frame' if frames == 1 else 'frames', path))


def alert(text):
    return '<p role="alert" style="margin:6px 0 0;color:var(--red)">%s</p>' % text


def rec_strip(controls, extra=''):
    return ('<div role="region" aria-label="Page recording" style="padding:4px 10px;border-bottom:1px solid var(--line);font-size:12px;color:var(--t1)">'
            '<div style="display:flex;align-items:center;flex-wrap:wrap;gap:8px">%s</div>%s</div>' % (controls, extra))


def rec_panel(strip, cursor=False):
    return wrap(tabstrip([('localhost:5173', True)]) + bar('localhost:5173/login') + strip + site(cursor))


PATH = '~/…/browser-artifacts/4f2a9c'
LIMIT_TEXT = 'Recording byte limit reached.'

# ---- bridge (PageBridge.tsx)
BR_BTN = '<span role="button" style="padding:2px 8px;border:1px solid var(--line2);border-radius:9px;color:var(--t1)">%s</span>'


def bridge(inner):
    return '<div class="browser-bridge" style="display:flex;flex-direction:column;gap:4px;padding:4px 10px;border-bottom:1px solid var(--line);font-size:12px;color:var(--t1)">%s</div>' % inner


def chooser(many):
    return bridge('<div role="group" aria-label="File chooser" style="display:flex;align-items:center;gap:8px"><span>The page asks for %s.</span>%s%s</div>'
                  % ('files' if many else 'a file', BR_BTN % ('Choose files' if many else 'Choose file'), BR_BTN % 'Cancel'))


def dl(name, state, save):
    return ('<li style="display:flex;align-items:center;gap:8px"><span style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">%s</span><span style="color:var(--t3)">%s</span>%s</li>'
            % (name, state, BR_BTN % 'Save' if save else ''))


def bridge_panel(strip):
    return wrap(tabstrip([('localhost:5173', True)]) + bar('localhost:5173/reports') + strip + site())


def toast(text):
    return '<div class="toast static" role="status" style="width:320px"><span>%s</span></div>' % text


# ------------------------------------------------------------------------------------------------ the frames
NEW = {}   # id -> (title, label, caption, body-html)
AFTER = {}  # id -> existing sibling it follows (or a new id)

COPY = 'Copy under review: the list is read once on open (R13).'
NOT_RUN = 'Read from the source with git show; the app was not run.'

# ---- H37
NEW['x-browser-start'] = ('Browser: start page, as built', 'Beta',
    'Beta. The Browser panel with no page open, as the app draws it (StartView.tsx): the heading “No preview yet” and the line “' + SENTENCE + '” under the address bar. '
    + COPY + ' Nothing else shows when the thread has no servers, no recent pages and no saved profiles. Back, Forward and Reload are off until a page opens; the tab strip holds only New tab and New private tab; the address bar takes an address or a search. '
    'Tests: PanelHost.tabs.test.tsx “tells each tab what is waiting while the service is away, and leaves the Browser usable” (the tab strip and the text No preview yet) and web/e2e/real/browser.spec.ts “a page opens, streams, takes input under control, and tabs close” (No preview yet before the page and again after Close tab). No test asserts the sentence under the heading. '
    'x-browser-empty, drawn earlier, is a design the app does not draw: it has a globe, “No page open” and a Start npm run dev card, and the app has none of them.',
    start(SENTENCE))
NEW['x-browser-start-recent'] = ('Browser: start page with recent pages', 'Beta',
    'Beta. Recent pages (StartView.tsx, the list named “Recent pages”): one button per address under the sentence, newest first, each address once, at most 50 (browserModel.ts addRecent); a button opens the address in a new tab. '
    'The list is the person’s own history and is kept across restarts in the UI preferences; a private tab adds nothing to it, and it still lists while a private tab is open. ' + COPY + ' '
    'Tests: web/e2e/real/browser.spec.ts “a page opens, streams, takes input under control, and tabs close” (after the tab closes, the list named Recent pages contains the first address) and BrowserPanel.test.ts “keeps recent pages newest first and each once”. The 50 limit is asserted there too. The addresses here are samples. '
    'The same list fills the address bar’s suggestions (a datalist); that part has no frame of its own and no test (H38).',
    start(SENTENCE, lst('Recent pages', [BTN % x for x in ['http://localhost:5173/login', 'http://localhost:5173/settings', 'http://localhost:3000/', 'https://example.com/docs']])))
NEW['x-browser-start-servers'] = ('Browser: start page with local servers', 'Beta',
    'Beta. Local servers (StartView.tsx, the list named “Local servers”): the loopback listeners the service finds for this thread, one button each, “localhost:port” and the process name; a button opens it in a new tab. '
    'A server that runs in the thread’s checkout also has a Stop button (Stop localhost:port, a square); one the OS will not place in the checkout, such as a system service, has none and cannot be stopped from here. When Stop fails a toast says “Couldn’t stop it.” and the reason; the list is read again after a stop. '
    + COPY + ' The list is read once when the view opens (R13), so a server that starts later does not appear until the view is opened again; that is why the sentence is under review. '
    'Tests: web/e2e/real/workflows.spec.ts “a server from this checkout is listed and can be stopped” (the Stop localhost: button ends the process and the service lists none); the Stop button’s absence for a server outside the checkout and the failure toast are not asserted. The ports and process names are samples. '
    'Layout is unverified: the app’s stylesheet gives every button in the start view the full width (browser.css, .browser-start button), which may stretch the Stop button too; this picture puts Stop beside its row. Where the same servers are listed in the thread’s Details, see thread-details-servers.',
    start(SENTENCE, lst('Local servers', [srv(5173, 'node', True), srv(4000, 'node', True), srv(5432, 'postgres', False)])))
NEW['x-browser-start-profile'] = ('Browser: start page, profile choice', 'Planned',
    'Planned: built in the web, no test names it (a Profile select is not in any test’s text), so it is labelled Planned until one does. StartView.tsx shows the label Profile and a select only when at least one browser profile exists. '
    'The first choice, “None, ends with the tab”, is the default (no saved profile; in the app’s own words it ends with the tab). Each saved profile follows by its name; one already open in another tab is listed but cannot be chosen. '
    'The choice applies to the next page opened from this start view (the tab is created with it) and is not changed afterwards. Profiles are made and cleared in Settings (pb-h10-*). ' + COPY + ' '
    'The names here are samples; the open list is drawn as the browser’s own select menu would show it, which this picture approximates. The app does not mark the disabled choice with a word.',
    start(SENTENCE, '<label style="display:flex;align-items:center;gap:8px;font-size:12px;color:var(--t1);margin-top:6px">Profile<span class="sel" role="combobox" aria-label="Profile" style="min-width:190px;justify-content:space-between">None, ends with the tab%s</span></label>'
          '<div role="listbox" aria-label="Profile" style="width:240px;margin-top:-2px;padding:4px;border-radius:10px;background:var(--main);box-shadow:0 8px 24px rgba(0,0,0,.16),0 0 0 1px var(--line2);text-align:left;font-size:12.5px;color:var(--t1)">'
          '<div role="option" aria-selected="true" style="padding:5px 8px;border-radius:7px;background:var(--sel)">None, ends with the tab</div>'
          '<div role="option" aria-selected="false" style="padding:5px 8px">Work</div>'
          '<div role="option" aria-selected="false" aria-disabled="true" style="padding:5px 8px;color:var(--t3)">Client demo</div></div>' % ic('down')))
NEW['x-browser-start-private'] = ('Browser: start page in a private tab', 'Planned',
    'Planned: built in the web, no test asserts the private line (parity H40 is checked; its tests are SiteIcon.test.tsx “never remembers private icons or restores a public icon into a private tab” for the icon part only), so it is labelled Planned until one does. '
    'New private tab (the crossed eye beside New tab) opens a blank tab that is private: the start view adds the line “This tab is private: its pages stay out of your history.” under the sentence. The page opened from it is created private (the service is asked for a private tab); its address is not added to Recent pages and no site icon is kept for it. '
    'Nothing else on the page marks the tab as private: the tab strip, the bar and the buttons look the same, and the line leaves once a page is open. ' + COPY,
    start(SENTENCE, '<p style="margin:0;font-size:12.5px">This tab is private: its pages stay out of your history.</p>'))

AFTER.update({'x-browser-start': 'x-browser-empty', 'x-browser-start-recent': 'x-browser-start', 'x-browser-start-servers': 'x-browser-start-recent',
              'x-browser-start-profile': 'x-browser-start-servers', 'x-browser-start-private': 'x-browser-start-profile'})

# ---- H8
REC_NOTE = ' The strip sits under the address bar and above the device toolbar of every open page; it is not shown with no page open.'
NEW['x-browser-recording'] = ('Browser: recording options', 'Beta',
    'Beta. The recording strip as the app draws it (BrowserRecording.tsx) while nothing is recording: a Start recording button, a Max FPS choice (1, 2, 5 or 10; 5 is the default) and two checkboxes, Show clicks and Show navigation keys, both off. '
    'Show navigation keys carries the tooltip “Navigation keys only, on focused buttons and links.”: it shows the keys that move around the page, not typed text. Start sends the three choices. '
    'The words are the app’s: the audit’s “key and mouse overlays” are Show navigation keys and Show clicks.' + REC_NOTE + ' '
    'Test: BrowserRecording.test.tsx “starts with click and navigation key overlays off” (the Max FPS choice reads 5, both checkboxes are off, there are two checkboxes, Start recording sends fps=5 with both overlays false). The tooltip and the 1, 2, 10 choices are not asserted. '
    'The red dot beside Recording… replaces panel-browser’s dot in the dock; panel-browser drew a dock the app does not have.',
    rec_panel(rec_strip(rec_button('Start recording', REC_CIRCLE) + REC_OPTIONS)))
NEW['x-browser-recording-active'] = ('Browser: recording', 'Beta',
    'Beta. While a page is recording (BrowserRecording.tsx): the button reads Stop recording with a square, the three choices are gone, and “Recording…” follows with a red dot. Nothing else in the panel changes; the page stays usable and the recording follows what it shows. '
    'The service stops it by itself at its frame, duration or byte limit and then says why (x-browser-recording-limit). '
    'Tests: BrowserPanel.recording.test.tsx “a committed start retains Stop and exposes the actual GET failure despite stale false tab data” (Stop recording is enabled after Start) and BrowserRecording.test.tsx “a late stop receipt never appears beneath a replacement tab” (Stop recording is a button). The words “Recording…” and the dot are not asserted.',
    rec_panel(rec_strip(rec_button('Stop recording', STOP_SQ) + REC_STATUS)))
NEW['x-browser-recording-stopping'] = ('Browser: recording, stopping', 'Beta',
    'Beta. Between Stop and the answer (BrowserRecording.tsx, the request is pending): the button is busy and disabled, the choices stay hidden, and a second press sends nothing. A receipt that arrives after the person has moved to another tab is kept with its own tab and never shows under the new one. '
    'Test: BrowserRecording.test.tsx “a late stop receipt never appears beneath a replacement tab” (Stop recording is disabled while the stop is pending; the receipt shows only when its own tab is back). The busy mark itself is not asserted; this picture draws it with muted text.',
    rec_panel(rec_strip(rec_button('Stop recording', STOP_SQ, disabled=True) + REC_STATUS)))
NEW['x-browser-recording-saved'] = ('Browser: recording saved', 'Beta',
    'Beta. After Stop (BrowserRecording.tsx): “Saved 4 frames.” (“Saved 1 frame.” for one) and a read-only Recording folder field with the path; the field selects its whole text when focused, so the person copies it. The Start recording button and the three choices are back for the next one. '
    'Nothing opens the folder: there is no Open or Show in folder button, and no preview of the frames (Planned, not built). The path is the service’s own; the one drawn is a sample. '
    'Tests: BrowserPanel.recording.test.tsx “a committed stop retains its receipt and Start despite stale true tab data and a failed GET” (“Saved 4 frames.” and an enabled Start recording; it also shows an alert when the page status could not be read again) and BrowserRecording.test.tsx “reports the server\'s successful count and retained quota error on finish” (“Saved 3 frames.” and the Recording folder field with the path). The singular is not asserted.',
    rec_panel(rec_strip(rec_button('Start recording', REC_CIRCLE) + REC_OPTIONS, result(4, PATH))))
NEW['x-browser-recording-limit'] = ('Browser: recording stopped by the service', 'Beta',
    'Beta. The service ended a recording on a limit or a failed write (the tab carries recording_error). The strip keeps the red words under the button and the button reads Finish recording instead of Stop recording; the choices stay hidden until the person finishes. “' + LIMIT_TEXT + '” is the service’s own line for the byte limit (recording.rs); a frame or duration limit and a full quota have their own lines there. '
    'Finish collects what was saved: x-browser-recording-limit-saved. '
    'Test: BrowserRecording.test.tsx “reports the server\'s successful count and retained quota error on finish” (the Finish recording button replaces Start and the choices; the alert text is asserted after Finish, and the strip shows it from the tab’s own error before then by the code, not by an assertion).',
    rec_panel(rec_strip(rec_button('Finish recording', STOP_SQ), alert(LIMIT_TEXT))))
NEW['x-browser-recording-limit-saved'] = ('Browser: recording finished after a limit', 'Beta',
    'Beta. After Finish recording on a recording the service stopped (BrowserRecording.tsx): the saved count, the Recording folder field and the service’s line stay together, and Start recording with its choices returns. The red line is kept until the next recording starts. '
    'Test: BrowserRecording.test.tsx “reports the server\'s successful count and retained quota error on finish” (“Saved 3 frames.”, the Recording folder field and the alert). Sample numbers and path as in x-browser-recording-saved.',
    rec_panel(rec_strip(rec_button('Start recording', REC_CIRCLE) + REC_OPTIONS, result(3, PATH) + alert(LIMIT_TEXT))))
AFTER.update({'x-browser-recording': 'x-browser-pick', 'x-browser-recording-active': 'x-browser-recording', 'x-browser-recording-stopping': 'x-browser-recording-active',
              'x-browser-recording-saved': 'x-browser-recording-stopping', 'x-browser-recording-limit': 'x-browser-recording-saved',
              'x-browser-recording-limit-saved': 'x-browser-recording-limit'})

# ---- H17
NEW['x-browser-chooser-one'] = ('Browser: the page asks for a file', 'Beta',
    'Beta. When the page opens its file chooser (PageBridge.tsx), a row appears between the toolbar and the page: “The page asks for a file.” with Choose file and Cancel. Choose file opens the person’s own file picker; the chosen file is uploaded and handed to the page, then the row goes. Cancel answers the page with no file. '
    'The file stays on the person’s computer until they pick it. If the upload fails a toast says “Couldn\'t give the page that file.” and the reason (x-browser-bridge-failed). '
    'Tests: PageBridge.test.tsx “uploads the chosen file and answers the page\'s chooser with it” (the group named File chooser reads “The page asks for a file.”; one upload, then the answer with the file’s id) and “cancels the chooser with no files” (Cancel). The Choose file button’s own text is not asserted, and the system picker cannot run in jsdom.',
    bridge_panel(chooser(False)))
NEW['x-browser-chooser-many'] = ('Browser: the page asks for files', 'Beta',
    'Beta. The same row when the page accepts several files (PageBridge.tsx): “The page asks for files.”, Choose files and Cancel. Each chosen file is uploaded in turn and the page receives them together. '
    'Test: PageBridge.test.tsx “cancels the chooser with no files” (a many chooser; Cancel sends an empty list). Choosing several files is not asserted; the code uploads one by one and stops at the first failure.',
    bridge_panel(chooser(True)))
NEW['x-browser-downloads'] = ('Browser: downloads', 'Beta',
    'Beta. Files the page downloads (PageBridge.tsx, the list named Downloads): one row each with the name the page suggested, then its size in B, KB or MB once finished, and Save. While it still downloads the row reads “Downloading...” and has no Save; a download that was cut short reads “Stopped”, also with no Save. '
    'Save fetches the finished file from the service and hands it to the person’s own browser to save where that browser saves files. A failed save says so in a toast (“Couldn\'t save the download.” and the reason). '
    'Test: PageBridge.test.tsx “lists downloads and offers to save only finished ones” (report.csv, “2 KB”, “Downloading...” and exactly one Save). Stopped is not asserted. The names and sizes are samples; the third row is drawn from the code.',
    bridge_panel(bridge('<ul aria-label="Downloads" style="display:flex;flex-direction:column;gap:4px;margin:0;padding:0;list-style:none">'
                        + dl('report.csv', '2 KB', True) + dl('big.zip', 'Downloading...', False) + dl('export-old.zip', 'Stopped', False) + '</ul>')))
NEW['x-browser-bridge-failed'] = ('Browser: clipboard, file and download failures', 'Planned',
    'Planned: built in the web, no test names these lines, so they are labelled Planned until one does. The bridge says nothing when it works: copying from a page you hold and pasting into it draw no state at all (no toast, no mark). Only a failure speaks, as a toast: '
    '“Couldn\'t copy from the page.” and the reason, such as “This window has no clipboard.” (copy is Ctrl or Cmd+C on a page you hold; PageView.tsx, PageBridge.tsx copyFromPage); “Couldn\'t give the page that file.” and the reason; and “Couldn\'t save the download.” and the reason. '
    'A watched page, one nobody holds, leaves the clipboard alone: copy and paste do nothing. Each is a plain toast with no mark that goes after about four seconds. The reasons are the service’s own words; “The server answered 500.” is the app’s line when a reply has no message of its own, and is a sample here. '
    'Tests (the working path only): PageBridge.test.tsx “types pasted text into a held page, and copies its selection out” and “leaves a watched page\'s clipboard alone”. Only plain text goes either way (copyFromPage, the paste handler); there is no image or file clipboard and no permission prompt.',
    wrap(tabstrip([('localhost:5173', True)]) + bar('localhost:5173/reports', held=True) + site())
    + '</div></div></aside><div style="position:absolute;right:18px;bottom:18px;display:flex;flex-direction:column;gap:8px;z-index:6">'
    + toast("Couldn't copy from the page. This window has no clipboard.") + toast("Couldn't give the page that file. The server answered 500.") + toast("Couldn't save the download. The server answered 500.") + '</div>')
AFTER.update({'x-browser-chooser-one': 'x-browser-recording-limit-saved', 'x-browser-chooser-many': 'x-browser-chooser-one',
              'x-browser-downloads': 'x-browser-chooser-many', 'x-browser-bridge-failed': 'x-browser-downloads'})

# ---- H5: the floating page
FLOAT_BASE = S['device-float']
FLOAT_CHAT = FLOAT_BASE[FLOAT_BASE.index('<div class="stage">'):FLOAT_BASE.index('<div class="pb-float"')]
FLOAT_CHAT = FLOAT_CHAT.replace('class="pick" style="opacity:.6"', 'class="pick"')
assert 'opacity:.6' not in FLOAT_CHAT
FLOAT_CHAT = sub1(FLOAT_CHAT, 'Open the sign-in screen on the iPhone simulator and check that the keyboard does not cover the button.',
                  'Open the dev server and check that login sends me back to the page I was on.')


def floater(body, extra=''):
    bar_ = ('<div class="pb-fh" style="gap:8px;cursor:default"><span aria-label="Page title" style="flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:500">%s</span>%s%s</div>'
            % ('Acme: sign in', icb('Open in Browser panel', MAX2), icb('Close floating page', ic('x'))))
    return ('<aside class="pb-float" aria-label="Floating page" style="right:16px;bottom:16px;top:auto;width:420px;height:300px;max-width:calc(100%% - 32px)">%s'
            '<div style="flex:1;min-height:0;position:relative;display:flex;flex-direction:column;background:var(--raise)">%s</div></aside>' % (bar_, body))


FLOAT_PAGE = ('<div style="flex:1;display:grid;place-items:center"><div style="width:190px;display:flex;flex-direction:column;gap:8px"><span class="field" style="height:28px">Email</span>'
              '<span class="field" style="height:28px">Password</span><span class="btn" style="justify-content:center">Sign in</span></div></div>')
NEW['browser-float'] = ('Browser: floating page', 'Beta',
    'Beta. The mini player (PreviewFloat.tsx): a page floating over the thread at the bottom right, 420 by 300 px or less on a small window, with the page’s title (its address when it has none), Open in Browser panel and Close floating page. '
    'It is the page as the person watches it: read-only, no address bar, no device handles and no way to click, type or scroll in it; control belongs to the Browser panel. Open in Browser panel closes the float and shows the Browser panel; Close floating page only closes it, and the page stays open in its tab. The thread under it stays usable. '
    'It starts from More page actions > Float over chat (preview-more-menu); that item is not offered in a tab’s own window. One page floats at a time, and the thread asks the service nothing until a page floats or the setting wants to watch. '
    'Test: BrowserPanel.resize.test.tsx “draws the floating page as it is, with nothing to drag” (the float shows the page, has no resize handles and no device box, and sends nothing but reads). BrowserPanel.menu.test.tsx “offers popout only with an attached shell and keeps the requested tab in a dedicated viewer” asserts Float over chat is absent in a dedicated viewer. The buttons and their effects are not asserted. '
    'E:device-float is the Devices float, a different window with a Dock button.',
    FLOAT_CHAT + floater(FLOAT_PAGE))
NEW['browser-float-agent'] = ('Browser: floating page an agent opened', 'Planned',
    'Planned: built in the web, no test covers it (newAgentTab and the setting are in no test), so it is labelled Planned until one does. With the setting “Float pages agents open” on (Settings > Chat, “Float a page over the chat instead of replacing the panel”; off by default), a page the agent opens while the Browser panel is not showing floats by itself instead of waiting in the panel. '
    'The float is the same as browser-float; the agent’s cursor and click ring show on it as they do in the panel. An agent-opened page the thread has not yet seen floats once; closing the float does not bring it back. With the panel showing, nothing floats. '
    'The thread asks the service for its pages every 3 seconds while the setting is on or a page floats. The setting row has no frame of its own yet (H43).',
    FLOAT_CHAT + floater(FLOAT_PAGE + '<span style="position:absolute;left:230px;top:120px;color:var(--t1)">' + ic('cursor') + '</span>'))
NEW['browser-float-connecting'] = ('Browser: floating page, connecting', 'Planned',
    'Planned: built in the web, no test asserts it, so it is labelled Planned until one does. Until the page’s first picture arrives the float shows the note “Connecting...”; if the connection is refused it reads “Browser connection was refused.”, and a page that keeps crashing adds “This page keeps crashing. Close the tab and open it again.” (PageView.tsx). '
    'The title bar and its two buttons are there from the start. The same notes show in the Browser panel.',
    FLOAT_CHAT + floater('<p style="margin:auto;padding:24px;color:var(--t3);text-align:center;font-size:12.5px" role="status">Connecting...</p>'))
AFTER.update({'browser-float': 'preview-more-window', 'browser-float-agent': 'browser-float', 'browser-float-connecting': 'browser-float-agent'})

NEWFLOAT = {'browser-float', 'browser-float-agent', 'browser-float-connecting'}
NEWTOAST = 'x-browser-bridge-failed'

# ------------------------------------------------------------------------------------------------ assemble sections
HEAD_PREFIX = BASE[:BASE.index('<div class="stage">')]


def section(sid, title, label, cap, body):
    cap = cap.rstrip()
    if not cap.endswith('.'):
        cap += '.'
    cap += ' ' + NOT_RUN + ' ' + PIN + '.'
    if sid in NEWFLOAT:
        # the float sits inside <main class="emain">, after the thread column, as device-float draws its own
        return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p>%s</main></div></div></div></section>' % (sid, title, label, cap, body)
    if sid == NEWTOAST:
        # body = panel up to the page, then the end of the panel, then the toasts inside <main>
        return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p>%s%s</main></div></div></div></section>' % (
            sid, title, label, cap, CHAT_HEAD + body, '')
    return '<section id="%s"><h2>%s<span class="sbb-label">%s</span></h2><p>%s</p>%s%s%s' % (sid, title, label, cap, CHAT_HEAD, body, TAIL)


NEW_SECTIONS = {sid: section(sid, v[0], v[1], v[2], v[3]) for sid, v in NEW.items()}
assert len(NEW_SECTIONS) == 18, len(NEW_SECTIONS)

# ------------------------------------------------------------------------------------------------ two existing captions
CHANGED = {}
s = S['x-browser-empty']


def cap_empty(p):
    return p[:-len('</p>')].rstrip() + ' Pass 218: this is a design the app does not draw. The app’s start page is “No preview yet”, its line about servers, and the Recent pages, Local servers and Profile lists that fill it; see x-browser-start and the frames after it. ' + PIN + '.</p>'


CHANGED['x-browser-empty'] = set_caption(s, cap_empty)
s = S['panel-browser']


def cap_panel(p):
    return p[:-len('</p>')].rstrip() + ' Pass 218: the app’s recording cue is a strip under the address bar with a red dot beside “Recording…”, not a dock, and its Max FPS and overlay choices, saved receipt and failures are in x-browser-recording and the frames after it; the floating page is browser-float. ' + PIN + '.</p>'


CHANGED['panel-browser'] = set_caption(s, cap_panel)

# ------------------------------------------------------------------------------------------------ assemble the file
out_e = E
for sid, new in CHANGED.items():
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(sid), out_e, re.S)
    out_e = out_e[:m.start()] + new + out_e[m.end():]
toc = TOC
order = []
for sid in NEW:  # NEW is in dependency order: each id follows an existing section or one inserted earlier
    after = AFTER[sid]
    m = re.search(r'<section id="%s">.*?</section>' % re.escape(after), out_e, re.S)
    assert m, after
    out_e = out_e[:m.end()] + NEW_SECTIONS[sid] + out_e[m.end():]
    link = re.search(r'<a href="#%s">[^<]*</a>' % re.escape(after), toc)
    assert link, after
    toc = toc[:link.end()] + '<a href="#%s">%s</a>' % (sid, NEW[sid][0]) + toc[link.end():]
    order.append(sid)
assert out_e.count(TOC) == 1
out_e = out_e.replace(TOC, toc)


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


def sections(text):
    return {m.group(1): m.group(0) for m in re.finditer(r'<section id="([^"]+)">.*?</section>', text, re.S)}


def outside(text):
    text = re.sub(r'<nav class="toc".*?</nav>', '', text, flags=re.S)
    return re.sub(r'\s+', '', re.sub(r'<section id="[^"]+">.*?</section>', '', text, flags=re.S))


a, b = sections(E), sections(out_e)
assert imbalance(out_e) == imbalance(E) == (0, 0), (imbalance(out_e), imbalance(E))
assert sorted(set(b) - set(a)) == sorted(NEW) and set(a) <= set(b)
assert [i for i in b if i in a] == list(a), 'order of existing sections changed'
assert sorted(i for i in a if a[i] != b[i]) == sorted(CHANGED)
assert outside(E) == outside(out_e), 'bytes outside the changed and new sections differ'
new_toc = re.search(r'<nav class="toc".*?</nav>', out_e, re.S).group(0)
stripped = new_toc
for sid in NEW:
    stripped = stripped.replace('<a href="#%s">%s</a>' % (sid, NEW[sid][0]), '')
assert stripped == TOC, 'the table of contents changed beyond the new entries'
keys = list(b)
for sid in NEW:
    assert keys[keys.index(AFTER[sid]) + 1] == sid, (sid, AFTER[sid])
    assert new_toc.count('<a href="#%s">' % sid) == 1
    assert imbalance(b[sid]) == (0, 0), sid
    assert b[sid].count('<div class="stage">') == 1 and b[sid].count('class="app ') == 1, sid
    assert b[sid].count(PIN) == 1, sid
    assert re.findall(r'sbb-label">([^<]*)', b[sid]) == [NEW[sid][1]], sid
for i in CHANGED:
    assert imbalance(b[i]) == (0, 0) and b[i].count(PIN) == 1, i
# every frame with the start sentence says the copy is under review
for sid in NEW:
    if SENTENCE in b[sid]:
        assert COPY in caption_of(b[sid]).group(0), sid
# ids repeated inside the new sections (an id the original file already repeats is not new)
new_ids = [i for sid in NEW for i in re.findall(r' id="([^"]+)"', b[sid])]
assert sorted(new_ids) == sorted(NEW), 'a new section carries an id besides its own'

open(arg('--out-eng') or P_ENG, 'w', encoding='utf-8').write(out_e)
print('new (%d): %s' % (len(NEW), ', '.join(NEW)))
print('changed (%d): %s' % (len(CHANGED), ', '.join(CHANGED)))
