"use strict";

(() => {
  // (f961) Touch readers can inspect a tooltip without committing the choice underneath it.
  const detail = el("dialog");
  detail.id = "travel-detail";
  detail.setAttribute("aria-label", "Details");
  document.body.append(detail);
  document.addEventListener("click", event => {
    if (!window.meraviaTouch?.compact || event.target.closest("button, input, summary, a")) return;
    const target = event.target.closest("[data-hit], [data-tip]");
    if (!target) return;
    const hit = hitsMap[target.dataset.hit];
    const lines = hit ? hitLines(hit) : tipMap[target.dataset.tip];
    if (!lines?.length) return;
    const done = el("button", "", "Close");
    done.id = "travel-done";
    done.onclick = () => detail.close();
    detail.replaceChildren(done);
    for (const [kind, text] of lines) detail.append(el("div", "tl " + kind, text));
    detail.showModal();
  });

  let shown, expanded;
  window.travelCards = data => {
    if (shown !== data) {
      shown = data;
      expanded = new Set();
    }
    const grid = $("crcard").querySelector(".cr-cards");
    if (grid) {
      $("crcard").querySelector(".cr-hint").textContent =
        "Tap a card to choose · open Details to read more · or type what you want";
      for (const card of grid.querySelectorAll(":scope > .cr-ab")) {
        card.setAttribute("aria-pressed", card.classList.contains("on"));
        if (!card.title) continue;
        const item = el("div", "travel-choice"), more = el("details");
        const name = card.querySelector(".nm").textContent;
        more.append(el("summary", "", "Details"), el("div", "", card.title));
        more.open = expanded.has(name);
        const here = expanded;
        more.ontoggle = () => more.open ? here.add(name) : here.delete(name);
        card.replaceWith(item);
        item.append(card, more);
      }
    }
    $("crcard").querySelectorAll(".cr-attrs .step").forEach(step => {
      const value = step.nextElementSibling.classList.contains("val") ? step.nextElementSibling : step.previousElementSibling;
      const name = value.previousElementSibling.previousElementSibling.querySelector(".lb").textContent;
      step.setAttribute("aria-label", (step.textContent === "+" ? "Increase " : "Decrease ") + name);
    });
  };
  window.meraviaTouch?.creation();
})();
