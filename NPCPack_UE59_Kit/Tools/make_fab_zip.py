"""Run OUTSIDE Unreal, AFTER the import succeeded and you tested/cleaned the project.  python make_fab_zip.py <ProjectFolder> <output.zip>
Builds a Fab-style upload: <Project>.uproject (plugin list emptied), Config/, Content/<Project>/ only - no Python scripts, no SourceAssets, no Saved/Intermediate.
Aborts if Content contains anything but the single pack folder, or if the pack is empty."""
import sys, os, json, zipfile
proj = os.path.abspath(sys.argv[1]); out = os.path.abspath(sys.argv[2]); name = [f for f in os.listdir(proj) if f.endswith(".uproject")][0][:-9]
content = os.path.join(proj, "Content"); entries = [e for e in os.listdir(content) if not e.startswith(".")]
if entries != [name]: sys.exit(f"Fab requires exactly one folder Content/{name}; found {entries}")
files = [(os.path.join(dp, f), os.path.relpath(os.path.join(dp, f), proj)) for dp, _, fs in os.walk(os.path.join(content, name)) for f in fs if not f.startswith(".")]
if not any(p.endswith(".uasset") for p, _ in files): sys.exit("Content pack contains no .uasset files - run the import first")
if any(p.endswith(".py") for p, _ in files): sys.exit("Python files found inside Content - remove them (Fab forbids them outside Content/Python)")
up = json.load(open(os.path.join(proj, name + ".uproject"))); up["Plugins"] = []
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr(f"{name}/{name}.uproject", json.dumps(up, indent=2))
    for p, rel in files: z.write(p, f"{name}/{rel}")
    cfg = os.path.join(proj, "Config", "DefaultEngine.ini")
    if os.path.exists(cfg): z.write(cfg, f"{name}/Config/DefaultEngine.ini")
print("wrote", out, len(files), "content files")
