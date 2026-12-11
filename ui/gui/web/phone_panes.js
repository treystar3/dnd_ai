"use strict";

const paneSheet = document.getElementById("pane-sheet");
const paneBody = document.getElementById("panes");
const paneChoices = document.getElementById("pane-choices");
const paneNames = new Map([...GAME_PANES, ["Book", "#book"], ["Rumors", "#rumors"]].map(([label, cmd]) => [cmd, label]));
const paneAliases = new Map();
for (const [cmd, aliases] of Object.entries({
  "#character": "system sys", "#inventory": "inv i", "#journal": "j", "#exits": "where places",
  "#gear": "equipment worn", "#quests": "quest jobs", "#board": "contracts",
  "#arc": "story trail clues", "#home": "house property homes", "#shop": "store wares buy",
  "#stash": "box itembox", "#book": "spellbook loadout", "#dungeon": "floors"
})) {
  for (const alias of aliases.split(" ")) paneAliases.set("#" + alias, cmd);
}
const panes = new Map();
let selectedPane = null, drawnPane = null, freshPanes = {}, mainPrompt = false;
let resumePane = null, pendingPrompt = null, inputAfterClose = false;

function paneKey(cmd) {
  const key = cmd.trim().toLowerCase();
  return paneAliases.get(key) || key;
}

function pane(events) {
  if (events.length) panes.set(paneKey(events[0].cmd), events);
}

function paneCurrent() {
  const source = drawnPane?.[0];
  return Boolean(source && Number.isInteger(source.version) && freshPanes[source.cmd] === source.version);
}

function applyShopState() {
  const canRequest = mainPrompt && Boolean(ready) && !sending;
  for (const button of paneChoices.children) button.disabled = !canRequest && !panes.has(button.dataset.cmd);
  for (const button of paneBody.querySelectorAll(".shopbtn")) {
    button.disabled = !canRequest || !paneCurrent() || !button.dataset.ok;
  }
}

function runCommand(command, origin) {
  if (!origin?.isConnected || !paneBody.contains(origin) || !paneCurrent() || !mainPrompt || sending) return;
  const source = drawnPane[0];
  pendingPrompt = control.prompt;
  sendInput(command, {cmd: source.cmd, version: source.version});
}

function rememberPane() {
  const active = document.activeElement;
  return {scope, selected: selectedPane, pendingPrompt, top: paneSheet.querySelector(".sheet-body").scrollTop,
    cards: Array.from(paneBody.querySelectorAll("[data-card][open]"), node => node.dataset.card),
    card: active?.closest("[data-card]")?.dataset.card, search: active?.matches("input[type=search]"),
    entry: active?.dataset.entry, mapFocus: active?.dataset.mapKey,
    mapSelection: paneBody.querySelector(".mapinfo")?.dataset.selection, draft: active?.dataset.draft,
    drafts: new Map(Array.from(paneBody.querySelectorAll("[data-draft]"), input => [input.dataset.draft, input.value])),
    caret: active?.matches("input") ? [active.selectionStart, active.selectionEnd] : null};
}

function restorePane(state) {
  if (!state || state.scope !== scope || state.selected !== selectedPane) return;
  let focus;
  for (const card of paneBody.querySelectorAll("[data-card]")) {
    card.open = state.cards.includes(card.dataset.card);
    if (card.dataset.card === state.card) focus = card.querySelector("summary");
  }
  for (const input of paneBody.querySelectorAll("[data-draft]")) {
    if (state.drafts.has(input.dataset.draft)) input.value = state.drafts.get(input.dataset.draft);
    if (input.dataset.draft === state.draft) focus = input;
  }
  for (const node of paneBody.querySelectorAll("[data-map-key]")) {
    if (node.dataset.mapKey === state.mapSelection) node.dispatchEvent(new MouseEvent("click", {bubbles: true}));
    if (node.dataset.mapKey === state.mapFocus) focus = node;
  }
  if (state.entry) focus = Array.from(paneBody.querySelectorAll("[data-entry]")).find(node => node.dataset.entry === state.entry);
  if (state.search) focus = paneBody.querySelector("input[type=search]");
  focus?.focus({preventScroll: true});
  if (state.caret && focus?.matches("input")) focus.setSelectionRange(...state.caret);
  paneSheet.querySelector(".sheet-body").scrollTop = state.top;
}

function touchDetails() {
  for (const row of paneBody.querySelectorAll("[data-tip]")) {
    const lines = tipMap[row.dataset.tip], info = row.querySelector(".info");
    if (!lines?.length || !info) continue;
    const card = element("details"), summary = element("summary");
    card.dataset.card = row.dataset.tip;
    summary.append(...Array.from(info.childNodes));
    card.appendChild(summary);
    cardLines(card, lines);
    // (c296) Reveal a comparison opened by the player without scrolling when a saved card is restored.
    if (selectedPane === "#gear") summary.addEventListener("click", () => {
      if (!card.open) requestAnimationFrame(() => {
        if (!card.open) return;
        if (card.offsetHeight > paneSheet.querySelector(".sheet-body").clientHeight) {
          card.querySelector(".card-line").scrollIntoView({block: "start"});
        } else card.scrollIntoView({block: "nearest"});
      });
    });
    info.appendChild(card);
  }
}

function drawPane() {
  const events = selectedPane && panes.get(selectedPane);
  $("pane-title").textContent = paneNames.get(selectedPane) || $("pane-open").textContent;
  paneChoices.hidden = Boolean(selectedPane);
  $("pane-tools").hidden = !selectedPane;
  $("pane-status").hidden = !selectedPane || Boolean(events);
  const source = events?.[0], last = drawnPane?.[0];
  const sameVersion = Number.isInteger(source?.version) && source.version === last?.version && source.cmd === last.cmd;
  if (events !== drawnPane && !sameVersion) {
    const previous = drawnPane && events && paneKey(drawnPane[0].cmd) === selectedPane ? rememberPane() : null;
    drawnPane = events;
    paneBody.replaceChildren();
    for (const key of Object.keys(tipMap)) delete tipMap[key];
    if (events) {
      const panel = events.find(e => e.k === "panel");
      if (panel?.name === "character") characterPane(paneBody, panel.data, events);
      else {
        const render = gamePaneRenderers.get(panel?.name);
        if (render) render(panel.data, paneBody, {carriedFirst: true});
        if (!render || panel.name === "shop" || panel.name === "gear") {
          const words = events.filter(e => e.k === "text").map(e => e.text).join("").trim();
          if (words) paneBody.appendChild(element("p", words));
        }
        touchDetails();
      }
    }
    if (previous) restorePane(previous);
    else paneSheet.querySelector(".sheet-body").scrollTop = 0;
  }
  applyShopState();
}

function choosePane(cmd, request = true) {
  selectedPane = cmd;
  pendingPrompt = null;
  drawPane();
  // (c141) Browsing old information cannot spend a later prompt, even if opening the Board would create postings.
  if (cmd && request && mainPrompt && ready && !sending && !paneCurrent()) {
    pendingPrompt = control.prompt;
    sendInput(cmd);
  }
}

for (const [cmd, label] of paneNames) {
  const button = el("button", "", label);
  button.type = "button";
  button.dataset.cmd = cmd;
  button.onclick = () => {
    choosePane(cmd);
    $("pane-back").focus({preventScroll: true});
  };
  paneChoices.appendChild(button);
}

document.getElementById("pane-open").onclick = () => {
  inputAfterClose = false;
  paneSheet.showModal();
  choosePane(null);
};
document.getElementById("pane-back").onclick = () => {
  const last = selectedPane;
  choosePane(null);
  Array.from(paneChoices.children).find(b => b.dataset.cmd === last)?.focus({preventScroll: true});
};
document.getElementById("pane-close").onclick = () => paneSheet.close();
paneSheet.addEventListener("close", () => {
  if (paneSheet.open) return;
  pendingPrompt = null;
  if (!$("game").hidden) {
    const target = inputAfterClose && !$("line").disabled ? $("line") : $("pane-open");
    target.focus({preventScroll: true});
  }
  inputAfterClose = false;
});
paneSheet.addEventListener("click", event => {
  if (event.target !== paneSheet) return;
  const r = paneSheet.getBoundingClientRect();
  if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) paneSheet.close();
});

function parkPanes() {
  if (paneSheet.open) {
    resumePane = rememberPane();
    paneSheet.close();
  }
  freshPanes = {};
  pendingPrompt = null;
  inputAfterClose = mainPrompt = false;
  selectedPane = drawnPane = null;
  panes.clear();
  paneBody.replaceChildren();
  for (const key of Object.keys(tipMap)) delete tipMap[key];
}

function forgetPanes() {
  parkPanes();
  resumePane = mapView = null;
  journalQuery = "";
  journalOpen.clear();
}

function updatePanes(view) {
  freshPanes = view.fresh_panes || {};
  mainPrompt = Boolean(view.prompt?.main && control?.prompt != null);
  if (resumePane?.scope === scope) {
    const state = resumePane;
    resumePane = null;
    paneSheet.showModal();
    choosePane(state.selected, false);
    pendingPrompt = state.pendingPrompt;
    restorePane(state);
  }
  if (!paneSheet.open) return;
  drawPane();
  // (c141) A new question or fight belongs in the story when the action did not redraw this pane.
  if (pendingPrompt != null && control.prompt != null && view.prompt && (!mainPrompt || pendingPrompt !== control.prompt)) {
    pendingPrompt = null;
    if (!mainPrompt || !paneCurrent()) {
      inputAfterClose = true;
      paneSheet.close();
    }
  }
}
