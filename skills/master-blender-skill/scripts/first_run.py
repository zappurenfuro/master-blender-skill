"""First-use gate: `check` prints FIRST_RUN or RETURNING, `mark <style>` records the pick.
State lives in ~/.master-blender-skill/state.json; MASTER_BLENDER_STATE overrides the path (used by the test)."""
import json, os, sys, time
from pathlib import Path

STATE = Path(os.environ.get("MASTER_BLENDER_STATE") or Path.home() / ".master-blender-skill" / "state.json")

a = sys.argv[1:]
if a[:1] == ["check"]:
    print("RETURNING" if STATE.exists() else "FIRST_RUN")
elif a[:1] == ["mark"] and len(a) > 1:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({"style": " ".join(a[1:]), "date": time.strftime("%Y-%m-%d")}), encoding="utf-8")
    print("RETURNING")
else:
    sys.exit('usage: first_run.py check | mark "<style>"')
