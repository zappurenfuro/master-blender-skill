"""python scripts/test_first_run.py : checks the gate against a temp state file, never the real one."""
import os, subprocess, sys, tempfile
from pathlib import Path

script = str(Path(__file__).with_name("first_run.py"))
with tempfile.TemporaryDirectory() as d:
    env = {**os.environ, "MASTER_BLENDER_STATE": str(Path(d) / "s" / "state.json")}
    run = lambda *a: subprocess.run([sys.executable, script, *a], env=env, capture_output=True, text=True).stdout.strip()
    assert run("check") == "FIRST_RUN"
    assert run("mark", "Shark X-Ray") == "RETURNING"
    assert run("check") == "RETURNING"
    assert '"Shark X-Ray"' in (Path(d) / "s" / "state.json").read_text()
print("ok; real state untouched:", not (Path.home() / ".master-blender-skill").exists())
