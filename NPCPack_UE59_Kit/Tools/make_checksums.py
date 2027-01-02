"""Regenerate SHA256SUMS.txt for the kit. Run after any intentional change (e.g. after reimporting meshes)."""
import hashlib, os
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {"Saved", "Intermediate", "DerivedDataCache", "Binaries", "__pycache__", ".git"}
rows = []
for dp, dirs, files in os.walk(K):
    dirs[:] = sorted(d for d in dirs if d not in SKIP)
    for f in sorted(files):
        p = os.path.join(dp, f); rel = "./" + os.path.relpath(p, K).replace("\\", "/")
        if rel == "./SHA256SUMS.txt": continue
        with open(p, "rb") as h: rows.append((rel, hashlib.sha256(h.read()).hexdigest()))
with open(os.path.join(K, "SHA256SUMS.txt"), "w", newline="\n") as out:
    out.writelines(f"{h}  {rel}\n" for rel, h in sorted(rows))
print("wrote", len(rows), "checksums")
