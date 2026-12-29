"""The files the harness writes from the code belong to no ticket: the map of the model importers and every README
graph, which no ticket draws, since the graphs are drawn when the phase ends (TKT-16, TKT-29, D576, L-144)."""

from __future__ import annotations

# Standard library imports
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.layout.derived_files import DerivedFiles
from bootstrap_harness.layout.python_formatter import PythonFormatter
from tests.harness.tidy_staged.helpers import UVX_LOG, only_git, uvx_runs, with_fake_uvx

IMPORTERS = "backend/models/importers.yaml"
WRITER = f"""#!{sys.executable}
import pathlib, sys
root = pathlib.Path(sys.argv[sys.argv.index("--root") + 1])
(root / "{IMPORTERS}").write_text("modules:\\n  written: [x]\\n", encoding="utf-8")
"""
TREE: Dict[str, str] = {
    "backend/README.md": "# Back end\n",
    "backend/shared/README.md": "# Shared\n",
    "backend/shared/outbox/README.md": "# Outbox\n",
    "backend/shared/outbox/pyproject.toml": "[project]\nname = 'erp-outbox'\n",
    "backend/shared/outbox/src/erp_outbox/store.py": "STORE = 1\n",
    "infra/README.md": "# Infra\n",
    "infra/helm/README.md": "# Helm\n",
    "infra/helm/Chart.yaml": "name: simpleerp\n",
    "infra/helm/runners/README.md": "# Runners\n",
    "infra/terraform/README.md": "# Terraform\n",
    "infra/terraform/main.tf": "# root\n",
    "infra/terraform/modules/README.md": "# Modules\n",
    "plugins/README.md": "# Plugins\n",
    "docs/README.md": "# Docs\n",
    "docs/technical/README.md": "# Technical\n",
}


def a_tree(root: Path, files: Dict[str, str] = TREE) -> Path:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")
    subprocess.run(["git", "init", "-q", "-b", "develop"], cwd=root, check=True)
    return root


class TestDerivedFiles:
    def test_a_container_holds_other_readmes_and_no_project_of_its_own(self, tmp_path: Path) -> None:
        assert DerivedFiles().container_folders(a_tree(tmp_path)) == ["backend", "backend/shared", "infra"]

    @pytest.mark.parametrize(
        ("name", "derived"),
        [
            (IMPORTERS, True),
            (f"./{IMPORTERS}", True),
            ("backend/.graphify/graph.svg", True),
            ("backend/shared/.graphify/graph.svg", True),
            ("backend/shared/.graphify/", True),
            ("backend/shared/outbox/.graphify/graph.svg", True),
            ("infra/helm/.graphify/graph.svg", True),
            ("backend/README.md", False),
            ("backend/shared/outbox/src/erp_outbox/store.py", False),
        ],
    )
    def test_the_map_and_every_graph_are_derived(self, name: str, derived: bool) -> None:
        assert DerivedFiles().is_derived(name) is derived

    def test_a_ticket_holds_every_name_but_the_derived_ones(self) -> None:
        names = {
            IMPORTERS,
            "backend/.graphify/graph.svg",
            "backend/shared/outbox/.graphify/graph.svg",
            "backend/README.md",
            "backend/shared/outbox/src/a.py",
        }
        assert DerivedFiles().owned(names) == {"backend/README.md", "backend/shared/outbox/src/a.py"}

    def test_a_changed_python_file_writes_the_map_again_with_the_tree_s_own_writer(self, tmp_path: Path) -> None:
        root = a_tree(tmp_path, {**TREE, ".github/scripts/models/importers.py": WRITER, IMPORTERS: "stale\n"})
        (root / "backend/models/src").mkdir(parents=True)
        written, notes = DerivedFiles().refresh(root, ["plugins/x/src/x.py"])
        assert IMPORTERS in written
        assert notes == []
        assert (root / IMPORTERS).read_text(encoding="utf-8") == "modules:\n  written: [x]\n"

    @pytest.mark.parametrize(
        ("changed", "with_writer"),
        [(["docs/notes.md"], True), (["backend/shared/outbox/src/erp_outbox/store.py"], False)],
        ids=["no-python", "no-writer"],
    )
    def test_the_map_is_left_alone_without_a_python_change_or_a_writer(
        self, tmp_path: Path, changed: List[str], with_writer: bool
    ) -> None:
        files = {**TREE, IMPORTERS: "stale\n"}
        if with_writer:
            files[".github/scripts/models/importers.py"] = WRITER
        root = a_tree(tmp_path, files)
        (root / "backend/models/src").mkdir(parents=True)
        written, _ = DerivedFiles().refresh(root, changed)
        assert IMPORTERS not in written
        assert (root / IMPORTERS).read_text(encoding="utf-8") == "stale\n"

    def test_the_changed_python_files_are_formatted_and_only_those_that_changed_are_returned(
        self, tmp_path: Path
    ) -> None:
        root = a_tree(tmp_path, {"pkg/a.py": "x=1\n", "pkg/b.py": "y = 2\n", "pkg/c.py": "z=3\n"})
        written, notes = DerivedFiles().refresh(root, ["pkg/a.py", "pkg/b.py", "pkg/gone.py", "pkg/notes.md"])
        assert written == ["pkg/a.py"]
        assert notes == []
        assert (root / "pkg/a.py").read_text(encoding="utf-8") == "x = 1\n"
        assert (root / "pkg/c.py").read_text(encoding="utf-8") == "z=3\n"
        assert not (root / ".ruff_cache").exists()

    def test_a_markdown_page_s_python_blocks_are_formatted_as_ci_formats_them(self, tmp_path: Path) -> None:
        page = "docs/page.md"
        root = a_tree(tmp_path, {page: "# Page\n\n```python\nx=1\n```\n", "docs/other.md": "# Other\n"})
        written, notes = DerivedFiles().refresh(root, [page, "docs/other.md"])
        assert written == [page]
        assert notes == []
        assert (root / page).read_text(encoding="utf-8") == "# Page\n\n```python\nx = 1\n```\n"

    def test_a_missing_ruff_is_a_note_never_a_failure(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = a_tree(tmp_path, {"pkg/a.py": "x=1\n"})
        monkeypatch.setenv("PATH", only_git(tmp_path))
        files = DerivedFiles(formatter=PythonFormatter(repository=tmp_path / "no-ruff"))
        written, notes = files.refresh(root, ["pkg/a.py"])
        assert written == []
        assert notes == ["the Python files are not formatted: ruff is not installed."]
        assert (root / "pkg/a.py").read_text(encoding="utf-8") == "x=1\n"

    @pytest.mark.parametrize(
        "code",
        ["frontend/app/src/main.ts", "backend/shared/outbox/src/erp_outbox/store.py"],
        ids=["project", "container"],
    )
    def test_a_refresh_draws_no_graph_even_a_stale_one(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, code: str
    ) -> None:
        root = a_tree(tmp_path / "repo", {**TREE, "frontend/app/README.md": "# App\n", code: "A = 1\n"})
        log = tmp_path / "uvx.log"
        monkeypatch.setenv("PATH", with_fake_uvx(tmp_path))
        monkeypatch.setenv(UVX_LOG, str(log))
        written, notes = DerivedFiles().refresh(root, [code])
        assert (written, notes) == ([], [])
        assert uvx_runs(log) == []
        assert list(root.rglob(".graphify")) == []

    @pytest.mark.parametrize(
        ("changed", "folders"),
        [
            (["backend/shared/outbox/src/erp_outbox/store.py"], ["backend", "backend/shared", "backend/shared/outbox"]),
            (["infra/helm/runners/values.yaml"], ["infra", "infra/helm", "infra/helm/runners"]),
            (["backend/shared/outbox/.graphify/graph.svg", IMPORTERS, "docs/technical/page.md"], []),
        ],
        ids=["code", "chart", "graphs-map-and-docs"],
    )
    def test_every_readme_folder_above_a_changed_file_is_looked_at(
        self, tmp_path: Path, changed: List[str], folders: List[str]
    ) -> None:
        assert DerivedFiles().readme_folders_above(changed, a_tree(tmp_path)) == folders
