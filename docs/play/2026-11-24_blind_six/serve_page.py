"""Start the game with its window served to a browser, not a desktop window, and write the page's address to a file.
Run from the checkout to be played: python serve_page.py <file for the address> [--new]. Changes nothing in the game's code."""
import os
import runpy
import sys
import webbrowser

out = sys.argv[1]
sys.modules["webview"] = None                 # importing it now raises ImportError: the game falls back to a browser page


def _note(url, *a, **k):
    with open(out, "w", encoding="utf-8") as f:
        f.write(url)
    return True


webbrowser.open = _note
sys.argv = ["main.py", "--gui"] + sys.argv[2:]
sys.path.insert(0, os.getcwd())
runpy.run_path("main.py", run_name="__main__")
