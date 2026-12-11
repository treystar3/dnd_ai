"use strict";

// (c141) Both screens draw the same game data and submit through their own current screen.

const GAME_PANES = [["Character", "#character"], ["Stats", "#stats"], ["Inventory", "#inventory"], ["Gear", "#gear"], ["Journal", "#journal"], ["Quests", "#quests"], ["Map", "#map"], ["Places", "#exits"],
  ["Party", "#party"], ["Standing", "#standing"], ["Story", "#arc"],
  ["Dungeon", "#dungeon"], ["Home", "#home"], ["Shop", "#shop"], ["Stash", "#stash"], ["Board", "#board"]];

function el(tag, cls, text) { const d = document.createElement(tag); if (cls) d.className = cls; if (text !== undefined) d.textContent = text; return d; }
function shopButton(label, command, enabled, sure) {
  const b = el("button", "shopbtn", label);
  b.dataset.ok = enabled ? "1" : "";
  b.disabled = !enabled;
  let armed = null;
  b.onclick = () => {
    if (sure && !armed) {                      // valuables take a second click
      b.textContent = "Sure?"; b.classList.add("on");
      armed = setTimeout(() => { armed = null; b.textContent = label; b.classList.remove("on"); }, 3000);
      return;
    }
    if (armed) clearTimeout(armed);
    runCommand(command, b);
  };
  return b;
}

function renderShop(d, side) {
  for (const c of d.deal || []) {                       // (f878) a deal card waiting: what would be sold, to whom, for how much
    side.appendChild(el("div", "h2", c.title));
    for (const r of c.rows) {
      const row = el("div", "shoprow"), box = el("div", "act"), mine = r.lots || [];
      // (f901) a row is a group of lots: [-] lowers its last lot, [+] raises its first with room, one at a time
      const less = [...mine].reverse().find((l) => l.qty > 0), more = mine.find((l) => l.qty < l.most);
      box.append(el("div", "pr", r.total_short),
        shopButton("-", less ? `#deal change ${c.id} ${less.uid} ${less.qty - 1}` : "", !!less),
        shopButton("+", more ? `#deal change ${c.id} ${more.uid} ${more.qty + 1}` : "", !!more));
      row.append(el("div", "info", r.name), box);
      side.appendChild(row);
    }
    side.appendChild(el("div", "dt", c.text));
    side.appendChild(el("div", "dimrow", c.note));
    const lots = c.lots.map((l) => [l.uid, l.qty].join(":")).join(" ");
    const act = el("div", "act");
    act.append(shopButton("Settle", `#deal settle ${c.id} ${lots} ${c.total}`, true, c.sure), shopButton("No deal", `#deal no ${c.id}`, true));
    side.appendChild(act);
  }
  side.appendChild(el("div", "purse", "Purse: " + d.purse));
  for (const s of d.sellers) {
    const h = el("div", "h2", s.name.toUpperCase());
    if (s.buys.length) h.appendChild(el("span", "sub", " buys " + s.buys.join(", ")));
    side.appendChild(h);
    if (!s.wares.length) side.appendChild(el("div", "dimrow", "Nothing for sale."));
    for (const w of s.wares) {
      const row = el("div", "shoprow"), info = el("div", "info");
      const wn = el("div", "nm"); wn.appendChild(named(w, w.name.replace(/^(a|an) /, ""))); info.appendChild(wn);
      if (w.detail) info.appendChild(el("div", "dt", tidy(w.detail)));
      if (w.note) info.appendChild(el("div", "warn", w.note));
      const buy = el("div", "act");
      buy.appendChild(el("div", "pr" + (w.afford ? "" : " poor"), w.price_short || w.price_text));
      buy.appendChild(shopButton("Buy", w.buy_command || `#shopbuy ${w.kind} ${s.id} ${w.key} ${w.price}`, w.afford));
      row.append(info, buy); side.appendChild(row);
    }
  }
  side.appendChild(el("div", "h2", "SELL FROM YOUR PACK"));
  if (!d.sell.length) side.appendChild(el("div", "dimrow", "No one here wants anything you carry."));
  for (const x of d.sell) {
    const row = el("div", "shoprow"), info = el("div", "info");
    const xn = el("div", "nm"); xn.appendChild(named(x, x.name)); info.appendChild(xn);
    info.appendChild(el("div", "dt", (x.detail ? tidy(x.detail) + " · " : "") + "to " + x.buyer_name));
    const act = el("div", "act");
    act.appendChild(el("div", "pr", x.total_short || x.total_text));
    act.appendChild(shopButton("Sell", `#shopsell ${x.buyer} ${x.uid} ${x.qty} ${x.total}`, true, x.legendary));
    row.append(info, act); side.appendChild(row);
  }
}

// ---------- gear panel: equip and unequip buttons, with a hover that compares the new piece to the one worn ----------
const tipMap = {};
function renderGear(d, side, {carriedFirst = false} = {}) {
  side.appendChild(el("div", "h2", "WORN"));
  if (d.disguise_status) side.appendChild(el("div", "lead", d.disguise_status));
  for (const s of d.slots) {
    const row = el("div", "shoprow"), info = el("div", "info");
    const nm = el("div", "nm");
    nm.appendChild(el("span", "slotname", s.label));
    nm.appendChild(el("span", s.item ? "gname " + rarityOf(s.item) : "gname empty", s.item ? s.item.name : "--"));
    info.appendChild(nm);
    if (s.item && s.item.detail) info.appendChild(el("div", "dt", tidy(s.item.detail)));
    if (!s.item && s.note) info.appendChild(el("div", "dt", "↳ " + s.note));
    if (s.can_disguise) {
      const form = el("form", "renamebox"), alias = el("input", "jsearch");
      alias.dataset.draft = "disguise:" + s.item.uid;
      alias.type = "text"; alias.placeholder = "Alias"; alias.required = true;
      alias.setAttribute("aria-label", `Alias for ${s.item.name}`);
      const bind = el("button", "shopbtn", "Use as disguise");
      bind.type = "submit"; bind.dataset.ok = "1";
      form.onsubmit = (event) => {
        event.preventDefault();
        const name = alias.value.trim();
        if (name) runCommand(`#disguise ${s.slot}@${s.item.uid} as ${name}`, bind);
      };
      form.append(alias, bind); info.appendChild(form);
    }
    row.appendChild(info);
    if (s.item) {
      const act = el("div", "act");
      act.appendChild(shopButton("Unequip", s.unequip_command || `#gearunequip ${s.slot}`, true));
      row.appendChild(act);
    }
    side.appendChild(row);
  }
  for (const line of d.sets || []) side.appendChild(el("div", "dimrow", line.trim()));
  const carried = document.createDocumentFragment();
  carried.appendChild(el("div", "h2", "CARRIED GEAR"));
  if (!d.carried.length) carried.appendChild(el("div", "dimrow", "You carry nothing you could wear."));
  for (const x of d.carried) {
    const row = el("div", "shoprow"), info = el("div", "info");
    const cn = el("div", "nm"); cn.appendChild(named(x, x.name)); info.appendChild(cn);
    info.appendChild(el("div", "dt", tidy(x.detail)));
    if (!x.ok) info.appendChild(el("div", "warn", x.reason));
    row.dataset.tip = x.uid; tipMap[x.uid] = x.compare;
    const act = el("div", "act");
    const b = shopButton("Equip", x.equip_command || `#gearequip ${x.uid}`, x.ok);
    if (!x.ok) { b.classList.add("locked"); b.title = x.reason; }
    act.appendChild(b); row.append(info, act); carried.appendChild(row);
  }
  if (carriedFirst && d.carried.length) side.prepend(carried);
  else side.appendChild(carried);
}

// ---------- map pane: the illustrated map of Meravia with fog of war; hover or tap a place for its levels, Go to travel; drag to pan, wheel to zoom ----------
let mapView = null;
function renderMap(d, side) {
  const NS = "http://www.w3.org/2000/svg";
  const mk = (tag, attrs, parent) => { const n = document.createElementNS(NS, tag); for (const k in attrs) n.setAttribute(k, attrs[k]); if (parent) parent.appendChild(n); return n; };
  const S = d.size || 1000;
  const here = d.nodes.find((n) => n.id === d.here);
  const byId = Object.fromEntries(d.nodes.map((n) => [n.id, n]));
  const xs = d.nodes.map((n) => n.x), ys = d.nodes.map((n) => n.y);
  const pad = 130;
  const fit = { x: Math.min(...xs) - pad, y: Math.min(...ys) - pad, w: Math.max(...xs) - Math.min(...xs) + 2 * pad, h: Math.max(...ys) - Math.min(...ys) + 2 * pad };
  const keep = mapView && mapView.here === d.here ? mapView.box : null;
  const fw = Math.max(fit.w, 300), fh = Math.max(fit.h, Math.round(fw * 0.7));                       // (f327) no forced square: the frame follows the known world
  const vb = keep || { x: fit.x - (fw - fit.w) / 2, y: fit.y - (fh - fit.h) / 2, w: fw, h: fh };
  if (!keep) { vb.x = Math.max(0, Math.min(S - vb.w, vb.x)); vb.y = Math.max(0, Math.min(S - vb.h, vb.y)); }      // ...and stays on the painted map
  const svg = mk("svg", { class: "mapsvg", viewBox: `${vb.x} ${vb.y} ${vb.w} ${vb.h}` });
  svg.style.aspectRatio = `${vb.w} / ${vb.h}`;
  // the painted map, then the fog over it with holes where you have been, along the roads you know and around places you have heard of
  mk("image", { href: d.image || "/map.jpg", x: 0, y: 0, width: S, height: S, preserveAspectRatio: "none" }, svg);
  const defs = mk("defs", {}, svg);
  const soft = mk("filter", { id: "mapsoft", filterUnits: "userSpaceOnUse", x: 0, y: 0, width: S, height: S }, defs);
  mk("feGaussianBlur", { stdDeviation: 11 }, soft);
  const fogMask = mk("mask", { id: "mapfog", maskUnits: "userSpaceOnUse", x: 0, y: 0, width: S, height: S }, defs);
  mk("rect", { x: 0, y: 0, width: S, height: S, fill: "white" }, fogMask);
  const holes = mk("g", { filter: "url(#mapsoft)", fill: "black" }, fogMask);
  const stamp = (pts, r, step) => {
    for (let i = 0; i + 1 < pts.length; i++) {
      const [x1, y1] = pts[i], [x2, y2] = pts[i + 1];
      const len = Math.hypot(x2 - x1, y2 - y1), n = Math.max(1, Math.ceil(len / step));
      for (let k = 0; k <= n; k++) mk("circle", { cx: x1 + (x2 - x1) * k / n, cy: y1 + (y2 - y1) * k / n, r }, holes);
    }
  };
  const pathOf = (e) => (e.path && e.path.length > 1 ? e.path : [[byId[e.a].x, byId[e.a].y], [byId[e.b].x, byId[e.b].y]]);
  for (const e of d.edges) stamp(pathOf(e), byId[e.a].state === "heard" || byId[e.b].state === "heard" ? 24 : 34, 18);
  for (const n of d.nodes) mk("circle", { cx: n.x, cy: n.y, r: n.state === "here" ? 92 : n.state === "visited" ? 74 : 40 }, holes);
  mk("rect", { x: 0, y: 0, width: S, height: S, class: "mapfog", mask: "url(#mapfog)" }, svg);
  // roads: solid black between settlements, dashed to wild places, a faint dotted line underground
  for (const e of d.edges) {
    const dim = byId[e.a].state === "heard" || byId[e.b].state === "heard";
    const pl = mk("polyline", { points: pathOf(e).map((p) => p.join(",")).join(" "), class: "maproad " + (e.under ? "under" : e.main ? "main" : "minor") + (dim ? " dim" : ""), "vector-effect": "non-scaling-stroke" }, svg);
    const label = `${byId[e.a].name} - ${byId[e.b].name}: ${e.label}`;
    mk("title", {}, pl).textContent = label;
    const road = mk("polyline", {points: pl.getAttribute("points"), class: "stubhit", "vector-effect": "non-scaling-stroke"}, svg);
    mapTarget(road, "road:" + JSON.stringify([e.a, e.b]), label, () => info.replaceChildren(el("div", "nm", label)));
  }
  // roads out to somewhere you do not know: a short dashed stub, no end
  for (const st of d.stubs || []) {
    const ln = mk("polyline", { points: `${st.x1},${st.y1} ${st.x2},${st.y2}`, class: "mapstub", "vector-effect": "non-scaling-stroke" }, svg);
    mk("title", {}, ln).textContent = `${st.label}: leads ${st.dir}, you do not know where it ends`;
    const hitln = mk("polyline", { points: `${st.x1},${st.y1} ${st.x2},${st.y2}`, class: "stubhit", "vector-effect": "non-scaling-stroke" }, svg);
    mapTarget(hitln, "way:" + st.dir, st.label, () => showRoad(st));
  }
  // places
  function mapTarget(node, key, label, inspect) {
    node.dataset.mapKey = key;
    node.addEventListener("click", event => {
      event.stopPropagation();
      if (moved) return;
      picked = picked === key ? null : key;
      info.dataset.selection = picked || "";
      svg.querySelector(".mapnode.pick")?.classList.remove("pick");
      if (picked) {
        node.closest(".mapnode")?.classList.add("pick");
        inspect();
      } else showInfo(null);
    });
    node.setAttribute("tabindex", "0");
    node.setAttribute("role", "button");
    node.setAttribute("aria-label", label);
    node.addEventListener("keydown", e => {
      if (e.key !== "Enter" && e.key !== " ") return;
      e.preventDefault(); moved = false;
      node.dispatchEvent(new MouseEvent("click", {bubbles: true}));
    });
  }
  const marks = [];
  const house = (g, x, y, k) => mk("path", { d: `M${x - 4 * k},${y + 3 * k}V${y - 1.5 * k}L${x},${y - 5.5 * k}L${x + 4 * k},${y - 1.5 * k}V${y + 3 * k}Z`, class: "ico" }, g);
  const info = el("div", "mapinfo");
  let picked = null;
  const showInfo = (n) => {
    info.textContent = "";
    if (!n) { info.appendChild(el("div", "dimrow", "Hover or tap a place for its level range, then use Go to travel there. A dashed stub is a road to somewhere you do not know. Tap empty map to clear.")); return; }
    const head = el("div", "nm", n.name);
    info.appendChild(head);
    info.appendChild(el("div", "dt", `${n.type} · ${n.region}`));
    if (n.levels) info.appendChild(el("div", "lv", n.levels));
    info.appendChild(el("div", "dt", n.state === "here" ? "You are here." : n.state === "heard" ? `Heard of, not yet visited · ${n.away} away` : `${n.away} away`));
    if (n.state !== "here") { const b = shopButton("Go", `#mapgo ${n.id}`, true, n.minutes >= 240); info.appendChild(b); }
    applyShopState();
  };
  const showRoad = (st) => {
    info.textContent = "";
    info.appendChild(el("div", "nm", st.label));
    info.appendChild(el("div", "dt", `A road leading ${st.dir}. You do not know where it ends.`));
    info.appendChild(shopButton("Go", `#maproad ${st.dir}`, true, false));
    applyShopState();
  };
  for (const n of d.nodes) {
    const g = mk("g", { class: "mapnode " + n.state + " t-" + n.type }, svg);
    const ico = mk("g", { class: "icons" }, g);
    if (n.type === "city") {
      mk("rect", { x: -9, y: -4, width: 18, height: 8, class: "ico" }, ico);
      for (const [tx, sz] of [[-7, 0.8], [7, 0.8], [0, 1.15]]) { mk("rect", { x: tx - 3 * sz, y: -9 * sz - 1, width: 6 * sz, height: 12 * sz, class: "ico" }, ico); }
      for (const dx of [-3, 3]) house(ico, dx, 7, 0.65);
    } else if (n.type === "town") { house(ico, -5, 1, 1); house(ico, 4, -1, 0.9); house(ico, 0, 4, 0.8); }
    else if (n.type === "village") { house(ico, -3, 1, 0.85); house(ico, 3.5, 0, 0.75); }
    else { mk("path", { d: "M-4,-4L4,4M4,-4L-4,4", class: "wild" }, ico); }
    if (n.state === "here") { mk("circle", { r: 15, class: "pulse" }, g); mk("circle", { r: 4.5, class: "youare" }, g); }
    const settle = ["city", "town", "village"].includes(n.type);
    const t = mk("text", { y: (n.type === "city" ? 20 : settle ? 15 : 12) + (n.state === "here" ? 8 : 0), "text-anchor": "middle", class: "lbl" + (settle ? "" : " wildlbl") }, g);
    t.textContent = n.name.replace(/^the /i, "");
    const hit = mk("circle", { r: 14, class: "hit" }, g);
    mapTarget(hit, "place:" + n.id, n.name, () => showInfo(n));
    // (c296) Touch generates a pointerenter before its click, while the finger still covers the map.
    hit.addEventListener("pointerenter", e => { if (e.pointerType === "mouse" && !e.buttons && !picked) showInfo(n); });
    marks.push({ g, n, t, settle });
  }
  // icons and text keep their size on screen whatever the zoom
  const relayout = () => {
    const k = vb.w / Math.max(1, svg.clientWidth || 480);
    for (const m of marks) {
      m.g.setAttribute("transform", `translate(${m.n.x} ${m.n.y}) scale(${k * 1.25})`);
      m.t.style.display = m.settle || m.n.state === "here" || vb.w < 520 ? "" : "none";
    }
  };
  // (c141) Two contacts zoom about the point between them; a stationary tap still reaches its place.
  const pointers = new Map();
  let gesture = null, moved = false;
  const contacts = () => {
    const [a, b = a] = pointers.values();
    return {x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, span: Math.hypot(a.x - b.x, a.y - b.y)};
  };
  const restart = () => { gesture = pointers.size ? {...contacts(), box: {...vb}} : null; };
  svg.addEventListener("pointerdown", e => {
    if (pointers.size >= 2) return;
    if (!pointers.size) moved = false;
    pointers.set(e.pointerId, {x: e.clientX, y: e.clientY});
    if (pointers.size === 2) moved = true;
    restart();
    e.target.setPointerCapture(e.pointerId);
  });
  svg.addEventListener("pointermove", e => {
    if (!pointers.has(e.pointerId)) return;
    pointers.set(e.pointerId, {x: e.clientX, y: e.clientY});
    const current = contacts(), rect = svg.getBoundingClientRect(), start = gesture.box;
    if (Math.hypot(current.x - gesture.x, current.y - gesture.y) > 4) moved = true;
    if (!moved || !rect.width || !rect.height) return;
    const width = gesture.span && current.span ? Math.max(60, Math.min(S * 2, start.w * gesture.span / current.span)) : start.w;
    vb.w = width; vb.h = start.h * width / start.w;
    vb.x = start.x + ((gesture.x - rect.left) * start.w - (current.x - rect.left) * vb.w) / rect.width;
    vb.y = start.y + ((gesture.y - rect.top) * start.h - (current.y - rect.top) * vb.h) / rect.height;
    svg.setAttribute("viewBox", [vb.x, vb.y, vb.w, vb.h].join(" "));
    mapView = {here: d.here, box: {...vb}};
    relayout();
  });
  const finish = e => { if (pointers.delete(e.pointerId)) restart(); };
  svg.addEventListener("pointerup", finish);
  svg.addEventListener("pointercancel", finish);
  svg.addEventListener("lostpointercapture", finish);
  svg.addEventListener("click", () => { if (moved) return; picked = null; delete info.dataset.selection; svg.querySelector(".mapnode.pick")?.classList.remove("pick"); showInfo(null); });
  svg.addEventListener("wheel", (e) => {
    e.preventDefault();
    const f = e.deltaY > 0 ? 1.15 : 1 / 1.15, r = svg.getBoundingClientRect();
    const px = vb.x + ((e.clientX - r.left) / r.width) * vb.w, py = vb.y + ((e.clientY - r.top) / r.height) * vb.h;
    vb.x = px - (px - vb.x) * f; vb.y = py - (py - vb.y) * f; vb.w *= f; vb.h *= f;
    svg.setAttribute("viewBox", `${vb.x} ${vb.y} ${vb.w} ${vb.h}`);
    mapView = { here: d.here, box: { ...vb } };
    relayout();
  }, { passive: false });
  side.appendChild(el("div", "dimrow", here ? (d.on_road ? `You are on the road, last in ${here.name}.` : `You are in ${here.name}.`) + " Unexplored lands are under fog." + (matchMedia("(pointer: fine)").matches ? " Drag to move, scroll to zoom." : "") : ""));
  const bar = el("div", "mapbar");
  const setView = (box) => { Object.assign(vb, box); svg.setAttribute("viewBox", `${vb.x} ${vb.y} ${vb.w} ${vb.h}`); mapView = { here: d.here, box: { ...vb } }; relayout(); };
  const b1 = el("button", "", "Find me"), b2 = el("button", "", "Whole map");
  b1.onclick = () => { if (here) setView({ x: here.x - 150, y: here.y - 150, w: 300, h: 300 }); };
  b2.onclick = () => setView({ x: 0, y: 0, w: S, h: S });
  bar.append(b1, b2);
  side.appendChild(bar);
  side.appendChild(svg);
  showInfo(null);
  side.appendChild(info);
  relayout();
}

// ---------- board pane: contracts to take (Accept runs the same code as typing it), the ones you hold, and requests from people here ----------
function availableActions(d, side) {
  if (!d.prepared_offers) return;
  const p = d.prepared_choices;
  if (!p) {
    side.appendChild(shopButton("Available actions", d.prepared_offers, true));
    return;
  }
  for (const choice of p.rows) {
    const row = el("div", "shoprow");
    row.append(el("div", "info", choice.label), shopButton("Choose", choice.input, true));
    side.appendChild(row);
  }
  if (p.back) side.appendChild(shopButton("Previous options", "Previous options", true));
  if (p.next) side.appendChild(shopButton("More options", "More options", true));
  side.appendChild(shopButton("Decline", "No", true));
}

function renderBoard(d, side) {
  availableActions(d, side);
  side.appendChild(el("div", "purse", d.member ? `Guild rank ${d.rank}` : "Not a guild member"));
  if (!d.member) {
    const row = el("div", "shoprow"), info = el("div", "info");
    info.appendChild(el("div", "nm", "Join the adventurers' guild"));
    info.appendChild(el("div", "dt", `Joining fee ${d.fee}. Contracts can only be taken by members.`));
    if (!d.clerk) info.appendChild(el("div", "warn", "The clerk must be here to sign you in."));
    else if (!d.fee_ok) info.appendChild(el("div", "warn", `You cannot afford the fee (purse ${d.purse}).`));
    const act = el("div", "act");
    act.appendChild(shopButton("Join", "#boardjoin", d.clerk && d.fee_ok));
    row.append(info, act); side.appendChild(row);
  }
  side.appendChild(el("div", "h2", d.hall ? "CONTRACT BOARD · " + d.hall.toUpperCase() : "CONTRACT BOARD"));
  if (!d.hall) side.appendChild(el("div", "dimrow", "There is no guild hall here. Each hall keeps its own board."));
  else if (!d.postings.length) side.appendChild(el("div", "dimrow", "Nothing posted."));
  for (const q of d.postings) {
    const row = el("div", "shoprow"), info = el("div", "info");
    info.appendChild(el("div", "nm", `[${q.letter}] ${q.title}`));
    if (q.for) info.appendChild(el("div", "dt", q.for));                 // (f322) who asked, and why
    if (q.trip) info.appendChild(el("div", "dt", q.trip));
    info.appendChild(el("div", "dt", `${q.reward} · ${q.xp} XP`));
    if (q.why) info.appendChild(el("div", "warn", q.why));
    const act = el("div", "act");
    const b = shopButton("Accept", `#boardaccept ${q.id}`, q.ok);
    if (q.why) b.title = q.why;
    act.appendChild(b);
    row.append(info, act); side.appendChild(row);
  }
  if (d.requests.length) side.appendChild(el("div", "h2", "REQUESTS FROM PEOPLE HERE"));
  for (const r of d.requests) {
    const row = el("div", "shoprow"), info = el("div", "info");
    info.appendChild(el("div", "nm", `[${r.letter}] ${r.title}`));
    info.appendChild(el("div", "dt", `asked by ${r.name}`));
    info.appendChild(el("div", "dt", `${r.reward} · ${r.xp} XP`));
    const act = el("div", "act");
    act.appendChild(shopButton("Accept", `#boardrequest ${r.npc}`, true));
    row.append(info, act); side.appendChild(row);
  }
  if (d.hall && d.hires) {
    side.appendChild(el("div", "h2", "ADVENTURERS LOOKING FOR WORK"));
    if (!d.hires.length) side.appendChild(el("div", "dimrow", d.member ? (d.lesson ? "Nobody else, while Maren is showing you the ropes." : "Nobody is free this week.") : "Join the guild to hire adventurers."));
    for (const h of d.hires) {
      const row = el("div", "shoprow"), info = el("div", "info");
      info.appendChild(el("div", "nm", `${h.name} · ${h.who}, rank ${h.rank}, level ${h.level}`));
      info.appendChild(el("div", "dt", `${h.blurb}; ${h.temper} · ${h.fee}`));
      if (h.kit) info.appendChild(el("div", "dt", `Can use: ${h.kit}`));          // (f396) what they can do in a fight
      if (h.why) info.appendChild(el("div", "warn", h.why));
      const act = el("div", "act");
      const b = shopButton("Hire", `#boardhire ${h.id}`, h.ok);
      if (h.why) b.title = h.why;
      act.appendChild(b);
      row.append(info, act); side.appendChild(row);
    }
  }
  side.appendChild(el("div", "h2", "YOUR CONTRACTS"));
  if (!d.held.length) side.appendChild(el("div", "dimrow", "You hold no contracts or requests."));
  for (const q of d.held) {
    const row = el("div", "shoprow"), info = el("div", "info");
    info.appendChild(el("div", "dt", q.line));
    const act = el("div", "act");
    act.appendChild(shopButton("Abandon", `#boardabandon ${q.id}`, true, true));
    row.append(info, act); side.appendChild(row);
  }
}

// ---------- places pane: where you can go from here, with walking times and Go buttons (same travel code as typing it) ----------
function renderPlaces(d, side) {
  availableActions(d, side);
  if (!d.here) { side.appendChild(el("div", "dimrow", "You don't know your way anywhere from here.")); return; }
  side.appendChild(el("div", "purse", `${d.here_name} · ${d.town}`));
  const block = (title, rows) => {
    side.appendChild(el("div", "h2", title));
    if (!rows.length) side.appendChild(el("div", "dimrow", "Nowhere else."));
    for (const r of rows) {
      const row = el("div", "shoprow"), info = el("div", "info");
      info.appendChild(el("div", "nm", r.name));
      info.appendChild(el("div", "dt", (r.state === "heard" ? "heard of · " : "") + r.away));
      const act = el("div", "act");
      act.appendChild(shopButton("Go", `#goto ${r.id}`, true, r.minutes >= 240));
      row.append(info, act); side.appendChild(row);
    }
  };
  block("IN " + d.town.toUpperCase(), d.local);
  block("FURTHER AFIELD", d.far);
  if (d.sights && d.sights.length) block("ON THE ROADS", d.sights);          // (f702) what was seen on a road, kept where it was
  if (d.roads && d.roads.length) {
    side.appendChild(el("div", "h2", "ROADS OUT"));
    for (const r of d.roads) {
      const row = el("div", "shoprow"), info = el("div", "info");
      info.appendChild(el("div", "nm", r.name));
      info.appendChild(el("div", "dt", `leads ${r.dir} · you do not know where it ends`));
      const act = el("div", "act");
      act.appendChild(shopButton("Go", `#goroad ${r.dir}`, true, false));
      row.append(info, act); side.appendChild(row);
    }
  }
}

// ---------- party pane: companions (with a rename field) and hired adventurers ----------
function renderParty(d, side) {
  side.appendChild(el("div", "h2", "COMPANIONS"));
  if (!d.companions.length) side.appendChild(el("div", "dimrow", "You have no companions."));
  for (const m of d.companions) {
    const row = el("div", "shoprow party"), info = el("div", "info");
    const nm = el("div", "nm");
    nm.appendChild(el("span", m.ok ? "gname" : "gname empty", m.name));
    nm.appendChild(el("span", "slotname", `${m.role} · lv ${m.level}`));
    info.appendChild(nm);
    if (m.note) info.appendChild(el("div", "dt", m.note));
    info.appendChild(el("div", "dt", `${m.hp} health · ${m.damage} damage · ${m.armor} armor · ${m.ward} ward`));
    info.appendChild(el("div", m.ok ? "dt" : "warn", m.state));
    const edit = el("div", "renamebox");
    const input = el("input", "jsearch");
    input.dataset.draft = "rename:" + m.id;
    input.type = "text"; input.maxLength = 24; input.placeholder = "New name…";
    const go = () => { const v = input.value.trim(); if (v) runCommand(`#compname ${m.id} ${v}`, input); };
    input.addEventListener("keydown", (e) => { if (e.key === "Enter") go(); });
    const b = shopButton("Rename", "", true);
    b.onclick = go;
    edit.append(input, b);
    info.appendChild(edit);
    row.appendChild(info); side.appendChild(row);
  }
  side.appendChild(el("div", "h2", "ADVENTURERS"));
  if (!d.adventurers.length) side.appendChild(el("div", "dimrow", "No hired adventurers."));
  for (const a of d.adventurers) {
    const row = el("div", "shoprow"), info = el("div", "info");
    info.appendChild(el("div", "nm", a.name));
    info.appendChild(el("div", "dt", `${a.role} · rank ${a.rank} · level ${a.level}`));
    if (a.kit) info.appendChild(el("div", "dt", `Can use: ${a.kit}`));               // (f396) what they can do in a fight
    if (a.doing) info.appendChild(el("div", "dt", a.doing));                          // (f651) one held back alone
    if (a.bond) {
      info.appendChild(el("div", "dt", `${a.bond} · ${a.health}% health`));
      info.appendChild(el("div", "dt", a.temper));
      if (a.line) info.appendChild(el("div", "dt", `Line they hold: ${a.line}`));
      if (a.promote) info.appendChild(el("div", "warn", `Ready for promotion: ${a.promote} (say "promote ${a.name.split(" ")[0]}")`));
    }
    if (a.tip) { row.dataset.tip = "adv:" + a.name; tipMap["adv:" + a.name] = a.tip; }
    row.appendChild(info); side.appendChild(row);
  }
  if (d.mode) side.appendChild(el("div", "dimrow", "They are " + d.mode + "."));
  for (const post of d.posts || []) side.appendChild(el("div", "dimrow", post));
}

// ---------- stats pane: every number combat uses, in sections, each row with where it comes from ----------
function renderStats(d, side) {
  side.appendChild(el("div", "h2", d.title.toUpperCase()));
  if (d.unspent > 0) side.appendChild(el("div", "pts", `${d.unspent} attribute point${d.unspent === 1 ? "" : "s"} to spend (Character pane)`));
  for (const sec of d.sections) {
    side.appendChild(el("div", "h2", sec.title.toUpperCase()));
    if (sec.title === "Attributes") {
      const box = el("div", "attrs");
      for (const r of sec.rows) {
        const cell = el("div", "attr");
        cell.appendChild(el("span", "an", r[0].slice(0, 3).toUpperCase()));
        cell.appendChild(el("span", "av", String(r[1])));
        box.appendChild(cell);
      }
      side.appendChild(box);
      continue;
    }
    for (const [label, value, note] of sec.rows) {
      const row = el("div", "shoprow stat"), info = el("div", "info");
      const nm = el("div", "nm");
      nm.appendChild(el("span", "slotname", label));
      nm.appendChild(el("span", "gname", String(value)));
      info.appendChild(nm);
      if (note) info.appendChild(el("div", "dt", note));
      row.appendChild(info); side.appendChild(row);
    }
  }
}

// ---------- journal pane: people grouped by town (here and last first) with a search over people and what you have learned ----------
let journalQuery = "";
const journalOpen = new Set();         // journal entries opened with a click; they stay open across redraws (f301)
function renderJournal(d, side) {
  // (f301) every entry is a name; a click opens what is known of it, another click closes it - easier to look through a long campaign
  const search = el("input", "jsearch");
  search.type = "search"; search.placeholder = "Search people and what you've learned…"; search.value = journalQuery;
  const body = el("div", "jbody");
  side.append(search, body);
  const titleOf = (t) => {                     // its first sentence, cut at about eight words
    const all = t.replace(/\s+/g, " ").trim().replace(/[.!]$/, "");
    const first = all.split(/\. | - /)[0];
    const words = first.split(" ");
    return words.length > 8 ? words.slice(0, 8).join(" ").replace(/[,;:]$/, "") + "…" : first + (first.length < all.length ? "…" : "");
  };
  const entry = (key, title, detail, cls) => {
    const row = el("div", "prow jentry" + (cls ? " " + cls : "") + (journalOpen.has(key) ? " open" : ""));
    row.appendChild(el("div", "pn", title));
    if (journalOpen.has(key) || journalQuery.trim()) row.appendChild(el("div", "pr2", detail));
    row.tabIndex = 0;
    row.setAttribute("role", "button");
    row.setAttribute("aria-expanded", String(journalOpen.has(key) || Boolean(journalQuery.trim())));
    row.onclick = () => {
      journalOpen.has(key) ? journalOpen.delete(key) : journalOpen.add(key);
      draw();
      Array.from(body.querySelectorAll("[data-entry]")).find(node => node.dataset.entry === key)?.focus({preventScroll: true});
    };
    row.dataset.entry = key;
    row.onkeydown = event => {
      if (event.key === "Enter" || event.key === " ") { event.preventDefault(); row.click(); }
    };
    return row;
  };
  const draw = () => {
    const q = journalQuery.trim().toLowerCase();
    body.textContent = "";
    body.appendChild(el("div", "h2", "PEOPLE YOU'VE MET"));
    let shown = 0;
    for (const g of d.groups) {
      const people = g.people.filter((p) => !q || `${p.name} ${p.role} ${p.place} ${g.town} ${p.line}`.toLowerCase().includes(q));
      if (!people.length) continue;
      const h = el("div", "town", g.town);
      if (g.tag) h.appendChild(el("span", "tag", g.tag));
      body.appendChild(h);
      for (const p of people) { body.appendChild(entry("p:" + g.town + ":" + p.name, p.name, p.line)); shown++; }
    }
    if (!shown) body.appendChild(el("div", "dimrow", q ? "No one matches." : "No one yet."));
    const heard = (d.heard || []).filter((p) => !q || `${p.name} ${p.by} ${p.line}`.toLowerCase().includes(q));
    if (heard.length) {
      body.appendChild(el("div", "h2", "PEOPLE YOU'VE HEARD OF"));
      for (const p of heard) body.appendChild(entry("h:" + p.name, p.name, `Mentioned by ${p.by}: "${p.line}"`, "heard"));
    }
    const matters = (d.matters || []).filter((m) => !q || `${m.title} ${m.place} ${m.standing} ${m.found.join(" ")}`.toLowerCase().includes(q));
    if (matters.length) {                       // (f317) the matters you have touched: what you have found of each, nothing you have not
      body.appendChild(el("div", "h2", "MATTERS"));
      for (const m of matters) {
        const detail = (m.found.length ? m.found.map((f) => "- " + f).join("\n") : "You have seen it, and found nothing yet.") + "\n(" + m.standing + ")";
        body.appendChild(entry("m:" + m.title, `${m.title} - ${m.place}`, detail));
      }
    }
    body.appendChild(el("div", "h2", "THINGS YOU'VE LEARNED"));
    const facts = d.facts.filter((f) => !q || f.toLowerCase().includes(q));
    if (!facts.length) body.appendChild(el("div", "dimrow", q ? "Nothing matches." : "Nothing yet."));
    for (const f of facts) body.appendChild(entry("f:" + f, titleOf(f), f.replace(/\s+/g, " ")));
    const hist = d.history.filter((f) => !q || f.toLowerCase().includes(q));
    if (hist.length) {
      body.appendChild(el("div", "h2", "ITEMS DELIVERED OR LET GO"));
      for (const f of hist) body.appendChild(entry("i:" + f, titleOf(f), f));
    }
  };
  search.oninput = () => { journalQuery = search.value; draw(); };
  draw();
}

// ---------- (f327) rows shared by the inventory, stash and home panes: a name, what it does, what it is worth, a button when there is an action
// (f328) a name takes its rarity's colour: uncommon green, rare blue, epic purple, legendary gold with its star
const RARE = { uncommon: "r-uncommon", rare: "r-rare", epic: "r-epic", legendary: "leg" };
const rarityOf = (x) => (x && (RARE[x.rarity] || (x.legendary ? "leg" : ""))) || "";
const named = (x, text) => el("span", rarityOf(x), (rarityOf(x) === "leg" && !/^★/.test(text) ? "★ " : "") + text);
const tidy = (t) => (t || "").replace(/^(consumable|food|herb|material|gear|key|trade good) - /, "").replace(/^lv (\d+) (?=\S)/, "lv $1 · ");
const cap1 = (t) => (t ? t[0].toUpperCase() + t.slice(1) : t);
function itemRow(x, actor) {
  const row = el("div", "row2"), info = el("div", "info"), nm = el("div", "nm");
  if (x.n) nm.appendChild(el("span", "idx", String(x.n)));
  nm.appendChild(named(x, x.name));
  if (x.qty > 1) { nm.appendChild(document.createTextNode(" ")); nm.appendChild(el("span", "pill", "×" + x.qty)); }
  info.appendChild(nm);
  if (x.detail) info.appendChild(el("div", "dt", tidy(x.detail)));
  if (x.flavour) info.appendChild(el("div", "q", `"${x.flavour}"`));
  row.appendChild(info);
  const act = el("div", "act");
  if (x.value) { const v = el("div", "val", x.value); if (x.qty > 1) v.appendChild(el("span", "ea", "each")); act.appendChild(v); }
  if (actor && x.use) act.appendChild(shopButton("Use", `#useitem @lot ${encodeURIComponent(actor)} ${encodeURIComponent(x.uid)}`, true));
  if (act.children.length) row.appendChild(act);
  return row;
}
function capRow(label, now, top, color) { const r = el("div", "crow wide"); r.append(el("span", "lbl", label), bar(now, top, color || "--accent"), el("span", "num", `${now}/${top}`)); return r; }
function purse(text, sub) { const p = el("div", "purse", text); if (sub) p.appendChild(el("span", "sub", " · " + sub)); return p; }
function h2(text, sub) { const h = el("div", "h2", text); if (sub) h.appendChild(el("span", "sub", sub)); return h; }

// ---------- inventory pane: the pack by kind, with Use on anything drinkable or edible; worn gear is the Gear pane's ----------
function renderInventory(d, side) {
  side.appendChild(purse(d.purse));
  side.appendChild(capRow("PACK", d.count, d.cap));
  for (const g of d.groups) {
    const rows = d.items.filter((x) => x.group === g);
    if (!rows.length) continue;
    side.appendChild(h2(g.toUpperCase()));
    for (const x of rows) side.appendChild(itemRow(x, d.actor));
  }
  if (!d.items.length) side.appendChild(el("div", "dimrow", "Your pack is empty."));
  if (d.equipped?.length) {
    side.appendChild(h2("EQUIPPED"));
    for (const worn of d.equipped) {
      const row = el("div", "row2");
      row.append(el("span", "nm", worn.name), el("span", "dimrow", worn.slot));
      side.appendChild(row);
    }
  }
  if ((d.carried || []).length) {                                          // (f592) things in the world carried in hand
    side.appendChild(h2("CARRIED IN HAND", "no pack slots · say 'drop' to set one down"));
    for (const k of d.carried) {
      const row = el("div", "row2"), info = el("div", "info");
      info.appendChild(el("div", "nm", k.name));
      if (k.detail) info.appendChild(el("div", "dt", k.detail));
      row.appendChild(info); side.appendChild(row);
    }
  }
  if (d.keys.length) {
    side.appendChild(h2("KEY ITEMS", "no slots · kept through death"));
    for (const k of d.keys) {
      const row = el("div", "row2"), info = el("div", "info"), nm = el("div", "nm");
      nm.appendChild(el("span", "pill" + (k.kind === "quest" ? " quest" : ""), k.kind)); nm.appendChild(document.createTextNode(" " + k.name));
      info.appendChild(nm); info.appendChild(el("div", "dt", k.detail + (k.source ? " · " + k.source : "")));
      row.appendChild(info); side.appendChild(row);
    }
  }
  side.appendChild(el("div", "hint", "Say it: drink a draught, drop the hides, sell the pelts to the hunter, brew a tonic… What you wear is in the Gear pane; your item box in Stash."));
}

// ---------- stash pane: the item box ----------
function renderStash(d, side) {
  side.appendChild(purse("Item box", d.where));
  side.appendChild(capRow("SLOTS", d.count, d.cap));
  if (!d.reachable) side.appendChild(el("div", "dimrow warn", "Not reachable from here: find an inn with storage, a guild hall with a strongroom, or your own house."));
  side.appendChild(h2("STORED"));
  if (!d.items.length) side.appendChild(el("div", "dimrow", "Nothing stored."));
  for (const x of d.items) side.appendChild(itemRow(x, false));
  side.appendChild(el("div", "hint", "Say 'put the longsword in the box' or 'take the bow out'. The box is in every inn with storage and in each home you own."));
}

// ---------- quests pane: what you hold, how far along, how long is left; the next rank as bars ----------
function renderQuests(d, side) {
  availableActions(d, side);
  side.appendChild(purse(d.rank ? `Guild rank ${d.rank.rank}` : "Not a guild member"));
  side.appendChild(h2("IN HAND"));
  const agreements = d.agreements || [];
  if (!d.rows.length && !agreements.length) side.appendChild(el("div", "dimrow", "You have no contracts or requests in hand."));
  for (const line of agreements) side.appendChild(el("div", "dimrow", line));
  for (const q of d.rows) {
    const row = el("div", "row2"), info = el("div", "info");
    info.appendChild(el("div", "nm", `[${q.letter}] ${q.title}`));
    info.appendChild(el("div", "dt", q.for || (q.guild ? "guild contract" : "a request")));
    const pills = el("div", "pills");
    pills.appendChild(el("span", "pill" + (q.ready ? " gold" : /^\d+\/\d+$/.test(q.status) ? " ok" : ""), q.status));
    info.appendChild(pills);
    const act = el("div", "act"); act.appendChild(shopButton("Abandon", `#questabandon ${q.id}`, true, true));
    row.append(info, act); side.appendChild(row);
  }
  if (d.rank && d.rank.next) {
    side.appendChild(h2("THE NEXT RANK", d.rank.next));
    for (const n of d.rank.needs) { const r = el("div", "req"); r.append(el("span", "lb", n.label), bar(Math.min(n.now, n.top), n.top, "--xp"), el("span", "num", `${n.now}/${n.top}`)); side.appendChild(r); }
    const r = el("div", "req"); r.append(el("span", "lb", "a trial"), el("span", "txt", d.rank.trial ? "you qualify: ask for the trial at a guild hall" : `against an examiner of rank ${d.rank.next}`)); side.appendChild(r);
  } else if (d.rank) side.appendChild(el("div", "dimrow", "There is no higher rank."));
}

// ---------- dungeon pane: the floors as bars ----------
function renderDungeon(d, side) {
  side.appendChild(purse(cap1(d.name)));
  const lead = el("div", "lead"); lead.append(`A ${d.theme} beneath ${d.beneath} · remade in `, el("b", "", `${d.remade_days} day${d.remade_days === 1 ? "" : "s"}`)); side.appendChild(lead);
  side.appendChild(h2("FLOORS"));
  for (const f of d.floors) {
    const m = el("div", "meter" + (d.on_floor === f.n ? " here" : "")), lb = el("span", "lb", `Floor ${f.n} `); lb.appendChild(el("span", "pill", f.letter));
    m.append(lb, bar(f.done, f.total, f.done >= f.total ? "--sp" : "--accent"), el("span", "num", `${f.done}/${f.total}`));
    if (f.boss) m.appendChild(el("span", "pill warn", "boss"));
    side.appendChild(m);
    if (f.sense) side.appendChild(el("div", "dimrow sense", "you sense: " + f.sense));
  }
  side.appendChild(el("div", "hint", d.on_floor ? `You are on floor ${d.on_floor}. Say 'go down' to press on, or 'climb out' to leave.` : "Say 'go down' at the entrance to delve. Your progress is kept until the place is remade."));
}

// ---------- home pane: what you own, what is for sale, the upgrades ----------
function renderHome(d, side) {
  if (!d.owned.length) side.appendChild(el("div", "dimrow", "You own no property yet."));
  for (const h of d.owned) {
    side.appendChild(purse(cap1(h.name), h.town));
    side.appendChild(el("div", "lead", (h.ruined ? "In ruins · " : "") + `yours since day ${h.day}` + (h.upgrades.length ? " · " + h.upgrades.map(cap1).join(", ") : "")));
  }
  if (d.for_sale) {
    side.appendChild(h2("FOR SALE HERE"));
    const row = el("div", "row2"), info = el("div", "info");
    info.appendChild(el("div", "nm", cap1(d.for_sale.name)));
    info.appendChild(el("div", "dt", "A land agent handles it; say 'buy a house'."));
    const act = el("div", "act"); act.appendChild(el("div", "val", d.for_sale.price));
    row.append(info, act); side.appendChild(row);
  }
  if (d.here) {
    side.appendChild(h2("UPGRADES"));
    for (const u of d.upgrades) {
      const row = el("div", "row2" + (u.state === "far" ? " far" : "")), info = el("div", "info"), nm = el("div", "nm", cap1(u.name));
      if (u.state === "built") { nm.appendChild(document.createTextNode(" ")); nm.appendChild(el("span", "pill ok", "built")); }
      info.append(nm, el("div", "dt", u.text)); row.appendChild(info);
      if (u.state !== "built") { const act = el("div", "act"); act.appendChild(el("div", "val" + (u.state === "far" ? " dim" : ""), u.state === "far" ? "far lands only" : u.price)); row.appendChild(act); }
      side.appendChild(row);
    }
    side.appendChild(el("div", "hint", `Say 'buy a hearth' (or garden, workshop, strongroom) to build one. Your purse: ${d.purse}.`));
  } else side.appendChild(el("div", "hint", `Your purse: ${d.purse}.`));
}

// ---------- standing pane: how this town regards you, what is said of you, the other towns, your titles ----------
function meterRow(label, value, word, scale) {
  const m = el("div", "meter sym"); m.appendChild(el("span", "lb", label));
  const t = el("div", "track"), pct = Math.min(50, Math.abs(value) / scale * 50);
  if (value > 0) { const f = el("div", "fillp"); f.style.width = pct + "%"; t.appendChild(f); }
  else if (value < 0) { const f = el("div", "filln"); f.style.width = pct + "%"; t.appendChild(f); }
  m.append(t, el("span", "wd", word)); return m;
}
function renderStanding(d, side) {
  if (d.wild) side.appendChild(el("div", "dimrow", "Nobody out here keeps a tally of you."));
  else {
    side.appendChild(purse(d.town));
    side.appendChild(meterRow("Townsfolk", d.value, d.word, 50));
    for (const g of d.groups) side.appendChild(meterRow(g.name, g.value, g.word, 100));
    if (!d.groups.length) side.appendChild(el("div", "dimrow", "No group here has formed an opinion of you yet."));
    if (d.notices && d.notices.length) {
      side.appendChild(h2("WATCH NOTICES"));
      for (const notice of d.notices) side.appendChild(el("div", "lead", `${notice.name} · ${notice.fine_text} fine`));
    }
    side.appendChild(h2("WHAT IS SAID ABOUT YOU"));
    if (!d.rumors.length) side.appendChild(el("div", "dimrow", "Nobody here is talking about you."));
    for (const r of d.rumors) {
      const row = el("div", "row2"), info = el("div", "info"); info.appendChild(el("div", "tale", r.text)); row.appendChild(info);
      const act = el("div", "act"); act.appendChild(shopButton("Correct", `#correct ${r.n} ${r.deed}`, true)); row.appendChild(act);
      side.appendChild(row);
    }
    if (d.rumors.length) side.appendChild(el("div", "hint", "A tale that is wrong can be set straight: Correct tries to, with whoever is here to hear it."));
  }
  if (d.elsewhere.length) { side.appendChild(h2("ELSEWHERE")); for (const e of d.elsewhere) side.appendChild(meterRow(e.name, e.value, e.word, 50)); }
  if (d.titles.length) { side.appendChild(h2("TITLES")); side.appendChild(el("div", "lead", d.titles.join(" · "))); }
}

function bar(now, top, color) {
  const pct = top ? Math.max(0, Math.min(100, (100 * now) / top)) : 0;
  const t = el("div", "cbar"), f = el("div", "cfill"); f.style.width = pct + "%"; f.style.background = `var(${color})`;
  t.appendChild(f); return t;
}

const gamePaneRenderers = new Map([
  ["shop", renderShop],
  ["gear", renderGear],
  ["map", renderMap],
  ["board", renderBoard],
  ["places", renderPlaces],
  ["party", renderParty],
  ["stats", renderStats],
  ["journal", renderJournal],
  ["inventory", renderInventory],
  ["stash", renderStash],
  ["quests", renderQuests],
  ["dungeon", renderDungeon],
  ["home", renderHome],
  ["standing", renderStanding],
]);
