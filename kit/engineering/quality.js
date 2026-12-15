(() => {
  const visible = () => document.querySelector("main > section:not([hidden])");
  let caller, previous, focused;
  const parentDraft = document.querySelector("#chat-live .composer-box textarea");
  for (const context of document.querySelectorAll(".worker-context")) {
    const draft = context.parentElement.querySelector("textarea");
    context.querySelector("button").onclick = () => { context.hidden = true; draft.focus(); };
    draft.addEventListener("input", () => { if (parentDraft) parentDraft.value = draft.value; });
  }
  for (const link of document.querySelectorAll('.app a[href="#chat-chief-context"], .app a[href="#chat-side-context"]')) link.onclick = () => {
    const context = document.querySelector(link.hash + " .worker-context");
    if (!context) return;
    context.hidden = false;
    if (parentDraft) context.parentElement.querySelector("textarea").value = parentDraft.value;
  };
  for (const link of document.querySelectorAll(".collapse")) link.onclick = () => { previous = link; };
  for (const expand of document.querySelectorAll('.slim a[aria-label="Expand sidebar"]')) expand.onclick = event => {
    if (!previous) return;
    event.preventDefault();
    location.hash = previous.closest("section").id;
  };
  for (const exit of document.querySelectorAll(".exit-focus")) exit.onclick = event => {
    if (!focused) return;
    event.preventDefault();
    location.hash = focused.id;
  };
  for (const select of document.querySelectorAll("[data-scope]")) {
    select.onchange = () => location.hash = select.value;
  }
  for (const dialog of document.querySelectorAll(".quality-dialog")) {
    const input = dialog.querySelector("input");
    const matches = dialog.querySelector(".matches");
    const results = [...matches.querySelectorAll(".line")];
    const filter = () => {
      const query = input.value.trim().toLowerCase();
      for (const row of results) row.hidden = !row.textContent.toLowerCase().includes(query);
      for (const header of matches.querySelectorAll("h3")) {
        let next = header.nextElementSibling;
        while (next?.hidden && next.matches(".line")) next = next.nextElementSibling;
        header.hidden = !next?.matches(".line");
      }
      matches.querySelector("h3").textContent = query ? "Chats" : "Recent chats";
      dialog.querySelector("[role=status]").hidden = results.some(row => !row.hidden);
    };
    input.oninput = filter;
    input.onkeydown = event => {
      if (event.key === "Enter") results.find(row => !row.hidden)?.querySelector("a").click();
    };
    filter();
    dialog.querySelector(".close-search").onclick = event => {
      if (!caller) return;
      event.preventDefault();
      location.hash = caller.closest("section").id;
    };
  }
  document.addEventListener("click", event => {
    const link = event.target.closest('.app a[href="#search-chats"]');
    if (link && !link.closest(".quality-dialog")) caller = link;
  });
  window.addEventListener("hashchange", () => {
    const frame = visible();
    if (frame.querySelector(".worker-context")) frame.querySelector("textarea").focus({preventScroll:true});
    if (frame.id === "chat-focus") frame.querySelector(".exit-focus").focus({preventScroll:true});
    if (previous && frame.contains(previous)) {
      previous.focus({preventScroll:true});
      previous = null;
    }
    if (caller && frame.contains(caller)) {
      caller.focus({preventScroll:true});
      caller = null;
    }
    frame.querySelector(".quality-dialog input")?.focus({preventScroll:true});
  });
  for (const stage of document.querySelectorAll(".panel-stage")) {
    const pane = stage.querySelector(".quality-pane");
    const separator = pane.querySelector("[role=separator]");
    const toggle = stage.querySelector(".pane-toggle");
    const maximize = stage.querySelector("[data-max]");
    const close = stage.querySelector("[data-dismiss]");
    let preferred = 360;
    function resize() {
      const available = stage.clientWidth;
      if (!available) return;
      const overlay = stage.closest(".app").clientWidth <= 860;
      const max = overlay ? available : Math.max(0, available - 368);
      const min = Math.min(max, 300);
      const width = available < 520 ? available : Math.min(max, Math.max(min,preferred));
      stage.style.setProperty("--extent", width + "px");
      for (const [name,value] of Object.entries({min,max,now:width})) separator.setAttribute("aria-value" + name, String(value));
      pane.querySelector("output").value = (stage.dataset.state === "full" ? available : width) + " px";
    }
    function setState(state, focus = true) {
      stage.dataset.state = state;
      pane.inert = state === "closed";
      toggle.setAttribute("aria-expanded", String(!pane.inert));
      maximize.textContent = state === "full" ? "Restore" : "Maximize";
      resize();
      if (focus) (pane.inert ? toggle : close).focus({preventScroll:true});
    }
    new ResizeObserver(resize).observe(stage);
    setState(stage.dataset.state, false);
    toggle.onclick = () => setState(pane.inert ? "open" : "closed");
    close.onclick = () => setState("closed");
    maximize.onclick = () => setState(stage.dataset.state === "full" ? "open" : "full");
    separator.onpointerdown = event => {
      separator.setPointerCapture(event.pointerId);
      stage.dataset.dragging = "";
    };
    separator.onpointermove = event => {
      if (!separator.hasPointerCapture(event.pointerId)) return;
      preferred = Math.round(stage.getBoundingClientRect().right - event.clientX);
      resize();
    };
    separator.onlostpointercapture = () => delete stage.dataset.dragging;
    separator.onkeydown = event => {
      if (!["ArrowLeft","ArrowRight"].includes(event.key)) return;
      event.preventDefault();
      preferred = Number(separator.getAttribute("aria-valuenow")) + (event.key === "ArrowLeft" ? 1 : -1) * (event.shiftKey ? 48 : 8);
      resize();
    };
    separator.ondblclick = pane.querySelector("[data-reset]").onclick = () => { preferred = 360; resize(); };
  }
  document.addEventListener("keydown", event => {
    const frame = visible();
    if (event.defaultPrevented || !frame || frame.querySelector("dialog[open],:popover-open,.drawer-open")) return;
    if ((event.metaKey || event.ctrlKey) && event.altKey && event.key.toLowerCase() === "f" && frame.querySelector(".composer")) {
      event.preventDefault();
      if (frame.id === "chat-focus") frame.querySelector(".exit-focus").click();
      else { focused = frame; location.hash = "chat-focus"; }
      return;
    }
    if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
      const open = frame.querySelector('.app a[href="#search-chats"]:not(.quality-dialog *)');
      if (open) {
        event.preventDefault();
        caller = frame.contains(document.activeElement) ? document.activeElement : open;
        location.hash = "search-chats";
      }
    }
    if (event.key === "Escape") {
      frame.querySelector('.quality-dialog .close-search, .panel-stage:not([data-state=closed]) [data-dismiss]')?.click();
      frame.querySelector(".request[open] summary")?.click();
    }
  });
})();
