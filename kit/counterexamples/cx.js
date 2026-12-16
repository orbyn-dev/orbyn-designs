/* Orbyn Counterexamples · v1 — gallery chrome, replay timelines and decision controls. */
(() => {
  const root = document.documentElement;
  const apps = [...document.querySelectorAll(".app")];

  // Theme: page chrome and every app switch together. The preview renderer clicks #th buttons.
  const themeButtons = [...document.querySelectorAll("#th button[data-v]")];
  function setTheme(value) {
    root.dataset.theme = value;
    for (const app of apps) app.dataset.th = value;
    for (const button of themeButtons) button.setAttribute("aria-pressed", String(button.dataset.v === value));
  }
  for (const button of themeButtons) button.addEventListener("click", () => setTheme(button.dataset.v));
  setTheme(root.dataset.theme || "light");

  // Narrow sidebar drawer.
  document.addEventListener("click", (event) => {
    const toggle = event.target.closest("[data-drawer]");
    if (!toggle) return;
    const app = toggle.closest(".app");
    const open = app.classList.toggle("drawer-open");
    toggle.setAttribute("aria-expanded", String(open));
  });
  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    const open = document.querySelector(".app.drawer-open");
    if (!open) return;
    open.classList.remove("drawer-open");
    const trigger = open.querySelector("[data-drawer]");
    if (trigger) {
      trigger.setAttribute("aria-expanded", "false");
      trigger.focus();
    }
  });

  // Replays. Each timeline owns its frame set; pair panes share one timeline.
  let globalReduce = false;
  const replays = [];
  for (const el of document.querySelectorAll("[data-cx-replay]")) {
    const dataEl = el.querySelector("script.cx-data");
    if (!dataEl) continue;
    const data = JSON.parse(dataEl.textContent);
    const screens = [...el.querySelectorAll("[data-cx-screen]")];
    const ticks = [...el.querySelectorAll("[data-cx-tick]")];
    const range = el.querySelector("[data-cx-range]");
    const pill = el.querySelector("[data-cx-pill]");
    const text = el.querySelector("[data-cx-text]");
    const play = el.querySelector("[data-cx-play]");
    const prev = el.querySelector("[data-cx-prev]");
    const next = el.querySelector("[data-cx-next]");
    const playLabel = play ? play.textContent.trim() : "";
    const last = data.length - 1;
    let frame = Number(el.dataset.start || 0);
    let timer = null;
    let playing = false;

    function paint(index) {
      frame = Math.max(0, Math.min(last, index));
      for (const screen of screens) screen.hidden = Number(screen.dataset.frame) !== frame;
      for (const tick of ticks) tick.classList.toggle("on", Number(tick.dataset.cxTick) === frame);
      const current = data[frame];
      if (pill) { pill.className = "cx-pill " + current.tone; pill.textContent = current.label; }
      if (text) text.innerHTML = current.html;
      if (range) {
        range.value = String(frame);
        range.setAttribute("aria-valuetext", current.valuetext || current.html.replace(/<[^>]+>/g, ""));
        range.style.setProperty("--cx-progress", last ? (frame / last) * 100 + "%" : "0%");
      }
    }
    function stop() {
      playing = false;
      if (timer) { clearInterval(timer); timer = null; }
      if (play) play.textContent = playLabel;
    }
    function reduced() {
      return globalReduce || el.closest('[data-cx-reduce="true"]') !== null;
    }
    function applyReduce() {
      const on = reduced();
      el.dataset.reduce = String(on);
      if (on) stop();
    }
    function start() {
      if (reduced()) return;
      stop();
      playing = true;
      if (play) play.textContent = "Pause";
      paint(0);
      timer = setInterval(() => {
        if (frame >= last) { stop(); return; }
        paint(frame + 1);
      }, 500);
    }
    if (play) play.addEventListener("click", () => { if (playing) stop(); else start(); });
    if (prev) prev.addEventListener("click", () => { stop(); paint(frame - 1); });
    if (next) next.addEventListener("click", () => { stop(); paint(frame + 1); });
    if (range) range.addEventListener("input", () => { stop(); paint(Number(range.value)); });
    paint(Number(el.dataset.start || 0));
    replays.push({ el, applyReduce });
  }

  // Reduce motion: replaces playback with frame steps; the paired panes still move together.
  const reduceBox = document.querySelector("#reduce");
  function applyAllReduce() {
    root.classList.toggle("still", globalReduce);
    for (const replay of replays) replay.applyReduce();
  }
  if (reduceBox) {
    reduceBox.checked = false;
    reduceBox.addEventListener("change", () => { globalReduce = reduceBox.checked; applyAllReduce(); });
  }
  applyAllReduce();

  // Decisions. Choosing confirms in place; focus stays on the chosen control and the result is announced.
  const choiceCopy = {
    blank: { tone: "done", label: "Rule saved", text: "While #42 loads, the panel stays blank. Future changes must do the same.", link: ["#cx-outcomes", "What this saves"] },
    labelled: { tone: "done", label: "Rule saved", text: "While #42 loads, #41 stays visible with its own label. Future changes must keep that.", link: ["#cx-decided", "See the saved rule"] },
    both: { tone: "done", label: "Both valid", text: "Both fixes stay valid. Either loading behavior is fine for future changes.", link: ["#cx-outcomes", "What this saves"] },
    later: { tone: "waiting", label: "Still open", text: "No rule saved. The question stays open; I’ll ask again when you’re ready.", link: ["#cx-outcomes", "What this saves"] },
    dismiss: { tone: "preview", label: "Dismissed", text: "No rule was recorded. The question is closed; the finding and repair stay open.", link: ["#cx-outcomes", "What this saves"] },
  };
  for (const card of document.querySelectorAll("[data-cx-decisions]")) {
    const status = card.querySelector("[data-cx-saved]");
    const buttons = [...card.querySelectorAll("[data-cx-choice]")];
    for (const button of buttons) {
      button.addEventListener("click", () => {
        if (button.disabled) return;
        const kind = button.dataset.cxChoice;
        const copy = choiceCopy[kind];
        if (!copy) return;
        for (const other of buttons) {
          if (other === button) {
            other.setAttribute("aria-pressed", "true");
            if (kind === "blank" || kind === "labelled") other.textContent = "Chosen";
          } else {
            other.disabled = true;
            other.setAttribute("aria-pressed", "false");
          }
        }
        if (kind === "blank" || kind === "labelled") {
          const option = button.closest(".cx-choice");
          if (option) option.classList.add("chosen");
        }
        if (status) {
          status.replaceChildren();
          const pill = document.createElement("span");
          pill.className = "cx-pill " + copy.tone;
          pill.textContent = copy.label;
          const message = document.createElement("p");
          message.textContent = copy.text;
          const link = document.createElement("a");
          link.href = copy.link[0];
          link.textContent = copy.link[1];
          status.append(pill, message, link);
          status.hidden = false;
        }
      });
    }
  }

  // TOC highlight follows the section on screen.
  const toc = document.querySelector(".toc");
  const links = toc ? [...toc.querySelectorAll('a[href^="#"]')] : [];
  const sections = [...document.querySelectorAll("main > section[id]")];
  if (toc && sections.length && "IntersectionObserver" in window) {
    const seen = new Map();
    const pick = () => {
      let current = null;
      for (const section of sections) if (seen.get(section.id)) current = section.id;
      if (current) for (const link of links) link.setAttribute("aria-current", String(link.hash === "#" + current));
    };
    const observer = new IntersectionObserver((entries) => {
      for (const entry of entries) seen.set(entry.target.id, entry.isIntersecting);
      pick();
    }, { rootMargin: "-15% 0px -70% 0px" });
    for (const section of sections) observer.observe(section);
  }
})();
