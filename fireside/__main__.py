"""python -m fireside            play, in the browser
python -m fireside --text     play in the terminal"""
from __future__ import annotations

import argparse
from pathlib import Path

from fireside.mind import wake
from fireside.server import Game, serve
from fireside.world import World

SAVES = Path(__file__).with_name("saves")


def text_game(game: Game) -> None:
    """The same table without a page. `undo` takes the last turn back."""
    heard = game.listen()
    stands = {kind: heard.get() for kind in ("world", "story", "busy")}
    print(stands["story"]["turns"][-1]["passage"] if stands["story"]["turns"] else "Sit down. Who are you, and what are you after?")
    while True:
        line, begun = input("\n> ").strip(), len(stands["story"]["turns"])
        if stands.get("stakes", {}).get("line") and line in ("", "push"):
            asked = {"what": "roll", "push": line == "push"}
        elif line == "undo":
            asked = {"what": "back"}
        elif line or not begun:
            asked = {"what": "line" if begun else "begin", "text": line}
        else:
            continue
        game.hear(asked)
        while (e := heard.get()) != {"kind": "busy", "busy": False}:
            stands[e["kind"]] = e
            match e["kind"]:
                case "settled" if e["roll"]:
                    print(f"\n[{' '.join(map(str, e['roll']['dice']))}] {e['roll']['grade']}\n")
                case "words":
                    print(e["text"], end="", flush=True)
                case "lost":
                    print(e["why"])
                case "stakes" if e.get("line"):
                    print(at_stake(e))
        turns = stands["story"]["turns"]
        if len(turns) > begun:
            print("\n" + "".join(f"\n  {n}" for n in turns[-1]["notes"]))
        elif line == "undo" and turns:
            print(turns[-1]["passage"])


def at_stake(e: dict) -> str:
    odds = lambda o: ", ".join(f"{grade} {share:.0%}" for grade, share in o.items())            # noqa: E731
    push = f", `push` for one more die at the cost of one grit ({odds(e['pushed'])})" if "pushed" in e else ""
    against = f"{e['against']['name']} gives way: {e['against']['worn']} of {e['against']['tough']}" if e["against"] else ""
    badly = f"If it goes badly: {e['badly']}" + (f" ({e['price']})" if e["price"] else "") \
        + "\nAt a cost: you have it, and some of that as well" + (f" ({e['part']})" if e["part"] else "")
    return "\n".join(filter(None, [f"\n{e['tries']}", badly, against, f"{e['dice']}: {', '.join(e['because'])}. {odds(e['odds'])}.",
                                   f"Enter to roll{push}, or say what you do instead."]))


def main() -> None:
    args = argparse.ArgumentParser(prog="fireside", description="A game master at a fireside table, on your own machine.")
    args.add_argument("--text", action="store_true", help="play in the terminal")
    args.add_argument("--save", default="story", help="the name of the game to go on with, or to begin (default: story)")
    args.add_argument("--port", type=int, default=8126)
    a = args.parse_args()
    print("Waking the model. The first time takes a moment.")
    mind, server = wake()
    try:
        game = Game(World(SAVES / f"{a.save}.jsonl"), mind)
        if a.text:
            text_game(game)
        else:
            serve(game, a.port)
    except (KeyboardInterrupt, EOFError):
        print()
    finally:
        if server:
            server.terminate()


if __name__ == "__main__":
    main()
