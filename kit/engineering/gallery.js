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
