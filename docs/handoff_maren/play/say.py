"""Harness (pod): python say.py PORT 'line' ... : types each line in turn and prints what the page shows. 'FIRST' prints the opening."""
import json, sys, urllib.request
port, lines = sys.argv[1], sys.argv[2:]
def call(path, body=None):
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=None if body is None else json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=1200).read())
for line in lines:
    if line == "FIRST":
        r = call("/first"); print(r["text"] if r["ready"] else "[not ready yet] " + r.get("error", "")); continue
    if line == "KEEP":
        print(call("/keep")); continue
    r = call("/say", {"text": line})
    print(f"> {line}\n\n{r['text']}\n\n({r.get('seconds')}s)\n" + "-" * 60)
