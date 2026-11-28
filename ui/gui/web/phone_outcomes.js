"use strict";

function handoffFacts(facts, words) {
  const number = value => new Intl.NumberFormat(undefined, {maximumFractionDigits: 2}).format(value);
  const change = (label, values, scale = 1, unit = "") => {
    if (Number.isFinite(values?.before) && Number.isFinite(values?.after))
      words.add(label + " " + number(values.before * scale) + unit + " → " + number(values.after * scale) + unit);
  };
  for (const [name, label] of [["health", "HP"], ["mana", "MP"], ["stamina", "SP"]])
    change(label, facts.pools?.[name]);
  change("Barrier", facts.shield);
  change("Health", facts.health_fraction, 100, "%");
  for (const name of ["strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"]) {
    if (Number.isFinite(facts.attributes?.[name]))
      words.add(name[0].toUpperCase() + name.slice(1) + " " + facts.attributes[name]);
  }
  if (Number.isFinite(facts.unspent_points)) words.add("Unspent points " + facts.unspent_points);
  if (facts.consumed === true) words.add("Item consumed");
  if (facts.consumed === false) words.add("No item consumed");
  if (Number.isFinite(facts.learned?.rank)) words.add("Spell learned: rank " + facts.learned.rank);
  if (facts.abandoned === true) words.add("Contract abandoned");
  if (facts.abandoned === false) words.add("No contract abandoned");
  if (facts.corrected === true) words.add("Tale corrected");
  if (facts.corrected === false) words.add("Tale unchanged");
  if (facts.quarry_marked && facts.quarry_label) words.add(facts.quarry_label);
  if (facts.from && facts.location) {
    if (facts.on_road) words.add("On the road");
    else if (facts.location === facts.from) words.add("Stayed in place");
    else if (facts.location === facts.destination) words.add("Reached destination");
    else words.add("Location changed");
  }
}

function renderHandoffOutcomes(container, receipts) {
  const states = {complete: "Completed", partial: "Partly completed", interrupted: "Interrupted",
    reserved: "Accepted", running: "In progress", failed: "Failed"};
  const ledger = {paid: "Paid", gained: "Gained", received: "Received", given: "Given", moved: "Arrived at",
    made: "Made", found: "Found", changed: "Changed", took: "Accepted", gathered: "Gathered", carried: "Carrying"};
  const fragment = document.createDocumentFragment();
  for (const receipt of receipts || []) {
    const words = new Set();
    let hasFacts = false;
    const reported = (receipt.operations || []).filter(op => !op.world && (op.result || op.did?.length ||
      op.rows?.length || Object.keys(op.result_facts || {}).length));
    for (const op of reported) {
      if (op.result) words.add(op.result);
      for (const deed of op.did || []) if (typeof deed === "string") words.add(deed);
      for (const row of op.rows || []) {
        const labels = row.facts || {};
        const details = [labels.amount, labels.what, labels.who].filter(Boolean);
        if (ledger[row.kind] && details.length) words.add([ledger[row.kind], ...details].join(" · "));
        else if (["paid", "received"].includes(row.kind) && Number.isFinite(row.amount))
          words.add(ledger[row.kind] + " " + row.amount + " copper");
      }
      if (op.result_facts && Object.keys(op.result_facts).length) {
        hasFacts = true;
        handoffFacts(op.result_facts, words);
      }
    }
    if (!states[receipt.state] || (!words.size && !hasFacts && receipt.state === "complete")) continue;
    const entry = document.createElement("p");
    const refused = receipt.state === "complete" && reported.length > 0 && reported.every(op => op.result_facts?.refused);
    entry.textContent = [refused ? states.failed : states[receipt.state], ...words].join("\n");
    fragment.appendChild(entry);
  }
  container.replaceChildren(fragment);
  return container.childElementCount;
}
