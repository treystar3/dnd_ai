"use strict";

// (c141) Both screens show the same working for a recorded hit.
function hitLines(h) {
  if (h.outcome === "heal") {
    const R = [["h", `${h.att} ${h.label} themselves`]];
    for (const [name, v] of h.extras || []) R.push(["", `  ${name}: ${v}`]);
    R.push(["h", h.final ? `Restored: ${h.final}` : h.figure.slice(1, -1)]);
    return R;
  }
  if ((h.parts || []).length) {                                     // (f371) a flurry: one attack of several strikes
    const word = { miss: "miss", graze: "glancing blow", hit: "hit", crit: "critical hit", phase: "passes through" };
    const R = [["h", `${h.att} ${h.label} ${h.dfn}: ${h.parts.length} strike${h.parts.length === 1 ? "" : "s"}`]];
    h.parts.forEach((p, i) => R.push(["", `  Strike ${i + 1}: ${word[p.outcome] || p.outcome}` + (p.final ? `, ${p.final} damage` : "")
      + (p.bleed ? ` +${p.bleed} from the open wound` : "") + (p.chance ? `  (needed ${p.need}, rolled ${p.roll})` : "")]));
    if ((h.planned || 0) > h.parts.length) R.push(["dim", `  ${h.planned - h.parts.length} more never came: the target was down`]);
    R.push(["h", `Dealt: ${h.final}`]);
    const first = h.parts.find((p) => p.base && p.base.base !== undefined);
    if (first) { R.push(["dim", `How strike ${h.parts.indexOf(first) + 1} was worked out:`]); for (const x of hitLines(first).slice(1)) R.push(x); }
    return R;
  }
  const L = [], b = h.base || {}, d = h.defence || {};
  const outcome = { miss: "miss", graze: "glancing blow", hit: "hit", crit: "critical hit", phase: "passes through" }[h.outcome] || h.outcome;
  L.push(["h", `${h.att} ${h.label} ${h.dfn}`]);
  if (h.chance) L.push(["", `To hit: needed ${h.need} or more (${h.chance}% chance), rolled ${h.roll} → ${outcome}`]);
  if (h.chance && (h.hit_steps || []).length > 1) {
    const sign = (v) => (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v);
    L.push(["dim", "  " + h.hit_steps.map(([n, v], i) => (i ? `${sign(v)} ${n}` : `${v} ${n}`)).join("  ") + `  =  ${h.chance}%`]);
  }
  if (h.chance && h.crit_need < 100 && h.outcome !== "phase") L.push(["dim", `Critical on ${h.crit_need} or more (${h.crit}%)`]);
  else L.push(["", `Result: ${outcome}`]);
  if (h.note) L.push(["dim", h.note]);
  if (h.outcome === "miss" || h.outcome === "phase") return L;
  if (b.base !== undefined) {
    const spell = b.kind === "spell", chan = b.kind === "channel";
    const parts = (b.parts || []).map(([n, v]) => `${n} ${v}`).join(" + ");
    let s;
    if (spell) s = `Base: ${parts}`;
    else s = `Base: ${chan && parts ? parts : `weapon ${b.weapon}`} + attribute ${b.attr}×${(b.attr_bonus / (b.attr || 1)).toFixed(2)} = ${b.attr_bonus}`;
    if (b.flat) s += ` + gear ${b.flat}`;
    L.push(["", s + `  =  ${b.base}`]);
    for (const [name, f] of h.steps || []) L.push(["", `  × ${f}  ${name}`]);
    if (b.pct) L.push(["", `  × ${(1 + b.pct / 100).toFixed(2)}  damage bonuses (+${b.pct}%)`]);
    if (spell) L.push(["", `  × ${b.magic}  spell attribute ${b.attr} (+${Math.round((b.magic - 1) * 100)}%)`]);
    else if (chan) L.push(["dim", `  (the spell part already includes × ${b.spell_mult} from your spell attribute)`]);
    L.push(["", `  × ${b.variance}  ${spell ? "the spell's variance" : chan ? "the strike's variance" : "the swing's variance"}`]);
    L.push(["", `Raw damage: ${b.total}`]);
  }
  if (d.reduction !== undefined) {
    const stat = d.kind === "magical" ? "ward" : "armour";
    L.push(["", `Defence (${d.kind}): ${d.who ? d.who + "'s " : ""}${stat} ${d.base_protection !== undefined ? d.base_protection : d.protection}`]);
    for (const [name, v] of d.prot_steps || []) L.push(["", `  ${v}  ${name}`]);
    if (d.base_protection !== undefined && (d.prot_steps || []).length) L.push(["", `  = ${d.protection} ${stat}`]);
    if (d.k !== undefined) {
      const raw = d.raw_reduction !== undefined ? d.raw_reduction : 100 * d.protection / Math.max(0.01, d.protection + d.k);
      L.push(["", `  ${d.protection} ${stat} = ${raw.toFixed(1)}% less damage` + (raw > d.reduction + 0.05 ? `, capped at ${d.reduction}%` : "")]);
    }
    for (const [name, v] of d.cuts || []) L.push(["", `  − ${v}  ${name}`]);
    if (!(d.cuts || []).length) L.push(["", "  nothing absorbed"]);
    L.push(["", `Taken after defence: ${d.after}`]);
  }
  for (const [name, v] of h.extras || []) L.push(["", `  ${name}: ${v}`]);
  L.push(["h", `Dealt: ${h.final}`]);
  return L;
}
