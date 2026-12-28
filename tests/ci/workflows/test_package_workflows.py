from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple, cast

# Third-party imports
import pytest

# First-party imports
from tests.ci.workflows.helpers import jobs, runs, steps, triggers


class TestPackageWorkflows:
    """The macOS leg of the packaging workflows runs on a pull request only when it changes the packaging.

    Notes:
        - GitHub's hosted macOS runners are scarce: a job waiting for one is often cancelled before it starts, and a
          pull request that changes no packaging waited on it for nothing.
    """

    WORKFLOWS: ClassVar[List[Tuple[str, str, str, List[str]]]] = [
        ("package-binaries.yml", "binary", "Binary", ["ubuntu-latest", "windows-latest", "macos-latest"]),
        ("package-homebrew.yml", "formula", "Homebrew", ["ubuntu-latest", "macos-latest"]),
    ]
    NAMES: ClassVar[List[str]] = [name for name, _, _, _ in WORKFLOWS]
    INTEL: ClassVar[str] = "macos-15-intel"

    def git(self, repo: Path, *argv: str) -> None:
        subprocess.run(["git", "-C", str(repo), *argv], check=True, capture_output=True, text=True)

    def repository(self, tmp_path: Path, changed: List[str]) -> Path:
        """Make a repository whose last commit changes ``changed`` on top of a base commit."""
        repo = tmp_path / "repo"
        repo.mkdir()
        self.git(repo, "init", "-q", "-b", "develop")
        self.git(repo, "config", "user.name", "CI")
        self.git(repo, "config", "user.email", "ci@example.com")
        (repo / "README.md").write_text("base\n", encoding="utf-8")
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-q", "-m", "Base")
        for name in changed:
            path = repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("changed\n", encoding="utf-8")
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-q", "--allow-empty", "-m", "Change")
        return repo

    def scope(
        self,
        name: str,
        repo: Path,
        event: str = "pull_request",
        head: str = "feature/x",
        base: str = "develop",
        labels: str = "automerge",
    ) -> Dict[str, str]:
        """Run the job ``scope`` of a packaging workflow under bash, as GitHub runs it, and return its outputs."""
        output = repo.parent / "output"
        output.write_text("", encoding="utf-8")
        [step] = [step for step in steps(name, "scope") if step.get("id") == "scope"]
        env = {
            **os.environ,
            "SYSTEMS": str(cast(Dict[str, str], step["env"])["SYSTEMS"]),
            "INTEL": str(cast(Dict[str, str], step["env"])["INTEL"]),
            "EVENT": event,
            "HEAD_REF": head,
            "BASE_REF": base,
            "LABELS": labels,
            "GITHUB_OUTPUT": str(output),
        }
        result = subprocess.run(
            ["bash", "-e", "-o", "pipefail", "-c", runs(name, "scope")],
            cwd=repo,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        lines = output.read_text(encoding="utf-8").splitlines()
        return dict(cast(Tuple[str, str], tuple(line.split("=", 1))) for line in lines)

    def systems(self, name: str) -> List[str]:
        [systems] = [every for workflow, _, _, every in self.WORKFLOWS if workflow == name]
        return systems

    def intel(self, name: str) -> List[str]:
        return [self.INTEL if system == "macos-latest" else system for system in self.systems(name)]

    @pytest.mark.parametrize("name", NAMES)
    @pytest.mark.parametrize(
        "changed",
        [
            ["src/hscaffold/core/terminal/theme.py"],
            ["tests/packaging/freeze/test_group.py"],
            ["pyproject.toml", "uv.lock"],
            [".github/workflows/ci.yml", "docs/specs/x.md"],
        ],
    )
    def test_a_pull_request_that_changes_no_packaging_leaves_macos_out(
        self, tmp_path: Path, name: str, changed: List[str]
    ) -> None:
        outputs = self.scope(name, self.repository(tmp_path, changed))
        assert outputs["macos"] == "false"
        assert json.loads(outputs["systems"]) == [system for system in self.systems(name) if system != "macos-latest"]

    @pytest.mark.parametrize("name", NAMES)
    @pytest.mark.parametrize(
        "changed",
        [
            ["packaging/freeze/freeze_setup.py"],
            ["packaging/homebrew/formula.rb.j2", "src/hscaffold/a.py"],
            [".github/workflows/package-binaries.yml"],
            [".github/workflows/package-homebrew.yml"],
        ],
    )
    def test_a_pull_request_that_changes_the_packaging_builds_on_the_intel_macos_runner(
        self, tmp_path: Path, name: str, changed: List[str]
    ) -> None:
        outputs = self.scope(name, self.repository(tmp_path, changed))
        assert outputs["macos"] == "true"
        assert json.loads(outputs["systems"]) == self.intel(name)

    @pytest.mark.parametrize("name", NAMES)
    @pytest.mark.parametrize(
        ("head", "base", "labels"),
        [
            ("release/0.2.0", "master", "automerge"),
            ("hotfix/0.2.1-GH-14-rounding", "master", "automerge"),
            ("release/0.2.0", "develop", "automerge"),
            ("feature/x", "master", "automerge"),
        ],
    )
    @pytest.mark.parametrize("changed", [["src/hscaffold/a.py"], ["packaging/freeze/freeze_setup.py"]])
    def test_a_release_a_hotfix_or_a_pull_request_to_master_builds_on_macos_latest(
        self, tmp_path: Path, name: str, head: str, base: str, labels: str, changed: List[str]
    ) -> None:
        repo = self.repository(tmp_path, changed)
        outputs = self.scope(name, repo, head=head, base=base, labels=labels)
        assert outputs["macos"] == "true"
        assert json.loads(outputs["systems"]) == self.systems(name)

    @pytest.mark.parametrize("name", NAMES)
    def test_the_full_matrix_label_builds_on_the_intel_macos_runner(self, tmp_path: Path, name: str) -> None:
        repo = self.repository(tmp_path, ["src/hscaffold/a.py"])
        outputs = self.scope(name, repo, labels="automerge full-matrix")
        assert outputs["macos"] == "true"
        assert json.loads(outputs["systems"]) == self.intel(name)

    @pytest.mark.parametrize("name", NAMES)
    def test_the_intel_runner_is_named_in_the_scope(self, name: str) -> None:
        [step] = [step for step in steps(name, "scope") if step.get("id") == "scope"]
        assert cast(Dict[str, str], step["env"])["INTEL"] == self.INTEL

    @pytest.mark.parametrize("name", NAMES)
    @pytest.mark.parametrize(("event", "head"), [("push", "develop"), ("push", "master"), ("workflow_dispatch", "x")])
    def test_a_push_or_a_run_by_hand_always_builds_on_macos(
        self, tmp_path: Path, name: str, event: str, head: str
    ) -> None:
        outputs = self.scope(name, self.repository(tmp_path, ["src/hscaffold/a.py"]), event=event, head=head, base="")
        assert outputs["macos"] == "true"
        assert json.loads(outputs["systems"]) == self.systems(name)

    @pytest.mark.parametrize(("name", "job", "title", "systems"), WORKFLOWS)
    def test_the_legs_take_their_systems_from_the_scope(
        self, name: str, job: str, title: str, systems: List[str]
    ) -> None:
        legs = jobs(name)[job]
        assert legs["needs"] == "scope"
        assert legs["name"] == f"{title} · ${{{{ matrix.os }}}}"
        assert cast(Dict[str, Dict[str, str]], legs["strategy"])["matrix"] == {
            "os": "${{ fromJSON(needs.scope.outputs.systems) }}"
        }
        [step] = [step for step in steps(name, "scope") if step.get("id") == "scope"]
        assert json.loads(cast(Dict[str, str], step["env"])["SYSTEMS"]) == systems

    @pytest.mark.parametrize(("name", "job", "title", "systems"), WORKFLOWS)
    def test_the_scope_is_a_small_job_named_apart_from_the_ci_scope(
        self, name: str, job: str, title: str, systems: List[str]
    ) -> None:
        scope = jobs(name)["scope"]
        assert scope["name"] == f"{title} · scope"
        assert scope["runs-on"] == "ubuntu-slim"
        assert "timeout-minutes" in scope
        assert cast(Dict[str, str], scope["outputs"]) == {"systems": "${{ steps.scope.outputs.systems }}"}
        assert jobs("ci.yml")["scope"]["name"] != scope["name"]
        checkout = steps(name, "scope")[0]
        assert checkout["uses"] == "actions/checkout@v5"
        assert cast(Dict[str, int], checkout["with"])["fetch-depth"] == 2

    def test_both_workflows_decide_the_scope_alike(self) -> None:
        assert runs("package-binaries.yml", "scope") == runs("package-homebrew.yml", "scope")

    @pytest.mark.parametrize("name", NAMES)
    def test_the_pull_request_and_the_push_triggers_stay(self, name: str) -> None:
        on = triggers(name)
        assert set(on) == {"pull_request", "push", "workflow_dispatch", "workflow_call"}
        assert on["push"]["branches"] == ["develop", "master"]
