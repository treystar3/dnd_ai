"""counts.py DIR: the figures docs/design/87 gives of the plays of 2026-12-26, each by the search that finds it. Reads only the *.md in DIR."""
import re, sys
from pathlib import Path

plays = {p.stem: p.read_text(encoding="utf-8") for p in sorted(Path(sys.argv[1]).glob("*.md")) if p.stem != "README"}
STATUS = re.compile(r"(?m)^\[(\d+)\w\w Day (\d+:\d+ [AP]M)[^|]*\|[^|]*\| ([^|]+) \|")      # the page's own clock and place


def turns(text):
    """(the turn's number, its heading, what was typed, the rest of it) of each turn."""
    parts = re.split(r"(?m)^### (\d+) · ", text)
    for n, body in zip(parts[1::2], parts[2::2]):
        typed = re.search(r"(?m)^> (.*)$", body)
        yield int(n), body.split("\n", 1)[0], typed.group(1) if typed else "", body


def hers(body):
    return re.findall(r"(?m)^\s*Maren(?: Holt)?: (.*)$", body)


def held(pattern, where=None, of="hers"):
    """The plays in which a line of hers (or anything on the page) holds the pattern."""
    pat = re.compile(pattern, re.I)
    out = {}
    for name, text in plays.items():
        if where and name not in where:
            continue
        lines = [l for *_, body in turns(text) for l in hers(body)] if of == "hers" else [text]
        got = [l for l in lines if pat.search(l)]
        if got:
            out[name] = len(got) if of == "hers" else len(pat.findall(text))
    return out


def first(name):
    for *_, body in turns(plays[name]):
        if lines := hers(body):
            return lines[0]
    return ""


NEW = [n for n in plays if not n.startswith(("skin", "end_"))]
show = lambda label, got: print(f"{label}: {len(got)}  {got}")
print(f"plays {len(plays)}, new games {len(NEW)}: {NEW}")
print("\nher first words of all, in each new game:")
for n in NEW:
    print(f"  {n}: {first(n)[:150]}")
show("\nfirst words that are her name and no more", [n for n in NEW if re.fullmatch(r"\W*maren holt\W*", first(n), re.I)])
show("first words that say who she waits for, or where paid work is", [n for n in NEW if re.search(r"party|waiting|guild|work|contract", first(n), re.I)])
show("lines of hers that name 'search for wolves'", held(r"search for (the )?wolves"))
show("lines of hers that name 'skin the wolves'", held(r"skin the wolves"))
show("she was a woodcutter or hauled timber (her record has the tanneries of the capital)", held(r"woodcutter|(hauling|cutting) timber", NEW))
show("another brother than the record's, who is younger and in the capital", held(r"older brother|brother\. He's still there", NEW))
show("lines of hers that spell out a command for the troll", held(r"attack the troll"))
show("after the troll she says that you will walk back to Parth together", held(r"walk(ing)? back to parth together"))
GOODBYE = r"your (own )?(lot|group|party|people) can catch up"
show("she says goodbye at the edge of town, and gives her own late party to the player", held(GOODBYE))


def home(name):
    """(the clock when she said goodbye, the clerk's hour being eight to six, and every later place and clock in Parth's guild house)."""
    for _, _, _, body in turns(plays[name]):
        if any(re.search(GOODBYE, l, re.I) for l in hers(body)):
            return [(m[1], m[2].strip()) for m in STATUS.finditer(body)][-1:]
    return []


show("...the page's clock then", {n: got[0] for n in plays if (got := home(n))})
show("the first clock and place of each new game", {n: STATUS.search(plays[n]).group(2, 3) for n in NEW})
typed = {}
for name, text in plays.items():
    k = sum(1 for _, _, t, _ in turns(text) if re.fullmatch(r"maren, attack the troll\W*", t.strip(), re.I))
    if k:
        typed[name] = k
show("'Maren, attack the troll' typed", typed)
show("plays that reach the pay for her hunt", held(r"(contract|hunt)[^\n]{0,60}\b(paid|complete)\b[^\n]*silver", of="page"))
show("'What should I do first?' asked, and whether the guild house is in her answer",
     {n: any("guild" in l.lower() for l in hers(b)) for n, text in plays.items() for _, _, t, b in turns(text) if "what should i do first" in t.lower()})
show("'attack the wolf' typed once the hunt's three were dead, and two more came",
     [n for n, text in plays.items() if any(re.fullmatch("attack the wolf", t.strip()) and "You go looking" in b and "wolf 2" in b for _, _, t, b in turns(text))])
show("deaths", held(r"\[You have died\.\]", of="page"))
