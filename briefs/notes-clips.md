# Orbyn Notes · Clips

Owner contract: **Clips** (one of six Notes navigation contracts). Product line: "Save pages to read later." Encrypted, local-first: a clip is captured and encrypted on the device that saves it; the server only stores ciphertext.

Design target: `artifacts/notes-designs.html` (the Notes board). Only Clips sections change. Pattern to follow for new sections: `#journal-narrow` and `#journal-phone` (on `feat/notes-journal-web-states`): one section per layout, phones side by side in one `.phones` stage, sample data shared with the board.

## In scope

- Sidebar entry `Clips` and phone tab `Clips`.
- The clip list and its tabs, reading a clip, highlights.
- Saving a page: browser extension, phone share sheet, paste a link.
- Turning highlights into a note.

## Already designed on the board

| Section | What it shows |
|---|---|
| `#clip-popup` | Extension popup: Page or Selection (38 words), Folder (Trips), tags, Read later toggle, Cancel / Save to Notes. |
| `#clip-saved` | Toast on the page: "Saved to Trips", Open, Undo. |
| `#read-later` | Desktop list: header "Clips · 7 unread", Get the extension, Save a link. Tabs Unread 7 · Read later · Archived · Highlights. Rows: unread, 40% read, read, "Couldn't fetch" + Try again, "Saved offline · Waiting". |
| `#reader` | Desktop reader: source line, article, 3 highlights (one with a note), Highlights panel with Add to a note, Make a note, Copy all. |
| `#clip-failed` | Extension popup states: couldn't save (Try again, Save link), offline (Save for later), already saved (Save again, Open clip). |
| `#list-states` (shared) | Clips column: No clips yet (Get the extension), loading, couldn't load, offline. |
| `#phones-more` (shared) | Phone offline library mentions Clips: "Saved pages can be read. New ones wait for a connection." |
| `#search` (Search contract) | Clips group in search results. |

The board's model wins over my first draft: a clip is saved **into a folder** with tags and a Read later flag, and the list tabs are Unread · Read later · Archived · Highlights.

## What my seven preview frames add

| Frame | Adds | Keep? |
|---|---|---|
| `notes-clips-list` | Selection menu in the reader (Highlight, Comment, Quote in a note). Reader header actions: Archive, Open original. | Keep the selection menu and header actions. Redraw on the board's `#reader` data (wanderjournal.example, "Lisbon in three days"). |
| `notes-clips-save` | Save a link flow: paste field, "Saving…" row, failed clip opened in the reader with Retry / Open original / Keep as link. | Keep. Tabs and copy changed to the board's ("Couldn't fetch", "Waiting"). |
| `notes-clips-empty` | First-run Clips with three ways to save (extension, phone, paste). | Keep as the full-page version of `#list-states` "No clips yet". |
| `notes-clips-extension` | "Saved to Clips" popup. | **Drop.** Duplicates `#clip-popup` + `#clip-saved`. |
| `notes-clips-phone` | Phone Clips list. | Keep, redraw with board tabs and rows. |
| `notes-clips-phone-reader` | Phone reader with selection menu and Make a note bar. | Keep. |
| `notes-clips-share` | Phone share sheet: Save to Clips, tag. | Keep; add Folder and Read later to match `#clip-popup`. |

My preview frames use invented domains (`trailguide.pt` and others). They switch to the board's `.example` sample data when they move.

## Gaps by layout

**Desktop (1160 px)**
1. Save a link: paste field and the "Saving…" row (from `notes-clips-save`).
2. Reader selection menu: Highlight, Comment, Quote in a note (from `notes-clips-list`). Study owns "Make a card" in the same toolbar (`#st-make-toolbar`); the two must share one toolbar.
3. Failed clip opened: what the reader pane shows for a "Couldn't fetch" row.
4. Row menu: Mark read/unread, Archive, Move to folder, Copy link, Delete (to Trash).
5. Highlights tab: highlights across all clips, grouped by clip.
6. Empty tab: "Nothing unread" with a link to Read later.
7. Make a note result: the new note with quotes and a source chip back to the clip (handoff; Library draws the note side).

**Narrow web (under 900 px, 760 px frame)**
8. List only, sidebar behind its button (like `#layout-narrow`).
9. Reader full width with a Back to Clips control; Highlights panel opens over the article as a sheet.
10. Save a link field in the narrow header.

**Phone (390 × 780)**
11. Clips tab list with the board's four tabs as pills, and Save a link.
12. Reader with highlights; selection menu; Make a note.
13. Highlights sheet (the phone version of the Highlights panel).
14. Share sheet: Folder, Tags, Read later, Save; plus already saved and offline states.
15. Phone states: no clips yet, couldn't fetch, waiting (offline).

## Board sections added (Clips only)

After `#clip-failed` in `artifacts/notes-designs.html`, with table-of-contents links:
`#clip-save-link`, `#clip-select`, `#clip-fetch-failed`, `#clip-row-menu`, `#clip-highlights`, `#clip-empty` (desktop); `#clips-narrow` (narrow web, 760 px); `#clips-phone` (list, reader with selection, Highlights sheet, first visit) and `#clips-phone-share` (share sheet, offline, already saved). The existing five Clips sections are unchanged.

## Handoffs to other contracts

| To | What crosses |
|---|---|
| Library & editor | Make a note / Add to a note create or open a note; the note shows a source chip back to the clip. Folders and tags belong to Library. |
| Study | Shared selection toolbar: Clips adds Highlight / Comment / Quote, Study adds Make a card. |
| Search | Clips group in results; a clip result opens the reader at the passage. |
| Settings & sync | Extension pairing (`#settings-apps`), sync status, offline copies. |
| Trash | Deleted clips go to the shared Trash. |

## Decisions carried over (agreed 2026-11-10)

1. A clip counts as read at the end of the article, and can also be marked by hand.
2. Archive stays separate.
3. Highlight → flashcard goes through Study's Make a card, not a Clips feature.
4. A pasted link is fetched by the device only. No server-side fetch.
5. No unread badge on the phone Clips tab; the count shows in the list header.

## Answers to the last open questions (user approved the proposals)

1. Unread = every clip not finished; Read later = only the flagged ones.
2. The phone share sheet has the same fields as the extension popup.
3. Narrow web Highlights open as a sheet over the article.
