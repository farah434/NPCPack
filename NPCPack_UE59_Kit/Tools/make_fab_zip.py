"""Run OUTSIDE Unreal, AFTER the import succeeded and you tested/cleaned the project.  python make_fab_zip.py <ProjectFolder> <output.zip>
Builds a Fab-style upload: <Project>.uproject (plugin list emptied), Config/, Content/<Project>/ only - no Python scripts, no SourceAssets, no Saved/Intermediate.
Aborts if Content contains anything but the single pack folder, or if the pack is empty."""
import sys, os, json, zipfile, re, hashlib
# skeletal meshes as they were BEFORE the C2 headwear/prop fix; packaging them would ship the old parts
PRE_C2 = {
    "PoliceOfficer": "ca5950aba28b4f2ea502c0c792e439901d7b7a97e948ea2038019f26fa266762",
    "SecurityGuard": "ed276b7756b2671e08a8a9e0b68071e7f6627144a70bf2afe1075e07faee11e5",
    "ConstructionWorker": "9255389ad14d8641aebc17b0d885214e41f332979d3e93e8a1a2ec288ae045bf",
    "Mechanic": "fb0f3c658747f67c1f097617fe90129e3b5c30e42f351632d95263eb59239d00",
    "DeliveryWorker": "c0f28d53103d03c1eef397d6a51ca524badba6dc1f2da27ac9e260a382c6553e",
    "Shopkeeper": "2a9cc321bc6fb0a1392f061fb4f9d5c5d4be7d21f715373acbf740f06b738242",
    "StreetVendor": "70b68050d03d0b0bb44eebf56f5571a5b6649c7ff66fc0c07cca2c365c2703d4",
}
proj = os.path.abspath(sys.argv[1]); out = os.path.abspath(sys.argv[2]); name = [f for f in os.listdir(proj) if f.endswith(".uproject")][0][:-9]
content = os.path.join(proj, "Content"); entries = [e for e in os.listdir(content) if not e.startswith(".")]
if entries != [name]: sys.exit(f"Fab requires exactly one folder Content/{name}; found {entries}")
files = [(os.path.join(dp, f), os.path.relpath(os.path.join(dp, f), proj)) for dp, _, fs in os.walk(os.path.join(content, name)) for f in fs if not f.startswith(".")]
if not any(p.endswith(".uasset") for p, _ in files): sys.exit("Content pack contains no .uasset files - run the import first")
if any(p.endswith(".py") for p, _ in files): sys.exit("Python files found inside Content - remove them (Fab forbids them outside Content/Python)")
stale = []
for n, h in PRE_C2.items():
    p = os.path.join(content, name, "Characters", n, f"SK_{n}.uasset")
    if not os.path.isfile(p): sys.exit(f"missing {p}")
    if hashlib.sha256(open(p, "rb").read()).hexdigest() == h: stale.append(n)
if stale: sys.exit(f"STOP: these meshes are still the pre-C2 versions, run Scripts/reimport_c2_meshes.py first: {stale}")
up = json.load(open(os.path.join(proj, name + ".uproject"))); up["Plugins"] = []
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr(f"{name}/{name}.uproject", json.dumps(up, indent=2))
    for p, rel in files: z.write(p, f"{name}/{rel}")
    cfg = os.path.join(proj, "Config", "DefaultEngine.ini")
    if os.path.exists(cfg):
        # drop the Android file server section: it holds an access token and buyers do not need it
        ini = open(cfg, encoding="utf-8").read()
        ini = re.sub(r"(?ms)^\[/Script/AndroidFileServerEditor[^\]]*\].*?(?=^\[|\Z)", "", ini)
        z.writestr(f"{name}/Config/DefaultEngine.ini", ini)
print("wrote", out, len(files), "content files")
