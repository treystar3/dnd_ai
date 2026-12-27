import pickle, sys, json
a, b = (pickle.load(open(p, "rb")) for p in sys.argv[1:3])
print("inputs", len(a), len(b))
seen = {}
def walk(x, y, path, i):
    if x == y: return
    if isinstance(x, str) and isinstance(y, str) and x[:1] in "{[" and y[:1] in "{[":
        try: x, y = json.loads(x), json.loads(y)
        except Exception: pass
        else: return walk(x, y, path + "~", i) if x != y else seen.setdefault(path + " (the order or the spacing alone)", [i, 0, "", ""])
    if isinstance(x, dict) and isinstance(y, dict):
        for k in sorted(set(x) | set(y), key=str): walk(x.get(k, "<absent>"), y.get(k, "<absent>"), f"{path}/{k}", i)
    elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y):
        for n, (p, q) in enumerate(zip(x, y)): walk(p, q, f"{path}[]", i)
    else:
        s = seen.setdefault(path, [i, 0, str(x)[:160], str(y)[:160]]); s[1] += 1
for i, (x, y) in enumerate(zip(a, b), 1): walk(x, y, "", i)
for p, (i, n, x, y) in sorted(seen.items()): print(f"{p}: first after input {i}, {n} times: {x!r} -> {y!r}")
print("differences:", len(seen))
