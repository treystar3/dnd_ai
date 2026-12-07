"use strict";

let trialEpoch = null, parkedTicket = null, heldDraft = null;
let desktopViewProof = null;
let pairingTimer = null, refreshingDevices = false;

function clearDesktopHandoff() {
  trialEpoch = null;
  parkedTicket = heldDraft = null;
  desktopViewProof = null;
  $("screen-parked").hidden = true;
  $("app").inert = false;
  $("phone-connect").hidden = $("parked-phone-settings").hidden = true;
  $("phone-pairing").close();
}

async function checkPhoneTrial(control) {
  if (!control || control.epoch === trialEpoch) return;
  trialEpoch = control.epoch;
  const reply = await api("/phone/status", {});
  if (control.epoch !== trialEpoch) return;
  const eligible = reply.ok && reply.data.eligible;
  $("phone-connect").hidden = $("parked-phone-settings").hidden = !eligible;
}

function displayScreenControl(event) {
  if (event.active || !event.control) return;
  if (!parkedTicket) heldDraft = { epoch: event.control.epoch, character: event.control.character_id, text: input.value };
  parkedTicket = event.control;
  desktopViewProof = null;
  state.prompt = false; state.question = null;
  updateInput();
  $("homepage").hidden = $("creation").hidden = true;
  $("app").inert = true;
  $("screen-parked").hidden = false;
  $("desktop-reclaim").disabled = false;
  checkPhoneTrial(event.control);
}

function restoreDesktopView(view) {
  if (!view.active || !view.snapshot) return;
  const snap = view.snapshot;
  desktopViewProof = view.ready;
  parkedTicket = null;
  $("screen-parked").hidden = true;
  $("app").inert = false;
  $("homepage").hidden = $("creation").hidden = true;
  clearGameView();
  state.prompt = false; state.question = null;
  for (const entry of snap.story) handle(entry.event);
  for (const group of Object.values(snap.panes)) for (const ev of group) handle(ev);
  if (snap.status) handle(snap.status);
  if (snap.fight) {
    handle({ k: "combat", data: snap.fight.data, omitted_hits: snap.fight.omitted_hits });
    if (snap.fight.ended) handle({ k: "combat_end" });
  }
  const recent = document.createElement("details"), summary = document.createElement("summary");
  summary.textContent = "Recent actions";
  const list = document.createElement("div");
  if (renderHandoffOutcomes(list, snap.outcomes)) {
    recent.append(summary, list);
    log.append(recent);
  }
  if (heldDraft && heldDraft.epoch === view.control.epoch && heldDraft.character === view.control.character_id)
    input.value = heldDraft.text;
  heldDraft = null;
  if (view.prompt) handle(view.prompt);
  else updateInput();
}

function pairingAction(label, device, action) {
  const button = document.createElement("button");
  button.type = "button"; button.textContent = label;
  button.onclick = async () => {
    button.disabled = true;
    const reply = await api("/phone/" + action, { device });
    if (!reply.ok) $("phone-message").textContent = "The device list changed. Check the current request.";
    if (reply.ok && action === "approve") {
      $("phone-pairing").close();
      return;
    }
    await refreshDevices();
  };
  return button;
}

async function refreshDevices() {
  if (refreshingDevices || !$("phone-pairing").open) return;
  refreshingDevices = true;
  try {
    const reply = await api("/phone/status", {});
    if (!reply.ok || !$("phone-pairing").open) return;
    const status = reply.data;
    const panel = $("phone-devices");
    // (c140) Keep controls under the player's finger while the approval list is unchanged.
    const version = JSON.stringify([status.pending, status.devices]);
    if (panel.dataset.version !== version) {
      panel.dataset.version = version; panel.replaceChildren();
      for (const [rows, action] of [[status.pending, "approve"], [status.devices, "revoke"]]) {
        for (const row of rows || []) {
          const line = document.createElement("p"), key = document.createElement("code");
          key.textContent = row.device.slice(0, 12);
          line.append(key, pairingAction(action === "approve" ? "Approve" : "Revoke", row.device, action));
          panel.append(line);
        }
      }
    }
    $("phone-invite").disabled = !status.eligible || !status.configured;
    $("phone-on").hidden = !status.eligible || !status.configured || status.enabled;
    $("phone-off").hidden = !status.enabled;
    if (!status.enabled || status.pending.length) $("phone-qr").hidden = true;
    if (!status.configured) $("phone-message").textContent = "Phone play needs a trusted HTTPS address on this PC. Configure lan.json in the phone profile.";
    else if (!status.eligible) $("phone-message").textContent = "Open a campaign in the phone trial to connect.";
    else if (status.pending.length) $("phone-message").textContent = "Match the device code on your phone, then approve it here.";
  } finally {
    refreshingDevices = false;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const dialog = $("phone-pairing");
  function showPairing() {
    $("phone-message").textContent = "Scan the QR code with your phone camera to pair on this network.";
    dialog.showModal(); refreshDevices();
    pairingTimer = setInterval(refreshDevices, 1000);
  }
  $("phone-connect").onclick = $("parked-phone-settings").onclick = showPairing;
  $("phone-done").onclick = () => dialog.close();
  dialog.onclose = () => {
    clearInterval(pairingTimer); pairingTimer = null;
    $("phone-qr").hidden = true; $("phone-qr").removeAttribute("src");
  };
  $("phone-invite").onclick = async () => {
    $("phone-invite").disabled = true;
    const enabled = await api("/phone/enable", {});
    const invite = enabled.ok && await api("/phone/invite", {});
    if (invite && invite.ok && dialog.open) {
      $("phone-qr").src = invite.data.qr; $("phone-qr").hidden = false;
      $("phone-message").textContent = "Scan this code, then approve the matching device below.";
    } else {
      $("phone-message").textContent = "The connection could not start. Check the hostname, certificate, and network settings on this PC.";
    }
    await refreshDevices();
  };
  $("phone-on").onclick = async () => {
    const reply = await api("/phone/enable", {});
    $("phone-message").textContent = reply.ok ? "Open the saved page on your paired phone." :
      "Check the hostname, certificate, and network settings on this PC.";
    await refreshDevices();
  };
  $("phone-off").onclick = async () => {
    const reply = await api("/phone/disable", {});
    $("phone-message").textContent = reply.ok ? "Phone play is off." : "Phone play could not be turned off.";
    await refreshDevices();
  };
  $("desktop-reclaim").onclick = async () => {
    const seen = parkedTicket;
    if (!seen) return;
    $("desktop-reclaim").disabled = true;
    const reply = await api("/phone/reclaim", { control: seen, request_id: crypto.randomUUID() });
    if (!reply.ok && parkedTicket === seen) {
      const latest = await api("/phone/status", {});
      if (latest.ok) displayScreenControl(latest.data.screen);
      $("desktop-reclaim").disabled = false;
    }
  };
});
