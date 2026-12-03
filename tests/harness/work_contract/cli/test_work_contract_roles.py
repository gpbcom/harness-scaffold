from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.harness.work_contract.cli.helpers import ROOT, a_task, build_args, read_json, run, write_json


class TestWorkContractRoles:
    @pytest.mark.parametrize(
        ("agent", "role"),
        [
            ("planner", "Architect"),
            ("implementer", "Backend Engineer"),
            ("frontend-implementer", "Frontend Engineer"),
            ("test-writer", "Test Engineer"),
            ("verifier", "Test Engineer"),
            ("reviewer", "Code Reviewer"),
            ("integrator", "Release Engineer"),
        ],
    )
    def test_without_roles_an_agent_takes_the_role_the_roadmap_states(
        self, tmp_path: Path, agent: str, role: str
    ) -> None:
        graph = write_json(tmp_path / "graph.json", [a_task("K01", agent, ["src/report.py"])])
        out = tmp_path / "contract.json"
        result = run(tmp_path, "build", *build_args(tmp_path, graph, out))
        assert result.returncode == 0, result.stderr
        tasks = read_json(out)["tasks"]
        assert isinstance(tasks, list)
        assert tasks[0]["role"] == role

    @pytest.mark.parametrize(
        "agent",
        ["planner", "implementer", "frontend-implementer", "test-writer", "verifier", "reviewer", "integrator"],
    )
    def test_every_mapped_agent_has_a_file_in_the_agents_folder(self, agent: str) -> None:
        assert (ROOT / ".claude" / "agents" / f"{agent}.md").is_file()

    def test_a_graph_with_a_doc_writer_task_is_refused_and_the_agent_is_named(self, tmp_path: Path) -> None:
        graph = write_json(tmp_path / "graph.json", [a_task("K01", "doc-writer", ["docs/readme.md"])])
        out = tmp_path / "contract.json"
        result = run(tmp_path, "build", *build_args(tmp_path, graph, out))
        assert result.returncode == 1
        assert "doc-writer" in result.stderr
        assert not out.exists()

    def test_a_roles_file_replaces_the_default_mapping(self, tmp_path: Path) -> None:
        graph = write_json(tmp_path / "graph.json", [a_task("K01", "doc-writer", ["docs/readme.md"])])
        roles = write_json(tmp_path / "roles.json", {"doc-writer": "Release Engineer"})
        out = tmp_path / "contract.json"
        result = run(tmp_path, "build", *build_args(tmp_path, graph, out, roles))
        assert result.returncode == 0, result.stderr
        tasks = read_json(out)["tasks"]
        assert isinstance(tasks, list)
        assert tasks[0]["role"] == "Release Engineer"
