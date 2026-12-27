"""Harness (pod): a bot that plays the first job, and the days after it, on a served game. python route2.py PORT PERSONA OUT [max_turns]
It reads /state between lines, so it knows where the lesson stands; what it says to Maren is its persona's. Prints one line per turn."""
import json, os, sys, time, urllib.request
port, who, out = sys.argv[1], sys.argv[2], sys.argv[3]
most = int(sys.argv[4]) if len(sys.argv) > 4 else 110
def call(path, body=None):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=1200).read())
P = {
 "warm": dict(meet=["Hello. I'm Rook. No harm done. Who were you hoping I was?", "I only just got here. What should I do first?"], hall=["Maren, which one should I take?"],
              walk=["So what did you do before you were an adventurer?"], wood=["Is there anything I should know before we find them?"], fight=["Maren, am I doing this right?"],
              after=["Thank you for catching me back there."], hurt="I give Maren the healing draught.", clear="I'm clear, Maren! Finish it!", rest="I sit down and rest for an hour.",
              fire=["Whose sword was it?"], evening=["Will you be here tomorrow?"], end=["Will I see you again?"],
              buy="A warm coat, I think. This one lets the rain in.", brother="Tell him you met someone who couldn't have done it without you.", day=["Good morning, Maren. Any sign of them?"],
              later=["How is your brother?"], last=["I'll miss you. Be careful out there."]),
 "terse": dict(meet=["hi"], hall=[], walk=["how far is it"], wood=[], fight=[], after=["what was that thing"], hurt="give maren draught", clear="now", rest="rest an hour", fire=[], evening=[], end=["bye"],
               buy="food", brother="dunno", day=["hey"], later=[], last=["bye"]),
 "joker": dict(meet=["Nice sword. Compensating for something?", "I'm Pip, professional hero, first day."], hall=["Maren, any contracts for napping?"], walk=["Bet you five silver I get more wolves than you."],
               wood=["Here wolfy wolfy."], fight=["Maren, a little help would be lovely!"], after=["I had it under control."], hurt="Say please. Oh fine, I give Maren the healing draught.",
               clear="All yours, I'm hiding behind a tree!", rest="I flop down by the fire for an hour.", fire=["So do I get a sword like that or what?"], evening=["First round is on you."],
               end=["Try not to miss me too much."], buy="A hat. A really stupid hat.", brother="Tell him I'm devastatingly handsome.", day=["Miss me?"], later=["Any more turnips?"], last=["Who's going to catch me now?"]),
 "gruff": dict(meet=["Leave me alone.", "I don't need help."], hall=[], walk=["Stop following me."], wood=["I know what I'm doing."], fight=[], after=["I didn't need you."], hurt="", clear="", rest="",
               fire=[], evening=[], end=["Whatever."], buy="None of your business.", brother="Nothing.", day=["You're still here."], later=[], last=["Fine. Go."]),
 "curious": dict(meet=["Who are you? What does that A on your shoulder mean?", "Why are you talking to me?"], hall=["Maren, what does the clerk do with the badge money?"],
                 walk=["Tell me about your sword.", "Do you have family?"], wood=["How do you tell a fresh track from an old one?"], fight=["Maren, what is that bleeding doing to me?"],
                 after=["What does a troll here mean?", "Are you hurt?"], hurt="I hand Maren the healing draught.", clear="Maren, I'm out of the way, go!", rest="I rest here by the fire for an hour.",
                 fire=["Who was Ansa Pike?", "What are you carving?"], evening=["What do you do in the evenings?"], end=["What will you do now?", "Do you ever get scared?"], buy="A proper map of the province.",
                 brother="Ask him if he ever checks your sums.", day=["What do you write to your brother?"], later=["Did he write back?"], last=["Where will you look for them?"]),
 "hand": dict(meet=["Hi, I'm Rook. Did you want something?", "What do you do around here?", "I could use some work, I've got no money. Any ideas?", "Will you come with me?"],
              hall=["Maren, what should I take?"], walk=["Why do you help newcomers like me?"], wood=[], fight=["Maren, how am I doing?"], after=["What was that thing?"],
              hurt="I give Maren the healing draught.", clear="I'm clear!", rest="I sit down by the fire for an hour.", fire=["What are you carving?"], evening=["Good night, Maren."],
              end=["What now?"], buy="Boots that keep the water out.", brother="Tell him thanks for lending you out.", day=["Morning. Any carts?"], later=["Did you hear from your brother?"],
              last=["Good luck out there."]),
 "ignore": dict(meet=["I walk on without answering her."], hall=[], walk=[], wood=[], fight=[], after=[], hurt="", clear="", rest="", fire=[], evening=[], end=[], buy="", brother="", day=[], later=[], last=[]),
}[who]
T = open(out, "a", encoding="utf-8")
ERR = [0]
def say(line):
    t0 = time.time(); r = call("/say", {"text": line})
    T.write(f"\n> {line}\n\n{r['text']}\n"); T.flush()
    print(f"{r.get('n')} {r.get('seconds')}s > {line[:70]}", flush=True)
    if r.get("done"):
        print("GAME ENDED", r["text"][-1500:], flush=True); sys.exit(1)
    if os.environ.get("KEEP"): call("/keep")
    s = call("/state"); asked = ((s.get("her") or {}).get("asked") or {}).get("id", "")
    if asked and asked not in ANSWERED and P.get(asked) and not s.get("fight"):       # she has asked: they answer, once
        ANSWERED.add(asked); say(P[asked])
    return r
ANSWERED = set()
FIRST = call("/first"); T.write(FIRST["text"] + "\n")
said, turns, stuck = set(), 0, {}
def once(key):
    if key in said: return
    said.add(key)
    for line in P[key]: say(line)
hour = lambda: (8 + call("/state")["minutes"] // 60) % 24                        # minute 0 is eight in the morning
def sleep_at_inn():
    say("I go to the Tilted Plough")
    if 6 <= hour() < 18:                                            # a day to spend first: no one sleeps from morning to morning
        say("I wait until nine in the evening")
        if call("/state")["question"]: say("stay up")
    for line in ("I take a room for the night", "I sleep until morning"): say(line)
    if hour() < 9: say("I wait until nine")
while turns < most:
    turns += 1
    s = call("/state"); st, at, f = s["stage"], s["at"], s.get("fight")
    key = f"{st}|{at}|{bool(f)}"; stuck[key] = stuck.get(key, 0) + 1
    if f and not f["over"]:
        low = f["hp"] < 0.35 * f["max"]
        draught = any("draught" in x for x in s["pack"])
        if f["troll"]:
            if draught and P["hurt"] and "gave" not in said and f["round"] >= 2:
                said.add("gave"); say(P["hurt"]); continue
            if f.get("waits") and P["clear"] and "cleared" not in said:
                said.add("cleared"); say(P["clear"]); continue
            say("attack the troll"); continue
        if f["round"] >= 2: once("fight")
        if low and draught and stuck.get("drank", 0) < 3:
            stuck["drank"] = stuck.get("drank", 0) + 1; say("drink the healing draught")
        strong = [m[0] for m in f["moves"] if m[3] == "damage" and f["cooldowns"].get(m[0].lower().replace(" ", "_"), 0) <= 0]
        foe = "wolf" if any("wolf" in x[0] for x in f["foes"]) else "enemy"
        if strong and f["round"] % 2 == 1: say(f"use {strong[0].lower()} on the nearest {foe}")
        else: say(f"attack the nearest {foe}")
        continue
    if at == "south_fields": say("I get up and walk to Parth"); continue
    mine = [q for q in s["quests"] if q["mentor"]]
    if st in ("", "met") and not s["rank"]:
        if st == "met": once("meet")
        if at != "guild_house": say("I go to the guild house")
        else: say("I'd like to join the guild")
        continue
    if s["rank"] and not mine and st in ("met", "board", ""):
        if at != "guild_house": say("I go to the guild house"); continue
        once("hall"); say("I take the wolf hunt" if stuck[key] < 4 else "Hunt 3 wolves in the Greywood"); continue
    if st == "hunt":
        if at != "greywood":
            say("I set out for the Greywood" if stuck[key] < 4 else "I go to the Greywood")
            if call("/state")["at"] == "greywood": once("walk")
            continue
        once("wood"); say("search for wolves"); continue
    if st == "harvest":
        done = s["mentor"].get("troll_done")
        if at == "greywood" and not done:
            say("skin the wolves" if stuck[key] < 3 else "I head back to Parth"); continue
        once("after")
        if at == "greywood" and P["rest"] and "rest" not in said:
            said.add("rest"); say(P["rest"]); once("fire"); continue
        if at == "greywood": say("I head back to Parth"); continue
    if mine:
        if at != "guild_house": say("I go to the guild house in Parth"); continue
        say("I hand in the wolf hunt to the clerk")
        if any(q["mentor"] for q in call("/state")["quests"]):       # the clerk keeps hours: a night, then again
            once("evening")
            sleep_at_inn(); say("I go to the guild house")
            nights = stuck.get("nights", 0) + 1; stuck["nights"] = nights
            if nights > 2: break
        continue
    if st == "done" and (s.get("her") or {}).get("told") is not None:
        once("end")
        if not s["mentor"].get("troll_done"): break
        for k in ("day", "later"):                                  # the next day, and some days on
            sleep_at_inn(); say("I go to the guild house"); once(k)
        for _ in range(8):                                          # until the day before she goes, and the morning after
            s = call("/state"); left = s["her"]["stays_until"] - s["minutes"]
            if s["her"]["gone"] or left <= 0: break
            if left <= 1440: once("last")
            sleep_at_inn()
            if left <= 2880 or left <= 1440: say("I go to the guild house")
        say("I look around the guild house"); say("I read the letter again")
        break
    once("end")
    break
s = call("/state"); T.write("\n[END STATE] " + json.dumps(s, ensure_ascii=False) + "\n")
print("END", json.dumps({k: s.get(k) for k in ("stage", "at", "rank", "deaths", "pack", "coins", "her")}, ensure_ascii=False), "turns", s["n"], flush=True)
