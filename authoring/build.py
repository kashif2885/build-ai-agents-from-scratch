"""Course build tool.

Usage (from the repo root, with the course .venv):
    python authoring/build.py diagrams  m01      # render diagrams to <module>/images
    python authoring/build.py notebooks m01      # build .ipynb from authoring sources
    python authoring/build.py run       m01      # execute notebooks in place (needs .env)
    python authoring/build.py videos    m01      # build narrated videos into build/videos
    python authoring/build.py all       m01      # all of the above, in order
Use "all-modules" instead of a module id to process every module.
"""
from __future__ import annotations

import importlib.util
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "authoring"))

from lib.nbsrc import build_notebook  # noqa: E402

COURSE = yaml.safe_load((ROOT / "authoring" / "course.yaml").read_text(encoding="utf-8"))
BUILD = ROOT / "build"


def module_paths(mid: str):
    m = COURSE["modules"][mid]
    return ROOT / m["dir"], ROOT / "authoring" / "modules" / mid, m


def do_diagrams(mid: str):
    from lib.render import Renderer
    mdir, adir, _ = module_paths(mid)
    f = adir / "diagrams.py"
    if not f.exists():
        return
    spec = importlib.util.spec_from_file_location(f"diagrams_{mid}", f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    with Renderer() as r:
        for name, fn in mod.DIAGRAMS.items():
            d = fn()
            out = mdir / "images" / f"{name}.png"
            r.html_to_png(d.html(), out, d.w, d.h, scale=1)
            print(f"  diagram  {out.relative_to(ROOT)}")


def do_notebooks(mid: str):
    mdir, adir, m = module_paths(mid)
    for nb in m.get("notebooks", []):
        src, dest = adir / f"{nb}.nb.md", mdir / f"{nb}.ipynb"
        build_notebook(src, dest)
        print(f"  notebook {dest.relative_to(ROOT)}")


def do_run(mid: str):
    from lib.runner import execute
    mdir, _, m = module_paths(mid)
    for nb in m.get("notebooks", []):
        t = time.time()
        execute(mdir / f"{nb}.ipynb")
        print(f"  executed {nb}.ipynb in {time.time() - t:.0f}s")


def do_videos(mid: str):
    from lib.video import build_video
    mdir, adir, m = module_paths(mid)
    for script in sorted((adir / "video").glob("*.yaml")):
        t = time.time()
        out = BUILD / "videos" / Path(m["dir"]).name / f"{script.stem}.mp4"
        build_video(script, mdir, BUILD, out)
        print(f"  video    {out.relative_to(ROOT)} ({out.stat().st_size/1e6:.1f} MB, {time.time() - t:.0f}s)")


STEPS = {"diagrams": [do_diagrams], "notebooks": [do_notebooks], "run": [do_run], "videos": [do_videos],
         "all": [do_diagrams, do_notebooks, do_run, do_videos]}

if __name__ == "__main__":
    step, target = sys.argv[1], sys.argv[2]
    mids = list(COURSE["modules"]) if target == "all-modules" else [target]
    for mid in mids:
        print(f"[{mid}] {step}")
        for fn in STEPS[step]:
            fn(mid)
