"""Execute notebooks in place (so students get notebooks with real outputs)
and export them to HTML for the video screenshots."""
from __future__ import annotations

from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter


def execute(nb_path: Path, timeout: int = 300) -> None:
    nb = nbformat.read(str(nb_path), as_version=4)
    client = NotebookClient(nb, timeout=timeout, kernel_name="python3",
                            resources={"metadata": {"path": str(nb_path.parent)}})
    client.execute()
    nbformat.write(nb, str(nb_path))


def to_html(nb_path: Path, out: Path) -> Path:
    exporter = HTMLExporter(template_name="lab")
    body, _ = exporter.from_filename(str(nb_path))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(body, encoding="utf-8")
    return out
