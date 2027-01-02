"""Build the engine-independent source package (FBX + textures) for CGTrader or Fab's FBX listing.
Usage: python Tools/make_source_zip.py <output.zip>     (needs Pillow)
Roughness / Metallic / AO grayscale maps are split losslessly from the ORM textures. Output is reproducible."""
import io, os, sys, zipfile
from PIL import Image
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); out = os.path.abspath(sys.argv[1])
TOP = "NPCPack_Source/"
def add(z, arc, data):
    info = zipfile.ZipInfo(TOP + arc, date_time=(2027, 1, 1, 0, 0, 0)); info.compress_type = zipfile.ZIP_DEFLATED
    z.writestr(info, data)
def read(p):
    with open(p, "rb") as f: return f.read()
def png(im):
    b = io.BytesIO(); im.save(b, "PNG", optimize=False); return b.getvalue()
with zipfile.ZipFile(out, "w") as z:
    src = os.path.join(K, "SourceAssets")
    for dp, dirs, files in os.walk(src):
        dirs.sort()
        for f in sorted(files):
            p = os.path.join(dp, f); rel = os.path.relpath(p, src).replace("\\", "/")
            if rel.startswith("Previews/"): continue
            if f.endswith("_ORM.png"):
                ao, rough, metal = Image.open(p).convert("RGB").split()
                stem = rel[:-len("_ORM.png")]
                add(z, stem + "_Roughness.png", png(rough)); add(z, stem + "_Metallic.png", png(metal))
                if ao.getextrema() != (255, 255): add(z, stem + "_AO.png", png(ao))
            else:
                add(z, rel, read(p))
    for f in sorted(os.listdir(os.path.join(K, "Previews"))):
        add(z, "Previews/" + f, read(os.path.join(K, "Previews", f)))
    for f in ("TECHNICAL.md", "KNOWN_ISSUES.md", "LICENSE_MANIFEST.md", "LICENSE_MANIFEST.csv"):
        add(z, "Documentation/" + f, read(os.path.join(K, "Documentation", f)))
    add(z, "README.txt", read(os.path.join(K, "Documentation", "README_SOURCE_PACKAGE.txt")))
print("wrote", out)
