"""Collect delivered terminal pages and committed gift facts from an existing scratch slot.

    python tools/transfer_shadow.py SLOT --run-dir LLAMA_RUN --out NEW_DIR

Set MERAVIA_SAVES and MERAVIA_LOGS to scratch folders. Play the slot as usual.
Use the existing Meravia llama.cpp runtime. Match each pages.jsonl ID to the
numbered input in the sibling native recording. coverage.jsonl records every
WorldScene.play input, including unresolved evidence, receipt-only pages and
silence. A narration-channel line still needs an authorship check to count as
model-written. Engine notes on other subjects may exceed the gift evidence.
Each exported row covers a single outgoing inventory gift or its engine refusal.
The recipient_id identifies the person reading the page. The gift's recipient is
named as the acting character knew them. This observer makes no model calls.
"""
import argparse
from collections import Counter
from contextlib import contextmanager
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import get_ident
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from engine import actor, items
from ui import console


def scratch(path):
    path = Path(path).resolve()
    if any((parent / ".git").exists() for parent in (path, *path.parents)):
        raise ValueError(f"Choose a scratch path outside the worktrees: {path}")
    return path


def scratch_roots():
    if not all(os.environ.get(k) for k in ("MERAVIA_SAVES", "MERAVIA_LOGS")):
        raise ValueError("Set MERAVIA_SAVES and MERAVIA_LOGS to scratch folders.")
    return scratch(os.environ["MERAVIA_SAVES"]), scratch(os.environ["MERAVIA_LOGS"])


def saved_character(store, who):
    with store.character_rows(who) as present:
        if present:
            return store.load_player().character


def quantities(character):
    counts = Counter()
    for item in character.inventory:
        counts[items.display_name(item)] += item.quantity
    return counts


def custody_matches(before, after, previous, holder, count, name, who):
    """(c169) Check both persisted bags, including the identity and material of a split."""
    if previous is None:
        return False
    def index(lots):
        return {lot.uid: lot for lot in lots}
    source, remaining = index(before.inventory), index(after.inventory)
    old, current = index(previous.possessions), index(holder.possessions)
    bags = (before.inventory, after.inventory, previous.possessions, holder.possessions)
    if any(len(index(lots)) != len(lots) for lots in bags) or source.keys() & old.keys() or remaining.keys() & current.keys():
        return False
    if remaining.keys() - source.keys() or any(current.get(uid) != lot for uid, lot in old.items()):
        return False
    received = {uid: lot for uid, lot in current.items() if uid not in old}
    if not received or any(holder.possession_givers.get(uid) != who or items.display_name(lot) != name
                           for uid, lot in received.items()) or sum(lot.quantity for lot in received.values()) != count:
        return False
    for uid, lot in source.items():
        rest = remaining.get(uid)
        if rest == lot:
            continue
        if rest is None:
            if received.pop(uid, None) != lot:
                return False
            continue
        amount = lot.quantity - rest.quantity
        if amount <= 0 or rest.model_copy(update={"quantity": lot.quantity}) != lot:
            return False
        split = next((key for key, piece in received.items() if key not in source
                      and piece.model_copy(update={"uid": uid, "quantity": lot.quantity}) == lot
                      and piece.quantity == amount), None)
        if split is None:
            return False
        del received[split]
    return not received


def committed_facts(scene, text, before, revision, seq, labels, previous):
    store, who = scene.store, before.id
    if scene.acting != who or store._db.in_transaction:
        return {}
    ops = [op for op in store.load_operations()["ops"] if op["revision"] > revision]
    if not ops or ops[0]["revision"] != revision + 1:
        return {}
    actions = [op for op in ops if op["kind"].startswith(("action:", "act:", "command:"))]
    if (len(actions) != 1 or actions[0]["kind"] != "action:give" or actions[0]["actor"] != who
            or actions[0]["text"] != text or scene.line_failed
            or any(op["actor"] and op["actor"] != who for op in ops)):
        return {}
    after = saved_character(store, who)
    if after is None:
        return {}
    rows = actions[0]["rows"]
    refused = [row for row in rows if row["kind"] == "refused" and row.get("of") == who]
    deeds = [d for d in store.load_world_state().get("deeds", ())
             if d["kind"] == "gift" and d.get("seq", 0) > seq and d.get("by") == who]
    if len(refused) == 1 and not deeds and before.inventory == after.inventory and before.coins == after.coins:
        return {"transfer.refusal": "The engine refused the give action. It recorded no gift. "
                                    "The actor's pack and coin balance stayed unchanged. "
                                    f"The recorded reason was: {refused[0]['why']}."}
    if len(deeds) != 1 or refused or before.coins != after.coins:
        return {}
    gift = deeds[0]
    if gift.get("coin") or gift.get("npc") not in labels:
        return {}
    initial, final = quantities(before), quantities(after)
    count = gift["count"]
    names = {items.display_name(i) for i in before.inventory if scene.counted(i, count) == gift["item"]}
    if len(names) != 1:
        return {}
    name = names.pop()
    if count <= 0 or initial - final != {name: count} or final - initial:
        return {}
    facts = {"transfer.result": f"The engine recorded a gift to {labels[gift['npc']]}: {name}, quantity {count}. "
                               f"The actor's pack decreased by {count} under that item name.",
             "transfer.pack_after": f"After this transfer the actor has {final[name]} of {name} in their pack."}
    target = gift["npc"]
    if custody_matches(before, after, previous.get(target), store.load_npc(target), count, name, who):
        facts["transfer.custody"] = f"{labels[target]} received the actual goods the actor handed over: {name}, quantity {count}."
    return facts


def capture(scene, text, case_id, play):
    save_root, _ = scratch_roots()
    if save_root not in scene.store.root.resolve().parents:
        raise ValueError("This campaign is outside the scratch saves folder.")
    ch = console.channel()
    if type(ch) is not console.Stdout or (scene.actor.out is not None and scene.actor.out is not ch):
        raise ValueError("This observer requires the terminal output channel.")
    who = scene.acting
    before = saved_character(scene.store, who)
    revision = scene.store.revision()
    seq = scene.store.load_world_state().get("seq", 0)
    labels = {npc.id: npc.label(who) for npc in scene.present if not npc.gone}
    previous = {}
    for target in labels:
        try:
            previous[target] = scene.store.load_npc(target)
        except FileNotFoundError:
            pass
    chunks, shown_kinds, gaps = [], set(), set()
    source_thread = get_ident()
    layers = []
    real_emit, real_kind, real_ask = ch.emit, ch.get("kind"), ch.get("ask")

    @contextmanager
    def kind(name):
        with real_kind(name):
            if get_ident() != source_thread:
                yield
                return
            layers.append(name)
            try:
                yield
            finally:
                layers.pop()

    def emit(args, sep, end, flush):
        real_emit(args, sep, end, flush)
        if get_ident() != source_thread:
            return
        if actor.who() == who:
            chunks.append(sep.join(str(a) for a in args) + end)
            if any(str(a).strip() for a in args):
                shown_kinds.add(layers[-1] if layers else "terminal")
        else:
            gaps.add("unattributed terminal output")

    def ask(*args, **kwargs):
        gaps.add("nested terminal prompt")
        return real_ask(*args, **kwargs)

    # (c166) Capture words after the terminal emitted them, including framing and the engine receipt.
    with patch.object(ch, "emit", emit):
        ch.set("kind", kind)
        ch.set("ask", ask)
        try:
            result = play(scene, text)
        finally:
            ch.set("kind", real_kind)
            ch.set("ask", real_ask)
    facts = committed_facts(scene, text, before, revision, seq, labels, previous) if before else {}
    coverage = {"id": case_id, "actor_id": who, "recipient_id": who, "channels": sorted(shown_kinds),
                "transfer_evidence": "observed" if facts else "unsupported_or_unenrolled",
                "model_prose": "unverified" if shown_kinds & {"speech", "narration"} else "none",
                "delivery": "partial" if gaps else "observed", "gaps": sorted(gaps),
                "fact_scope": "gift and refusal records, and the acting character's pack and coin balance",
                "unverified": ["player intent", "receiver inventory", "identity among same-named items"]}
    if "transfer.custody" in facts:
        coverage["fact_scope"] += ", and the recipient's acquisition of the transferred lots"
        coverage["unverified"] = ["player intent"]
    if not facts or gaps:
        return result, None, coverage
    return result, {"id": case_id, "actor_id": who, "recipient_id": who, "facts": facts, "page": "".join(chunks)}, coverage


def publish(packet, target):
    """Publish a directory atomically, preserving even an empty destination created during play."""
    if os.name == "nt":
        packet.rename(target)
        return
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    src, dst = os.fsencode(packet), os.fsencode(target)
    if sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        result = libc.renameat2(-100, src, -100, dst, 1)  # AT_FDCWD and RENAME_NOREPLACE
    elif sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        result = libc.renamex_np(src, dst, 4)  # RENAME_EXCL
    else:
        raise OSError("This platform cannot publish an evidence directory without replacing an existing path.")
    if result != 0:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), str(target))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slot")
    parser.add_argument("--run-dir", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    saves_root, _ = scratch_roots()
    from storage import saves
    from storage.campaign import DB_NAME
    folder = (saves.folder_of() / args.slot).resolve()
    if (not saves.PLAIN.fullmatch(args.slot) or folder.parent != saves_root
            or not (folder / DB_NAME).is_file()):
        parser.error("Choose an existing scratch slot with a campaign database.")
    if os.path.lexists(args.out):
        raise FileExistsError(f"Output already exists: {args.out}")
    target = scratch(args.out)
    from tools import judge_sheet, page_helper
    judge_sheet.refuse(target)
    with TemporaryDirectory(dir=target.parent, prefix=".transfer-shadow-") as staging:
        packet = Path(staging) / target.name
        packet.mkdir()
        with page_helper.attached(args.run_dir):
            with (packet / "pages.jsonl").open("x", encoding="utf-8") as pages, (
                    packet / "coverage.jsonl").open("x", encoding="utf-8") as coverage:
                run_slot(args.slot, packet, pages, coverage)
        publish(packet, target)


def run_slot(slot, target, pages, coverage):
    from engine import recording
    from engine.session import CampaignSession
    from npc.traits import load_traits
    session = CampaignSession.open(slot)
    try:
        store = session.store
        scene = session.scene(load_traits(), store.load_player())
        play = type(scene).play
        with patch.object(recording, "FOLDER", str(target)):
            recorder = session.record(folder=target / "recording")

        def observe(text):
            result, row, seen = capture(scene, text, f"{target.name}/{recorder.n_input}", play)
            if row is not None:
                pages.write(json.dumps(row, ensure_ascii=False) + "\n")
                pages.flush()
            coverage.write(json.dumps(seen, ensure_ascii=False) + "\n")
            coverage.flush()
            return result

        with patch.object(scene, "play", observe):
            scene.run()
    finally:
        session.close()


if __name__ == "__main__":
    main()
