# Orbyn Notes: Library & editor navigation contract

Owner: Library & editor session (one of six Notes contracts: Library & editor, Journal, Study, Clips, Search, Settings & sync).
Branch: `feat/notes-library-nav` (from `14d6986`).
Status: agreed 2026-11-11 with the suggested answers below. Frames drawn by `kit/notes_library_gaps.py`.

## Scope

All notes, Pinned, Tags (filter and manage), Trash (restore and empty), opening a note in the
editor, and linking a note to Planner tasks and events with `[[`. On phone: the Notes tab with
All, Pinned and Tags chips.

Product facts the frames must keep: encrypted and local first; Free on one device, Plus to sync;
Web, Mac, Windows, iPhone, Android. Planner shows a linked note's title only. Locked notes stay
hidden everywhere. Nothing unshipped is shown as working; later work is marked Planned.

Where the work lands:

- Frames: new `library-*` sections in `artifacts/notes-designs.html`, plus fixes inside the
  sections listed under "Already designed". Other contracts' sections are not touched.
- Previews for the site are not cut yet; that is a follow-up.
- The marketing page `artifacts/orbyn-dev-designs.html#page-notes` is out of scope.

## Entry points

| Where | Desktop and web | Phone |
|---|---|---|
| Sidebar or tab | All notes, Tags › a tag, Trash | Notes tab (1st of 5); Pinned and Tags chips |
| Default view | All notes list, last note open | All notes list |
| New note | Sidebar `+`, ⌘N, New note button | New note button |
| Deep link | `notes.orbyn.dev/n/<slug>` | Same link opens the note |
| From elsewhere | Planner task or event › Open in Notes; a Search result; a backlink | Same |
| First launch | First run, then the empty library | Same, one column |

## Use cases

1. **Browse.** All notes as a list or grid, sorted by Edited, Created or Title.
2. **Filter.** Pills: All, Pinned, Linked to Planner, Locked. A sidebar tag filters by that tag.
3. **Pin.** Pin to top from the note menu or a row; pinned notes lead the list.
4. **Manage tags.** New, rename, change colour, merge, delete (the notes stay).
5. **Trash.** Move to Trash with Undo; restore; delete forever; Empty Trash; 30 days, then gone.
6. **Create.** New note opens an empty note with the cursor in the title.
7. **Open and write.** Breadcrumb `<place> / <title>`; the first crumb goes back to that list.
   The header says Saved, Saving, Offline or Couldn't save.
8. **Insert.** `/` slash menu for blocks and links.
9. **Link to Planner.** `[[` picker over tasks, events and notes; a chip in the text; hover to open
   or unlink; chips say when the other side is gone. Planner side lists the note by title.
10. **Linked from.** A panel of backlinks from notes and Planner, and the links in this note.
11. **Note menu.** Rename, duplicate, copy link, pin, lock, share, version history, export, Trash.
12. **Import.** Markdown or Apple Notes, with progress and what was skipped.
13. **States.** First run, empty, loading, error, offline, locked, conflict, for the list and the note.

## Already designed

| Use case | Section id | Gaps in it |
|---|---|---|
| 13 First run | `first-run` | Desktop only |
| 13 Empty library | `empty-library` | Desktop only |
| 12 Import | `import` | No import error (unreadable file); desktop only |
| 1, 2 List view | `library-list` | Pills drawn but no filter applied; sort menu never open; no pinned or locked row shown |
| 1 Grid view | `library-grid` | — |
| 4 Tags | `tags` | Row menu only; no New tag, colour picker, merge or delete confirm |
| 5 Trash | `trash` | No Empty Trash confirm, no Delete forever, no empty Trash |
| 7 Editor | `editor` | Breadcrumb from All notes only |
| 8 Slash menu | `slash-menu` | — |
| 9 Link picker | `link-picker` | No "no results", no Planner-not-connected or offline row |
| 10 Linked from | `backlinks` | — |
| 11 Note menu | `note-menu` | No Move to Trash toast with Undo |
| 11 Version history | `history` | — |
| 7, 13 Save states | `save-states` | Header chips only; no phone |
| 13 Conflict | `conflict` | Desktop only |
| 9 Planner side | `planner-task`, `planner-note` | — |
| 9 Connect Planner | `connect-planner` | — |
| 11 Share | `share` | Desktop only |
| 11, 13 Lock (note part) | `lock` (1st and 2nd window) | No locked row in the list |
| Desktop and web shell | `layout-desktop`, `layout-web` | Shared; not changed |
| Narrow web | `layout-narrow` | Shared; shows the note and the sidebar over it only |
| Phone list and editor | `phones-notes` | Shared; only the All list and an open note |

## Missing: proposed new sections

| Id | What it shows | Cases |
|---|---|---|
| `library-filters` | Desktop: Pinned pill on (pinned notes first, pin mark); sidebar tag `trip` selected with "6 notes tagged trip" and a clear button; the sort menu open; a locked row (title only, lock mark); breadcrumb `trip / Lisbon trip, May` | 1, 2, 3, 7 |
| `library-new-note` | New note: empty title with cursor, "Untitled" in the list, the tag chip and `[[` hint | 6 |
| `library-tags-edit` | New tag with colour picker; Merge into… dialog; Delete tag confirm ("6 notes keep their text") | 4 |
| `library-trash-more` | Empty Trash confirm (names the count, can't be undone); row Delete forever; empty Trash ("Trash is empty"); Move to Trash toast with Undo | 5, 11 |
| `library-link-edges` | `[[` with no match; Planner not connected row ("Connect Planner"); offline row ("Planner items from your last sync") | 9 |
| `library-note-states` | One note: loading (skeleton after 400 ms), Couldn't open (Try again, list stays usable), deleted on another device | 13 |
| `library-narrow` | Narrow web (760px): the list as the page, a tapped note replaces it with a back crumb, filters as a scrolling pill row, Linked from as a bottom sheet | 1, 2, 7, 10 |
| `library-phone` | Phone: Pinned chip on; Tags sheet and a tag-filtered list; swipe a row (Pin, Trash); note menu as an action sheet; `[[` picker above the keyboard; Linked from sheet; Trash from the overflow menu | 2–5, 9–11 |
| `library-phone-states` | Phone: first run, empty library, loading, couldn't load, locked note, conflict, save error | 13 |

Each section: Light, Dark and Dim through the existing theme switch; same tokens, type and motion.
The style matches `#journal-phone`: several phones side by side in one section.

## Handoffs

| To | What |
|---|---|
| Search | The search field and ⌘K are entry points only; results, `search`, `search-empty` are Search's |
| Journal | Journal pages use this editor and `[[` picker; All notes doesn't list them |
| Study | Making cards from a selection (`st-make-*`) sits on this editor; the editor frames don't draw it |
| Clips | Clips don't appear in All notes; "Make a note" from a highlight lands in this editor |
| Settings & sync | `sync-states`, sync footer detail, Plus upgrade, Settings › Editor, export all, lock and passcode settings |
| Shared shell | `layout-*`, `phones-notes`, `phones-more`, `list-states` are read-only for this contract |

## Decisions (were open questions)

1. Pinned: is the existing filter pill enough, or add a Pinned row to the sidebar? Suggest: the pill only, so the sidebar stays as it is.
2. Tag filter: one tag at a time? Suggest: yes; combining tags belongs to Search.
3. Locked notes in the list: show the title with a lock mark, or hide the row? Suggest: title and lock mark, no preview text.
4. Multi-select on desktop (Shift/⌘-click to pin, tag or trash several): in v1, or Planned? Suggest: Planned.
5. `[[` with no match: offer "Create task in Planner"? Suggest: Planned, not drawn as working.
6. Narrow web: list and note as two pages (list first), like phone? Suggest: yes.
7. Phone Trash: from the Notes tab's overflow menu, since the tab bar is full? Suggest: yes.
8. Shared shell sections (`layout-narrow`, `phones-notes`): may this session fix their Library parts, or only add new sections? Suggest: only add new sections.
