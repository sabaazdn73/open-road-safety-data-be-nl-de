#!/usr/bin/env python3
"""Write open-road-safety-data.mcpb, the bundle for the Claude desktop app, from server.py, manifest.json and icon.png."""
import os, zipfile
here = os.path.dirname(os.path.abspath(__file__))
with zipfile.ZipFile(os.path.join(here, "open-road-safety-data.mcpb"), "w", zipfile.ZIP_DEFLATED) as z:
    for n in ("manifest.json", "server.py", "icon.png"):
        i = zipfile.ZipInfo(n, (2026, 12, 25, 0, 0, 0)); i.external_attr = 0o644 << 16; i.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(i, open(os.path.join(here, n), "rb").read())
