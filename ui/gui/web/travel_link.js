"use strict";

// (f961) Keep the browser on the game's current question through sleep, reloads and lost replies.
(() => {
  const boot = document.currentScript.dataset;
  window.TOKEN = boot.token;
  window.DESKTOP_SCREEN = boot.screen;
  window.MERAVIA_TRAVEL = true;
  const note = document.createElement("div");
  note.setAttribute("role", "status");
  note.style.cssText = "position:fixed;z-index:300;left:5%;right:5%;top:calc(12px + env(safe-area-inset-top));padding:12px;background:var(--bg);color:var(--ink);border:1px solid var(--accent);border-radius:10px;text-align:center;box-shadow:0 5px 24px #0007";
  document.body.append(note);
  note.hidden = true;
  let stopped = false, retrying = false, poll = null, uncertain = null;
  function tell(text, refresh=false) {
    note.textContent = text;
    note.hidden = !text;
    if (refresh) {
      const button = document.createElement("button");
      button.textContent = "Reopen";
      button.style.marginLeft = "0.5em";
      button.onclick = () => location.replace("/");
      note.append(button);
    }
  }
  function stale() {
    stopped = true;
    state.prompt = false;
    updateInput();
    tell("This page is out of date.", true);
  }
  const draftKey = "meravia.travel.draft";
  function remember() {
    if (!state.question?.revision || !state.prompt) return;
    const creation = !$("creation").hidden;
    const draft = {revision:state.question.revision, session:boot.token,
      words:creation ? $("crinput").value : input.value};
    if (creation) {
      draft.choices = {picks:cr.picks, filter:cr.filter, who:cr.who, vals:cr.vals, skip:cr.skip};
      draft.answer = document.querySelector("#crcard .cr-text")?.value;
      draft.top = $("creation").scrollTop;
    }
    try { sessionStorage.setItem(draftKey, JSON.stringify(draft)); } catch {}
  }
  function restore(ready) {
    let draft;
    try { draft = JSON.parse(sessionStorage.getItem(draftKey)); } catch {}
    if (!draft || !ready || draft.revision !== ready || draft.session !== boot.token) return;
    if (!$("creation").hidden && draft.choices && cr.d) {
      Object.assign(cr, draft.choices);
      showCreation(cr.d);
      $("crinput").value = draft.words;
      const answer = document.querySelector("#crcard .cr-text");
      if (answer && draft.answer) {
        answer.value = draft.answer;
        answer.dispatchEvent(new Event("input"));
      }
      $("creation").scrollTop = draft.top;
    } else if ($("homepage").hidden && $("creation").hidden) {
      input.value = draft.words;
    }
  }
  window.addEventListener("pagehide", remember);
  window.addEventListener("pageshow", e => { if (e.persisted) location.reload(); });
  document.addEventListener("input", remember);
  document.addEventListener("click", () => { if (!$("creation").hidden) remember(); });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) remember();
    else poll?.abort();
  });
  window.addEventListener("online", () => poll?.abort());

  async function send(path, body, revision) {
    const reading = path.startsWith("/turns?");
    const controller = new AbortController();
    if (reading) poll = controller;
    const timer = setTimeout(() => controller.abort(), reading ? 22000 : 18000);
    try {
      const r = await fetch(path, {
        method:body===undefined ? "GET" : "POST", cache:"no-store", mode:"same-origin",
        referrerPolicy:"same-origin", redirect:"error", signal:controller.signal,
        headers:{"X-Token":boot.token,"X-Screen":boot.screen,"X-Prompt":revision || "",
          "Content-Type":"application/json"},
        body:body===undefined ? undefined : JSON.stringify(body)
      });
      if (r.status===403 && reading) stale();
      return {ok:r.ok, status:r.status, data:await r.json()};
    } catch {
      return {ok:false, data:{}, cancelled:reading && controller.signal.aborted};
    } finally {
      clearTimeout(timer);
      if (reading) poll=null;
    }
  }
  window.travelSend = async (path, body, revision) => {
    const r = await send(path,body,revision);
    if (path==="/input" && !r.ok && revision===state.question?.revision) {
      // (f961) Restore a draft only if the unanswered prompt is still the same.
      uncertain={revision, forbidden:r.status===403};
      tell("Checking the last action…");
      poll?.abort();
    }
    return r;
  };
  window.travelListen = async () => {
    installPanes();
    let cursor=0, recovered=false;
    while (!stopped) {
      const checking = uncertain;
      const result = await send("/turns?after="+cursor+(checking ? "&now=1" : ""));
      if (stopped) break;
      if (!result.ok) {
        if (result.cancelled && !document.hidden) continue;
        retrying = true;
        tell("Reconnecting to Meravia…");
        await new Promise(resolve => setTimeout(resolve,1600));
        continue;
      }
      if (retrying) { tell(""); retrying=false; }
      const frame = result.data;
      try {
        for (const e of frame.events) {
          if (e.k==="accepted") {
            if (e.revision===state.question?.revision) {
              state.prompt=false;
              updateInput();
            }
            tell("");
          } else if (e.k==="warming") {
            $("homebtns").textContent="Preparing your journey…";
          } else {
            if (e.k==="creation_end") clearGameView();
            if (e.k==="home") {
              if (!$("creation").hidden) hideCreation();
              input.value=$("crinput").value="";
              tell(e.issue || "");
            }
            if (e.k==="prompt") tell("");
            handle(e);
            if (e.k==="home" && e.issue) {
              const msg=document.createElement("p");
              msg.textContent=e.issue;
              $("homebtns").prepend(msg);
            }
          }
        }
        if (!frame.ready && state.prompt) { state.prompt=false; updateInput(); }
        if (checking && uncertain===checking) {
          uncertain=null;
          if (checking.revision===frame.ready && state.question?.revision===frame.ready) {
            state.prompt=true;
            updateInput();
            restore(frame.ready);
            tell(checking.forbidden ? "Use Main menu to leave this game." :
              "The last action did not reach the game. Check your words before sending again.");
          } else tell("");
        }
        if (frame.ready && !recovered) {
          recovered=true;
          restore(frame.ready);
        }
        cursor=frame.cursor;
        if (frame.closed) stale();
      } catch (error) {
        console.error(error);
        stale();
      }
    }
  };

  // (f961) Mount navigation before the first turn, even if optional touch details never load.
  function installPanes() {
    // (f961) Use the desktop controls as the sole authority for which views are available.
    const compact = matchMedia("(max-width: 760px), (pointer: coarse) and (max-width: 1024px)");
    const sheet = $("side"), buttons = $("buttons"), title = $("sidetitlerow");
    const nav = el("div");
    nav.setAttribute("role", "navigation");
    nav.id = "travel-nav";
    nav.setAttribute("aria-label", "Game information");
    $("form").before(nav);
    const button = (id, label, action) => {
      const b = el("button", "", label);
      b.id = id;
      b.type = "button";
      b.onclick = action;
      return b;
    };
    const menu = button("travel-menu", "Menu", () => open("menu"));
    const back = button("travel-back", "Menu", () => open("menu"));
    const close = button("travel-close", "Close", dismiss);
    title.prepend(back);
    title.append(close);

    // (f961) Only the creation prompt that offered Main menu can accept its confirmation.
    const cancel = el("dialog");
    cancel.id = "travel-cancel";
    cancel.setAttribute("aria-labelledby", "travel-question");
    const question = el("p", "", "Return to the main menu? Your unfinished character will be lost.");
    question.id = "travel-question";
    const stay = button("travel-stay", "Keep creating", () => cancel.close());
    stay.autofocus = true;
    const confirm = button("travel-confirm", "Main menu");
    cancel.append(question, stay, confirm);
    document.body.append(cancel);
    const canLeave = () => !$("creation").hidden && state.prompt && state.question?.menu && !state.question.control;
    const leave = button("travel-leave", "Main menu", () => {
      if (!canLeave()) return;
      const prompt = state.question;
      confirm.onclick = () => {
        cancel.close();
        if (canLeave() && state.question === prompt) crSend("#menu");
      };
      cancel.showModal();
    });

    function dismiss() {
      delete sheet.dataset.travel;
      sheet.removeAttribute("role");
      sheet.removeAttribute("aria-modal");
      sheet.removeAttribute("aria-busy");
      sheet.removeAttribute("aria-label");
      $("main").inert = false;
      $("travel-detail")?.close();
    }

    function open(mode, pending=false) {
      if (!compact.matches || !$("homepage").hidden || !$("creation").hidden) return;
      sheet.dataset.travel = mode;
      sheet.setAttribute("role", "dialog");
      sheet.setAttribute("aria-modal", "true");
      sheet.setAttribute("aria-label", "Game information");
      // (f961) Hide the previous pane while the host prepares the requested one.
      if (pending) sheet.setAttribute("aria-busy", "true");
      else sheet.removeAttribute("aria-busy");
      $("main").inert = true;
      close.focus({preventScroll:true});
    }

    function shortcuts() {
      leave.hidden = !canLeave();
      if (cancel.open && leave.hidden) cancel.close();
      if (state.prompt) sheet.removeAttribute("aria-busy");
      const links = [];
      for (const cmd of ["#character", "#map", "combat"]) {
        const target = buttons.querySelector(cmd === "combat" ? "button:not([data-cmd])" : '[data-cmd="' + cmd + '"]');
        if (!target) continue;
        const label = cmd === "combat" ? target.textContent.replace("⚔ ", "") : labelOf(cmd);
        const b = button("travel-" + cmd.replace("#",""), label, () => target.click());
        b.disabled = target.disabled;
        b.dataset.view = cmd;
        links.push(b);
      }
      nav.replaceChildren(...links, menu);
    }
    new MutationObserver(shortcuts).observe(buttons, {childList:true});
    shortcuts();
    buttons.addEventListener("click", event => {
      const b = event.target.closest("button");
      if (!compact.matches || !b || b.disabled) return;
      if (b.dataset.cmd === "#menu") dismiss();
      else open("view", Boolean(b.dataset.cmd && b.dataset.cmd !== "#settings"));
    }, true);
    $("sidebody").addEventListener("click", event => {
      // (f961) Keep a confirmation in view until an action actually leaves the sheet.
      if (event.target.closest(".shopbtn") && !state.prompt) dismiss();
    });
    $("form").addEventListener("submit", () => {
      const words = $("input").value.trim();
      if (state.prompt && !/^#menu$/i.test(words) && (isViewCmd(words) || /^#help\s/i.test(words))) open("view", true);
    }, true);
    const leaving = new MutationObserver(() => {
      if (!$("homepage").hidden || !$("creation").hidden) dismiss();
      if (cancel.open && !canLeave()) cancel.close();
    });
    for (const page of [$("homepage"), $("creation")]) leaving.observe(page, {attributeFilter:["hidden"]});
    document.addEventListener("keydown", e => {
      if (e.key === "Escape" && !$("travel-detail")?.open && sheet.dataset.travel) dismiss();
    });

    function creation() {
      if (cr.d) {
        leave.hidden = !canLeave();
        $("crtabs").append(leave);
        if (compact.matches) window.travelCards?.(cr.d);
      }
    }
    window.meraviaTouch = {creation, get compact() { return compact.matches; }};

    // (f961) On iOS the keyboard shrinks the visual viewport while the layout viewport stays tall.
    const vv = window.visualViewport;
    function fit() {
      const root = document.documentElement.style;
      document.body.classList.toggle("travel-short", Boolean(compact.matches && vv && vv.height < 480 && vv.scale === 1));
      if (!compact.matches || !vv) {
        root.removeProperty("--screen-height");
        root.removeProperty("--screen-top");
        return;
      }
      if (Math.abs(vv.scale - 1) > 0.01) return;
      root.setProperty("--screen-height", vv.height + "px");
      root.setProperty("--screen-top", vv.offsetTop + "px");
    }
    compact.addEventListener("change", () => {
      dismiss();
      if (cr.d?.cards) showCreation(cr.d);
      else creation();
      fit();
    });
    vv?.addEventListener("resize", fit);
    vv?.addEventListener("scroll", fit);
    creation();
    fit();
  }
})();
