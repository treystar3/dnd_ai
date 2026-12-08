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
  const node = Array.from($("story").children).find((p) => p.getBoundingClientRect().bottom > top);
  anchor = !node || reading.scrollHeight - reading.clientHeight - reading.scrollTop < 32 ? null :
    {scope, id: node.dataset.id, gap: node.getBoundingClientRect().top - top};
}

function hideGame(message, canClaim = false) {
  rememberPosition();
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
  for (const id of ["panes", "fighters", "hits", "fight-note", "results"]) $(id).replaceChildren();
}

function element(tag, text) {
  const node = document.createElement(tag);
  if (text != null) node.textContent = String(text);
  return node;
}

function story(id, event) {
  const p = element("p", event.text);
  p.dataset.id = String(id);
  p.className = event.k === "echo" ? "echo" : "passage";
  $("story").appendChild(p);
}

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

function pane(events) {
  if (!events.length) return;
  const command = events[0].cmd;
  const open = panes.get(command)?.open || false;
  const details = element("details");
  details.open = open;
  const title = command.replace(/^#/, "");
  details.appendChild(element("summary", title.charAt(0).toUpperCase() + title.slice(1)));
  for (const event of events) {
    if (event.k === "text") details.appendChild(element("p", event.text));
    if (event.k === "panel") {
      const words = new Set();
      panelText(event.data, words);
      for (const word of words) details.appendChild(element("p", word));
    }
  }
  if (panes.has(command)) panes.get(command).replaceWith(details);
  else $("panes").appendChild(details);
  panes.set(command, details);
}

function fight(data, ended = false, omitted = 0) {
  if (!data) return;
  if (!battle || battle.ended) {
    battle = {hits: new Map(), ended: false};
    $("hits").replaceChildren();
  }
  $("fight").hidden = false;
  battle.ended = ended;
  const info = [];
  if (data.round != null) info.push("Round " + data.round);
  if (data.over) info.push(({victory: "Won", defeat: "Lost", fled: "Got away", stalemate: "Broken off"})[data.over] || "Over");
  for (const person of [...(data.enemies || []), ...(data.allies || []), data.you]) {
    if (!person) continue;
    const who = person === data.you ? "You" : person.name;
    info.push([who, person.where, person.hp != null ? "HP " + person.hp + "/" + person.max_hp : ""].filter(Boolean).join(" · "));
  }
  $("fighters").textContent = info.join("\n");
  $("fight-note").hidden = !omitted;
  $("fight-note").textContent = omitted ? "Earlier combat entries unavailable: " + omitted : "";
  for (const hit of data.hits || []) {
    if (battle.hits.has(hit.id)) continue;
    const detail = element("details");
    const summary = [hit.att, hit.label, hit.dfn, hit.figure].filter(Boolean).join(" ");
    detail.appendChild(element("summary", hit.round == null ? summary : "Round " + hit.round + " · " + summary));
    if (hit.roll != null) detail.appendChild(element("p", "Roll " + hit.roll + (hit.need != null ? " · Needed " + hit.need : "")));
    if (hit.note) detail.appendChild(element("p", hit.note));
    for (const [name, value] of hit.extras || []) detail.appendChild(element("p", name + " " + value));
    for (const part of hit.parts || []) detail.appendChild(element("p", [part.outcome, part.figure, part.note].filter(Boolean).join(" ")));
    $("hits").appendChild(detail);
    battle.hits.set(hit.id, detail);
    if (battle.hits.size > hitLimit) {
      const ids = battle.hits.keys();
      ids.next();
      const id = ids.next().value;
      battle.hits.get(id).remove();
      battle.hits.delete(id);
    }
  }
}

function eventAt(id, event) {
  switch (event.k) {
    case "side_begin": paneGroup = [event]; break;
    case "panel": if (paneGroup.length) paneGroup.push(event); break;
    case "side_end": if (paneGroup.length) pane(paneGroup); paneGroup = []; break;
    case "text":
      if (event.pane === "side") { if (paneGroup.length) paneGroup.push(event); }
      else story(id, event);
      break;
    case "echo": story(id, event); break;
    case "status": status(event); break;
    case "combat": fight(event.data, false, event.omitted_hits); break;
    case "combat_end": if (battle) battle.ended = true; break;
    case "outcomes": $("outcomes").hidden = !renderHandoffOutcomes($("results"), event.data); break;
  }
}

function show(view) {
  const nextScope = JSON.stringify([view.control.campaign_id, view.control.character_id, view.control.epoch]);
  if (view.snapshot) rememberPosition();
  if (scope && nextScope !== scope) { anchor = null; $("line").value = ""; }
  scope = nextScope;
  hitLimit = view.max_hits;
  const end = reading.scrollHeight - reading.clientHeight - reading.scrollTop < 32;
  const snap = view.snapshot;
  if (snap) {
    $("story").replaceChildren(); $("panes").replaceChildren(); $("hits").replaceChildren();
    panes.clear(); paneGroup = []; battle = null; $("fight").hidden = true;
    for (const row of snap.story) story(row.id, row.event);
    for (const group of Object.values(snap.panes)) pane(group);
    $("status").textContent = $("where").textContent = "";
    if (snap.status) status(snap.status);
    if (snap.fight) fight(snap.fight.data, snap.fight.ended, snap.fight.omitted_hits);
    $("outcomes").hidden = !renderHandoffOutcomes($("results"), snap.outcomes);
  }
  for (const row of view.events || []) eventAt(row.id, row.event);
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
    const node = anchor?.scope === scope && (Array.from($("story").children).find((p) => p.dataset.id === anchor.id)
      || $("story").firstElementChild);
    if (node) reading.scrollTop += node.getBoundingClientRect().top - reading.getBoundingClientRect().top - anchor.gap;
    else reading.scrollTop = reading.scrollHeight;
  } else if (end) reading.scrollTop = reading.scrollHeight;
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
