# Orbyn Notes: Search

Status: revision 2, agreed; board sections built (`#search`, `#search-empty`, `#search-switcher`, `#search-narrow`, `#search-phone`). Target board: `artifacts/notes-designs.html` (the Notes app design
board), not the marketing page. Owner of this contract: Search (one of six Notes navigation
contracts). Only Search sections change; other sections are read for reference.

## Scope

The ⌘K search and quick switcher on desktop and web, Search on narrow web, and the Search tab on
phone. Results across notes, journal, study cards, clips and tags; filters; recent searches;
jumping into a result; and a short command list in the same box.

Not in scope (other contracts own them): the editor and note list, Journal pages and its lock,
Study sessions, the Clips reader, Settings and sync. Search only opens them.

## Product facts this must respect

- Notes are encrypted on the device. The index is built and kept on the device; queries never
  leave it. Desktop and phone say "Searched on this device"; web says "Searched in this browser".
- Search works offline over everything already on the device.
- The Journal is private: Touch ID on desktop, Face ID on phone (as in `#journal-phone`). Its text
  stays out of results until unlocked, and it locks again after 1 minute away.
- Notes link to Orbyn Planner tasks and events. A note is found by its linked task or event title;
  Planner itself is not searched.

## Already designed in notes-designs.html

| Section | Shows | Keep |
| --- | --- | --- |
| `#search` "Search results" | Desktop, Search as a page in the main pane: header "6 results for 'lisbon'", Clear search, focused field, kind pills All, Notes, Clips, Cards, groups with the match marked | Layout, pills, group headers, `mark.hl`, Clear search |
| `#search-empty` "Search with no results" | Same page, 0 results, "Nothing in your notes, clips or cards. Try fewer words.", Clear search | The single way out, the tone |
| `#layout-desktop`, `#layout-web` | Sidebar "Search notes ⌘K" | Entry point |
| `#layout-narrow` | Under 900px the sidebar collapses to a button and opens over the note | Pattern for narrow Search |
| `#phones-notes`, `#journal-phone` | Search tab in the tab bar; "Search notes" field on the phone Notes list; phone frames in a `.phones` row, each section one theme | Tab bar, phone frame pattern |

Two gaps in what exists: Journal and tags are not result kinds, and two `#search` rows ("Where to
eat in Alfama", "Tram 28…") show no marked match, so it is unclear why they matched.

## What my six frames add

These are drafts in `previews/notes-search-*.html`, built before the retarget. They move into the
board in its own markup (`.fld`, `.pill`, `.bh`, `.noteli`, `mark.hl`, `.phones`), not as iframes.

| Frame | Adds | Lands as |
| --- | --- | --- |
| `switcher` | ⌘K quick switcher over the current note: grouped results incl. Journal, top hit selected, linked task chip, command row, keyboard footer | New `#search-switcher` |
| `empty` | ⌘K before typing: recent searches (clear one/all), recent notes, commands | Into `#search-switcher` (second frame) |
| `results` | Full page with filters (Tag, Edited, Linked to a task, Include Trash), locked Journal pill, preview at the match | Extends `#search` |
| `states` | Indexing line, no matches, "Journal is locked, unlock to search", Search Trash too, New note titled… | Extends `#search-empty` |
| `phone` | Phone Search tab with results, kind chips, Filters | New `#search-phone` |
| `phone-empty` | Phone recent searches, recent notes, actions | Into `#search-phone` |

## Gaps by surface

### Desktop app

- ⌘K switcher (results, empty, commands): not designed. Frames exist.
- Journal and Tags as result kinds; locked Journal pill and unlock row (Touch ID): not designed.
- Filters on the results page: not designed. Frames exist.
- Indexing, locked Journal and Trash in the no-results state: not designed. Frame exists.
- Scoped search (⌘K inside a tag or Clips shows a removable scope chip): not designed, no frame.
- Opening a result at the match (note scrolled to the line, match highlighted for a moment): not
  designed; needs one editor frame, owned with Library & editor.

### Web (notes.orbyn.dev) and narrow web, under 900px

- Web uses the desktop designs; the footer reads "Searched in this browser". No new frame.
- Narrow web: not designed, no frame. Proposed: the sidebar button opens Search; ⌘K opens the
  switcher as a full-width sheet from the top with 16px margins; the results page drops the
  preview pane, kind pills scroll sideways, filters fold into one "Filters" button.
- New section `#search-narrow`, two frames side by side like `#layout-narrow`: switcher sheet and
  results page.

### Phone

- Search tab screen: not designed. Frames exist for results and recent searches.
- Still missing, no frame: no results; locked Journal (Face ID row, as in `#journal-phone`);
  offline/indexing line; Filters bottom sheet.
- New section `#search-phone`, one `.phones` row like `#journal-phone`: recent, results,
  no results with locked Journal, filters sheet, offline.

## Handoffs

| To | What Search passes |
| --- | --- |
| Library & editor | Note id and match position; "New note titled x" |
| Journal | Date of the entry; the unlock request (Journal owns the lock screen) |
| Study | Card id (preview); "Start review" |
| Clips | Clip id and passage position |
| Settings & sync | "Open Settings"; index status comes from sync, Search only shows it |
| Planner (other app) | None. A linked task title shows on a note result; clicking opens the note |

## Proposed board changes (after agreement)

1. `#search`: add Journal (locked) and Tags pills, the filter row, and the preview pane; mark the
   match on every row.
2. `#search-empty`: add the indexing line, locked Journal row and "Search Trash too".
3. New `#search-switcher`: ⌘K with results and before typing.
4. New `#search-narrow`: switcher sheet and results page under 900px.
5. New `#search-phone`: five phones in one row.
6. TOC entries for the three new sections, next to the existing Search entries.

## Agreed earlier (revision 1)

Commands share the ⌘K box, under results. Locked Journal shows an unlock row, not hidden. A full
results page stays. Card answers are searched. Trash is excluded unless "Include Trash" is on.

## Open questions

1. Keep `#search` as a page in the main pane (as now) and add the switcher beside it, or make the
   switcher the main desktop pattern and `#search` only "See all results"? Proposed: both, as listed.
2. On web, ⌘K may clash with the browser's own shortcut. Also accept `/` to open search?
3. Tags as a result kind, or only as a filter? Proposed: both; a tag row opens its note list.
