"""A frozen source becomes a marked scratch game, with its existing clue and intended witness."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, ".")
with tempfile.TemporaryDirectory(prefix="investigation_start_") as tmp:
    base = Path(tmp)
    os.environ.update(MERAVIA_SAVES=str(base / "builder"), MERAVIA_LOGS=str(base / "logs"), MERAVIA_NO_SERVER="1")
    import simlib
    from engine import features
    from npc.life import populate_place
    from storage import saves
    from storage.campaign import CampaignStore

    simlib.install(simlib.Stub("warrior", 3))
    g = simlib.campaign("fixture", seed=743, location="trading_square", minutes=240)
    ws = g.scene
    ws.enter("trading_square")
    holder = ws.present[0]
    recipient = populate_place(ws.store, ws.world, "watch_tower", ws.catalog)[0]
    site = features.register(ws, "watch_tower", "the shelter", "chamber", "A mark.", "known", "authored",
                             extra={"holds": "clue", "clue": "One mark is visible."})
    ws.save()
    g.close()
    source = base / "frozen" / "investigation" / "campaign.db"
    source.parent.mkdir(parents=True)
    shutil.copyfile(base / "builder/fixture/campaign.db", source)
    before = hashlib.sha256(source.read_bytes()).hexdigest()
    manifest = {"arm": "fixture-only", "case": "control", "files": {"campaign.db": before}, "db": str(source),
                "holder": holder.id, "holder_name": holder.name, "followup": recipient.id, "followup_name": recipient.name, "evidence": site.ref}
    env = dict(os.environ, TMP=str(base), TEMP=str(base), TMPDIR=str(base), PYTHONUTF8="1")
    def run(data):
        path = base / "freeze.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return subprocess.run([sys.executable, "tools/investigation_start.py", str(path)], capture_output=True, env=env,
                              encoding="utf-8")
    result = run(manifest)
    assert result.returncode == 0, result.stderr
    handoff = json.loads(result.stdout)
    target = Path(handoff["environment"]["MERAVIA_SAVES"])
    assert target.is_relative_to(base) and target != base / "builder"
    listed = saves.list_saves(target)
    assert len(listed) == 1 and listed[0]["name"] == handoff["slot"] and listed[0]["ready"]
    clone = CampaignStore.open_or_create(handoff["slot"], target)
    try:
        part = clone.load_entity(site.ref)
        assert part.data["interview_contact"] == recipient.id and not part.data.get("observations")
        assert clone.meta.minutes == 240 and clone.load_player().location == "trading_square"
    finally:
        clone.close()
    for invalid in (dict(manifest, files={"campaign.db": "0" * 64}), dict(manifest, followup="absent"),
                    dict(manifest, followup=holder.id, followup_name=holder.name), dict(manifest, evidence="../other"),
                    dict(manifest, db=str(base / "../campaign.db")), dict(manifest, arm="pilot-off"),
                    dict(manifest, holder=42)):
        assert run(invalid).returncode != 0, invalid
    assert hashlib.sha256(source.read_bytes()).hexdigest() == before
    print("PASS frozen source hash, untouched donor, menu-ready private copy, exact participants and rejected mismatches")

