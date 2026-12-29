import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { extractSections } from "./sections.mjs";

const page = readFileSync(new URL("../../artifacts/planner-designs.html", import.meta.url), "utf8");
const frames = extractSections(page);
const frame = id => frames.find(f => f.id === id).html;

test("Settings selects Assistant only in the category rail and omits chat actions", () => {
  const html = frame("p-assistant-settings");
  assert.equal(html.match(/class="ap-on" aria-label="Assistant"/g)?.length, 4);
  assert.equal(html.includes('aria-label="Chats"'), false);
  assert.equal(html.includes("New chat"), false);
});

test("Phone Progress separates the day switch from the project pills", () => {
  const html = frame("p-progress-phone");
  assert.ok(html.includes('<div class="segx"><span class="on">Today</span>'));
  assert.ok(html.includes('<div class="filters"><span class="pill on">All</span>'));
});

test("The answering caret shares an inline parent with the last word", () => {
  assert.ok(frame("p-assistant-answering").includes('>today<span class="ap-caret"></span></span>'));
});

test("Planner preview exposes all Assistant and Progress states", () => {
  const states = {
    assistant: {
      ask: ["What should I finish before 6?", "Release check"],
      plan: ["Not saved", "08:45", "09:45", "13:45", "Discard", "Apply", "Add a time to get a reminder."],
      saved: ["Saved", "Undo", "Reminders are off", "Moved to Wed 30", "5 of 8 done · 3 left"],
      progress: ["3 of 4", "1 of 2", "0 of 1", "1 of 1"],
      review: ["Tomorrow", "Pick a date", "Drop", "Finished, not planned", "Last 7 days"],
      empty: ["Ask anything, or type / for commands", "Connect a model", "These four work here."],
      phone: ["5 of 8 done · 3 left", "Ask about your day, or type /"],
      chats: ["Find a chat", "Today", "Yesterday", "Last 7 days", "Earlier", "Rename", "Delete"],
      "chats-phone": ["Find a chat", "Rename", "Delete", "Chats are kept on this device."],
      commands: ["/new", "/clear", "/chats", "/plan", "/review"],
      cleared: ["Chat cleared", "Undo"],
      answering: ["Read today's tasks and calendar", "Stop"],
      error: ["Anthropic refused the key.", "reached a limit", "Couldn't reach Anthropic.",
        "This model is not available.", "Couldn't read the key", "Anthropic couldn't answer.", "Try again"],
      settings: ["Saved chats", "Choose", "Saved on this computer", "Change", "Remove", "Your messages stay on this computer."],
    },
    progress: {
      today: ["Waiting for your review", "In progress", "Finished, not planned", "Link to task", "Add to plan"],
      week: ["Last 7 days", "Nothing planned", "No record"],
      links: ["Linked projects", "Unlink", "Link to project"],
      unlinked: ["Engineering is not connected", "Connect Engineering"],
      offline: ["Last known 16:05", "Try again"],
      phone: ["Moved to Wed 30", "Dropped", "checked disabled"],
    },
  };
  for (const [name, variants] of Object.entries(states)) {
    for (const [state, copy] of Object.entries(variants)) {
      const id = `p-${name}-${state}`;
      const matches = frames.filter(frame => frame.id === id);
      assert.equal(matches.length, 1, id);
      const { html } = matches[0];
      assert.ok(page.includes(`href="#${id}"`), id);
      assert.match(html, /class="app\b/);
      if (name === "assistant" && state !== "settings") copy.push("Chats", "New chat");
      for (const label of copy) assert.ok(html.includes(label), `${id} missing ${label}`);
      assert.doesNotMatch(html, /Pick one above|08:50|09:50|13:50/);
    }
  }
});
