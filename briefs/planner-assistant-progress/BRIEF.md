# Brief: Planner Assistant and Progress pages

The one-chat frames below revise the Assistant shipped for [orbyn-planner#326](https://github.com/orbyn-dev/orbyn-planner/issues/326).
Run `python kit/build_planner_assistant.py` to refresh the gallery in Light, Dark and Dim.

## One chat

| Frame id | Shows |
| --- | --- |
| `p-assistant-first` | First open with name, shape and colour. |
| `p-assistant-thread` | Today beside one thread. Show earlier adds 50 messages above the current day without moving the reading position. |
| `p-assistant-find` | Find in this chat, newest matches first. |
| `p-assistant-found` | A conversation in place with matching words marked and Back to now. |
| `p-assistant-bring` | A removable conversation above the draft. Up to three can accompany one question. |
| `p-assistant-mention` | The @ list above the composer. |
| `p-assistant-linked` | The sent question links back to the original conversation. |
| `p-assistant-shortcuts` | The two current commands, /plan and /review. |
| `p-assistant-collapsed` | The 48 px sidebar shows New task, Orb, Projects and All lists as icons. Orb needs you. |
| `p-assistant-tabs` | Optional top bar placement, calm, needs you and paused. With five tabs below 1240 px, an inactive Orb tab shows just the face. |
| `p-assistant-thread-phone` | Chat at 390 px with Orb second in the bottom bar. |
| `p-assistant-menu-phone` | The round button opens the menu with Lists between Projects and Progress. |
| `p-assistant-speaks-first` | Before the release check with Why now expanded. |
| `p-assistant-dismissed` | After Not now, the message stays and its actions close. |
| `p-assistant-tomorrow` | Tomorrow's proposal with editable rows. Apply is always required for a model proposal. |
| `p-assistant-stale` | After Apply, the task whose date changed is skipped. Undo covers the two saved moves. |
| `p-assistant-evening` | Scheduled review at 18:30 with all three choices for each task left. |
| `p-assistant-immediate` | A typed reminder saved with Undo after choosing Without asking for reminders. |
| `p-assistant-activity` | Read-only linked work grouped by what needs you and what is in progress. |
| `p-assistant-browser` | Activity without Engineering in a browser. |
| `p-assistant-profile` | Name, look, two rules, messages, notes and schedule. Both rules start at Ask me first. |
| `p-assistant-paused` | Resume from the profile. Pausing stops first messages and the schedule. |
| `p-assistant-no-model` | An unsupported question with two local actions. |
| `p-assistant-panel-phone` | Today and Activity as full phone panels. |
| `p-assistant-profile-phone` | About Orb on a phone without a connected model. |
| `p-assistant-find-phone` | Find fills the phone. |

Messages offers "When something needs me" and "Never". Scheduled messages have separate switches.
Rules offer "Without asking", "Ask me first", "Only when I say so" and "Leave it to me".
Only typed reminders and moves can save immediately after opting in. Only brought-in history goes with the current question.
On a computer the sidebar starts with New task, Orb and Projects above the month. The top bar shows Today, Tasks, Calendar and Progress.
Moving Orb to the top bar puts it after Today. Its face, name and amber dot follow it. Projects stays in the sidebar.
On a phone the bar reads Today, Orb, Tasks, Calendar, Search. The round menu contains Lists.
Settings keeps the connection controls and uses "Chat history" and "Delete chat history".

## Shipped references

Keep the original Assistant frames for existing citations. The one-chat frames above take precedence over their navigation and the earlier mocks.
The Progress page keeps its ledger.

## Reference mocks

Clickable, self-contained HTML with made-up data. They show the intent, not final frames. Only layout **A** is chosen.

| Page | Mock | Open on |
| --- | --- | --- |
| Assistant, "Day panel" | [assistant-chat.html](assistant-chat.html) | `#A/ask/light/desktop` |
| Progress, "Today ledger" | [progress-page.html](progress-page.html) | `#A/today/light/desktop` |
| Assistant, saved chats and model (takes precedence) | [A Menu](https://github.com/orbyn-dev/orbyn-planner/issues/326#issuecomment-8170418420) | `#A/chat/light/desktop` |

## Original frames

| Frame id | Shows |
| --- | --- |
| `p-assistant-ask` | "What should I finish before 6?" answered with real task rows, day panel on the right |
| `p-assistant-plan` | A proposed plan for tomorrow, "Not saved", with Discard and Apply |
| `p-assistant-saved` | The same plan after Apply, with Undo |
| `p-assistant-progress` | 8 planned, 5 done, 3 left, split by project |
| `p-assistant-review` | Left, Done, Finished, not planned, last 7 days; Tomorrow, Pick a date and Drop on each leftover |
| `p-assistant-empty` | Four starter prompts with a model, without a model on desktop, and in a browser or on a phone |
| `p-assistant-phone` | 390 px, the day panel folded to one line |
| `p-assistant-chats` | Retired. Find a chat, grouped by date, with Rename and Delete |
| `p-assistant-chats-phone` | Retired. Chats fills the page at 390 px |
| `p-assistant-commands` | Retired rows /new, /clear and /chats. See p-assistant-shortcuts for the current list. |
| `p-assistant-cleared` | Retired. Chat cleared, with Undo |
| `p-assistant-answering` | An answer in progress, with Stop |
| `p-assistant-error` | Key refused and the five other failure messages, each with Try again |
| `p-assistant-settings` | Settings · Assistant with nothing connected, a saved key, a local server, and Chats only in a browser |
| `p-progress-today` | The three counts, then Left, Done, and Finished, not planned |
| `p-progress-week` | The last 7 days as a table, with "Nothing planned" and "No record" |
| `p-progress-links` | Linked and unlinked Engineering projects |
| `p-progress-unlinked` | Engineering not connected, one action |
| `p-progress-offline` | Last known numbers with their time |
| `p-progress-phone` | 390 px |

## Different from the mocks

- Finished work that was not planned has no "Add to plan" button and never raises Planned or Done.
- A task moved to tomorrow stays in today's Left, shown as "Moved to Wed 30".
- Reminders are 15 minutes before, one of Planner's own choices.
- A saved key has Change and Remove. Only Settings shows the model.
- Without a model the composer reads "Ask about your day, or type /". Browsers and phones have no model.

## Rules

- Planned = done + left, always. Counts only: no percentages, scores or praise.
- Running work reads "In progress". Never draw progress the app cannot know.
- Amber only for work waiting on the person.
