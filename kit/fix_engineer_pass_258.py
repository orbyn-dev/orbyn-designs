#!/usr/bin/env python3
"""Engineer and Crew, pass 258: the audit frames redrawn to app origin/main 1369ef5a6.

Most changed captions take the pin "Pass 258 (app origin/main 1369ef5a6)";
the three iOS H26 device-tools frames take "Pass 258 (app origin/main
c50571ae6)". Each pin is appended once to its changed captions. The engineer
rows, source-control rows and Crew rows below are edited by exact string
only; each target frame is read before it is touched, and a missing string
prints the caption and exits 1.

Engineer page 1 (artifacts/engineer-designs.html):

  Every frame that draws the left bar drops the Issues Beta pill:
  "Issues<span class="n">Beta</span>" becomes "Issues". There are 119 on
  page 1; the count is printed and asserted. The captions of
  issues-detail-built and issues-list-built gain one sentence.

  s-source and s-x-source-more replace the Bitbucket sentence with
  "Bitbucket has no command line tool, and Orbyn holds no forge tokens."
  There are two copies on page 1, one in each frame. The request names
  s-x-source-states for the second copy, but that frame is the scan, error
  and offline state gallery: it has no Bitbucket row and no copy of the
  sentence. The second copy is in s-x-source-more, the other full Source
  control page, so that is the frame edited; s-x-source-states is left
  alone and its caption is printed as evidence. Neither caption repeats the
  old claim. s-source's caption gains the missing-tool/GitLab sentence.

  explorer-default's caption replaces "project → Threads and Worktrees →
  the worktree's files" with the Files-view wording and adds the slow-tree
  toast sentence. explorer-op-drag-file and explorer-op-drag-inside go
  Planned -> Beta, their caption opening becomes the jsdom-tested Beta
  opening, and the stale "Web: no screen calls rpcWritesApi.mutateFile"
  sentence becomes the built #2125 description. explorer-op-drag-large keeps
  Planned and takes the #2125 toast/20,000-entry sentence. explorer-op-narrow
  now goes Planned -> Beta: its opening is the measured 180 px sidebar
  opening, its two-line refusal sentence becomes the as-many-lines sentence
  with the three-line "That file or folder was not found." example, its Web
  sentence ends with the measured-in-app clause, and its stage alert is
  redrawn on three explicit lines in the same red alert style. The old and
  new stage refusal sentences are printed.

  english-shell through english-redacted are the eight frames whose command
  bar draws the three-radio switch. Its order Shell | Engine | Suggest
  becomes the app's Suggest | Shell | Engine; the selected radio is carried
  byte for byte. english-narrow draws the icon-only two-mode switch, not
  this one, so it is not touched. Only english-shell and english-detected
  have "Suggest" in their captions and take the switch sentence; the other
  six english frames take the pass pin only. terminal's caption takes the
  Terminal-tab/raw-terminal sentence. device-setup-access goes Planned ->
  Beta: its stale "only against the mock / Finish is shut" block becomes the
  #2129/#2130 read/write/404/person-key/release-refusal block, the round-2
  placement sentence is removed, and the stage gains the quiet
  "Off. Agents cannot use devices." line under the switch row. device-menu
  stays Planned but its Agent access line becomes enabled (#2130), its
  "Not built" sentence becomes the built-switch sentence, and its menu row
  loses the disabled style and Planned pill. device-float-docked-hint keeps
  Beta but gets the same Agent access line and the same enabled menu row.
  The three explorer drag captions lose the old toast-prefix sentence; those
  three and explorer-op-narrow lose the Read-from-source sentence. Counts
  are printed per frame. The eight device-agent frames
  are checked for the exact "no screen shows it yet / where it will live is
  not settled" sentence; only device-agent-permission-revoked carries it,
  and it takes the new built placement/Planned sentence. The other seven
  are printed as not found and left unchanged.

  device-tools-appearance, device-tools-text and device-tools-location are
  the three iOS H26 frames Engineering ran on a real iPhone 17 simulator
  with simctl. In each, the stage's Not verified pill becomes Checked on an
  iOS simulator (same pill markup) and the adjacent Not seen on a real
  device yet text is removed; the caption's Every pane carries Not verified
  sentence becomes the measured simulator sentence. These three captions
  take the distinct pin "Pass 258 (app origin/main c50571ae6)"; every other
  pass-258 caption keeps the 1369ef5a6 pin. The script prints the
  appearance stage's rows, the text frame's drawn step labels and whether
  it draws step 12, and whether its step map matches step 12 = 11. The
  other eight device-tools frames are asserted byte-identical.

Engineer page 2 (artifacts/engineer-designs-2.html):

  toast-service-slow (Beta), issues-not-reported (Beta),
  issues-detail-narrow-header (now Beta, measured on main 0b0207b5c),
  device-live-screen (Beta) and device-live-starting (Beta). The toast takes
  the stage markup of attention-toast and changes only its toast;
  issues-not-reported reuses issues-list-built's left bar (after the pill
  removal) and draws the centred circle-dot state; the narrow header reuses
  issues-detail-built's left bar at 800 px and draws the below-900-px
  header: title, meta line in full, then the state pill on its own
  left-aligned row. The two device frames copy the Android side-panel stage
  of device-input-android-touch: Pixel 8, the dotted Running/Portrait bar,
  the six-control toolbar and the three Planned pills, with a home-screen
  sketch or the Starting line in the stage. All five are inserted with
  kit/page2.py add_group/insert_section, which also adds their TOC links. A
  page-2 group about connection or toasts does not exist, so the toast gets
  add_group("Connection states"). The two Issues frames join the existing
  "Issues (continued)" group after t3gap-issue-detail-reopened; the device
  frames join the Devices group after device-tools-push-result.
  device-running and device-rotate-landscape gain the sentence that their
  service does not list the frame action.

Crew page (artifacts/crew-designs.html):

  autopilot-setting drops the repo picker and its repo name from the
  applies-to line, draws the secrets row as a normal row (the Planned pill
  and Design-time line go), and removes the Infrastructure teardown row:
  the app's always-denied list is the ten rows, with kubectl delete,
  terraform destroy and helm uninstall enforced under Production deploys.
  The caption says that. settings-crew, trust-low-sample and flow-empty-crews
  gain their caption sentences. autopilot-first-run gets the build banner
  and Review empty copy.

  The two needs-you frames gain only their caption sentence: the autonomy
  note names the repo and appears only when several repositories are
  registered, absent with one repository. Neither frame's caption mentions
  several repositories, so the note is drawn in neither stage; the original
  Open the Flow view ghost in needsyou-empty is untouched. The script reads
  and prints both caption decisions.

--out-page1 PATH / --out-page2 PATH read and write those copies instead of
the artifacts. --dry-run exercises every assertion and writes nothing at
all. A second run prints "already applied" and writes nothing. If an exact
string is missing, the caption is printed and the script exits 1 without
writing.

Checks: page 1 and page 2 are balanced; the crew page carries a
pre-existing whole-document imbalance, which is asserted unchanged, and
each edited crew section is balanced. Their section ids are unique and keep
their order, and no new duplicate id attribute is introduced (page 1
carries the pre-existing merge-strip-hint and pf-plan duplicates, which are
counted and left byte-identical). Page 1 stays under 16,777,216 bytes; page
2 stays under 1,000,000.
"""
import hashlib
import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGE1 = os.path.join(ROOT, 'artifacts', 'engineer-designs.html')
PAGE2 = os.path.join(ROOT, 'artifacts', 'engineer-designs-2.html')
CREW = os.path.join(ROOT, 'artifacts', 'crew-designs.html')

sys.path.insert(0, HERE)
import page2  # noqa: E402

PIN = 'Pass 258 (app origin/main 1369ef5a6)'
PIN_SENTENCE = ' ' + PIN + '.'
PIN_IOS = 'Pass 258 (app origin/main c50571ae6)'
PIN_IOS_SENTENCE = ' ' + PIN_IOS + '.'
APP_MAIN = '1369ef5a6'
APP_MAIN_IOS = 'c50571ae6'
MID = '\u00b7'
APOS = '\u2019'

PAGE1_LIMIT = 16_777_216
PAGE2_LIMIT = 1_000_000
EXPECTED_P1_SECTIONS = 1733
EXPECTED_P2_SECTIONS = 29
EXPECTED_CREW_SECTIONS = 660

ISSUES_OLD = 'Issues<span class="n">Beta</span>'
ISSUES_NEW = 'Issues'
P1_ISSUES = 119
P2_ISSUES = 5
TOTAL_ISSUES = P1_ISSUES + P2_ISSUES
ISSUES_DELTA = len(ISSUES_NEW.encode('utf-8')) - len(ISSUES_OLD.encode('utf-8'))

ISSUES_CAPTION_ADD = 'The Issues row in the left bar carries no Beta pill in the app.'

BITBUCKET_OLD = (
    'Bitbucket has no command line tool. GitHub uses your gh sign-in. '
    'Tokens you add for other trackers are kept in your keychain and never '
    'shown again.'
)
BITBUCKET_NEW = (
    'Bitbucket has no command line tool, and Orbyn holds no forge tokens.'
)
SOURCE_CAPTION_ADD = (
    'A host whose tool is missing reads, for example for GitLab, '
    '\u201cInstall glab and sign in to it to use this.\u201d with the pill '
    '\u201cCan\u2019t reach GitLab\u201d; Not signed in is the state once the '
    'tool is installed.'
)
SOURCE_EXPECTED_SIDS = ('s-source', 's-x-source-more')
SOURCE_REQUESTED_SIDS = ('s-source', 's-x-source-states')

EXPLORER_OLD = (
    'project \u2192 Threads and Worktrees \u2192 the worktree\u2019s files'
)
EXPLORER_NEW = (
    'project \u2192 Worktrees \u2192 the worktree\u2019s files in the Files '
    'view (threads sit under their project in the Threads view; the switch '
    'is in the Projects row)'
)
EXPLORER_ADD = (
    'A slow tree read shows the toast \u201cThe Orbyn service is taking a '
    'while to answer.\u201d (see toast-service-slow).'
)

AUTOPILOT_APPLIES_OLD = (
    'Applies to orbyn-engineering ' + MID + ' all crews; a crew can '
    'override the repo.'
)
AUTOPILOT_APPLIES_NEW = (
    'Applies to every repo; a crew can override the repo.'
)
AUTOPILOT_PICKER = '<span class="sv">orbyn-engineering \u25be</span>'
AUTOPILOT_PLANNED = '<span class="st planned">Planned</span>'
AUTOPILOT_DESIGN_NOTE = (
    '<span style="display:block;color:var(--t3);font-size:12px;'
    'margin-top:2px">Design-time: the product doesn\u2019t show this row '
    'until it is enforced.</span>'
)
AUTOPILOT_INFRA_ROW = (
    '<li style="display:flex;gap:8px;align-items:flex-start"><svg class="ic '
    'sm" aria-hidden="true"><use href="#i-lock"/></svg><span>Infrastructure '
    'teardown: kubectl delete, terraform destroy, helm uninstall</span></li>'
)
AUTOPILOT_CAPTION_ADD = (
    'The always-denied list is the ten rows the app draws; kubectl delete, '
    'terraform destroy and helm uninstall are enforced under Production '
    'deploys and named in the Production targets note on the Approvals page, '
    'not as their own row.'
)

SETTINGS_CREW_ADD = (
    'This frame is an excerpt: the app page also draws Execution profiles, '
    'Autopilot, Autopilot by area, Always denied, Device notifications, '
    'Daily digest, Dashboard, Lessons, Free disk space, Worker provider, '
    'Engine tiers and Production-linked targets, in the order of the Crew '
    'settings page.'
)

FIRST_BANNER_OLD = (
    '<b style="font-weight:500">Autopilot is Full for orbyn-engineering.</b>'
)
FIRST_BANNER_NEW = '<b style="font-weight:500">Autopilot is Full.</b>'
FIRST_EMPTY_OLD = (
    '<div class="cwstate" style="margin:36px auto 0"><b>No merges to review '
    'yet</b><p>When Crew merges a change it appears here, ranked by risk, '
    'with the proof and what wasn\u2019t verified.</p></div>'
)
FIRST_EMPTY_NEW = (
    '<div class="cwstate" style="margin:36px auto 0"><span class="t2">Main '
    'is healthy. Every merge to main is watched.</span><b>Nothing to '
    'review</b><p>Every change that reached main has been looked at. When '
    'Crew merges the next one it appears here, ranked by risk, with its '
    'proof and what wasn\u2019t verified.</p></div>'
)

SCOPE_PROJECT = 'orbyn-engineering'
NEEDS_CAPTION_ADD = (
    'The note names the repo and appears only when several repositories are '
    'registered; with one repository it is absent.'
)
NEEDS_EMPTY_LINK_OLD = (
    '<span class="ghost" style="height:28px">Open the Flow view</span>'
)
NEEDS_ONE_INBOX_OLD = (
    '<span><b style="font-weight:500;color:var(--t1)">Inbox</b> ' + MID +
    ' \u201cNothing needs you\u201d ' + MID + ' \u201cWhen something needs '
    'you, it appears here.\u201d</span>'
)

TRUST_CAPTION_ADD = (
    'With no merges at all the page reads \u201cThis repo has 0 merges. A '
    'rate shows from 10 merges, over the last 60 days, per repo on this '
    'device; until then Crew shows the individual results and the router '
    'uses defaults.\u201d above an empty By engine table (Engine, Reverted, '
    'Sample).'
)

FLOW_CAPTION_ADD = (
    'Board, Map and Lanes show the same line, No crews running, when '
    'nothing runs.'
)

TOAST_TEXT = 'The Orbyn service is taking a while to answer.'
TOAST_CAPTION = (
    'Beta. Built in web/src/app/shell/keys.ts, read at origin/main '
    '1369ef5a6: it shows when the service has not answered a slow read; no '
    'action, goes away by itself.'
)
ISSUES_NOT_REPORTED_CAPTION = (
    'Beta. Built in web/src/features/issues/IssueStates.tsx and '
    'IssuesNotReported.test.tsx: shown when the Issues flag is off and the '
    'service answers 404; no other call is made.'
)
NARROW_CAPTION = (
    'Beta (measured in the app at 800 px on main 0b0207b5c, and read from the '
    'stylesheet by pageBarWrap.test.ts). Below about 900 px the page '
    'heading\u2019s sub line wraps under the title: the meta (\u201c#188 '
    '\u00b7 GitHub \u00b7 owner/repo\u201d) on its own line in full, then '
    'the state pill on its own row under it, left aligned; one rule for every '
    'page that has a sub line, pull request pages included. Built in app pull '
    'request #2128 (PageBar.css, pageBarWrap.test.ts reads the stylesheet '
    'because jsdom has no layout). Pull request pages use the same rule and '
    'were not measured.'
)

TOAST_ID = 'toast-service-slow'
ISSUES_NOT_REPORTED_ID = 'issues-not-reported'
CIRCLE_DOT = (
    '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">'
    '<circle cx="12" cy="12" r="8.5"/>'
    '<circle cx="12" cy="12" r="3" fill="currentColor" '
    'stroke="none"/></svg>'
)
NARROW_ID = 'issues-detail-narrow-header'
DEVICE_LIVE_SCREEN_ID = 'device-live-screen'
DEVICE_LIVE_STARTING_ID = 'device-live-starting'
DEVICE_TEMPLATE_ID = 'device-input-android-touch'
NEW_P2_IDS = (ISSUES_NOT_REPORTED_ID, NARROW_ID, DEVICE_LIVE_SCREEN_ID,
              DEVICE_LIVE_STARTING_ID, TOAST_ID)

ENGLISH_IDS = (
    'english-shell',
    'english-engine',
    'english-detected',
    'english-proposed',
    'english-undo',
    'english-signedout',
    'english-offline',
    'english-redacted',
)
TERMINAL_ID = 'terminal'
DEVICE_SETUP_ACCESS_ID = 'device-setup-access'
DEVICE_MENU_ID = 'device-menu'
DEVICE_REVOKED_ID = 'device-agent-permission-revoked'
DEVICE_FLOAT_ID = 'device-float-docked-hint'
DEVICE_AGENT_IDS = (
    'device-agent-permission',
    'device-agent-permission-lead',
    'device-agent-permission-granted',
    DEVICE_REVOKED_ID,
    'device-agent-off',
    'device-agent-driving',
    'device-agent-paused',
    'device-agent-tools',
)
DEVICE_TOOLS_IOS_IDS = (
    'device-tools-appearance',
    'device-tools-text',
    'device-tools-location',
)
UNTOUCHED_DEVICE_IDS_P1 = (
    'device-tools-permissions',
    'device-tools-push',
    'device-tools-push-android',
    'device-tools-platforms',
    'device-tools-unavailable',
)
UNTOUCHED_DEVICE_IDS_P2 = (
    'device-tools-appearance-android',
    'device-tools-errors',
    'device-tools-push-result',
)

EXPLORER_DRAG_IDS = ('explorer-op-drag-file', 'explorer-op-drag-inside')
DEVICE_CAPTION_IDS = ('device-running', 'device-rotate-landscape')

P1_EDIT_IDS = (
    'issues-detail-built',
    'issues-list-built',
    's-source',
    's-x-source-more',
    'explorer-default',
) + EXPLORER_DRAG_IDS + (
    'explorer-op-drag-large',
    'explorer-op-narrow',
) + ENGLISH_IDS + (
    TERMINAL_ID,
    DEVICE_SETUP_ACCESS_ID,
    DEVICE_MENU_ID,
    DEVICE_REVOKED_ID,
    DEVICE_FLOAT_ID,
) + DEVICE_CAPTION_IDS + DEVICE_TOOLS_IOS_IDS
P1_CAPTION_EDIT_IDS = P1_EDIT_IDS

ENGLISH_SWITCH_ADD = (
    'The switch reads Suggest, Shell, Engine in the app. An empty line shows '
    'the placeholder \u201cType a command, or ask a question\u201d, a '
    'History button at the right, the hint \u201cRuns in the shell as typed. '
    'Nothing is sent to the engine.\u201d and the keys \u201cEnter runs '
    '\u00b7 Shift+Enter new line \u00b7 Tab complete \u00b7 Ctrl+R history '
    '\u00b7 Ctrl+/ mode\u201d.'
)
TERMINAL_CAPTION_ADD = (
    'The first tab is named Terminal until the shell names it; blocks draw in '
    'Watch only mode and the interactive view is the raw terminal.'
)
DEVICE_SETUP_ACCESS_ROUND2 = (
    'The switch lives here, in step 3 of the setup hub, and the Devices menu '
    'entry Agent access\u2026 opens the hub on this step (app pull request '
    '#2129 wired the component; the placement is Engineering\u2019s to mount).'
)
DEVICE_MENU_ROUND2 = (
    'Agent access\u2026 opens the setup hub on step 3, where the switch lives '
    '(device-setup-access).'
)
DEVICE_SETUP_ACCESS_OLD_BLOCK = (
    'Planned (H27): the agent-device CLI is not integrated. In the app the '
    'switch works only against the mock; with no setup client the step says '
    '\u201cAgent access is not available on this service yet; it always stays '
    'off.\u201d and Finish is shut, so the permission flow drawn here cannot '
    'happen yet (H42).'
)
DEVICE_SETUP_ACCESS_NEW_BLOCK = (
    'Beta (jsdom-tested; app pull requests #2129 and #2130). The switch reads '
    'and writes GET/PUT /api/devices/agent-access; a 404 draws the Planned '
    'note and a disabled switch; without the person key (a browser tab) the '
    'switch is hidden. The shipped setting still refuses true in release '
    'builds until the agent-device CLI is integrated (H42), so the switch '
    'cannot be turned on there: the service\u2019s sentence shows under it and '
    'the switch stays off. The permission flow in the agent frames cannot '
    'happen yet.'
)
DEVICE_SETUP_SWITCH_ROW_END = (
    '<span class="tgl" role="switch" aria-checked="false" '
    'aria-label="Let agents use devices"></span></div></div>'
)
DEVICE_SETUP_STATUS_ROW = (
    '<div class="pb-row" style="border-top:0;min-height:0;padding:0 2px 8px '
    '34px"><div class="pb-rl"><small>Off. Agents cannot use devices.</small>'
    '</div></div>'
)
DEVICE_MENU_OLD_AGENT_LINE = 'Agent access\u2026 (Planned, disabled)'
DEVICE_MENU_NEW_AGENT_LINE = (
    'Agent access\u2026 (enabled; opens the setup hub on step 3, '
    'device-setup-access; app pull request #2130)'
)
DEVICE_MENU_OLD_NOT_BUILT = (
    'Not built: the agent-access toggle, any tool check and install on the '
    'service.'
)
DEVICE_MENU_NEW_BUILT = (
    'The agent-access switch is built (device-setup-access); Tool versions'
    '\u2026 and any tool check and install on the service are not.'
)
DEVICE_MENU_ROW_OLD = (
    '<div class="mi" role="menuitem" aria-disabled="true" style="opacity:.78">'
    '<svg class="ic sm" aria-hidden="true"><use href="#i-agent"/></svg>Agent '
    'access\u2026<span class="st planned" style="margin-left:auto;height:18px;'
    'padding:0 7px;font-size:10.5px"><i class="sd"></i>Planned</span></div>'
)
DEVICE_MENU_ROW_NEW = (
    '<div class="mi" role="menuitem" tabindex="0"><svg class="ic sm" '
    'aria-hidden="true"><use href="#i-agent"/></svg>Agent access\u2026</div>'
)
DEVICE_REVOKED_OLD = (
    'the app has an Agent access setting but no screen shows it yet, so where '
    'it will live is not settled'
)
DEVICE_REVOKED_NEW = (
    'The Agent access switch lives in the setup hub step 3, opened from '
    'Agent access\u2026 in the Devices menu (device-setup-access, built). The '
    'request card and the thread rows in this frame are not mounted in a '
    'production screen yet and nothing can turn access on in a release build, '
    'so this frame stays Planned (H27, H42).'
)

EXPLORER_DRAG_OPEN_OLD = 'Planned: '
EXPLORER_DRAG_OPEN_NEW = (
    'Beta (jsdom-tested; no real-service drag spec yet, nothing was run in a '
    'browser): '
)
EXPLORER_DRAG_STALE = (
    'Web: no screen calls rpcWritesApi.mutateFile (R1) and nothing in the '
    'explorer accepts a drop; a file row of the thread\u2019s own worktree is '
    'draggable today only to add it to the message (ExplorerRow.tsx sets the '
    'mention payload; a folder row is not draggable), and no web test covers a '
    'move.'
)
EXPLORER_DRAG_NEW = (
    'Built in app pull request #2125 (Explorer.tsx, useFileDrag.ts, '
    'fileDragModel.ts; tests in fileDrag.test.tsx and fileDragModel.test.ts, '
    'jsdom): a file or folder of the thread\u2019s own worktree is draggable; '
    'the one valid folder under the pointer, or the current worktree\u2019s '
    'root row, shows the selected row with a 1.5 px ring (80 ms fade, none '
    'under reduced motion); nothing unfolds while dragging and the receiving '
    'folder unfolds, selected and focused, after the drop; the source row dims '
    'to half while the request is out and a second drag is ignored; Escape '
    'cancels; a touch pointer does not start a drag; the keyboard way is F2 '
    'with a typed path (one move, not a rename in the folder); without the '
    'person key there is no drag and no field; the service\u2019s refusal '
    'shows verbatim in a toast after \u201cCouldn\u2019t move it.\u201d, '
    'which has no action; an open tab follows the file and a folder move '
    'retargets every tab under it.'
)
EXPLORER_LARGE_NEW = (
    'Web: built in app pull request #2125; the toast shows the service\u2019s '
    'sentence verbatim (tested with a refusal text that contains this '
    'sentence). The service\u2019s 20,000-entry limit (write.rs) has no test '
    'of its own, so this frame stays Planned until one exists.'
)
EXPLORER_NARROW_STALE = (
    'Web: no screen calls rpcWritesApi.mutateFile (R1): the tree rows have no '
    'create, rename or delete, and the file menu offers only Open, Open in an '
    'outside editor, Add to this thread, Copy path, Copy relative path and '
    'Reveal (Explorer.tsx openMenu); a folder row has no menu at all.'
)
EXPLORER_NARROW_NEW = (
    'Web: built (create, rename and delete in the explorer, app pull request '
    '#2125 added the narrow-field test fileOpsNarrow.test.tsx). That test '
    'reads the row-wide and wrapping rules from fileOps.css because jsdom has '
    'no layout; the layout was also measured in the app at 180 px.'
)
EXPLORER_NARROW_OPEN_NEW = (
    'Beta (measured in the app at a 180 px sidebar, and tested in jsdom by '
    'fileOpsNarrow.test.tsx): '
)
EXPLORER_NARROW_WRAP_OLD = (
    'the refusal under it wraps to two lines instead of shortening'
)
EXPLORER_NARROW_WRAP_NEW = (
    'the refusal under it wraps to as many lines as it needs (three for '
    '\u201cThat file or folder was not found.\u201d at 180 px) instead of '
    'shortening'
)
EXPLORER_NARROW_REFUSAL_OLD = 'The destination already exists.'
EXPLORER_NARROW_REFUSAL_NEW = 'That file or folder was not found.'
EXPLORER_NARROW_ALERT_OLD = (
    '<div class="x2banner err" role="alert" style="margin:2px 6px 4px '
    'calc(8px + 4 * 13px);padding:5px 8px 6px;font-size:11.5px"><span '
    'class="berr">' + EXPLORER_NARROW_REFUSAL_OLD + '</span></div>'
)
EXPLORER_NARROW_ALERT_NEW = (
    '<div class="x2banner err" role="alert" style="margin:2px 6px 4px '
    'calc(8px + 4 * 13px);padding:5px 8px 6px;font-size:11.5px"><span '
    'class="berr">That file or<br>folder was not<br>found.</span></div>'
)
EXPLORER_TOAST_PREFIX = (
    'The toast prefix \u201cCouldn\u2019t move it.\u201d is proposed, after '
    '\u201cCouldn\u2019t open it.\u201d.'
)
READ_FROM_SOURCE = (
    'Read from the source with git show; the app was not run.'
)
EXPLORER_LEFTOVER_IDS = (
    'explorer-op-drag-file',
    'explorer-op-drag-inside',
    'explorer-op-drag-large',
    'explorer-op-narrow',
)

DEVICE_TOOLS_NOT_VERIFIED_PILL = (
    '<span class="st "><i class="sd"></i>Not verified</span>'
)
DEVICE_TOOLS_CHECKED_PILL = (
    '<span class="st "><i class="sd"></i>Checked on an iOS simulator</span>'
)
DEVICE_TOOLS_NOT_SEEN_TEXT = (
    '<span class="t3" style="font-size:11.5px">Not seen on a real device '
    'yet</span>'
)
DEVICE_TOOLS_CAPTION_OLD = (
    'Every pane carries Not verified: nothing has run against a real device, '
    'simctl or adb.'
)
DEVICE_TOOLS_CAPTION_NEW = (
    'This pane was run against a real iPhone 17 simulator through simctl and '
    'matched it (Engineering, 1 Dec 2026; no screenshots kept). The panes for '
    'permissions and push were not observed (no user app installed) and '
    'nothing ran on Android, so those frames, and every Android frame, keep '
    'Not verified.'
)

DEVICE_RUNNING_ID = 'device-running'
DEVICE_ROTATE_ID = 'device-rotate-landscape'
DEVICE_RUNNING_ADD = (
    'These frames draw a service that does not list the frame action; with it '
    'the stage shows the live screen (device-live-screen).'
)
DEVICE_LIVE_CAPTION = (
    'Beta. Built in app pull request(s) for H20 (liveStream.ts, '
    'DeviceView.tsx; tests liveStream.test.ts and '
    'DeviceLive.production.test.tsx, jsdom). When GET /api/devices/{id} lists '
    'the frame action, the stage polls POST /api/devices/{id}/actions '
    '{type: frame} one PNG at a time, 400 ms after each answer (a busy answer '
    'waits a second; five failures in a row stop the stream and the view '
    'offers Try again; nothing is polled while the window is hidden), and '
    'draws each frame in place. Judged also on the live copy of main '
    'c50571ae6 with a fake adb: layout and pills as drawn here (the fixture '
    'picture did not decode, so the picture itself is a sketch). Pointer, '
    'typing and agent state stay Planned. The other device frames draw a '
    'service that does not list frame.'
)
DEVICE_STARTING_CAPTION = (
    'Beta. Until the first frame arrives the stage says Starting the live '
    'screen\u2026 (DeviceView.tsx waitingForFrame); a frame that does not '
    'start with the PNG prefix is dropped, so a service that answers anything '
    'else stays here.'
)
DEVICE_BAR_OLD = (
    '<div style="display:flex;align-items:baseline;flex-wrap:wrap;gap:4px '
    '10px"><b style="color:var(--t1)">Pixel 8</b><span class="t3" '
    'style="font-size:12px">Running</span><span aria-label="Orientation" '
    'style="font-size:12px;color:var(--t1);font-variant-numeric:tabular-nums">'
    'Portrait</span></div>'
)
DEVICE_BAR_NEW = (
    '<div style="display:flex;align-items:baseline;flex-wrap:wrap;gap:4px '
    '10px"><b style="color:var(--t1)">Pixel 8</b><span class="t3" '
    'style="font-size:12px">\u00b7</span><span class="t3" '
    'style="font-size:12px">Running</span><span class="t3" '
    'style="font-size:12px">\u00b7</span><span aria-label="Orientation" '
    'style="font-size:12px;color:var(--t1);font-variant-numeric:tabular-nums">'
    'Portrait</span></div>'
)
DEVICE_PILLS_OLD = (
    '<div style="display:flex;flex-wrap:wrap;gap:6px"><span class="st '
    'planned" style="height:20px">Record \u00b7 Planned</span><span '
    'class="st planned" style="height:20px">Device tools \u00b7 '
    'Planned</span></div>'
)
DEVICE_PILLS_NEW = (
    '<div style="display:flex;flex-wrap:wrap;gap:6px"><span class="st '
    'planned" style="height:20px">Record \u00b7 Planned</span><span '
    'class="st planned" style="height:20px">Type text \u00b7 Planned</span>'
    '<span class="st planned" style="height:20px">Device tools \u00b7 '
    'Planned</span></div>'
)
DEVICE_BODY_START = (
    '<div style="position:relative;display:flex;align-items:center;'
    'justify-content:center;min-height:80px;'
)
DEVICE_TOOLBAR_START = '<div role="toolbar" aria-label="Device controls"'
DEVICE_LIVE_BODY = (
    '<div style="position:relative;display:flex;align-items:center;'
    'justify-content:center;min-height:80px;padding:8px;box-sizing:border-box;'
    'border:1px solid var(--line);border-radius:8px;overflow:hidden"><div '
    'class="pb-phone and" style="width:176px;height:276px;border-radius:20px;'
    'flex:none" role="img" aria-label="Live screen of Pixel 8"><div '
    'class="pb-app"><div class="pb-sb"><span>9:41</span><span '
    'class="pb-punch"></span></div><div style="flex:1;display:grid;'
    'grid-template-columns:repeat(3,1fr);gap:10px 12px;align-content:start;'
    'padding:6px 0 44px"><span style="height:30px;border-radius:9px;'
    'background:var(--raise)"></span><span style="height:30px;border-radius:'
    '9px;background:var(--raise)"></span><span style="height:30px;'
    'border-radius:9px;background:var(--raise)"></span><span style="height:'
    '30px;border-radius:9px;background:var(--raise)"></span><span '
    'style="height:30px;border-radius:9px;background:var(--raise)"></span>'
    '<span style="height:30px;border-radius:9px;background:var(--raise)">'
    '</span></div><div style="position:absolute;left:12px;right:12px;'
    'bottom:18px;display:flex;justify-content:center;gap:10px"><span '
    'style="width:28px;height:28px;border-radius:9px;background:var(--raise)">'
    '</span><span style="width:28px;height:28px;border-radius:9px;'
    'background:var(--raise)"></span><span style="width:28px;height:28px;'
    'border-radius:9px;background:var(--raise)"></span><span style="width:'
    '28px;height:28px;border-radius:9px;background:var(--raise)"></span>'
    '</div></div><span class="pb-home"></span></div></div>'
)
DEVICE_STARTING_BODY = (
    '<div style="position:relative;display:flex;align-items:center;'
    'justify-content:center;min-height:276px;padding:8px;box-sizing:'
    'border-box;border:1px solid var(--line);border-radius:8px;'
    'overflow:hidden"><p style="margin:0;color:var(--t2);font-size:12px;'
    'overflow-wrap:anywhere;line-height:1.4">Starting the live screen'
    '\u2026</p></div>'
)

MODE_GROUP_OPEN = (
    '<span class="pe-mode" role="radiogroup" aria-label="Where this line '
    'goes">'
)
CREW_EDIT_IDS = (
    'autopilot-setting',
    'settings-crew',
    'autopilot-first-run',
    'needsyou-empty',
    'needs-one-source-idle',
    'trust-low-sample',
    'flow-empty-crews',
)

ATTENTION_TOAST = 'attention-toast'
ATTENTION_TOAST_OLD = (
    '<div class="toast" role="status" style="left:16px;right:auto;'
    'bottom:126px;max-width:380px"><span class="dot amber"></span><span>'
    'Claude Code needs you in \u201cdev\u201d ' + MID + ' Fix login '
    'redirect</span><span class="ta"><span class="ghost sm" '
    'role="button">Open</span></span></div>'
)
ATTENTION_TOAST_NEW = (
    '<div class="toast" role="status" style="left:16px;right:auto;'
    'bottom:126px;max-width:380px"><span>' + TOAST_TEXT + '</span></div>'
)

# Sanity checks on the constants themselves.
assert PIN == 'Pass 258 (app origin/main 1369ef5a6)'
assert PIN.count(APP_MAIN) == 1 and PIN.endswith(')')
assert PIN.count('Pass') == 1 and not PIN.endswith('.')
assert PIN_SENTENCE == ' ' + PIN + '.'
assert PIN_SENTENCE.startswith(' ') and PIN_SENTENCE.endswith(PIN + '.')
assert PIN_SENTENCE.count(PIN) == 1
assert len(PIN_SENTENCE.encode('utf-8')) == 38
assert PIN_IOS == 'Pass 258 (app origin/main c50571ae6)'
assert PIN_IOS.count(APP_MAIN_IOS) == 1 and PIN_IOS.endswith(')')
assert PIN_IOS.count('Pass') == 1 and not PIN_IOS.endswith('.')
assert PIN_IOS_SENTENCE == ' ' + PIN_IOS + '.'
assert PIN_IOS_SENTENCE.startswith(' ') and PIN_IOS_SENTENCE.endswith(
    PIN_IOS + '.')
assert PIN_IOS_SENTENCE.count(PIN_IOS) == 1
assert len(DEVICE_TOOLS_IOS_IDS) == 3 and len(set(DEVICE_TOOLS_IOS_IDS)) == 3

assert ISSUES_OLD == 'Issues<span class="n">Beta</span>'
assert ISSUES_NEW == 'Issues'
assert ISSUES_OLD.count('Issues') == 1
assert ISSUES_OLD != ISSUES_NEW
assert ISSUES_DELTA == -27, ISSUES_DELTA
assert P1_ISSUES + P2_ISSUES == TOTAL_ISSUES == 124
assert P1_ISSUES * ISSUES_DELTA + P2_ISSUES * ISSUES_DELTA == -3_348

assert BITBUCKET_OLD.startswith('Bitbucket has no command line tool. GitHub')
assert BITBUCKET_OLD.endswith('never shown again.')
assert BITBUCKET_NEW == (
    'Bitbucket has no command line tool, and Orbyn holds no forge tokens.')
assert BITBUCKET_NEW.count('Bitbucket') == 1
assert BITBUCKET_OLD.count('Bitbucket') == 1
assert 'gh sign-in' not in BITBUCKET_NEW
assert 'keychain' not in BITBUCKET_NEW
assert SOURCE_EXPECTED_SIDS == ('s-source', 's-x-source-more')
assert SOURCE_REQUESTED_SIDS == ('s-source', 's-x-source-states')
assert len(SOURCE_EXPECTED_SIDS) == 2 and len(set(SOURCE_EXPECTED_SIDS)) == 2
assert SOURCE_EXPECTED_SIDS[0] == 's-source'
assert SOURCE_REQUESTED_SIDS[1] not in SOURCE_EXPECTED_SIDS
assert SOURCE_CAPTION_ADD.startswith('A host whose tool is missing reads')
assert SOURCE_CAPTION_ADD.endswith('once the tool is installed.')
assert '\u201c' in SOURCE_CAPTION_ADD and '\u201d' in SOURCE_CAPTION_ADD
assert 'Can\u2019t reach GitLab' in SOURCE_CAPTION_ADD

assert EXPLORER_OLD == (
    'project \u2192 Threads and Worktrees \u2192 the worktree\u2019s files')
assert EXPLORER_OLD.count('\u2192') == 2
assert EXPLORER_NEW.startswith('project \u2192 Worktrees \u2192 ')
assert 'Files view' in EXPLORER_NEW and 'Projects row' in EXPLORER_NEW
assert 'Threads and Worktrees' not in EXPLORER_NEW
assert EXPLORER_ADD.startswith('A slow tree read shows the toast')
assert 'toast-service-slow' in EXPLORER_ADD
assert EXPLORER_DRAG_OPEN_OLD == 'Planned: '
assert EXPLORER_DRAG_OPEN_NEW.startswith('Beta (jsdom-tested; ')
assert EXPLORER_DRAG_STALE.startswith('Web: no screen calls rpcWritesApi.mutateFile')
assert EXPLORER_DRAG_STALE.endswith('and no web test covers a move.')
assert EXPLORER_DRAG_NEW.startswith('Built in app pull request #2125')
assert EXPLORER_DRAG_NEW.endswith('retargets every tab under it.')
assert 'Couldn\u2019t move it.' in EXPLORER_DRAG_NEW
assert EXPLORER_LARGE_NEW.startswith('Web: built in app pull request #2125;')
assert 'fileOpsNarrow.test.tsx' in EXPLORER_NARROW_NEW
assert 'so this frame stays Planned' not in EXPLORER_NARROW_NEW
assert EXPLORER_TOAST_PREFIX == (
    'The toast prefix \u201cCouldn\u2019t move it.\u201d is proposed, after '
    '\u201cCouldn\u2019t open it.\u201d.')
assert READ_FROM_SOURCE == (
    'Read from the source with git show; the app was not run.')
assert len(EXPLORER_LEFTOVER_IDS) == 4
assert set(EXPLORER_LEFTOVER_IDS) == {
    'explorer-op-drag-file', 'explorer-op-drag-inside',
    'explorer-op-drag-large', 'explorer-op-narrow'}
assert DEVICE_FLOAT_ID == 'device-float-docked-hint'
assert DEVICE_FLOAT_ID in P1_EDIT_IDS
assert 'the layout was also measured in the app at 180 px.' in (
    EXPLORER_NARROW_NEW)
assert EXPLORER_NARROW_OPEN_NEW.startswith(
    'Beta (measured in the app at a 180 px sidebar, and tested in jsdom by ')
assert 'wraps to two lines' not in EXPLORER_NARROW_WRAP_NEW
assert 'three for \u201cThat file or folder was not found.\u201d' in (
    EXPLORER_NARROW_WRAP_NEW)
assert EXPLORER_NARROW_REFUSAL_OLD == 'The destination already exists.'
assert EXPLORER_NARROW_REFUSAL_NEW == 'That file or folder was not found.'
assert 'That file or<br>folder was not<br>found.' in (
    EXPLORER_NARROW_ALERT_NEW)
assert 'x2banner err' in EXPLORER_NARROW_ALERT_NEW
assert 'x2banner err' in EXPLORER_NARROW_ALERT_OLD
assert DEVICE_RUNNING_ADD.endswith('(device-live-screen).')
assert DEVICE_LIVE_CAPTION.startswith('Beta. Built in app pull request(s) for H20')
assert DEVICE_STARTING_CAPTION.startswith('Beta. Until the first frame arrives')
assert '{type: frame}' in DEVICE_LIVE_CAPTION
assert 'Starting the live screen\u2026' in DEVICE_STARTING_BODY
assert 'Pixel 8' in DEVICE_BAR_NEW and 'Running' in DEVICE_BAR_NEW
assert 'Portrait' in DEVICE_BAR_NEW
assert DEVICE_PILLS_NEW.count('Planned</span>') == 3
assert 'Live screen' not in DEVICE_PILLS_NEW

assert AUTOPILOT_APPLIES_OLD.endswith('a crew can override the repo.')
assert AUTOPILOT_APPLIES_NEW == (
    'Applies to every repo; a crew can override the repo.')
assert AUTOPILOT_APPLIES_OLD.count(MID) == 1
assert MID not in AUTOPILOT_APPLIES_NEW
assert AUTOPILOT_PICKER.count('orbyn-engineering') == 1
assert AUTOPILOT_PLANNED.count('Planned') == 1
assert AUTOPILOT_DESIGN_NOTE.count('Design-time') == 1
assert AUTOPILOT_CAPTION_ADD.startswith('The always-denied list is the ten rows')
assert AUTOPILOT_CAPTION_ADD.endswith('not as their own row.')
assert 'kubectl delete, terraform destroy and helm uninstall' in (
    AUTOPILOT_CAPTION_ADD)
assert 'Infrastructure teardown' not in AUTOPILOT_CAPTION_ADD
assert AUTOPILOT_INFRA_ROW.count('Infrastructure teardown') == 1
assert AUTOPILOT_INFRA_ROW.startswith('<li ') and AUTOPILOT_INFRA_ROW.endswith('</li>')

assert SETTINGS_CREW_ADD.startswith('This frame is an excerpt: ')
assert SETTINGS_CREW_ADD.endswith('the Crew settings page.')
assert SETTINGS_CREW_ADD.count('Execution profiles') == 1
assert SETTINGS_CREW_ADD.count('Production-linked targets') == 1

assert FIRST_BANNER_OLD.count('orbyn-engineering') == 1
assert FIRST_BANNER_NEW == '<b style="font-weight:500">Autopilot is Full.</b>'
assert 'No merges to review yet' in FIRST_EMPTY_OLD
assert 'When Crew merges a change it appears here' in FIRST_EMPTY_OLD
assert 'Main is healthy. Every merge to main is watched.' in FIRST_EMPTY_NEW
assert '<b>Nothing to review</b>' in FIRST_EMPTY_NEW
assert 'Every change that reached main has been looked at.' in FIRST_EMPTY_NEW

assert SCOPE_PROJECT == 'orbyn-engineering'
assert NEEDS_CAPTION_ADD.startswith('The note names the repo')
assert NEEDS_CAPTION_ADD.endswith('with one repository it is absent.')
assert 'several repositories are registered' in NEEDS_CAPTION_ADD
assert 'Autonomy shows' not in NEEDS_CAPTION_ADD
assert 'Nothing needs you' in NEEDS_ONE_INBOX_OLD
assert 'When something needs you, it appears here.' in NEEDS_ONE_INBOX_OLD
assert NEEDS_EMPTY_LINK_OLD in (
    '<span class="ghost" style="height:28px">Open the Flow view</span>')

assert TRUST_CAPTION_ADD.startswith('With no merges at all the page reads ')
assert TRUST_CAPTION_ADD.endswith('(Engine, Reverted, Sample).')
assert 'This repo has 0 merges.' in TRUST_CAPTION_ADD
assert 'A rate shows from 10 merges' in TRUST_CAPTION_ADD
assert FLOW_CAPTION_ADD.startswith('Board, Map and Lanes show the same line')
assert FLOW_CAPTION_ADD.endswith('when nothing runs.')
assert 'No crews running' in FLOW_CAPTION_ADD

assert TOAST_TEXT == 'The Orbyn service is taking a while to answer.'
assert TOAST_CAPTION.startswith('Beta. ')
assert 'web/src/app/shell/keys.ts' in TOAST_CAPTION
assert 'goes away by itself.' in TOAST_CAPTION
assert ISSUES_NOT_REPORTED_CAPTION.startswith('Beta. ')
assert 'IssueStates.tsx' in ISSUES_NOT_REPORTED_CAPTION
assert 'IssuesNotReported.test.tsx' in ISSUES_NOT_REPORTED_CAPTION
assert 'answers 404' in ISSUES_NOT_REPORTED_CAPTION
assert NARROW_CAPTION.startswith(
    'Beta (measured in the app at 800 px on main ')
assert '0b0207b5c' in NARROW_CAPTION
assert 'Pull request pages use the same rule and were not measured.' in (
    NARROW_CAPTION)
assert 'stays Planned' not in NARROW_CAPTION
assert len(NEW_P2_IDS) == 5 and len(set(NEW_P2_IDS)) == 5
assert len(ENGLISH_IDS) == 8 and len(set(ENGLISH_IDS)) == 8
assert len(P1_EDIT_IDS) == 27 and len(set(P1_EDIT_IDS)) == 27
assert set(DEVICE_TOOLS_IOS_IDS) <= set(P1_EDIT_IDS)
assert set(EXPLORER_DRAG_IDS) <= set(P1_EDIT_IDS)
assert 'explorer-op-drag-large' in P1_EDIT_IDS
assert 'explorer-op-narrow' in P1_EDIT_IDS
assert set(DEVICE_CAPTION_IDS) <= set(P1_EDIT_IDS)
assert DEVICE_LIVE_SCREEN_ID in NEW_P2_IDS
assert DEVICE_LIVE_STARTING_ID in NEW_P2_IDS
assert set(ENGLISH_IDS) <= set(P1_EDIT_IDS)
assert TERMINAL_ID in P1_EDIT_IDS
assert DEVICE_SETUP_ACCESS_ID in P1_EDIT_IDS
assert DEVICE_MENU_ID in P1_EDIT_IDS
assert DEVICE_REVOKED_ID in P1_EDIT_IDS
assert 'english-narrow' not in P1_EDIT_IDS
assert ENGLISH_SWITCH_ADD.startswith('The switch reads Suggest, Shell, Engine')
assert ENGLISH_SWITCH_ADD.endswith('Ctrl+/ mode\u201d.')
assert 'Type a command, or ask a question' in ENGLISH_SWITCH_ADD
assert 'Runs in the shell as typed. Nothing is sent to the engine.' in (
    ENGLISH_SWITCH_ADD)
assert TERMINAL_CAPTION_ADD.startswith('The first tab is named Terminal')
assert len(DEVICE_AGENT_IDS) == 8 and len(set(DEVICE_AGENT_IDS)) == 8
assert DEVICE_REVOKED_ID in DEVICE_AGENT_IDS
assert DEVICE_SETUP_ACCESS_OLD_BLOCK.startswith('Planned (H27): ')
assert DEVICE_SETUP_ACCESS_NEW_BLOCK.startswith(
    'Beta (jsdom-tested; app pull requests #2129 and #2130).')
assert 'GET/PUT /api/devices/agent-access' in (
    DEVICE_SETUP_ACCESS_NEW_BLOCK)
assert 'Finish is shut' not in DEVICE_SETUP_ACCESS_NEW_BLOCK
assert 'works only against the mock' not in DEVICE_SETUP_ACCESS_NEW_BLOCK
assert 'Off. Agents cannot use devices.' in DEVICE_SETUP_STATUS_ROW
assert 'pb-rl' in DEVICE_SETUP_STATUS_ROW and '<small>' in (
    DEVICE_SETUP_STATUS_ROW)
assert DEVICE_MENU_OLD_AGENT_LINE == 'Agent access\u2026 (Planned, disabled)'
assert 'enabled; opens the setup hub on step 3' in DEVICE_MENU_NEW_AGENT_LINE
assert DEVICE_MENU_OLD_NOT_BUILT.startswith('Not built: ')
assert 'Tool versions\u2026' in DEVICE_MENU_NEW_BUILT
assert 'aria-disabled="true"' in DEVICE_MENU_ROW_OLD
assert 'st planned' in DEVICE_MENU_ROW_OLD
assert 'aria-disabled' not in DEVICE_MENU_ROW_NEW
assert 'st planned' not in DEVICE_MENU_ROW_NEW
assert 'tabindex="0"' in DEVICE_MENU_ROW_NEW
assert DEVICE_REVOKED_OLD in (
    'the app has an Agent access setting but no screen shows it yet, so where '
    'it will live is not settled')
assert DEVICE_REVOKED_NEW.startswith('The Agent access switch lives')
assert 'device-setup-access, built' in DEVICE_REVOKED_NEW
assert DEVICE_REVOKED_NEW.endswith('stays Planned (H27, H42).')
assert len(CREW_EDIT_IDS) == 7 and len(set(CREW_EDIT_IDS)) == 7
assert not set(P1_EDIT_IDS) & set(NEW_P2_IDS)
assert not set(P1_EDIT_IDS) & set(CREW_EDIT_IDS)
assert ATTENTION_TOAST_OLD.count('Open</span>') == 1
assert ATTENTION_TOAST_NEW.count(TOAST_TEXT) == 1
assert 'Open</span>' not in ATTENTION_TOAST_NEW


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


OUT1 = arg('--out-page1')
OUT2 = arg('--out-page2')
DRY = '--dry-run' in sys.argv
READ1 = os.path.abspath(OUT1) if OUT1 else PAGE1
READ2 = os.path.abspath(OUT2) if OUT2 else PAGE2
assert os.path.realpath(READ1) != os.path.realpath(READ2), (
    'page 1 and page 2 are the same path')
assert os.path.realpath(READ1) != os.path.realpath(CREW), (
    'page 1 and crew are the same path')
assert os.path.realpath(READ2) != os.path.realpath(CREW), (
    'page 2 and crew are the same path')
assert os.path.exists(READ1), READ1
assert os.path.exists(READ2), READ2
assert os.path.exists(CREW), CREW
if DRY:
    WRITE1 = WRITE2 = None
else:
    WRITE1 = READ1
    WRITE2 = READ2
assert WRITE1 is None or os.path.realpath(WRITE1) == os.path.realpath(READ1)
assert WRITE2 is None or os.path.realpath(WRITE2) == os.path.realpath(READ2)


def read_text(path):
    with open(path, encoding='utf-8', newline='') as f:
        return f.read()


def write_text(path, text):
    data = text.encode('utf-8')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    with open(path, 'rb') as f:
        assert f.read() == data, ('write did not round-trip', path)
    assert os.path.getsize(path) == len(data), (
        path, os.path.getsize(path), len(data))


def sha256(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).hexdigest()


def blen(text):
    return len(text.encode('utf-8'))


def sub1(s, old, new, what=''):
    assert old, what
    n = s.count(old)
    assert n == 1, '%s: expected exactly 1 occurrence, found %d' % (
        what or old[:120], n)
    out = s.replace(old, new, 1)
    assert out != s, what or old[:120]
    return out


class Balance(HTMLParser):
    VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input',
            'link', 'meta', 'param', 'source', 'track', 'wbr'}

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


def section_ids(text):
    return re.findall(r'<section id="([^"]+)">', text)


def id_attributes(text):
    return re.findall(r'\bid="([^"]+)"', text)


def duplicate_ids(text):
    seen, dups = set(), {}
    for value in id_attributes(text):
        if value in seen:
            dups[value] = dups.get(value, 1) + 1
        else:
            seen.add(value)
    return dups


def read_section(text, sid):
    marker = '<section id="%s">' % sid
    n = text.count(marker)
    assert n == 1, (sid, 'section marker count', n)
    start = text.index(marker)
    end = text.index('</section>', start) + len('</section>')
    sec = text[start:end]
    assert sec.startswith(marker), sid
    assert sec.endswith('</section>'), sid
    assert sec.count('<section') == 1, (sid, 'nested section')
    assert sec.count('</section>') == 1, (sid, 'nested section close')
    return sec


def caption_of(sec, sid):
    h2_end = sec.index('</h2>') + len('</h2>')
    assert sec.count('<h2>', 0, h2_end) == 1, (sid, 'h2 count')
    assert sec[h2_end:h2_end + 3] == '<p>', (
        sid, 'caption is not the first paragraph')
    p_end = sec.index('</p>', h2_end)
    cap = sec[h2_end + len('<p>'):p_end]
    assert cap, (sid, 'empty caption')
    return h2_end, p_end, cap


def stage_of(sec, sid):
    marker = '<div class="stage">'
    n = sec.count(marker)
    assert n == 1, (sid, 'stage marker count', n)
    assert sec.endswith('</div></section>'), (sid, 'stage is not the last child')
    start = sec.index(marker)
    stage = sec[start:-len('</section>')]
    assert stage.startswith(marker), sid
    assert stage.endswith('</div>'), sid
    assert stage.count(marker) == 1, (sid, 'nested stage')
    return stage


def set_caption(sec, sid, old_cap, new_cap):
    old = '<p>%s</p>' % old_cap
    assert sec.count(old) == 1, (sid, 'old caption count', sec.count(old))
    out = sec.replace(old, '<p>%s</p>' % new_cap, 1)
    assert out.count('<p>%s</p>' % new_cap) == 1, (sid, 'new caption count')
    assert out.count(old) == 0, (sid, 'old caption remains')
    return out


def pinned(cap):
    return cap.count(PIN) == 1 and cap.endswith(PIN_SENTENCE)


def expected_pin(sid):
    return PIN_IOS if sid in DEVICE_TOOLS_IOS_IDS else PIN


def add_pin(cap, pin=PIN, pin_sentence=PIN_SENTENCE):
    assert cap.count(pin) == 0, cap[-200:]
    assert not cap.endswith(' '), cap[-200:]
    out = cap + pin_sentence
    assert out.count(pin) == 1
    assert out.endswith(pin_sentence)
    return out


def add_sentence(cap, sentence):
    assert sentence and sentence.endswith('.'), sentence
    assert cap.count(sentence) == 0, sentence
    assert not cap.endswith(' '), cap[-200:]
    out = cap + ' ' + sentence
    assert out.count(sentence) == 1
    return out


def strip_explorer_leftovers(cap, sid):
    """Delete the round-3 toast-prefix sentence and the Read-from-source
    sentence from the four explorer captions, printing the counts."""
    n_toast = cap.count(EXPLORER_TOAST_PREFIX)
    n_read = cap.count(READ_FROM_SOURCE)
    print('%s toast-prefix sentences: %d' % (sid, n_toast))
    print('%s Read-from-source sentences: %d' % (sid, n_read))
    if n_toast:
        cap = sub1(cap, ' ' + EXPLORER_TOAST_PREFIX, '',
                   sid + ' toast-prefix sentence')
    if n_read:
        cap = sub1(cap, ' ' + READ_FROM_SOURCE, '',
                   sid + ' Read-from-source sentence')
    assert cap.count(EXPLORER_TOAST_PREFIX) == 0, sid
    assert cap.count(READ_FROM_SOURCE) == 0, sid
    assert not cap.endswith(' '), (sid, cap[-200:])
    return cap


def h2_label(sec, sid):
    m = re.search(r'<span class="sbb-label">([^<]*)</span>', sec)
    assert m and m.group(1) in ('Planned', 'Beta'), (sid, 'h2 label')
    return m.group(1)


def outside_chunks(text, pieces):
    spans = []
    for label, piece in pieces:
        assert piece, label
        assert text.count(piece) == 1, (label, 'piece count', text.count(piece))
        start = text.index(piece)
        spans.append((start, start + len(piece), label))
    spans.sort()
    out, previous = [], 0
    for start, end, label in spans:
        assert start >= previous, (label, 'overlapping allowed spans')
        out.append(text[previous:start])
        previous = end
    out.append(text[previous:])
    return out


def missing(page, sid, cap, what, wanted, found):
    print('%s: missing exact string in section %s: %s' % (page, sid, what))
    print('wanted: %s' % wanted)
    print('found: %d' % found if isinstance(found, int) else 'found: %s' % found)
    print('caption: %s' % cap)
    sys.exit(1)


def measure_ids(page, text):
    ids = id_attributes(text)
    dups = duplicate_ids(text)
    return ids, dups



def first_issues_caption(text):
    for _sid in section_ids(text):
        _sec = read_section(text, _sid)
        if ISSUES_OLD in _sec:
            return _sid, caption_of(_sec, _sid)[2]
    for _sid in section_ids(text):
        _sec = read_section(text, _sid)
        if '>Issues<' in _sec:
            return _sid, caption_of(_sec, _sid)[2]
    return None, ''


def shell_parts(sec):
    tb_start = sec.index('<div class="tb">')
    ebody = sec.index('<div class="ebody"', tb_start)
    tb = sec[tb_start:ebody]
    assert tb.startswith('<div class="tb">') and tb.endswith('</div>'), tb[:80]
    aside_start = sec.index('<aside class="side">')
    aside_end = sec.index('</aside>', aside_start) + len('</aside>')
    aside = sec[aside_start:aside_end]
    assert aside.startswith('<aside class="side">')
    assert aside.endswith('</aside>')
    return tb, aside


def reorder_mode_switch(sec, sid):
    """Move the three-radio mode switch to Suggest | Shell | Engine.

    The selected radio (its class and aria-checked) is carried byte for byte.
    A section already in the app order is returned unchanged, so a second run
    is a no-op.
    """
    start = sec.index(MODE_GROUP_OPEN)
    end = sec.index('</span></span>', start) + len('</span></span>')
    block = sec[start:end]
    inner = block[len(MODE_GROUP_OPEN):-len('</span>')]
    radio_re = re.compile(
        r'<span class="[^"]*" role="radio"[^>]*>.*?</span>', re.S)
    radios = radio_re.findall(inner)
    assert len(radios) == 3, (sid, 'mode radios', len(radios))
    by_label = {}
    for radio in radios:
        m = re.search(r'aria-label="([^"]+)"', radio)
        assert m, (sid, 'radio label')
        by_label[m.group(1)] = radio
    assert set(by_label) == {'Suggest', 'Shell', 'Engine'}, (sid, by_label)
    labels = [re.search(r'aria-label="([^"]+)"', r).group(1) for r in radios]
    if labels == ['Suggest', 'Shell', 'Engine']:
        return sec
    if labels != ['Shell', 'Engine', 'Suggest']:
        raise AssertionError((sid, 'unexpected mode order', labels))
    first = radio_re.search(inner)
    last = None
    for last in radio_re.finditer(inner):
        pass
    assert first and last
    new_inner = (inner[:first.start()] + by_label['Suggest'] +
                 by_label['Shell'] + by_label['Engine'] +
                 inner[last.end():])
    new_block = MODE_GROUP_OPEN + new_inner + '</span>'
    assert new_block != block
    assert new_block.count('class="on"') == block.count('class="on"') == 1
    old_selected = [r for r in radios if 'class="on"' in r][0]
    new_selected = [r for r in radio_re.findall(new_inner)
                    if 'class="on"' in r][0]
    assert old_selected == new_selected, (sid, 'selected mode changed')
    out = sec[:start] + new_block + sec[end:]
    assert out.count(MODE_GROUP_OPEN) == sec.count(MODE_GROUP_OPEN) == 1
    return out


def toast_section(page1_text):
    template = read_section(page1_text, ATTENTION_TOAST)
    stage = stage_of(template, ATTENTION_TOAST)
    n = stage.count(ATTENTION_TOAST_OLD)
    assert n == 1, ('toast template count', n)
    stage = stage.replace(ATTENTION_TOAST_OLD, ATTENTION_TOAST_NEW, 1)
    assert stage.count(TOAST_TEXT) == 1
    assert 'Open</span>' not in stage
    assert not re.findall(r'\bid="', stage), 'toast stage carries an id'
    cap = add_pin(TOAST_CAPTION)
    section = (
        '<section id="%s"><h2>Toast: the Orbyn service is slow'
        '<span class="sbb-label">Beta</span></h2><p>%s</p>%s</section>'
        % (TOAST_ID, cap, stage)
    )
    assert section.count(' id="') == 1
    assert section.count('<section') == 1
    return section, cap


def issues_not_reported_section(page1_text):
    source = read_section(page1_text, 'issues-list-built')
    tb, aside = shell_parts(source)
    assert ISSUES_OLD not in aside, 'left bar still carries the Beta pill'
    assert '>Issues</div>' in aside
    body = (
        '<main class="emain "><div class="ecol"><div class="ph bar">'
        '<h3>Issues</h3></div><div style="flex:1;display:flex;'
        'flex-direction:column;align-items:center;justify-content:center;'
        'gap:8px;padding:0 28px 60px;text-align:center"><span '
        'style="color:var(--t3)">' + CIRCLE_DOT + '</span>'
        '<b style="font-weight:500;'
        'font-size:15px;color:var(--t1)">Issues are not available</b>'
        '<span class="t3" style="max-width:460px">This service does not '
        'report issues.</span></div></div></main>'
    )
    stage = (
        '<div class="stage"><div class="app uni has-side">' + tb +
        '<div class="ebody" style="grid-template-columns:224px '
        'minmax(0,1fr)">' + aside + body + '</div></div></div>'
    )
    cap = add_pin(ISSUES_NOT_REPORTED_CAPTION)
    section = (
        '<section id="%s"><h2>Issues: the service does not report issues'
        '<span class="sbb-label">Beta</span></h2><p>%s</p>%s</section>'
        % (ISSUES_NOT_REPORTED_ID, cap, stage)
    )
    assert section.count(' id="') == 1
    assert '<h3>Issues</h3>' in section
    assert section.count(CIRCLE_DOT) == 1
    assert 'This service does not report issues.' in section
    assert '<div class="tbx">' not in section, 'toolbar drawn'
    return section, cap


def device_live_section(page2_text, starting):
    """Build device-live-screen or device-live-starting from the Android
    device stage of device-input-android-touch."""
    source = read_section(page2_text, DEVICE_TEMPLATE_ID)
    stage = stage_of(source, DEVICE_TEMPLATE_ID)
    assert stage.count(DEVICE_BAR_OLD) == 1, 'device bar'
    stage = stage.replace(DEVICE_BAR_OLD, DEVICE_BAR_NEW, 1)
    body_start = stage.index(DEVICE_BODY_START)
    body_end = stage.index(DEVICE_TOOLBAR_START, body_start)
    stage = (stage[:body_start] +
             (DEVICE_STARTING_BODY if starting else DEVICE_LIVE_BODY) +
             stage[body_end:])
    assert stage.count(DEVICE_PILLS_OLD) == 1, 'device pills'
    stage = stage.replace(DEVICE_PILLS_OLD, DEVICE_PILLS_NEW, 1)
    assert 'Live screen ' + MID + ' Planned' not in stage
    assert stage.count('Starting the live screen') == (
        1 if starting else 0)
    assert 'Pixel 8' in stage and 'Running' in stage and 'Portrait' in stage
    for _label in ('Back', 'Home', 'Recents', 'Rotate', 'Screenshot',
                   'Power off'):
        assert 'aria-label="%s"' % _label in stage, _label
    assert stage.count('st planned') == 3, stage.count('st planned')
    assert stage.count('Record ' + MID + ' Planned') == 1
    assert stage.count('Type text ' + MID + ' Planned') == 1
    assert stage.count('Device tools ' + MID + ' Planned') == 1
    assert not re.findall(r'\bid="', stage), 'device stage carries an id'
    cap = add_pin(DEVICE_STARTING_CAPTION if starting else DEVICE_LIVE_CAPTION)
    if starting:
        title = 'Device: starting the live screen'
    else:
        title = 'Device: the live screen'
    section = (
        '<section id="%s"><h2>%s<span class="sbb-label">Beta</span></h2>'
        '<p>%s</p>%s</section>'
        % (DEVICE_LIVE_STARTING_ID if starting else DEVICE_LIVE_SCREEN_ID,
           title, cap, stage)
    )
    assert section.count(' id="') == 1
    assert section.count('<section') == 1
    return section, cap


def narrow_header_section(page1_text):
    source = read_section(page1_text, 'issues-detail-built')
    tb, aside = shell_parts(source)
    assert ISSUES_OLD not in aside, 'left bar still carries the Beta pill'
    title = (
        'Login sends people back to /home instead of the page they were on, '
        'and the picker follows links the same way'
    )
    body = (
        '<main class="emain "><div class="ecol"><div class="ph bar" '
        'style="height:auto;min-height:88px;padding:10px 20px;display:flex;'
        'flex-direction:column;align-items:flex-start;gap:4px">'
        '<h3 style="width:100%;margin:0;overflow:hidden;'
        'text-overflow:ellipsis;white-space:nowrap">' + title +
        '</h3><span class="sub" style="display:block;width:100%;min-width:0;'
        'overflow:visible;white-space:nowrap">#188 ' + MID + ' GitHub ' +
        MID + ' owner/repo</span><span class="sel" style="flex:none;'
        'align-self:flex-start" aria-haspopup="menu" '
        'aria-label="State: Open"><svg class="ic sm" aria-hidden="true">'
        '<use href="#i-rec"/></svg>&nbsp;Open<svg class="ic sm" '
        'aria-hidden="true"><use href="#i-down"/></svg></span></div>'
        '</div></main>'
    )
    stage = (
        '<div class="stage"><div class="app uni has-side" '
        'style="height:360px;width:800px">' + tb +
        '<div class="ebody" style="grid-template-columns:224px '
        'minmax(0,1fr)">' + aside + body + '</div></div></div>'
    )
    cap = add_pin(NARROW_CAPTION)
    section = (
        '<section id="%s"><h2>Issue: the header at 800 px'
        '<span class="sbb-label">Beta</span></h2><p>%s</p>%s</section>'
        % (NARROW_ID, cap, stage)
    )
    assert section.count(' id="') == 1
    assert 'width:800px' in section
    assert '#188 ' + MID + ' GitHub ' + MID + ' owner/repo' in section
    assert 'text-overflow:ellipsis' in section
    assert 'flex-direction:column' in section
    assert 'overflow:visible;white-space:nowrap' in section
    assert body.index('</h3>') < body.index('#188 ')
    assert body.index('#188 ') < body.index('aria-label="State: Open"')
    assert 'aria-label="State: Open"' in section
    return section, cap


def toast_group(html):
    groups = list(re.finditer(r'<p class="group-h">(.*?)</p>', html))
    for i, m in enumerate(groups):
        title = m.group(1)
        low = title.lower()
        if 'connection' not in low and 'toast' not in low:
            continue
        end = groups[i + 1].start() if i + 1 < len(groups) else html.index(
            page2.NOTE_OPEN)
        chunk = html[m.end():end]
        found = re.findall(r'<section id="([^"]+)">', chunk)
        assert found, (title, 'group has no section')
        return title, found[-1]
    return None


# ---------------------------------------------------------------------------
# Read all three artifacts.
page1_before = read_text(READ1)
page1_bytes = page1_before.encode('utf-8')
with open(READ1, 'rb') as f:
    assert f.read() == page1_bytes, 'page 1 did not read back byte for byte'
page1_sha = sha256(page1_bytes)
page1_len = len(page1_bytes)

page2_before = read_text(READ2)
page2_bytes = page2_before.encode('utf-8')
with open(READ2, 'rb') as f:
    assert f.read() == page2_bytes, 'page 2 did not read back byte for byte'
page2_sha = sha256(page2_bytes)
page2_len = len(page2_bytes)

crew_before = read_text(CREW)
crew_bytes = crew_before.encode('utf-8')
with open(CREW, 'rb') as f:
    assert f.read() == crew_bytes, 'crew page did not read back byte for byte'
crew_sha = sha256(crew_bytes)
crew_len = len(crew_bytes)

assert page1_before.startswith('<title>Orbyn Engineer Designs</title>'), 'not page 1'
assert not page1_before.startswith('<!doctype html>'), (
    'page 1 must not carry a skeleton')
assert page2_before.startswith('<!doctype html>'), 'not page 2'
assert crew_before.startswith('<!doctype html>') or crew_before.startswith(
    '<title>'), 'not the crew page'

ids1_before = section_ids(page1_before)
ids2_before = section_ids(page2_before)
ids_crew_before = section_ids(crew_before)
assert len(ids1_before) == EXPECTED_P1_SECTIONS, len(ids1_before)
assert len(set(ids1_before)) == EXPECTED_P1_SECTIONS, (
    'page 1 section ids are not unique')
assert len(ids2_before) in (EXPECTED_P2_SECTIONS,
                            EXPECTED_P2_SECTIONS + 5), len(ids2_before)
assert len(set(ids2_before)) == len(ids2_before), (
    'page 2 section ids are not unique')
assert len(ids_crew_before) == EXPECTED_CREW_SECTIONS, len(ids_crew_before)
assert len(set(ids_crew_before)) == EXPECTED_CREW_SECTIONS, (
    'crew section ids are not unique')
assert page1_before.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_before.count('</section>') == EXPECTED_P1_SECTIONS
assert page2_before.count('<section id=') == len(ids2_before)
assert page2_before.count('</section>') == len(ids2_before)
assert crew_before.count('<section id=') == EXPECTED_CREW_SECTIONS
assert crew_before.count('<section') == crew_before.count('</section>')
assert imbalance(page1_before) == (0, 0), (
    'page 1 is unbalanced before the edit', imbalance(page1_before))
assert imbalance(page2_before) == (0, 0), (
    'page 2 is unbalanced before the edit', imbalance(page2_before))
crew_imbalance_before = imbalance(crew_before)
print('crew page pre-existing imbalance (literal <name>/<engine> text and '
      'existing markup): %r; the edited sections are checked balanced' %
      (crew_imbalance_before,))
assert page1_len < PAGE1_LIMIT, (page1_len, PAGE1_LIMIT)
assert page2_len < PAGE2_LIMIT, (page2_len, PAGE2_LIMIT)
assert page2_before.startswith(page2.SKELETON_HEAD)
assert page2_before.endswith(page2.SKELETON_TAIL)

ids1_attrs_before, dups1_before = measure_ids('page 1', page1_before)
ids2_attrs_before = id_attributes(page2_before)
ids_crew_attrs_before = id_attributes(crew_before)
assert ids2_attrs_before == list(dict.fromkeys(ids2_attrs_before)), (
    'page 2 has a duplicate id before the edit')
assert ids_crew_attrs_before == list(dict.fromkeys(ids_crew_attrs_before)), (
    'crew page has a duplicate id before the edit')
assert dups1_before == {'merge-strip-hint': 11, 'pf-plan': 12}, dups1_before

for _sid in P1_EDIT_IDS:
    assert ids1_before.count(_sid) == 1, _sid
for _sid in P1_EDIT_IDS:
    assert page1_before.count('id="%s"' % _sid) == 1, (_sid, 'id count')
for _sid in CREW_EDIT_IDS:
    assert ids_crew_before.count(_sid) == 1, _sid
    assert crew_before.count('id="%s"' % _sid) == 1, (_sid, 'id count')
for _sid in NEW_P2_IDS:
    assert ids1_before.count(_sid) == 0, (_sid, 'on page 1')
    assert ids2_before.count(_sid) in (0, 1), (_sid, 'duplicated on page 2')

old1 = {sid: read_section(page1_before, sid) for sid in P1_EDIT_IDS}
old_crew = {sid: read_section(crew_before, sid) for sid in CREW_EDIT_IDS}

p1_caps_before = {sid: caption_of(old1[sid], sid)[2] for sid in P1_EDIT_IDS}
crew_caps_before = {sid: caption_of(old_crew[sid], sid)[2]
                    for sid in CREW_EDIT_IDS}
p1_pins_before = {sid: p1_caps_before[sid].count(expected_pin(sid))
                   for sid in P1_EDIT_IDS}
crew_pins_before = {sid: crew_caps_before[sid].count(PIN)
                    for sid in CREW_EDIT_IDS}

p2_new_sections_present = {sid: sid in ids2_before for sid in NEW_P2_IDS}
p2_new_pins = {}
for _sid in NEW_P2_IDS:
    if _sid in ids2_before:
        _cap = caption_of(read_section(page2_before, _sid), _sid)[2]
        p2_new_pins[_sid] = _cap.count(PIN)
    else:
        p2_new_pins[_sid] = 0

p1_done = all(value == 1 for value in p1_pins_before.values())
crew_done = all(value == 1 for value in crew_pins_before.values())
p2_done = all(p2_new_sections_present.values()) and all(
    value == 1 for value in p2_new_pins.values())
p1_any = any(value == 1 for value in p1_pins_before.values())
crew_any = any(value == 1 for value in crew_pins_before.values())
p2_any = any(p2_new_sections_present.values()) or any(
    value == 1 for value in p2_new_pins.values())

issues1_before = page1_before.count(ISSUES_OLD)
issues2_before = page2_before.count(ISSUES_OLD)
print('Issues Beta pill: page 1 %d, page 2 %d, total %d '
      '(pre-edit assertion %d + %d = %d)'
      % (issues1_before, issues2_before, issues1_before + issues2_before,
         P1_ISSUES, P2_ISSUES, TOTAL_ISSUES))
print('Bitbucket old sentence: %d on page 1 (pre-edit expectation 2)'
      % page1_before.count(BITBUCKET_OLD))
_p1_old_before = sum(
    p1_caps_before[sid].count(PIN) for sid in P1_EDIT_IDS
    if sid not in DEVICE_TOOLS_IOS_IDS)
_p1_ios_before = sum(
    p1_caps_before[sid].count(PIN_IOS) for sid in DEVICE_TOOLS_IOS_IDS)
print('Pass 258 pins: page 1 %d/27 (old %d/24, iOS %d/3), '
      'page 2 %d/5, crew %d/7'
      % (sum(p1_pins_before.values()), _p1_old_before, _p1_ios_before,
         sum(p2_new_pins.values()), sum(crew_pins_before.values())))
print('page 1 duplicate id attributes before: %s (pre-existing, preserved)'
      % dups1_before)
print('w1546 in the crew page: %d (the frames use %s; note not drawn)'
      % (crew_before.count('w1546'), SCOPE_PROJECT))

if (p1_any or crew_any or p2_any) and not (
        p1_done and crew_done and p2_done):
    _sid = (next((s for s in P1_EDIT_IDS if p1_pins_before[s] == 0), None)
            or next((s for s in CREW_EDIT_IDS if crew_pins_before[s] == 0),
                    None)
            or next((s for s in NEW_P2_IDS if not p2_new_sections_present[s]),
                    NEW_P2_IDS[0]))
    _cap = (p1_caps_before.get(_sid) or crew_caps_before.get(_sid) or '')
    missing('page 1/2/crew', _sid, _cap,
            'all three pages old or all three already applied',
            'fully old or fully applied', 0)

APPLIED = p1_done and crew_done and p2_done

if APPLIED:
    assert issues1_before == 0, issues1_before
    assert issues2_before == 0, issues2_before
    assert page1_before.count(PIN) == 24, page1_before.count(PIN)
    assert page1_before.count(PIN_IOS) == 3, page1_before.count(PIN_IOS)
    assert page2_before.count(PIN) == 5, page2_before.count(PIN)
    assert crew_before.count(PIN) == 7, crew_before.count(PIN)
    assert page1_before.count(BITBUCKET_OLD) == 0
    assert page1_before.count(BITBUCKET_NEW) == 2
    _applied_english_caption_sids = []
    for _sid in ENGLISH_IDS:
        _cap = caption_of(read_section(page1_before, _sid), _sid)[2]
        if ENGLISH_SWITCH_ADD in _cap:
            _applied_english_caption_sids.append(_sid)
    assert _applied_english_caption_sids == ['english-shell', 'english-detected'], (
        _applied_english_caption_sids)
    assert page1_before.count(ENGLISH_SWITCH_ADD) == len(
        _applied_english_caption_sids)
    assert page1_before.count(TERMINAL_CAPTION_ADD) == 1
    assert page1_before.count(DEVICE_SETUP_ACCESS_ROUND2) == 0
    assert page1_before.count(DEVICE_MENU_ROUND2) == 0
    assert page1_before.count(DEVICE_SETUP_ACCESS_OLD_BLOCK) == 0
    assert page1_before.count(DEVICE_SETUP_ACCESS_NEW_BLOCK) == 1
    assert page1_before.count(DEVICE_SETUP_STATUS_ROW) == 1
    _menu_sec = read_section(page1_before, DEVICE_MENU_ID)
    assert _menu_sec.count(DEVICE_MENU_OLD_AGENT_LINE) == 0
    assert _menu_sec.count(DEVICE_MENU_NEW_AGENT_LINE) == 1
    assert page1_before.count(DEVICE_MENU_OLD_NOT_BUILT) == 0
    assert page1_before.count(DEVICE_MENU_NEW_BUILT) == 1
    assert _menu_sec.count(DEVICE_MENU_ROW_OLD) == 0
    assert _menu_sec.count(DEVICE_MENU_ROW_NEW) == 1
    _float_sec = read_section(page1_before, DEVICE_FLOAT_ID)
    assert _float_sec.count(DEVICE_MENU_OLD_AGENT_LINE) == 0
    assert _float_sec.count(DEVICE_MENU_NEW_AGENT_LINE) == 1
    assert _float_sec.count(DEVICE_MENU_ROW_OLD) == 0
    assert _float_sec.count(DEVICE_MENU_ROW_NEW) == 1
    assert page1_before.count(DEVICE_REVOKED_OLD) == 0
    assert page1_before.count(DEVICE_REVOKED_NEW) == 1
    assert len(ids2_before) == EXPECTED_P2_SECTIONS + 5, len(ids2_before)
    for _sid in NEW_P2_IDS:
        assert ids2_before.count(_sid) == 1, _sid
        assert page2_before.count('href="#%s"' % _sid) == 1, _sid
    assert ids2_before[-1] == TOAST_ID, ids2_before[-1]
    assert ids2_before.index(ISSUES_NOT_REPORTED_ID) == (
        ids2_before.index('t3gap-issue-detail-reopened') + 1)
    assert ids2_before.index(NARROW_ID) == (
        ids2_before.index(ISSUES_NOT_REPORTED_ID) + 1)
    assert ids2_before.index(DEVICE_LIVE_SCREEN_ID) == (
        ids2_before.index('device-tools-push-result') + 1)
    assert ids2_before.index(DEVICE_LIVE_STARTING_ID) == (
        ids2_before.index(DEVICE_LIVE_SCREEN_ID) + 1)
    assert page2_before.count(
        '<p class="group-h">Connection states</p>') == 1
    _nav_before = re.search(r'<nav class="toc".*?</nav>', page2_before,
                            re.S).group(0)
    _nav_order_before = [sid for sid in re.findall(
        r'<a href="#([^"]+)">', _nav_before) if sid in NEW_P2_IDS]
    assert _nav_order_before == list(NEW_P2_IDS), _nav_order_before
    _p1_caps = {sid: caption_of(read_section(page1_before, sid), sid)[2]
                for sid in P1_EDIT_IDS}
    assert _p1_caps['issues-detail-built'].count(ISSUES_CAPTION_ADD) == 1
    assert _p1_caps['issues-list-built'].count(ISSUES_CAPTION_ADD) == 1
    assert _p1_caps['s-source'].count(SOURCE_CAPTION_ADD) == 1
    assert _p1_caps['explorer-default'].count(EXPLORER_NEW) == 1
    assert _p1_caps['explorer-default'].count(EXPLORER_ADD) == 1
    for _sid in ENGLISH_IDS:
        assert _p1_caps[_sid].count(PIN) == 1, _sid
        if _sid in _applied_english_caption_sids:
            assert _p1_caps[_sid].count('Suggest') >= 1, _sid
            assert _p1_caps[_sid].count(ENGLISH_SWITCH_ADD) == 1, _sid
        else:
            assert _p1_caps[_sid].count(ENGLISH_SWITCH_ADD) == 0, _sid
        _block = read_section(page1_before, _sid)
        _labels = re.findall(r'role="radio"[^>]*aria-label="([^"]+)"',
                             _block)
        assert _labels == ['Suggest', 'Shell', 'Engine'], (_sid, _labels)
    for _sid in EXPLORER_DRAG_IDS:
        assert _p1_caps[_sid].count(EXPLORER_DRAG_NEW) == 1, _sid
        assert _p1_caps[_sid].count(EXPLORER_DRAG_OPEN_NEW) == 1, _sid
        _sec = read_section(page1_before, _sid)
        assert _sec.count('<span class="sbb-label">Beta</span>') == 1, _sid
        assert _sec.count('<span class="sbb-label">Planned</span>') == 0, _sid
    assert _p1_caps['explorer-op-drag-large'].count(
        EXPLORER_LARGE_NEW) == 1
    assert _p1_caps['explorer-op-narrow'].count(
        EXPLORER_NARROW_NEW) == 1
    assert _p1_caps['explorer-op-narrow'].count(
        EXPLORER_NARROW_OPEN_NEW) == 1
    assert _p1_caps['explorer-op-narrow'].count(
        EXPLORER_NARROW_WRAP_NEW) == 1
    _narrow_sec = read_section(page1_before, 'explorer-op-narrow')
    assert _narrow_sec.count('<span class="sbb-label">Beta</span>') == 1
    assert _narrow_sec.count('<span class="sbb-label">Planned</span>') == 0
    assert _narrow_sec.count(EXPLORER_NARROW_ALERT_NEW) == 1
    assert _narrow_sec.count(EXPLORER_NARROW_ALERT_OLD) == 0
    for _sid in EXPLORER_LEFTOVER_IDS:
        assert _p1_caps[_sid].count(EXPLORER_TOAST_PREFIX) == 0, _sid
        assert _p1_caps[_sid].count(READ_FROM_SOURCE) == 0, _sid
    for _sid in DEVICE_CAPTION_IDS:
        assert _p1_caps[_sid].count(DEVICE_RUNNING_ADD) == 1, _sid
    assert _p1_caps[TERMINAL_ID].count(TERMINAL_CAPTION_ADD) == 1
    assert _p1_caps[DEVICE_SETUP_ACCESS_ID].count(
        DEVICE_SETUP_ACCESS_NEW_BLOCK) == 1
    assert _p1_caps[DEVICE_SETUP_ACCESS_ID].count(
        DEVICE_SETUP_ACCESS_ROUND2) == 0
    _setup_sec = read_section(page1_before, DEVICE_SETUP_ACCESS_ID)
    assert _setup_sec.count(DEVICE_SETUP_STATUS_ROW) == 1
    assert _setup_sec.count('Off. Agents cannot use devices.') == 1
    assert _p1_caps[DEVICE_MENU_ID].count(DEVICE_MENU_NEW_AGENT_LINE) == 1
    assert _p1_caps[DEVICE_MENU_ID].count(DEVICE_MENU_NEW_BUILT) == 1
    assert _p1_caps[DEVICE_MENU_ID].count(DEVICE_MENU_ROUND2) == 0
    assert _p1_caps[DEVICE_REVOKED_ID].count(DEVICE_REVOKED_NEW) == 1
    for _sid in DEVICE_TOOLS_IOS_IDS:
        _sec = read_section(page1_before, _sid)
        assert _sec.count(DEVICE_TOOLS_CHECKED_PILL) == 1, _sid
        assert _sec.count(DEVICE_TOOLS_NOT_VERIFIED_PILL) == 0, _sid
        assert _sec.count(DEVICE_TOOLS_NOT_SEEN_TEXT) == 0, _sid
        assert _p1_caps[_sid].count(DEVICE_TOOLS_CAPTION_NEW) == 1, _sid
        assert _p1_caps[_sid].count(DEVICE_TOOLS_CAPTION_OLD) == 0, _sid
        assert _p1_caps[_sid].count(PIN_IOS) == 1, _sid
    assert read_section(
        page1_before, 'device-tools-appearance').count('Text size') == 0
    assert read_section(page1_before, 's-source').count(BITBUCKET_NEW) == 1
    assert read_section(page1_before, 's-x-source-more').count(
        BITBUCKET_NEW) == 1
    _crew_secs = {sid: read_section(crew_before, sid)
                  for sid in CREW_EDIT_IDS}
    assert AUTOPILOT_APPLIES_NEW in _crew_secs['autopilot-setting']
    assert AUTOPILOT_PICKER not in _crew_secs['autopilot-setting']
    assert AUTOPILOT_PLANNED not in _crew_secs['autopilot-setting']
    assert AUTOPILOT_DESIGN_NOTE not in _crew_secs['autopilot-setting']
    assert AUTOPILOT_INFRA_ROW not in _crew_secs['autopilot-setting']
    assert 'Infrastructure teardown' not in _crew_secs['autopilot-setting']
    assert AUTOPILOT_CAPTION_ADD in caption_of(
        _crew_secs['autopilot-setting'], 'autopilot-setting')[2]
    assert SETTINGS_CREW_ADD in _crew_secs['settings-crew']
    assert FIRST_EMPTY_NEW in _crew_secs['autopilot-first-run']
    for _sid in ('needsyou-empty', 'needs-one-source-idle'):
        assert 'Autonomy shows ' not in _crew_secs[_sid], _sid
        assert NEEDS_CAPTION_ADD in caption_of(
            _crew_secs[_sid], _sid)[2], _sid
    assert TRUST_CAPTION_ADD in _crew_secs['trust-low-sample']
    assert FLOW_CAPTION_ADD in _crew_secs['flow-empty-crews']
    _expected_p2 = {}
    _expected_p2[TOAST_ID] = toast_section(page1_before)[0]
    _expected_p2[ISSUES_NOT_REPORTED_ID] = issues_not_reported_section(
        page1_before)[0]
    _expected_p2[NARROW_ID] = narrow_header_section(page1_before)[0]
    _expected_p2[DEVICE_LIVE_SCREEN_ID] = device_live_section(
        page2_before, False)[0]
    _expected_p2[DEVICE_LIVE_STARTING_ID] = device_live_section(
        page2_before, True)[0]
    for _sid in NEW_P2_IDS:
        assert read_section(page2_before, _sid) == _expected_p2[_sid], _sid
    print('already applied: page 1, page 2 and the crew page carry the pass-258 '
          'edits; nothing written')
    print('page 1 bytes: %d' % page1_len)
    print('page 2 bytes: %d' % page2_len)
    print('crew bytes: %d' % crew_len)
    print('changed frame ids already present: page 1 %s; page 2 added %s; '
          'crew %s' % (', '.join(P1_EDIT_IDS), ', '.join(NEW_P2_IDS),
                       ', '.join(CREW_EDIT_IDS)))
    print('Issues Beta pill occurrences: page 1 0, page 2 0')
    print('Bitbucket old sentence occurrences: page 1 0; new sentence 2')
    print('Intentionally unmatched: s-x-source-states has no Bitbucket '
          'sentence (the second copy is in s-x-source-more); w1546 is not in '
          'the crew page (the frames use %s; the autonomy note is not drawn '
          'because each needs-you caption has one repository)' % SCOPE_PROJECT)
    print('page 1 sha256: %s' % sha256(page1_before))
    print('page 2 sha256: %s' % sha256(page2_before))
    print('crew sha256: %s' % sha256(crew_before))
    sys.exit(0)

# ---------------------------------------------------------------------------
# Old state: assert the exact counts before anything is written.
if issues1_before != P1_ISSUES:
    _sid, _cap = first_issues_caption(page1_before)
    missing('page 1', _sid or '?', _cap, 'Issues Beta pill count',
            P1_ISSUES, issues1_before)
if issues2_before != P2_ISSUES:
    _sid, _cap = first_issues_caption(page2_before)
    missing('page 2', _sid or '?', _cap, 'Issues Beta pill count',
            P2_ISSUES, issues2_before)
assert issues1_before == P1_ISSUES, issues1_before
assert issues2_before == P2_ISSUES, issues2_before
if page1_before.count(BITBUCKET_OLD) != 2:
    _cap = caption_of(read_section(page1_before, 's-source'), 's-source')[2]
    missing('page 1', 's-source', _cap, 'Bitbucket sentence count', 2,
            page1_before.count(BITBUCKET_OLD))
assert page1_before.count(BITBUCKET_OLD) == 2, page1_before.count(BITBUCKET_OLD)
assert page1_before.count(PIN) == 0, page1_before.count(PIN)
assert page1_before.count(PIN_IOS) == 0, page1_before.count(PIN_IOS)
assert page2_before.count(PIN) == 0, page2_before.count(PIN)
assert crew_before.count(PIN) == 0, crew_before.count(PIN)
assert not p2_any, p2_new_sections_present

# The eight agent frames are checked for the stale "no screen / not settled"
# sentence. Only device-agent-permission-revoked carries it on HEAD; the other
# seven are printed as not found and left unchanged.
DEVICE_AGENT_STALE_FOUND = []
for _sid in DEVICE_AGENT_IDS:
    _cap = caption_of(read_section(page1_before, _sid), _sid)[2]
    if DEVICE_REVOKED_OLD in _cap:
        DEVICE_AGENT_STALE_FOUND.append(_sid)
    else:
        print('device-agent stale sentence not found (left unchanged): %s'
              % _sid)
assert DEVICE_AGENT_STALE_FOUND == [DEVICE_REVOKED_ID], (
    DEVICE_AGENT_STALE_FOUND)

# The two copies are in s-source and s-x-source-more. Prove the requested
# s-x-source-states frame has no copy and print its caption.
source_found = []
for _sid in ids1_before:
    _sec = read_section(page1_before, _sid)
    if BITBUCKET_OLD in _sec:
        source_found.append(_sid)
assert source_found == list(SOURCE_EXPECTED_SIDS), source_found
for _sid in SOURCE_REQUESTED_SIDS:
    _sec = read_section(page1_before, _sid)
    _cap = caption_of(_sec, _sid)[2]
    _n = _sec.count(BITBUCKET_OLD)
    if _sid != 's-source':
        print('%s Bitbucket copies: %d' % (_sid, _n))
        print('%s caption: %s' % (_sid, _cap))
        if _n != 0:
            missing('page 1', _sid, _cap,
                    's-x-source-states must not carry the Bitbucket row',
                    0, _n)
print('s-x-source-states has no Bitbucket row; the second copy is in '
      's-x-source-more, which is edited instead')

# Global removal of the Issues Beta pill. This is the only edit outside the
# target sections; page 1 loses 119 * 27 bytes, page 2 loses 5 * 27.
page1_work = page1_before.replace(ISSUES_OLD, ISSUES_NEW)
assert page1_work.count(ISSUES_OLD) == 0
assert issues1_before - page1_work.count(ISSUES_OLD) == P1_ISSUES
page2_work = page2_before.replace(ISSUES_OLD, ISSUES_NEW)
assert page2_work.count(ISSUES_OLD) == 0
assert issues2_before - page2_work.count(ISSUES_OLD) == P2_ISSUES
assert blen(page1_work) == page1_len + P1_ISSUES * ISSUES_DELTA
assert blen(page2_work) == page2_len + P2_ISSUES * ISSUES_DELTA
assert section_ids(page1_work) == ids1_before
assert section_ids(page2_work) == ids2_before

# ---------------------------------------------------------------------------
# Page 1 preflight and edits.
old1_work = {sid: read_section(page1_work, sid) for sid in P1_EDIT_IDS}
new1 = {}
ENGLISH_CAPTION_SIDS = []


def preflight_p1(sid):
    sec = old1_work[sid]
    _, _, cap = caption_of(sec, sid)
    _pin = expected_pin(sid)
    if cap.count(_pin) or sec.count(_pin):
        missing('page 1', sid, cap, 'pass-258 pin before the edit', 0,
                sec.count(_pin))
    if cap.endswith(' '):
        missing('page 1', sid, cap, 'caption trailing space', 'no trailing space',
                1)
    if sid in ('issues-detail-built', 'issues-list-built'):
        if cap.count(ISSUES_CAPTION_ADD) != 0:
            missing('page 1', sid, cap, 'Issues caption sentence before the edit',
                    0, cap.count(ISSUES_CAPTION_ADD))
        if cap.count(ISSUES_OLD) != 0:
            missing('page 1', sid, cap, 'Issues Beta pill in the caption', 0,
                    cap.count(ISSUES_OLD))
    elif sid == 's-source':
        if cap.count(SOURCE_CAPTION_ADD) != 0:
            missing('page 1', sid, cap, 'source caption sentence before the edit',
                    0, cap.count(SOURCE_CAPTION_ADD))
        if cap.count(BITBUCKET_OLD) != 0:
            missing('page 1', sid, cap, 'old Bitbucket claim in the caption', 0,
                    cap.count(BITBUCKET_OLD))
        if sec.count(BITBUCKET_OLD) != 1:
            missing('page 1', sid, cap, 'Bitbucket sentence', BITBUCKET_OLD,
                    sec.count(BITBUCKET_OLD))
        if sec.count(BITBUCKET_NEW) != 0:
            missing('page 1', sid, cap, 'new Bitbucket sentence before the edit',
                    0, sec.count(BITBUCKET_NEW))
    elif sid == 's-x-source-more':
        if cap.count(SOURCE_CAPTION_ADD) != 0:
            missing('page 1', sid, cap, 'source caption sentence before the edit',
                    0, cap.count(SOURCE_CAPTION_ADD))
        if cap.count(BITBUCKET_OLD) != 0:
            missing('page 1', sid, cap, 'old Bitbucket claim in the caption', 0,
                    cap.count(BITBUCKET_OLD))
        if sec.count(BITBUCKET_OLD) != 1:
            missing('page 1', sid, cap, 'Bitbucket sentence', BITBUCKET_OLD,
                    sec.count(BITBUCKET_OLD))
        if sec.count(BITBUCKET_NEW) != 0:
            missing('page 1', sid, cap, 'new Bitbucket sentence before the edit',
                    0, sec.count(BITBUCKET_NEW))
    elif sid == 'explorer-default':
        if cap.count(EXPLORER_OLD) != 1:
            missing('page 1', sid, cap, 'explorer sentence', EXPLORER_OLD,
                    cap.count(EXPLORER_OLD))
        if cap.count(EXPLORER_NEW) != 0:
            missing('page 1', sid, cap, 'new explorer sentence before the edit',
                    0, cap.count(EXPLORER_NEW))
        if cap.count(EXPLORER_ADD) != 0:
            missing('page 1', sid, cap, 'slow-tree toast sentence before the edit',
                    0, cap.count(EXPLORER_ADD))
    elif sid in EXPLORER_DRAG_IDS:
        if sec.count('<span class="sbb-label">Planned</span>') != 1:
            missing('page 1', sid, cap, 'Planned h2 label',
                    '<span class="sbb-label">Planned</span>',
                    sec.count('<span class="sbb-label">Planned</span>'))
        if cap.count(EXPLORER_DRAG_OPEN_OLD) != 1:
            missing('page 1', sid, cap, 'Planned caption opening',
                    EXPLORER_DRAG_OPEN_OLD, cap.count(EXPLORER_DRAG_OPEN_OLD))
        if cap.count(EXPLORER_DRAG_STALE) != 1:
            missing('page 1', sid, cap, 'stale Web move sentence',
                    EXPLORER_DRAG_STALE, cap.count(EXPLORER_DRAG_STALE))
        if cap.count(EXPLORER_DRAG_NEW) != 0:
            missing('page 1', sid, cap, 'new built sentence before the edit', 0,
                    cap.count(EXPLORER_DRAG_NEW))
    elif sid == 'explorer-op-drag-large':
        if cap.count(EXPLORER_DRAG_STALE) != 1:
            missing('page 1', sid, cap, 'stale Web move sentence',
                    EXPLORER_DRAG_STALE, cap.count(EXPLORER_DRAG_STALE))
        if cap.count(EXPLORER_LARGE_NEW) != 0:
            missing('page 1', sid, cap, 'new large sentence before the edit', 0,
                    cap.count(EXPLORER_LARGE_NEW))
    elif sid == 'explorer-op-narrow':
        if sec.count('<span class="sbb-label">Planned</span>') != 1:
            missing('page 1', sid, cap, 'Planned h2 label',
                    '<span class="sbb-label">Planned</span>',
                    sec.count('<span class="sbb-label">Planned</span>'))
        if cap.count('Planned: ') != 1:
            missing('page 1', sid, cap, 'Planned caption opening',
                    'Planned: ', cap.count('Planned: '))
        if cap.count(EXPLORER_NARROW_WRAP_OLD) != 1:
            missing('page 1', sid, cap, 'two-line refusal sentence',
                    EXPLORER_NARROW_WRAP_OLD,
                    cap.count(EXPLORER_NARROW_WRAP_OLD))
        if cap.count(EXPLORER_NARROW_WRAP_NEW) != 0:
            missing('page 1', sid, cap, 'new refusal sentence before the edit',
                    0, cap.count(EXPLORER_NARROW_WRAP_NEW))
        if cap.count(EXPLORER_NARROW_STALE) != 1:
            missing('page 1', sid, cap, 'stale narrow Web sentence',
                    EXPLORER_NARROW_STALE, cap.count(EXPLORER_NARROW_STALE))
        if cap.count(EXPLORER_NARROW_NEW) != 0:
            missing('page 1', sid, cap, 'new narrow sentence before the edit', 0,
                    cap.count(EXPLORER_NARROW_NEW))
        if sec.count(EXPLORER_NARROW_ALERT_OLD) != 1:
            missing('page 1', sid, cap, 'old narrow refusal alert',
                    EXPLORER_NARROW_ALERT_OLD,
                    sec.count(EXPLORER_NARROW_ALERT_OLD))
        if sec.count(EXPLORER_NARROW_ALERT_NEW) != 0:
            missing('page 1', sid, cap, 'new narrow refusal alert before the edit',
                    0, sec.count(EXPLORER_NARROW_ALERT_NEW))
    elif sid in DEVICE_CAPTION_IDS:
        if cap.count(DEVICE_RUNNING_ADD) != 0:
            missing('page 1', sid, cap, 'device live-screen sentence before the edit',
                    0, cap.count(DEVICE_RUNNING_ADD))
    elif sid in ENGLISH_IDS:
        if 'Suggest' in cap:
            ENGLISH_CAPTION_SIDS.append(sid)
        if cap.count(ENGLISH_SWITCH_ADD) != 0:
            missing('page 1', sid, cap, 'english switch sentence before the edit',
                    0, cap.count(ENGLISH_SWITCH_ADD))
        if reorder_mode_switch(sec, sid) == sec:
            missing('page 1', sid, cap, 'mode switch order before the edit',
                    'Shell | Engine | Suggest', 'already Suggest | Shell | Engine')
    elif sid == TERMINAL_ID:
        if cap.count(TERMINAL_CAPTION_ADD) != 0:
            missing('page 1', sid, cap, 'terminal caption sentence before the edit',
                    0, cap.count(TERMINAL_CAPTION_ADD))
    elif sid == DEVICE_SETUP_ACCESS_ID:
        if sec.count('<span class="sbb-label">Planned</span>') != 1:
            missing('page 1', sid, cap, 'Planned h2 label',
                    '<span class="sbb-label">Planned</span>',
                    sec.count('<span class="sbb-label">Planned</span>'))
        if cap.count(DEVICE_SETUP_ACCESS_OLD_BLOCK) != 1:
            missing('page 1', sid, cap, 'stale setup-access block',
                    DEVICE_SETUP_ACCESS_OLD_BLOCK,
                    cap.count(DEVICE_SETUP_ACCESS_OLD_BLOCK))
        if cap.count(DEVICE_SETUP_ACCESS_NEW_BLOCK) != 0:
            missing('page 1', sid, cap, 'new setup-access block before the edit',
                    0, cap.count(DEVICE_SETUP_ACCESS_NEW_BLOCK))
        if cap.count(DEVICE_SETUP_ACCESS_ROUND2) != 0:
            missing('page 1', sid, cap, 'round-2 setup-access sentence before the edit',
                    0, cap.count(DEVICE_SETUP_ACCESS_ROUND2))
        if sec.count(DEVICE_SETUP_SWITCH_ROW_END) != 1:
            missing('page 1', sid, cap, 'switch row end',
                    DEVICE_SETUP_SWITCH_ROW_END,
                    sec.count(DEVICE_SETUP_SWITCH_ROW_END))
        if sec.count(DEVICE_SETUP_STATUS_ROW) != 0:
            missing('page 1', sid, cap, 'status row before the edit', 0,
                    sec.count(DEVICE_SETUP_STATUS_ROW))
        if 'Finish' not in sec:
            missing('page 1', sid, cap, 'Finish control', 'Finish', 0)
    elif sid == DEVICE_MENU_ID:
        if sec.count('<span class="sbb-label">Planned</span>') != 1:
            missing('page 1', sid, cap, 'Planned h2 label',
                    '<span class="sbb-label">Planned</span>',
                    sec.count('<span class="sbb-label">Planned</span>'))
        if cap.count(DEVICE_MENU_OLD_AGENT_LINE) != 1:
            missing('page 1', sid, cap, 'old Agent access menu line',
                    DEVICE_MENU_OLD_AGENT_LINE,
                    cap.count(DEVICE_MENU_OLD_AGENT_LINE))
        if cap.count(DEVICE_MENU_NEW_AGENT_LINE) != 0:
            missing('page 1', sid, cap, 'new Agent access menu line before the edit',
                    0, cap.count(DEVICE_MENU_NEW_AGENT_LINE))
        if cap.count(DEVICE_MENU_OLD_NOT_BUILT) != 1:
            missing('page 1', sid, cap, 'old Not built sentence',
                    DEVICE_MENU_OLD_NOT_BUILT,
                    cap.count(DEVICE_MENU_OLD_NOT_BUILT))
        if cap.count(DEVICE_MENU_NEW_BUILT) != 0:
            missing('page 1', sid, cap, 'new built sentence before the edit', 0,
                    cap.count(DEVICE_MENU_NEW_BUILT))
        if sec.count(DEVICE_MENU_ROW_OLD) != 1:
            missing('page 1', sid, cap, 'old Agent access menu row',
                    DEVICE_MENU_ROW_OLD, sec.count(DEVICE_MENU_ROW_OLD))
        if sec.count(DEVICE_MENU_ROW_NEW) != 0:
            missing('page 1', sid, cap, 'new Agent access menu row before the edit',
                    0, sec.count(DEVICE_MENU_ROW_NEW))
        if cap.count(DEVICE_MENU_ROUND2) != 0:
            missing('page 1', sid, cap, 'round-2 menu sentence before the edit', 0,
                    cap.count(DEVICE_MENU_ROUND2))
    elif sid == DEVICE_FLOAT_ID:
        if sec.count('<span class="sbb-label">Beta</span>') != 1:
            missing('page 1', sid, cap, 'Beta h2 label',
                    '<span class="sbb-label">Beta</span>',
                    sec.count('<span class="sbb-label">Beta</span>'))
        if cap.count(DEVICE_MENU_OLD_AGENT_LINE) != 1:
            missing('page 1', sid, cap, 'old Agent access line',
                    DEVICE_MENU_OLD_AGENT_LINE,
                    cap.count(DEVICE_MENU_OLD_AGENT_LINE))
        if cap.count(DEVICE_MENU_NEW_AGENT_LINE) != 0:
            missing('page 1', sid, cap, 'new Agent access line before the edit',
                    0, cap.count(DEVICE_MENU_NEW_AGENT_LINE))
        if sec.count(DEVICE_MENU_ROW_OLD) != 1:
            missing('page 1', sid, cap, 'old Agent access menu row',
                    DEVICE_MENU_ROW_OLD, sec.count(DEVICE_MENU_ROW_OLD))
        if sec.count(DEVICE_MENU_ROW_NEW) != 0:
            missing('page 1', sid, cap, 'new Agent access menu row before the edit',
                    0, sec.count(DEVICE_MENU_ROW_NEW))
    elif sid == DEVICE_REVOKED_ID:
        n = cap.count(DEVICE_REVOKED_OLD + '.')
        if n != 1:
            missing('page 1', sid, cap, 'device revoked old sentence',
                    DEVICE_REVOKED_OLD + '.', n)
        if cap.count(DEVICE_REVOKED_NEW) != 0:
            missing('page 1', sid, cap, 'device revoked new sentence before the edit',
                    0, cap.count(DEVICE_REVOKED_NEW))
    elif sid in DEVICE_TOOLS_IOS_IDS:
        if sec.count(DEVICE_TOOLS_NOT_VERIFIED_PILL) != 1:
            missing('page 1', sid, cap, 'Not verified pane pill',
                    DEVICE_TOOLS_NOT_VERIFIED_PILL,
                    sec.count(DEVICE_TOOLS_NOT_VERIFIED_PILL))
        if sec.count(DEVICE_TOOLS_CHECKED_PILL) != 0:
            missing('page 1', sid, cap, 'Checked pane pill before the edit', 0,
                    sec.count(DEVICE_TOOLS_CHECKED_PILL))
        n = sec.count(DEVICE_TOOLS_NOT_SEEN_TEXT)
        if n not in (0, 1):
            missing('page 1', sid, cap, 'adjacent Not seen text count',
                    '0 or 1', n)
        if cap.count(DEVICE_TOOLS_CAPTION_OLD) != 1:
            missing('page 1', sid, cap, 'Every pane carries Not verified sentence',
                    DEVICE_TOOLS_CAPTION_OLD,
                    cap.count(DEVICE_TOOLS_CAPTION_OLD))
        if cap.count(DEVICE_TOOLS_CAPTION_NEW) != 0:
            missing('page 1', sid, cap, 'new simulator sentence before the edit', 0,
                    cap.count(DEVICE_TOOLS_CAPTION_NEW))
        _stage = stage_of(sec, sid)
        if sid == 'device-tools-appearance':
            print('device-tools-appearance stage: Appearance=%d, Increase '
                  'contrast=%d, Text size=%d'
                  % (_stage.count('Appearance'),
                     _stage.count('Increase contrast'),
                     _stage.count('Text size')))
            if 'Text size' in _stage:
                missing('page 1', sid, cap, 'appearance stage text size row',
                        'no Text size row', _stage.count('Text size'))
        elif sid == 'device-tools-text':
            _step_list = re.search(
                r'The row names the step: (.*?)\. The service', cap)
            if _step_list:
                print('device-tools-text caption step list: %s'
                      % _step_list.group(1))
            _labels = re.findall(
                r'>([^<>]*step \d+ of 12[^<>]*)<', _stage)
            print('device-tools-text stage step labels: %r' % _labels)
            print('device-tools-text draws step 12 in stage: %s'
                  % ('step 12' in _stage))
            if 'on iOS step 12 repeats step 11' in cap:
                print('device-tools-text mapping: step 12 repeats step 11 '
                      '(matches step 12 = 11)')
            else:
                print('device-tools-text mapping differs from step 12 = 11; '
                      'numbers left unchanged')
                print('device-tools-text caption: %s' % cap)
    return cap


for _sid in P1_EDIT_IDS:
    _cap = preflight_p1(_sid)
    _sec = old1_work[_sid]
    if _sid in ('issues-detail-built', 'issues-list-built'):
        _new_cap = add_pin(add_sentence(_cap, ISSUES_CAPTION_ADD))
        _new_sec = set_caption(_sec, _sid, _cap, _new_cap)
    elif _sid == 's-source':
        _new_cap = add_pin(add_sentence(_cap, SOURCE_CAPTION_ADD))
        _new_sec = sub1(_sec, BITBUCKET_OLD, BITBUCKET_NEW,
                        's-source Bitbucket sentence')
        _new_sec = set_caption(_new_sec, _sid, _cap, _new_cap)
    elif _sid == 's-x-source-more':
        _new_cap = add_pin(_cap)
        _new_sec = sub1(_sec, BITBUCKET_OLD, BITBUCKET_NEW,
                        's-x-source-more Bitbucket sentence')
        _new_sec = set_caption(_new_sec, _sid, _cap, _new_cap)
    elif _sid == 'explorer-default':
        _new_cap = sub1(_cap, EXPLORER_OLD, EXPLORER_NEW,
                        'explorer caption phrase')
        _new_cap = add_pin(add_sentence(_new_cap, EXPLORER_ADD))
        _new_sec = set_caption(_sec, _sid, _cap, _new_cap)
    elif _sid in EXPLORER_DRAG_IDS:
        _new_sec = sub1(_sec,
                        '<span class="sbb-label">Planned</span>',
                        '<span class="sbb-label">Beta</span>',
                        'explorer drag h2 label')
        _new_cap = sub1(_cap, EXPLORER_DRAG_OPEN_OLD,
                        EXPLORER_DRAG_OPEN_NEW, 'explorer drag opening')
        _new_cap = sub1(_new_cap, EXPLORER_DRAG_STALE, EXPLORER_DRAG_NEW,
                        'explorer drag stale sentence')
        _new_cap = strip_explorer_leftovers(_new_cap, _sid)
        _new_cap = add_pin(_new_cap)
        _new_sec = set_caption(_new_sec, _sid, _cap, _new_cap)
    elif _sid == 'explorer-op-drag-large':
        _new_cap = sub1(_cap, EXPLORER_DRAG_STALE, EXPLORER_LARGE_NEW,
                        'explorer large stale sentence')
        _new_cap = strip_explorer_leftovers(_new_cap, _sid)
        _new_cap = add_pin(_new_cap)
        _new_sec = set_caption(_sec, _sid, _cap, _new_cap)
    elif _sid == 'explorer-op-narrow':
        _new_sec = sub1(_sec,
                        '<span class="sbb-label">Planned</span>',
                        '<span class="sbb-label">Beta</span>',
                        'explorer narrow h2 label')
        print('explorer-op-narrow stage refusal before: %s'
              % EXPLORER_NARROW_REFUSAL_OLD)
        _new_sec = sub1(_new_sec, EXPLORER_NARROW_ALERT_OLD,
                        EXPLORER_NARROW_ALERT_NEW,
                        'explorer narrow refusal alert')
        print('explorer-op-narrow stage refusal after: %s (three lines)'
              % EXPLORER_NARROW_REFUSAL_NEW)
        _new_cap = sub1(_cap, 'Planned: ', EXPLORER_NARROW_OPEN_NEW,
                        'explorer narrow caption opening')
        _new_cap = sub1(_new_cap, EXPLORER_NARROW_WRAP_OLD,
                        EXPLORER_NARROW_WRAP_NEW,
                        'explorer narrow wrap sentence')
        _new_cap = sub1(_new_cap, EXPLORER_NARROW_STALE, EXPLORER_NARROW_NEW,
                        'explorer narrow stale sentence')
        _new_cap = strip_explorer_leftovers(_new_cap, _sid)
        _new_cap = add_pin(_new_cap)
        _new_sec = set_caption(_new_sec, _sid, _cap, _new_cap)
    elif _sid in DEVICE_CAPTION_IDS:
        _new_cap = add_pin(add_sentence(_cap, DEVICE_RUNNING_ADD))
        _new_sec = set_caption(_sec, _sid, _cap, _new_cap)
    elif _sid in ENGLISH_IDS:
        _new_sec = reorder_mode_switch(_sec, _sid)
        if 'Suggest' in _cap:
            _new_cap = add_pin(add_sentence(_cap, ENGLISH_SWITCH_ADD))
        else:
            _new_cap = add_pin(_cap)
        _new_sec = set_caption(_new_sec, _sid, _cap, _new_cap)
    elif _sid == TERMINAL_ID:
        _new_cap = add_pin(add_sentence(_cap, TERMINAL_CAPTION_ADD))
        _new_sec = set_caption(_sec, _sid, _cap, _new_cap)
    elif _sid == DEVICE_SETUP_ACCESS_ID:
        _new_sec = sub1(_sec,
                        '<span class="sbb-label">Planned</span>',
                        '<span class="sbb-label">Beta</span>',
                        'device setup access h2 label')
        _new_sec = sub1(_new_sec, DEVICE_SETUP_SWITCH_ROW_END,
                        DEVICE_SETUP_SWITCH_ROW_END +
                        DEVICE_SETUP_STATUS_ROW,
                        'device setup access status row')
        _new_cap = sub1(_cap, DEVICE_SETUP_ACCESS_OLD_BLOCK,
                        DEVICE_SETUP_ACCESS_NEW_BLOCK,
                        'device setup access stale block')
        _new_cap = add_pin(_new_cap)
        _new_sec = set_caption(_new_sec, _sid, _cap, _new_cap)
    elif _sid == DEVICE_MENU_ID:
        _new_sec = sub1(_sec, DEVICE_MENU_ROW_OLD, DEVICE_MENU_ROW_NEW,
                        'device menu Agent access row')
        _new_cap = sub1(_cap, DEVICE_MENU_OLD_AGENT_LINE,
                        DEVICE_MENU_NEW_AGENT_LINE,
                        'device menu Agent access line')
        _new_cap = sub1(_new_cap, DEVICE_MENU_OLD_NOT_BUILT,
                        DEVICE_MENU_NEW_BUILT,
                        'device menu not-built sentence')
        _new_cap = add_pin(_new_cap)
        _new_sec = set_caption(_new_sec, _sid, _cap, _new_cap)
    elif _sid == DEVICE_FLOAT_ID:
        _new_sec = sub1(_sec, DEVICE_MENU_ROW_OLD, DEVICE_MENU_ROW_NEW,
                        'device-float Agent access row')
        _new_cap = sub1(_cap, DEVICE_MENU_OLD_AGENT_LINE,
                        DEVICE_MENU_NEW_AGENT_LINE,
                        'device-float Agent access line')
        _new_cap = add_pin(_new_cap)
        _new_sec = set_caption(_new_sec, _sid, _cap, _new_cap)
    elif _sid == DEVICE_REVOKED_ID:
        _new_cap = sub1(_cap, DEVICE_REVOKED_OLD + '.', DEVICE_REVOKED_NEW,
                        'device revoked caption sentence')
        _new_cap = add_pin(_new_cap)
        _new_sec = set_caption(_sec, _sid, _cap, _new_cap)
    elif _sid in DEVICE_TOOLS_IOS_IDS:
        _new_sec = sub1(_sec, DEVICE_TOOLS_NOT_VERIFIED_PILL,
                        DEVICE_TOOLS_CHECKED_PILL,
                        'pane Not verified pill')
        if DEVICE_TOOLS_NOT_SEEN_TEXT in _new_sec:
            _new_sec = sub1(_new_sec, DEVICE_TOOLS_NOT_SEEN_TEXT, '',
                            'adjacent Not seen text')
            print('%s: removed adjacent Not seen on a real device yet text'
                  % _sid)
        else:
            print('%s: adjacent Not seen text was not drawn' % _sid)
        _new_cap = sub1(_cap, DEVICE_TOOLS_CAPTION_OLD,
                        DEVICE_TOOLS_CAPTION_NEW,
                        'Every pane carries Not verified sentence')
        _new_cap = add_pin(_new_cap, PIN_IOS, PIN_IOS_SENTENCE)
        _new_sec = set_caption(_new_sec, _sid, _cap, _new_cap)
    else:
        raise AssertionError(_sid)
    assert imbalance(_new_sec) == (0, 0), (
        _sid, 'edited section is unbalanced', imbalance(_new_sec))
    _pin = expected_pin(_sid)
    _pin_sentence = PIN_IOS_SENTENCE if _pin == PIN_IOS else PIN_SENTENCE
    assert _new_sec.count(_pin) == 1, (_sid, 'pin count')
    assert _new_cap.endswith(_pin_sentence), _sid
    new1[_sid] = _new_sec
    print('page 1 %s: %d -> %d bytes (pin appended%s)'
          % (_sid, blen(old1[_sid]), blen(_new_sec),
             '; left bar pill removed too'
             if old1[_sid].count(ISSUES_OLD) else ''))

assert ENGLISH_CAPTION_SIDS == ['english-shell', 'english-detected'], (
    ENGLISH_CAPTION_SIDS)
assert len(ENGLISH_CAPTION_SIDS) == 2
page1_after = page1_work
for _sid in P1_EDIT_IDS:
    page1_after = sub1(page1_after, old1_work[_sid], new1[_sid],
                       'page 1 ' + _sid)
assert page1_after != page1_work
assert section_ids(page1_after) == ids1_before, (
    'page 1 section ids or order changed')
assert page1_after.count('<section id=') == EXPECTED_P1_SECTIONS
assert page1_after.count('</section>') == EXPECTED_P1_SECTIONS
assert page1_after.count(ISSUES_OLD) == 0
assert page1_after.count(PIN) == 24, page1_after.count(PIN)
assert page1_after.count(PIN_SENTENCE) == 24
assert page1_after.count(PIN_IOS) == 3, page1_after.count(PIN_IOS)
assert page1_after.count(PIN_IOS_SENTENCE) == 3
assert page1_after.count(BITBUCKET_OLD) == 0
assert page1_after.count(BITBUCKET_NEW) == 2
assert page1_after.count(EXPLORER_OLD) == 0
assert page1_after.count(EXPLORER_NEW) == 1
assert page1_after.count(SOURCE_CAPTION_ADD) == 1
assert page1_after.count(ISSUES_CAPTION_ADD) == 2
assert page1_after.count(EXPLORER_ADD) == 1
assert page1_after.count(EXPLORER_DRAG_OPEN_NEW) == 2
assert page1_after.count(EXPLORER_DRAG_NEW) == 2
assert page1_after.count(EXPLORER_LARGE_NEW) == 1
assert page1_after.count(EXPLORER_NARROW_NEW) == 1
assert page1_after.count(EXPLORER_NARROW_OPEN_NEW) == 1
assert page1_after.count(EXPLORER_NARROW_WRAP_NEW) == 1
assert page1_after.count(DEVICE_RUNNING_ADD) == 2
assert page1_after.count(ENGLISH_SWITCH_ADD) == len(ENGLISH_CAPTION_SIDS)
assert page1_after.count(TERMINAL_CAPTION_ADD) == 1
assert page1_after.count(DEVICE_SETUP_ACCESS_ROUND2) == 0
assert page1_after.count(DEVICE_MENU_ROUND2) == 0
assert page1_after.count(DEVICE_SETUP_ACCESS_OLD_BLOCK) == 0
assert page1_after.count(DEVICE_SETUP_ACCESS_NEW_BLOCK) == 1
assert page1_after.count(DEVICE_SETUP_STATUS_ROW) == 1
assert read_section(page1_after, DEVICE_SETUP_ACCESS_ID).count(
    'Off. Agents cannot use devices.') == 1
_menu_after = read_section(page1_after, DEVICE_MENU_ID)
assert _menu_after.count(DEVICE_MENU_OLD_AGENT_LINE) == 0
assert _menu_after.count(DEVICE_MENU_NEW_AGENT_LINE) == 1
assert page1_after.count(DEVICE_MENU_OLD_NOT_BUILT) == 0
assert page1_after.count(DEVICE_MENU_NEW_BUILT) == 1
assert _menu_after.count(DEVICE_MENU_ROW_OLD) == 0
assert _menu_after.count(DEVICE_MENU_ROW_NEW) == 1
_float_after = read_section(page1_after, DEVICE_FLOAT_ID)
assert _float_after.count(DEVICE_MENU_OLD_AGENT_LINE) == 0
assert _float_after.count(DEVICE_MENU_NEW_AGENT_LINE) == 1
assert _float_after.count(DEVICE_MENU_ROW_OLD) == 0
assert _float_after.count(DEVICE_MENU_ROW_NEW) == 1
assert page1_after.count(DEVICE_REVOKED_OLD) == 0
assert page1_after.count(DEVICE_REVOKED_NEW) == 1
for _sid in DEVICE_TOOLS_IOS_IDS:
    _sec = read_section(page1_after, _sid)
    _cap = caption_of(_sec, _sid)[2]
    assert _sec.count(DEVICE_TOOLS_CHECKED_PILL) == 1, _sid
    assert _sec.count(DEVICE_TOOLS_NOT_VERIFIED_PILL) == 0, _sid
    assert _sec.count(DEVICE_TOOLS_NOT_SEEN_TEXT) == 0, _sid
    assert _cap.count(DEVICE_TOOLS_CAPTION_NEW) == 1, _sid
    assert _cap.count(DEVICE_TOOLS_CAPTION_OLD) == 0, _sid
    assert _cap.count(PIN_IOS) == 1, _sid
for _sid in EXPLORER_DRAG_IDS:
    _sec = read_section(page1_after, _sid)
    assert _sec.count('<span class="sbb-label">Beta</span>') == 1, _sid
    assert _sec.count('<span class="sbb-label">Planned</span>') == 0, _sid
for _sid in ('explorer-op-drag-large',):
    _sec = read_section(page1_after, _sid)
    assert _sec.count('<span class="sbb-label">Planned</span>') == 1, _sid
    assert _sec.count('<span class="sbb-label">Beta</span>') == 0, _sid
_narrow_after = read_section(page1_after, 'explorer-op-narrow')
assert _narrow_after.count('<span class="sbb-label">Beta</span>') == 1
assert _narrow_after.count('<span class="sbb-label">Planned</span>') == 0
assert _narrow_after.count(EXPLORER_NARROW_ALERT_NEW) == 1
assert _narrow_after.count(EXPLORER_NARROW_ALERT_OLD) == 0
for _sid in EXPLORER_LEFTOVER_IDS:
    _cap = caption_of(read_section(page1_after, _sid), _sid)[2]
    assert _cap.count(EXPLORER_TOAST_PREFIX) == 0, _sid
    assert _cap.count(READ_FROM_SOURCE) == 0, _sid
for _sid in ENGLISH_IDS:
    _sec = read_section(page1_after, _sid)
    _block = _sec[_sec.index(MODE_GROUP_OPEN):
                  _sec.index('</span></span>', _sec.index(MODE_GROUP_OPEN)) +
                  len('</span></span>')]
    _labels = re.findall(r'role="radio"[^>]*aria-label="([^"]+)"', _block)
    assert _labels == ['Suggest', 'Shell', 'Engine'], (_sid, _labels)
    assert _block.count('class="on"') == 1, _sid
assert id_attributes(page1_after) == ids1_attrs_before, (
    'page 1 id attributes changed or duplicated')
assert duplicate_ids(page1_after) == dups1_before, (
    'page 1 duplicate id attributes changed')
assert imbalance(page1_after) == (0, 0), (
    'page 1 is unbalanced after the edit', imbalance(page1_after))
for _sid in UNTOUCHED_DEVICE_IDS_P1:
    assert read_section(page1_after, _sid) == read_section(
        page1_before, _sid), (_sid, 'untouched device frame changed')

_p1_new_pieces = [('page 1 ' + sid, new1[sid]) for sid in P1_EDIT_IDS]
_p1_old_pieces = [('page 1 ' + sid, old1_work[sid]) for sid in P1_EDIT_IDS]
assert outside_chunks(page1_after, _p1_new_pieces) == outside_chunks(
    page1_work, _p1_old_pieces), (
    'page 1 bytes outside the target sections changed')
_reverted1 = page1_after
for _sid in reversed(P1_EDIT_IDS):
    _reverted1 = sub1(_reverted1, new1[_sid], old1_work[_sid],
                      'reverse page 1 ' + _sid)
assert _reverted1 == page1_work, 'page 1 changed outside the target sections'
assert page1_work == page1_before.replace(ISSUES_OLD, ISSUES_NEW)
assert page1_before.count('\n') == page1_after.count('\n'), (
    'page 1 newline count changed')
assert page1_before.count('\r') == page1_after.count('\r'), (
    'page 1 carriage-return count changed')
assert page1_before.endswith('\n') == page1_after.endswith('\n'), (
    'page 1 trailing newline changed')

page1_after_bytes = page1_after.encode('utf-8')
page1_after_len = len(page1_after_bytes)
page1_delta = page1_after_len - page1_len
assert page1_delta == P1_ISSUES * ISSUES_DELTA + sum(
    blen(new1[sid]) - blen(old1_work[sid]) for sid in P1_EDIT_IDS), (
    page1_delta)
assert page1_after_len < PAGE1_LIMIT, (page1_after_len, PAGE1_LIMIT)
page1_after_sha = sha256(page1_after_bytes)

# ---------------------------------------------------------------------------
# Crew preflight and edits.
new_crew = {}
NEEDS_SEVERAL = {}


def preflight_crew(sid):
    sec = old_crew[sid]
    _, _, cap = caption_of(sec, sid)
    if cap.count(PIN) or sec.count(PIN):
        missing('crew', sid, cap, 'pass-258 pin before the edit', 0,
                sec.count(PIN))
    if cap.endswith(' '):
        missing('crew', sid, cap, 'caption trailing space',
                'no trailing space', 1)
    if sid == 'autopilot-setting':
        for _old, _label in (
                (AUTOPILOT_APPLIES_OLD, 'applies-to sentence'),
                (AUTOPILOT_PICKER, 'repo picker'),
                (AUTOPILOT_PLANNED, 'secrets Planned pill'),
                (AUTOPILOT_DESIGN_NOTE, 'Design-time line')):
            _n = sec.count(_old)
            if _n != 1:
                missing('crew', sid, cap, _label, _old, _n)
        if cap.count(AUTOPILOT_CAPTION_ADD) != 0:
            missing('crew', sid, cap, 'autopilot caption sentence before the edit',
                    0, cap.count(AUTOPILOT_CAPTION_ADD))
        if sec.count(AUTOPILOT_APPLIES_NEW) != 0:
            missing('crew', sid, cap, 'new applies-to sentence before the edit',
                    0, sec.count(AUTOPILOT_APPLIES_NEW))
        if sec.count(AUTOPILOT_INFRA_ROW) != 1:
            missing('crew', sid, cap, 'Infrastructure teardown row',
                    AUTOPILOT_INFRA_ROW, sec.count(AUTOPILOT_INFRA_ROW))
        if sec.count('Infrastructure teardown') != 1:
            missing('crew', sid, cap, 'Infrastructure teardown words',
                    'exactly one row', sec.count('Infrastructure teardown'))
    elif sid == 'settings-crew':
        if cap.count(SETTINGS_CREW_ADD) != 0:
            missing('crew', sid, cap, 'settings-crew sentence before the edit',
                    0, cap.count(SETTINGS_CREW_ADD))
    elif sid == 'autopilot-first-run':
        for _old, _label in ((FIRST_BANNER_OLD, 'banner'),
                             (FIRST_EMPTY_OLD, 'Review empty state')):
            _n = sec.count(_old)
            if _n != 1:
                missing('crew', sid, cap, _label, _old, _n)
        if sec.count(FIRST_BANNER_NEW) != 0:
            missing('crew', sid, cap, 'new banner before the edit', 0,
                    sec.count(FIRST_BANNER_NEW))
        if sec.count(FIRST_EMPTY_NEW) != 0:
            missing('crew', sid, cap, 'new Review empty state before the edit',
                    0, sec.count(FIRST_EMPTY_NEW))
    elif sid in ('needsyou-empty', 'needs-one-source-idle'):
        several = 'several repositories' in cap.lower()
        NEEDS_SEVERAL[sid] = several
        print('crew %s caption mentions several repositories: %s'
              % (sid, several))
        if sid == 'needsyou-empty':
            if sec.count(NEEDS_EMPTY_LINK_OLD) != 1:
                missing('crew', sid, cap, 'Open the Flow view',
                        NEEDS_EMPTY_LINK_OLD, sec.count(NEEDS_EMPTY_LINK_OLD))
        else:
            if sec.count(NEEDS_ONE_INBOX_OLD) != 1:
                missing('crew', sid, cap, 'Inbox summary line',
                        NEEDS_ONE_INBOX_OLD, sec.count(NEEDS_ONE_INBOX_OLD))
        if sec.count('Autonomy shows ') != 0:
            missing('crew', sid, cap, 'autonomy note before the edit', 0,
                    sec.count('Autonomy shows '))
        if cap.count(NEEDS_CAPTION_ADD) != 0:
            missing('crew', sid, cap, 'needs-you caption sentence before the edit',
                    0, cap.count(NEEDS_CAPTION_ADD))
        if several:
            missing('crew', sid, cap, 'autonomy note visibility rule',
                    'a one-repository caption for this pass', 1)
    elif sid == 'trust-low-sample':
        if cap.count(TRUST_CAPTION_ADD) != 0:
            missing('crew', sid, cap, 'trust caption sentence before the edit',
                    0, cap.count(TRUST_CAPTION_ADD))
    elif sid == 'flow-empty-crews':
        if cap.count(FLOW_CAPTION_ADD) != 0:
            missing('crew', sid, cap, 'flow caption sentence before the edit',
                    0, cap.count(FLOW_CAPTION_ADD))
    return cap


for _sid in CREW_EDIT_IDS:
    _cap = preflight_crew(_sid)
    _sec = old_crew[_sid]
    if _sid == 'autopilot-setting':
        _new_sec = sub1(_sec, AUTOPILOT_APPLIES_OLD, AUTOPILOT_APPLIES_NEW,
                        'autopilot applies-to sentence')
        _new_sec = sub1(_new_sec, AUTOPILOT_PICKER, '',
                        'autopilot repo picker')
        _new_sec = sub1(_new_sec, AUTOPILOT_PLANNED, '',
                        'autopilot secrets Planned pill')
        _new_sec = sub1(_new_sec, AUTOPILOT_DESIGN_NOTE, '',
                        'autopilot Design-time line')
        _new_sec = sub1(_new_sec, 'credentials </span>',
                        'credentials</span>',
                        'autopilot secrets row trailing space')
        _new_sec = sub1(_new_sec, AUTOPILOT_INFRA_ROW, '',
                        'autopilot Infrastructure teardown row')
        _new_cap = add_pin(add_sentence(_cap, AUTOPILOT_CAPTION_ADD))
    elif _sid == 'settings-crew':
        _new_sec = _sec
        _new_cap = add_pin(add_sentence(_cap, SETTINGS_CREW_ADD))
    elif _sid == 'autopilot-first-run':
        _new_sec = sub1(_sec, FIRST_BANNER_OLD, FIRST_BANNER_NEW,
                        'autopilot banner')
        _new_sec = sub1(_new_sec, FIRST_EMPTY_OLD, FIRST_EMPTY_NEW,
                        'autopilot Review empty state')
        _new_cap = add_pin(_cap)
    elif _sid in ('needsyou-empty', 'needs-one-source-idle'):
        _new_sec = _sec
        _new_cap = add_pin(add_sentence(_cap, NEEDS_CAPTION_ADD))
    elif _sid == 'trust-low-sample':
        _new_sec = _sec
        _new_cap = add_pin(add_sentence(_cap, TRUST_CAPTION_ADD))
    elif _sid == 'flow-empty-crews':
        _new_sec = _sec
        _new_cap = add_pin(add_sentence(_cap, FLOW_CAPTION_ADD))
    else:
        raise AssertionError(_sid)
    _new_sec = set_caption(_new_sec, _sid, _cap, _new_cap)
    assert _new_sec.count(PIN) == 1, (_sid, 'pin count')
    assert imbalance(_new_sec) == (0, 0), (
        _sid, 'edited crew section is unbalanced', imbalance(_new_sec))
    assert _new_sec.count(PIN) == 1, (_sid, 'pin count')
    assert _new_cap.endswith(PIN_SENTENCE), _sid
    new_crew[_sid] = _new_sec
    print('crew %s: %d -> %d bytes (pin appended)'
          % (_sid, blen(old_crew[_sid]), blen(_new_sec)))

assert 'Applies to every repo; a crew can override the repo.' in new_crew[
    'autopilot-setting']
assert AUTOPILOT_PICKER not in new_crew['autopilot-setting']
assert '<span class="st planned">Planned</span>' not in new_crew[
    'autopilot-setting']
assert 'Design-time: the product' not in new_crew['autopilot-setting']
assert new_crew['autopilot-setting'].count(
    'style="display:flex;gap:8px;align-items:flex-start"') == 10
assert AUTOPILOT_INFRA_ROW not in new_crew['autopilot-setting']
assert 'Infrastructure teardown' not in new_crew['autopilot-setting']
assert 'kubectl delete' in caption_of(
    new_crew['autopilot-setting'], 'autopilot-setting')[2]
assert 'Autopilot is Full for orbyn-engineering.' not in new_crew[
    'autopilot-first-run']
assert 'Autopilot is Full.' in new_crew['autopilot-first-run']
assert 'No merges to review yet' not in new_crew['autopilot-first-run']
assert FIRST_EMPTY_NEW in new_crew['autopilot-first-run']
assert NEEDS_EMPTY_LINK_OLD in new_crew['needsyou-empty']
assert 'Autonomy shows ' not in new_crew['needsyou-empty']
assert 'Autonomy shows ' not in new_crew['needs-one-source-idle']
assert NEEDS_CAPTION_ADD in new_crew['needsyou-empty']
assert NEEDS_CAPTION_ADD in new_crew['needs-one-source-idle']
assert not any(NEEDS_SEVERAL.values()), NEEDS_SEVERAL

crew_after = crew_before
for _sid in CREW_EDIT_IDS:
    crew_after = sub1(crew_after, old_crew[_sid], new_crew[_sid],
                      'crew ' + _sid)
assert crew_after != crew_before
assert section_ids(crew_after) == ids_crew_before, (
    'crew section ids or order changed')
assert crew_after.count('<section id=') == EXPECTED_CREW_SECTIONS
assert crew_after.count('<section') == crew_after.count('</section>')
assert crew_after.count(PIN) == 7, crew_after.count(PIN)
assert crew_after.count(PIN_SENTENCE) == 7
assert id_attributes(crew_after) == ids_crew_attrs_before, (
    'crew id attributes changed or duplicated')
assert duplicate_ids(crew_after) == {}, duplicate_ids(crew_after)
assert imbalance(crew_after) == crew_imbalance_before, (
    'crew page balance changed', crew_imbalance_before, imbalance(crew_after))

_crew_new_pieces = [('crew ' + sid, new_crew[sid]) for sid in CREW_EDIT_IDS]
_crew_old_pieces = [('crew ' + sid, old_crew[sid]) for sid in CREW_EDIT_IDS]
assert outside_chunks(crew_after, _crew_new_pieces) == outside_chunks(
    crew_before, _crew_old_pieces), (
    'crew bytes outside the target sections changed')
_reverted_crew = crew_after
for _sid in reversed(CREW_EDIT_IDS):
    _reverted_crew = sub1(_reverted_crew, new_crew[_sid], old_crew[_sid],
                          'reverse crew ' + _sid)
assert _reverted_crew == crew_before, 'crew changed outside the target sections'
assert crew_before.count('\n') == crew_after.count('\n'), (
    'crew newline count changed')
assert crew_before.count('\r') == crew_after.count('\r'), (
    'crew carriage-return count changed')
assert crew_before.endswith('\n') == crew_after.endswith('\n'), (
    'crew trailing newline changed')

crew_after_bytes = crew_after.encode('utf-8')
crew_after_len = len(crew_after_bytes)
crew_delta = crew_after_len - crew_len
crew_after_sha = sha256(crew_after_bytes)

# ---------------------------------------------------------------------------
# Page 2: build the five new sections from page 1/page 2 after the edits, then use
# kit/page2.py to add the group and insert the sections and TOC links.
toast_sec, toast_cap = toast_section(page1_after)
issues_sec, issues_cap = issues_not_reported_section(page1_after)
narrow_sec, narrow_cap = narrow_header_section(page1_after)
device_live_sec, device_live_cap = device_live_section(page2_work, False)
device_start_sec, device_start_cap = device_live_section(page2_work, True)
expected_p2 = {
    TOAST_ID: toast_sec,
    ISSUES_NOT_REPORTED_ID: issues_sec,
    NARROW_ID: narrow_sec,
    DEVICE_LIVE_SCREEN_ID: device_live_sec,
    DEVICE_LIVE_STARTING_ID: device_start_sec,
}
for _sid, _sec in expected_p2.items():
    assert _sec.startswith('<section id="%s">' % _sid)
    assert _sec.endswith('</section>')
    assert _sec.count('<section') == 1
    assert _sec.count('</section>') == 1
    assert _sec.count(' id="') == 1, (_sid, 'new section carries another id')
    assert imbalance(_sec) == (0, 0), (_sid, imbalance(_sec))
    assert caption_of(_sec, _sid)[2].count(PIN) == 1
    assert not _sec.count(ISSUES_OLD), _sid

existing_toast_group = toast_group(page2_work)
page2_grouped = page2_work
if existing_toast_group:
    toast_group_title, toast_after_id = existing_toast_group
    print('page 2 toast group: %s (existing, after %s)'
          % (toast_group_title, toast_after_id))
else:
    toast_after_id = None
    page2_grouped = page2.add_group('Connection states', page2_work)
    assert page2_grouped.count(
        '<p class="group-h">Connection states</p>') == 1
    print('page 2 toast group: none about connection or toasts; '
          'add_group("Connection states")')

page2_after = page2.insert_section(
    page2_grouped, toast_sec, after_id=toast_after_id)
page2_after = page2.insert_section(
    page2_after, issues_sec, after_id='t3gap-issue-detail-reopened')
page2_after = page2.insert_section(
    page2_after, narrow_sec, after_id=ISSUES_NOT_REPORTED_ID)
page2_after = page2.insert_section(
    page2_after, device_live_sec, after_id='device-tools-push-result')
page2_after = page2.insert_section(
    page2_after, device_start_sec, after_id=DEVICE_LIVE_SCREEN_ID)

ids2_after = section_ids(page2_after)
assert len(ids2_after) == EXPECTED_P2_SECTIONS + 5, len(ids2_after)
assert len(set(ids2_after)) == len(ids2_after), (
    'page 2 section ids are not unique after the edit')
assert [sid for sid in ids2_after if sid in set(ids2_before)] == ids2_before, (
    'page 2 existing section order changed')
assert ids2_after[-1] == TOAST_ID, ids2_after[-1]
assert ids2_after.index(ISSUES_NOT_REPORTED_ID) == (
    ids2_after.index('t3gap-issue-detail-reopened') + 1)
assert ids2_after.index(NARROW_ID) == (
    ids2_after.index(ISSUES_NOT_REPORTED_ID) + 1)
assert ids2_after.index(DEVICE_LIVE_SCREEN_ID) == (
    ids2_after.index('device-tools-push-result') + 1)
assert ids2_after.index(DEVICE_LIVE_STARTING_ID) == (
    ids2_after.index(DEVICE_LIVE_SCREEN_ID) + 1)
assert page2_after.count(
    '<p class="group-h">Connection states</p>') == 1
_nav_after = re.search(r'<nav class="toc".*?</nav>', page2_after,
                       re.S).group(0)
_nav_order_after = [sid for sid in re.findall(
    r'<a href="#([^"]+)">', _nav_after) if sid in NEW_P2_IDS]
assert _nav_order_after == list(NEW_P2_IDS), _nav_order_after
assert page2_after.count('<section id=') == EXPECTED_P2_SECTIONS + 5
assert page2_after.count('</section>') == EXPECTED_P2_SECTIONS + 5
assert page2_after.count(ISSUES_OLD) == 0
assert page2_after.count(PIN) == 5, page2_after.count(PIN)
assert page2_after.count(PIN_SENTENCE) == 5
for _sid in NEW_P2_IDS:
    assert page2_after.count('href="#%s"' % _sid) == 1, (_sid, 'TOC link')
    assert page2_after.count('id="%s"' % _sid) == 1, (_sid, 'id')
    assert read_section(page2_after, _sid) == expected_p2[_sid], _sid
ids2_attrs_after = id_attributes(page2_after)
assert len(ids2_attrs_after) == len(ids2_attrs_before) + 5
assert ids2_attrs_after == list(dict.fromkeys(ids2_attrs_after)), (
    'page 2 has a duplicate id after the edit')
assert imbalance(page2_after) == (0, 0), (
    'page 2 is unbalanced after the edit', imbalance(page2_after))
for _sid in UNTOUCHED_DEVICE_IDS_P2:
    assert read_section(page2_after, _sid) == read_section(
        page2_before, _sid), (_sid, 'untouched device frame changed')
assert page2_after.startswith(page2.SKELETON_HEAD)
assert page2_after.endswith(page2.SKELETON_TAIL)

# The only page-2 changes outside the new sections and their TOC links are the
# five left-bar Beta pills and the group heading. Remove the new pieces and
# prove the rest is exactly page2_work plus that heading.
_new_links = {}
for _sid in NEW_P2_IDS:
    _nav = re.search(r'<nav class="toc".*?</nav>', page2_after, re.S).group(0)
    _links = re.findall(r'<a href="#%s">.*?</a>' % re.escape(_sid), _nav, re.S)
    assert len(_links) == 1, (_sid, _links)
    _new_links[_sid] = _links[0]
_page2_pieces = []
for _sid in NEW_P2_IDS:
    _page2_pieces.append(('page 2 ' + _sid, expected_p2[_sid]))
    _page2_pieces.append(('page 2 TOC ' + _sid, _new_links[_sid]))
assert ''.join(outside_chunks(page2_after, _page2_pieces)) == page2_grouped, (
    'page 2 changed outside the new sections and TOC links')
_reverted2 = page2_after
for _sid in reversed(NEW_P2_IDS):
    _reverted2 = sub1(_reverted2, _new_links[_sid], '', 'reverse page 2 TOC ' + _sid)
    _reverted2 = sub1(_reverted2, expected_p2[_sid], '',
                      'reverse page 2 section ' + _sid)
assert _reverted2 == page2_grouped, (
    'page 2 changed outside the new sections and TOC links')
if not existing_toast_group:
    _without_group = sub1(_reverted2,
                          '<p class="group-h">Connection states</p>\n  ', '',
                          'reverse Connection states group')
    assert _without_group == page2_work
assert page2_work == page2_before.replace(ISSUES_OLD, ISSUES_NEW)
assert page2_before.count('\n') <= page2_after.count('\n') <= (
    page2_before.count('\n') + 1), (
    'page 2 newline count changed unexpectedly',
    page2_before.count('\n'), page2_after.count('\n'))
assert page2_before.count('\r') == page2_after.count('\r')

page2_after_bytes = page2_after.encode('utf-8')
page2_after_len = len(page2_after_bytes)
page2_delta = page2_after_len - page2_len
assert page2_after_len < PAGE2_LIMIT, (page2_after_len, PAGE2_LIMIT)
page2_after_sha = sha256(page2_after_bytes)

# ---------------------------------------------------------------------------
# Final in-memory verification of the pinned captions and the new frames.
for _sid in P1_EDIT_IDS:
    _sec = read_section(page1_after, _sid)
    _cap = caption_of(_sec, _sid)[2]
    _pin = expected_pin(_sid)
    _pin_sentence = PIN_IOS_SENTENCE if _pin == PIN_IOS else PIN_SENTENCE
    assert _cap.endswith(_pin_sentence), _sid
    assert _cap.count(_pin) == 1, _sid
    assert _sec.count(_pin) == 1, _sid
assert 'Autonomy shows ' not in new_crew['needsyou-empty']
assert 'Autonomy shows ' not in new_crew['needs-one-source-idle']
assert NEEDS_CAPTION_ADD in caption_of(
    new_crew['needsyou-empty'], 'needsyou-empty')[2]
assert NEEDS_CAPTION_ADD in caption_of(
    new_crew['needs-one-source-idle'], 'needs-one-source-idle')[2]
assert 'w1546' not in crew_before + crew_after

# ---------------------------------------------------------------------------
# Report before writing (the dry run uses the same numbers).
print()
print('changed page 1 frames: %s' % ', '.join(P1_EDIT_IDS))
print('page 1 left-bar Issues Beta pills removed: %d (all frames; %+d bytes)'
      % (P1_ISSUES, P1_ISSUES * ISSUES_DELTA))
print('english frames with Suggest in the caption (sentence added): %s'
      % ', '.join(ENGLISH_CAPTION_SIDS))
print('english frames switch reordered only: %s'
      % ', '.join(sid for sid in ENGLISH_IDS if sid not in ENGLISH_CAPTION_SIDS))
print('untouched device frames (byte-identical): page 1 %s; page 2 %s'
      % (', '.join(UNTOUCHED_DEVICE_IDS_P1),
         ', '.join(UNTOUCHED_DEVICE_IDS_P2)))
print('changed page 2 frames (added): %s' % ', '.join(NEW_P2_IDS))
print('changed crew frames: %s' % ', '.join(CREW_EDIT_IDS))
print('needs-you caption choice: %s; the autonomy note is drawn in neither '
      'stage' % ', '.join('%s several repositories=%s'
                          % (sid, NEEDS_SEVERAL[sid])
                          for sid in ('needsyou-empty',
                                      'needs-one-source-idle')))
print('device-agent stale sentence replaced: %s; not found: %s'
      % (', '.join(DEVICE_AGENT_STALE_FOUND),
         ', '.join(sid for sid in DEVICE_AGENT_IDS
                   if sid not in DEVICE_AGENT_STALE_FOUND)))
print('autopilot-setting always-denied rows after the edit: %d'
      % new_crew['autopilot-setting'].count(
          'style="display:flex;gap:8px;align-items:flex-start"'))
print('page 1 target frame sizes: %s'
      % '; '.join('%s %d -> %d' % (sid, blen(old1[sid]), blen(new1[sid]))
                  for sid in P1_EDIT_IDS))
print('page 2 new frame sizes: %s'
      % '; '.join('%s %d' % (sid, blen(expected_p2[sid]))
                  for sid in NEW_P2_IDS))
print('crew target frame sizes: %s'
      % '; '.join('%s %d -> %d' % (sid, blen(old_crew[sid]),
                                   blen(new_crew[sid]))
                  for sid in CREW_EDIT_IDS))
print('page 1 bytes: %d -> %d (%+d), limit %d, headroom %+d'
      % (page1_len, page1_after_len, page1_delta, PAGE1_LIMIT,
         PAGE1_LIMIT - page1_after_len))
print('page 2 bytes: %d -> %d (%+d), limit %d, headroom %+d'
      % (page2_len, page2_after_len, page2_delta, PAGE2_LIMIT,
         PAGE2_LIMIT - page2_after_len))
print('crew bytes: %d -> %d (%+d)' % (crew_len, crew_after_len, crew_delta))
print('page 1 sha256: %s -> %s' % (page1_sha, page1_after_sha))
print('page 2 sha256: %s -> %s' % (page2_sha, page2_after_sha))
print('crew sha256: %s -> %s' % (crew_sha, crew_after_sha))
print('s-x-source-states: no Bitbucket sentence; s-x-source-more received '
      'the second replacement')
print('w1546: not in the crew page; the frames use %s and the autonomy '
      'note is not drawn' % SCOPE_PROJECT)
print('page 1 duplicate ids after: %s (unchanged pre-existing)'
      % duplicate_ids(page1_after))
print('page 2 duplicate ids after: %s' % duplicate_ids(page2_after))
print('crew duplicate ids after: %s' % duplicate_ids(crew_after))

# ---------------------------------------------------------------------------
# Write, or prove nothing moved on a dry run.
if DRY:
    print('dry run: nothing written')
    with open(READ1, 'rb') as f:
        assert f.read() == page1_bytes, 'page 1 changed on a dry run'
    with open(READ2, 'rb') as f:
        assert f.read() == page2_bytes, 'page 2 changed on a dry run'
    with open(CREW, 'rb') as f:
        assert f.read() == crew_bytes, 'crew page changed on a dry run'
else:
    write_text(WRITE1, page1_after)
    write_text(WRITE2, page2_after)
    write_text(CREW, crew_after)
    print('page 1 updated: %s' % WRITE1)
    print('page 2 updated: %s' % WRITE2)
    print('crew updated: %s' % CREW)
    with open(WRITE1, 'rb') as f:
        assert f.read() == page1_after_bytes, 'page 1 did not write back'
    with open(WRITE2, 'rb') as f:
        assert f.read() == page2_after_bytes, 'page 2 did not write back'
    with open(CREW, 'rb') as f:
        assert f.read() == crew_after_bytes, 'crew page did not write back'
    assert sha256(open(WRITE1, 'rb').read()) == page1_after_sha
    assert sha256(open(WRITE2, 'rb').read()) == page2_after_sha
    assert sha256(open(CREW, 'rb').read()) == crew_after_sha
    assert os.path.getsize(WRITE1) == page1_after_len
    assert os.path.getsize(WRITE2) == page2_after_len
    assert os.path.getsize(CREW) == crew_after_len
    print('second run: all three files will print "already applied" and write '
          'nothing')
