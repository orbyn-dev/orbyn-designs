# Pass 45: editor-tab-menu retired, replaced by pc-d27-tab-menu (on main 9f03ba2b)

Ruling (Eng 1): `pc-d27-tab-menu` (#380) replaces `editor-tab-menu`; one frame remains. Script: `kit/fix_engineer_retire_editor_tab_menu.py` (idempotent, md5 42a26d02a097faee2d4a61cffb9150c4 on both runs; `--out` supported).

Convention used: the `plan` frame of #376 (`kit/fix_engineer_warp_beta_b.py`): the section keeps its id, the h2 carries the "Removed" label, the paragraph names the replacement, the drawing is one dashed notice, the TOC link reads "(removed)". No recent kit deleted a section and its TOC link, so none was deleted. (Retired Crew frames were not looked up beyond that: `plan` is the convention the coordinator named and the only "Removed" label on the page.)

Changed (4 sections and 1 TOC link; everything else identical to main, checked by stripping them):
- `editor-tab-menu`: retired stub.
- `editor-default`: its text named `editor-tab-menu` as the live menu; now `pc-d27-tab-menu`.
- `editor-open-outside`: it drew the old menu (Reveal in the left bar, no Copy contents) behind the picker; now the menu of `pc-d27-tab-menu` (Copy path, Copy relative path, Copy contents, Add file to message, Open in an outside editor, Close tab), picker moved 41 px down to sit by its row.
- `pc-d27-tab-menu`: the sentence "replaces the one drawn in ..." now says the old frame is removed (source `kit/pc_frames_c.py` left as is: it only matters on a page that still has the old frame).
- `audit/pass-44-parity-chat.md`: the "left as is" line now says retired in pass 45.

Checks: by eye, the retired stub and `editor-open-outside` in Light, Dark and Dim, `pc-d27-tab-menu` in Light and Dark (its drawing is unchanged, only its paragraph), `editor-default` unchanged drawing (paragraph only). `html.parser` balance 0 on all four. Scripted contrast and overlap on `pc-d27-tab-menu`: min 5.34 Light; the tool cannot read the syntax colours of `editor-default` and `editor-open-outside` (a colour format it does not parse, before and after this change), so those two rest on the by-eye pass and on the diff being limited to a paragraph and menu rows of existing classes.
