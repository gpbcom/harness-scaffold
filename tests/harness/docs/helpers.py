from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Dict

from bootstrap_harness.docs.readme_checker import ReadmeChecker
from bootstrap_harness.docs.readme_sources import ReadmeSources

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / ".claude" / "scripts" / "docs" / "readmes.py"
FOLDER = "backend/shared/outbox"
CODE = {f"{FOLDER}/src/erp_outbox/outbox_store.py": "class OutboxStore:\n    pass\n"}
GOOD_README = """<p align="center"><h1 align="center">📦 Outbox</h1></p>

## 📑 Table of contents

- [Overview](#-overview)

## 🔭 Overview

The outbox.

## 💼 Business logic

No event is lost.

## ⚙️ How it works

```mermaid
flowchart LR
    a --> b
```

## 🕸️ Code graph

![graphify graph of backend/shared/outbox](.graphify/graph.svg)

## 📁 Structure

```text
outbox/
└── src/
```
"""


def write(root: Path, files: Dict[str, str]) -> None:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")


def repository(root: Path, files: Dict[str, str]) -> Path:
    """Write ``files`` in a new git repository at ``root``; the check reads tracked and untracked files alike."""
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    write(root, files)
    return root


def sources(root: Path) -> ReadmeSources:
    """Return the READMEs' sources of the tree at ``root``."""
    return ReadmeSources(root)


def checker(root: Path) -> ReadmeChecker:
    """Return the README checker of the tree at ``root``."""
    return ReadmeChecker(ReadmeSources(root))


def stamp_graph(root: Path, folder: str, nodes: int) -> None:
    """Write the graph graphify would draw, stamped with the digest of the folder's current sources."""
    tree = sources(root)
    files = tree.sources(folder)
    stamp = f"<!-- graphify sources sha256:{tree.digest(folder, files)} nodes:{nodes} -->"
    write(root, {f"{folder}/.graphify/graph.svg": f'<?xml version="1.0"?>\n{stamp}\n<svg></svg>\n'})
