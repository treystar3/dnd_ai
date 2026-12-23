"""Play the game.

    python main.py            the home page: continue, load another game, or start a new one
    python main.py --new      start a new character straight away (every other game stays saved)
    python main.py --debug    show what the engine is deciding behind the scenes
    python main.py --gui      play in a window instead of the terminal (needs: pip install pywebview; falls back to your browser)
    python main.py --check    check the data and the window's files, write logs/selfcheck.log, exit 0 when all is well (the build runs it)
    Meravia.exe               the built game opens its window by itself (--terminal for the text version, --check as above)

On start the game starts its own model server from runtime/ and models/ (data/runtime/server.yaml, llm/runtime.py) and shows the home
page while it loads; Continue waits for it behind one line, New Game's first pages open at once (f528).

Type 'quit' to save and exit.
"""

import argparse
import sys
from contextlib import nullcontext

import os

import config
from core import paths
from core.version import VERSION

if paths.FROZEN:
    os.chdir(paths.APP)          # saves/ and logs/ live beside the exe
from engine import actor
from engine.session import CampaignSession
from npc.traits import load_traits
from scenes.goddess import ThresholdScene
from ui import console
from llm.errors import Cancelled, LLMError                     # (f514) from the module that imports no model client
from world.loader import WorldError, authored


def utf8_streams() -> None:
    """(f565) Streams that take any glyph: a windowed build's are UTF-8 devnull, a redirected one is made UTF-8."""
    for name in ("stdout", "stderr"):
        s = getattr(sys, name)
        if s is None:
            setattr(sys, name, open(os.devnull, "w", encoding="utf-8"))
        elif hasattr(s, "reconfigure") and (s.encoding or "").lower().replace("-", "") != "utf8":
            s.reconfigure(encoding="utf-8", errors="replace")


def options(argv=None):
    """The command line, read. (f636) --debug is the first player's preference."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--new", action="store_true", help="start a new game")
    parser.add_argument("--debug", action="store_true", help="show engine decisions")
    parser.add_argument("--gui", action="store_true", help="play in a window instead of the terminal")
    parser.add_argument("--phone-trial", action="store_true", help="open the window with separate home Wi-Fi trial campaigns")
    parser.add_argument("--terminal", action="store_true", help="play in the terminal (the built app opens a window by default)")
    parser.add_argument("--check", action="store_true", help="check the data and the window's files, write logs/selfcheck.log and exit: 0 when all is well")
    args = parser.parse_args(argv)
    actor.prefs().debug = args.debug
    return args


def main():
    args = options()
    utf8_streams()
    if args.check:                                     # (f775) the build's check: nothing started, nothing locked, the answer its exit code
        from core import selfcheck
        sys.exit(selfcheck.run(say=console.out))
    if args.phone_trial:
        from ui.gui.phone_profile import profile_dir
        trial_profile = profile_dir()
        # (c140) The home page and every campaign it opens must see the trial library from the first storage import.
        os.environ["MERAVIA_SAVES"] = str(trial_profile / "trials")
        paths.TRIAL_LOGS = trial_profile / "logs"
        args.gui = True
    import atexit
    from engine import turnlog
    atexit.register(turnlog.write_session_stats)   # and the session leaves its one line in logs/sessions.jsonl
    try:
        if args.gui or (paths.FROZEN and not args.terminal):
            from ui import gui
            gui.launch(lambda bridge: guarded(lambda: play(args, bridge), bridge), title=config.GAME_TITLE)
        else:
            guarded(lambda: play(args), None)
    finally:
        if config.BACKEND != "llama":                  # (f528) the game's own server stops with the game
            from llm import launch, runtime
            launch.stop()                              # (f526) the load screen's server, when it started one
            runtime.stop_for_game()                    # (f522) ...or the one started before the page (the dormant case)


def play(args, bridge=None):
    from llm.gateway import trim_log
    trim_log()

    screen = None
    if config.BACKEND == "llama":                  # (f521) a llama-server started by hand: wait for it, and start nothing
        from llm import backend
        try:
            backend.load()
        except Exception as e:
            console.out(f"The llama-server at DND_LLAMA_URL could not be reached ({e}).")
            return
    else:                                          # (f528) the game as it ships: its own llama-server (f522), loaded behind the home page
        from llm import launch, runtime
        if launch.screen_on():                     # (f526) the owner's lines are in: the load runs behind the home page
            screen = launch.Screen(say=console.now("out"), ask=console.now("ask"),
                                   progress=lambda f: console.setup_progress(f, launch.line("loading") or ""),   # only while it waits
                                   uncover=lambda: console.creation_done())    # (f539) creation's page, over the could-not-wake page
            if not screen.begin():
                return
            launch.SCREEN["screen"] = screen
            import atexit
            atexit.register(launch.stop)
        elif not runtime.start_for_game(say=console.now("out")):   # a tree without the lines (the dormant case): the load before the page
            return

    from engine import data_check                  # the character data, checked as one system before anything uses it
    problems = data_check.check()
    if problems:
        console.out("The character data has problems (fix these in data/):\n" + "\n".join(f"  - {p}" for p in problems))
        sys.exit(1)
    try:
        written = authored()                       # (f434) the world as written: checked here, read by the home page, never played on
    except WorldError as e:
        console.out(str(e))
        sys.exit(1)
    catalog = load_traits()

    if not paths.FROZEN or args.terminal:
        from core import updates
        info = updates.available(timeout=3.0)          # (f780) the switch is asked in updates alone, as the window's check asks it
        if info:
            console.note(f"A newer version ({info['version']}) is available (this is {info.get('current', VERSION)}): {info['page']}")
            if info.get("again"):
                console.note(f"You've installed it already, but the game still says {info.get('current', VERSION)}. The installer for that release was "
                             "probably built before its version number went up, so installing it again won't change anything.")

    campaigns(written, catalog, bridge, screen=screen, new=args.new)


def campaigns(written, catalog, bridge, *, screen=None, new=False, prepare=None):
    # (f961) The private phone runs this same solo loop with a model the host owns.
    from scenes import home
    from storage import saves
    from storage.campaign import PlayerState, SaveRefused
    choice = ("new", "") if new else None
    while True:
        console.combat_state(None)                 # a fight from the game just left must not linger in the window
        if choice is None:
            choice = home.choose(written)          # (f345) the home page: continue, load, new, delete, or quit
        kind, name = choice
        choice = None
        if kind == "quit":
            return
        if prepare is not None and prepare():
            continue
        if kind == "new":
            name = saves.new_name()                    # (f526) New Game's first pages open while the model loads; its first call waits
        elif screen is not None:
            console.home_done()                        # (f539) the home page goes first: the loading line, the could-not-wake page and
            if not screen.wait():                      # its choices are told in the story it would cover. Continue waits for the load
                return                                 # behind the loading line (Try again, or Quit)
        try:
            session = CampaignSession.open(name)       # (f453) the campaign's session: its store, its map (f434: its own, never another
        except SaveRefused as e:                       # save's), the work it starts in the background, and what it closes when it ends
            console.note(str(e))
            continue
        if kind != "new":
            saves.touch(name)                          # (f742) a new game is listed once its character is saved, so no way out leaves a dead row
        console.home_done()
        if screen is not None:
            screen.flush()                             # (f526's review) what the load said, now, on this thread, at a page's edge;
                                                       # (f539) after the home page has gone, whose going clears the window's story
        store, world = session.store, session.world
        if store.player_exists():
            player = store.load_player()
            console.note(f"Continuing as {player.character.name}, {player.character.custom_class}.")
        else:
            player = None
            try:
                threshold = ThresholdScene(session=session)
                character = threshold.run()
                if character is not None:
                    made = PlayerState(character=character, location=world.start_location)
                    if getattr(threshold, "skip_first", False):     # (f855) skipped at creation: what her two yeses set, on this character
                        from engine import mentor
                        made.mentor["skipped"] = True
                        mentor.set_stage(made, "done")
                    store.save_player(made)
                    player = made
                    saves.touch(name)
            finally:
                if player is None:                     # (f742) any way out with no character; closed first, or Windows keeps the folder
                    try:
                        session.close()
                        if kind == "new":
                            saves.discard(name)
                    except Exception as e:             # (f742) a cleanup that fails is written down, never in place of the way out
                        from engine import crashlog
                        crashlog.record(e, "leaving character creation")
            if player is None:
                continue                               # Main menu during creation

        if screen is not None:
            screen.flush()                             # (f539) a load that finished during creation: its warning before the story
        scene = session.scene(catalog, player)
        if config.RECORD:                              # (f440) this session, kept so the real turn can replay it (tools/rerun.py)
            session.record()
        phone_host = getattr(bridge, "phone_host", None)
        try:
            if phone_host is not None:
                from ui.gui.phone_profile import register_trial
                register_trial(store, phone_host.profile)
            with bridge.campaign(name, scene.acting, outcomes=store.input_outcomes) if bridge is not None else nullcontext():
                scene.run()
        finally:
            try:
                if phone_host is not None:
                    phone_host.disable()
            finally:
                session.close()                        # the recorder, the background work, the database (written through as it goes;
                                                       # closing folds the write-ahead log in) and every binding this campaign set
            saves.touch(name)                          # (f672) the Continue card's "played" is when it was last played, not opened
        if getattr(scene, "to_menu", False):
            choice = None                              # the main menu: New game, Load and the rest are there; the server stays loaded
        else:
            return


def guarded(run, bridge):
    """Run the game and turn the known failures into readable messages (in the terminal or the window)."""
    try:
        run()
    except Cancelled:
        pass                                           # (f516) the game closing took its call back: nothing failed, nothing to say
    except LLMError as e:
        from engine import crashlog
        crashlog.record(e, "outside a turn: the model gave no usable answer")             # (f449) written down, so the logs sent carry it
        console.out("\nSomething went wrong behind the scenes, and the game has to stop here.")
        console.out("If you were already playing, your game is saved up to where it stopped. You'll pick up from there next time.")
        console.out("If you were still making your character, nothing was saved. Start the game again to make one.")
        console.out(f"(For a bug report, see logs/llm_calls.jsonl and logs/crash.log: {e})")
        if bridge:
            bridge.failed = True
    except KeyboardInterrupt:
        console.out("\nInterrupted. Your game is saved up to where it stopped.")
    except SystemExit:
        raise
    except Exception as e:
        from engine import crashlog
        crashlog.record(e, "outside a turn")                   # (f449) a fault in a turn no longer reaches here (scenes/world.py turn); these are the rest
        if bridge:
            bridge.failed = True
        if bridge:
            import traceback
            console.out("\nSomething went wrong and the game has to stop. Your game is saved up to where it stopped.")
            console.out("The details are written to logs/crash.log.")
            console.out(traceback.format_exc())
        else:
            raise
    finally:
        if paths.FROZEN and not bridge:
            input("\nPress Enter to close...")


if __name__ == "__main__":
    main()
