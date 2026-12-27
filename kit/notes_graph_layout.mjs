// Sample notes and dot positions for the Notes Graph frames.
// Writes kit/notes_graph_layout.json, which kit/notes_graph.py draws. All notes are made up.
// Uses d3-force 3.0.1, the layout the app is planned to use, so the frames settle the way the app will.
//
// Run from the repo root, only when the sample notes change:
//   node kit/notes_graph_layout.mjs <path to node_modules/d3-force>
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";

const lib = path.resolve(process.argv[2] ?? "node_modules/d3-force", "dist/d3-force.mjs");
const { forceSimulation, forceLink, forceManyBody, forceX, forceY, forceCollide } = await import(pathToFileURL(lib).href);

// Tag counts match the sidebar on every Notes frame: trip 6, study 14, launch 9, home 5, 48 notes in all.
const TAGS = {
  trip: ["Lisbon trip, May", "Packing list", "Hostel shortlist", "Alfama walking route", "Flight details", "Day trip to Sintra"],
  study: ["Biology: chapter 5", "Exam study plan", "Biology: chapter 1", "Biology: chapter 2", "Biology: chapter 3", "Biology: chapter 4", "Past papers", "Weak spots", "Glycolysis", "Krebs cycle", "Electron transport chain", "Lab report: enzymes", "Revision questions", "Lecture notes, week 6"],
  launch: ["Spring launch checklist", "Meeting with Priya", "Announcement draft", "Pricing page", "Press list", "Support macros", "Onboarding flow", "Launch day timeline", "Launch retro"],
  home: ["Reading list", "Pastel de nata", "Recipes", "Birthday ideas", "Flat repairs"],
  "": ["Weekly plan", "Ideas", "Book notes: Cells", "Standup notes", "Interview questions", "Gift list", "Garden plan", "Meeting notes, October", "Phone call with the bank", "Wi-Fi details", "Old address", "Running log", "Quotes to keep", "Untitled note"],
};
// "source > target, target". Lisbon trip, May keeps the links drawn in the backlinks frame.
const LINKS = `
Spring launch checklist > Lisbon trip, May | Announcement draft | Pricing page | Press list | Support macros
Weekly plan > Lisbon trip, May | Spring launch checklist | Exam study plan
Lisbon trip, May > Packing list
Hostel shortlist > Packing list | Alfama walking route
Day trip to Sintra > Alfama walking route | Packing list
Flight details > Packing list
Exam study plan > Biology: chapter 1 | Biology: chapter 2 | Biology: chapter 3 | Biology: chapter 4 | Biology: chapter 5 | Past papers | Weak spots
Biology: chapter 1 > Exam study plan
Biology: chapter 2 > Exam study plan | Book notes: Cells
Biology: chapter 3 > Exam study plan | Biology: chapter 5
Biology: chapter 4 > Exam study plan | Biology: chapter 5
Past papers > Exam study plan | Weak spots
Weak spots > Exam study plan | Biology: chapter 5
Revision questions > Exam study plan | Biology: chapter 5
Glycolysis > Biology: chapter 5 | Krebs cycle
Krebs cycle > Biology: chapter 5 | Electron transport chain
Electron transport chain > Biology: chapter 5
Lab report: enzymes > Biology: chapter 5
Lecture notes, week 6 > Biology: chapter 5 | Exam study plan
Book notes: Cells > Reading list | Biology: chapter 2
Meeting with Priya > Spring launch checklist | Onboarding flow
Announcement draft > Spring launch checklist
Pricing page > Spring launch checklist
Press list > Spring launch checklist
Onboarding flow > Spring launch checklist
Launch day timeline > Spring launch checklist | Support macros
Launch retro > Spring launch checklist | Launch day timeline
Standup notes > Spring launch checklist | Meeting with Priya
Meeting notes, October > Meeting with Priya
Interview questions > Onboarding flow
Ideas > Reading list | Birthday ideas | Garden plan | Weekly plan
Pastel de nata > Recipes
Recipes > Reading list
Gift list > Birthday ideas
`;

function build(notes, directed) {
  const incoming = notes.map(() => new Set());
  const outgoing = notes.map(() => new Set());
  const pairs = new Map();
  for (const [s, t] of directed) {
    if (s === t) continue;
    incoming[t].add(s);
    outgoing[s].add(t);
    pairs.set(s < t ? `${s},${t}` : `${t},${s}`, s < t ? [s, t] : [t, s]);
  }
  return { incoming, outgoing, links: [...pairs.values()] };
}

function layout(count, links, incoming, ticks, tune = {}) {
  const nodes = Array.from({ length: count }, (_, i) => ({ r: 3 + Math.sqrt(incoming[i].size) }));
  const sim = forceSimulation(nodes)
    .force("link", forceLink(links.map(([source, target]) => ({ source, target }))).distance(tune.distance ?? 30))
    .force("charge", forceManyBody().strength(tune.charge ?? -40).distanceMax(600))
    .force("collide", forceCollide((n) => n.r + 1.5))
    .force("x", forceX().strength(tune.x ?? 0.05))
    .force("y", forceY().strength(tune.y ?? 0.05))
    .stop();
  const shots = [];
  for (let i = 1; i <= ticks.at(-1); i++) {
    sim.tick();
    if (ticks.includes(i)) shots.push(nodes.map((n) => [+n.x.toFixed(1), +n.y.toFixed(1)]));
  }
  return shots;
}

const small = [];
for (const [tag, titles] of Object.entries(TAGS)) for (const title of titles) small.push({ title, tag });
const at = new Map(small.map((n, i) => [n.title, i]));
const directed = [];
for (const line of LINKS.trim().split("\n")) {
  const [s, rest] = line.split(" > ");
  for (const t of rest.split(" | ")) {
    if (!at.has(s) || !at.has(t)) throw Error(`Unknown note in: ${line}`);
    directed.push([at.get(s), at.get(t)]);
  }
}
const g = build(small, directed);
const [pos] = layout(small.length, g.links, g.incoming, [300], { distance: 46, charge: -150, x: 0.06, y: 0.1 });

// A crowded library: 3,206 notes, of which 1,412 are linked.
let seed = 7;
const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 2 ** 32);
const N = 1412;
const HUBS = ["Daily notes", "Projects", "Reading log", "Course index", "People", "Recipes", "Spring launch", "Biology", "Ideas", "Travel", "Meetings", "Home", "Music theory", "Garden", "Book notes", "Photography", "Languages", "Running"];
const big = Array.from({ length: N }, (_, i) => ({ hub: i < HUBS.length ? i : Math.floor(rnd() ** 1.7 * HUBS.length) }));
const bigDirected = [];
for (let i = 1; i < HUBS.length; i++) bigDirected.push([i, Math.floor(rnd() * i)]);
const members = HUBS.map((_, i) => [i]);
for (let i = HUBS.length; i < N; i++) {
  const m = members[big[i].hub];
  const target = rnd() < 0.5 ? big[i].hub : m[Math.floor(rnd() * m.length)];
  bigDirected.push([i, target]);
  if (rnd() < 0.45) bigDirected.push([i, m[Math.floor(rnd() * m.length)]]);
  if (rnd() < 0.05) bigDirected.push([i, Math.floor(rnd() * i)]);
  m.push(i);
}
const b = build(big, bigDirected);
const [early, late] = layout(N, b.links, b.incoming, [14, 300]);

fs.writeFileSync("kit/notes_graph_layout.json", JSON.stringify({
  small: { notes: small.map((n, i) => ({ ...n, in: g.incoming[i].size, out: g.outgoing[i].size, x: pos[i][0], y: pos[i][1] })), links: g.links },
  big: { total: 3206, hubs: HUBS, in: b.incoming.map((s) => s.size), links: b.links, early, late },
}) + "\n");
console.log("small", small.length, "notes", g.links.length, "links", g.incoming.filter((s, i) => !s.size && !g.outgoing[i].size).length, "unlinked");
console.log(small.map((n, i) => [g.incoming[i].size, g.outgoing[i].size, n.title]).sort((x, y) => y[0] - x[0]).slice(0, 12).join("\n"));
console.log("big", N, b.links.length, HUBS.map((h, i) => `${h} ${b.incoming[i].size}`).join(", "));
