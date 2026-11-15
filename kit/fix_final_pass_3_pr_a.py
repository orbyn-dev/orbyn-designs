"""Final visual pass, step 3, first slice of the rest of Engineer Designs: the first 36 pr-* frames (2026-11-12).
Idempotent; run from the repo root. Edits artifacts/engineer-designs.html only.

Frames (36, document order): pr-list-none .. pr-list-draft (16), pr-detail-none .. pr-detail-changes (11),
pr-review-open .. pr-review-own (6), pr-detail-approved, pr-detail-conflict, pr-detail-merged.

Defects found by the strict by-eye pass (every image opened, Light, Dark, Dim):
  D1  pr-list-none, pr-list-signedout: the sidebar showed "Pull requests 2" over a page that lists none / cannot list.
  D2  pr-list-no-review-data: the author ("riley") on the first row only.
  D3  pr-list-draft: the Drafts chip said 1 over two draft rows.
  D4  pr-detail-none: "Open on GitHub" although the branch is not pushed (nothing to open); the description said
      "one action opens it" while the frame draws Open a pull request and Push.
  D5  pr-detail-changes: "1 changes requested" (grammar); the other frames say what the review state is in words.
  D6  pr-review-open, pr-review-own: the placeholder "What needs to change?" took the page-header class (.ph) and
      sat 28 px in and 22 px down inside the field; the typed text sits at 12 px.
  D7  pr-review-open, -filled, -busy, -done, -error, -own: the Crew run marker of pr-detail-* (same #142) was missing.
  D8  pr-review-done: Conversation · 3 after the review note was posted (it is now a fourth timeline entry).
  D9  pr-review-error, pr-review-own: the one-line message wrapped and left one word ("again." / "request.") alone
      on a second line.
  D10 pr-review-own: Review row said "Requested from you" (amber) on a pull request the person opened.
  D11 pr-detail-conflict: the banner said "Conflicts with main" and then "Has conflicts"; the row said "1 file" though
      the description says the service does not say which file or how many.
"""
import re

P = 'artifacts/engineer-designs.html'
h = open(P, encoding='utf-8').read()


def span(i):
    s = h.index('<section id="%s"' % i)
    return s, h.index('</section>', s) + 10


def sub(i, old, new, count=1):
    """Replace old by new inside section i (count=0: all); no-op when already done."""
    global h
    s, e = span(i)
    t = h[s:e]
    if old not in t:
        assert new in t, (i, old[:90])
        return
    t = t.replace(old, new) if count == 0 else t.replace(old, new, count)
    h = h[:s] + t + h[e:]


# D1 the sidebar count belongs to a list the page does not show
BADGE = '<div class="nav on"><svg class="ic"><use href="#i-pr"/></svg>Pull requests<span class="n">2</span></div>'
NOBADGE = '<div class="nav on"><svg class="ic"><use href="#i-pr"/></svg>Pull requests</div>'
for i in ('pr-list-none', 'pr-list-signedout'):
    sub(i, BADGE, NOBADGE)

# D2 author on one row only (no row shows the author anywhere else in the list)
sub('pr-list-no-review-data', '#142 · fix/login · orbyn-engineering · riley</span>',
    '#142 · fix/login · orbyn-engineering</span>')

# D3 two drafts are listed
sub('pr-list-draft', '<span class="pill on">Drafts · 1</span>', '<span class="pill on">Drafts · 2</span>')

# D4 nothing to open on GitHub before the push
sub('pr-detail-none', '<div class="acts"><span class="ghost">Open on GitHub</span></div>', '')
sub('pr-detail-none',
    '<p>The branch has no pull request yet. The title is drafted; one action opens it.</p>',
    '<p>The branch has no pull request yet and is not pushed, so there is nothing to open on GitHub. The title is '
    'drafted; Open a pull request opens it, and Push sends the branch first.</p>')

# D5 the review state in words
sub('pr-detail-changes', '<b style="color:var(--amber-text)">1 changes requested</b>',
    '<b style="color:var(--amber-text)">Changes requested</b>')

# D6 the placeholder is plain text inside the field (class "ph" is the page header)
for i in ('pr-review-open', 'pr-review-own'):
    sub(i, '<span class="ph">What needs to change?</span>', '<span>What needs to change?</span>')

# D7 the Crew run marker of the detail frames, in the six review frames
MARK = ('<span class="pf-crewrun" title="Made by a crew. Opens its run page."><svg class="ic sm" aria-hidden="true">'
        '<use href="#i-flow"/></svg> Crew run</span>')
H3 = '<h3>Return to the page people came from</h3>'
for i in ('pr-review-open', 'pr-review-filled', 'pr-review-busy', 'pr-review-done', 'pr-review-error',
          'pr-review-own'):
    sub(i, H3 + '<span class="sub">#142', H3 + MARK + '<span class="sub">#142')

# D8 a fourth conversation entry after the review is posted
sub('pr-review-done', '<span class="tab2">Conversation · 3</span>', '<span class="tab2">Conversation · 4</span>')

# D9 one line, no orphan word
sub('pr-review-error', 'Couldn’t submit the review. Nothing was sent. Try again.</span><div',
    'Couldn’t submit the review. Nothing was sent.</span><div')
sub('pr-review-error',
    '<p>“Couldn’t submit the review. Nothing was sent. Try again.” in red under the note, which is kept. '
    'Try again re-sends the same note.</p>',
    '<p>“Couldn’t submit the review. Nothing was sent.” in red under the note, which is kept. '
    'Try again re-sends the same note.</p>')
sub('pr-review-own', 'You can’t request changes on your own pull request.</span><div',
    'You can’t review your own pull request.</span><div')

# D10 the person opened it: nobody asked them
sub('pr-review-own', '<b style="color:var(--amber-text)">Requested from you</b>', '<b>Requested from @sam</b>')

# D11 the service says only that there are conflicts
sub('pr-detail-conflict', '<span>Has conflicts</span>', '<span>Merging is blocked.</span>')
sub('pr-detail-conflict', '<b style="color:var(--amber-text)">1 file</b>', '<b style="color:var(--amber-text)">Yes</b>')

open(P, 'w', encoding='utf-8').write(h)
print('ok')
