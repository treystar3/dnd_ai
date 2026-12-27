import pickle, sys, json, difflib
a, b = (pickle.load(open(p, "rb")) for p in sys.argv[1:3])
print("requests", len(a), len(b))
for i, (x, y) in enumerate(zip(a, b)):
    if x[1] == y[1] and x[0] == y[0]: continue
    print(f"--- request {i} {x[0]} / {y[0]}")
    tx, ty = ("\n".join(m["content"] for m in json.loads(t[1])) if t[1] not in ("null", "") else "" for t in (x, y))
    for l in difflib.unified_diff(tx.splitlines(), ty.splitlines(), lineterm="", n=0):
        print("   ", l[:300])
