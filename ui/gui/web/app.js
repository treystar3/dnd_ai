"use strict";
const TOKEN = window.TOKEN;
const $ = (id) => document.getElementById(id);
const log = $("log"), side = $("sidebody"), input = $("input");
const COMMANDS = [...GAME_PANES, ["Help", "#help"], ["Settings", "#settings"], ["Main menu", "#menu"]];

const PINNABLE = new Set(["#character", "#stats", "#inventory", "#gear", "#journal", "#quests", "#map", "#places", "#exits", "#party", "#standing", "#arc", "#dungeon", "#home", "#shop", "#stash", "#board", "#help", "#pulse"]);   // read-only views; Settings and the main menu are never pinned
const state = { prompt: false, question: null, atMain: false, menuOk: false, current: null, prefs: { pinned: "#character", width: 400, hidden: false, theme: "dark", order: [], text: {}, measure: "full" } };

async function api(path, body) {
  try {
    if (path === "/input" && state.question?.control) {
      const control = state.question.control;
      body = { ...body, control, request_id: control.request_id };
    }
    if (window.MERAVIA_TRAVEL) return await window.travelSend(path, body, state.question?.revision);
    const r = await fetch(path, { method: body === undefined ? "GET" : "POST", headers: { "X-Token": TOKEN, "X-Screen": window.DESKTOP_SCREEN, "Content-Type": "application/json", ...(desktopViewProof ? { "X-View": desktopViewProof } : {}) },
      body: body === undefined ? undefined : JSON.stringify(body) });
    return { ok: r.ok, data: await r.json().catch(() => ({})) };
  } catch (e) { return { ok: false, data: {} }; }
}

// ---------- text rendering (shared by the main panel and the side pane) ----------
let cur = null, lastBlank = true;
function nearBottom() { return log.scrollHeight - log.scrollTop - log.clientHeight < 24; }
// ---------- following the story (f396): new text never pulls a reader down ----------
// The log follows new text only while the reader is at the bottom; once they scroll up by themselves it stays where they are and a
// button says there is more below. Even while following it never scrolls past the start of new text, nor past the line the player just
// typed while that line is in view: a long passage is read from its top, not landed on at its end.
let follow = true, turnLine = null, ourScroll = -1, unreadAt = -1;
const MORE = $("more");
function scrollLogTo(y) { log.scrollTop = y; ourScroll = log.scrollTop; }
function yOf(node) { return log.scrollTop + node.getBoundingClientRect().top - log.getBoundingClientRect().top; }
function moreBelow(on) { if (MORE) MORE.hidden = !on; if (!on) unreadAt = -1; }
log.addEventListener("scroll", () => {
  if (Math.abs(log.scrollTop - ourScroll) <= 2) return;         // the log's own move, not the reader's
  ourScroll = -1;
  follow = nearBottom();
  if (follow) moreBelow(false);
});
function settle(from) {                                          // after new text: from is where it starts (the log's height before it)
  if (!follow) { if (unreadAt < 0) unreadAt = from; moreBelow(true); return; }
  const bottom = log.scrollHeight - log.clientHeight;
  let cap = from - 48;                                           // the new text's first line stays in view, under a line of what came before
  if (turnLine && turnLine.isConnected) {
    const t = yOf(turnLine);
    if (t >= log.scrollTop) cap = Math.min(cap, t - 8);           // and the player's own line, while it is still on screen
  }
  const to = Math.max(log.scrollTop, Math.min(bottom, cap));
  if (to > log.scrollTop) scrollLogTo(to);
  if (to < bottom - 2) { follow = false; unreadAt = from; moreBelow(true); }
}
// (f402) The thinking line: it floats over the story's foot, so it never moves the text; and it stays up through the short gaps between
// one turn's calls to the model, rather than blinking off and on with each.
let busyOff = 0;
function setBusy(on, text) {
  clearTimeout(busyOff);
  const span = $("busy").querySelector("span");                     // (f423) the wait's own words, when it has some
  if (on) { if (span) span.textContent = text || "The world is thinking…"; $("busy").hidden = false; }
  else busyOff = setTimeout(() => { $("busy").hidden = true; }, 400);
}
function toBottom() { follow = true; moreBelow(false); scrollLogTo(log.scrollHeight - log.clientHeight); }
if (MORE) MORE.onclick = () => {
  const bottom = log.scrollHeight - log.clientHeight;
  const to = unreadAt >= 0 ? Math.min(bottom, Math.max(log.scrollTop + 1, unreadAt - 48)) : bottom;
  if (to >= bottom - 2) { toBottom(); return; }
  unreadAt = -1; scrollLogTo(to);
  follow = false; moreBelow(true);
};
const esc = (s) => s.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
const RULE = /^\s*[═─━]{8,}\s*$/;
const BULLET = /^(?:[-•◆★✦✧⚔☼⚑!]|\d+\.)\s+/;
const BAR_NAME = { health: "--hp", hp: "--hp", mana: "--mp", mp: "--mp", stamina: "--sp", sp: "--sp" };

function decorate(body, beats) {
  let h = esc(body);
  const bar = /^(\w+)\b/.exec(body);
  const color = bar && BAR_NAME[bar[1].toLowerCase()];
  h = h.replace(/([█▰]*)([░▱]+)|([█▰]+)/g, (m, f, e, g) => `<span class="barf" style="color:var(${color || "--accent"})">${f || g || ""}</span><span class="bare">${e || ""}</span>`);
  h = h.replace(/(^|[\s(;,])(#[a-z]+)/g, '$1<span class="cmd">$2</span>');
  h = h.replace(/⟦([^|⟧]+)\|([^⟧]*)⟧/g, (m, id, fig) => `<span class="dmg${/^\((\+|cured)/.test(fig) ? " heal" : ""}" data-hit="${id}">${fig.replace(/^\((.*)\)$/, "$1")}</span>`);       // a blow's figure: hover for how it was worked out
  if (beats) h = h.replace(/\(((?:[^()<>]|\([^()<>]*\)){3,}?)\)/g, '<span class="beat">($1)</span>');       // what someone does between their words
  if (/^★/.test(body)) h = `<span class="legend">${h}</span>`;
  return h;
}
function lineEl(raw, mode, role, kind) {
  const d = document.createElement("div");
  if (!raw.trim()) { d.className = "blank"; return d; }
  if (RULE.test(raw)) { d.className = "rule " + (raw.includes("═") ? "heavy" : "light"); return d; }
  const indent = raw.length - raw.trimStart().length, body = raw.trim();
  if (role === "title") { d.className = "h1"; d.textContent = body; return d; }
  if (mode === "main" && kind === "speech") {                     // the speaker's name as a label; their words in the reading face
    const who = /^(.{1,40}):$/.exec(body);
    if (who) { d.className = "spk"; d.textContent = who[1]; return d; }
    const inline = /^([^:"]{1,40}): (".*)$/.exec(body);
    if (inline) { const f = document.createDocumentFragment(); f.appendChild(el("div", "spk", inline[1])); const l = el("div", "ln"); l.innerHTML = decorate(inline[2], true); f.appendChild(l); return f; }
    d.className = "ln"; d.innerHTML = decorate(body, true); return d;
  }
  if (mode === "main" && kind === "note") { d.className = "ln"; d.innerHTML = decorate(body.replace(/^\[(.*)\]$/, "$1")); return d; }
  if (mode === "main" && kind === "wait") { d.className = "ln"; d.textContent = body.replace(/^\((.*)\)$/, "$1"); return d; }
  if (mode === "pane") {
    const note = /^\[(.*)\]$/.exec(raw.trim());                                        // (f327) a whole-line [note] in a pane is a note: no brackets
    if (note) return lineEl(note[1].replace(/\s+$/, ""), mode, role, kind);
    const help = /^\s{2}(#[a-z]+(?: \[n\])?|quit|\*text\*|"text")\s+(\S.*)$/.exec(raw);     // (f327) "  #command   what it does" as two columns
    if (help) { const r = el("div", "hrow"); r.appendChild(el("span", "hc", help[1])); const t = el("span", "ht"); t.innerHTML = decorate(help[2]); r.appendChild(t); return r; }
    const vb = /^(\w[\w ]*?)\s+([█▰]+[░▱]*|[░▱]+)\s+(\d+)\/(\d+)$/.exec(body);         // "Health  ████░░ 64/80" drawn as a bar
    if (vb) {
      const color = BAR_NAME[vb[1].toLowerCase()] || "--accent";
      const r = el("div", "crow wide"); r.append(el("span", "lbl", vb[1].toUpperCase()), bar(+vb[3], +vb[4], color), el("span", "num", `${vb[3]}/${vb[4]}`)); return r;
    }
    const sec = /^──\s+(.*?)\s*─{2,}$/.exec(body);
    if (sec) { d.className = "h3"; d.textContent = sec[1]; return d; }
    if (indent === 0 && /^[A-Z][A-Z0-9 '’&\/\-]{2,}(\s.*)?$/.test(raw) && /^[A-Z][A-Z0-9 '’&\/\-]{2,}\b/.test(raw)) {
      const m = /^([A-Z][A-Z0-9 '’&\/\-]*[A-Z0-9])(\s.*)?$/.exec(raw);
      d.className = "h2"; d.innerHTML = esc(m[1]) + (m[2] ? `<span class="sub">${esc(m[2].trim())}</span>` : ""); return d;
    }
  }
  const mk = BULLET.exec(body);
  const hang = mk ? mk[0].length : indent >= 2 ? 2 : 0;
  d.className = "ln";
  d.style.paddingLeft = (indent + hang) + "ch";
  d.style.textIndent = (-hang) + "ch";
  d.innerHTML = decorate(body, mode === "main" && kind === "narration");
  return d;
}
function renderInto(el, text, mode, skipBlankRuns, kind) {
  const lines = text.replace(/\n$/, "").split("\n");
  const inTitle = new Set();
  for (let i = 0, open = -1; i < lines.length; i++) {            // everything between two heavy rules is a title block
    if (!/^\s*═{8,}\s*$/.test(lines[i])) continue;
    if (open < 0) open = i; else { for (let j = open + 1; j < i; j++) inTitle.add(j); open = -1; }
  }
  lines.forEach((ln, i) => {
    const role = inTitle.has(i) && ln.trim() ? "title" : "";
    const blank = !ln.trim();
    if (skipBlankRuns) { if (blank && lastBlank) return; lastBlank = blank; }
    el.appendChild(lineEl(ln, mode, role, kind));
  });
}
// ---------- the ticker (f325): mechanics stay out of the story column; this turn's lines sit under the status strip until the next line is typed
const ticker = { lines: [] };
function tickerAdd(text) {
  for (const line of text.split("\n")) {
    const t = line.replace(/^\s*·\s*/, "").trim();
    if (t) ticker.lines.push(t);
  }
  tickerDraw();
}
function tickerClear() { ticker.lines = []; tickerDraw(); }
function tickerDraw() {
  const box = $("ticker"); if (!box) return;
  box.textContent = "";
  for (const t of ticker.lines.slice(-8)) box.appendChild(el("span", "tk" + (/^\+/.test(t) ? " gain" : ""), t));
  box.hidden = false;                                         // (f672) the strip keeps its one row's height, filled or not: notices coming
  box.classList.toggle("empty", !ticker.lines.length);         // or going never move the tabs or a pane's buttons under the pointer
}
function addText(text, kind) {
  if (kind === "ledger") { tickerAdd(text); return; }
  const from = log.scrollHeight;
  if (!cur || cur.dataset.kind !== kind) {
    cur = document.createElement("div"); cur.className = "blk k-" + kind; cur.dataset.kind = kind; log.appendChild(cur);
  }
  renderInto(cur, text, "main", true, kind);
  settle(from);
}
function addEcho(text) {                                         // the player's own line: the log goes to it, wherever they were reading
  cur = null; lastBlank = true;
  const d = el("div", "echo"); d.append(el("span", "pc", "›"), el("span", "", text), el("span", "stamp", state.when || ""));
  log.appendChild(d);
  turnLine = d;
  toBottom();
}
function addBlock(cls, text) {
  const from = log.scrollHeight;
  cur = null; lastBlank = true;
  const d = document.createElement("div"); d.className = cls; d.textContent = text; log.appendChild(d);
  settle(from);
}

// ---------- shop panel: buy and sell buttons (they send hidden commands the game runs itself; no model call) ----------
const ATTR_MARK = "@@ATTRIBUTES@@", ABIL_MARK = "@@ABILITIES@@";
let lastPanelCmd = null;
async function runCommand(command) {
  if (!(state.prompt && state.atMain)) return;
  state.prompt = false; updateInput(); applyShopState();
  await api("/input", typeof command === "string" ? { text: command } : command);
}
function applyShopState() {
  const live = state.prompt && state.atMain;
  document.querySelectorAll(".shopbtn").forEach((b) => { b.disabled = !(live && b.dataset.ok); });
}
function showLines(lines, x, y) {
  tip.textContent = "";
  for (const [cls, t] of lines) tip.appendChild(el("div", "tl " + cls, t));
  tip.hidden = false;
  const w = tip.offsetWidth, hh = tip.offsetHeight;
  tip.style.left = Math.max(8, Math.min(window.innerWidth - w - 8, x - w - 16 > 8 ? x - w - 16 : x + 16)) + "px";
  tip.style.top = Math.max(8, Math.min(window.innerHeight - hh - 8, y - hh / 2)) + "px";
}
document.addEventListener("mouseover", (e) => {
  const t = e.target.closest && e.target.closest("[data-tip]");
  if (t && tipMap[t.dataset.tip]) showLines(tipMap[t.dataset.tip], e.clientX, e.clientY);
});

// ---------- pulse pane (debug only): what the world pulse did this session ----------
let pulseFilter = "";
function renderPulse(d) {
  side.appendChild(el("div", "dimrow", `Now ${d.now}. Last pulse ${d.last}; next in ${d.next_in} min (every ${d.interval} min).`));
  const bar = el("div", "pulsebar");
  for (const k of ["", "thread", "stage", "end", "motive", "drift", "miss"]) {
    const b = el("button", pulseFilter === k ? "on" : "", k || "all");
    b.onclick = () => { pulseFilter = k; paintSide(); };
    bar.appendChild(b);
  }
  side.appendChild(bar);
  if (d.threads.length) { side.appendChild(el("div", "h2", "LIVE SITUATIONS")); for (const t of d.threads) side.appendChild(el("div", "fact", t)); }
  if (d.effects.length) { side.appendChild(el("div", "h2", "LIVE EFFECTS")); for (const t of d.effects) side.appendChild(el("div", "fact", t)); }
  side.appendChild(el("div", "h2", "LOG (newest first)"));
  const rows = d.rows.filter((r) => !pulseFilter || r.kind === pulseFilter);
  if (!rows.length) side.appendChild(el("div", "dimrow", "Nothing yet this session."));
  for (const r of rows) {
    const row = el("div", "prow pulse " + r.kind);
    row.appendChild(el("div", "pn", `${r.when} · ${r.kind}`));
    row.appendChild(el("div", "pr2", r.text));
    for (const e of r.effects) row.appendChild(el("div", "peff " + (e.result === "applied" ? "ok" : "no"), `${e.result === "applied" ? "✓" : "✗"} ${e.text}` + (e.result === "applied" ? "" : ` (${e.result})`)));
    side.appendChild(row);
  }
}

// ---------- abilities and passives: listed by name, each read on hover ----------
function renderAbilities(d) {
  for (const [title, list, kind] of [["ACTIVE ABILITIES", d.abilities || [], "ab"], ["PASSIVES", d.passives || [], "ps"]]) {
    side.appendChild(el("div", "h2", title));
    if (!list.length) side.appendChild(el("div", "dimrow", "none"));
    list.forEach((x, i) => {
      const row = el("div", "shoprow hoverrow"), info = el("div", "info");
      info.appendChild(el("div", "nm", "◆ " + x.name));
      const key = `${kind}:${i}:${x.name}`;
      row.dataset.tip = key; tipMap[key] = x.tip;
      row.appendChild(info); side.appendChild(row);
    });
  }
  side.appendChild(el("div", "dimrow", window.meraviaTouch?.compact ? "Tap a name to read what it does." : "Hover a name to read what it does."));
}

// ---------- character pane: a + beside each attribute while there are points to spend ----------
function renderAttrs(d) {
  const box = el("div", "attrs");
  for (const a of d.attrs) {
    const cell = el("div", "attr");
    cell.appendChild(el("span", "an", a.label));
    cell.appendChild(el("span", "av", String(a.value) + (a.bonus ? ` (+${a.bonus})` : "")));
    if (d.points > 0) cell.appendChild(shopButton("+", `#attradd ${a.key}`, true));
    box.appendChild(cell);
  }
  side.appendChild(box);
  for (const t of d.extra || []) side.appendChild(el("div", "dimrow", t));
  if (d.points > 0) side.appendChild(el("div", "pts", `${d.points} point${d.points === 1 ? "" : "s"} to spend`));
  for (const choice of d.actions || []) {
    const row = el("div", "prow");
    row.appendChild(shopButton(choice.label, { pane: "character", action: "use_ability", choice: choice.token }, true));
    side.appendChild(row);
  }
  if (d.quarry) {
    side.appendChild(el("div", "h2", "QUARRY"));
    const quarryLabel = [d.quarry.label, d.quarry.bearing].filter(Boolean).join(" · ");
    side.appendChild(el("div", "dimrow", quarryLabel || (d.quarry.marked ? "Quarry marked." : "No quarry marked.")));
    if (d.quarry.take_alive) side.appendChild(el("div", "dimrow", "Taking this quarry alive."));
    if (d.quarry.choices.length) {
      const picker = el("details", "prow");
      picker.appendChild(el("summary", "", "Choose quarry"));
      for (const choice of d.quarry.choices) {
        const row = el("div", "prow");
        row.appendChild(shopButton(choice.label, { pane: "character", action: "mark_quarry", choice: choice.token }, true));
        picker.appendChild(row);
      }
      side.appendChild(picker);
    }
  }
}

// ---------- character pane: the worn pieces as rows (between the EQUIPMENT mark) ----------
const EQUIP_MARK = "@@EQUIPMENT@@";
function renderWorn(d) {
  if (!(d.worn || []).length) { side.appendChild(el("div", "dimrow", "nothing equipped")); return; }
  for (const w of d.worn) {
    const row = el("div", "row2 worn"), info = el("div", "info"), nm = el("div", "nm");
    nm.appendChild(el("span", "slotname", w.slot)); nm.appendChild(named(w, w.name));
    info.append(nm, el("div", "dt", tidy(w.detail))); row.appendChild(info); side.appendChild(row);
  }
}

// ---------- side pane ----------
let sideRaw = "", sidePanel = null, lastView = null;
const combat = { active: false, ended: false, data: null, rows: [], seen: new Set(), omitted: 0, mode: "view" };
const hitsMap = {};
function orderedCommands() {
  const all = state.debug ? [...COMMANDS, ["Pulse", "#pulse"]] : COMMANDS;
  const want = Array.isArray(state.prefs.order) ? state.prefs.order : [];
  const rank = (c) => { const i = want.indexOf(c[1]); return i < 0 ? 1000 + all.indexOf(c) : i; };
  return [...all].sort((a, b) => rank(a) - rank(b));      // buttons the player has placed come first, in their order; new ones keep their place at the end
}
let dragCmd = null;
function moveButton(from, to) {
  if (!from || from === to) return;
  const cmds = orderedCommands().map((c) => c[1]);
  cmds.splice(cmds.indexOf(from), 1);
  cmds.splice(cmds.indexOf(to), 0, from);
  setPrefs({ order: cmds });
}
function canRun(cmd) {                      // the panel's buttons work at the game's own prompt; Main menu also where the game allows it
  return state.prompt && (state.atMain || (cmd === "#menu" && state.menuOk));
}
function renderButtons() {
  const box = $("buttons"); box.textContent = "";
  for (const [name, cmd] of orderedCommands()) {
    const label = name + (cmd === "#shop" && state.deals ? " (" + state.deals + ")" : "");     // (f878) "Shop (1)" while a deal waits
    const b = document.createElement("button");
    b.textContent = label + (state.prefs.pinned === cmd ? " 📌" : "");
    b.dataset.cmd = cmd;
    b.className = state.current === cmd ? "on" : "";
    b.disabled = !canRun(cmd);
    b.onclick = () => runView(cmd);
    b.draggable = true;
    b.ondragstart = (e) => { dragCmd = cmd; e.dataTransfer.effectAllowed = "move"; try { e.dataTransfer.setData("text/plain", cmd); } catch (x) {} b.classList.add("dragging"); };
    b.ondragend = () => { dragCmd = null; b.classList.remove("dragging"); box.querySelectorAll(".dropat").forEach((x) => x.classList.remove("dropat")); };
    b.ondragover = (e) => { if (dragCmd) { e.preventDefault(); b.classList.add("dropat"); } };
    b.ondragleave = () => b.classList.remove("dropat");
    b.ondrop = (e) => { e.preventDefault(); const from = dragCmd; dragCmd = null; moveButton(from, cmd); };
    box.appendChild(b);
  }
  if (combat.active || combat.ended) {                       // (f405) after a fight, its pane stays to be read back until the next
    const b = document.createElement("button");
    b.textContent = combat.ended ? "⚔ Last fight" : "⚔ Combat"; b.className = combat.mode === "combat" ? "on" : "";
    b.onclick = () => { combat.mode = "combat"; paintSide(); };
    box.insertBefore(b, box.firstChild);
  }
  const pin = $("pin");
  pin.classList.toggle("on", !!state.current && state.prefs.pinned === state.current);
  pin.title = state.current && state.prefs.pinned === state.current ? "Pinned: this view refreshes after every turn (click to unpin)" : "Pin this view: it refreshes after every turn";
  pin.disabled = !state.current || !PINNABLE.has(state.current);
}
// (f672) a view's command, typed or clicked: the panes' own (COMMANDS) and the ones they name another way
const isViewCmd = (t) => /^#\S+$/.test((t || "").trim()) && [...COMMANDS.map((c) => c[1]), "#places", "#pulse", "#book", "#map", "#quests", "#inventory", "#i", "#inv", "#j"]
  .includes((t || "").trim().toLowerCase());
async function runView(cmd) {
  if (!canRun(cmd)) return;
  if (cmd === "#settings") { showSettings(); return; }           // the window's own view: nothing for the game to do
  combat.mode = "view";
  state.prompt = false; updateInput();
  await api("/input", { text: cmd });
}
async function setPrefs(p) {
  Object.assign(state.prefs, p);
  await api("/prefs", p);
  renderButtons();
}
$("pin").onclick = async () => {
  if (!state.current) return;
  const unpin = state.prefs.pinned === state.current;
  const cmd = unpin ? null : state.current;
  await api("/pin", { command: cmd });
  await setPrefs({ pinned: cmd });
};

// ---------- pane layout (width + hidden are remembered) ----------
function applyTheme() {
  const t = state.prefs.theme;
  if (t === "auto") document.documentElement.removeAttribute("data-theme"); else document.documentElement.setAttribute("data-theme", t);
  $("theme").title = "Colour theme: " + t + (t === "auto" ? " (follows Windows)" : "") + " - click to change";
  applyText();
}

// ---------- settings: the size and colour of each kind of text, kept with the other preferences (saves/gui_prefs.json) ----------
// Each kind is a pair of variables in style.css (--fs-<kind>, --c-<kind>) with the theme's own value as the default; a setting here
// overrides them on the root. Size is shared by both themes; a colour is kept for the theme it was chosen in.
const TEXT_KINDS = [["narration", "Narration", 17], ["speech", "Spoken words", 17], ["speaker", "Speaker's name", 12], ["note", "Notes and the ledger", 13],
  ["wait", "Time passing", 14], ["combat", "Combat", 13.5], ["echo", "Your own line", 14], ["pane", "This pane", 13]];
function activeTheme() {
  return document.documentElement.getAttribute("data-theme") || (window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
}
function applyText() {
  const root = document.documentElement.style, theme = activeTheme(), text = state.prefs.text || {};
  for (const [k, , dflt] of TEXT_KINDS) {
    const spec = text[k] || {};
    if (spec.size && spec.size !== dflt) root.setProperty(`--fs-${k}`, spec.size + "px"); else root.removeProperty(`--fs-${k}`);
    if (spec[theme]) root.setProperty(`--c-${k}`, spec[theme]); else root.removeProperty(`--c-${k}`);
  }
}
window.matchMedia("(prefers-color-scheme: light)").addEventListener("change", () => { applyText(); if (state.current === "#settings") paintSide(); });
let prefsTimer = null;
function setPrefsSoon(p) {                                    // a slider sends many values a second: the last one is saved
  Object.assign(state.prefs, p);
  clearTimeout(prefsTimer);
  prefsTimer = setTimeout(() => api("/prefs", p), 300);
}
function showSettings() {
  combat.mode = "view";
  lastView = { raw: "", panel: { name: "settings", data: {} }, cmd: "#settings" };
  state.current = "#settings";
  paintSide();
}
function currentColour(kind) {
  const v = getComputedStyle(document.documentElement).getPropertyValue(`--c-${kind}`).trim();
  return /^#[0-9a-f]{6}$/i.test(v) ? v.toLowerCase() : "#888888";
}
function sampleOf(kind) {
  const w = el("div", "sample");
  const block = (cls, txt) => { const x = el("div", cls); x.appendChild(el("div", "ln", txt)); return x; };
  if (kind === "narration") w.appendChild(block("k-narration", "The square is loud with carts and the smell of wet straw."));
  else if (kind === "speech") { const s = el("div", "k-speech"); s.append(el("div", "spk", "Hollis"), el("div", "ln", "Two silver for the room, and I'll want it now.")); w.appendChild(s); }
  else if (kind === "speaker") { const s = el("div", "k-speech"); s.append(el("div", "spk", "Hollis"), el("div", "ln", "Mind the step.")); w.appendChild(s); }
  else if (kind === "note") w.appendChild(block("k-note", "You hand over 2 silver. Purse: 1 gold 8 silver."));
  else if (kind === "wait") w.appendChild(block("k-wait", "an hour passes"));
  else if (kind === "combat") w.appendChild(block("k-combat", "The wolf lunges and bites you for 6."));
  else if (kind === "echo") { const e = el("div", "echo"); e.append(el("span", "pc", "›"), el("span", "", "I ask Hollis about a room")); w.appendChild(e); }
  else w.appendChild(el("div", "", "Inventory · 3 healing draughts · a copper longsword"));
  return w;
}
function kindRow(kind, text, repaint) {
  const [, label, dflt] = TEXT_KINDS.find((x) => x[0] === kind);
  const theme = activeTheme(), spec = text[kind] || {};
  const row = el("div", "kind"), hd = el("div", "hd");
  hd.appendChild(el("span", "nm", label));
  const range = document.createElement("input"); range.type = "range"; range.min = 10; range.max = 28; range.step = 0.5; range.value = spec.size || dflt;
  range.title = "Size";
  const px = el("span", "px", `${range.value}px`);
  const colour = document.createElement("input"); colour.type = "color"; colour.value = currentColour(kind); colour.title = `Colour in the ${theme} theme`;
  const reset = el("button", "", "↺"); reset.title = "Back to the theme's own size and colour";
  const tidy = () => { if (text[kind] && !Object.keys(text[kind]).length) delete text[kind]; };
  const save = () => { state.prefs.text = text; applyText(); setPrefsSoon({ text }); };
  range.oninput = () => {
    const v = Number(range.value); px.textContent = `${v}px`;
    text[kind] = { ...(text[kind] || {}) }; if (v === dflt) delete text[kind].size; else text[kind].size = v; tidy(); save();
  };
  colour.oninput = () => { text[kind] = { ...(text[kind] || {}), [theme]: colour.value }; save(); };
  reset.onclick = () => { if (text[kind]) { delete text[kind].size; delete text[kind][theme]; tidy(); } save(); repaint(); };
  hd.append(range, px, colour, reset);
  row.append(hd, sampleOf(kind));
  return row;
}
function renderSettings(into = side, repaint = paintSide) {     // the side pane's view, and the home page's Settings
  const box = el("div", "settings");
  box.appendChild(el("h3", "", "Theme"));
  const themes = el("div", "themes");
  for (const [t, label] of [["auto", "Auto (follows Windows)"], ["dark", "Dark"], ["light", "Light"]]) {
    const b = el("button", state.prefs.theme === t ? "on" : "", label);
    b.onclick = () => { state.prefs.theme = t; applyTheme(); setPrefs({ theme: t }); repaint(); };
    themes.appendChild(b);
  }
  box.appendChild(themes);
  box.appendChild(el("h3", "", "Story column"));
  const widths = el("div", "themes");
  for (const [m, label] of MEASURES) {
    const b = el("button", (state.prefs.measure || "full") === m ? "on" : "", label);
    b.onclick = () => { state.prefs.measure = m; applyMeasure(); setPrefs({ measure: m }); repaint(); };
    widths.appendChild(b);
  }
  box.appendChild(widths);
  box.appendChild(el("div", "hint", "How wide the story reads: a book's measure keeps lines short; full width reaches the pane's edges."));
  box.appendChild(el("h3", "", "Text"));
  box.appendChild(el("div", "hint", `Size is shared by both themes. A colour is kept for the ${activeTheme()} theme you are in now; ↺ puts back the theme's own.`));
  const text = state.prefs.text || {};
  for (const [k] of TEXT_KINDS) box.appendChild(kindRow(k, text, repaint));
  const all = el("div", "all");
  const reset = el("button", "", "Reset all text settings");
  reset.onclick = () => { state.prefs.text = {}; applyText(); setPrefs({ text: {} }); repaint(); };
  all.appendChild(reset);
  box.appendChild(all);
  into.appendChild(box);
}
$("theme").onclick = () => {
  const next = { auto: "dark", dark: "light", light: "auto" }[state.prefs.theme] || "auto";
  state.prefs.theme = next; applyTheme(); setPrefs({ theme: next });
};
const MEASURES = [["narrow", "Narrow", "620px"], ["book", "Book", "720px"], ["wide", "Wide", "960px"], ["full", "Full width", "100%"]];
function applyMeasure() {                                   // the story column's width: a book's measure, or the whole pane
  const m = MEASURES.find((x) => x[0] === state.prefs.measure) || MEASURES[MEASURES.length - 1];
  document.documentElement.style.setProperty("--measure", m[2]);
}
function applyLayout() {
  applyTheme(); applyMeasure();
  $("side").style.width = state.prefs.width + "px";
  setPaneHidden(!!state.prefs.hidden);
}
function setPaneHidden(hidden) {
  document.body.classList.toggle("pane-hidden", hidden);
  $("show").hidden = !hidden;
}
$("hide").onclick = () => { state.prefs.hidden = true; applyLayout(); setPrefs({ hidden: true }); };
$("show").onclick = () => { state.prefs.hidden = false; applyLayout(); setPrefs({ hidden: false }); };
$("grip").addEventListener("pointerdown", (e) => {
  e.preventDefault();
  const move = (ev) => {
    state.prefs.width = Math.max(240, Math.min(900, window.innerWidth - ev.clientX));
    $("side").style.width = state.prefs.width + "px";
  };
  const up = () => { window.removeEventListener("pointermove", move); window.removeEventListener("pointerup", up); setPrefs({ width: state.prefs.width }); };
  window.addEventListener("pointermove", move); window.addEventListener("pointerup", up);
});

// ---------- input ----------
const history = []; let hpos = 0;
function updateInput() {
  if (!$("homepage").hidden) pageButtons("#homepage button");
  if (!$("creation").hidden) crInput();
  input.disabled = !state.prompt;
  $("send").disabled = !state.prompt;
  if (state.prompt && !window.MERAVIA_TRAVEL) input.focus();
  renderButtons(); applyShopState();
}
$("form").onsubmit = async (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!state.prompt) return;
  input.value = "";
  if (text.toLowerCase() === "#resetlayout") {
    await setPrefs({ order: [] });
    addEcho(text);
    addBlock("note", "The info pane's buttons are back in their original order.");
    return;
  }
  // (c207) Keep private questions out of recall; their answers open the Help pane during a fight.
  const words = text.replace(/[\uD800-\uDFFF]/gu, "").split(/[\p{White_Space}\u001c-\u001f]+/u).filter(Boolean);
  const privateHelp = state.atMain && words.length > 1 && words[0].toLowerCase() === "#help";
  if (state.prefs.hidden) setPaneHidden(!privateHelp);
  if (text && !privateHelp) { history.push(text); hpos = history.length; }
  if (privateHelp || isViewCmd(text)) combat.mode = "view";
  state.prompt = false; updateInput();
  const question = state.question;
  const r = await api("/input", { text });
  if (!r.ok && !globalThis.MERAVIA_TRAVEL && state.question === question) { state.prompt = true; updateInput(); }
};
input.addEventListener("keydown", (e) => {
  if (e.key === "ArrowUp" && history.length) { hpos = Math.max(0, hpos - 1); input.value = history[hpos] || ""; e.preventDefault(); }
  if (e.key === "ArrowDown" && history.length) { hpos = Math.min(history.length, hpos + 1); input.value = history[hpos] || ""; e.preventDefault(); }
});

// ---------- Strip: the fixed status strip (self-contained; remove this section, #strip and .strip rules to cut it) ----------
const Strip = (() => {
  const el = $("strip");
  const bar = (name, v, color) => {
    const [now, top] = v || [0, 1];
    const pct = top ? Math.max(0, Math.min(100, (100 * now) / top)) : 0;
    return `<div class="bar"><b>${name}</b><div class="track"><div class="fill" style="width:${pct}%;background:var(${color})"></div></div><span class="num">${now}/${top}</span></div>`;
  };
  return {
    update(s) {
      state.when = s.when;
      const [town, ...region] = s.place.split(" · ");
      el.innerHTML = `<div class="top"><span class="place">${esc(town)}${region.length ? `<span class="rg"> · ${esc(region.join(" · "))}</span>` : ""}</span>
        <span class="spot" title="${esc(s.spot)}">${esc(s.spot)}</span><span class="clock">${esc(s.when)}<span class="wx">${esc(s.weather)}</span></span></div>
        <div class="bars">${bar("HP", s.vitals.health, "--hp")}${bar("MP", s.vitals.mana, "--mp")}${bar("SP", s.vitals.stamina, "--sp")}${bar("XP", s.xp, "--xp")}
        <span class="right"><span class="lv">LV <b>${s.level}</b></span>${s.points ? `<span class="pts">${s.points} point${s.points === 1 ? "" : "s"} to spend</span>` : ""}<span class="coins">${esc(s.coins)}</span></span></div>`;
    },
  };
})();

// ---------- how a blow was worked out (the hover text) ----------
const tip = el("div", "tip"); tip.hidden = true; document.body.appendChild(tip);
function showTip(h, x, y) {
  tip.textContent = "";
  for (const [cls, t] of hitLines(h)) tip.appendChild(el("div", "tl " + cls, t));
  tip.hidden = false;
  const w = tip.offsetWidth, hh = tip.offsetHeight;
  tip.style.left = Math.max(8, Math.min(window.innerWidth - w - 8, x - w / 2)) + "px";
  tip.style.top = (y - hh - 14 < 8 ? y + 20 : y - hh - 14) + "px";
}
document.addEventListener("mouseover", (e) => {
  const t = e.target.closest && e.target.closest("[data-hit]");
  const h = t && hitsMap[t.dataset.hit];
  if (h) showTip(h, e.clientX, e.clientY);
  else if (!(e.target.closest && e.target.closest("[data-tip]"))) tip.hidden = true;
});
document.addEventListener("mousemove", (e) => {
  const t = e.target.closest && e.target.closest("[data-hit]");
  if (t && hitsMap[t.dataset.hit] && !tip.hidden) showTip(hitsMap[t.dataset.hit], e.clientX, e.clientY);
});

// ---------- combat pane ----------
function onCombat(d, omitted) {
  if (!combat.active || combat.ended) { combat.active = true; combat.ended = false; combat.rows = []; combat.seen = new Set(); combat.omitted = 0; }
  if (omitted !== undefined) combat.omitted = omitted;
  combat.data = d; combat.mode = "combat";
  for (const h of d.hits || []) {
    hitsMap[h.id] = h;
    if (!combat.seen.has(h.id)) { combat.seen.add(h.id); combat.rows.push(h); }
  }
  state.current = null; $("sidetitle").textContent = "";
  paintSide();
}
function fighterBlock(x, isYou) {
  const box = el("div", "cf" + (isYou ? " you" : ""));
  const head = el("div", "cfh");
  head.appendChild(el("span", "cn", isYou ? "You" : `${x.name} (lv ${x.level})`));
  if (!isYou) { head.appendChild(el("span", "band", x.where || "")); head.appendChild(el("span", "chp", `${x.hp}/${x.max_hp}`)); }
  box.appendChild(head);
  const row = (lbl, now, top, color) => { const r = el("div", "crow"); r.append(el("span", "lbl", lbl), bar(now, top, color), el("span", "num", `${now}/${top}`)); box.appendChild(r); };
  if (isYou) {
    row("HP", x.hp, x.max_hp, "--hp");
    if (x.max_stamina) row("ST", x.stamina, x.max_stamina, "--sp");
    if (x.max_mana) row("MP", x.mana, x.max_mana, "--mp");
  } else box.appendChild(bar(x.hp, x.max_hp, "--hp"));
  const chips = el("div", "chips");
  for (const [n, r] of x.statuses || []) chips.appendChild(el("span", "chip", r >= 99 ? n : `${n} ${r}`));
  for (const [n, r] of x.buffs || []) chips.appendChild(el("span", "chip good", `${n} ${r}`));
  if (x.elevated) chips.appendChild(el("span", "chip good", "high ground"));
  if (chips.children.length) box.appendChild(chips);
  for (const m of x.mark_lines || []) box.appendChild(el("div", "cmark", m));            // (f816) flanked and pack, in the payload's words
  return box;
}
function askLine(r) {                                          // (f816) one way of going, its line from the payload; a parting blow and an escape marked
  return el("div", "gask" + (r.marks && r.marks.parting ? " part" : "") + (r.marks && r.marks.escapes ? " esc" : ""), r.line);
}
function renderGround(g) {                                     // (f816) Ground, as the payload words it: Here, Near (name, how, gives), Coming
  const t = g.titles;
  side.appendChild(el("div", "h2", t.ground));
  if (g.unsure) side.appendChild(el("div", "gunsure", g.unsure));
  side.appendChild(el("div", "gh", g.here.head));
  for (const s of g.here.lines) side.appendChild(el("div", "gl", s));
  if (g.here.reach.length) { side.appendChild(el("div", "gl", g.here.reach_head)); for (const r of g.here.reach) side.appendChild(askLine(r)); }
  if (g.near.length) {
    side.appendChild(el("div", "gh", g.near_head));
    for (const n of g.near) {
      const row = el("div", "gnear");
      row.append(el("span", "gname", n.line.name), el("span", "ghow", n.line.how), el("span", "ggive", n.line.gives));
      side.appendChild(row);
      for (const r of n.reach) side.appendChild(askLine(r));
    }
  }
  if (g.coming.length) {
    side.appendChild(el("div", "gh", g.coming_head));
    for (const e of g.coming) for (const s of e.lines) side.appendChild(el("div", "gl coming", s));
  }
}
function renderRecap(d) {                                      // (f816) THIS ROUND: the round's lines in order (the fact's own words), a blow keeping its working on hover
  side.appendChild(el("div", "h2", d.titles.round));
  for (const r of d.recap) {
    const row = el("div", "cl rc" + (r.hit ? " hov" : ""));
    if (r.hit) row.dataset.hit = r.hit;
    row.append(el("span", "who", r.line));
    side.appendChild(row);
  }
}
function renderCombat() {
  const d = combat.data; if (!d) return;
  if (combat.ended) {                                         // (f405) the fight is over: how it ended, then the log first, to read back
    const how = { victory: "Won", defeat: "Lost", fled: "Got away", stalemate: "Broken off" }[d.over] || "Over";
    side.appendChild(el("div", "dimrow", `${how}, in ${d.rounds_fought} round${d.rounds_fought === 1 ? "" : "s"}. This is the last fight, kept to read back until the next one.`));
    renderCombatLog();
  }
  if (d.ground && d.ground.here && !combat.ended && !d.over) renderGround(d.ground);
  if (d.no_flight && !combat.ended && !d.over) side.appendChild(el("div", "dimrow", d.no_flight));   // (f847) a fight that cannot be fled says so
  side.appendChild(el("div", "h2", "ENEMIES"));
  if (!d.enemies.length) side.appendChild(el("div", "dimrow", "None standing."));
  for (const e of d.enemies) side.appendChild(fighterBlock(e, false));
  if (d.reserves) side.appendChild(el("div", "dimrow", `+ ${d.reserves} more still in the camp`));
  if (d.allies.length) { side.appendChild(el("div", "h2", "ALLIES")); for (const a of d.allies) side.appendChild(fighterBlock(a, false)); }
  side.appendChild(el("div", "h2", "YOU")); side.appendChild(fighterBlock(d.you, true));
  if ((d.recap || []).length) renderRecap(d);
  if (combat.ended) return;                                   // abilities and items are for a fight still going
  side.appendChild(el("div", "h2", "ABILITIES")); side.lastChild.appendChild(el("span", "sub", window.meraviaTouch?.compact ? "tap one for what it does" : "hover one for what it does"));
  if (!d.moves.length) side.appendChild(el("div", "dimrow", "None."));
  for (const m of d.moves) {
    const row = el("div", "mv hoverrow" + (m.ready ? "" : " cool"));
    if (m.tip) { row.dataset.tip = "mv:" + m.id; tipMap["mv:" + m.id] = m.tip; }     // (f405) its full card, as the character pane shows it
    const nm = el("div", "mvn"); nm.appendChild(el("span", "", m.name)); nm.appendChild(el("span", "mvc", (m.stamina_cost ? `${m.stamina_cost} stamina + ` : "") + `${m.cost} ${m.resource}` + (m.cooldown ? ` · cooldown ${m.cooldown}` : "")));
    row.appendChild(nm);
    row.appendChild(el("div", "mvs " + (m.ready ? "ready" : "wait"), m.ready ? "Ready" : m.reason));
    side.appendChild(row);
  }
  if ((d.items || []).length) {
    side.appendChild(el("div", "h2", "ITEMS"));
    for (const it of d.items) {
      const row = el("div", "mv" + (it.ready ? "" : " cool"));
      const nm = el("div", "mvn"); nm.appendChild(el("span", "", it.qty > 1 ? `${it.name} x${it.qty}` : it.name)); nm.appendChild(el("span", "mvc", it.text));
      row.appendChild(nm);
      if (it.ready) row.appendChild(shopButton("Use", `#useitem ${it.name}`, true));
      else row.appendChild(el("div", "mvs wait", it.reason));
      side.appendChild(row);
    }
  }
  renderCombatLog();
}
function renderCombatLog() {
  side.appendChild(el("div", "h2", "COMBAT LOG")); side.lastChild.appendChild(el("span", "sub", window.meraviaTouch?.compact ? "tap a line for the working" : "hover a line for the working"));
  if (combat.omitted) side.appendChild(el("div", "dimrow", `Earlier combat entries unavailable: ${combat.omitted}`));
  const logEl = el("div", "clog"); let lastRound = null;
  for (const h of combat.rows) {
    if (h.round !== lastRound) { logEl.appendChild(el("div", "cr", `Round ${h.round}`)); lastRound = h.round; }
    const row = el("div", "cl " + (h.att_side === "enemy" ? "foe" : "friend")); row.dataset.hit = h.id;
    row.appendChild(el("span", "who", `${h.att} ${h.label} ${h.dfn}`));
    row.appendChild(el("span", "fig" + (h.outcome === "heal" ? " heal" : ""), h.figure || ""));
    logEl.appendChild(row);
  }
  side.appendChild(logEl);
  logEl.scrollTop = logEl.scrollHeight;
}
const labelOf = (cmd) => { const c = [...COMMANDS, ["Pulse", "#pulse"], ["Places", "#places"], ["Book", "#book"]].find((x) => x[1] === cmd); return c ? c[0] : (cmd || "").replace(/^#/, ""); };
function paintSide() {
  const showCombat = (combat.active || combat.ended) && combat.mode === "combat";
  const keep = side.scrollTop;
  side.textContent = "";
  if (showCombat) {
    renderCombat(); side.scrollTop = keep;
    const t = $("sidetitle"); t.textContent = combat.ended ? "⚔ Last fight" : "⚔ Combat";
    if (combat.data && !combat.ended) t.appendChild(el("span", "sub", `round ${combat.data.round}` + (combat.data.danger ? ` · ${combat.data.danger}` : "")));
  }
  else if (lastView) {
    const pn = lastView.panel?.name;
    const render = gamePaneRenderers.get(pn);
    if (render) {
      render(lastView.panel.data, side);
      if (pn === "shop" || pn === "gear") renderInto(side, lastView.raw, "pane", false);
    }
    else if (pn === "pulse") renderPulse(lastView.panel.data);
    else if (pn === "settings") renderSettings();
    else if (pn === "character" && lastView.raw.includes(ATTR_MARK)) {
      const [before, after] = lastView.raw.split(ATTR_MARK + "\n");
      renderInto(side, before, "pane", false);
      renderAttrs(lastView.panel.data);
      const [mid, rest] = (after || "").split(ABIL_MARK + "\n");
      const [mid1, mid2] = mid.split(EQUIP_MARK + "\n");
      renderInto(side, mid1, "pane", false);
      if (mid2 !== undefined) { renderWorn(lastView.panel.data); renderInto(side, mid2, "pane", false); }
      if (rest !== undefined) renderAbilities(lastView.panel.data);
      if (rest) renderInto(side, rest, "pane", false);
    } else renderInto(side, lastView.raw, "pane", false);
    side.scrollTop = lastPanelCmd === lastView.cmd ? keep : 0; lastPanelCmd = lastView.cmd;
    $("sidetitle").textContent = labelOf(lastView.cmd);
  }
  applyShopState(); renderButtons();
}

// ---------- (f526, f539) the model's load, while Continue waits on it (main.py setup_progress, llm/launch.py Screen): a card over the
// window with the loading line and a bar that only rises. It goes at ready, or as soon as the game next speaks, asks or opens a page
// (ENDS_LOAD in handle below), such as the could-not-wake page, which is told in the story (main.py takes the home page away before
// Continue waits, and the Screen takes creation's page away before it tells it). ----------
const ENDS_LOAD = new Set(["text", "prompt", "home", "creation", "fatal", "ended"]);
function setupProgress(frac, text) {
  if (frac >= 1) { $("setup").hidden = true; return; }
  $("setup").hidden = false;
  $("setupbar").hidden = false;
  $("setupfill").style.width = Math.round(Math.max(0, frac) * 100) + "%";
  $("setuptext").textContent = text || "";
}

// ---------- (f345) the home page: Continue, New game, every saved game with Load and Delete, Quit ----------
// Every choice goes back to the game as a hidden line ("home:load:<save>"); scenes/home.py reads it. Delete asks here first.
function pageButtons(selector) {
  const ready = state.prompt && state.question && !state.question.control;
  document.querySelectorAll(selector).forEach((button) => {
    if (!ready && !button.disabled) { button.disabled = true; button.dataset.waitingForPrompt = "1"; }
    if (ready && button.dataset.waitingForPrompt) { button.disabled = false; delete button.dataset.waitingForPrompt; }
  });
}
async function sendPageInput(text, page) {
  const question = state.question;
  if (page.hidden || !state.prompt || !question || question.control) return;
  state.prompt = false; updateInput();
  const reply = await api("/input", { text });
  if (state.question !== question || page.hidden) return;
  if (page === $("creation") && typeof reply.data?.help_answer === "string") {
    state.prompt = true; updateInput();
    showCreationHelp(reply.data.help_answer);
  } else if (!reply.ok && !globalThis.MERAVIA_TRAVEL) { state.prompt = true; updateInput(); }
}
function homeSend(text) { return sendPageInput(text, $("homepage")); }
function homeMeta(s) {
  return [s.where, s.when, s.played_label ? "played " + s.played_label : ""].filter(Boolean).join(" · ");
}
let homeData = null, homeView = "menu";                      // menu, quit (asked), load, settings, credits
function showHome(d) {
  $("crhelp")?.remove();
  homeData = d;
  $("homepage").hidden = false;
  $("hometitle").textContent = d.title || "";
  if (d.title) document.title = d.title;
  $("homesub").textContent = d.subtitle || "";
  $("homever").textContent = d.version ? "Version " + d.version : "";
  if (homeView === "load" && !d.saves.length) homeView = "menu";   // the last game was just deleted: nothing left to list
  drawHome();
}
function homeGo(view) { homeView = view; drawHome(); }
function drawHome() {
  const d = homeData, onMenu = homeView === "menu" || homeView === "quit";
  $("homemain").hidden = !onMenu;
  $("homegames").hidden = homeView !== "load";
  $("homeprefs").hidden = homeView !== "settings";
  $("homecredits").hidden = homeView !== "credits";
  if (onMenu) drawHomeMenu(d);
  else if (homeView === "load") drawHomeGames(d);
  else if (homeView === "credits") $("homecreditsbody").textContent = d.credits || "";      // (f364) who made what the game is built from
  else { const box = $("homeprefsbody"); box.textContent = ""; renderSettings(box, drawHome); }
  updateInput();
}
function drawHomeMenu(d) {
  const cont = $("homecontinue"); cont.textContent = "";
  if (d.continue) {
    const b = el("button", "home-continue", "");
    b.append(el("div", "label", "Continue"), el("div", "who", d.continue.line), el("div", "meta", homeMeta(d.continue)));
    b.onclick = () => homeSend("home:continue");
    cont.appendChild(b);
  }
  const menu = $("homebtns"); menu.textContent = "";
  if (homeView === "quit") {                                // asked here, in place of the menu
    const yes = el("button", "danger", "Quit"), no = el("button", "", "Stay");
    yes.onclick = () => homeSend("home:quit");
    no.onclick = () => homeGo("menu");
    menu.append(el("div", "ask", "Quit the game?"), yes, no);
    no.focus();
    return;
  }
  const item = (label, go, cls) => { const b = el("button", cls || "", label); b.onclick = go; menu.appendChild(b); return b; };
  item("New game", () => homeSend("home:new"), d.continue ? "" : "primary");     // with nothing to continue, New game is the way in
  if (d.saves.length) item("Load", () => homeGo("load"));                         // only when there is a game to load
  item("Settings", () => homeGo("settings"));
  if (d.credits) item("Credits", () => homeGo("credits"));
  if (!window.MERAVIA_TRAVEL) item("Quit", () => homeGo("quit"));
}
function drawHomeGames(d) {
  const list = $("homelist"); list.textContent = "";
  for (const s of d.saves) {
    const row = el("div", "home-row" + (s.ready ? "" : " unready"), "");
    const text = el("div", "text", "");
    const meta = el("div", "meta", s.ready ? homeMeta(s) : (s.played_label ? "played " + s.played_label : ""));
    text.append(el("div", "who", s.line || s.name), meta);
    const btns = el("div", "btns", "");
    const load = el("button", "", "Load"); load.disabled = !s.ready; load.onclick = () => homeSend("home:load:" + s.name);
    const del = el("button", "danger", "Delete");
    del.onclick = () => {                                 // asked here, in the row: the game moves to the deleted folder, it is not erased
      meta.textContent = "Delete this game? It moves to the deleted folder; nothing is erased."; meta.className = "meta confirm";
      btns.textContent = "";
      const yes = el("button", "danger", "Delete"), no = el("button", "", "Keep");
      yes.onclick = () => homeSend("home:delete:" + s.name);
      no.onclick = () => drawHome();
      btns.append(yes, no);
    };
    btns.append(load);
    if (!window.MERAVIA_TRAVEL) btns.append(del);
    row.append(text, btns);
    list.appendChild(row);
  }
}
function homeEnded() {                                      // Quit: the window closes itself; a browser tab cannot, so it says so
  homeView = "menu";
  $("homemain").hidden = false; $("homegames").hidden = true; $("homeprefs").hidden = true;
  $("homecontinue").textContent = "";
  const menu = $("homebtns"); menu.textContent = "";
  menu.appendChild(el("div", "ask", "The game has closed. You can close this window."));
}
function homeFatal(text) {                                   // the game failed before, or while, the home page was up
  homeView = "menu";
  $("homemain").hidden = false; $("homegames").hidden = true; $("homeprefs").hidden = true;
  const menu = $("homebtns"); menu.textContent = "";
  menu.appendChild(el("div", "ask", text));
}
document.querySelectorAll("#homepage .home-back").forEach((b) => (b.onclick = () => homeGo("menu")));
function hideHome() {
  if ($("homepage").hidden) return;
  $("homepage").hidden = true;
  homeView = "menu";                                      // the next time it opens (#menu), it opens on the menu
  clearGameView();
  if (!window.MERAVIA_TRAVEL) input.focus();
}
function clearGameView() {
  setPaneHidden(!!state.prefs.hidden);
  log.textContent = "";                                   // the story of the game left behind is not this character's
  cur = null; lastBlank = true;                           // (f458) nor its last block: the new game's first line starts a block of its own
  turnLine = null; follow = true; moreBelow(false);
  side.textContent = ""; lastView = null; $("sidetitle").textContent = "";
  state.current = null; sideRaw = ""; sidePanel = null; tip.hidden = true;
  $("strip").replaceChildren();
  setBusy(false);
  tickerClear();
  forgetCampaign();
}
function forgetCampaign() {                               // (f458) the window forgets the campaign it left: a second game is not played in
  Object.assign(combat, { active: false, ended: false, data: null, rows: [], seen: new Set(), omitted: 0, mode: "view" });   // the first one's fight, map, journal
  for (const m of [hitsMap, tipMap]) for (const k of Object.keys(m)) delete m[k];                 // and typed lines
  mapView = null;
  journalQuery = ""; journalOpen.clear();
  history.length = 0; hpos = 0;
  cr.who = null;                                          // a second New game starts from chance, as the first did (GOALS: leave the start to chance)
}
document.addEventListener("keydown", (e) => {            // on the home page: Enter continues the game played last, Escape goes back
  if ($("homepage").hidden) return;
  if (e.key === "Escape" && homeView !== "menu") { e.preventDefault(); homeGo("menu"); return; }
  if (e.key !== "Enter" || homeView !== "menu" || ["BUTTON", "INPUT"].includes(e.target.tagName)) return;
  const c = document.querySelector(".home-continue");
  if (c && !c.disabled) { e.preventDefault(); c.click(); }
});

// ---------- update available: a button in the strip; it opens a card with the release notes and an Update button ----------
function showUpdateButton(info) {
  const b = $("updatebtn");
  b.textContent = `⬆ Update available (v${info.version})`; b.hidden = false;
  b.onclick = () => {
    $("updtitle").textContent = `Version ${info.version} is available` + (info.current ? ` (you have ${info.current})` : "");
    $("updnotes").textContent = info.notes || "A new version of the game is ready.";
    if (info.again) {                                   // the same release was installed already and the game still reports the old version
      const warn = el("p", "updwarn", `This update was already installed${info.again.time ? " on " + info.again.time.replace("T", " at ") : ""}, and the game still reports version ${info.current}. ` +
        `The installer on the release was most likely built before its version number was raised, so installing it again will change nothing. Tell whoever makes the game.`);
      $("updnotes").appendChild(warn);
    }
    $("updbar").hidden = true; $("updtext").textContent = "";
    const btns = $("updbtns"); btns.textContent = "";
    const go = el("button", "primary", "Update now"), later = el("button", "", "Later");
    go.onclick = () => { go.disabled = later.disabled = true; $("updbar").hidden = false; api("/update", {}); };
    later.onclick = () => { $("update").hidden = true; };
    btns.append(go, later);
    $("update").hidden = false;
  };
}
function updateProgress(ev) {
  $("updbar").hidden = false;
  $("updfill").style.width = Math.round(ev.frac * 100) + "%";
  $("updtext").textContent = ev.text;
  if (ev.error) { const later = el("button", "", "Close"); later.onclick = () => { $("update").hidden = true; }; $("updbtns").appendChild(later); }
}

// ---------- events ----------
function handle(ev) {
  if (ev.k === "screen") { displayScreenControl(ev); return; }
  if (ev.k === "takeover") { restoreDesktopView(ev.view); return; }
  if (!$("screen-parked").hidden && ev.k !== "ended" && ev.k !== "home" && ev.k !== "creation") return;
  if (ENDS_LOAD.has(ev.k)) $("setup").hidden = true;     // (f539) the game speaks, asks or opens a page: the load's card is done
  switch (ev.k) {
    case "text":
      if (ev.pane === "side") sideRaw += ev.text;
      else addText(ev.text, ev.kind || "plain");
      break;
    case "echo": tickerClear(); addEcho(ev.text); break;
    case "panel": sidePanel = ev; break;
    case "side_begin": sideRaw = ""; sidePanel = null; state.current = ev.cmd; $("sidetitle").textContent = labelOf(ev.cmd); break;
    case "side_end": lastView = { raw: sideRaw, panel: sidePanel, cmd: state.current }; paintSide(); break;
    case "combat": onCombat(ev.data, ev.omitted_hits); break;
    case "combat_end": combat.active = false; combat.ended = !!combat.data; paintSide(); renderButtons(); break;   // (f405) the pane stays
    case "status": Strip.update(ev); if (!!ev.debug !== !!state.debug || (ev.deals || 0) !== (state.deals || 0)) { state.debug = !!ev.debug; state.deals = ev.deals || 0; renderButtons(); } break;   // (f878) the Shop button's count
    case "prompt": state.prompt = true; state.question = ev; state.atMain = !!ev.main; state.menuOk = !!ev.menu; updateInput(); if (!window.MERAVIA_TRAVEL) checkPhoneTrial(ev.control); break;
    case "busy": setBusy(ev.on, ev.text); break;
    case "ended": state.prompt = false; updateInput(); addBlock("sys", "The game has ended. You can close this window."); if (!$("homepage").hidden) homeEnded(); break;
    case "fatal": addBlock("sys", ev.text); if (!$("homepage").hidden) homeFatal(ev.text); break;
    case "update": showUpdateButton(ev.data); break;
    case "update_progress": updateProgress(ev); break;
    case "setup_progress": setupProgress(ev.frac, ev.text); break;
    case "home": clearDesktopHandoff(); state.prompt = false; state.question = null; showHome(ev.data); break;
    case "home_end": hideHome(); break;
    case "creation": clearDesktopHandoff(); state.prompt = false; state.question = null; showCreation(ev.data); break;
    case "creation_end": hideCreation(); break;
  }
}

async function start() {
  const r = await api("/prefs");
  if (r.ok) Object.assign(state.prefs, r.data);
  applyLayout(); renderButtons(); updateInput();
  if (window.MERAVIA_TRAVEL) return window.travelListen();
  const es = new EventSource("/events?t=" + encodeURIComponent(TOKEN) + "&screen=" + encodeURIComponent(window.DESKTOP_SCREEN));
  es.onmessage = (m) => { try { handle(JSON.parse(m.data)); } catch (e) { console.error(e); } };
}
start();

// ---------- (f388) character creation as pages ----------
// The game sends each step (scenes/goddess.py show): who you were, your name, your calling, three abilities, three traits, your body
// and mind. Every choice goes back as a hidden line ("create:picks 1 4 7"); anything typed in the box below is said to the goddess.
const cr = { d: null, picks: [], filter: "all", who: null, vals: null, step: "", skip: false };
function crSend(text) { return sendPageInput(text, $("creation")); }
function crInput() {
  const ready = state.prompt && state.question && !state.question.control;
  $("crinput").disabled = !ready; $("crsend").disabled = !ready;
  pageButtons("#crcard button");
}
function showCreationHelp(answer) {
  let note = $("crhelp");
  if (!note) {
    note = el("section", "cr-card"); note.id = "crhelp"; note.setAttribute("role", "status");
    $("crform").after(note);
  }
  note.replaceChildren(el("h3", "", labelOf("#help")), ...answer.split("\n").filter(Boolean).map(line => el("p", "", line)));
  if (!window.MERAVIA_TRAVEL) $("crinput").focus({preventScroll: true});
  note.scrollIntoView({block: "nearest"});
}
function crStay(pressed) {                                  // (f1231) a pick draws the page again: what was pressed keeps its place on the screen
  const page = $("creation"), card = $("crcard"), from = page.scrollTop, top = pressed.getBoundingClientRect().top, path = [];
  for (let n = pressed; n !== card; n = n.parentNode) path.unshift([...n.parentNode.children].indexOf(n));
  showCreation(cr.d);
  const now = path.reduce((n, i) => n && n.children[i], card);
  page.scrollTop = now ? page.scrollTop + now.getBoundingClientRect().top - top : from;
}
function showCreation(d) {
  const keepPosition = d === cr.d && window.meraviaTouch ? $("creation").scrollTop : 0;
  if (d !== cr.d) $("crhelp")?.remove();
  if (cr.step !== d.step) { cr.picks = []; cr.filter = "all"; cr.vals = null; cr.skip = false; }
  cr.step = d.step; cr.d = d;
  if (!$("homepage").hidden) hideHome();                   // a game is being made: the home page has gone
  $("creation").hidden = false;
  const tabs = $("crtabs"); tabs.textContent = "";
  const at = d.tabs.findIndex(([id]) => id === d.tab);
  d.tabs.forEach(([id, label], i) => tabs.appendChild(el("span", "cr-tab" + (i < at ? " done" : i === at ? " on" : ""), (i < at ? "✓ " : "") + label)));
  const voice = $("crvoice"); voice.textContent = "";
  if (d.opening?.length) {
    const intro = el("details", "travel-opening");
    intro.open = true;
    intro.append(el("summary", "", "The Threshold"));
    for (const beat of d.opening) {
      intro.append(el("p", beat.who === "scene" ? "cr-intro" : "cr-line", beat.text));
    }
    voice.append(intro);
  }
  if (d.who) voice.appendChild(el("p", "cr-intro", d.who.intro));
  else if (d.goddess) { voice.appendChild(el("div", "cr-who", "The goddess")); voice.appendChild(el("p", "cr-line", d.goddess)); }
  if (d.wait) voice.appendChild(el("p", "cr-wait", d.wait));
  if (d.note) voice.appendChild(el("p", "cr-note", d.note));
  const card = $("crcard"); card.textContent = ""; card.hidden = false;
  if (d.wait) card.hidden = true;
  else if (d.who) crWho(card, d.who);
  else if (d.cards) crPicker(card, d);
  else if (d.body) crBody(card, d.body);
  else if (d.reading || d.ask) crAsk(card, d);
  else card.hidden = true;
  $("crinput").placeholder = d.who ? "Or say it in your own words: \"a stocky dwarf woman with copper hair\"…" : "Or say it to her in your own words…";
  if (window.MERAVIA_TRAVEL) $("crinput").placeholder = d.who ? "Describe yourself…" : "Speak to her…";
  crInput();
  window.meraviaTouch?.creation();
  $("creation").scrollTop = keepPosition;
}
function hideCreation() { $("crhelp")?.remove(); $("creation").hidden = true; cr.d = null; cr.step = ""; if (!window.MERAVIA_TRAVEL) input.focus(); }
$("crform").onsubmit = (e) => {
  e.preventDefault();
  const t = $("crinput").value.trim();
  if (!t || !state.prompt) return;
  $("crinput").value = "";
  crSend(t);
};

// -- who you were
// LOOK-SENTENCE-BEGIN (the same sentence as engine/look.py describe; tools/sim/creation_page_test.py runs both and compares)
function lookAxes(page, people) { return (page.peoples.find((p) => p.id === people) || page.peoples[0]).axes; }
function lookSentence(page, c) {
  const p = page.peoples.find((x) => x.id === c.people) || page.peoples[0];
  const pr = page.nouns[c.pronoun] || page.nouns.they;
  const axes = lookAxes(page, p.id), before = [], withs = [];
  for (const a of axes) {
    const ax = page.axes[a], v = c.look[a] || ax.default;
    if (ax.say && !(ax.none || []).includes(v)) before.push(ax.say.replace("{v}", v));
  }
  const words = p.id === "human" ? before.concat([pr.noun]) : before.concat([p.word]).concat(pr.after_people ? [pr.after_people] : []);
  for (const a of axes) {
    const ax = page.axes[a], v = c.look[a] || ax.default;
    if (v === "none" && ax.none_with) withs.push(ax.none_with);
    else if (ax.with) withs.push((c.flags || []).filter((f) => page.flags[f] && page.flags[f].axis === a).map((f) => page.flags[f].word).concat([ax.with.replace("{v}", v)]).join(" "));
  }
  const head = words.join(" ");
  let s = ("aeiou".includes(head.charAt(0).toLowerCase()) ? "An " : "A ") + head + (withs.length ? " with " + withs.join(" and ") : "");
  const extra = (c.extra || "").replace(/[\x00-\x1f<>{}\[\]]/g, " ").split(/\s+/).join(" ").trim().slice(0, page.extra_most).replace(/^[ .;,]+|[ .;,]+$/g, "");
  if (extra) {
    const i = extra.indexOf(","), first = (i < 0 ? extra : extra.slice(0, i)).trim(), rest = i < 0 ? "" : extra.slice(i + 1).trim();
    if (/^(a|an|one|two|some)\s/i.test(first)) s += (withs.length ? " and " : " with ") + first.charAt(0).toLowerCase() + first.slice(1) + (rest ? "; " + rest : "");
    else s += "; " + extra.charAt(0).toLowerCase() + extra.slice(1);
  }
  return s.replace(/\.+$/, "") + ".";
}
// LOOK-SENTENCE-END
function crWho(card, page) {
  if (!cr.who) cr.who = JSON.parse(JSON.stringify(page.default));
  const w = cr.who;
  card.appendChild(el("h3", "", page.title));
  card.appendChild(el("div", "cr-hint", page.hint));
  card.appendChild(el("div", "cr-label", "Your people"));
  const grid = el("div", "cr-peoples");
  for (const p of page.peoples) {
    const b = el("button", "cr-people" + (w.people === p.id ? " on" : ""));
    b.type = "button";
    b.append(el("div", "nm", p.name), el("div", "bl", p.blurb));
    b.onclick = () => { w.people = p.id; for (const a of p.axes) if (!w.look[a]) w.look[a] = page.axes[a].default; crStay(b); };
    grid.appendChild(b);
  }
  card.appendChild(grid);
  card.appendChild(el("div", "cr-label", "How others speak of you"));
  const prs = el("div", "cr-chips");
  for (const p of page.pronouns) {
    const b = el("button", "cr-chip" + (w.pronoun === p ? " on" : ""), p); b.type = "button";
    b.onclick = () => { w.pronoun = p; crStay(b); };
    prs.appendChild(b);
  }
  card.appendChild(prs);
  card.appendChild(el("div", "cr-label", "Your look"));
  const rows = el("div", "cr-look");
  const people = page.peoples.find((p) => p.id === w.people) || page.peoples[0];
  for (const a of people.axes) {
    const ax = page.axes[a];
    if (!w.look[a]) w.look[a] = ax.default;
    rows.appendChild(el("div", "cr-axis", ax.label));
    const chips = el("div", "cr-chips");
    for (const o of ax.options) {
      const b = el("button", "cr-chip" + (w.look[a] === o ? " on" : ""), o); b.type = "button";
      b.onclick = () => { w.look[a] = o; if (o === "none") w.flags = (w.flags || []).filter((f) => page.flags[f].axis !== a); crStay(b); };
      chips.appendChild(b);
    }
    for (const f of people.flags.filter((f) => page.flags[f].axis === a)) {
      const on = (w.flags || []).includes(f);
      const b = el("button", "cr-chip flag" + (on ? " on" : ""), page.flags[f].label + (on ? " ✓" : "")); b.type = "button";
      b.disabled = w.look[a] === "none";
      b.onclick = () => { w.flags = on ? w.flags.filter((x) => x !== f) : (w.flags || []).concat([f]); crStay(b); };
      chips.appendChild(b);
    }
    rows.appendChild(chips);
  }
  rows.appendChild(el("div", "cr-axis", "Anything else"));
  const extra = el("input", "cr-extra"); extra.type = "text"; extra.maxLength = page.extra_most; extra.placeholder = page.extra_hint; extra.value = w.extra || "";
  if (window.MERAVIA_TRAVEL) extra.placeholder = page.extra_hint.split(",")[0];
  rows.appendChild(extra);
  card.appendChild(rows);
  card.appendChild(el("div", "cr-sep"));
  card.appendChild(el("div", "cr-hint", "How the world sees you:"));
  const seen = el("p", "cr-seen", lookSentence(page, w));
  card.appendChild(seen);
  extra.oninput = () => { w.extra = extra.value; seen.textContent = lookSentence(page, w); };
  card.appendChild(el("div", "cr-sep"));
  const foot = el("div", "cr-foot");
  const surprise = el("button", "", "Surprise me"); surprise.type = "button";
  surprise.onclick = () => {
    const pick = (xs) => xs[Math.floor(Math.random() * xs.length)];
    const p = pick(page.peoples);
    w.people = p.id; w.pronoun = pick(page.pronouns); w.look = {};
    for (const a of p.axes) w.look[a] = pick(page.axes[a].options);
    w.flags = p.flags.filter((f) => w.look[page.flags[f].axis] !== "none" && Math.random() < 0.3);
    crStay(surprise);
  };
  const go = el("button", "primary", "Into the dark"); go.type = "button";
  go.onclick = () => crSend("create:who " + JSON.stringify(w));
  foot.append(surprise, go);
  card.appendChild(foot);
}

// -- your name, your calling, her reading of you
function crAsk(card, d) {
  if (d.reading) {
    const r = d.reading;
    card.appendChild(el("h3", "", r.name));
    card.appendChild(el("div", "cr-hint", [r.kind, r.identity].filter(Boolean).join(" · ")));
    if (r.themes && r.themes.length) { const t = el("div", "cr-chips"); for (const x of r.themes) t.appendChild(el("span", "cr-chip still", x)); card.appendChild(t); }
    if (r.summary) card.appendChild(el("p", "cr-summary", r.summary));
    const yes = el("button", "primary", d.confirm || "Yes"); yes.type = "button";
    yes.onclick = () => crSend("create:confirm");
    const foot = el("div", "cr-foot"); foot.appendChild(yes); card.appendChild(foot);
    card.appendChild(el("div", "cr-sep"));
  }
  if (!d.ask) return;
  const a = d.ask;
  card.appendChild(el(d.reading ? "div" : "h3", d.reading ? "cr-label" : "", a.label));
  const box = el(a.multiline ? "textarea" : "input", "cr-text");
  if (!a.multiline) box.type = "text";
  box.placeholder = a.placeholder || ""; box.rows = 3;
  card.appendChild(box);
  const go = el("button", d.reading ? "" : "primary", a.button); go.type = "button";
  const send = () => { const v = box.value.trim(); if (v) crSend(a.send + " " + v); };
  go.onclick = send;
  box.onkeydown = (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } };
  const foot = el("div", "cr-foot"); foot.appendChild(go); card.appendChild(foot);
  if (!d.reading && !window.MERAVIA_TRAVEL) setTimeout(() => box.focus(), 0);
}

// -- three abilities, three traits
function crPicker(card, d) {
  card.appendChild(el("h3", "", d.title));
  card.appendChild(el("div", "cr-hint", "Click to choose · hover any card for its full detail · or just type what you want"));
  const filters = el("div", "cr-chips");
  for (const [g, label, n] of d.groups) {
    const b = el("button", "cr-chip" + (cr.filter === g ? " on" : ""), `${label} ${n}`); b.type = "button";
    b.onclick = () => { cr.filter = g; crStay(b); };
    filters.appendChild(b);
  }
  card.appendChild(filters);
  const grid = el("div", "cr-cards");
  for (const c of d.cards) {
    if (cr.filter !== "all" && c.group !== cr.filter) continue;
    const on = cr.picks.includes(c.n);
    const b = el("button", "cr-ab" + (on ? " on" : "")); b.type = "button";
    const head = el("div", "hd"); head.append(el("span", "nm", c.name), el("span", "cost", c.cost || ""));
    b.append(head);
    if (c.line) b.append(el("div", "ln", c.line));
    b.append(el("div", "tx", c.text), el("span", "tick", on ? "✓" : ""));
    b.title = (c.tip || []).map((r) => r[1]).join("\n");
    b.onclick = () => {
      if (on) cr.picks = cr.picks.filter((x) => x !== c.n);
      else if (cr.picks.length < d.pick) cr.picks = cr.picks.concat([c.n]);
      crStay(b);
    };
    grid.appendChild(b);
  }
  card.appendChild(grid);
  card.appendChild(el("div", "cr-sep"));
  const foot = el("div", "cr-foot spread");
  const chosen = el("div", "cr-chosen"); chosen.appendChild(el("span", "", "Chosen:"));
  for (const n of cr.picks) {
    const c = d.cards.find((x) => x.n === n);
    const chip = el("button", "cr-chip on", c.name + " ×"); chip.type = "button";
    chip.onclick = () => { cr.picks = cr.picks.filter((x) => x !== n); crStay(chip); };
    chosen.appendChild(chip);
  }
  if (cr.picks.length < d.pick) chosen.appendChild(el("span", "cr-chip ghost", `${d.pick - cr.picks.length} more`));
  const go = el("button", "primary", d.button); go.type = "button";
  go.disabled = cr.picks.length !== d.pick;
  go.onclick = () => crSend("create:picks " + cr.picks.join(" "));
  foot.append(chosen, go);
  card.appendChild(foot);
}

// -- body and mind
function crPools(b, v) {
  const out = {};
  for (const [p, r] of Object.entries(b.pools)) {
    let raw = r.base;
    for (const [a, w] of Object.entries(r.w)) raw += w * (v[a] || 0);
    if (p === "mana") raw += r.cast_w * (v[r.cast] || 0) + r.other_w * Math.max(...r.mental.filter((m) => m !== r.cast).map((m) => v[m] || 0));
    out[p] = Math.max(1, Math.round(raw * (1 + r.pct) + r.flat));
  }
  return out;
}
function crStatsShape(v, skip) {                    // (f855) what ends creation: the shape, and the skip when ticked
  return JSON.stringify(skip ? Object.assign({}, v, { skip: true }) : v);
}
function crWeaponBest(b, v) {                       // (f389) the attribute the weapon goes by: the best of those it uses
  return Math.max(...b.weapon_attrs.map((a) => v[a]));
}

function crBody(card, b) {
  if (!cr.vals) cr.vals = Object.assign({}, b.values);
  const v = cr.vals;
  const left = b.total - Object.values(v).reduce((s, x) => s + x, 0);
  card.appendChild(el("h3", "", "Shape your attributes"));
  card.appendChild(el("div", "cr-hint", `Each starts at ${b.base} · at most ${b.cap} at the start · or describe it: "${b.describe}"`));
  const top = el("div", "cr-chips");
  top.appendChild(el("span", "cr-chip badge" + (left ? "" : " zero"), left ? `${left} point${left === 1 ? "" : "s"} left` : "every point placed"));
  const sug = el("button", "cr-chip", b.suggest_label); sug.type = "button"; sug.onclick = () => { cr.vals = Object.assign({}, b.suggested); crStay(sug); };
  const reset = el("button", "cr-chip", "Reset"); reset.type = "button"; reset.onclick = () => { cr.vals = null; for (const k of Object.keys(b.values)) b.values[k] = b.base; crStay(reset); };
  top.append(sug, reset);
  card.appendChild(top);
  if (b.weapon) {                                   // (f389) what they will wake with, and what it hits harder with
    const w = el("div", "cr-weapon");
    w.append(el("span", "", "You'll wake with "), el("b", "", b.weapon.name),
             el("span", "", " · hits harder with " + b.weapon.attrs.map((a) => a[0].toUpperCase() + a.slice(1)).join(" or ")));
    card.appendChild(w);
  }
  const rows = el("div", "cr-attrs");
  for (const r of b.rows) {
    const name = el("div", "an"); name.append(el("div", "lb", r.label), el("div", "ht", r.hint));
    const minus = el("button", "step", "−"), plus = el("button", "step", "+"); minus.type = plus.type = "button";
    minus.disabled = v[r.id] <= b.base; plus.disabled = v[r.id] >= b.cap || left <= 0;
    minus.onclick = () => { v[r.id] -= 1; crStay(minus); };
    plus.onclick = () => { v[r.id] += 1; crStay(plus); };
    const note = el("div", "nt" + (r.main ? " main" : ""), "");
    if (r.main) { note.append(el("b", "", "main"), document.createTextNode(" for your class")); } else note.textContent = r.note;
    if (r.weapon) note.append(el("span", "wp", (note.textContent ? " · " : "") + "your " + b.weapon.label.toLowerCase() + (r.main ? "" : " uses it")));
    rows.append(name, minus, el("div", "val", String(v[r.id])), plus, note);
  }
  card.appendChild(rows);
  card.appendChild(el("div", "cr-sep"));
  const pools = crPools(b, v), best = crWeaponBest(b, v), hit = b.hit[best], blow = b.blow[best];
  const derived = el("div", "cr-derived"); derived.appendChild(el("span", "", "You'd begin with"));
  for (const [label, val] of [["Health", pools.health], ["Stamina", pools.stamina], ["Mana", pools.mana],
                              [(b.weapon ? b.weapon.label : "Fist") + " blow", blow === undefined ? "" : blow],
                              ["Hit chance vs " + b.foe, hit === undefined ? "" : hit + "%"]]) {
    if (val === "") continue;
    const s = el("span", "dv"); s.append(document.createTextNode(label + " "), el("b", "", String(val))); derived.appendChild(s);
  }
  card.appendChild(derived);
  if (b.skip) {                                     // (f855) the first contract skipped by one choice, unticked until ticked
    const sk = el("label", "cr-skip"), box = el("input");
    box.type = "checkbox"; box.checked = !!cr.skip; box.onchange = () => { cr.skip = box.checked; };
    sk.append(box, el("span", "", b.skip.label));
    card.append(el("div", "cr-sep"), sk, el("div", "cr-hint", b.skip.under));
  }
  card.appendChild(el("div", "cr-sep"));
  const foot = el("div", "cr-foot");
  const go = el("button", "primary", b.button); go.type = "button"; go.disabled = left !== 0;
  go.onclick = () => crSend("create:stats " + crStatsShape(v, cr.skip));
  foot.appendChild(go); card.appendChild(foot);
}
