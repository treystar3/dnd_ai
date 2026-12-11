"""(f781) What a player types, as the game takes it in.

A line from outside the game (the terminal, the page's JSON, a choice the page sends as JSON inside its line) can hold half a
surrogate pair: an emoji the page split, or cut at its box's length. No seed, file or request takes such a line, and the page must
never be shown broken text (pillar 5), so the half is dropped where the line comes in. A pair sent in two halves is its one character."""
from __future__ import annotations

import re

LINE_MAX = 2000                  # (f849) the longest typed line the game takes, at the terminal and at the page alike
QUIT_WORDS = {"quit", "exit", "/quit", "/exit"}

# (c139) Only ordinary game commands can contribute a character's portable output or receipts.
GAME_VIEWS = frozenset("""system sys stats character exits where places map party journal j inventory inv i board contracts standing
rumors dungeon floors quests quest jobs arc story trail clues home house property homes shop store wares buy stash box itembox gear
equipment worn book spellbook loadout""".split())
PANE_ACTIONS = frozenset("""shopbuy shopsell deal gearequip gearunequip attradd compname boardaccept boardabandon boardrequest boardjoin
boardhire goto mapgo goroad maproad useitem correct questabandon""".split())
TYPED_ACTIONS = frozenset("""pronoun name prebuff opener prepared prepare bring allocate alloc assign equip wield wear unequip remove
enchant mount mounts ride stable stables disguise""".split())


def whole(text: str) -> str:
    """The text with every half surrogate pair dropped and every pair sent in two halves made its one character."""
    return text.encode("utf-16-le", "surrogatepass").decode("utf-16-le", "ignore")


def help_question(value: object) -> str | None:
    """(c207) Only an explicit help request takes the player's words outside the game."""
    if isinstance(value, str) and value.lstrip().startswith("#"):
        parts = whole(value[:LINE_MAX]).split(maxsplit=1)
        if len(parts) == 2 and parts[0].casefold() == "#help":
            return parts[1].strip()
    return None


CHARACTER_ACTIONS = ("mark_quarry", "use_ability")


def disguise_choice(text: str):
    # (c141) A button can bind the worn item; a typed choice can still name its slot.
    return re.fullmatch(r"#disguise\s+([^@\s]+)(?:@(\S+))?\s+as\s+(.+)", text.strip(), re.I)


def is_pane_action(value: object) -> bool:
    """(c121) Only a choice the Character pane can send goes directly to the game."""
    return (isinstance(value, dict) and value.keys() == {"pane", "action", "choice"}
            and value["pane"] == "character" and value["action"] in CHARACTER_ACTIONS
            and isinstance(value["choice"], str) and re.fullmatch(r"[0-9a-f]{24}", value["choice"]) is not None)


def command_name(text: str) -> str:
    """Keep the two actions in the Story view distinct in the input receipt (c202)."""
    name = text.removeprefix("#").strip().lower()
    if name in ("arc search", "arc legwork"):
        return name
    return (name.split(maxsplit=1) or ["command"])[0]


def gameplay(text: str | dict, *, phone: bool = False) -> bool:
    if not isinstance(text, str):
        return not phone and is_pane_action(text)
    line = whole(text[:LINE_MAX]).strip().lower()
    if not line or line in QUIT_WORDS or line.startswith(("/", "home:", "create:")):
        return False
    if not line.startswith("#"):
        return True
    fields = line[1:].split()
    if not fields:
        return False
    command = fields[0]
    if command == "arc" and len(fields) > 1:
        return command_name(line) != "arc"
    if phone:
        return command in PANE_ACTIONS or command in {"prepare", "bring"} or (len(fields) == 1 and command in GAME_VIEWS)
    return command in GAME_VIEWS or command in PANE_ACTIONS or command in TYPED_ACTIONS
