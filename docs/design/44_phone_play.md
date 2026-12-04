# 44. Phone play from a paired browser

**Proposal, planning only** · Serves pillar 7 of [GOALS.md](../../GOALS.md), "Easy and comfortable to play".

Nothing here is built, and it adds nothing to doc 42's frozen scope (the owner, 2026-11-24: "None of this will be
built until later"). **Revised 2026-11-24 after a review of the first draft.** The revision keeps the draft's core:
the PC owns the save, the engine and the model; the phone is a second window; a phone is known by a key the PC
granted; a line is accepted once. It turns the choice of transport into a comparison with bars written first, hardens
pairing, takes the control token out of the input gate, splits the background host into a small sentinel and the
game, and builds the phone's screen first. It adds the phone's screen, the decisions that are the owner's, and what
is still untested. "Changes in this revision" at the end gives each change and its reason.

Every claim about Meravia's code was read in the code on 2026-11-24 at 6b22596, and a line number is where it stood that
day. A fact about a browser, Windows or Steam carries its link. What could not be confirmed from a first-hand source is
under "To test before the plan leans on it", and the plan does not rest on it.

## The player experience

On the PC, the player enables phone play, chooses a campaign, and opens the pairing QR code. The phone opens Meravia
at a stable HTTPS address. The player compares the code on the two screens and approves the phone on the PC. From
then on, the home-screen icon or the bookmark opens the same campaign on Wi-Fi or cellular. A change of address on
either device or a normal PC restart calls for a new connection using the existing pairing.

The PC owns the save and runs the engine and Gemma. The phone gets the story, the action box, and touch-friendly views
of the panes. Both screens stay live, and the PC takes each line once, from whichever screen sent it first. The first
release gives an existing single-player character a second screen. The phone only continues the approved campaign: the
home page, character creation, settings, updates, deleting a save and managing paired devices stay on the desktop.

Phone play works while the PC is on, awake and online, the Windows user is signed in, and phone play is enabled. The PC
can start or resume the approved campaign on demand, if the owner allows a phone to start the game with nobody at the
PC (decision 5). Windows puts an idle PC to sleep after minutes by default, so staying reachable while nobody is at the
PC is a setting the player chooses, with its power cost stated beside it ("Keep the Windows host available"). The page
cannot tell a sleeping PC from one that is switched off. It says the PC is not answering and when it last did.
[Windows power settings](https://support.microsoft.com/en-us/windows/power-settings-in-windows-11-0d6a2b6b-2e87-4611-9980-ac9ea2175734)

For example, a player pairs at home on Sunday and, with the PC set to stay awake for phone play, reads and plays the
same character from a train on Tuesday. If the player sends an action just as the phone changes networks, the PC can
finish the action. Reopening the page shows the result or the current state with the action's status, so the player
can decide what to do next.

## Precedents

| Product | What it does | What Meravia can use |
|---|---|---|
| PairDrop | QR or code pairing persists across browser visits. Paired devices can find each other on different networks, with a TURN relay available for connections through NAT. It also ships a WebSocket fallback that carries a transfer through its own server when WebRTC cannot connect. | A browser can remember a device and reconnect through a stable web address. Treat discovery, pairing, and the live connection as distinct operations. Even a WebRTC product keeps a plain relay for when WebRTC fails. [PairDrop project](https://github.com/schlagmichdoch/PairDrop#persistent-device-pairing) · [Hosting options](https://github.com/schlagmichdoch/PairDrop/blob/master/docs/host-your-own.md) |
| Home Assistant Cloud | A local instance opens a connection to Nabu Casa. The access URL stays stable, and a TCP proxy forwards encrypted bytes to the home instance, which terminates HTTPS. | Keep the application and saved data on the home machine. Use an outbound connection and a stable host identity to handle address changes. [Nabu Casa architecture](https://support.nabucasa.com/hc/en-us/articles/25619268678557-Remote-access-Deep-dive) |
| VS Code Remote Tunnels | The machine and the client each make outbound connections to a relay service. An SSH connection runs over the tunnel, so the session is encrypted end to end. | A relay of outbound connections with an end-to-end channel on top is a shipped way to reach a home PC. It is the shape of the lead transport candidate. [Remote Tunnels](https://code.visualstudio.com/docs/remote/tunnels) |
| Syncthing | Peers validate device identities and establish the same encrypted session over a direct connection or a relay. The relay can see connection metadata. | Authenticate the peer independently of the route, put revocation on the host, and be specific about which metadata an operator can see. [Syncthing relaying](https://docs.syncthing.net/users/relaying.html) · [Relay protocol](https://docs.syncthing.net/specs/relay-v1) |
| Steam Link | Steam on the PC runs the game. The phone app sends input and receives the streamed game. | Give the player a clear host availability state and a way to resume on another screen. Meravia can send its existing events and render a portrait interface on the phone. [Steam Remote Play](https://store.steampowered.com/remoteplay) |
| Sunderfolk | A Steam-sold RPG uses a QR code on the shared screen to connect its phone controller app. | Put pairing inside the PC game and give the phone controls sized for the game. This is precedent for QR onboarding, and its store listing describes the separate controller app. [Sunderfolk on Steam](https://store.steampowered.com/app/2414270/Sunderfolk/) |
| Jackbox | Players join the game on the shared screen by opening jackbox.tv in a phone browser and typing the room code. Nothing is installed. | A phone browser is a proven controller for a game that runs elsewhere. A room code lasts one sitting. Meravia's pairing has to last, which is what the device key and the grant are for. [How to play](https://www.jackboxgames.com/how-to-play) |

## Starting point in Meravia

- The desktop GUI already sends typed lines by HTTP and emits story, prompts, panels, and status through server-sent
  events. The listener binds to loopback, checks the host and a launch token, and chooses a fresh port per launch.
  Its update and preferences routes belong to the desktop. [GUI server](../../ui/gui/server.py#L125) ·
  [Input and update routes](../../ui/gui/server.py#L198)
- The bridge has one input queue and a bounded event log. It can serve events after a given ID, and the GUI test
  verifies that behavior for a reconnect. A durable pairing, prompt identity, and uncertain delivery each need their
  own handling. [Bridge state](../../ui/gui/bridge.py#L87) · [Input path](../../ui/gui/bridge.py#L224) ·
  [Reconnect test](../../tools/sim/gui_test.py#L131)
- Two pages can already follow one game. The log is read by id and nothing is consumed, so every open page gets every
  event, and when no window can be opened the game opens the same page in the default browser.
  [Reading the log](../../ui/gui/bridge.py#L120) · [Browser fallback](../../ui/gui/__init__.py#L62)
- Taking a line is a check and a set with no lock. `Bridge.submit` reads `waiting`, clears it and queues the text, so
  two senders can both pass the check. One window never races itself. Two screens can.
  [Bridge.submit](../../ui/gui/bridge.py#L249)
- A pane is a typed line. `#inventory` or a pane's button travels the same route as a story line and is taken by the
  game loop at the main prompt, and the server refuses a `#` line at any other prompt, the menu's own lines aside. The
  page closes its box when it sends and waits for the next `prompt` event. `quit`, `#menu` and `#debug` are lines too.
  [Game loop](../../scenes/world.py#L1117) · [The refusal](../../ui/gui/server.py#L217) ·
  [Send path](../../ui/gui/web/app.js#L1106) · [Commands](../../scenes/world.py#L3163)
- The console channel and existing browser renderer give phone play a place to attach. Use the same scene output, with
  a phone-specific layout and a small client interface for sending actions and receiving events.
  [Console channel](../../ui/console.py#L27) · [Event rendering](../../ui/gui/web/app.js#L1513)
- The page is laid out for a desktop. Details sit on hover, driven by two delegated `mouseover` listeners. The narrow
  layout is three rules at 760 pixels, a width the game's own window cannot reach, since its minimum is 900. The map
  pans by pointer events and zooms by wheel. [Hover cards](../../ui/gui/web/app.js#L279) ·
  [Hit cards](../../ui/gui/web/app.js#L1207) · [Narrow layout](../../ui/gui/web/style.css#L157) ·
  [Window size](../../ui/gui/__init__.py#L50) · [Map pointer events](../../ui/gui/web/app.js#L385)
- The window currently owns the bridge and shuts down the GUI server when it closes. The game loop opens a campaign,
  runs its scene, and closes the session. The local runtime has an OS lock to protect the card from a second game.
  [Window lifecycle](../../ui/gui/__init__.py#L12) · [Campaign startup](../../main.py#L147) ·
  [Runtime lock](../../llm/runtime.py#L443)
- Starting the game takes the card. The launch takes the game lock and starts the model load on its own thread at
  once. The updater runs the installer silently and exits the game because the installer needs the exe free, and the
  installer script names no mutex. [The launch's begin](../../llm/launch.py#L234) ·
  [Updater](../../core/updates.py#L121) · [Installer script](../../installer/meravia.iss)

## The phone's screen

A plan filed under pillar 7 has to show the screen it promises. Pillar 7 asks for easy reading, for nothing on screen to
jump, flicker or vanish while the player reads, for what just happened to stay to be looked back on, and for details
one hover away. A phone has no hover, a keyboard that covers half the screen, and a lock that comes on by itself. This
is the first stage to build, because it needs no service and decides whether the rest is worth building.

- **One column.** The story fills the screen, with the status strip as one line above it and the action box at the
  bottom. A pane opens as a sheet over the story and closes back to the same reading position. The layout is chosen by
  the screen (no hover, and narrow), not by how the page arrived, so a phone at home and a phone on a train get one
  page, and the desktop keeps its two columns.
  [The hover media feature](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/hover)
- **The keyboard.** When the on-screen keyboard opens, the visual viewport shrinks and the layout viewport does not.
  Size the page from the visual viewport so the action box stays above the keyboard and the line being read does not
  move. [VisualViewport](https://developer.mozilla.org/en-US/docs/Web/API/VisualViewport)
- **A tap for every hover.** On a phone a detail is one tap away: what the hover card shows opens in a small sheet,
  and a tap outside closes it. The two listeners that drive every hover card today read two attributes, so one tap
  handler over the same two covers every case of the kind, panes not yet written included. Make each target a real
  control, focusable and with a role, so a tap reaches it in every phone browser and a screen reader can find it. The
  few `title=` tooltips get the same sheet. Reordering the pane buttons by drag stays on the desktop, and the map
  gains a pinch. Whether "one tap" meets the pillar's "one hover" is the owner's reading (decision 10).
- **Panes while the narrator writes.** A turn takes the model's time, and that is when a player on a phone looks at
  the character or the pack. The page keeps only the last pane it drew. Keep the last copy of each pane, so any of
  them can be shown as it stood before the turn while the turn runs. A pane is still only asked for at a prompt.
  [The last pane](../../ui/gui/web/app.js#L1523)
- **The fight.** The fight pane is the one pane a player acts from, and on the desktop it owns the side pane until the
  fight ends. It needs a phone layout of its own, designed in stage 1 with the owner looking at it. This plan does not
  specify it.
- **A phone that locks.** While a turn is being written the page asks for a screen wake lock. The browser releases it
  when the page is hidden, a request can be refused, and in a home-screen web app on an iPhone it was broken until
  iOS 18.4. So a locked phone is treated as normal: when the page shows again it opens a new link and asks for the
  events after the last one it drew ("Recover the page").
  [Screen Wake Lock API](https://developer.mozilla.org/en-US/docs/Web/API/Screen_Wake_Lock_API) ·
  [Safari 18.4 release notes](https://developer.apple.com/documentation/safari-release-notes/safari-18_4-release-notes)
- **Long passages.** The narrator has no length limit, so a passage can run several screens. New text arrives below
  and never moves the reader. A player reading higher up sees a mark that more has arrived. Coming back after a lock
  restores the reading position, not the bottom of the page.
- **What the phone does not have.** No home page, creation, settings, updates, saves or pairing management. When the
  game is at one of those on the PC, the phone says the game is waiting at the PC.

```js
document.addEventListener("click", (e) => {                    // touch: a tap opens what a hover shows
  const t = e.target.closest("[data-tip],[data-hit]");
  if (!t || !matchMedia("(hover: none)").matches) return;
  openSheet(t.dataset.tip ? tipMap[t.dataset.tip] : hitLines(hitsMap[t.dataset.hit]));
});

let held = null;
async function holdScreen(on) {                                // on while a turn is being written
  try {
    if (on && !held) held = await navigator.wakeLock.request("screen");
    if (!on && held) { await held.release(); held = null; }
  } catch (e) { held = null; }                                 // refused: the receipt and the replay cover it
}
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState !== "visible") { held = null; return; }   // the browser let go when the page hid
  resume(lastEventId);                                         // a new link, events after the last one drawn
  if (state.busy) holdScreen(true);
});
```

A notice that a turn has finished while the phone is locked is not designed. On an iPhone, web push reaches only a web
app on the home screen, from iOS 16.4, and it needs a push service. It is a later option.
[Web push for home-screen web apps](https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/)

## Connection design

The connection has five jobs:

1. Reach a PC behind a home router with no port opened. Both ends dial out.
2. Work on cellular and on a network that passes only HTTPS.
3. Keep the story and the player's lines unreadable to whoever runs the service.
4. Survive a phone that locks: connect again quickly and resume from the last event.
5. Add little to the PC build and to an idle PC.

The traffic is text. Lines go in and small events come out, and nothing needs a direct path for speed. The first draft
chose WebRTC. This revision compares three candidates against bars written before any of them is measured, and leads
with the smallest.

| | A. Relay, sealed frames | B. WebRTC and TURN (the first draft) | C. Tunnel, HTTPS ends on the PC |
|---|---|---|---|
| Services to run | The page and a relay | The page, signaling, and TURN | A status page, a TCP proxy, and DNS for certificates |
| New in the PC build | `websockets`, which has no dependencies, and `cryptography` | `aiortc` with `aioice`, `av`, `cryptography`, `google-crc32c`, `pyee`, `pylibsrtp` and `pyopenssl` | A certificate client and an HTTP server fit for the open internet |
| Who writes the secure channel | Meravia, on a published pattern | The browser and the library | The browser and the PC's TLS |
| Where the page comes from | The service | The service | The PC |
| Where only HTTPS gets out | Works | Needs TURN over TLS | Works |
| A direct path on home Wi-Fi | No, every frame crosses the relay | Yes, when one is found | No |
| Traffic on an idle link | A ping it chooses | A consent check every 4 to 6 seconds | A ping it chooses |

[aiortc on PyPI](https://pypi.org/project/aiortc/) · [websockets on PyPI](https://pypi.org/project/websockets/) ·
[Consent freshness, RFC 7675](https://www.rfc-editor.org/rfc/rfc7675)

### The bars, written before the test

The values are proposals and the owner's to set (decision 2). A candidate has to pass every bar. Among those that pass,
the one with the fewest services and the least security code of Meravia's own wins. If none passes, the feature waits.

| Bar | Proposed value |
|---|---|
| Compiled packages added to the PC build | Each is named and its license read, and the frozen build starts on a clean Windows machine. Megabytes are not the bar: beside the model files they are small. Each native package is one more thing to build, license, update and debug inside the frozen exe. |
| A usable page on cellular, with the game already running | The story is on screen within 3 seconds at the median and 6 at worst, over 20 opens. |
| Resume after a lock of 10 seconds, 2 minutes and 20 minutes | The missed events are on screen within 2 seconds of the page showing again, 19 times in 20. |
| A network that passes only HTTPS on port 443 | Connects and plays a turn. |
| Traffic on an idle link | No more than the desktop window's today, one ping each 15 seconds. |
| An idle PC | The always-on part uses no measurable processor time while nothing is attached. |
| Services to run | Counted, with each one's standing work written down. |
| Security code Meravia owns | Counted in lines, and its design passed by a named reviewer who is not its author. |

### A. Relay with sealed frames (the lead candidate)

Both ends dial out to a relay at the Meravia origin, which joins the two connections and forwards frames it cannot read.
Over the joined link the page and the PC run a signed key exchange and seal every frame. On the PC this needs a
WebSocket client with no dependencies and one cryptography package. In the browser it needs only WebCrypto. VS Code
Remote Tunnels is this shape in a shipped product, and PairDrop keeps a WebSocket relay for when WebRTC cannot connect.

```mermaid
flowchart LR
    Phone["Phone page"]
    Service["Meravia HTTPS: the page and the relay"]
    Sentinel["Sentinel on Windows"]
    Game["Game process: engine, save, local Gemma"]
    Window["Desktop window"]
    Phone <-->|"Page, then sealed frames"| Service
    Service <-->|"Sealed frames, outbound from the PC"| Game
    Service <-->|"Registration and wake requests, outbound from the PC"| Sentinel
    Sentinel -->|"Starts for an approved phone"| Game
    Window <-->|"Loopback, as today"| Game
```

Its cost is that the secure channel is Meravia's own code, where the other two borrow the browser's. A home-made secure
channel is where a product of this kind gets hurt, so the plan sets its rules now:

- Follow a published pattern: a signed exchange of fresh keys, of the kind TLS 1.3 and the Noise patterns use, built
  only from primitives both WebCrypto and Python's `cryptography` provide (ECDH and ECDSA on P-256, HKDF, AES-GCM).
  One suite, named by the protocol version, and nothing negotiated.
  [Noise Protocol Framework](https://noiseprotocol.org/noise.html)
- Both sides sign a transcript of everything sent, so the relay cannot change a byte unseen. Each direction has its
  own key and its own counter.
- Someone other than its author reviews the design before stage 3, and its test vectors live in `tools/sim`.
- If no reviewer is found, candidate A fails its bar and B is next.

```python
# A sketch of the shape, not a protocol. The reviewer's job is to find what it gets wrong.
def phone_open(relay, pc_id, phone_key, device_id):
    link = relay.join(pc_id)                                   # the relay joins two outbound connections and reads nothing
    mine = ecdh.fresh()                                        # a new pair for every connection
    hello = {"v": PROTOCOL, "e": mine.public, "n": nonce()}
    link.send(hello)
    reply = link.recv()                                        # {"e", "n", "sig"}
    t = transcript(b"meravia phone v1", pc_id, hello, reply["e"], reply["n"])
    require(verify(pc_key_pinned_at_pairing(pc_id), reply["sig"], b"pc" + t))    # the PC the QR named
    to_pc, to_phone = hkdf(ecdh.shared(mine, reply["e"]), salt=t, info=(b"phone to pc", b"pc to phone"))
    channel = Sealed(link, send=to_pc, recv=to_phone)          # one counter each way; a repeat or a gap closes the link
    channel.send({"device": device_id, "sig": phone_key.sign(b"phone" + t)})     # a browser the PC granted, unseen by the relay
    return channel
```

Sealing protects the story from the relay and from its logs. It does not protect against the page itself: the service
serves the page's code, and that code handles the player's lines and the rendered story. Trust in the published page
and its HTTPS origin stays, as the first draft said, and deploy controls go there. The same holds for candidate B. The
list of lines a phone may send ("One turn from either screen") is also the limit of what a bad page could do.

The phone's leg need not be a WebSocket. The page already posts lines and reads an event stream, and the relay can
carry sealed frames over the same two. One open WebKit report has a new WebSocket hanging after an iPhone resumes while
fetch still works. Decide the phone's leg on real iPhones in stage 2.
[WebKit bug 308073](https://bugs.webkit.org/show_bug.cgi?id=308073)

### B. WebRTC with TURN (the first draft's choice)

Use one Meravia HTTPS origin for the phone page, a signaling service that introduces the two devices, and WebRTC
data channels for game traffic. The PC keeps an authenticated outbound connection to the signaling service while
phone play is enabled. The browser reconnects using a stable PC identity. WebRTC can take a direct path or use a
TURN server that forwards encrypted packets. Prove the relayed path on cellular first, then enable direct
connections as a measured optimization. A fresh phone connection through the stable address uses live signaling even
on home Wi-Fi. [WebRTC signaling and ICE](https://webrtc.org/getting-started/peer-connections) ·
[Data channel security](https://www.rfc-editor.org/rfc/rfc8831.html#section-5)

```mermaid
flowchart LR
    Phone["Phone browser"]
    Service["Meravia HTTPS and signaling"]
    Relay["TURN relay"]
    Host["Meravia host on Windows"]
    Game["Campaign session and local Gemma"]
    Phone <-->|"Page and connection setup"| Service
    Host <-->|"Outbound registration and connection setup"| Service
    Phone <-->|"Encrypted game channel when direct"| Host
    Phone <-->|"Encrypted packets when relayed"| Relay
    Relay <-->|"Encrypted packets when relayed"| Host
    Host <-->|"Authorized commands and player view"| Game
```

The PC and browser authenticate the game channel using the PC identity from the QR and the phone identity approved
on the PC. Bind their proofs to both WebRTC DTLS fingerprints, a fresh connection challenge, and the Meravia
protocol version. With that binding, changing a peer in signaling causes verification to fail before campaign data
is sent. The TURN operator can observe routing data and traffic volume. The game content is encrypted between the PC
and the browser. [WebRTC signaling trust model](https://www.rfc-editor.org/rfc/rfc8827.html#section-4.3)

```python
def connect_from_phone(pc_id, phone_key, pairing_or_device_id):
    attempt = signaling.begin(pc_id, pairing_or_device_id)
    proof = phone_key.sign_preflight(pc_id, attempt.challenge)
    ice = signaling.ice_settings(attempt, phone_key.public_key, proof)
    peer = webrtc.new_ordered_data_channel(ice)
    offer = peer.make_offer(protocol_version, fresh_nonce())
    answer = signaling.exchange(attempt, offer)
    verify_signed_answer(pc_id, offer, answer)
    channel = peer.open_with_verified_fingerprints(offer, answer)
    challenge = channel.read_connection_challenge()
    proof = phone_key.sign_connection(offer, answer, challenge)
    return channel.request_access(pairing_or_device_id, phone_key.public_key, proof)
```

Authorize ICE setup before exchanging candidates. The PC checks a fresh preflight proof against the approved browser
key, or permits a bounded attempt for a currently open invite. The service can then issue short-lived TURN
credentials for that attempt. Campaign access follows the separate, channel-bound proof and any first-time approval.

For the Windows proof, try `aiortc` for the data channel and `coturn` for TURN. The gate is a frozen Windows
build exchanging data with iPhone Safari and Android Chrome using a relay, including a network that needs TURN over
TCP or TLS. Check dependency licensing, packaged size, handshake times, reconnect, and resource use on the PC.
[aiortc documentation](https://aiortc.readthedocs.io/en/latest/) ·
[coturn project](https://github.com/coturn/coturn) ·
[WebRTC transports](https://www.rfc-editor.org/rfc/rfc8835.html)

What it costs: `aiortc` 1.16.0 brings seven packages into a build that has three requirements today, among them PyAV,
whose Windows wheel is 28 MB, and libsrtp. A live channel sends a consent check every 4 to 6 seconds and stops sending
when 30 seconds pass without an answer, which is steady radio use on a phone and a short fuse on a locked one. There
are three services to run. What it buys is a direct path. This traffic does not need one for speed. Its real value is
that play on home Wi-Fi would not send every frame through the service, though a fresh connection still needs
signaling.

### C. Tunnel with HTTPS ending on the PC

A Home Assistant-style reverse tunnel can carry the existing HTTP protocol with HTTPS terminating on the PC. It needs
a stable origin, certificate enrollment and renewal per host, and a way to render a useful state when the host is
unavailable. Certificate issuance volume is part of evaluating it.
[Nabu Casa architecture](https://support.nabucasa.com/hc/en-us/articles/25619268678557-Remote-access-Deep-dive) ·
[Let's Encrypt issuance limits](https://letsencrypt.org/docs/rate-limits/#new-certificates-per-registered-domain)

What it earns that the first draft did not credit: the PC serves the page, so the page always matches the PC's build,
no hosted code is trusted with the story, and the phone speaks the window's existing protocol. What it costs: a
certificate for every PC, renewed for as long as the feature lives, and the game's HTTP server facing the internet.
That server is Python's `http.server`, which its own documentation says is not recommended for production, so it would
be replaced or fronted. [http.server](https://docs.python.org/3/library/http.server.html)

## Pair once and reconnect

Pairing is the same over any of the three transports. "The channel" below is the authenticated channel of the chosen
one: sealed frames over the relay, a data channel whose fingerprints both sides signed, or HTTPS to the PC.

1. **Register the PC.** When the owner opts in, create a persistent signing key in protected Windows user storage.
   Derive the public PC ID from the key. On each start, sign the service's fresh registration challenge and
   advertise a short online lease. The service tracks the active connection for that ID. The key and device grants
   live with the Windows profile, outside the campaign save and reports.
2. **Offer a pairing.** The desktop creates a random, single-use invite with a short expiry. The invite has two
   parts. The service learns the routing id, so it can deliver the phone's request to this PC. Only the QR carries the
   secret. The link is, for example, `https://play.meravia.example/p/<pc-id>#r=<routing-id>&s=<secret>`. The fragment
   goes to the page and not to the server. The page reads it and removes it from the address. Approval happens on the
   PC.
3. **Approve the browser.** The phone creates a signing key the browser will not export and keeps it in the page's
   storage. It opens the channel to the PC the QR names and sends its public key with a proof made from the invite's
   secret over that channel's transcript. A request without the proof never reaches the player, so a service that
   swapped a key gets nowhere with nobody comparing anything. The PC then shows the pending request and a short
   comparison code derived from the verified connection. The code covers the case the secret cannot: someone else who
   saw the QR, on a stream or over a shoulder. After the player checks the code, the PC atomically records the
   browser public key, its campaign and character scope, and consumption of the invite. An approved key can reconnect
   if the approval reply was lost. A different key needs a fresh invitation.
   [Keys the page cannot export](https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto)
4. **Remember permission.** On return, the browser opens the canonical PC URL, verifies the PC key, and proves
   possession of the same browser key against a fresh challenge. The PC checks the local grant and can revoke it
   from its paired-device list. Revocation ends active remote access, and an already accepted turn resolves on the
   host.
5. **Get back in after losing the key.** A browser can lose its key: the player clears site data, replaces the phone,
   or leaves a Safari tab unused. WebKit deletes a site's script-writable storage after seven days of Safari use
   without the player touching the site, and exempts a web app on the home screen. The first draft's answer was to
   pair again, which needs the player at the PC. Choose one way back after the tests at the end of this doc
   (decision 7):
   - **A passkey as the lasting identity.** At pairing the phone also makes a passkey for the play address, and the PC
     stores its public key and scope beside the grant. A browser with no stored key proves the passkey on the channel,
     and the PC grants its new key the same scope. The PC needs only the public key to check the proof. The platform
     keeps and syncs the passkey, so it outlives cleared site data and a new phone, and the PC's id can ride in the
     passkey's user handle so the page finds its PC with nothing else stored.
   - **A recovery code.** The PC shows a one-time code at pairing for the player to keep. Typed into the page, it is
     used as the invite's secret was. It depends on no platform and is one more thing to keep. It has to be long,
     because a service in the middle could test guesses against a short one offline.

   Either way the new key appears in the PC's paired-device list, marked as recovered, and can be revoked there. The
   stored key stays the fast path.
   [WebKit's seven-day cap](https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/) ·
   [Verifying an assertion, WebAuthn 7.2](https://www.w3.org/TR/webauthn-3/) ·
   [The user handle](https://developer.mozilla.org/en-US/docs/Web/API/AuthenticatorAssertionResponse/userHandle)

The pseudocode uses library-provided signing, encoding, and key-agreement operations.

```python
def invite_phone(local_owner, campaign_id, character_id):
    require_local_owner(local_owner)
    invite = invites.create(scope=approved_character(campaign_id, character_id), expires_in=pairing_window)
    service.advertise(host.id, invite.routing_id, invite.expires_at)       # the service learns only where to deliver
    return qr(canonical_url(host.id) + "#r=" + invite.routing_id + "&s=" + b64(invite.secret))

def pairing_request(channel, msg):                             # on the PC, from a channel that has verified
    invite = invites.require_unused_and_current(msg.routing_id)
    expected = hmac(invite.secret, b"meravia pair v1" + channel.transcript + msg.phone_public_key)
    require(constant_time_equal(msg.proof, expected))          # only a phone that read this QR, on this channel
    require(verify(msg.phone_public_key, msg.signature, b"phone" + channel.transcript))   # and it holds the key it offers
    return pending.show(invite, msg.phone_public_key, match_code(channel.transcript))

def approve_phone(local_owner, request):
    require_local_owner(local_owner)
    require_confirmed_match_code(local_owner, request.match_code)
    with pairing_store.transaction():
        invite = invites.require_unused_and_current(request.invite_id)
        device = devices.grant(request.phone_public_key, invite.scope)
        invites.consume(invite.id)
    return device.id

def open_paired_session(channel, device_id, transcript, challenge, proof):
    device = devices.require_active(device_id)
    verify_fresh_channel_proof(device.public_key, transcript, challenge, proof)
    return sessions.attach(channel, device.id, device.scope)

def recover_device(transcript, challenge, assertion, new_phone_key):
    cred = passkeys.require_active(assertion.credential_id)                  # stored at pairing, with its scope
    client = json(assertion.client_data)
    require(client["type"] == "webauthn.get" and client["origin"] == PLAY_ORIGIN)
    require(client["challenge"] == b64url(sha256(transcript + challenge)))   # this channel, once
    require(assertion.auth_data.rp_id_hash == sha256(RP_ID) and assertion.auth_data.user_present)
    require(verify(cred.public_key, assertion.signature, assertion.auth_data.raw + sha256(assertion.client_data)))
    return devices.grant(new_phone_key, cred.scope, recovered_from=cred.id)  # listed and revocable on the PC
```

The desktop may approve only a request that already proved possession of its phone key on that candidate channel.
Give the PC a way to cancel the invitation while the QR is on screen, and void an invite after a few failed proofs.
Use a single-use challenge per connection and rate limits for discovery and requests. A comparison code is for
matching the two screens. Device authorization uses the verified key and the host's grant.

A browser tab and a web app on the home screen keep separate storage on an iPhone, and the key has to be made in the
place it will live. The camera opens a scanned QR in a browser tab. Three paths give the installed app its key: pair in
the tab and recover into the installed app with the passkey; add the page to the home screen first and scan the PC's
QR from inside it, with the page's own camera view; or type the recovery code into it. The first draft carried a
reference to the pending request across in a cookie, which WebKit copies when a site is added to the home screen. That
path is dropped. A cookie is sent to the service, so it cannot carry the invite's secret, and a request that arrives
without the secret is one the service could have made. Which of the three paths work on an iPhone is under "To test".
[WebKit home-screen storage](https://webkit.org/blog/14787/webkit-features-in-safari-17-2/#login-cookies) ·
[Chrome web apps on Android](https://support.google.com/chrome/answer/9658361?co=GENIE.Platform%3DAndroid)

Request persistent storage when supported, and test retention after ordinary use and a long idle period. Browsers
can evict best-effort storage. The web app on the home screen is the supported context for the scan-once promise. A
plain tab works, and is told it may have to recover. The play address is permanent: stored keys and passkeys are bound
to it. [WebKit storage policy](https://webkit.org/blog/14403/updates-to-storage-policy/#storage-eviction)

## One turn from either screen

Give the desktop window and the phone one input gate in front of the existing scene, one gate per character id. There
is no controller and no handoff. Both screens are live, and the gate takes the first valid line for the open prompt.
The first draft's control token guarded one person from their own two hands, which accept-once already does with
nothing for the player to manage. What the desktop keeps is a switch, remote input on or off, shown in the window, so
a player at the PC can stop a phone from typing without unpairing it.

A prompt gets an id when it opens, and a line names the prompt it answers. A view such as `#inventory` changes
nothing, so it leaves the prompt open under the same id, and a line being written on the other screen is still good.
Any other accepted line spends the prompt: a story line, or a pane's button that buys, equips or travels. The next
prompt gets a new id. A line for a spent prompt is refused with its reason and goes back into the box, so the player
reads what happened and decides. [What counts as a view](../../ui/gui/bridge.py#L34)

Which lines a remote device may send is a list in data, by kind of prompt, and anything not on it is refused. On it:
story lines, the views, and the pane buttons that are part of play. Off it for a phone: `quit` and `exit`, since a
phone has a `leave` message that detaches it and ends nothing; `#menu` and its kin, since a phone only continues its
campaign; `#debug`, `#levelup`, `#world`, `#audit` and `#refusals`; and the home and creation pages' lines. Whether
`#report` is on it is the owner's call (decision 11). A line is capped in length, as the desktop's route cuts at 2,000
characters today, and a device in rate. Send player-facing events through the phone adapter. Keep desktop diagnostics
and administration on the local channel, including updating, deleting saves, and pairing management. Keep the
existing desktop HTTP routes and model servers bound to loopback.
[Quit words](../../scenes/world.py#L84) · [Menu lines](../../ui/gui/bridge.py#L30) ·
[The length cut](../../ui/gui/server.py#L219)

An input envelope carries `campaign_epoch`, `prompt_id`, `request_id`, and `text`. A `request_id` is a random value
the page makes for each send, so two pages holding one key cannot collide. The host attaches the character ID from
the grant and active scene. A receipt says the host took the line. The engine's normal committed output or rollback
tells the player how the action resolved.

```python
class Gate:                                        # one per character id; one lock over the prompt, the receipts and the line
    def ask(self, main, menu):                     # the game's thread, where Bridge.ask waits today
        with self.lock:
            p = self.prompt
            if p is None or p.spent or (p.main, p.menu) != (main, menu):
                p = self.prompt = Prompt(id=self.next_id(), main=main, menu=menu)
            self.waiting = True
            self.emit(k="prompt", id=p.id, main=main, menu=menu)     # after a view, the same id again: a draft is still good
        return self.line.get()                     # at most one line ever waits here, as today

    def submit(self, who, msg):                    # the window's POST or the phone's message
        with self.lock:
            key = (self.epoch, who.device_id, msg.request_id)
            if (seen := self.receipts.get(key)):
                return seen.require_same_payload(msg)          # a retry gets its first answer
            p = self.prompt
            if p is None or p.spent or msg.prompt_id != p.id:
                return self.receipts.put(key, Refused("stale prompt"))
            if not self.waiting:
                return Busy()                                  # a view is being drawn: no receipt, the page sends again
            line = policy.line_for(who, p, msg.text)           # the lines allowed at this kind of prompt, else a refusal
            if isinstance(line, Refused):
                return self.receipts.put(key, line)
            self.waiting = False
            if not is_view(line):
                p.spent = True                                 # a story line or a pane's button closes the prompt
                self.emit(k="taken", id=p.id)                  # every page closes its box at once
            self.line.put(line)
            return self.receipts.put(key, Accepted(p.id))
```

The check, the receipt and the handing over of the line are one serialized operation with respect to both clients and
the engine's input reader. The pinned pane's refresh stays the bridge's own, before the gate is asked. Bound the
receipt window and use fresh prompt IDs so an old request outside the window cannot be accepted at a new prompt. Scope
receipts to the open campaign and device. The reply to a duplicate is the existing receipt, even if the original
prompt has closed. A page that is told `Busy` sends the same request again at the next `prompt` event that carries
the same id. Sending the same envelope again is always safe within an epoch, because the receipt answers it.

The phone submits “I ask the innkeeper about the missing cart” at prompt 27. The host accepts request 52 and starts
the turn. The phone loses the reply when it switches to cellular. After reconnecting, it asks for request 52's
status and reads the turn's events. It keeps the original request envelope if it retries. Sending request 52 again
in the same campaign epoch returns the receipt. A reboot opens a new epoch and an unresolved send from the old one
requires the player to review the save before making another attempt.

### Recover the page

Use one host-side projection fed by the console channel. Preserve the recent story, latest panels, status, combat
view, and prompt or busy state during a link drop. Each event has a campaign epoch and an increasing ID. The end of
the current bounded buffer and a snapshot watermark are captured under the event lock, so events emitted while the
phone connects follow in order. The bridge can replace a setup progress event, so use a tracked eviction watermark
for the replay decision and allow gaps in IDs.

The snapshot is itself a list of events: the latest of each kind of state (the status, the pinned pane, the fight
pane, the open prompt or the busy state) and a window of recent story, in the order they were emitted. The page draws
them through the same `handle()` that draws live events, so there is one reducer, in the page. A second one in Python
would be a second renderer to keep in step with every new pane. A fresh page gets the snapshot and not the whole log,
and older story is fetched when the player scrolls up.

```python
def open_feed(session, cursor):
    scope = require_active_access(session)
    with page_events.lock:
        if page_events.covers(scope, cursor):
            initial = page_events.replay_after(scope, cursor)
        else:
            initial = page_events.snapshot(scope)
        subscription = page_events.subscribe_after(scope, initial.watermark)
    return initial, subscription
```

The cursor advances after rendering. The client deduplicates events by epoch and ID, keeps visible story in place,
and resumes from the watermark. Define backpressure and disconnect slow subscribers with a resumable cursor. Bound
replay and receipts by age and size and chunk long passages for transport while preserving their text. After a host
restart, build a fresh view from the authoritative save and start a new stream. The phone never automatically
submits a pending line into that new stream.

## Keep the Windows host available

The first draft's background host is the game without its window. This revision gives the PC three lifetimes and keeps
only the smallest of them running all day.

- **Reachable: the sentinel.** An opt-in per-user startup entry starts a small process at Windows sign-in, from the
  user's profile and not from the game's folder. It holds the registration with the service and shows a tray icon with
  Stop phone play. It holds no game file, loads no model and never touches the card.
- **Running: the game process.** The window starts it, as today, or the sentinel starts it for an approved phone
  through the one game entry, without a window. It carries the phone's session itself, so the sentinel is never in
  the path of the story.
- **Showing: the window.** Opening Meravia on the PC while a game runs without a window attaches a window to that
  process, through a loopback address and token the game leaves in its run folder, in place of starting a second
  game. Closing the window ends the game as it does today when no phone is attached. With a phone attached the game
  goes on until the idle rule ends it.

Why the game is not the host:

- **Updates.** The updater exits the game because the installer needs the exe free, and the installer names no mutex.
  A process that runs all day from the game's folder is in the way of every update, Meravia's own or Steam's. The
  sentinel lives outside that folder. The game copies a newer sentinel into place when it starts, and a sentinel that
  can no longer find its game removes its startup entry and exits.
  [The updater's exit](../../core/updates.py#L146)
- **Startup.** Starting the game takes the lock and begins loading the model at once. That suits a process started
  when someone wants to play, not one started at every sign-in.
- **The card.** A player who signs in to play something else should not find Meravia holding the card. The game
  process holds it only while someone plays, and the idle rule gives it back.
- **Exposure.** The part that answers the internet all day is a few hundred lines with one job, not the engine.

```python
def sentinel():                                    # started at sign-in; holds no game file, never touches the card
    link = service.register(pc_key, lease=short)   # one outbound connection, kept open
    tray.show(state)                               # visible while it runs, with Stop phone play
    for request in link.wake_requests():           # each arrives on a channel that has verified a granted device
        device = grants.require_active(request.device_id)
        if not game.running():
            require(settings.phone_may_start_game)             # the owner's decision 5
            require(not runtime.game_open())                   # no second copy
            game.start(headless=True, campaign=device.scope.campaign_id)   # the one game entry
        request.answer(game.session_endpoint())    # the phone then opens its session with the game process itself

def hold_awake(policy, state):                     # from a thread that lives as long as the hold
    wanted = (policy == "always" and state.phone_play_on) or \
             (policy == "while_playing" and (state.remote_attached or state.turn_running))
    kernel32.SetThreadExecutionState(ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if wanted else 0))

def idle_check(now):                               # in the game process
    if window.attached or remote.attached or turn.running:
        return
    if now - last_detached > limits.idle_close:    # in data, like the other limits
        session.close(); runtime.stop_for_game(); game_lock.release(); exit()
```

- **The awake setting.** Windows sleeps an idle PC within minutes by default, and a sleeping PC cannot be reached.
  The setting has three values: never hold the PC awake; hold it while a phone is attached or a turn runs; hold it
  whenever phone play is on. Only the last makes the Sunday-to-Tuesday example true, and it costs power around the
  clock. The hold stops idle sleep and nothing else: the display may still turn off, and a sleep the player asks for
  still happens. The default, and whether a laptop on battery is ever held, are the owner's (decision 4).
  [SetThreadExecutionState](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-setthreadexecutionstate)
- **The idle rule.** A game with no window attached, no phone attached and no turn running ends after a limit kept in
  data: it closes the session, stops the model server, releases the lock and exits. Without the rule, a Continue from
  the train holds the card's memory until someone comes home.
- **Another campaign.** If a different campaign is already open, or the game is at its menu, require a local switch
  at a safe boundary. The phone says the game is waiting at the PC.

Test Quit and Stop phone play, closing the window with a phone attached and with none, Windows sleep and wake, an
update with the sentinel running, and the first connection after sign-in. A locked but signed-in PC is a supported
test case. The availability page distinguishes a reachable idle PC, model warm-up, an open campaign, a model that
could not be loaded, and a PC that is not answering, with when it last did.

## Operate the internet service

- **What runs.** For candidate A, the static phone page and the relay on a stable HTTPS origin, with a staging
  environment. Use an authenticated outbound host registration and resource caps per registration, session, and IP.
  Current host registrations can expire and be rebuilt after a service restart. The PC retains device approvals. If
  candidate B is chosen instead, add signaling and TURN with limited-lifetime credentials issued for authorized
  connection attempts, and make TURN allocation quotas and credential refresh part of the network test.
  [coturn project](https://github.com/coturn/coturn)
- **Who may register.** A relay anyone can register with is a free meeting point for anything. A PC proves it owns
  the game before the service takes its registration. On Steam, the game asks Steam for a web API ticket and the
  service checks the ticket and the ownership of the app with Steam. Before Steam, testers get keys from the owner.
  The service keeps a keyed hash of the account's id, to cap registrations per account and to cut one off, and nothing
  else about the account. Getting the ticket needs the Steamworks binding that doc 17 plans for M4, so whichever of
  the two is built first builds it. [Steam user authentication](https://partner.steamgames.com/doc/features/auth)
- **What the service holds.** Keep campaign data, story, prompts, model calls, saves, and device grants on the
  endpoints that use them. Keep service records to host routing IDs, short-lived invite and lease state, connection
  outcomes, byte counts, and operational errors with bounded retention. Scrub invite routing ids from request logging
  and disable recording of frames. Keep web UI deploy credentials separate from relay operations. Say what the
  service sees in a short privacy note in the game and on the page: the PC's id and address, the phone's address, when
  and how much, and never the story.
- **A page per PC build.** The first draft answers a version mismatch with a message, but a player on a train cannot
  update the PC. The service keeps the page bundle of every PC build it supports, each immutable, and a small
  bootstrap loads the one that matches the build the PC reports in its hello. A build the service no longer keeps
  gets the explanation. The bootstrap, the manifest and a strict content security policy are what trust in the origin
  rests on.
- **What the page draws.** Serve the shared renderer and only vetted public assets. Validate schemas and escape story
  and user input before rendering. Limit asset fetches and event backfill so a long campaign stays cheap to resume.
- **What to measure.** Connect success, time to a usable page, reconnect success after network switches, relay usage
  and egress, bytes a turn, and overhead on an otherwise idle PC. Time model warm-up and turns separately. As an
  illustrative sizing calculation, 1,000 relayed sessions per day at 1 MiB of outbound relay traffic each use about
  29 GiB over 30 days. With candidate A every session is relayed. Actual usage depends on measured session traffic
  and concurrency.
- **Steam.** For a Steam release, describe the tested browser feature in its own words and give Valve a working
  pairing and relay test setup. Say on the store page and in the game that phone play adds a process that starts at
  sign-in, what it does and how to stop it. Steam's Remote Play on Phone option has separate Steam Link requirements.
  Address live local AI in the Content Survey, including the safeguards the game uses.
  [Build review](https://partner.steamgames.com/doc/store/review_process) ·
  [Steam Remote Play](https://partner.steamgames.com/doc/features/remoteplay#remote_play_on_phone) ·
  [Content Survey](https://partner.steamgames.com/doc/gettingstarted/contentsurvey)
- **Outliving the service.** The relay's address is data, the protocol is documented, and the service is small enough
  to run on one modest machine, so the feature can outlive Meravia's own hosting. Say plainly in the game that phone
  play needs the service even on home Wi-Fi, since the page comes from it, and that desktop play never does.

```js
const hello = await channel.hello();               // {protocol, build}, from the PC, on the verified channel
const bundle = MANIFEST[hello.build];              // {src: "/app/0.9.3/app.js", integrity: "sha384-..."}
if (!bundle) return explain(hello);
load(bundle.src, bundle.integrity);                // an immutable file per build, never "latest"
```

## Build order and effort

The first draft proved the transport first. This revision builds the phone's screen and the gate first, at home, with
no service. It is the cheapest test of whether phone play is good, and the gate is work doc 17's wire needs anyway.

| Stage | Proposed work | Exit check | Days |
|---|---|---|---:|
| 1. The phone's screen and the gate, at home | Behind a developer flag the game's own server answers on the home network, and a phone on the same Wi-Fi opens the page. Build the one-column layout, the sheets, the tap path, and the gate with prompt ids, receipts and the `taken` event, at `ui/gui/bridge.py`, `ui/gui/server.py` and `ui/gui/web`. The page talks through one small interface with two implementations to come: loopback for the window, the channel for the phone. No service, no pairing, nothing shipped. | The owner plays a sitting on a phone at home, a fight and a shop included, and judges it. With two screens on one game, duplicate, stale-prompt, and simultaneous lines are covered by stub-model tests. | 7–11 |
| 2. Choose the transport | A stub game channel and an HTTPS page for each candidate still standing, measured against the bars on one iPhone and one Android phone, on cellular and on a network that passes only HTTPS. The frozen Windows build is the PC end. | One candidate passes every bar, and this doc records the result with its numbers. | 4–6 |
| 3. Pair, recover and resume | Device grants and the secure channel under a proposed `ui/phone/` module, the pairing page, the way back after a lost key, and the feed's replay and snapshot over the chosen transport. The channel's design is reviewed by someone other than its author before its code is written. | Scan once, close the browser, change networks, reconnect, and revoke access. A lost acceptance reply yields one action. A phone with its site data cleared gets back in away from the PC. Verify home-screen onboarding on supported devices. | 7–11 |
| 4. The sentinel and the three lifetimes | The sentinel, the start without a window through the one game entry in `main.py`, the window's attach in `ui/gui/__init__.py`, the awake setting, the idle rule, and the installer's and updater's part. | With the PC signed in: reboot, Continue from the phone, open and close the window, update the game, sleep and wake. Check one game process, one runtime owner, the correct save, and the card given back when idle. | 6–9 |
| 5. Prepare for release | The registration proof, the page per PC build, limits and alerts on the service, the privacy note, the wake lock and the other features that need the HTTPS page, and Steam review instructions. | The device matrix passes by hand. Staging records availability, timings and relay usage. A tester goes from a clean install to playing on a phone using only what the game says. | 6–11 |

The estimates are developer days for one Windows host and an iPhone or Android browser. They are the first draft's
figures, moved with the work and raised where this revision adds work, about six to ten developer weeks in all. None
is measured, and doc 41 found this project's plans written faster than they close, so read them as a floor. They leave
out the independent review of the pairing and channel design, the device matrix run by hand at each stage, the
service's standing work after release (certificates, monitoring, abuse, cost), the owner's reading of every new
player-facing line, and Steam's review round trips.

Stage 1 is the stop rule (decision 9). If the owner's sitting says reading and playing on a phone is not good enough to
want, the plan stops there, having cost the least. In stage 1 the page is on plain HTTP, which is not a secure
context, so the wake lock, the key store and web push cannot be tried until stage 2's HTTPS page. The flag is a
developer's and is off in every build a player gets.

Before building, the owner's decisions below are answered. Assign feature numbers from the branch tip and write
matching stub tests first under `tools/sim`. Put tunable limits such as invite expiry, receipt retention and the idle
limit in data, checked at startup like the game's other numbers.

### Verification to carry into the feature tests

| Case | What should hold |
|---|---|
| Invite expires, two phones scan, or a proof is reused | Only the current, locally confirmed key gets a grant. Changing the PC or phone identity during negotiation fails. With candidate B, ICE credentials are limited to authorized attempts. |
| Paired phone reopens after a PC restart or a new home IP | The saved pairing points to the same PC and approved campaign. The page opens a fresh view if needed. |
| Phone locks or switches Wi-Fi to cellular during a turn | Resume with the accepted receipt and ordered events. A single action spends time, dice, and other game resources once. |
| PC and phone both submit, or one screen opens a pane while the other types | The first valid line for the open prompt is taken and the other is refused with its words kept. An accepted turn finishes. A duplicate returns its earlier receipt. A view leaves the other screen's draft good. |
| Replay window is exceeded or the PC exits before an acknowledgement arrives | The phone gets a current snapshot and a clear input status. An unresolved command from a previous epoch requires a fresh player decision. |
| Remote device is revoked, remote input is switched off, the relay restarts, or the service is disabled | Revocation and the switch take effect on the active link. A still-authorized device can reconnect after service recovery. Desktop play continues through service downtime. |
| Home-screen install, long idle, portrait play with keyboard, and long narrated passage | The supported first-scan flow keeps the pairing, the action box stays visible, and the reading position and full received passage survive layout changes. |
| The PC is asleep, switched off, or signed out | The page says the PC is not answering and when it last did, within the bar's time, and never waits without end. With the awake setting on its last value, an idle PC is still reachable the next day. |
| The phone lost its key: site data cleared, a new phone, a Safari tab left for a week | The chosen way back restores the same campaign with nobody at the PC. The new key is listed on the PC as recovered and can be revoked. |
| The page is newer or older than the PC's build | The bootstrap loads the bundle for the PC's build. A build the service no longer keeps gets a plain explanation. |
| An update arrives while the sentinel runs, with a game running without a window and with none | The update installs and nothing in the game's folder is held. A turn in progress finishes or is rolled back by the engine's own rules before the game exits. |
| The phone stays locked for a whole turn, or two pages hold one key | The turn's events are on screen after unlock, in order, once. Two pages with one key both follow the game, and one line is taken. |
| A paired device sends `quit`, `#debug`, a line of a megabyte, or a hundred lines a second | Each is refused at the gate with its reason recorded, and the game and the desktop window go on undisturbed. |
| The service swaps a key during pairing or a reconnect, with nobody comparing codes | Pairing fails before the request reaches the player, because the service never saw the invite's secret. A reconnect fails at the signed transcript. |
| The service is gone for good | Desktop play is untouched, the game says phone play is unavailable, and a relay at another address in data restores it. |
| The game is at its menu or in another campaign when the phone opens | The phone says the game is waiting at the PC, and nothing on the PC changes. |

Use scratch saves and logs and the stub model for automated checks. Run existing GUI, actor, page order, and window
reset cases and the full suite before any implementation commit. Replay the existing goldens for changes at the
console or input seam. Have the owner run live model measurements on the owner's card. The suite cannot hold a phone:
at each stage the device matrix is run by hand on an iPhone in Safari and from the home screen and on an Android phone
in Chrome and installed, over home Wi-Fi, cellular, and a network that passes only HTTPS.

## Fit with multiplayer

Phone play is a second window for a seat that already exists. Doc 17's client is "a window, a relay and that player's
own model server". A phone is a window with no model server, attached to the host's own seat. Doc 17 gives a seat to a
Steam identity, one character each. A granted device is a second way to hold the same seat, and never a second seat.

So stage 1's gate and feed are written as the first slice of doc 17's wire (section 4.3): events with ids replayed
from the last id seen, lines from client to host, and a hello with the game's version. The wire gains three things
here that multiplayer needs too: a prompt id, accept-once receipts, and a snapshot made of events. The transport sits
behind the one interface doc 17 plans for M4, with a third implementation beside the local one and Steam's.

```python
class Transport(Protocol):                 # local for the suite, Steam for players, the relay for a phone
    def send(self, peer: Peer, frame: bytes) -> None: ...
    def frames(self) -> Iterator[tuple[Peer, bytes]]: ...

def may_send_for(character_id, peer) -> bool:
    return peer.identity in seats.holders(character_id)    # a Steam account or a granted device
```

Use a character ID in grants, the gate, and event scope. Keep phone connection state outside the world and campaign
tables so the work can land independently of multiplayer M1–M5. When this doc is approved and tracked, doc 17's
section 4.3 gets a pointer to it. Until then a tracked doc does not cite this one.
[Multiplayer wire and identity](17_multiplayer_survey_and_plan.md#L320) · [Plan order](41_plan_audit.md#L133)

## Decisions for the owner

Each is the owner's. Where the plan needs an assumption to be readable, it says which one it made.

1. **A hosted service at all.** GOALS.md's decisions table has the owner on 2026-11-12, of multiplayer: a prompt may
   go to the machine of a player who is in the game and nowhere else, and hosted services stay out. The relay runs no
   model and can read no story, but phone play cannot work without a service Meravia operates. Is that inside the
   decision, or an exception to it?
2. **The transport, and the values of the bars.** The plan leads with candidate A and proposes the values above.
3. **A process at sign-in, and what closing the window does.** The plan assumes an opt-in sentinel, and that closing
   the window ends the game unless a phone is attached.
4. **The awake setting.** Its three values, its default, and whether a laptop on battery is ever held awake. The plan
   proposes "while a phone is attached or a turn runs" as the default and never on battery.
5. **Whether a phone may start the game with nobody at the PC**, loading the model onto the card, and the idle limit
   after which the game gives the card back. The plan assumes yes, with a limit in data.
6. **Who may register a PC with the service.** The plan assumes proof of ownership through Steam, and keys from the
   owner for testers before that.
7. **The way back after a lost key.** A passkey, a recovery code, or pairing again at the PC. The plan prefers the
   passkey if it passes its test, and the recovery code if not.
8. **A page or an app.** The plan assumes a page, added to the home screen, and plans no app. It keeps three seams so
   a thin shell around the same page could follow if stage 5's numbers ask for one: the transport, the key store, and
   where the page is loaded from.
9. **The stop rule.** The plan stops after stage 1 if the owner's sitting on a phone is not good.
10. **"One hover away" on a phone.** Pillar 7 says details are one hover away. The plan reads that as one tap away on
    a screen with no hover.
11. **Which lines a phone may send.** The list in data, and whether `#report` is on it, since it writes to the PC's
    disk.
12. **New player-facing lines.** Pairing, reconnecting, availability, refusals and the privacy note are the owner's
    to read first. None is written here.

## To test before the plan leans on it

These rest on reports or on nothing. Each names what it would change.

- **Passkeys in a web app on an iPhone's home screen.** Creating one and proving one. If either fails, the recovery
  code is the way back.
- **The camera inside a web app on the home screen**, for scanning the PC's QR from the installed app. If it fails,
  the installed app pairs by passkey or by recovery code.
- **What an iPhone does to an open link when it locks**, in Safari and from the home screen, and how long a resume
  takes on each transport. Developer reports say the link is closed. This decides the resume bar and the phone's leg
  of candidate A.
- **The iPhone's default auto-lock.** Thirty seconds was found only in secondary sources. It sets how often the wake
  lock matters.
- **A tap on a plain element in iPhone Safari.** Whether it reaches a listener on the document or needs the target
  to be a control. The plan makes each target a control either way.
- **Steam and a running process.** What Steam's patching does while a process of the game runs, and how a sentinel
  should start a Steam build. Community reports only. This decides how the sentinel starts and stops the game.
- **The installer and a process without a window.** Whether its request to close applications reaches a game running
  without a window. This decides how that game is asked to exit for an update.
- **Persistent storage.** Whether the browser grants it to a tab and to the installed app on each platform.
- **Web push for a finished turn**, on an iPhone's home screen and on Android. Not designed. This decides whether a
  notice is worth planning.

## Changes in this revision

| Section | Change | Why |
|---|---|---|
| Header | Marked planning only, and the code claims dated. | The owner's framing. Line numbers drift. |
| The player experience | Says what available costs. The example is conditional. The phone's scope is stated. | Windows sleeps an idle PC by default, so the Sunday-to-Tuesday example is true only with a setting. |
| Precedents | Two rows added, and PairDrop's fallback noted. | The table argued only for WebRTC. |
| Starting point | Five facts added, and the narrow layout's claim corrected. | They decide the gate, the screen and the host. |
| The phone's screen | New. | A pillar 7 plan that never showed its screen. |
| Connection design | One choice became three candidates with bars written first. The relay leads. | WebRTC bought a direct path this traffic does not need, for seven packages and three services. |
| Pair once and reconnect | The invite's secret never reaches the service. A way back after a lost key. The cookie handoff dropped. | Only a person comparing codes stopped a bad service, and a lost key stranded a player away from the PC. |
| One turn from either screen | No control token. A view leaves the prompt open. Named lines only. | Accept-once already settles two screens, and `quit` and `#debug` are lines today. |
| Recover the page | The snapshot is events. | One reducer, in the page. |
| Keep the Windows host available | A sentinel wakes the game. An awake setting and an idle rule. | Updates need the exe free, starting the game loads the model, and nothing gave the card back. |
| Operate the internet service | A page per PC build, who may register, and outliving the service. | A player away from the PC cannot update it, and an open relay invites abuse. |
| Build order and effort | The screen and the gate first, at home. Estimates raised, and what they leave out listed. | The cheapest test of whether phone play is good needs no service. |
| Verification | Nine cases added, and the device matrix by hand. | The first table had no case for a PC asleep, a lost key, an update, or a bad service. |
| Fit with multiplayer | One seat, several windows, one transport interface. | Doc 17's wire is the same wire. |
| Decisions, To test | New. | The owner's choices sat inside the prose, and some claims rest on reports. |
