"""The README check of TKT-29 on sample trees: the shape only, never a fresh graph, drawn when the phase ends."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from tests.harness.docs.helpers import (
    CODE,
    FOLDER,
    GOOD_README,
    ROOT,
    SCRIPT,
    checker,
    repository,
    sources,
    stamp_graph,
    write,
)


class TestReadmes:
    def test_a_readme_in_shape_with_a_fresh_graph_passes(self, tmp_path: Path) -> None:
        root = repository(tmp_path, {**CODE, f"{FOLDER}/README.md": GOOD_README})
        stamp_graph(root, FOLDER, nodes=3)
        assert checker(root).check([FOLDER]) == []

    @pytest.mark.parametrize(
        ("removed", "problem"),
        [
            ("## 💼 Business logic\n\nNo event is lost.\n\n", "no section 'Business logic'"),
            ("```mermaid\nflowchart LR\n    a --> b\n```\n", "no Mermaid diagram in 'How it works'"),
            ("![graphify graph of backend/shared/outbox](.graphify/graph.svg)\n", "does not show .graphify/graph.svg"),
            ("```text\noutbox/\n└── src/\n```\n", "'Structure' has no fenced tree"),
        ],
        ids=["section", "mermaid", "graph-image", "tree"],
    )
    def test_a_readme_missing_a_part_is_refused(self, tmp_path: Path, removed: str, problem: str) -> None:
        assert removed in GOOD_README
        root = repository(tmp_path, {**CODE, f"{FOLDER}/README.md": GOOD_README.replace(removed, "")})
        stamp_graph(root, FOLDER, nodes=3)
        assert any(problem in line for line in checker(root).check([FOLDER]))

    def test_sections_out_of_order_are_refused(self, tmp_path: Path) -> None:
        overview = "## 🔭 Overview\n\nThe outbox.\n\n"
        logic = "## 💼 Business logic\n\nNo event is lost.\n\n"
        swapped = GOOD_README.replace(overview, "@@").replace(logic, overview).replace("@@", logic)
        root = repository(tmp_path, {**CODE, f"{FOLDER}/README.md": swapped})
        stamp_graph(root, FOLDER, nodes=3)
        assert any("not in the order" in line for line in checker(root).check([FOLDER]))

    def test_a_graph_not_drawn_yet_is_no_problem_when_the_readme_says_why(self, tmp_path: Path) -> None:
        image = "![graphify graph of backend/shared/outbox](.graphify/graph.svg)\n"
        reason = "> No code graph: drawn when the phase ends (TKT-29).\n"
        root = repository(tmp_path, {**CODE, f"{FOLDER}/README.md": GOOD_README.replace(image, reason)})
        assert checker(root).check([FOLDER]) == []

    def test_a_drawn_graph_a_readme_still_says_is_not_drawn_is_no_problem_during_a_phase(self, tmp_path: Path) -> None:
        image = "![graphify graph of backend/shared/outbox](.graphify/graph.svg)\n"
        reason = "> No code graph: drawn when its phase ends (TKT-29).\n"
        root = repository(tmp_path, {**CODE, f"{FOLDER}/README.md": GOOD_README.replace(image, reason)})
        stamp_graph(root, FOLDER, nodes=3)
        assert checker(root).check([FOLDER]) == []

    def test_a_readme_showing_a_graph_not_drawn_yet_is_refused(self, tmp_path: Path) -> None:
        root = repository(tmp_path, {**CODE, f"{FOLDER}/README.md": GOOD_README})
        assert any("not drawn yet" in line and "does not say why" in line for line in checker(root).check([FOLDER]))

    def test_a_graph_a_ticket_made_stale_is_no_problem_of_the_check(self, tmp_path: Path) -> None:
        root = repository(tmp_path, {**CODE, f"{FOLDER}/README.md": GOOD_README})
        stamp_graph(root, FOLDER, nodes=3)
        write(root, {f"{FOLDER}/src/erp_outbox/outbox_relay.py": "class OutboxRelay:\n    pass\n"})
        assert checker(root).check([FOLDER]) == []
        assert any(
            ".graphify/graph.svg: stale" in line
            for line in checker(root).graph_problems(FOLDER, sources(root).sources(FOLDER))
        )

    def test_tests_and_documents_do_not_make_a_graph_stale(self, tmp_path: Path) -> None:
        root = repository(tmp_path, {**CODE, f"{FOLDER}/README.md": GOOD_README})
        stamp_graph(root, FOLDER, nodes=3)
        write(
            root, {f"{FOLDER}/tests/test_outbox_store.py": "def test_x() -> None: ...\n", f"{FOLDER}/NOTES.md": "x\n"}
        )
        assert checker(root).check([FOLDER]) == []

    def test_an_empty_graph_needs_the_reason_instead_of_the_image(self, tmp_path: Path) -> None:
        image = "![graphify graph of backend/shared/outbox](.graphify/graph.svg)\n"
        root = repository(tmp_path, {**CODE, f"{FOLDER}/README.md": GOOD_README.replace(image, "")})
        stamp_graph(root, FOLDER, nodes=0)
        assert any("does not say why" in line for line in checker(root).check([FOLDER]))
        reason = "> No code graph: graphify extracts no symbol from these files.\n"
        write(root, {f"{FOLDER}/README.md": GOOD_README.replace(image, reason)})
        assert checker(root).check([FOLDER]) == []

    def test_a_folder_without_code_needs_no_graph_but_says_why(self, tmp_path: Path) -> None:
        image = "![graphify graph of backend/shared/outbox](.graphify/graph.svg)\n"
        reason = "> No code graph: this folder holds no code yet.\n"
        root = repository(tmp_path, {"plugins/README.md": GOOD_README.replace(image, reason)})
        assert checker(root).check(["plugins"]) == []

    def test_the_root_readme_and_the_documentation_folders_are_left_out(self, tmp_path: Path) -> None:
        files = {name: "# x\n" for name in ("README.md", "docs/README.md", ".claude/x/README.md", ".github/README.md")}
        root = repository(tmp_path, {**files, "sdk/README.md": "# x\n", "sdk/tests/README.md": "# x\n"})
        assert sources(root).readme_folders() == ["sdk"]

    @pytest.mark.parametrize("folder", [".", ""])
    def test_the_root_readme_is_never_judged_by_the_folder_shape(self, tmp_path: Path, folder: str) -> None:
        root_readme = "# Root\n\n## 🏗️ Architecture\n\nx\n\n## 📁 Project structure\n\nx\n"
        root = repository(tmp_path, {"README.md": root_readme, **CODE, f"{FOLDER}/README.md": GOOD_README})
        stamp_graph(root, FOLDER, nodes=3)
        assert checker(root).check([folder, FOLDER]) == []

    def test_the_command_checks_nothing_of_the_root_readme(self) -> None:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "check", "--folder", "."], capture_output=True, text=True, check=False
        )
        assert result.returncode == 0
        assert result.stdout == ""

    def test_the_command_lists_the_folders_of_the_repository(self) -> None:
        result = subprocess.run([sys.executable, str(SCRIPT), "folders"], capture_output=True, text=True, check=False)
        assert result.returncode == 0
        assert result.stdout.splitlines() == sources(ROOT).readme_folders()

    def test_the_command_refuses_an_unknown_action(self) -> None:
        result = subprocess.run([sys.executable, str(SCRIPT), "draw"], capture_output=True, text=True, check=False)
        assert result.returncode == 2
        assert result.stderr.startswith("usage: readmes.py folders | graph")
