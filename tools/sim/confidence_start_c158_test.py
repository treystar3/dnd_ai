"""(c158) A separately frozen trial fixture can enroll one witness and their own physical record."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, ".")

with tempfile.TemporaryDirectory(prefix="confidence_start_") as tmp:
    base = Path(tmp)
    os.environ.update(MERAVIA_SAVES=str(base / "builder"), MERAVIA_LOGS=str(base / "logs"), MERAVIA_NO_SERVER="1")
    import simlib
    from engine import features
    from npc.life import populate_place
    from storage import saves
    from storage.campaign import CampaignStore

    simlib.install(simlib.Stub("warrior", 9))
    game = simlib.campaign("fixture", seed=9, location="tilted_plough", minutes=600)
    scene = game.scene
    scene.enter("tilted_plough")
    holder = scene.present[0]
    witness = populate_place(scene.store, scene.world, "guild_house", scene.catalog)[0]
    source = features.register(scene, "guild_house", "the sorting shelf", "ledge", "Cord hangs from the shelf.",
                               "known", "authored", extra={"holds": "clue", "clue": "The cord is blue."})
    scene.save()
    game.close()
    donor = base / "frozen/investigation/campaign.db"
    donor.parent.mkdir(parents=True)
    shutil.copyfile(base / "builder/fixture/campaign.db", donor)
    digest = hashlib.sha256(donor.read_bytes()).hexdigest()
    freeze = dict(arm="fixture-only", case="guild", db=str(donor), files={"campaign.db": digest}, evidence=source.ref,
                  holder=holder.id, holder_name=holder.name, followup=witness.id, followup_name=witness.name)
    path = base / "freeze.json"
    path.write_text(json.dumps(freeze), encoding="utf8")
    spec = dict(source_sha256=digest, source=source.ref, account_by=witness.id, record_name="the cord book",
                appearance="The book rests on a wooden stand.", account="I received two lengths of undyed cord.",
                motive="The clerk wants an accurate count.", requires="Describe the cord and leave room for uncertainty.",
                risk="Naming a worker without evidence could end their employment.")

    def write_spec(raw):
        payload = base / "confidence.json"
        payload.write_text(raw, encoding="utf8")
        (base / "confidence.sha256").write_text(hashlib.sha256(payload.read_bytes()).hexdigest(), encoding="ascii")

    def run(*args):
        env = dict(os.environ, TMP=str(base), TEMP=str(base), TMPDIR=str(base), PYTHONUTF8="1")
        return subprocess.run([sys.executable, "tools/investigation_start.py", str(path), *args], capture_output=True,
                              env=env, encoding="utf8")

    write_spec(json.dumps(spec))
    result = run("--confidence")
    assert result.returncode == 0, result.stderr
    handoff = json.loads(result.stdout)
    home = Path(handoff["environment"]["MERAVIA_SAVES"])
    clone = CampaignStore.open_or_create(handoff["slot"], home)
    try:
        assert saves.list_saves(home)[0]["ready"]
        part = clone.load_entity(source.ref)
        binding = part.data["confidence"]
        doc = clone.load_entity(binding["record_ref"])
        assert doc.ref == features.ref_of("guild_house", "cord_book") and doc.ref in part.data["links"]
        assert binding == {**{k: spec[k] for k in ("motive", "requires", "risk")}, "record_ref": doc.ref}
        assert part.data["interview_contact"] == doc.data["account_by"] == witness.id
        assert doc.data["confidence_source"] == source.ref and doc.data["private_account"] == spec["account"]
        assert doc.place == part.place and doc.state == "known" and doc.data["holds"] == "none" and "clue" not in doc.data
        assert spec["account"] not in json.dumps(part.data) and spec["account"] not in doc.data["what"]
        assert not doc.data.get("readings") and not part.data.get("observations")
        from tools.investigation_start import bind_confidence
        try:
            bind_confidence(clone, part, spec)
        except ValueError:
            pass
        else:
            raise AssertionError("rebound a source already enrolled")
    finally:
        clone.close()
    (base / "confidence.json").write_text("{}", encoding="utf8")
    assert run("--confidence").returncode != 0
    original = run()
    assert original.returncode == 0, original.stderr
    ordinary = json.loads(original.stdout)
    clone = CampaignStore.open_or_create(ordinary["slot"], Path(ordinary["environment"]["MERAVIA_SAVES"]))
    try:
        assert "confidence" not in clone.load_entity(source.ref).data and clone.load_entity(doc.ref) is None
    finally:
        clone.close()
    for bad in ({"source_sha256": "0" * 64}, {"source": "feature:road:other"}, {"account_by": holder.id},
                {"record_name": source.name}, {"account": ""}, {"appearance": spec["account"]}, {"clue": spec["account"]}):
        write_spec(json.dumps(dict(spec, **bad)))
        assert run("--confidence").returncode != 0, bad
    write_spec(json.dumps(spec)[:-1] + ', "account_by": "another"}')
    assert run("--confidence").returncode != 0
    assert hashlib.sha256(donor.read_bytes()).hexdigest() == digest
    print("PASS matched author and source, reachable private document, separate opt in, checksums and rejected bindings")
