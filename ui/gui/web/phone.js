"use strict";

const $ = (id) => document.getElementById(id);
const reading = $("reading");
const fragment = new URLSearchParams(location.hash.slice(1));
let invitation = fragment.get("invite");
const invitedHost = fragment.get("host");
fragment.delete("invite");
if (location.hash) history.replaceState(null, "", location.pathname);

let identity, tab, control, ready, cursor, resumeFrom, anchor, scope;
let revision = 0, waiting = false, sending = false, busy = false;
let series = Promise.resolve(), timer;
let paneGroup = [], battle = null, hitLimit;
const panes = new Map();
const fightSheet = $("fight");
let unread = null;
let fightOrigin;

function readTo(node) {
  const frame = reading.getBoundingClientRect(), block = node.getBoundingClientRect();
  // (c141) A long passage starts at its first line, even with cached panes further down.
  reading.scrollTop += Math.min(block.top - frame.top, Math.max(0, block.bottom - frame.bottom));
}

function clearUnread() {
  unread = null;
  $("more").hidden = true;
}

function latestPassage() {
  let first = $("story").lastElementChild;
  while (first?.previousElementSibling && first.previousElementSibling.dataset.passage === first.dataset.passage) {
    first = first.previousElementSibling;
  }
  return first;
}

function unreadDirection() {
  const above = unread.getBoundingClientRect().bottom <= reading.getBoundingClientRect().top;
  const label = above ? "Story" : "New text below";
  $("more").textContent = above ? "↑" : "↓";
  $("more").title = label;
  $("more").setAttribute("aria-label", label);
}

function markUnread(node) {
  unread = node;
  $("more").hidden = !node;
  if (node) unreadDirection();
}

$("more").onclick = () => {
  const node = latestPassage();
  clearUnread();
  if (node) readTo(node);
  reading.focus({preventScroll: true});
};
reading.addEventListener("scroll", () => {
  if (!unread?.isConnected || fightSheet.open) return;
  const block = unread.getBoundingClientRect(), frame = reading.getBoundingClientRect();
  if (block.top < frame.bottom && block.bottom > frame.top) clearUnread();
  else unreadDirection();
});

function sizeViewport() {
  const viewport = window.visualViewport;
  if (!viewport) return;
  const style = document.documentElement.style;
  if (viewport.scale !== 1) {
    style.removeProperty("--view-height");
    style.removeProperty("--view-top");
    return;
  }
  style.setProperty("--view-height", viewport.height + "px");
  style.setProperty("--view-top", viewport.offsetTop + "px");
}
window.visualViewport?.addEventListener("resize", sizeViewport);
window.visualViewport?.addEventListener("scroll", sizeViewport);
sizeViewport();

function base64url(buffer) {
  return btoa(String.fromCharCode(...new Uint8Array(buffer))).replaceAll("+", "-").replaceAll("/", "_").replace(/=+$/, "");
}

function database() {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open("meravia-phone", 1);
    request.onupgradeneeded = () => request.result.createObjectStore("pairing");
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

async function pairedKey() {
  const db = await database();
  function transact(mode, work) {
    return new Promise((resolve, reject) => {
      const tx = db.transaction("pairing", mode);
      const request = work(tx.objectStore("pairing"));
      tx.oncomplete = () => resolve(request.result);
      tx.onabort = () => reject(tx.error || request.error);
    });
  }
  try {
    let saved = await transact("readonly", (store) => store.get("device"));
    if (!saved && invitation && invitedHost) {
      const pair = await crypto.subtle.generateKey({ name: "ECDSA", namedCurve: "P-256" }, false, ["sign", "verify"]);
      const {crv, kty, x, y} = await crypto.subtle.exportKey("jwk", pair.publicKey);
      const pub = {crv, kty, x, y};
      const id = base64url(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(JSON.stringify(pub))));
      const candidate = {host: invitedHost, pub, id, key: pair.privateKey};
      try {
        await transact("readwrite", (store) => store.add(candidate, "device"));
        saved = candidate;
      } catch (error) {
        if (error.name !== "ConstraintError") throw error;
        saved = await transact("readonly", (store) => store.get("device"));
      }
    }
    return saved;
  } finally { db.close(); }
}

class Refused extends Error {
  constructor(code, status) { super(code); this.status = status; }
}

async function post(path, body, rev, bearer = tab) {
  const headers = {"Content-Type": "application/json"};
  if (bearer) headers.Authorization = "Bearer " + bearer;
  const abort = new AbortController();
  const deadline = setTimeout(() => abort.abort(), 8000);
  try {
    const response = await fetch(path, {method: "POST", headers, body: JSON.stringify(body), credentials: "omit",
      cache: "no-store", referrerPolicy: "no-referrer", signal: abort.signal});
    const data = await response.json();
    if (rev !== revision) throw new Refused("superseded", 0);
    if (data.host && data.host !== identity.host) throw new Refused("host", 0);
    if (!response.ok) throw new Refused(data.error || "refused", response.status);
    return data;
  } finally { clearTimeout(deadline); }
}

function rememberPosition() {
  if ($("game").hidden) return;
  const top = reading.getBoundingClientRect().top;
  const node = Array.from(reading.querySelectorAll("#story > p, #panes > details, #outcomes:not([hidden])"))
    .find(block => block.getBoundingClientRect().bottom > top);
  anchor = {scope, id: node?.dataset.id, pane: node?.dataset.pane, outcomes: node === $("outcomes"),
    gap: node ? node.getBoundingClientRect().top - top : 0, last: $("story").lastElementChild?.dataset.id,
    unread: Boolean(unread), panes: new Map(Array.from(panes, ([key, panel]) => [key, paneState(panel)]))};
}

function hideGame(message, canClaim = false) {
  rememberPosition();
  if (fightSheet.open) fightSheet.close();
  clearUnread();
  ready = null;
  cursor = null;
  $("game").hidden = true;
  $("connection").hidden = false;
  $("message").textContent = message;
  $("verify").hidden = true;
  $("claim").hidden = !canClaim;
  $("where").textContent = "";
  $("line").disabled = $("send").disabled = true;
  $("feedback").hidden = true;
  $("story").replaceChildren();
  $("status").textContent = "";
  panes.clear();
  paneGroup = [];
  battle = null;
  $("combat-open").hidden = true;
  for (const id of ["panes", "fighters", "hits", "moves", "fight-note", "results"]) $(id).replaceChildren();
}

function element(tag, text) {
  const node = document.createElement(tag);
  if (text != null) node.textContent = String(text);
  return node;
}

function story(id, event, passage) {
  let text = event.text || "";
  if (!text.trim()) return;
  if (event.kind === "narration" || event.kind === "speech") {
    text = text.trim().split(/\n\s*\n/).map(part => part.replace(/[ \t]*\r?\n[ \t]*/g, " ")).join("\n\n");
  }
  const p = element("p");
  p.dataset.id = String(id);
  p.dataset.passage = String(passage ?? id);
  p.className = event.k === "echo" ? "echo" : "passage";
  if (event.kind === "note" || event.kind === "wait") p.classList.add(event.kind);
  let start = 0;
  if (event.k !== "echo") {
    for (const match of text.matchAll(/⟦([^|⟧]+)\|([^⟧]*)⟧/g)) {
      const button = element("button", match[2].replace(/^\((.*)\)$/, "$1"));
      button.type = "button";
      button.className = "hit-figure";
      button.dataset.hit = match[1];
      button.disabled = !battle?.hits.has(match[1]);
      button.setAttribute("aria-haspopup", "dialog");
      p.append(text.slice(start, match.index), button);
      start = match.index + match[0].length;
    }
  }
  p.append(text.slice(start));
  $("story").appendChild(p);
}

function openFight(detail, origin) {
  if (!battle) return;
  if (!fightSheet.open) {
    fightOrigin = {scope, hit: origin?.dataset.hit, row: origin?.closest("p")?.dataset.id};
    fightSheet.showModal();
  }
  if (detail) {
    $("combat-log").open = detail.open = true;
    detail.querySelector("summary").focus({preventScroll: true});
    detail.scrollIntoView({block: "nearest"});
  }
}
$("combat-open").onclick = () => openFight();
$("fight-close").onclick = () => fightSheet.close();
fightSheet.addEventListener("close", () => {
  if (fightSheet.open || !fightOrigin || fightOrigin.scope !== scope || $("game").hidden) return;
  const button = Array.from($("story").querySelectorAll(".hit-figure")).find(b =>
    b.dataset.hit === fightOrigin.hit && b.closest("p").dataset.id === fightOrigin.row);
  (button && !button.disabled ? button : $("combat-open")).focus({preventScroll: true});
  fightOrigin = null;
});
fightSheet.addEventListener("click", event => {
  if (event.target !== fightSheet) return;
  const box = fightSheet.getBoundingClientRect();
  if (event.clientY < box.top || event.clientY > box.bottom || event.clientX < box.left || event.clientX > box.right) fightSheet.close();
});
$("story").addEventListener("click", event => {
  const button = event.target.closest(".hit-figure");
  const detail = button && battle?.hits.get(button.dataset.hit);
  if (detail) openFight(detail, button);
});

function status(event) {
  $("where").textContent = event.place || "";
  const facts = [event.spot, event.when, event.weather];
  for (const [name, label] of [["health", "HP"], ["mana", "MP"], ["stamina", "SP"]]) {
    if (event.vitals?.[name]) facts.push(label + " " + event.vitals[name].join("/"));
  }
  if (event.level != null) facts.push("Level " + event.level);
  if (event.xp) facts.push("XP " + event.xp.join("/"));
  if (event.deals) facts.push("deal waiting");          // (f878) no Shop button here: typed "deal" settles it
  $("status").textContent = [...facts, event.coins].filter(Boolean).join(" · ");
}

const paneLabels = new Set(["name", "label", "title", "text", "line", "description", "summary", "purse", "note", "heading", "reason"]);
function panelText(data, out) {
  if (!data || typeof data !== "object") return;
  for (const [key, value] of Object.entries(data)) {
    if (paneLabels.has(key) && typeof value === "string" && value) out.add(value);
    else if (typeof value === "object") panelText(value, out);
  }
}

function cardLines(card, lines) {
  for (const [kind, words] of lines) {
    const line = element("p", words);
    line.className = "card-line " + (kind === "h" || kind === "dim" ? kind : "");
    card.appendChild(line);
  }
}

function abilityCard(ability) {
  const card = element("details");
  card.appendChild(element("summary", ability.name));
  if (ability.reason) card.appendChild(element("p", ability.reason));
  cardLines(card, (ability.tip || []).filter(([kind, text]) => kind !== "h" || text !== ability.name));
  return card;
}

function characterPane(details, data, events) {
  const text = events.filter(e => e.k === "text").map(e => e.text).join("");
  const parts = text.split(/(@@ATTRIBUTES@@|@@EQUIPMENT@@|@@ABILITIES@@)/);
  for (const marker of ["@@ATTRIBUTES@@", "@@EQUIPMENT@@", "@@ABILITIES@@"]) {
    if (!parts.includes(marker)) parts.push(marker);
  }
  for (const part of parts) {
    if (part === "@@ATTRIBUTES@@") {
      for (const attr of data.attrs || []) {
        const bonus = attr.bonus ? " (" + (attr.bonus > 0 ? "+" : "") + attr.bonus + ")" : "";
        details.appendChild(element("p", attr.label + " " + attr.value + bonus));
      }
      for (const line of data.extra || []) details.appendChild(element("p", line));
      if (data.points) details.appendChild(element("p", data.points + (data.points === 1 ? " point" : " points") + " to spend"));
      for (const choice of data.actions || []) details.appendChild(element("p", choice.label));
      if (data.quarry) {
        const quarry = [data.quarry.label, data.quarry.bearing].filter(Boolean).join(" · ");
        details.appendChild(element("p", quarry || (data.quarry.marked ? "Quarry marked." : "No quarry marked.")));
        if (data.quarry.take_alive) details.appendChild(element("p", "Taking this quarry alive."));
        for (const choice of data.quarry.choices || []) details.appendChild(element("p", choice.label));
      }
    } else if (part === "@@EQUIPMENT@@") {
      for (const item of data.worn || []) details.appendChild(element("p", [item.slot, item.name, item.detail].filter(Boolean).join(" · ")));
    } else if (part === "@@ABILITIES@@") {
      for (const [label, cards] of [["Active abilities", data.abilities], ["Passives", data.passives]]) {
        if (!cards?.length) continue;
        const heading = element("h3", label);
        heading.className = "card-heading";
        details.appendChild(heading);
        for (const card of cards) {
          const item = abilityCard(card);
          item.dataset.card = JSON.stringify([label, card.id || card.name]);
          details.appendChild(item);
        }
      }
    } else if (part.trim()) details.appendChild(element("p", part.trim()));
  }
}

function paneState(panel) {
  const active = document.activeElement;
  return {open: panel.open, cards: new Set(Array.from(panel.querySelectorAll("[data-card][open]"), card => card.dataset.card)),
    focus: panel.contains(active) ? (active.closest("[data-card]")?.dataset.card || "") : null};
}

function pane(events, retained) {
  if (!events.length) return;
  const command = events[0].cmd;
  const previous = panes.get(command);
  const state = previous ? paneState(previous) : retained;
  const details = element("details");
  details.dataset.pane = command;
  details.open = state?.open || false;
  const title = command.replace(/^#/, "");
  details.appendChild(element("summary", title.charAt(0).toUpperCase() + title.slice(1)));
  const character = events.find(event => event.k === "panel" && event.name === "character");
  if (character) {
    characterPane(details, character.data, events);
  } else {
    for (const event of events) {
      if (event.k === "text") details.appendChild(element("p", event.text));
      if (event.k === "panel") {
        const words = new Set();
        panelText(event.data, words);
        for (const word of words) details.appendChild(element("p", word));
      }
    }
  }
  const cards = Array.from(details.querySelectorAll("[data-card]"));
  if (state) for (const card of cards) card.open = state.cards.has(card.dataset.card);
  if (previous) previous.replaceWith(details);
  else $("panes").appendChild(details);
  panes.set(command, details);
  if (state?.focus != null) {
    const target = cards.find(card => card.dataset.card === state.focus) || details;
    target.querySelector("summary").focus({preventScroll: true});
  }
}

function finishFight(ended = true) {
  if (!battle) return;
  battle.ended = ended;
  $("combat-open").textContent = "Last fight";
  $("moves").replaceChildren();
  $("abilities").hidden = true;
}

function rememberInspection() {
  const active = document.activeElement?.closest("#hits details, #moves details");
  return {
    hits: Array.from($("hits").querySelectorAll("details[open]"), card => card.dataset.hit),
    moves: Array.from($("moves").querySelectorAll("details[open]"), card => card.dataset.move),
    log: $("combat-log").open, focus: active?.dataset, top: fightSheet.querySelector(".sheet-body").scrollTop,
  };
}

function restoreInspection(state) {
  $("combat-log").open = state.log;
  for (const id of state.hits) {
    const card = battle?.hits.get(id);
    if (card) card.open = true;
  }
  const moves = Array.from($("moves").children);
  for (const card of moves) card.open = state.moves.includes(card.dataset.move);
  if (state.focus) {
    const card = state.focus.hit ? battle?.hits.get(state.focus.hit) : moves.find(m => m.dataset.move === state.focus.move);
    (card?.querySelector("summary") || $("fight-close")).focus({preventScroll: true});
  }
  fightSheet.querySelector(".sheet-body").scrollTop = state.top;
}

function fight(data, ended = false, omitted = 0) {
  if (!data) return;
  if (!battle || battle.ended) {
    battle = {hits: new Map(), ended: false};
    $("hits").replaceChildren();
    $("moves").replaceChildren();
    $("combat-log").open = false;
  }
  $("combat-open").hidden = false;
  $("combat-open").textContent = "Combat";
  const fighters = $("fighters"), info = [];
  fighters.replaceChildren();
  if (data.round != null) info.push("Round " + data.round);
  if (data.over) info.push(({victory: "Won", defeat: "Lost", fled: "Got away", stalemate: "Broken off"})[data.over] || "Over");
  if (info.length) fighters.appendChild(element("p", info.join(" · ")));
  for (const person of [...(data.enemies || []), ...(data.allies || []), data.you]) {
    if (!person) continue;
    const who = person === data.you ? "You" : person.name;
    const row = element("div", [who, person.where, person.hp != null ? "HP " + person.hp + "/" + person.max_hp : ""].filter(Boolean).join(" · "));
    if (person.max_hp > 0 && person.hp != null) {
      const meter = element("meter");
      meter.max = person.max_hp;
      meter.value = person.hp;
      meter.setAttribute("aria-label", who + " HP");
      row.appendChild(meter);
    }
    fighters.appendChild(row);
  }
  const moves = $("moves");
  const expanded = new Set(Array.from(moves.children).filter(card => card.open).map(card => card.dataset.move));
  const focused = document.activeElement?.closest("#moves details")?.dataset.move;
  const activeMoves = ended || data.over ? [] : data.moves || [];
  moves.replaceChildren(...activeMoves.map(move => {
    const card = abilityCard(move);
    if (move.cost != null && move.resource) {
      const costs = (move.stamina_cost ? move.stamina_cost + " stamina + " : "") + move.cost + " " + move.resource;
      const line = [costs, move.cooldown ? "cooldown " + move.cooldown : "", move.ready ? "Ready" : ""].filter(Boolean).join(" · ");
      const summary = card.querySelector("summary");
      const facts = element("small", line);
      summary.replaceChildren(element("span", move.name), facts);
    }
    card.dataset.move = move.id;
    card.open = expanded.has(move.id);
    return card;
  }));
  if (focused) (Array.from(moves.children).find(card => card.dataset.move === focused)?.querySelector("summary") || $("fight-close")).focus({preventScroll: true});
  $("abilities").hidden = !activeMoves.length;
  $("fight-note").hidden = !omitted;
  $("fight-note").textContent = omitted ? "Earlier combat entries unavailable: " + omitted : "";
  for (const hit of data.hits || []) {
    if (battle.hits.has(hit.id)) continue;
    const detail = element("details");
    detail.dataset.hit = hit.id;
    const summary = [hit.att, hit.label, hit.dfn, hit.figure].filter(Boolean).join(" ");
    detail.appendChild(element("summary", hit.round == null ? summary : "Round " + hit.round + " · " + summary));
    cardLines(detail, hitLines(hit));
    $("hits").appendChild(detail);
    battle.hits.set(hit.id, detail);
    if (battle.hits.size > hitLimit) {
      const ids = battle.hits.keys();
      ids.next();
      const id = ids.next().value;
      const evicted = battle.hits.get(id);
      if (evicted.contains(document.activeElement)) $("combat-log").querySelector("summary").focus({preventScroll: true});
      evicted.remove();
      battle.hits.delete(id);
    }
  }
  for (const button of $("story").querySelectorAll(".hit-figure")) button.disabled = !battle.hits.has(button.dataset.hit);
  if (ended || data.over) finishFight(ended);
}

function eventAt(id, event, passage) {
  switch (event.k) {
    case "side_begin": paneGroup = [event]; break;
    case "panel": if (paneGroup.length) paneGroup.push(event); break;
    case "side_end": if (paneGroup.length) pane(paneGroup); paneGroup = []; break;
    case "text":
      if (event.pane === "side") { if (paneGroup.length) paneGroup.push(event); }
      else story(id, event, passage);
      break;
    case "echo": story(id, event, passage); break;
    case "status": status(event); break;
    case "combat": fight(event.data, false, event.omitted_hits); break;
    case "combat_end": finishFight(); break;
    case "outcomes": $("outcomes").hidden = !renderHandoffOutcomes($("results"), event.data); break;
  }
}

function show(view) {
  const nextScope = JSON.stringify([view.control.campaign_id, view.control.character_id, view.control.epoch]);
  if (view.snapshot) rememberPosition();
  if (scope && nextScope !== scope) {
    if (fightSheet.open) fightSheet.close();
    anchor = null;
    $("line").value = "";
  }
  scope = nextScope;
  hitLimit = view.max_hits;
  const previous = $("story").lastElementChild;
  const frame = reading.getBoundingClientRect();
  const storyBottom = previous?.getBoundingClientRect().bottom;
  const follow = !previous || (storyBottom >= frame.top && storyBottom <= frame.bottom + 32);
  const snap = view.snapshot;
  if (snap) {
    if (!snap.fight && fightSheet.open) fightSheet.close();
    const inspection = fightSheet.open && rememberInspection();
    clearUnread();
    for (const id of ["story", "panes", "hits", "moves", "fighters", "fight-note"]) $(id).replaceChildren();
    panes.clear(); paneGroup = []; battle = null; $("combat-open").hidden = true;
    for (const row of snap.story) story(row.id, row.event, row.passage);
    for (const [key, group] of Object.entries(snap.panes)) pane(group, anchor?.scope === scope && anchor.panes.get(key));
    $("status").textContent = $("where").textContent = "";
    if (snap.status) status(snap.status);
    if (snap.fight) fight(snap.fight.data, snap.fight.ended, snap.fight.omitted_hits);
    if (inspection) restoreInspection(inspection);
    $("outcomes").hidden = !renderHandoffOutcomes($("results"), snap.outcomes);
  }
  for (const row of view.events || []) eventAt(row.id, row.event, row.passage);
  if (view.oldest_anchor != null && !snap) {
    const children = $("story").children;
    while (children.length && Number(children[0].dataset.id) < view.oldest_anchor) children[0].remove();
  }
  control = view.control;
  cursor = view.cursor;
  ready = view.ready;
  $("game").hidden = false;
  $("connection").hidden = true;
  $("line").disabled = $("send").disabled = !ready || !view.prompt || control.prompt == null || sending;
  if (snap) {
    const node = anchor?.scope === scope && (panes.get(anchor.pane) || (anchor.outcomes && !$("outcomes").hidden && $("outcomes"))
      || Array.from($("story").children).find(p => p.dataset.id === anchor.id));
    if (node) reading.scrollTop += node.getBoundingClientRect().top - reading.getBoundingClientRect().top - anchor.gap;
    else if (anchor?.scope === scope && $("story").firstElementChild) reading.scrollTop = 0;
    else if ($("story").lastElementChild) {
      reading.scrollTop = 0;
      readTo(latestPassage());
    } else reading.scrollTop = 0;
    const latest = $("story").lastElementChild;
    if (latest && anchor?.scope === scope && (anchor.unread || latest.dataset.id !== anchor.last)) markUnread(latestPassage());
  } else if (previous !== $("story").lastElementChild && $("story").lastElementChild) {
    const first = previous?.nextElementSibling || $("story").firstElementChild;
    if (follow && !fightSheet.open && !unread) readTo(first);
    else markUnread(latestPassage());
  }
}

async function readView(rev) {
  const body = cursor == null ? {control} : {control, after: cursor};
  const view = await post("/view", body, rev);
  if (view.active) show(view);
  else {
    const info = await post("/state", {}, rev);
    if (info.detached && cursor != null) resumeFrom = control;
    control = info.control;
    hideGame("Playing on another screen", true);
  }
}

async function connect(rev) {
  if (invitation) {
    try {
      const paired = await post("/pair", {invite: invitation, device: identity.pub}, rev, null);
      if (paired.device !== identity.id || paired.host !== identity.host) throw new Refused("host", 0);
    } catch (error) {
      if (error.status !== 409) throw error;
    }
    invitation = null;
  }
  const proof = await post("/challenge", {device: identity.id}, rev, null);
  if (proof.host !== identity.host) throw new Refused("host", 0);
  const sig = await crypto.subtle.sign({name: "ECDSA", hash: "SHA-256"}, identity.key, new TextEncoder().encode(proof.challenge));
  const screen = await post("/open", {device: identity.id, challenge: proof.challenge, signature: base64url(sig)}, rev, null);
  tab = screen.tab;
  control = screen.control;
  hideGame("Playing on another screen", true);
}

async function poll(rev) {
  if (!tab) { await connect(rev); return; }
  if (resumeFrom) {
    try {
      const resumed = await post("/resume", {control: resumeFrom}, rev);
      if (resumed.tab) tab = resumed.tab;
      control = resumed.control;
    } catch (error) {
      if (error.status !== 409) throw error;
    }
    resumeFrom = null;
  }
  if (cursor != null) { await readView(rev); return; }
  const info = await post("/state", {}, rev);
  control = info.control;
  if (info.active) await readView(rev);
  else hideGame("Playing on another screen", true);
}

function disconnected() {
  if (cursor != null && control) resumeFrom = control;
  hideGame("Disconnected");
}

function handleError(error) {
  if (error.message === "superseded") return;
  if (error.message === "host") {
    waiting = true;
    hideGame("This address belongs to a different PC. Check the pairing on your PC.");
  } else if (error.message === "pending") {
    hideGame("Waiting for approval");
    $("device-code").textContent = identity.id.slice(0, 12);
    $("verify").hidden = false;
  } else if (error.message === "grant" || error.message === "invite") {
    invitation = null;
    tab = resumeFrom = null;
    hideGame("Open the approved campaign on your PC, or scan a new code.");
  } else if (error.status === 403 || error.status === 401) {
    tab = resumeFrom = null;
    hideGame("Disconnected");
  } else if (error.status === 409) {
    resumeFrom = null;
    hideGame("Checking the current screen…");
  } else disconnected();
}

function schedule(task = poll) {
  clearTimeout(timer);
  const rev = revision;
  series = series.then(async () => {
    if (rev !== revision || waiting || document.hidden || !navigator.onLine) return;
    try { await task(rev); }
    catch (error) { if (rev === revision) handleError(error); }
    finally {
      if (rev === revision && !waiting && !document.hidden) {
        clearTimeout(timer);
        timer = setTimeout(() => schedule(), 800);
      }
    }
  });
}

$("claim").onclick = () => {
  if (busy || !control || !tab) return;
  const observed = control, owner = tab;
  busy = $("claim").disabled = true;
  schedule(async (rev) => {
    try {
      if (owner !== tab) return;
      const claim = await post("/claim", {control: observed, request_id: crypto.randomUUID()}, rev);
      control = claim.control;
      cursor = null;
      await readView(rev);
    } finally { busy = $("claim").disabled = false; }
  });
};

$("form").onsubmit = (e) => {
  e.preventDefault();
  const text = $("line").value, ticket = control, receipt = ready, owner = tab;
  if (!text.trim() || !receipt || !ticket?.prompt || sending || $("line").disabled) return;
  sending = $("line").disabled = $("send").disabled = true;
  $("feedback").hidden = true;
  $("line").value = "";
  schedule(async (rev) => {
    try {
      if (owner !== tab) return;
      await post("/input", {text, control: ticket, request_id: ticket.request_id, ready: receipt}, rev);
    } catch (error) {
      if (error.status === 409 || error.message === "command") {
        if (!$("line").value) $("line").value = text;
        if (error.message === "command") {
          $("feedback").textContent = "This command is unavailable on the phone.";
          $("feedback").hidden = false;
        }
      } else throw error;
    } finally { sending = false; }
    await readView(rev);
  });
};

function leave() {
  revision++;
  clearTimeout(timer);
  busy = sending = $("claim").disabled = false;
  disconnected();
  if (resumeFrom && tab) {
    fetch("/detach", {method: "POST", keepalive: true, credentials: "omit", headers: {"Content-Type": "application/json",
      Authorization: "Bearer " + tab}, body: JSON.stringify({control: resumeFrom})}).catch(() => {});
  }
}
document.addEventListener("visibilitychange", () => document.hidden ? leave() : schedule());
window.addEventListener("pagehide", leave);
window.addEventListener("pageshow", e => { if (e.persisted) schedule(); });
window.addEventListener("offline", leave);
window.addEventListener("online", () => schedule());

(async () => {
  try {
    identity = await pairedKey();
    if (!identity || !identity.host) { hideGame("Scan the QR code on your PC."); waiting = true; return; }
    if (invitedHost && identity.host !== invitedHost) throw new Refused("host", 0);
    schedule();
  } catch (error) {
    waiting = true;
    if (error.message === "host") handleError(error);
    else hideGame("Allow this browser to save its pairing, then scan the code again.");
  }
})();
