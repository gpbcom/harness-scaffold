from __future__ import annotations

# Standard library imports
import os
import shutil
import sys
from pathlib import Path
from typing import Dict, List

# First-party imports
from bootstrap_harness.docs.readme_checker import ReadmeChecker
from bootstrap_harness.docs.readme_sources import ReadmeSources
from tests.harness.gitflow.helpers import git, make_repo

BRANCH = "feature/tidy"
FOLDER = "pkg"
CODE = f"{FOLDER}/src/main.ts"
README = f"{FOLDER}/README.md"
GRAPH = f"{FOLDER}/.graphify/graph.svg"
OTHER_GRAPH = "other/.graphify/graph.svg"
UVX_LOG = "FAKE_UVX_LOG"
# A stand-in for ``uvx ... graphify``: ``update`` writes the graph and its report, ``export svg`` the picture. Each run
# is written, one line, to the file ``FAKE_UVX_LOG`` names, when it is set.
FAKE_UVX = f"""#!{sys.executable}
import json, os, pathlib, sys
if os.environ.get("{UVX_LOG}"):
    with open(os.environ["{UVX_LOG}"], "a", encoding="utf-8") as log:
        log.write(" ".join(sys.argv[1:]) + "\\n")
args = sys.argv[sys.argv.index("graphify") + 1 :]
if args[0] == "update":
    out = pathlib.Path(args[1]) / "graphify-out"
    out.mkdir(parents=True, exist_ok=True)
    (out / "graph.json").write_text(json.dumps({{"nodes": [{{"id": "a"}}]}}), encoding="utf-8")
    nodes = "1. `Store` - 12 edges\\n2. `Outbox` - 1 edges\\n"
    (out / "GRAPH_REPORT.md").write_text("# Graph Report - corpus\\n\\n" + nodes, encoding="utf-8")
elif args[0] == "export":
    graph = pathlib.Path(args[args.index("--graph") + 1])
    (graph.parent / "graph.svg").write_text('<?xml version="1.0"?>\\n<svg></svg>\\n', encoding="utf-8")
else:
    sys.exit(2)
"""


def write(root: Path, files: Dict[str, str]) -> None:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")


def fake_uvx(base: Path) -> Path:
    """Write the stand-in ``uvx`` in a folder of its own and return the folder."""
    tools = base / "fake-tools"
    tools.mkdir(exist_ok=True)
    (tools / "uvx").write_text(FAKE_UVX, encoding="utf-8")
    (tools / "uvx").chmod(0o755)
    return tools


def with_fake_uvx(base: Path) -> str:
    """Return a ``PATH`` that finds the stand-in ``uvx`` first."""
    return f"{fake_uvx(base)}{os.pathsep}{os.environ['PATH']}"


def only_git(base: Path) -> str:
    """Return a ``PATH`` that finds git and nothing else: no ruff, no uvx."""
    tools = base / "only-git"
    tools.mkdir(exist_ok=True)
    found = shutil.which("git")
    assert found
    (tools / "git").symlink_to(found)
    return str(tools)


def tidy_repo(base: Path) -> Path:
    """Create a repository with this repository's hooks turned on, on a feature branch GitFlow lets commit."""
    main = make_repo(base)
    git(main, "checkout", "-q", "-b", BRANCH)
    return main


def uvx_runs(log: Path) -> List[str]:
    """Return the runs of the stand-in ``uvx`` written to ``log``, one per line."""
    return log.read_text(encoding="utf-8").splitlines() if log.is_file() else []


def graph_problems(root: Path, folder: str) -> List[str]:
    sources = ReadmeSources(root)
    return ReadmeChecker(sources).graph_problems(folder, sources.sources(folder))
