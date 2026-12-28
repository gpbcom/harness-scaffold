from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
from pathlib import Path
from types import SimpleNamespace
from typing import ClassVar, Dict, List, Tuple, cast

# Third-party imports
import pytest

# First-party imports
from tests.ci.workflows.helpers import jobs, runs, steps, triggers, workflow


class TestPackageWorkflows:
    """The macOS leg of the packaging workflows runs on a pull request only when it changes the packaging.

    Notes:
        - GitHub's hosted macOS runners are scarce: a job waiting for one is often cancelled before it starts, and a
          pull request that changes no packaging waited on it for nothing.
        - GitHub gives the repository one macOS runner at a time, so the macOS legs of both workflows share one
          concurrency group per ref and commit, and the second waits in the concurrency queue, never the runner queue.
    """

    WORKFLOWS: ClassVar[List[Tuple[str, str, str, List[str]]]] = [
        ("package-binaries.yml", "binary", "Binary", ["ubuntu-latest", "windows-latest", "macos-latest"]),
        ("package-homebrew.yml", "formula", "Homebrew", ["ubuntu-latest", "macos-latest"]),
    ]
    NAMES: ClassVar[List[str]] = [name for name, _, _, _ in WORKFLOWS]
    INTEL: ClassVar[str] = "macos-15-intel"
    MACOS: ClassVar[List[str]] = ["macos-15-intel", "macos-latest"]
    OTHERS: ClassVar[List[str]] = ["ubuntu-latest", "windows-latest"]
    PULL_REQUEST: ClassVar[Dict[str, str]] = {
        "head_ref": "feature/x",
        "ref": "refs/pull/7/merge",
        "sha": "merge7",
        "head_sha": "head7",
    }
    PUSH: ClassVar[Dict[str, str]] = {"head_ref": "", "ref": "refs/heads/develop", "sha": "push1", "head_sha": ""}
    RELEASE: ClassVar[Dict[str, str]] = {"head_ref": "", "ref": "refs/heads/develop", "sha": "rel1", "head_sha": ""}
    EVENTS: ClassVar[List[Dict[str, str]]] = [PULL_REQUEST, PUSH, RELEASE]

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

    def concurrency(self, name: str) -> Dict[str, str]:
        [job] = [job for workflow, job, _, _ in self.WORKFLOWS if workflow == name]
        assert "concurrency" in jobs(name)[job], f"{name} {job} has no job-level concurrency."
        return cast(Dict[str, str], jobs(name)[job]["concurrency"])

    def group(self, name: str, os_name: str, run_id: int, event: Dict[str, str]) -> str:
        """Evaluate the concurrency group of a leg of ``name`` as GitHub would, for one runner, run and event.

        Notes:
            - The expression is read as Python: ``&&`` and ``||`` keep their meaning, as ``and`` and ``or`` return
              one of their operands, and ``startsWith`` and ``format`` are GitHub's functions.
            - A missing value, such as the pull request of a push, is an empty string, which is falsy as GitHub's
              ``null`` is.
        """
        expression = self.concurrency(name)["group"].strip()
        assert expression.startswith("${{"), expression
        assert expression.endswith("}}"), expression
        assert expression.count("${{") == 1, expression
        body = expression[3:-2].replace("&&", " and ").replace("||", " or ")
        github = SimpleNamespace(
            head_ref=event["head_ref"],
            ref=event["ref"],
            sha=event["sha"],
            run_id=run_id,
            workflow="Release" if event is self.RELEASE else name,
            event=SimpleNamespace(pull_request=SimpleNamespace(head=SimpleNamespace(sha=event["head_sha"]))),
        )
        namespace = {
            "__builtins__": {},
            "startsWith": lambda text, prefix: str(text).lower().startswith(str(prefix).lower()),
            "format": lambda pattern, *values: str(pattern).format(*values),
            "github": github,
            "matrix": SimpleNamespace(os=os_name),
        }
        return str(eval(body, namespace))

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

    @pytest.mark.parametrize("os_name", MACOS)
    @pytest.mark.parametrize("event", EVENTS)
    def test_the_macos_legs_of_both_workflows_share_one_group_per_ref_and_commit(
        self, os_name: str, event: Dict[str, str]
    ) -> None:
        binary = self.group("package-binaries.yml", os_name, 101, event)
        homebrew = self.group("package-homebrew.yml", os_name, 101 if event is self.RELEASE else 102, event)
        assert binary == homebrew
        assert binary.startswith("macos-packaging-")
        assert binary == self.group("package-binaries.yml", os_name, 103, event)
        assert binary == self.group("package-homebrew.yml", "macos-latest", 104, event)

    @pytest.mark.parametrize("name", NAMES)
    def test_each_ref_and_each_commit_has_its_own_macos_group(self, name: str) -> None:
        other_ref = {**self.PULL_REQUEST, "head_ref": "feature/y", "ref": "refs/pull/8/merge"}
        later_push = {**self.PULL_REQUEST, "sha": "merge7b", "head_sha": "head7b"}
        groups = {self.group(name, self.INTEL, 101, event) for event in [self.PULL_REQUEST, other_ref, later_push]}
        assert len(groups) == 3
        assert self.group(name, self.INTEL, 101, self.PUSH) != self.group(name, self.INTEL, 101, self.RELEASE)

    @pytest.mark.parametrize("event", EVENTS)
    def test_the_other_legs_are_never_held(self, event: Dict[str, str]) -> None:
        legs = [
            (name, os_name, run_id)
            for name in self.NAMES
            for os_name in self.OTHERS
            if os_name in self.systems(name)
            for run_id in [101, 102]
        ]
        groups = [self.group(name, os_name, run_id, event) for name, os_name, run_id in legs]
        assert len(set(groups)) == len(legs)
        macos = {self.group(name, os_name, 101, event) for name in self.NAMES for os_name in self.MACOS}
        assert not macos & set(groups)

    @pytest.mark.parametrize("name", NAMES)
    def test_a_leg_waiting_for_the_macos_runner_is_never_cancelled(self, name: str) -> None:
        assert self.concurrency(name)["cancel-in-progress"] is False
        assert "concurrency" not in workflow(name)

    def test_both_workflows_decide_the_scope_alike(self) -> None:
        assert runs("package-binaries.yml", "scope") == runs("package-homebrew.yml", "scope")

    @pytest.mark.parametrize("name", NAMES)
    def test_the_pull_request_and_the_push_triggers_stay(self, name: str) -> None:
        on = triggers(name)
        assert set(on) == {"pull_request", "push", "workflow_dispatch", "workflow_call"}
        assert on["push"]["branches"] == ["develop", "master"]
