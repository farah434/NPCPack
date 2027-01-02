"""Read PNG dimensions without third-party packages."""
import os, struct
def png_sizes(folder):
    out = {}
    for f in os.listdir(folder):
        if f.lower().endswith(".png"):
            with open(os.path.join(folder, f), "rb") as fh:
                out[f] = struct.unpack(">II", fh.read(24)[16:24])
    return out
