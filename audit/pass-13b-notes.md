# Pass 13b by-eye notes (Engineer batch 6). format: id | themes viewed | ok or damage
Selection: first 40 of rank-engineer-10.json that status-counts-8 lists as re-touched, minus hold frames (terminal wording), minus fix-pr-ids-13.json (rulings-13), minus frames in pass-12a / pass-12-fix / pass-12-background notes. Seen = Light, Dark and Dim, fresh headless Chrome profile per image, one image at a time. App code: orbyn-engineering origin/main 497e0ca0. Fixes: kit/fix_engineer_pass_13a.py.
changes-find | l,d,dim | ok (FindBar.tsx "2 of 4" / "No matches")
changes-huge | l,d,dim | ok (4,790+2 / 118+1 add up; "Large diff: 4,908 lines not shown." + Show anyway match DiffPatch.tsx)
changes-view-menu | l,d,dim | ok (matches ChangesHeader.tsx ViewOptions; Split disabled when narrow)
comment-crew-menu | l,d,dim | ok (After the beta labels; menu overlays the card by design)
comment-select | l,d,dim | ok (footer "Sent with your next message", Cancel, Comment match DiffPatch.tsx)
comment-thread | l,d,dim | DAMAGE (description named a Review tab the app lacks; reply/Resolve are Planned) fixed
dialog-switch-branch | l,d,dim | ok (matches GitControl.tsx); question: panel behind drawn in the older layout
palette | l,d,dim | ok (CommandPalette.tsx groups and labels)
panel-tab-menu | l,d,dim | ok (PanelHost.tsx items)
shell-project-controls | l,d,dim | ok; question: older Changes panel layout (no scope header)
device-agent-permission | l,d,dim | ok (title and Device tab Planned)
device-agent-permission-granted | l,d,dim | ok
panel-browser | l,d,dim | ok (BrowserPanel.tsx toolbar, Recording...)
preview-more-menu | l,d,dim | DAMAGE (Clear cookies / Clear cache are destructive items, red in the app) fixed
preview-more-appearance | l,d,dim | DAMAGE (same) fixed
preview-more-clear-confirm | l,d,dim | ok (Planned, description says so)
preview-more-clear-done | l,d,dim | ok (toast Planned)
preview-more-window | l,d,dim | ok (placeholder Planned)
preview-more-zoom | l,d,dim | DAMAGE (same menu) fixed
thread-menu | l,d,dim | DAMAGE (Undo notice was outside the app window, a card with the thread name; app: "Archived," + Undo row at the sidebar foot) fixed
device-setup-access | l,d,dim | ok (Planned)
preview-more-moved | l,d,dim | ok
provider-extras | l,d,dim | ok (provider_list.rs notes)
sync-first-sync | l,d,dim | DAMAGE (row menu on Account page; app: none) fixed
acct-connect-progress | l,d,dim | DAMAGE (Syncing... row offered Sync now; row menu) fixed
acct-connect-workspace | l,d,dim | DAMAGE (row menu only) fixed; dialog matches ConnectChoice
acct-password-done | l,d,dim | DAMAGE (row menu only) fixed
acct-reauth-before-delete-account | l,d,dim | DAMAGE (row menu only) fixed
acct-reauth-before-signout-everywhere | l,d,dim | DAMAGE (row menu only) fixed
acct-reauth-checking | l,d,dim | DAMAGE (row menu only) fixed
acct-reauth-network | l,d,dim | DAMAGE (row menu only) fixed
acct-reauth-wrong-password | l,d,dim | DAMAGE (row menu only) fixed
acct-settings-not-connected | l,d,dim | DAMAGE (row menu only) fixed
acct-settings-paused | l,d,dim | DAMAGE (device line "· Paused"; row menu) fixed
acct-signin | l,d,dim | ok
acct-signin-checking | l,d,dim | ok
acct-signin-invite-required | l,d,dim | ok
acct-signin-network | l,d,dim | ok
acct-signin-wrong-password | l,d,dim | ok
signout-confirm | l,d,dim | DAMAGE (lead and last Stops line said Keychain; app: keys and sealed sync copy deleted; Sign out is a danger button) fixed
Found, not fixed (outside the batch): signout-with-unsynced, signout-syncing, signout-failed draw "Syncing · 3 changes waiting" with Sync now (app: "Syncing..." and Pause only); signout-offline and signout-with-unsynced still say Keychain.
