"""Build a narrated lesson video from a YAML script.

Each video has two parts:
  Part 1 · The ideas  - slides with diagrams
  Part 2 · The code   - screenshots of the executed notebook, cell by cell

Every narration sentence becomes one clip: a 1920x1080 frame (slide + caption)
plus neural TTS audio. Clips are concatenated into one MP4.
"""
from __future__ import annotations

import asyncio
import hashlib
import html
import re
import subprocess
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
import yaml

from .render import Renderer, data_uri
from .runner import to_html
from .theme import ACCENT, FONT, MONO, INK, MUTED, BG, COURSE, AUTHOR

W, H = 1920, 1080
DEFAULT_VOICE = "en-US-AndrewNeural"
# If a voice keeps failing on the speech service, the whole video switches to the next one
# (never a mix of voices inside one video).
FALLBACK_VOICES = ["en-US-AvaMultilingualNeural", "en-US-BrianNeural"]
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
PAUSE = 0.35  # seconds of silence after each sentence

# ---------------------------------------------------------------- narration

def chunk_text(text: str, limit: int = 170) -> list[str]:
    """Split narration into caption-sized chunks on sentence boundaries."""
    text = " ".join(text.split())
    sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", text)
    chunks, cur = [], ""
    for s in sentences:
        if cur and len(cur) + 1 + len(s) > limit:
            chunks.append(cur)
            cur = s
        else:
            cur = f"{cur} {s}".strip()
    if cur:
        chunks.append(cur)
    return chunks


_SPEAK = re.compile(r"\{([^|{}]+)\|([^{}]+)\}")


def caption_of(text: str) -> str:
    """{shown|spoken} -> shown"""
    return _SPEAK.sub(r"\1", text)


def speech_of(text: str) -> str:
    """{shown|spoken} -> spoken"""
    return _SPEAK.sub(r"\2", text).replace("`", "")


def tts_with_fallback(texts: list[str], cache: Path, voice: str) -> tuple[str, list[tuple[Path, float]]]:
    """Try the requested voice, then each fallback voice, for the whole video."""
    errors = []
    for v in [voice] + [f for f in FALLBACK_VOICES if f != voice]:
        try:
            return v, tts_batch(texts, cache, v)
        except Exception as e:
            errors.append(f"{v}: {type(e).__name__}")
            print(f"  ⚠️ voice {v} failed ({type(e).__name__}); trying the next voice")
    raise RuntimeError("All voices failed: " + "; ".join(errors))


def tts_batch(texts: list[str], cache: Path, voice: str, rate: str = "-4%", parallel: int = 3) -> list[tuple[Path, float]]:
    """Generate (or reuse cached) narration for every text. Returns (wav, seconds) per text."""
    cache.mkdir(parents=True, exist_ok=True)
    paths = []
    for text in texts:
        key = hashlib.sha1(f"{voice}|{rate}|{text}".encode()).hexdigest()[:16]
        paths.append((text, cache / f"{key}.mp3", cache / f"{key}.wav"))

    async def one(sem, text, mp3):
        async with sem:
            for attempt in range(6):
                try:
                    await edge_tts.Communicate(text, voice, rate=rate).save(str(mp3))
                    return
                except Exception:
                    if attempt == 5:
                        raise
                    await asyncio.sleep(min(30, 2 ** attempt))

    async def run_all():
        sem = asyncio.Semaphore(parallel)
        await asyncio.gather(*(one(sem, t, m) for t, m, w in paths if not w.exists()))

    asyncio.run(run_all())
    out = []
    for text, mp3, wav in paths:
        if not wav.exists():
            subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(mp3), "-ar", "48000", "-ac", "2", str(wav)], check=True)
        with wave.open(str(wav)) as w:
            out.append((wav, w.getnframes() / w.getframerate()))
    return out

# ------------------------------------------------------------------- frames

CSS = f"""
* {{ box-sizing: border-box; }}
html, body {{ margin:0; width:{W}px; height:{H}px; overflow:hidden; background:{BG}; font-family:{FONT}; color:{INK}; }}
.top {{ position:absolute; left:0; right:0; top:0; height:84px; display:flex; align-items:center; gap:20px;
        padding:0 56px; border-bottom:2px solid #dfe6e7; background:#ffffff; }}
.brand {{ font-size:24px; font-weight:700; color:{ACCENT}; letter-spacing:0.02em; }}
.lesson {{ font-size:24px; color:{MUTED}; }}
.spacer {{ flex:1; }}
.part {{ font-size:22px; font-weight:700; padding:6px 16px; border-radius:999px; color:#fff; }}
.part.p1 {{ background:#1f5fa8; }} .part.p2 {{ background:#c27c0e; }} .part.p0, .part.p3 {{ background:{ACCENT}; }}
.step {{ font-size:22px; color:{MUTED}; font-variant-numeric:tabular-nums; }}
.stage {{ position:absolute; left:0; right:0; top:84px; bottom:200px; padding:40px 64px; display:flex; flex-direction:column; gap:24px; }}
.cap {{ position:absolute; left:0; right:0; bottom:0; height:200px; background:{INK}; color:#fff;
        display:flex; align-items:center; justify-content:center; padding:0 120px; text-align:center;
        font-size:36px; line-height:1.4; }}
h1 {{ margin:0; font-size:56px; line-height:1.15; letter-spacing:-0.01em; }}
.row {{ flex:1; display:flex; gap:48px; min-height:0; align-items:center; }}
.bul {{ flex:0 0 40%; display:flex; flex-direction:column; gap:22px; font-size:36px; line-height:1.35; }}
.bul.wide {{ flex:1; font-size:42px; }}
.bul div {{ display:flex; gap:18px; }}
.bul div::before {{ content:""; flex:none; width:16px; height:16px; margin-top:16px; border-radius:50%; background:{ACCENT}; }}
.img {{ flex:1; height:100%; display:flex; align-items:center; justify-content:center; min-width:0; }}
.img img {{ max-width:100%; max-height:100%; border-radius:18px; box-shadow:0 8px 30px rgba(20,32,35,0.12); background:#fff; }}
code {{ font-family:{MONO}; font-variant-ligatures:none; background:#e0efec; padding:2px 10px; border-radius:8px; font-size:0.9em; }}
.big {{ flex:1; display:flex; flex-direction:column; justify-content:center; gap:28px; padding:0 40px; }}
.big .stmt {{ font-size:66px; font-weight:700; line-height:1.2; letter-spacing:-0.01em; }}
.big .note {{ font-size:36px; color:{MUTED}; line-height:1.4; }}
.title {{ position:absolute; inset:0 0 200px 0; background:{ACCENT}; color:#fff; padding:110px 120px; display:flex; flex-direction:column; justify-content:center; gap:22px; }}
.title .k {{ font-size:30px; letter-spacing:0.12em; text-transform:uppercase; opacity:0.85; }}
.title .t {{ font-size:96px; font-weight:700; line-height:1.05; letter-spacing:-0.02em; max-width:1400px; }}
.title .s {{ font-size:38px; opacity:0.92; max-width:1300px; line-height:1.35; }}
.title .by {{ font-size:32px; opacity:0.9; }}
.title .by b {{ font-weight:700; }}
.credit {{ font-size:26px; color:{MUTED}; margin-top:6px; }}
.title .parts {{ display:flex; gap:18px; margin-top:20px; }}
.title .parts span {{ font-size:28px; padding:10px 22px; border-radius:999px; background:rgba(255,255,255,0.16); }}
.deco {{ position:absolute; right:90px; top:90px; opacity:0.22; }}
.section {{ position:absolute; inset:84px 0 200px 0; display:flex; flex-direction:column; justify-content:center; padding:0 140px; gap:26px; }}
.section .n {{ font-size:34px; font-weight:700; letter-spacing:0.12em; text-transform:uppercase; }}
.section .h {{ font-size:110px; font-weight:700; letter-spacing:-0.02em; line-height:1; }}
.section .d {{ font-size:40px; color:{MUTED}; max-width:1400px; line-height:1.4; }}
.codewrap {{ flex:1; min-height:0; display:flex; flex-direction:column; gap:18px; }}
.codehead {{ display:flex; gap:16px; align-items:center; }}
.chip {{ font-family:{MONO}; font-size:24px; padding:6px 16px; border-radius:10px; background:#fdf1dc; color:#8a5300; border:2px solid #c27c0e; }}
.notepill {{ font-size:28px; color:{INK}; }}
.card {{ flex:1; min-height:0; background:#fff; border-radius:16px; box-shadow:0 8px 30px rgba(20,32,35,0.12);
         display:flex; flex-direction:column; align-items:center; justify-content:center; padding:18px; gap:10px; overflow:hidden; }}
.card img {{ flex:none; }}
.endgrid {{ flex:1; display:grid; grid-template-columns: 1.2fr 1fr; gap:48px; align-items:center; }}
.next {{ background:#fff; border:3px solid {ACCENT}; border-radius:20px; padding:36px; font-size:36px; line-height:1.4; }}
.next b {{ display:block; color:{ACCENT}; font-size:26px; letter-spacing:0.1em; text-transform:uppercase; margin-bottom:10px; }}
"""

DECO = """<svg class="deco" width="520" height="520" viewBox="0 0 520 520"><g stroke="#fff" stroke-width="6" fill="none">
<line x1="100" y1="110" x2="380" y2="90"/><line x1="380" y1="90" x2="420" y2="360"/><line x1="420" y1="360" x2="150" y2="420"/>
<line x1="150" y1="420" x2="100" y2="110"/><line x1="100" y1="110" x2="420" y2="360"/></g><g fill="#fff">
<circle cx="100" cy="110" r="34"/><circle cx="380" cy="90" r="34"/><circle cx="420" cy="360" r="34"/><circle cx="150" cy="420" r="34"/></g></svg>"""


def _md_inline(s: str) -> str:
    s = html.escape(str(s))
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    return s


def frame_html(scene: dict, caption: str, meta: dict, images_dir: Path, cell_imgs: list[Path]) -> str:
    t = scene["type"]
    part = scene.get("_part", 0)
    if t == "end":
        part = 3
    part_lbl = {0: "Introduction", 1: "Part 1 · The ideas", 2: "Part 2 · The code", 3: "Recap"}[part]
    step = scene.get("_step", "")
    top = (f'<div class="top"><span class="brand">{COURSE}</span><span class="lesson">{html.escape(meta["lesson"])} · '
           f'{html.escape(meta["title"])}</span><span class="spacer"></span>'
           f'<span class="step">{step}</span><span class="part p{part}">{part_lbl}</span></div>')
    cap = f'<div class="cap">{_md_inline(caption)}</div>'

    if t == "title":
        body = (f'<div class="title">{DECO}<div class="k">{COURSE} · {html.escape(meta["lesson"])}</div>'
                f'<div class="t">{html.escape(meta["title"])}</div>'
                f'<div class="s">{_md_inline(meta.get("subtitle",""))}</div>'
                f'<div class="by">A course by <b>{AUTHOR}</b></div>'
                f'<div class="parts"><span>Part 1 · The ideas</span><span>Part 2 · The code</span></div></div>')
        return _page(body + cap)
    if t == "section":
        color = "#1f5fa8" if scene.get("part") == 1 else "#c27c0e"
        body = (f'<div class="section"><div class="n" style="color:{color}">Part {scene.get("part")}</div>'
                f'<div class="h">{html.escape(scene["heading"])}</div><div class="d">{_md_inline(scene.get("text",""))}</div></div>')
        return _page(top + body + cap)
    if t == "slide" and scene.get("image") and not scene.get("bullets"):
        # Diagram-only slide: the diagram has its own title, so let it fill the stage.
        body = (f'<div class="stage" style="padding:20px 40px"><div class="img">'
                f'<img src="{data_uri(images_dir / scene["image"])}" style="box-shadow:none;border-radius:12px"></div></div>')
        return _page(top + body + cap)
    if t == "slide":
        bullets = scene.get("bullets") or []
        img = scene.get("image")
        parts = []
        if bullets:
            cls = "bul" if img else "bul wide"
            parts.append(f'<div class="{cls}">' + "".join(f"<div><span>{_md_inline(b)}</span></div>" for b in bullets) + "</div>")
        if img:
            parts.append(f'<div class="img"><img src="{data_uri(images_dir / img)}"></div>')
        body = f'<div class="stage"><h1>{_md_inline(scene["heading"])}</h1><div class="row">{"".join(parts)}</div></div>'
        return _page(top + body + cap)
    if t == "big":
        body = (f'<div class="stage"><div class="big"><div class="stmt">{_md_inline(scene["text"])}</div>'
                f'<div class="note">{_md_inline(scene.get("note",""))}</div></div></div>')
        return _page(top + body + cap)
    if t == "code":
        # Scale screenshots to fill the card (max 1.45x so short cells don't become huge).
        from PIL import Image
        sizes = [Image.open(p).size for p in cell_imgs]
        max_w, max_h = 1720, 600 - 10 * (len(cell_imgs) - 1)
        total_h = sum(h for _, h in sizes) or 1
        widest = max((w for w, _ in sizes), default=1)
        f = min(1.45, max_w / widest, max_h / total_h)
        imgs = "".join(f'<img src="{data_uri(p)}" style="width:{w*f:.0f}px;height:{h*f:.0f}px">'
                       for p, (w, h) in zip(cell_imgs, sizes))
        note = f'<span class="notepill">{_md_inline(scene["note"])}</span>' if scene.get("note") else ""
        label = scene.get("label") or f'Cell {scene.get("_codeidx")}'
        if scene.get("_half"):
            label += f' · {scene["_half"]}'
        body = (f'<div class="stage"><div class="codewrap"><div class="codehead"><span class="chip">{html.escape(label)}</span>{note}</div>'
                f'<div class="card">{imgs}</div></div></div>')
        return _page(top + body + cap)
    if t == "end":
        bullets = "".join(f"<div><span>{_md_inline(b)}</span></div>" for b in scene.get("bullets", []))
        nxt = f'<div class="next"><b>Next up</b>{_md_inline(scene["next"])}</div>' if scene.get("next") else ""
        body = (f'<div class="stage"><h1>{_md_inline(scene.get("heading","Recap"))}</h1><div class="endgrid">'
                f'<div class="bul" style="flex:auto">{bullets}</div><div>{nxt}'
                f'<div class="credit">{COURSE} · a course by <b>{AUTHOR}</b></div></div></div></div>')
        return _page(top + body + cap)
    raise ValueError(f"unknown scene type {t}")


def _fit_factor(paths: list[Path]) -> float:
    from PIL import Image
    sizes = [Image.open(p).size for p in paths]
    total_h = sum(h for _, h in sizes) or 1
    widest = max((w for w, _ in sizes), default=1)
    return min(1720 / widest, (600 - 10 * (len(paths) - 1)) / total_h)


def cell_images(scene: dict, shots: dict, chunk_index: int, chunk_count: int) -> tuple[list[Path], dict]:
    """Pick the screenshot(s) for one narration chunk of a scene.

    A single tall cell that would shrink below 85% is split: the first half of the
    narration shows the code, the second half shows the output.
    """
    cells = scene.get("cells", [])
    if not cells:
        return [], scene
    full = [shots[c] for c in cells]
    split = scene.get("split")
    if len(cells) == 1 and split is not False:
        code = full[0].with_name(f"{full[0].stem}__in.png")
        out = full[0].with_name(f"{full[0].stem}__out.png")
        if code.exists() and out.exists() and (split or _fit_factor(full) < 0.85) and chunk_count > 1:
            first_half = chunk_index < (chunk_count + 1) // 2
            return [code if first_half else out], dict(scene, _half="code" if first_half else "output")
    return full, scene


def _page(inner: str) -> str:
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{inner}</body></html>'

# -------------------------------------------------------------------- build

def build_video(script_path: Path, module_dir: Path, build_dir: Path, out_mp4: Path) -> Path:
    meta = yaml.safe_load(script_path.read_text(encoding="utf-8"))
    voice = meta.get("voice", DEFAULT_VOICE)
    scenes = meta["scenes"]
    name = script_path.stem
    work = build_dir / "video_work" / name
    frames_dir, seg_dir, cells_dir = work / "frames", work / "segments", work / "cells"
    for d in (frames_dir, seg_dir, cells_dir):
        d.mkdir(parents=True, exist_ok=True)

    # Annotate scenes with part numbers and code step counters.
    part, code_total = 0, sum(1 for s in scenes if s["type"] == "code")
    code_i = 0
    for s in scenes:
        if s["type"] == "section":
            part = s["part"]
        s["_part"] = part
        if s["type"] == "code":
            code_i += 1
            s["_codeidx"] = code_i
            s["_step"] = f"Step {code_i} of {code_total}"

    # Screenshot the notebook cells used by code scenes.
    cell_tags = sorted({c for s in scenes if s["type"] == "code" for c in s["cells"]})
    shots: dict[str, Path] = {}
    if cell_tags:
        nb_html = to_html(module_dir / meta["notebook"], work / "notebook.html")
        base = module_dir.resolve().as_uri() + "/"
        txt = nb_html.read_text(encoding="utf-8").replace("<head>", f'<head><base href="{base}">', 1)
        nb_html.write_text(txt, encoding="utf-8")
        shots = {t: cells_dir / f"{t}.png" for t in cell_tags}
        with Renderer() as r:
            r.cell_shots(nb_html, {f"v-{t}": p for t, p in shots.items()})

    # Narration first (async), outside the browser's event loop.
    items = []
    for s in scenes:
        chunks = chunk_text(s["say"])
        for i, chunk in enumerate(chunks):
            items.append((s, chunk, i, len(chunks)))
    used_voice, audio = tts_with_fallback([speech_of(c) for _, c, _, _ in items], build_dir / "tts_cache", voice)
    print(f"  narration voice: {used_voice}")

    for old in list(frames_dir.glob("*.png")) + list(seg_dir.glob("*.mp4")):
        old.unlink()

    segments = []
    with Renderer() as r:
        for n, ((s, chunk, i, count), (wav, dur)) in enumerate(zip(items, audio), start=1):
                frame = frames_dir / f"{n:04d}.png"
                imgs, scene = cell_images(s, shots, i, count)
                r.html_to_png(frame_html(scene, caption_of(chunk), meta, module_dir / "images", imgs), frame, W, H)
                seg = seg_dir / f"{n:04d}.mp4"
                subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-loop", "1", "-framerate", "24", "-i", str(frame),
                                "-i", str(wav), "-af", "apad", "-t", f"{dur + PAUSE:.3f}",
                                "-c:v", "libx264", "-tune", "stillimage", "-preset", "veryfast", "-crf", "20",
                                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
                                str(seg)], check=True)
                segments.append(seg)

    listfile = work / "segments.txt"
    listfile.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in segments), encoding="utf-8")
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listfile),
                    "-c", "copy", "-movflags", "+faststart", str(out_mp4)], check=True)
    return out_mp4
