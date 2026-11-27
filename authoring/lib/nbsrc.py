"""Build .ipynb notebooks from a readable source format (*.nb.md).

Source format
-------------
* Optional front matter between `---` lines (YAML): title, module, lesson,
  minutes, objectives (list), prerequisites (list).  Rendered as a header banner.
* ```python {v=name}  ... ```  -> code cell, tagged "v-name" for the video script.
  ```python ... ```            -> untagged code cell.
* Any other fence (```text, ```bash, ```python-show) stays inside markdown.
  ```python-show is displayed as Python code but not executed.
* `<!-- cell -->` on its own line starts a new markdown cell.
* Callout boxes:
      ::: concept Optional title
      Markdown content...
      :::
  kinds: concept, tip, watch, turn, check, analogy, see, project
* Collapsible solution:
      ::: solution Show the solution
      Markdown (code fences allowed)
      :::
"""
from __future__ import annotations

import re
from pathlib import Path

import mistune
import nbformat
import yaml

from .theme import CALLOUTS, ACCENT, COURSE, AUTHOR

_md = mistune.create_markdown(escape=False, plugins=["table", "strikethrough"])

CODE_OPEN = re.compile(r"^```python(?:\s*\{v=([\w-]+)\})?\s*$")
FENCE = re.compile(r"^```")
CALLOUT_OPEN = re.compile(r"^:::\s*(\w+)\s*(.*)$")


def _callout_html(kind: str, title: str, body_md: str) -> str:
    if kind == "solution":
        inner = _md(body_md)
        return (f'<details style="border:2px dashed #6b3fa0;border-radius:8px;padding:10px 16px;margin:6px 0;'
                f'background:#faf7fd;color:#142023">'
                f'<summary style="cursor:pointer;font-weight:700;color:#6b3fa0">🔑 {title or "Show the solution"}</summary>'
                f'<div style="margin-top:10px">{inner}</div></details>')
    icon, label, bg, border = CALLOUTS[kind]
    head = f"{icon} {label}" + (f" · {_inline(title)}" if title else "")
    inner = _md(body_md).strip()
    return (f'<div style="background:{bg};border-left:6px solid {border};border-radius:8px;'
            f'padding:12px 18px;margin:8px 0;color:#142023;line-height:1.55">'
            f'<div style="font-weight:700;color:{border};margin-bottom:6px;font-size:1.05em">{head}</div>'
            f'{inner}</div>')


def _inline(s: str) -> str:
    return re.sub(r"^<p>|</p>$", "", _md(s).strip())


def _banner(fm: dict) -> str:
    objectives = "".join(f"<li>{_inline(o)}</li>" for o in fm.get("objectives", []))
    pre = fm.get("prerequisites")
    pre_html = ("<div style='margin-top:10px;font-size:0.95em;opacity:0.9'><b>Before this:</b> "
                + ", ".join(pre) + "</div>") if pre else ""
    return (
        f'<div style="background:{ACCENT};color:#ffffff;border-radius:12px;padding:22px 26px;line-height:1.5">'
        f'<div style="font-size:0.85em;letter-spacing:0.08em;text-transform:uppercase;opacity:0.85">'
        f'{COURSE} · {fm.get("module","")} · {fm.get("lesson","")}</div>'
        f'<div style="font-size:2em;font-weight:700;margin:6px 0 4px">{fm["title"]}</div>'
        f'<div style="opacity:0.9">⏱️ About {fm.get("minutes", 30)} minutes · '
        f'Run each cell in order with <b>Shift + Enter</b></div>'
        f'<div style="margin-top:14px;font-weight:700">🎯 By the end of this notebook you will:</div>'
        f'<ul style="margin:6px 0 0 0">{objectives}</ul>{pre_html}'
        f'<div style="margin-top:14px;font-size:0.9em;opacity:0.85">A course by <b>{AUTHOR}</b></div></div>'
    )


def _render_markdown(text: str) -> str:
    """Replace ::: callouts with HTML; leave the rest as Markdown."""
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        m = CALLOUT_OPEN.match(lines[i])
        if m and m.group(1) != "" and lines[i].strip() != ":::":
            kind, title = m.group(1), m.group(2).strip()
            body, i = [], i + 1
            while i < len(lines) and lines[i].strip() != ":::":
                body.append(lines[i])
                i += 1
            out.extend(["", _callout_html(kind, title, "\n".join(body).replace("```python-show", "```python")), ""])
            i += 1
            continue
        out.append(lines[i].replace("```python-show", "```python"))
        i += 1
    return "\n".join(out).strip("\n")


def build_notebook(src: Path, dest: Path, keep_outputs_from: Path | None = None) -> nbformat.NotebookNode:
    text = src.read_text(encoding="utf-8")
    fm = {}
    if text.startswith("---\n"):
        end = text.index("\n---\n", 4)
        fm = yaml.safe_load(text[4:end])
        text = text[end + 5:]

    cells = []
    if fm.get("title"):
        cells.append(nbformat.v4.new_markdown_cell(_banner(fm)))

    md_buf: list[str] = []

    def flush_md():
        chunk = "\n".join(md_buf).strip()
        md_buf.clear()
        if not chunk:
            return
        for part in re.split(r"^<!-- cell -->\s*$", chunk, flags=re.M):
            part = part.strip()
            if part:
                cells.append(nbformat.v4.new_markdown_cell(_render_markdown(part)))

    lines = text.split("\n")
    i = 0
    in_other_fence = False
    while i < len(lines):
        line = lines[i]
        m = CODE_OPEN.match(line) if not in_other_fence else None
        if m:
            flush_md()
            tag = m.group(1)
            code, i = [], i + 1
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            cell = nbformat.v4.new_code_cell("\n".join(code).strip("\n"))
            if tag:
                cell.metadata["tags"] = [f"v-{tag}"]
            cells.append(cell)
            i += 1
            continue
        if FENCE.match(line):
            in_other_fence = not in_other_fence
        md_buf.append(line)
        i += 1
    flush_md()

    nb = nbformat.v4.new_notebook()
    nb.cells = cells
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3 (.venv)", "language": "python"}
    nb.metadata["language_info"] = {"name": "python"}
    dest.parent.mkdir(parents=True, exist_ok=True)
    nbformat.write(nb, str(dest))
    return nb
