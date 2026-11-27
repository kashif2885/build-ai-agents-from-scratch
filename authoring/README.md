# Authoring toolkit

Course authors only; students don't need this folder. It builds the course materials from sources:

| Output | Source | Command |
|---|---|---|
| Diagrams (`<module>/images/*.png`) | `modules/<id>/diagrams.py` | `python authoring/build.py diagrams m01` |
| Notebooks (`<module>/*.ipynb`) | `modules/<id>/*.nb.md` | `python authoring/build.py notebooks m01` |
| Notebook outputs | the built notebooks + your `.env` | `python authoring/build.py run m01` |
| Videos (`build/videos/<module>/*.mp4`) | `modules/<id>/video/*.yaml` | `python authoring/build.py videos m01` |

`python authoring/build.py all m01` runs all four steps in order. Use `all-modules` instead of a module id to build everything.

## Setup

```bash
py -3.12 -m venv .venv            # Windows; use python3.12 on macOS/Linux
.venv\Scripts\activate
pip install -r requirements.txt -r authoring/requirements-build.txt
```

Videos use the installed Google Chrome (or Microsoft Edge) for rendering, ffmpeg from `imageio-ffmpeg`, and Microsoft Edge neural voices through `edge-tts`. **The narration text is sent to Microsoft's speech service.** Audio is cached in `build/tts_cache/`, so a rebuild only generates speech for lines that changed.

## Notebook source format (`*.nb.md`)

- YAML front matter (`title`, `module`, `lesson`, `minutes`, `objectives`, `prerequisites`) becomes the header banner.
- ```` ```python {v=name} ```` blocks become code cells, tagged `v-name` so a video script can screenshot them.
- `<!-- cell -->` starts a new markdown cell.
- `::: kind Title` … `:::` makes a colored box. Kinds: `concept`, `analogy`, `tip`, `watch`, `see`, `turn`, `project`, `check`, and `solution` (collapsible).
- ```` ```python-show ```` shows Python code inside a text cell without running it.

**The `.nb.md` file is the source of truth.** Edit it and rebuild; don't edit the `.ipynb` by hand.

## Video script format (`video/*.yaml`)

```yaml
lesson: Module 1 · Lesson 1a
title: What Is an AI Agent?
subtitle: One sentence shown on the title card
notebook: 01a_what_is_an_agent.ipynb
scenes:
  - {type: title,   say: "..."}
  - {type: section, part: 1, heading: The ideas, text: "...", say: "..."}
  - {type: slide,   heading: "...", bullets: [...], image: agent-loop.png, say: "..."}
  - {type: big,     text: "...", note: "...", say: "..."}
  - {type: section, part: 2, heading: The code, text: "...", say: "..."}
  - {type: code,    cells: [setup], note: "...", say: "..."}   # screenshot of the tagged cell(s)
  - {type: end,     heading: Recap, bullets: [...], next: "...", say: "..."}
```

Each `say` is split into sentences. Each sentence becomes one clip: a frame with that sentence as a caption, plus its narration. Write `say` text the way it should be spoken. To show one thing and say another, use `{shown|spoken}`, for example `{.env|dot env}`.

**Tall cells.** If a single cell would shrink below 85% to fit the frame, the video shows its **code** during the first half of the narration and its **output** during the second half. Force this with `split: true` on a code scene, or turn it off with `split: false`.
