"""Run this on YOUR machine to close the last provenance gap.
1. Download MakeHuman's official pack:  https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
   (mirror: https://files2.makehumancommunity.org/...)  - listed on https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html
2. python verify_against_official.py <that zip> <SOURCE_FILE_HASHES.csv>
It reports, per source file used in this product, whether the official zip contains a byte-identical file.
Differences are expected only where the Makehuman-2 mirror updated materials; geometry (.obj/.mhclo) and textures (.png) that differ must be reviewed before selling."""
import zipfile, hashlib, csv, sys, collections
z = zipfile.ZipFile(sys.argv[1]); off = {}
for n in z.namelist():
    if not n.endswith("/"): off.setdefault(n.split("assets/", 1)[-1] if "assets/" in n else n, hashlib.sha256(z.read(n)).hexdigest())
res = collections.Counter(); diff = []
for r in csv.DictReader(open(sys.argv[2])):
    key = r["file"].split("assets/", 1)[-1]; h = off.get(key)
    st = "missing_in_official" if h is None else ("identical" if h == r["sha256"] else "DIFFERENT"); res[st] += 1
    if st != "identical": diff.append((st, r["file"], r["asset_id"]))
print(dict(res)); [print(" ", d) for d in diff[:80]]
sys.exit(1 if diff else 0)
