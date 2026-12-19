"""The files the harness writes from the code belong to no ticket: the map of the model importers and the graphs of
the container folders (TKT-16, TKT-29, D576)."""

from __future__ import annotations

# Standard library imports
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.layout.derived_files import DerivedFiles
from bootstrap_harness.layout.python_formatter import PythonFormatter
from tests.harness.tidy_staged.helpers import graph_problems, only_git, with_fake_uvx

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
            ("backend/shared/outbox/.graphify/graph.svg", False),
            ("backend/README.md", False),
            ("backend/shared/outbox/src/erp_outbox/store.py", False),
            ("infra/helm/.graphify/graph.svg", False),
        ],
    )
    def test_the_map_and_the_graphs_of_the_containers_are_derived(
        self, tmp_path: Path, name: str, derived: bool
    ) -> None:
        files = DerivedFiles()
        assert files.is_derived(name, files.container_folders(a_tree(tmp_path))) is derived

    def test_a_ticket_holds_every_name_but_the_derived_ones(self, tmp_path: Path) -> None:
        names = {IMPORTERS, "backend/.graphify/graph.svg", "backend/README.md", "backend/shared/outbox/src/a.py"}
        assert DerivedFiles().owned(names, a_tree(tmp_path)) == {"backend/README.md", "backend/shared/outbox/src/a.py"}

    @pytest.mark.parametrize(
        ("changed", "containers"),
        [
            (["backend/shared/outbox/src/erp_outbox/store.py"], ["backend", "backend/shared"]),
            (["infra/helm/values.yaml"], ["infra"]),
            (["backend/.graphify/graph.svg", "docs/technical/page.md"], []),
        ],
        ids=["code", "chart", "derived-and-docs"],
    )
    def test_the_containers_above_a_changed_file_are_looked_at(
        self, tmp_path: Path, changed: List[str], containers: List[str]
    ) -> None:
        assert DerivedFiles().stale_containers(changed, a_tree(tmp_path)) == containers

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

    def test_a_stale_container_graph_without_graphify_is_a_note_never_a_failure(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        root = a_tree(tmp_path)
        tools = tmp_path / "tools"
        tools.mkdir()
        git_path = shutil.which("git")
        assert git_path
        (tools / "git").symlink_to(git_path)
        monkeypatch.setenv("PATH", str(tools))
        written, notes = DerivedFiles().refresh(root, ["backend/shared/outbox/src/erp_outbox/store.py"])
        assert written == []
        assert notes == [
            "the graph of backend is not redrawn: uvx is not installed.",
            "the graph of backend/shared is not redrawn: uvx is not installed.",
            "the graph of backend/shared/outbox is not redrawn: uvx is not installed.",
        ]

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

    def test_a_missing_ruff_is_a_note_never_a_failure(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        root = a_tree(tmp_path, {"pkg/a.py": "x=1\n"})
        monkeypatch.setenv("PATH", only_git(tmp_path))
        files = DerivedFiles(formatter=PythonFormatter(repository=tmp_path / "no-ruff"))
        written, notes = files.refresh(root, ["pkg/a.py"])
        assert written == []
        assert notes == ["the Python files are not formatted: ruff is not installed."]
        assert (root / "pkg/a.py").read_text(encoding="utf-8") == "x=1\n"

    def test_the_stale_graph_of_a_project_s_readme_is_redrawn_too(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        code = "frontend/app/src/main.ts"
        root = a_tree(tmp_path, {"frontend/app/README.md": "# App\n", code: "export const a = 1;\n"})
        monkeypatch.setenv("PATH", with_fake_uvx(tmp_path))
        written, notes = DerivedFiles().refresh(root, [code])
        assert notes == []
        assert written == ["frontend/app/.graphify/graph.svg"]
        assert graph_problems(root, "frontend/app") == []

    def test_a_refresh_without_graphs_leaves_a_stale_graph_alone(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        code = "frontend/app/src/main.ts"
        root = a_tree(tmp_path, {"frontend/app/README.md": "# App\n", code: "export const a = 1;\n"})
        monkeypatch.setenv("PATH", with_fake_uvx(tmp_path))
        written, notes = DerivedFiles().refresh(root, [code], graphs=False)
        assert (written, notes) == ([], [])
        assert not (root / "frontend/app/.graphify").exists()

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
        assert DerivedFiles().graph_folders(changed, a_tree(tmp_path)) == folders
