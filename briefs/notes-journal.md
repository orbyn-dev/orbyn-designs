# Orbyn Notes: Journal navigation contract

Owner: Journal session (one of six Notes contracts: Library & editor, Journal, Study, Clips, Search, Settings & sync).
Branch: `feat/notes-journal-web-states` (from `ee5eb1e`), nothing committed.
Status: revision 2 agreed 2026-11-10 with the suggested answers; sections added (see Delivered).

## Scope

The Journal sidebar entry and phone tab, today's page, moving between days and months, habits,
the private lock, and how a Journal page links out to tasks, events and notes.

Product facts the frames must keep: encrypted and local first, one private page per day, habits.
Locked Journal content is hidden everywhere, including Search and Planner. Nothing unshipped is
shown as working; later work is marked Planned.

Where the work lands: only the Journal sections of `artifacts/notes-designs.html` (the Notes app
design board) and the Journal window of `lock`. Not the marketing page `orbyn-dev-designs.html`.
Reference for look and density: `#journal-phone`.

## Journal sections on the board today

| Section | Shows | Platform |
|---|---|---|
| `journal-today` | Today's page: prompt, free page, habits row, month panel (bar per day), lock status | Desktop (Mac) |
| `journal-history` | Month and past entries list | Desktop (Mac) |
| `journal-habits-any` | Month with 6 habits, count on hover/focus | Desktop web |
| `journal-web-lock` | Passcode cover; wrong passcode; Forgot passcode? | Desktop web |
| `journal-states` | First visit, loading, error, offline, for Today and Month (cards, not windows) | Platform-neutral |
| `journal-day` | Past day with previous / next / Today; empty past day with Write this day; future days closed | Desktop (Mac) |
| `journal-links` | `[[` picker in a Journal page; Planner task panel with "Private Journal page"; unlocked vs locked card | Desktop (Mac) + Planner |
| `journal-passcode-set` | First passcode on the web; mismatch; forgot | Desktop web |
| `journal-habits-edge` | No habits; habit added mid-month; archived habit on a past day | Platform-neutral cards |
| `journal-narrow` | Today with this week's bars; Month with past entries | Narrow web (760px) |
| `journal-phone` | Face ID cover; month sheet over today; past day; first visit; offline | Phone |
| `lock` (3rd window) | Locked Journal, Touch ID or passcode | Desktop (Mac) |
| `phones-more` (2nd phone) | Today on the phone (older, no day controls) | Phone |

## Use cases × platform coverage

✓ designed · ◐ partly · ✗ missing. Section ids in the cells.

| # | Use case | Desktop (Mac / wide web) | Narrow web (760px) | Phone |
|---|---|---|---|---|
| 1 | Write today | ✓ `journal-today` | ✓ `journal-narrow` | ✓ `journal-phone` |
| 2 | Tick habits, see streaks | ✓ `journal-today` | ✓ `journal-narrow` | ◐ no streak counts on phone |
| 3 | See the month | ✓ `journal-history`, `journal-habits-any` | ✓ `journal-narrow` | ✓ month sheet |
| 4 | Open a past day | ✓ `journal-day` | ✗ | ✓ `journal-phone` |
| 5 | Write a missed day | ✓ `journal-day` | ✗ | ✗ empty past day |
| 6 | Step between days, back to Today | ✓ `journal-day` | ◐ today only | ✓ past day |
| 7 | Link out with `[[` | ✓ `journal-links` | ✗ | ✗ |
| 7b | Open a linked Journal page from Planner while locked | ✗ | ✗ | ✗ |
| 8 | Lock and unlock | ✓ `lock`, `journal-web-lock` | ✗ cover at 760px | ◐ Face ID cover; no "Use passcode" sheet |
| 8b | Lock now (Journal menu) | ✗ menu contents undefined | ✗ | ✗ |
| 9 | Set the web passcode | ✓ `journal-passcode-set` | ✗ | n/a (Face ID; passcode set in Settings) |
| 10 | Forgot the passcode | ✓ `journal-passcode-set` | ✗ | ✗ phone "Use passcode" path |
| 11 | Habits: none, added, archived | ✓ `journal-habits-edge` (cards) | inherits cards | ✗ phone with no habits |
| 12a | First visit | ◐ card in `journal-states` | ✗ | ✓ `journal-phone` |
| 12b | Loading | ◐ card | ✗ | ✗ |
| 12c | Error | ◐ card | ✗ | ✗ |
| 12d | Offline | ◐ card | ✗ | ✓ `journal-phone` |

## Proposed additions (each a new Journal section unless noted)

| Id | What it shows | Fills |
|---|---|---|
| `journal-menu` | Desktop Journal menu open: Lock now, Go to date, Month, Settings › Journal; plus the Go to date popover | 6, 8b |
| `journal-narrow-more` | Narrow web: past day with stepper, empty past day, `[[` picker as a sheet, locked cover, set passcode | 4, 5, 6, 7, 8, 9, 10 at 760px |
| `journal-phone-more` | Phone, same density as `#journal-phone`: empty past day, `[[` link sheet, "Use passcode" sheet with forgot link, no habits yet, loading, error, streak counts in the habit rows | 2, 5, 7, 8, 10, 11, 12 |
| `journal-states` (revise) | Keep the cards and add full-window loading and error for desktop Today | 12 |
| `journal-locked-link` | "Open in Notes" from a Planner link while locked: lock cover first, then the day opens (desktop and phone) | 7b |
| `phones-more` | No change; it belongs to the shared phone section. `journal-phone` supersedes its Journal phone | — |

## Handoffs

| To | What |
|---|---|
| Library & editor | The page uses the note editor and its `[[` link picker; All notes doesn't list Journal pages |
| Search | Unlocked Journal pages may appear as results; locked ones show one row "Journal is locked" |
| Settings & sync | Settings › Journal page (lock method, passcode, lock time, prompt, reminder, habits, change passcode, archived habits). Journal supplies the rows' meaning; Settings owns the page |
| Study, Clips | None |
| Orbyn Planner (other app) | Task and event panels show a linked Journal page as "Private Journal page"; never its text |

## Decisions taken (owner accepted in revision 1)

1. One bar per day replaces the numbered heatmap for every habit count.
2. Any past day can be written or edited; future days open on the day.
3. Planner shows "Private Journal page", with the date only while unlocked; never text.
4. Unlocked Journal pages are searchable; they are kept out of All notes.
5. Web evening reminder: the row says "In the desktop and phone apps"; no browser prompt.
6. Prompts: a fixed built-in list; "New prompt" picks another. Copy list still to write.
7. Phone month is a sheet over today.
8. Settings & sync owns Settings › Journal; this contract supplies the rows' copy.

## Open questions

1. Phone "Use passcode": the Journal passcode (same as web) or the phone's own passcode? Suggest: the Journal passcode, so one secret works everywhere Face ID doesn't.
2. Go to date: a date field, or only the month? Suggest: the month is enough; no separate date field.
3. Should `journal-states` cards become full windows on all three platforms, or only desktop? Suggest: desktop windows; phone gets loading and error in `journal-phone-more`; narrow web reuses desktop.

## Not in scope here

`artifacts/orbyn-dev-designs.html`, `previews/` and `kit/previews.py` are untouched. Follow-up for the
site owner: `previews/notes-journal.html` still shows the old numbered heatmap, and
`notes-journal-web-lock.html` lacks Forgot passcode?, until they are regenerated from the board.

## Delivered (revision 2)

Added by `kit/notes_journal_gaps.py` (idempotent): `journal-menu`, `journal-narrow-more`,
`journal-phone-more`, `journal-locked-link`, plus desktop loading and error windows in `journal-states`.
Open questions taken as suggested: the phone "Use passcode" asks for the Journal passcode; the month is
the way to go to a date; full state windows on desktop, phone states in `journal-phone-more`.
Narrow web keeps the `[[` picker inline at page width rather than as a sheet.
