"""(f926) A person's memory of what someone did is kept per who it is about: a disguised buyer and the same buyer undisguised are two memories."""
import sys
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import simlib
from core.models import PublicPersona
from engine import actor, items, memory, public_identity, regard

simlib.install(simlib.Stub("warrior", 926))
simlib.quiet_console()
bad = []


def check(label, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + label, file=sys.__stdout__)
    if not ok:
        print("     ", detail, file=sys.__stdout__)
        bad.append(label)


def rows(store, holder, about):
    got = store._db.execute("SELECT subject, times, kind FROM npc_memory WHERE npc_id = ? AND about = ? AND forgotten = 0 ORDER BY id",
                            (holder, about)).fetchall()
    return [(r[0], r[1]) for r in got]


def buy(ws, seller, ware, label):
    with actor.bind(ws.actor), ws.operation("action:buy", label) as op:
        ws.buy_ware(seller, ware, count=1, quiet=True)
    assert op.state == "committed", op.failure


def disguise(ws, store, who, on):
    state = ws.player_of(who)
    if on:
        state.public_persona = PublicPersona(name="Grey Heron", disguise="warded_hood")
        state.character.equipment["head"] = items.make("warded_hood", "common", 1)
    else:
        state.character.equipment.pop("head", None)
    store.save_player(state, who)


# (1) the audit's case: undisguised then disguised, the same ware
with closing(simlib.campaign("memory_subject_f926_1", seed=8, minutes=120, location="tilted_plough")) as game:
    ws, store = game.scene, game.store
    ws.enter("tilted_plough")
    who = ws.acting
    seller = next(n for n in ws.present if n.role == "innkeeper")
    regard.meet(seller, who, ws.minutes)
    store.save_npc(seller)
    st = ws.player_of(who)
    st.character.coins = 5000
    store.save_player(st, who)
    ware = next(w for w in ws.wares_of(seller) if w.item == "wine")
    about = f"deed:trade:{ware.name}"
    buy(ws, seller, ware, "I buy a jar of wine.")
    disguise(ws, store, who, True)
    check("(setup) the disguise reads as the persona", public_identity.visible_ref(ws.player_of(who), who) == f"persona:{who}")
    buy(ws, seller, ware, "I buy a jar of wine, hooded.")
    got = rows(store, seller.id, about)
    check("(1) a disguised buyer and the same buyer undisguised are two memories on the merchant, one time each",
          sorted(got) == sorted([(who, 1), (f"persona:{who}", 1)]), got)

    # (1b) what the merchant is shown: an unlinked merchant sees only the hooded face's row; a linked one sees both
    def seen_by(npc):
        v = public_identity.conversation_view(npc, ws.player_of(who), who)
        return sorted((m.subject, m.times) for m in v.memories if m.about == about)
    seller = store.load_npc(seller.id)
    seller.recognized_personas.pop(who, None)
    check("(1b) hooded and unlinked, the merchant is shown only the persona's purchase (relabelled to the speaker), times 1",
          seen_by(seller) == [(who, 1)], seen_by(seller))
    seller.recognized_personas[who] = True
    check("(1b) hooded and linked, the merchant is shown both purchases", seen_by(seller) == [(who, 1), (who, 1)], seen_by(seller))

    # (2) the same face again still counts up
    seller = store.load_npc(seller.id)  # (f926) drop 1b's in-memory link so case 2 stands alone
    disguise(ws, store, who, False)
    buy(ws, seller, ware, "I buy a jar of wine again.")
    got = dict(rows(store, seller.id, about))
    check("(2) the same undisguised buyer buying the same ware again counts up on its one row (times 2), the persona's stays 1",
          got == {who: 2, f"persona:{who}": 1}, got)

    # (4) no subject merges as before
    seller = store.load_npc(seller.id)
    for _ in range(2):
        memory.keep(seller, "A cart went by.", day=1, turn=1, subject="", kind="noticed", about="seen:cart", minute=ws.minutes)
        store.save_npc(seller)
    got = rows(store, seller.id, "seen:cart")
    check("(4) a memory with no subject merges as before (one row, counted up)", got == [("", 2)], got)

# (3) not a trade: two characters do the same remembered thing to one person
with closing(simlib.campaign("memory_subject_f926_3", seed=8, minutes=120, location="tilted_plough")) as game:
    ws, store = game.scene, game.store
    ws.enter("tilted_plough")
    other = simlib.stood_beside(ws, "vessa")
    npc = ws.present[0]
    for who in (ws.acting, "vessa", ws.acting):
        npc = store.load_npc(npc.id)
        memory.keep(npc, "Someone set a ledger down.", day=1, turn=1, subject=who, kind="experienced", about="act:ledger", minute=ws.minutes)
        store.save_npc(npc)
    got = rows(store, npc.id, "act:ledger")
    check("(3) two different characters doing the same remembered thing leave two rows, each its own subject; the first counts up on its own",
          sorted(got) == sorted([(ws.acting, 2), ("vessa", 1)]), got)
    del ws.player_of

# (5) a second merchant
with closing(simlib.campaign("memory_subject_f926_5", seed=8, minutes=120, location="trading_square")) as game:
    ws, store = game.scene, game.store
    ws.enter("trading_square")
    who = ws.acting
    shops = [n for n in ws.present if n.role != "innkeeper" and [w for w in ws.wares_of(n) if w.item]]
    check("(5 setup) a merchant other than the innkeeper stands in the square", bool(shops), [n.role for n in ws.present])
    if shops:
        seller = shops[0]
        regard.meet(seller, who, ws.minutes)
        store.save_npc(seller)
        st = ws.player_of(who)
        st.character.coins = 5000
        store.save_player(st, who)
        ware = next(w for w in ws.wares_of(seller) if w.item)
        about = f"deed:trade:{ware.name}"
        buy(ws, seller, ware, "I buy one.")
        disguise(ws, store, who, True)
        buy(ws, seller, ware, "I buy one, hooded.")
        got = rows(store, seller.id, about)
        check("(5) the rule holds for any merchant", sorted(got) == sorted([(who, 1), (f"persona:{who}", 1)]), (seller.role, got))

# (6) the cap
with closing(simlib.campaign("memory_subject_f926_6", seed=8, minutes=120, location="tilted_plough")) as game:
    ws, store = game.scene, game.store
    ws.enter("tilted_plough")
    npc = ws.present[0]
    cap = memory.cap(npc.id, "experienced")
    npc = store.load_npc(npc.id)
    for i in range(cap * 2):
        memory.keep(npc, f"A visitor {i} set a ledger down.", day=1, turn=1, subject=f"visitor{i}", kind="experienced", about="act:ledger", minute=i)
    store.save_npc(npc)
    n = store._db.execute("SELECT COUNT(*) FROM npc_memory WHERE npc_id = ? AND kind = 'experienced' AND forgotten = 0", (npc.id,)).fetchone()[0]
    kept = sorted(r[0] for r in store._db.execute(
        "SELECT subject FROM npc_memory WHERE npc_id = ? AND kind = 'experienced' AND forgotten = 0 AND about = 'act:ledger'", (npc.id,)))
    want = sorted(f"visitor{i}" for i in range(cap, cap * 2))
    check("(6) many subjects fill a kind to exactly its cap, the newest kept (the trim path, not the merge, holds the bound)",
          n == cap and kept == want, (n, cap, kept[:3]))

sys.exit(1 if bad else 0)
