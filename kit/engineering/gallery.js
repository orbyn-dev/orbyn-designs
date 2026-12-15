(() => {
  const root = document.documentElement;
  const frames = [...document.querySelectorAll("main > section")];
  const picker = document.querySelector("#frame");
  const theme = document.querySelector("#theme");
  const reduce = document.querySelector("#reduce");
  const replay = document.querySelector("#replay");
  const rail = document.querySelector(".toc");
  const links = [...rail.querySelectorAll("a")];
  let current;
  function display() {
    const id = location.hash.slice(1);
    const match = frames.find(frame => frame.id === id);
    if (!match && id && document.body.dataset.subset) {
      location.replace("engineer-designs.html#" + encodeURIComponent(id));
      return;
    }
    current = match || frames[0];
    for (const frame of frames) frame.hidden = frame !== current;
    picker.value = current.id;
    for (const link of links) link.setAttribute("aria-current", String(link.hash === "#" + current.id));
    const active = rail.querySelector('[aria-current="true"]');
    if (active) rail.scrollTop = active.offsetTop - rail.clientHeight / 2;
    document.title = current.querySelector("h2").textContent + " · Orbyn Engineering";
    window.scrollTo(0, 0);
  }
  picker.onchange = () => { location.hash = picker.value; };
  theme.onchange = () => {
    root.dataset.theme = theme.value;
    for (const app of document.querySelectorAll(".app")) app.dataset.th = theme.value;
  };
  reduce.onchange = () => root.classList.toggle("still", reduce.checked);
  replay.onclick = () => {
    for (const animation of current.getAnimations({subtree: true})) {
      animation.currentTime = 0;
      animation.play();
    }
  };
  document.addEventListener("visibilitychange", () => {
    root.classList.toggle("paused", document.hidden);
  });
  const menu = document.querySelector(".thread-menu");
  const activity = document.querySelector(".thread-activity");
  if (menu && activity) {
    const tabs = activity.querySelectorAll("[data-view]");
    function select(view) {
      for (const tab of tabs) tab.setAttribute("aria-pressed", String(tab.dataset.view === view || (view === "side" && tab.dataset.view === "linked")));
      for (const pane of activity.querySelectorAll("[data-content]")) pane.hidden = pane.dataset.content !== view;
    }
    menu.querySelector("[data-thread-details]").onclick = () => {
      menu.open = false;
      activity.hidden = false;
      select("details");
      activity.querySelector('[data-view="details"]').focus();
    };
    for (const tab of tabs) tab.onclick = () => select(tab.dataset.view);
    const linked = activity.querySelector("[data-side-link]");
    function openSideChat() {
      activity.querySelector("[data-empty-family]").hidden = true;
      linked.hidden = false;
      select("side");
      activity.querySelector("textarea").focus();
    }
    activity.querySelector("[data-side-chat]").onclick = openSideChat;
    linked.querySelector("button").onclick = openSideChat;
    const close = () => {
      menu.open = false;
      activity.hidden = true;
      menu.querySelector("summary").focus();
    };
    activity.querySelector("[data-close-activity]").onclick = close;
    document.addEventListener("keydown", event => {
      if (event.key === "Escape" && current.contains(menu) && (menu.open || !activity.hidden)) close();
    });
  }
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) entry.target.classList.toggle("paused", !entry.isIntersecting);
  });
  document.querySelectorAll(".face, .boot").forEach(el => observer.observe(el));
  document.addEventListener("click", event => {
    const toggle = event.target.closest("[data-drawer]");
    if (toggle) {
      const app = toggle.closest(".app");
      const open = app.classList.toggle("drawer-open");
      toggle.setAttribute("aria-expanded", String(open));
    }
  });
  document.addEventListener("keydown", event => {
    if (event.key === "Escape") current.querySelector(".drawer-open [data-drawer]")?.click();
  });
  window.addEventListener("hashchange", display);
  display();
})();
