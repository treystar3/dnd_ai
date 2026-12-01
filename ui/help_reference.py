"""Look up the game's public command descriptions and rules without opening a campaign."""
import re

from ui import console


NO_MATCH = "Nothing matches."
_FILLER = frozenset("""
a an the at of for on in into to from by with and as i me my we our you your is am are be been being
do does did can could would should will how what which where when who why much many it its that s m ve
please tell explain mean means work works about find out see view shows show look check open read get have has
access display displays bring up button command pane tab screen rules rule exactly type need got make
""".split())

_FORMS = (
    "carry carrying carried carries", "inventory pack bag backpack belongings possessions",
    "equipment gear", "wear wearing worn", "item items things stuff", "price prices cost costs fee charge",
    "join joins joining enroll enrol enlist membership sign signup register registration", "rank ranks promotion promoted promote",
    "board postings posting", "contract contracts", "miss misses missed missing",
    "chance chances odds", "status statuses condition conditions", "fight fighting combat battle",
    "shop merchant merchants vendor vendors", "store storing stored", "ability abilities", "spell spells",
    "companion companions teammates allies", "quote quotes quotation speech speak speaking spoken aloud loud",
    "attribute attributes", "stun stunned", "bleed bleeding", "burn burning", "poison poisoned",
    "help commands controls", "see seeing viewing checking showing",
    "prepare prepared preparing ready", "held taken accepted", "equip equipping wield wielding",
    "weapon weapons", "cast casting", "use using", "job jobs", "city cities town towns",
    "learn learning learned learnt study train training", "hit hits hitting land landing",
    "new another additional",
)
_NORMAL = {form: forms.split()[0] for forms in _FORMS for form in forms.split()}

# (c207) Search headings describe the public entries without adding words to their answers.
_COMMAND_HEADINGS = {
    "character": "character sheet attributes wealth money abilities passives",
    "stats": "combat statistics numbers armor evasion attack power crit chance",
    "help": "help",
    "journal": "journal remember learned people met discoveries notes",
    "events": "event history timeline happened",
    "credits": "credits authors makers made built game",
    "inventory": "inventory carry wear equipment equip unequip items holding pockets packed picked contents",
    "gear": "gear equipment equip unequip wear weapon armor armour change slots",
    "map": "map world towns places destinations routes roads visited location",
    "book": "spellbook loadout spells techniques abilities prepared",
    "prepare": "change prepare prepared loadout spells techniques choose swap",
    "prebuff": "prepare buffs before fight",
    "allocate": "assign spend attribute points level leveling",
    "stash": "stash store storage item box spare equipment inn",
    "shop": "shop store shopping buying selling sale buy sell price goods",
    "quests": "active held accepted current progress track contracts jobs requests guild rank",
    "party": "party companions adventurers travelling traveling group rename",
    "standing": "standing reputation rumor rumors gossip",
    "menu": "main menu save load start new game",
    "quit": "quit leave exit close save game",
    "*text*": "action actions act asterisk asterisks describe deed",
    '"text"': "quote dialogue talk talking say saying words",
}
_RULE_HEADINGS = {
    "joining": "guild join admittance entry badge clerk member price pay payment become money silver adventurers",
    "ranks": "guild rank advance advancement rise requirements levels progress higher climb promotion trial",
    "board": "guild board contract quest job jobs taking take accept limit hold simultaneously once",
    "combat": "chance hit miss accuracy improve increase affects raises lowers calculation attack fight land attacks weapon graze",
    "status": "status fight effect effects burning bleeding poisoned slowed prone stunned frightened blinded weakened exposed marked befuddled grappled",
    "cast": "cast use ability spell technique fight name",
    "training": "training learn new spell ability passive trait instructor teacher teach",
}


def _words(text):
    terms = re.findall(r"[a-z0-9]+", text.casefold())
    return {_NORMAL.get(t, t) for t in terms} - _FILLER


def _rule_text(topic, terms):
    from engine import mentor
    if topic == "cast":
        from engine import notes
        return notes.NOTES["fight_words"]["text"].rsplit(". ", 1)[-1]
    if topic == "training":
        return ("Training is with the guild's instructor, at the guild house during working hours. "
                "Ask the instructor to teach you something first.")
    if topic == "board":
        from engine import quests
        by_cap = {}
        for rank in quests.LETTERS:
            cap = quests.G["base_active"] + quests.perks(rank)["active"]
            by_cap.setdefault(cap, []).append(rank)
        limits = ", ".join(f"{cap} ({', '.join(ranks)})" for cap, ranks in by_cap.items())
        return mentor.M["approach"]["topic_board"].format(active=limits)
    if topic == "ranks":
        return "\n".join([*mentor.topic_text(topic),
                          'To hold it you must win a trial against an examiner of that rank: say "I\'d like to take the trial".'])
    if topic == "combat":
        return mentor.combat_facts()
    if topic == "status":
        body = mentor.status_facts()
        entries = re.split(r" (?=[a-z]+: )", body)[1:]
        named = [entry for entry in entries if terms & _words(entry.split(":", 1)[0])]
        return "\n".join(named) if named else body
    return "\n".join(mentor.topic_text(topic))


def answer(question: str, *, debug: bool = False, disguise: bool = False) -> str:
    rows = [f"#gear    {console.EQUIP_HELP}", "#map: the map.", *console.help_rows(debug=debug)]
    if disguise:
        rows.append(console.DISGUISE_COMMAND)
    query = question.strip().casefold().rstrip("?!.,").strip()
    subjects = re.sub(r"\b(?:more|less) (?:often|frequently|likely)\b", "chance", query)
    subjects = re.sub(r"\bkeep track\b", "track", subjects)
    terms = _words(subjects)
    if not terms:
        return NO_MATCH
    asks_who = bool(re.search(r"\bwho\b", query))

    matches = []
    for line in rows:
        entry = line.split()[0].strip("#:")
        handles = re.findall(r"#([a-z]+)", line)
        if query.lstrip("#") == entry or query.lstrip("#") in handles:
            return line.strip()
        if asks_who and entry not in {"credits", "party", "journal"}:
            continue
        headings = _words(" ".join((entry, *handles, _COMMAND_HEADINGS.get(entry, ""))))
        mentions = headings & terms
        if mentions and terms <= headings | _words(line):
            matches.append((len(mentions), line.strip()))

    for topic, heading in _RULE_HEADINGS.items():
        if asks_who and topic not in {"joining", "training"}:
            continue
        headings = _words(heading)
        if terms & headings:
            body = _rule_text(topic, terms)
            if terms <= headings | _words(body):
                matches.append((len(terms & headings), body))

    if not matches:
        return NO_MATCH
    best = max(score for score, _ in matches)
    return "\n".join(body for score, body in matches if score == best)
