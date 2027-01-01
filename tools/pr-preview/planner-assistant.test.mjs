import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { extractSections } from "./sections.mjs";

const page = readFileSync(new URL("../../artifacts/planner-designs.html", import.meta.url), "utf8");
const frames = extractSections(page);
const frame = id => frames.find(f => f.id === id).html;

test("One chat keeps history, references and decisions in the same thread", () => {
  const states = {
    first: ["Meet your assistant", "Start with Orb"],
    thread: ["Show earlier", "Mon 28 Dec", "Today", "Use in chat", "Activity"],
    find: ["Find in this chat", "2 found"],
    found: ["<mark>release check</mark>", "Back to now"],
    bring: ["In your message", "Take out", "Is all of this done?"],
    mention: ["@", "Tue 15 Dec", "Mon 28 Dec"],
    linked: ['href="#p-assistant-found"', "From Tue 15 Dec", "Changelog"],
    shortcuts: ["/plan", "/review"],
    "speaks-first": ["Open task", "Not now", "Why now?", "Turn these off"],
    dismissed: ["Not now", "I won't bring this up again today."],
    tomorrow: ["Not saved", "Edit", "Discard", "Apply"],
    stale: ["1 task changed since. It was left alone.", "2 tasks", "Undo"],
    evening: ["Tomorrow", "Pick a date", "Drop", "Last 7 days"],
    immediate: ["Without asking", "Saved", "Undo"],
    activity: ["Needs you", "In progress"],
    browser: ["Open Planner on your computer to link Engineering"],
    profile: ["Set reminders", "Move tasks", "Ask me first", "Only while Planner is open"],
    paused: ["Paused", "Resume"],
    "no-model": ["I need a model for that.", "Plan tomorrow"],
    "panel-phone": ["Today", "Activity", "5 of 8 done · 3 left"],
    "profile-phone": ["About Orb", "What it remembers"],
  };
  for (const [state, labels] of Object.entries(states)) {
    const id = `p-assistant-${state}`;
    assert.ok(page.includes(`href="#${id}"`), id);
    const html = frame(id);
    for (const label of labels) assert.ok(html.includes(label), `${id} missing ${label}`);
    assert.doesNotMatch(html, /New chat|Find a chat|\/new|\/clear|\/chats|Start contract types|Working on/);
  }
});

test("Desktop keeps Orb and Projects under New task unless Orb moves to the title bar", () => {
  for (const { id, html } of frames.filter(f => /^p-(assistant|progress)-/.test(f.id))) {
    if (id === "p-assistant-settings" || id.endsWith("-phone")) continue;
    for (const [, bar] of html.matchAll(/class="ap-bar">(.*?)<\/div>/g)) {
      assert.match(bar, /Today.*Tasks.*Calendar.*Progress/, id);
      assert.ok(!bar.includes("Projects"), id);
      assert.equal(bar.includes("Orb, assistant"), id === "p-assistant-tabs", id);
    }
    if (id !== "p-assistant-tabs") {
      assert.match(html, /class="ap-rail">.*New task.*Orb, assistant.*ap-face.*Projects.*(?:ap-month|footer)/, id);
    }
  }
  for (const id of ["p-assistant-thread", "p-assistant-tabs", "p-assistant-collapsed"]) {
    assert.ok(frame(id).includes('Orb, assistant, needs you'), id);
    assert.ok(frame(id).includes('fill="var(--amber)"'), id);
  }
  assert.match(frame("p-assistant-collapsed"), /ap-compact.*ap-rail.*<\/svg><\/button>.*Projects/);
});

test("Orb is second on phones and Lists moves into the round menu", () => {
  for (const state of ["thread-phone", "menu-phone"]) {
    const html = frames.find(f => f.id === `p-assistant-${state}`)?.html;
    assert.ok(html, state);
    const bar = html.split('class="ap-tabs"')[1];
    assert.match(bar, /Today.*Orb.*Tasks.*Calendar.*Search/);
    assert.doesNotMatch(bar, /Lists/);
    if (state === "menu-phone") assert.match(html, /Projects.*Lists.*Progress/);
  }
});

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
