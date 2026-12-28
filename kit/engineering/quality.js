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
  for (const dialog of document.querySelectorAll(".quality-dialog:not(.prompt-history)")) {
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

for (const tablist of document.querySelectorAll('.crew-panel [role="tablist"]')) {
  const tabs = [...tablist.children], panel = tablist.nextElementSibling;
  const select = index => {
    tabs.forEach((tab, i) => {
      tab.tabIndex = i === index ? 0 : -1;
      tab.setAttribute("aria-selected", String(i === index));
      panel.children[i].hidden = i !== index;
    });
    panel.setAttribute("aria-labelledby", tabs[index].id);
    tabs[index].focus();
  };
  tabs.forEach((tab, i) => {
    tab.onclick = () => select(i);
    tab.onkeydown = event => {
      const target = {ArrowRight:(i+1)%tabs.length, ArrowLeft:(i+tabs.length-1)%tabs.length, Home:0, End:tabs.length-1}[event.key];
      if (target != null) { event.preventDefault(); select(target); }
    };
  });
}
for (const rail of document.querySelectorAll(".triage-list")) {
  const input = rail.querySelector("input"), rows = rail.querySelector(".triage-rows");
  const filter = (value, state) => {
    for (const peer of document.querySelectorAll('.triage-list[data-queue="' + rail.dataset.queue + '"]')) {
      peer.querySelector("input").value = value;
      for (const button of peer.querySelectorAll("button")) button.setAttribute("aria-pressed", String(button.textContent === state));
      for (const item of peer.querySelectorAll("a")) {
        item.hidden = !["All", "Open"].includes(state) || !item.textContent.toLowerCase().includes(value.trim().toLowerCase());
      }
      const empty = !peer.querySelector("a:not([hidden])");
      peer.querySelector("p").hidden = !empty;
      const detail = peer.nextElementSibling;
      if (detail) detail.hidden = empty || !!peer.querySelector("a[aria-current=true][hidden]");
    }
  };
  input.oninput = () => filter(input.value, rail.querySelector("[aria-pressed=true]").textContent);
  for (const button of rail.querySelectorAll("button")) button.onclick = () => filter(input.value, button.textContent);
  rows.onclick = () => {
    for (const peer of document.querySelectorAll('.triage-list[data-queue="' + rail.dataset.queue + '"] .triage-rows')) peer.scrollTop = rows.scrollTop;
  };
}

for (const tabs of document.querySelectorAll('.filetabs [role="tablist"]')) {
  tabs.onkeydown = event => {
    const list = [...tabs.children], i = list.indexOf(event.target);
    const index = { ArrowLeft:(i + list.length - 1)%list.length, ArrowRight:(i + 1)%list.length, Home:0, End:list.length-1 }[event.key];
    if (index == null) return;
    event.preventDefault();
    list.forEach((tab, j) => { tab.tabIndex = j === index ? 0 : -1; });
    list[index].focus();
  };
}

for (const slider of document.querySelectorAll(".dense-prompts input")) {
  slider.oninput = () => {
    const rail = slider.parentElement;
    const index = slider.valueAsNumber;
    const label = (index + 1) + " of 5000 · Remember notifications";
    rail.style.setProperty("--position", (100 * index / Number(slider.max)) + "%");
    rail.querySelector("output").textContent = label;
    slider.setAttribute("aria-valuetext", label);
  };
}

for (const menu of document.querySelectorAll(".thread-menu [role=menu]")) {
  const details = menu.closest("details");
  const trigger = details.querySelector("summary");
  details.addEventListener("toggle", () => {
    if (details.open && !details.closest("section").hidden) menu.focus({preventScroll:true});
  });
  menu.addEventListener("keydown", event => {
    if (event.key !== "Escape" && event.key !== "Tab") return;
    if (event.key === "Escape") event.preventDefault();
    details.open = false;
    trigger.focus({preventScroll:true});
  });
}
