#!/usr/bin/env python3
"""Engineer Designs: 8 sections compared with the real Orbyn app code and fixed where they differ.

Code read (read only): orbyn-dev/orbyn-engineering main 3d8aec84 --
  web/src/features/settings/scheduled-tasks/ScheduledTasks.tsx and TaskView.tsx, web/src/generated/ScheduledTask.ts,
  web/src/product/tasks/taskSchedule.ts, web/src/app/taskNotifications.ts, web/src/features/workspace/sidebar/SidebarChrome.tsx,
  web/src/features/settings/providers/AcpRegistry.tsx, crates/orbyn-core/src/agents/acp_registry.rs,
  web/src/features/thread/QuestionCard.tsx, web/src/features/content/markdown/ (Markdown, MarkdownMedia, MarkdownLink,
  mediaSource, Mermaid), web/src/features/thread/HtmlRender.tsx, web/src/lib/format.ts, web/src/lib/useLayout.ts,
  web/e2e/real/question-markdown.spec.ts, docs/parity.md rows M1 to M6, C40, I28, I29.

Only these sections change: s-x-tasks-states, s-x-task-notify, question-rich-markdown, question-rich-image,
question-rich-remote, question-rich-inert, question-rich-narrow, s-x-acp-states. Nothing gets an "After the beta" label
(the code exists). What the code lacks and a frame still draws carries a small Planned pill on that element.

Idempotent: a section already in its final form is left as it is. Run from the repository root:
  python3 kit/fix_tasks_question_acp.py
"""
import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(os.path.dirname(HERE), 'artifacts', 'engineer-designs.html')
IDS = ['s-x-tasks-states', 's-x-task-notify', 'question-rich-markdown', 'question-rich-image', 'question-rich-remote',
       'question-rich-inert', 'question-rich-narrow', 's-x-acp-states']
src = open(PATH, encoding='utf-8').read()

PLANNED = '<span class="st planned" style="vertical-align:middle;margin:0 2px"><i class="sd"></i>Planned</span>'
PLANNED_SMALL = '<span class="st planned" style="vertical-align:middle;margin-left:6px;height:18px;padding:0 6px;font-size:10.5px"><i class="sd"></i>Planned</span>'


def ic(name, cls='ic sm'):
    return '<svg class="%s"><use href="#i-%s"/></svg>' % (cls, name)


def bounds(text, sid):
    a = text.index('<section id="%s">' % sid)
    b = text.index('</section>', a) + len('</section>')
    return a, b


def patch_desc(sec, new_html):
    """Replace the description paragraph (the first <p> after the heading)."""
    m = re.match(r'(<section id="[^"]+"><h2>.*?</h2><p>)(.*?)(</p>)', sec, flags=re.S)
    assert m, 'no description paragraph'
    return m.group(1) + new_html + m.group(3) + sec[m.end():]


def sub_once(sec, old, new, sid):
    """Exact-string patch. Already applied (new present, old absent) is skipped; anything else must match exactly once."""
    if old not in sec and new in sec:
        return sec
    assert sec.count(old) == 1, '%s: %r found %d times' % (sid, old[:70], sec.count(old))
    return sec.replace(old, new)


# ---- panel generator for the two settings-state sections (same markup as the frames had)
def panel(label, body, h):
    return ('<div class="app" style="width:auto;height:%dpx;grid-template-rows:minmax(0,1fr)"><main class="emain flat"><div class="ecol">'
            '<div class="ph" style="padding:14px 20px 4px"><span class="t3" style="font-size:12px">%s</span></div>'
            '<div class="pad" style="padding:0 20px 14px;gap:0">%s</div></div></main></div>') % (h, label, body)


def skels(widths, vmargin):
    return ''.join('<span class="skel" style="width:%s;display:block;margin:%s"></span>' % (w, vmargin) for w in widths)


def banner(kind, icon, text, retry=False):
    end = '<div class="end"><span class="ghost sm">%sRetry</span></div>' % ic('refresh') if retry else ''
    return '<div class="banner %s" style="margin:10px 0">%s<div>%s</div>%s</div>' % (kind, ic(icon), text, end)


def section_with(sid, title, desc, panels):
    return ('<section id="%s"><h2>%s</h2><p>%s</p><div class="stage"><div style="display:grid;grid-template-columns:repeat(2,minmax(400px,1fr));gap:14px;width:100%%">%s</div></div></section>'
            % (sid, title, desc, ''.join(panels)))


def tasks_section():
    h = 230
    empty = ('<div class="empty" style="align-items:flex-start"><h4>No scheduled tasks</h4>'
             '<p>Run a prompt on a schedule: dependency updates, issue triage, a weekly audit.</p>'
             '<span class="btn">%sNew task</span></div>') % ic('plus')
    # the code draws three bars for a list that loads (Loading rows={3}): 62%, 62% and 88% wide, 8 px apart
    loading = skels(['62%', '62%', '88%'], '4px 0')
    deliveries = ('<div class="empty" style="align-items:flex-start"><h4>No deliveries yet.</h4>'
                  '<p>When a service calls the address, each call shows here.</p></div>')
    cols = 'minmax(0,1fr) 54px 92px 98px'
    runs = ('<div class="tbl"><div class="tr h" style="grid-template-columns:%s"><span>Started</span><span>Took</span><span>Result</span><span></span></div>'
            '<div class="tr" style="grid-template-columns:%s"><span>Mon 2 Nov 07:00</span><span class="t3">6 min</span>'
            '<span><span class="pillx">%sCompleted</span></span>'
            '<span><span class="ghost sm" style="background:transparent">Open thread</span></span></div></div>'
            '<p class="t3" style="font-size:12px;margin:8px 0 0">Last 50 runs</p>') % (cols, cols, ic('check'))
    panels = [
        panel('Task list · empty', empty, h),
        panel('Run history · loading', loading, h),
        panel('Deliveries · empty', deliveries, h),
        panel('Task list · couldn’t load', banner('err', 'alert', 'Couldn’t load your tasks. orbynd stopped answering. Your tasks are saved.', True), h),
        panel('Run history · offline', banner('', 'cloudoff', 'You’re offline. Run now is unavailable.') + runs, h),
        panel('Deliveries · couldn’t load', banner('err', 'alert', 'Couldn’t load deliveries.', True), h),
    ]
    desc = ('The task list, a task’s run history and a task’s webhook deliveries each load from the service and each has its own wording. '
            'Drawn here: the task list empty and when it can’t load, the run history loading and offline, and the deliveries empty and when they can’t load. '
            'Offline keeps the last list and disables New task and Run now. '
            'In the empty state the header has no New task button; the button in the empty state is the one to use, and the header button appears once a task exists. '
            'Before a task has a webhook address, its deliveries list says “Create an address to receive them.”')
    return section_with('s-x-tasks-states', 'Settings · Scheduled tasks: empty, loading, error and offline', desc, panels)


def acp_section():
    h = 340
    search = lambda text: '<div class="search" style="margin:4px 0 8px">%s%s</div>' % (ic('search'), text)
    find = search('Search the registry')
    mark = lambda ch: '<span class="pl" style="background:var(--sel);color:var(--t1)">%s</span>' % ch
    cols = 'grid-template-columns:28px minmax(0,1fr) auto auto'

    def row(ch, name, sub, pill, action):
        return ('<div class="tr" style="%s"><span>%s</span><span><b style="font-weight:500">%s</b><br><span class="t3" style="font-size:12px">%s</span></span>'
                '<span><span class="pillx">%s</span></span><span>%s</span></div>') % (cols, mark(ch), name, sub, pill, action)
    install = '<span class="ghost sm">Install</span>'
    remove = '<span class="ghost sm" style="background:transparent">Remove…</span>'
    rows = ('<div class="tbl">'
            + row('G', 'Gemini CLI', 'Installed', 'Installed', remove)
            + row('G', 'Goose', 'Checksummed binary', 'Binary', install)
            + row('Q', 'Qwen Code', 'Runs with npx · downloads when you start it', 'npx', install)
            + '</div>')
    panels = [
        panel('ACP registry · loading', find + skels(['62%', '62%', '88%', '74%'], '4px 0'), h),
        panel('ACP registry · empty', find + '<div class="empty" style="align-items:flex-start"><h4>The registry is empty</h4></div>', h),
        panel('ACP registry · no match', search('goos') + '<div class="empty" style="align-items:flex-start"><h4>No agent matches “goos”</h4><p>Check the spelling or clear the search.</p></div>', h),
        panel('ACP registry · couldn’t load', find + banner('err', 'alert', 'Couldn’t load the registry. The server answered with an error.', True), h),
        panel('ACP registry · example rows', find + rows, h),
        panel('ACP registry · offline', find + banner('', 'cloudoff', 'You’re offline. Showing the list from 09:12.') + rows, h),
    ]
    desc = ('The registry is fetched, so its list has loading, empty, no-match, error and offline states. Offline keeps the last list it loaded and says what time that was. '
            'Example rows from the ACP registry: Gemini CLI, Goose and Qwen Code. The registry’s rows are data, so they change with the registry, and a row has no detail page. '
            'Each row says how the agent installs: a checksummed binary, or npx or uvx, which download when the agent starts. '
            'An agent that is already in Orbyn’s list shows Installed with Remove…; an agent the registry gives no way to install here says “Can’t be installed here”. '
            'Search and Refresh sit above the list.')
    return section_with('s-x-acp-states', 'Settings · Providers: ACP registry, loading, empty, no match, error and offline', desc, panels)


# ---- the 6 rich-question frames and the notification frame: exact-string patches
DESC = {
    's-x-task-notify': (
        'With “Notify when a run finishes or fails” on (it is on by default), a scheduled task’s run that completes or fails shows a toast while the app is open, '
        'with a View action that opens that task. A refused run counts as failed; a cancelled, interrupted or skipped run is not announced. '
        'The app looks for ended runs every 30 seconds, so the toast can arrive a little after the run ends. A failure uses the failed mark, not a loud banner. '
        'While the app is closed no run is announced. ' + PLANNED + ' A notification while the app is closed needs a background runner in the desktop app. '
        'With the app open but in the background, thread notifications on and the system’s permission granted, the same text also goes out as a system notice titled Orbyn.'),
    'question-rich-markdown': (
        'A question’s prose is Markdown: headings, emphasis, lists, tables, quotes and code. A diagram written as a Mermaid block is drawn in the same card with Mermaid’s strict setting; '
        'while the block is incomplete or invalid, its source shows as code instead. Choices sit under the content as in any question.'),
    'question-rich-image': (
        'A question that names an image inside the thread’s folder shows it as an image, loaded through the thread’s raw files route; a relative path, an encoded name and an absolute path inside the folder '
        'each resolve against the thread’s folder. Clicking the image opens it larger, with zoom, Copy path, Copy image and Save. A file that can’t be loaded reads “Image unavailable” with its alt text, not an empty box. '
        'An absolute path outside the folder, a file: address and a question with no thread stay as the Markdown text.'),
    'question-rich-remote': (
        'An image at a web address (http or https) is not loaded into the card. It becomes a link whose text is the image’s alt text, or Image when there is none. '
        'The link opens as any link in a message does: in the system browser or in the browser panel, as the Open links in setting says. '
        'The domain shown next to the link is ' + PLANNED + '.'),
    'question-rich-inert': (
        'Raw HTML or SVG in a question stays text: it is shown as written, and no script, picture or frame is created from it. '
        'A local image that can’t be loaded, such as a missing file or a path that climbs out of the folder, reads “Image unavailable” with its alt text. '
        'An absolute path outside the folder, a file: address and a question with no thread stay as the Markdown text, as written.'),
    'question-rich-narrow': (
        'In a 640 px window (the small layout) the left bar is a drawer, folded here, and the page uses the full width. '
        'The card is the same as in the wide frame; longer text wraps inside it, and a diagram wider than the card scrolls inside its own box.'),
}

PATCHES = {
    'question-rich-markdown': [
        ('<li>Always go to <code>/home</code>.</li>', '<li>Go to <code>/home</code> every time.</li>'),
    ],
    'question-rich-image': [
        ('<div class="pc-img">docs/login-redirect.png · 1280 × 800</div>', '<div class="pc-img">docs/login-redirect.png</div>'),
    ],
    'question-rich-remote': [
        ('<span class="t3" style="font-size:12px">images.example.com · opens in your browser</span></p>',
         '<span class="t3" style="font-size:12px">images.example.com</span>' + PLANNED_SMALL + '</p>'),
    ],
    'question-rich-inert': [
        ('<p>Raw tags stay as text:</p><p><code>&lt;svg onload=…&gt;</code> <code>&lt;script&gt;…&lt;/script&gt;</code></p>'
         '<p class="t3" style="font-size:12.5px">docs/missing.png: file not found</p>',
         '<p>Raw tags stay as text:</p><p>&lt;script&gt;unsafe()&lt;/script&gt;</p><p>&lt;svg onload=unsafe()&gt;&lt;/svg&gt;</p>'
         '<p>![Outside](/tmp/outside.png)</p><p>Image unavailable · Missing screen</p>'),
    ],
}

out = src
for sid in IDS:
    a, b = bounds(out, sid)
    sec = out[a:b]
    if sid == 's-x-tasks-states':
        new = tasks_section()
    elif sid == 's-x-acp-states':
        new = acp_section()
    else:
        new = patch_desc(sec, DESC[sid])
        for old, rep in PATCHES.get(sid, []):
            new = sub_once(new, old, rep, sid)
    out = out[:a] + new + out[b:]

if out != src:
    open(PATH, 'w', encoding='utf-8').write(out)
print('engineer-designs.html md5', hashlib.md5(out.encode('utf-8')).hexdigest(), 'changed' if out != src else 'unchanged')
