"""
Chain Pulley Scraper, FLAT version (no raised grip rim): the same outline, slot and Ø18 finger hole,
but the whole part is the plain 1.2 mm plate. Spec: chain_pulley_scraper_flat_description.md.

This script runs chain_pulley_scraper_build.py with three settings overridden (below), so both
versions always share one outline/slot/hole definition. Object and collection: ChainScraperFlat.
Run in Blender (Open > Run Script; keep chain_pulley_scraper_build.py in the same folder), or
    python run_blender.py projects/chain_pulley_scraper/chain_pulley_scraper_flat_build.py
"""
import os
import bpy

OVERRIDES = {                       # setting line in the main script -> replacement
    'COLL_NAME = "ChainScraper"': 'COLL_NAME = "ChainScraperFlat"',
    'OBJ_NAME = "ChainScraper"': 'OBJ_NAME = "ChainScraperFlat"',
    'RIM = True ': 'RIM = False',
}

try:
    _here = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _here = ""
_main = os.path.join(_here, "chain_pulley_scraper_build.py")
if not os.path.isfile(_main):       # Blender text editor: look for the file next to any open text / the .blend
    for t in bpy.data.texts:
        cand = os.path.join(os.path.dirname(bpy.path.abspath(t.filepath)), "chain_pulley_scraper_build.py") if t.filepath else ""
        if cand and os.path.isfile(cand):
            _main = cand
            break
with open(_main, encoding="utf8") as f:
    _src = f.read()
for old, new in OVERRIDES.items():
    if old not in _src:
        raise RuntimeError(f"setting not found in the main script: {old!r}")
    _src = _src.replace(old, new, 1)
exec(compile(_src, _main, "exec"), {"__file__": _main, "__name__": "__main__"})
