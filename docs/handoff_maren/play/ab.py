"""Harness (pod): logged npc_voice calls asked again as they were and with words changed.
python ab.py RUN N NEEDLE VARS.json LOG...   VARS: {name: [[regex, new], ...]} on the last user turn; needle 'a|b' found in it"""
import json, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
run, n, needle, table, logs = sys.argv[1], int(sys.argv[2]), sys.argv[3], json.load(open(sys.argv[4])), sys.argv[5:]
server = json.load(open(Path(run) / "server.json"))
url = f"http://127.0.0.1:{server['port']}/v1/chat/completions"
def ask(messages, seed):
    body = {"messages": messages, "temperature": 0.8, "n_predict": 400, "seed": seed, "repeat_penalty": 1.0, "repeat_last_n": 0, "chat_template_kwargs": {"enable_thinking": False}, "cache_prompt": True}
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", "Authorization": f"Bearer {server['key']}"})
    return json.loads(urllib.request.urlopen(req, timeout=120).read())["choices"][0]["message"]["content"]
seen, most = set(), int(__import__("os").environ.get("MOST", "4"))
for log in logs:
    for x in open(log, encoding="utf-8"):
        r = json.loads(x)
        ms = r.get("messages") or []
        if r.get("task") != "npc_voice" or r["attempt"] or not ms: continue
        u = ms[-1]["content"]
        if not u.startswith("WHO") or not any(k in u for k in needle.split("|")): continue
        key = u.split("FOR:")[-1]
        if key in seen or len(seen) >= most: continue
        seen.add(key); print("\n###", log.split("/")[-3], key.strip()[:600])
        for name, subs in {"as it is": [], **table}.items():
            t = u
            for a, b in subs: t = re.sub(a, b, t)
            print("--", name, "" if t != u or not subs else "(unchanged)")
            for s in range(n): print("   ", " ".join(ask([*ms[:-1], {**ms[-1], "content": t}], 100 + s).split()), flush=True)
