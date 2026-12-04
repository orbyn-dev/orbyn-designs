#!/usr/bin/env python3
"""Pass 421b: escape-route-counts and escape-route-shifted drawn as the built LiveRouteCounts
(web/src/features/crew/escape/live/LiveRouteCounts.tsx, app #2552), with Beta captions.
Idempotent; --dry-run; --crew PATH (default artifacts/crew-designs.html).
Does not touch any escape Dashboard frame (their titles follow when #2555 merges)."""
import argparse, re, sys
from collections import Counter
from html.parser import HTMLParser

ap = argparse.ArgumentParser()
ap.add_argument('--crew', default='artifacts/crew-designs.html')
ap.add_argument('--dry-run', action='store_true')
args = ap.parse_args()
P = args.crew
PIN = 'Pass 421b (app origin/main fcd315bfb).'
t = open(P, encoding='utf-8').read()
if PIN in t:
    print('Pass 421b: already applied'); sys.exit(0)


def rep(s, a, b):
    assert s.count(a) == 1, ('mismatch', s.count(a), a[:80])
    return s.replace(a, b)


def section(src, i):
    ms = re.findall(r'<section id="%s">.*?</section>' % i, src, re.S)
    assert len(ms) == 1, (i, len(ms))
    return ms[0]


def svg(n):
    return '<svg class="ic sm" aria-hidden="true"><use href="#i-%s"/></svg>' % n


CHIP = '<span class="t10sel">' + svg('folder') + 'orbyn-engineering-app</span>'
H5 = '<h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">Escape counts in %s · ' + CHIP + '</h5>'
OLD_H5 = '<h5 style="margin:0;font-size:12px;font-weight:500;color:var(--t1)">Escape counts in %s · last 60 days<span class="cwpv">Planned</span></h5>'
OLD_ROWS = ('<div class="rej chosen"><svg class="ic sm" aria-hidden="true"><use href="#i-ok"/></svg><div><b>codex · GPT-5.5</b><small>Not measured</small></div></div>'
            '<div class="rej"><svg class="ic sm" aria-hidden="true"><use href="#i-info"/></svg><div><b>claude · Sonnet 5.5</b><small>Not measured</small></div></div>')


def row(e, s):
    return '<div class="rej">' + svg('info') + '<div><b>%s</b><small>%s</small></div></div>' % (e, s)


SUM = '<small style="display:block;color:var(--t3);font-size:11.5px;line-height:1.4">%s</small>'
PLANNED = '<span class="cwpv" style="height:16px" title="Planned: confirmed escapes do not feed the Router in v1, so a tie-break between equal engines decides nothing">Planned</span>'
NOTE = '<small style="display:block;margin-top:4px;color:var(--t3);font-size:12px">The chosen engine and the task are the design’s sample. Only the escape counts are read from this device.</small>'
FRH = '<div class="frh"><b>Why codex · GPT-5.5 was picked</b><span class="cwpv">Preview</span></div>'
OLD_FOOT = 'Escape counts are Not measured in v1, so they decide nothing yet; the decision is in the ledger.'
NEW_FOOT = 'The Router does not read escape counts in v1, so they decide nothing yet; the decision is in the ledger.'
OPEN_RULE = '<span class="ghost">Open the rule</span>'
OPEN_RULE_NEW = '<span class="ghost" aria-disabled="true" style="opacity:.55" title="Planned: the app has no page for the rule yet">Open the rule</span>'

TEST = 'web/src/features/crew/escape/live/route-counts.test.tsx'
MOCK = 'web/mock/escapes.test.ts'
C = 'escape-route-counts: '
S = 'escape-route-shifted: '


def q(s):
    return '‘' + s + '’'


CNT_TITLES = [
    "reads the area's counts for the project and counts the three states apart, with no rate",
    "an engine under the sample threshold says low sample, never a zero rate",
    "says the Router does not read the counts and implies no decision from them",
    "says so when the list is cut",
    "a failed read says it can't read, shows no count and offers a retry",
    "shows loading while the read is in flight, then the counts",
    "an area with no merge says so and invents no row",
    "reads nothing while Crew Preview is off",
    "opens the escape log of the project it read",
]
CNT_MOCK = [C + "answers one area's engines busiest first with the three states apart, and an empty area honestly",
            C + "the low-sample repo's feed escape is counted in web/feed, within the project's merges"]
SH_TITLES = [S + "reads its own area and says the tie-break is Planned and decides nothing",
             S + "a failed read says it can't read, never a zero"]
SH_MOCK = [S + "a damaged log answers 500 on the counts read too"]

CAP_COUNTS = (
    'Beta (jsdom-tested; app pull request #2552, ' + TEST + ' ' + ', '.join(q(C + x) for x in CNT_TITLES)
    + '; the mock’s tests, ' + MOCK + ' ' + ' and '.join(q(x) for x in CNT_MOCK)
    + '). Not asserted: pixels, colours, motion; the previews (#/preview/crew/escape-route-counts) use the design’s sample engine and task, and only the area (?area=, web/app when absent) and its counts are read; the loading, failed-read, cut-list and no-merge states are asserted but not drawn here; not run in a real browser. '
    'This draws the Route card of a task (LiveRouteCounts.tsx) with the escape counts of its area, read from GET /api/crew/escapes/counts for the project and area: one row per engine, busiest first, with its merges and its possible, confirmed and dismissed escapes counted apart and never added, “low sample” on an engine with fewer than the area’s min_merges (10) merges of its own in the area, and “Rate: Not measured” on every row, because the read carries no rate (there is no project-wide rate). A line above the rows gives the merges that touched the area. When the list is cut it says “Only the N engines with the most merges are listed; more engines had a merge in this area.” (the Dashboard’s “Showing the 16 busiest areas. More areas had merges.” is another card). A failed read says “Can’t read the escape counts” with Retry and shows no count; an area with no merge says “No merge touched &lt;area&gt; in the last 60 days” and draws no row. Nothing is read while Crew Preview is off. “Open the escape log” opens the log of the project it read. '
    'The Router does not read escapes in v1: confirmed escapes feed neither the Router nor the circuit breaker (owner’s decision), so the card says the counts decide nothing. A tie-break between equal engines (both with at least 10 merges in the area, one rate at least double the other) uses confirmed escapes only and is Planned: waits on an app PR (the pill on the How the router uses them box). Open the rule is inert, Planned: waits on an app PR (the app has no page for the rule yet). Sample data: engines, areas, merges, dates and counts are examples (the stage draws the test’s web/app sample). '
    + PIN)

CAP_SHIFTED = (
    'Beta (jsdom-tested; app pull request #2552, ' + TEST + ' ' + ' and '.join(q(x) for x in SH_TITLES)
    + '; the mock’s test, ' + MOCK + ' ' + ' and '.join(q(x) for x in SH_MOCK)
    + '). Not asserted: pixels, colours, motion; the previews (#/preview/crew/escape-route-shifted) use the design’s sample engine and task, and only the area (?area=, web/api when absent) and its counts are read; the stage draws the test’s web/api counts, while the mock’s data (read from web/mock/escapes.ts, not run) has no merge in web/api, so there the preview would say “No merge touched web/api in the last 60 days”; not run in a real browser. '
    'This is the same Route card as escape-route-counts (LiveRouteCounts.tsx, the shifted variant, read from GET /api/crew/escapes/counts): the card says both engines suit the task equally and that the Router does not read escape counts in v1, so they did not decide between them and either engine can be pinned; the rows draw each engine’s merges and counts apart with “Rate: Not measured” and, for an engine under min_merges, “low sample” (here claude, with 9 merges, so the counts do not show two engines both at 10 merges: the card does not reconcile them and decides nothing). A failed read says “Can’t read the escape counts” and shows no count, never a zero. '
    'When two engines suit a task equally and both have at least 10 merges in the area, a rate at least twice the other would decide between them once the Router uses escape counts. That is Planned: waits on an app PR (the pill on the What this changes box) and unused in v1: confirmed escapes do not feed the Router (owner’s decision). The tie-break would decide between equal engines only: it doesn’t block an engine, doesn’t change the tier, and either can be pinned. Open the rule is inert, Planned: waits on an app PR. Sample data: engines, areas, merges, dates and counts are examples. '
    + PIN)


def build(src, sid, area, h2, cap, chosen_old, chosen_new, rows, box_old, box_new):
    sec = section(src, sid)
    n = sec
    n = rep(n, re.search(r'<h2>.*?</h2>', n).group(0), '<h2>' + h2 + '</h2>')
    old_cap = re.search(r'</h2><p>(.*?)</p><div class="stage">', n, re.S).group(1)
    n = rep(n, '<p>' + old_cap + '</p><div class="stage">', '<p>' + cap + '</p><div class="stage">')
    n = rep(n, FRH + '</div>', FRH + NOTE + '</div>')
    n = rep(n, chosen_old, chosen_new)
    n = rep(n, (OLD_H5 % area) + OLD_ROWS, H5 % area + rows)
    n = rep(n, box_old, box_new)
    n = rep(n, OLD_FOOT, NEW_FOOT)
    n = rep(n, OPEN_RULE, OPEN_RULE_NEW)
    return sec, n


c_sec, c_new = build(
    t, 'escape-route-counts', 'web/app',
    'Route card: the escape counts of the task’s area', CAP_COUNTS,
    'Escape counts did not decide this: they are Not measured.',
    'Escape counts did not decide this: the Router does not read them in v1.',
    SUM % '16 merges touched this area · possible, confirmed and dismissed are counted apart and never added · low sample is fewer than 10 merges'
    + row('codex', '12 merges · 1 possible · 2 confirmed · 0 dismissed · Rate: Not measured')
    + row('claude', '4 merges · 0 possible · 0 confirmed · 0 dismissed · low sample · Rate: Not measured'),
    'one rate at least double the other) is Proposed and Planned.</p>',
    'one rate at least double the other) is Proposed and Planned. ' + PLANNED + '</p>')
s_sec, s_new = build(
    t, 'escape-route-shifted', 'web/api',
    'Route card: a tie between two engines, the counts decide nothing', CAP_SHIFTED,
    'Escape counts are Not measured, so they did not decide between them, and you can pin either engine.',
    'The Router does not read escape counts in v1, so they did not decide between them, and you can pin either engine.',
    SUM % '20 merges touched this area · possible, confirmed and dismissed are counted apart and never added · low sample is fewer than 10 merges'
    + row('codex', '11 merges · 0 possible · 1 confirmed · 0 dismissed · Rate: Not measured')
    + row('claude', '9 merges · 0 possible · 0 confirmed · 0 dismissed · low sample · Rate: Not measured'),
    ' and you can pin either engine. The escape counts route is Planned.</p>',
    ' and you can pin either engine. ' + PLANNED + '</p>')

out = rep(t, c_sec, c_new)
out = rep(out, s_sec, s_new)


class B(HTMLParser):
    V = {'br', 'img', 'input', 'meta', 'link', 'hr', 'use', 'path', 'circle', 'rect', 'line', 'polyline'}

    def __init__(s):
        super().__init__(); s.st = []; s.bad = 0

    def handle_starttag(s, tg, a):
        if tg not in s.V: s.st.append(tg)

    def handle_startendtag(s, tg, a): pass

    def handle_endtag(s, tg):
        if tg in s.V: return
        if s.st and s.st[-1] == tg: s.st.pop()
        else: s.bad += 1


for sid in ('escape-route-counts', 'escape-route-shifted'):
    sb = B(); sb.feed(section(out, sid))
    assert not sb.bad and not sb.st, (sid, sb.bad, sb.st)
ids = re.findall(r'<section id="([^"]+)"', out)
assert len(ids) == len(set(ids)), 'duplicate section id'
dup = lambda s: {k for k, v in Counter(re.findall(r'\bid="([^"]+)"', s)).items() if v > 1}
assert dup(out) == dup(t), ('duplicate id introduced', dup(out) - dup(t))
OLDS='Display only: nothing reads the counts.'
assert out.count(OLDS)==1
out=out.replace(OLDS,'Display only: the counts do not affect Router decisions in v1.')
assert out.count(PIN) == 2
if args.dry_run:
    print('dry run ok'); sys.exit(0)
open(P, 'w', encoding='utf-8').write(out)
print('Pass 421b applied')
