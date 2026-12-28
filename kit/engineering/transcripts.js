(() => {
  const frame = () => document.getElementById(location.hash.slice(1));
  document.addEventListener("keydown", event => {
    if (event.key !== "Escape" || event.defaultPrevented || event.isComposing) return;
    const back = frame()?.querySelector(".transcript-parent a");
    if (back && frame().contains(event.target)) back.click();
  });
  window.addEventListener("hashchange", event => {
    const current = frame();
    const previous = new URL(event.oldURL).hash;
    const opener = [...(current?.querySelectorAll(".transcript-calls a") ?? [])].find(a => a.hash === previous);
    const back = current?.querySelector(".transcript-parent a");
    if (opener) opener.focus({preventScroll: true});
    else if (back) back.focus({preventScroll: true});
  });
})();
