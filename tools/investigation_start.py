"""Prepare a fresh Load-menu game from a frozen fixture-only investigation manifest (c157).

    python tools/investigation_start.py PATH/TO/freeze.json [--confidence]

Reports the new temporary slot and its session environment as JSON.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tempfile
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def frozen_source(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("arm") != "fixture-only":
        raise ValueError("Expected a fixture-only freeze manifest.")
    for field in ("db", "evidence", "holder", "holder_name", "followup", "followup_name"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            raise ValueError(f"Missing or invalid manifest field {field}.")
    files = data.get("files")
    checksum = files.get("campaign.db") if isinstance(files, dict) else None
    if not isinstance(checksum, str) or not re.fullmatch(r"[a-fA-F0-9]{64}", checksum):
        raise ValueError("Expected a SHA-256 digest for campaign.db.")
    recorded = PurePosixPath(data["db"].replace("\\", "/"))
    relative = Path("frozen", "investigation", "campaign.db")
    if ".." in recorded.parts or recorded.parts[-3:] != relative.parts:
        raise ValueError("Invalid frozen database path.")
    # (c157) Use the manifest's local frozen sibling even when a bundle moves to another machine.
    source = (path.parent / relative).resolve(strict=True)
    if not source.is_relative_to(path.parent) or not source.is_file():
        raise ValueError("The frozen database must be a file inside the manifest's folder.")
    return data, source, checksum.lower()


def bind(store, data):
    feature = store.load_entity(data["evidence"])
    if (not feature or feature.kind != "feature" or feature.state in ("unseen", "gone")
            or not feature.data.get("clue") or any(k in feature.data for k in ("interview_contact", "observations"))
            or feature.data.get("read")):
        raise ValueError("Expected an unread, registered clue with no contact binding.")
    if not store.player_exists() or data["holder"] == data["followup"]:
        raise ValueError("Expected a starting character and two distinct participants.")
    player = store.load_player()
    for key, place in (("holder", player.location), ("followup", feature.place)):
        npc_id = data[key]
        npc = store.load_npc(npc_id) if store.npc_exists(npc_id) else None
        if not npc or npc.gone or npc.location != place or npc.name != data[key + "_name"] or npc.id not in store.load_place(place).residents:
            raise ValueError(f"The frozen {key} does not match the resident at the required location.")
    feature.data["interview_contact"] = data["followup"]
    store.save_entity(feature)
    return feature


def frozen_confidence(folder, donor_hash):
    def sibling(name):
        file = (folder / name).resolve(strict=True)
        if not file.is_relative_to(folder) or not file.is_file():
            raise ValueError(f"Expected {name} inside the fixture folder.")
        return file

    def unique(pairs):
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise ValueError("Duplicate field in confidence fixture.")
        return fields

    payload = sibling("confidence.json").read_bytes()
    digest = hashlib.sha256(payload).hexdigest()
    if digest != sibling("confidence.sha256").read_text(encoding="ascii").strip().lower():
        raise ValueError("The confidence fixture does not match its frozen SHA-256.")
    spec = json.loads(payload.decode("utf8"), object_pairs_hook=unique)
    fields = {"source_sha256", "source", "account_by", "record_name", "appearance", "account", "motive", "requires", "risk"}
    if not isinstance(spec, dict) or set(spec) != fields or any(not isinstance(v, str) or not v.strip() for v in spec.values()):
        raise ValueError("Invalid confidence fixture fields.")
    if spec["source_sha256"] != donor_hash:
        raise ValueError("The confidence fixture belongs to a different frozen game.")
    return spec, digest


def bind_confidence(store, source, spec):
    from engine import features
    from world.loader import authored

    world = authored()
    record_ref = features.ref_of(source.place, features.slug(spec["record_name"]))
    if (source.ref != spec["source"] or source.data.get("interview_contact") != spec["account_by"]
            or source.kind != "feature" or source.state not in ("known", "explored")
            or not isinstance(source.data.get("clue"), str) or not source.data["clue"].strip()
            or any(key in source.data for key in ("confidence", "confidence_source", "private_account"))
            or not features.walked_to(world.places.get(source.place))):
        raise ValueError("Expected an unbound, reachable public source and its own designated witness.")
    if store.load_entity(record_ref):
        raise ValueError("The private record needs a new feature reference.")
    for part in store.find_entities(kind="feature"):
        existing = part.data.get("confidence")
        if part.data.get("confidence_source") == source.ref or (isinstance(existing, dict) and existing.get("record_ref") == record_ref):
            raise ValueError("Duplicate confidence binding in the frozen game.")
    folded = lambda value: " ".join(value.casefold().split())
    if any(folded(spec["account"]) in folded(spec[key]) for key in ("record_name", "appearance", "motive", "requires", "risk")):
        raise ValueError("The fixture repeats the private account in a public field.")
    # (c158) Register the physical record without rolling a public clue for its contents.
    ws = SimpleNamespace(world=world, store=store, minutes=store.meta.minutes)
    doc = features.register(ws, source.place, spec["record_name"], "marks", spec["appearance"], "known", "authored",
                            links=[source.ref], extra={"holds": "none", "confidence_source": source.ref,
                                                       "account_by": spec["account_by"], "private_account": spec["account"]})
    linked = store.load_entity(source.ref)
    linked.data["confidence"] = {"record_ref": doc.ref, **{key: spec[key] for key in ("motive", "requires", "risk")}}
    store.save_entity(linked)


def prepare(path, confidence=False):
    from core import paths
    from storage import saves
    path = path.resolve(strict=True)
    data, source, checksum = frozen_source(path)
    trial = frozen_confidence(path.parent, checksum) if confidence else None
    temp_parent = Path(tempfile.gettempdir()).resolve()
    protected = [ROOT, saves.folder_of(), paths.logs(), source.parent]
    if any(temp_parent.is_relative_to(folder.resolve()) for folder in protected):
        raise ValueError("The system temp directory points inside the original game, its logs or the frozen source.")
    with tempfile.TemporaryDirectory(prefix="meravia-investigation-", dir=temp_parent, delete=False) as area:
        scratch = Path(area)
        environment = {"MERAVIA_SAVES": str(scratch / "campaigns"), "MERAVIA_LOGS": str(scratch / "diagnostics"),
                       "MERAVIA_RUN": str(scratch / "run"), "DND_INVESTIGATION_EVIDENCE": "1", "DND_LODGING_AGREEMENTS": "0"}
        try:
            os.environ.update(environment)
            from storage.campaign import CampaignStore, DB_NAME
            home = Path(environment["MERAVIA_SAVES"])
            slot = saves.new_name(home)
            folder = home / slot
            folder.mkdir(parents=True)
            copy = folder / DB_NAME
            shutil.copyfile(source, copy)
            with copy.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != checksum:
                    raise ValueError("The database copy does not match the frozen SHA-256.")
            store = CampaignStore.open_or_create(slot, home)
            try:
                with store.transaction():
                    feature = bind(store, data)
                    if trial:
                        bind_confidence(store, feature, trial[0])
            finally:
                store.close()
            saves.touch(slot, home)
            listed = next((row for row in saves.list_saves(home) if row["name"] == slot and row["ready"]), None)
            if listed is None:
                raise ValueError("The scratch game could not be selected for loading.")
            ready = {"slot": slot, "environment": environment, "menu": listed, "source_sha256": checksum}
            if trial:
                ready["confidence_sha256"] = trial[1]
            return ready
        except BaseException:
            if scratch.parent == temp_parent and scratch.name.startswith("meravia-investigation-"):
                shutil.rmtree(scratch)
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("freeze", type=Path)
    parser.add_argument("--confidence", action="store_true", help="Enroll the separately checksummed witness fixture beside the freeze.")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.freeze, args.confidence), indent=2))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")

