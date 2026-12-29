# Brief: Planner Assistant and Progress pages

Requested by [orbyn-planner#326](https://github.com/orbyn-dev/orbyn-planner/issues/326). The designer draws the frames; the
app pull requests build them afterwards. Both pages are Planned. Nothing here is available yet.

## Reference mocks

Clickable, self-contained HTML with made-up data. They show the intent, not final frames. Only layout **A** is chosen.

| Page | Mock | Open on |
| --- | --- | --- |
| Assistant, "Day panel" | [assistant-chat.html](assistant-chat.html) | `#A/ask/light/desktop` |
| Progress, "Today ledger" | [progress-page.html](progress-page.html) | `#A/today/light/desktop` |
| Assistant, saved chats and model (takes precedence) | [A Menu](https://github.com/orbyn-dev/orbyn-planner/issues/326#issuecomment-8170418420) | `#A/chat/light/desktop` |

## Frames to draw

Run `python kit/build_planner_assistant.py` to refresh these sections in `artifacts/planner-designs.html` in Light, Dark and Dim.

| Frame id | Shows |
| --- | --- |
| `p-assistant-ask` | "What should I finish before 6?" answered with real task rows, day panel on the right |
| `p-assistant-plan` | A proposed plan for tomorrow, "Not saved", with Discard and Apply |
| `p-assistant-saved` | The same plan after Apply, with Undo |
| `p-assistant-progress` | 8 planned, 5 done, 3 left, split by project |
| `p-assistant-review` | Left, Done, Finished, not planned, last 7 days; Tomorrow, Pick a date and Drop on each leftover |
| `p-assistant-empty` | Four starter prompts with a model, without a model on desktop, and in a browser or on a phone |
| `p-assistant-phone` | 390 px, the day panel folded to one line |
| `p-assistant-chats` | Find a chat, grouped by date, with Rename and Delete |
| `p-assistant-chats-phone` | Chats fills the page at 390 px |
| `p-assistant-commands` | The five commands above the composer after typing / |
| `p-assistant-cleared` | Chat cleared, with Undo |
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

- The pages are title bar tabs (Today, Assistant, Tasks, Calendar, Projects, Progress), not sidebar rows. On a phone they are in the
  menu, and the tab bar stays as it is.
- Finished work that was not planned has no "Add to plan" button and never raises Planned or Done.
- A task moved to tomorrow stays in today's Left, shown as "Moved to Wed 30".
- Reminders are 15 minutes before, one of Planner's own choices.
- A saved key has Change and Remove. Only Settings shows the model.
- Without a model the composer reads "Ask about your day, or type /". Browsers and phones have no model.

## Rules

- Planned = done + left, always. Counts only: no percentages, scores or praise.
- Running work reads "In progress". Never draw progress the app cannot know.
- Amber only for work waiting on the person.
