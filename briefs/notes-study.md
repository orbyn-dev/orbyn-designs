# Orbyn Notes · Study navigation contract

Status: agreed 2026-11-10 with the proposed answers. Ten st-* sections added to the board.
Where: `artifacts/notes-designs.html` (the Notes design board), `st-*` sections only. Reference for depth and layout: the Journal sections, especially `#journal-phone` and `#journal-narrow`.
Scope: getting into Study (sidebar entry with due count, phone tab), decks and the overview, starting and finishing a review session, making cards from a note, and going from a card back to its note. Library & editor, Journal, Clips, Search and Settings & sync appear only at handoffs.

Product facts: flashcards are made from your notes and come back on a schedule. Encrypted and local-first: reviewing works offline and syncs later. Study is Planned, so every Study frame carries the Planned status.

## Already designed on the board

| Area | Desktop | Phone |
|---|---|---|
| Study home | `st-home`, `-empty`, `-loading`, `-error`, `-offline` | `st-home-phone` (home + offline) |
| Deck | `st-deck`, `st-deck-empty` | `st-deck-phone` (deck + empty) |
| Review session | `st-review-front`, `-back`, `-undo`, `-done`, `-offline` | `st-review-phone` (question, answer, undo) |
| Cards | `st-card-basic`, `-reversed`, `-cloze`, `st-card-editor`, `st-card-occlusion-later` | — |
| Make a card | `st-make-toolbar`, `-popover`, `-added` | `st-make-phone` (toolbar + sheet) |
| Back to the note | `st-jump-source` (from the card editor) | — |
| Planner | `st-planner-task`, `st-planner-settings`, `st-exam-spread` | — |
| Progress | `st-progress` | `st-progress-phone` |
| Import / export | `st-import`, `-import-error`, `st-export`, `st-shared-planned` | `st-import-phone` |
| Agent cards | `st-agent-consent`, `-working`, `-review`, `-error` | `st-agent-review-phone` |
| Motion | `st-motion` | — |

The sidebar Study entry shows `12 due` in every frame; the phone tab bar marks Study as on, with no count. Nothing covers narrow web.

## Entry points

| # | Entry | Desktop / web | Narrow web (< 900px) | Phone | Lands on |
|---|---|---|---|---|---|
| E1 | **Study** with due count | sidebar `Study  12 due` | sidebar behind the button; the count also on the button | Study tab with a badge | Study home |
| E2 | **Study 12 cards** | Study home | Study home | Study home | Session, all due decks |
| E3 | **Study 7 cards** | deck page | deck page | deck page | Session, one deck |
| E4 | **Make a card** on a selection | floating toolbar | floating toolbar | keyboard toolbar | pop-over / sheet |
| E5 | **Open in note** on a card | review answer, deck row, card editor | same | same | the note at the passage |
| E6 | Daily reminder | desktop notification | not on the web (as Journal) | push | session |
| E7 | Planner task “Study N cards” | drawn | — | — | Study home |
| E8 | A card in Search | Search owns the row | — | — | card editor |

## Gaps to design

**Desktop and web**
1. `st-nav` — the sidebar entry: 12 due, nothing due (plain), 99+, offline (still counted on the device). Neutral grey, never red or amber.
2. `st-home-caught-up` — decks, nothing due: “You’re done for today”, next review, Study more as a quiet option. (`st-review-done` covers it only at the end of a session.)
3. `st-review-ended` — ✕ / Esc mid-session: “8 of 12 reviewed”, grades saved, the rest stay due today; Back to Study, Study the last 4. No confirm.
4. `st-review-source` — Open in note on the answer side, the note at the passage with “Back to the session”, returning to the same card. (`st-jump-source` covers only the card editor.)
5. `st-source-gone` — the source note is in Trash (card still works, Restore note), and the passage was edited (closest match highlighted, Edit card optional).
6. `st-errors` — couldn’t save a grade (session goes on, retries); couldn’t add a card (selection kept, Try again).

**Narrow web, under 900px** (like `journal-narrow`)
7. `st-narrow` — Study home with the sidebar folded to a button, decks as a list not a table, the 7-day bars under them; the review fills the window with grades in one row of four; Make a card pop-over stays anchored to the selection.

**Phone** (like `journal-phone`: one section, several phones)
8. `st-phone-nav` — the Study tab badge (12, hidden at 0) and where the tab lands.
9. `st-phone-states` — first visit (no decks), nothing due, couldn’t load, offline (the last two exist only as desktop or part of the home pair).
10. `st-phone-session` — done for today, ended early, Open in note → note → back (header back reads “Session”), card editor as a full-screen sheet.

## Handoffs

- **Library & editor**: owns the editor, its selection toolbar, the narrow-web sidebar button and Trash. Study owns the Make a card item, pop-over and sheet, the dotted card mark and the “From a card” bar on a note.
- **Search**: owns result rows; a card result opens the card editor.
- **Clips**: decides whether a clip highlight can become a card; if so it reuses the Study pop-over.
- **Settings & sync**: owns Settings and the sync status. Study supplies the Study pane content (`settings-study`), including a “Show due count” switch if question 2 is yes.
- **Journal**: none; Journal pages can’t become cards.
- **Planner** (another app): the daily Study task, already drawn.

## Open questions (proposals in brackets)

1. Phone tab badge: a number or a dot? [number, neutral grey, hidden at 0]
2. Can the due count be hidden in Settings, like the streak? [yes]
3. End a session without a confirmation, since grades save as you go? [yes]
4. Narrow web: does the folded sidebar button carry the due count? [no; only the Study entry inside it]
5. Web reminder: none, like Journal’s web settings, with the row saying it lives in the desktop and phone apps? [yes]
6. Cards from locked notes: allowed, with the card hidden until unlock? [yes]
7. Source passage edited after the card was made: point to the closest match only, or offer “Update card”? [point only]
