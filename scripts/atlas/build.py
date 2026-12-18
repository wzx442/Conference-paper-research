"""Run from repo root: python scripts/atlas/build.py <data-plugin>/output_formats/html [--preview]"""
from pathlib import Path
import json, shutil, subprocess, sys
project = Path("work/atlas").resolve()
runtime = Path(sys.argv[1]).resolve() / "scripts"
snapshot = Path("work/full.json").resolve()
here = Path(__file__).parent
def run(script, *args):
    subprocess.run(["node", str(runtime/script), *args], check=True, stdout=subprocess.DEVNULL)
if not (project/"src/data.json").exists():
    run("prepare-data-app.mjs", "--surface", "dashboard", "--output",str(project),"--snapshot",str(snapshot))
file = project/"src/data.json"
app = json.loads(file.read_text(encoding="utf8"))
app.update(json.loads(snapshot.read_text(encoding="utf8")))
app["buildStatus"] = "creating" if "--preview" in sys.argv else "complete"
file.write_text(json.dumps(app,ensure_ascii=False),encoding="utf8")
for name in ["DashboardContent.jsx","dashboard.css"]:
    shutil.copyfile(here/name, project/"src/content/dashboard"/name)
args = ["--project-dir", str(project)]
run("data-app.mjs", "build", *args, "--separate-data")
if "--preview" not in sys.argv:
    target = project/".data-app-offline/exports/security-research-full.html"
    run("data-app.mjs", "export-html", *args, "--output",str(target))
    shutil.copyfile(target, Path("dashboard")/target.name)
    print("Exported", target.name, target.stat().st_size)
