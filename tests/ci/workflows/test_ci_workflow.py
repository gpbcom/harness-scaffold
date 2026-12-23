from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple, cast

# Third-party imports
import pytest

# First-party imports
from tests.ci.workflows.helpers import jobs, runs, steps, triggers


class TestCiWorkflow:
    ENFORCER: ClassVar[str] = "tests/layout/test_enforcer.py"
    LINUX: ClassVar[List[Dict[str, str]]] = [{"os": "ubuntu-latest", "python": "3.11"}]
    EVERY_SYSTEM: ClassVar[List[str]] = ["ubuntu-latest", "macos-latest", "windows-latest"]
    SLIM: ClassVar[List[Tuple[str, str]]] = [("ci.yml", "scope"), ("gitflow.yml", "rules"), ("automerge.yml", "merge")]

    def git(self, repo: Path, *argv: str, date: Optional[str] = None) -> None:
        dates = {"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date} if date else {}
        env = {**os.environ, **dates}
        subprocess.run(["git", "-C", str(repo), *argv], env=env, check=True, capture_output=True, text=True)

    def repository(self, tmp_path: Path, changed: List[str], date: Optional[str] = None) -> Path:
        """Make a repository whose last commit changes ``changed`` on top of a base commit."""
        repo = tmp_path / "repo"
        repo.mkdir()
        self.git(repo, "init", "-q", "-b", "develop")
        self.git(repo, "config", "user.name", "CI")
        self.git(repo, "config", "user.email", "ci@example.com")
        rules = repo / ".claude" / "rules" / "enforcement.json"
        rules.parent.mkdir(parents=True)
        rules.write_text(json.dumps({"rules": {"TKT-1": [{"kind": "test", "path": self.ENFORCER}]}}), encoding="utf-8")
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-q", "-m", "Base", date=date)
        for name in changed:
            path = repo / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("changed\n", encoding="utf-8")
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-q", "--allow-empty", "-m", "Change", date=date)
        return repo

    def scope(
        self,
        repo: Path,
        event: str = "pull_request",
        head: str = "feature/x",
        base: str = "develop",
        labels: str = "automerge",
    ) -> Dict[str, str]:
        """Run the job ``scope`` of ci.yml under bash, as GitHub runs it, and return its outputs."""
        output = repo.parent / "output"
        output.write_text("", encoding="utf-8")
        env = {
            **os.environ,
            "EVENT": event,
            "HEAD_REF": head,
            "BASE_REF": base,
            "LABELS": labels,
            "GITHUB_OUTPUT": str(output),
        }
        result = subprocess.run(
            ["bash", "-e", "-o", "pipefail", "-c", runs("ci.yml", "scope")],
            cwd=repo,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        lines = output.read_text(encoding="utf-8").splitlines()
        return dict(cast(Tuple[str, str], tuple(line.split("=", 1))) for line in lines)

    @pytest.mark.parametrize(
        ("changed", "code", "harness"),
        [
            (["docs/specs/02-functional/f01-project-setup/README.md"], "false", "false"),
            (["docs/tickets/T2.02/PLAN.md"], "false", "false"),
            (["docs/harness/rules/tkt-1.md"], "false", "true"),
            ([".claude/rules/tickets.md"], "false", "true"),
            ([".claude/scripts/bootstrap_harness/tool.py"], "true", "true"),
            (["docs/manual/install.md"], "true", "false"),
            (["src/hscaffold/core/terminal/theme.py", "docs/tickets/T2.02/PLAN.md"], "true", "false"),
            (["tests/core/terminal/test_theme.py"], "true", "false"),
            (["AGENT.md"], "true", "true"),
            (["pyproject.toml"], "true", "true"),
            ([".github/workflows/ci.yml"], "true", "true"),
            ([ENFORCER], "true", "true"),
        ],
    )
    def test_a_pull_request_runs_the_jobs_whose_inputs_it_changed(
        self, tmp_path: Path, changed: List[str], code: str, harness: str
    ) -> None:
        outputs = self.scope(self.repository(tmp_path, changed))
        assert (outputs["code"], outputs["harness"]) == (code, harness)

    def test_a_feature_pull_request_runs_on_linux_only_and_uploads_nothing(self, tmp_path: Path) -> None:
        outputs = self.scope(self.repository(tmp_path, ["src/hscaffold/core/terminal/theme.py"]))
        assert json.loads(outputs["checks"]) == self.LINUX
        assert json.loads(outputs["systems"]) == ["ubuntu-latest"]
        assert outputs["upload"] == "false"

    @pytest.mark.parametrize(
        ("head", "base", "labels", "upload"),
        [
            ("release/0.2.0", "master", "automerge", "true"),
            ("hotfix/0.2.1-GH-14-rounding", "master", "automerge", "true"),
            ("release/0.2.0", "develop", "automerge", "true"),
            ("feature/x", "develop", "automerge full-matrix", "false"),
        ],
    )
    def test_a_release_a_hotfix_or_the_label_runs_every_system(
        self, tmp_path: Path, head: str, base: str, labels: str, upload: str
    ) -> None:
        outputs = self.scope(self.repository(tmp_path, ["src/a.py"]), head=head, base=base, labels=labels)
        assert json.loads(outputs["systems"]) == self.EVERY_SYSTEM
        assert {(entry["os"], entry["python"]) for entry in json.loads(outputs["checks"])} == {
            ("ubuntu-latest", "3.11"),
            ("macos-latest", "3.11"),
            ("windows-latest", "3.11"),
            ("ubuntu-latest", "3.14"),
        }
        assert outputs["upload"] == upload

    def test_the_night_run_tests_every_system_when_develop_changed(self, tmp_path: Path) -> None:
        outputs = self.scope(self.repository(tmp_path, ["src/a.py"]), event="schedule", head="develop", base="")
        assert (outputs["code"], outputs["harness"], outputs["upload"]) == ("true", "true", "false")
        assert json.loads(outputs["systems"]) == self.EVERY_SYSTEM

    def test_the_night_run_does_nothing_when_develop_did_not_change(self, tmp_path: Path) -> None:
        repo = self.repository(tmp_path, ["src/a.py"], date="2020-01-01T00:00:00+00:00")
        outputs = self.scope(repo, event="schedule", head="develop", base="")
        assert (outputs["code"], outputs["harness"]) == ("false", "false")

    @pytest.mark.parametrize(
        ("event", "head", "every_system", "upload"),
        [
            ("workflow_dispatch", "develop", True, "true"),
            ("push", "master", True, "true"),
            ("push", "develop", False, "false"),
        ],
    )
    def test_a_run_by_hand_or_a_push_tests_everything(
        self, tmp_path: Path, event: str, head: str, every_system: bool, upload: str
    ) -> None:
        outputs = self.scope(self.repository(tmp_path, ["docs/specs/x.md"]), event=event, head=head, base="")
        assert (outputs["code"], outputs["harness"], outputs["upload"]) == ("true", "true", upload)
        assert (json.loads(outputs["systems"]) == self.EVERY_SYSTEM) is every_system

    def test_the_night_run_and_the_run_by_hand_are_triggers(self) -> None:
        on = triggers("ci.yml")
        assert "schedule" in on
        assert "workflow_dispatch" in on
        assert "pull_request" in on

    def test_every_job_waits_for_the_scope_and_takes_its_systems_from_it(self) -> None:
        workflow = jobs("ci.yml")
        assert workflow["checks"]["if"] == "needs.scope.outputs.code == 'true'"
        assert workflow["freeze"]["if"] == "needs.scope.outputs.code == 'true'"
        assert workflow["harness"]["if"] == "needs.scope.outputs.harness == 'true'"
        assert workflow["typescript-pack"]["needs"] == "scope"
        assert workflow["typescript-pack"]["if"] == "needs.scope.outputs.code == 'true'"
        assert all(body["needs"] == "scope" for name, body in workflow.items() if name != "scope")
        matrices = cast(
            Dict[str, Dict[str, str]],
            {name: workflow[name]["strategy"] for name in ("checks", "freeze", "typescript-pack")},
        )
        assert matrices["typescript-pack"]["matrix"] == {"os": "${{ fromJSON(needs.scope.outputs.systems) }}"}
        assert matrices["checks"]["matrix"] == {"include": "${{ fromJSON(needs.scope.outputs.checks) }}"}
        assert matrices["freeze"]["matrix"] == {"os": "${{ fromJSON(needs.scope.outputs.systems) }}"}

    def test_the_binaries_are_uploaded_only_when_the_scope_says_so_and_kept_a_week(self) -> None:
        [upload] = [
            step for step in steps("ci.yml", "freeze") if str(step.get("uses", "")).startswith("actions/upload")
        ]
        assert "needs.scope.outputs.upload == 'true'" in str(upload["if"])
        assert cast(Dict[str, int], upload["with"])["retention-days"] == 7

    @pytest.mark.parametrize(("name", "job"), SLIM)
    def test_the_small_jobs_run_on_the_one_core_runner(self, name: str, job: str) -> None:
        assert jobs(name)[job]["runs-on"] == "ubuntu-slim"

    @pytest.mark.parametrize("name", ["ci.yml", "gitflow.yml", "automerge.yml"])
    def test_every_job_has_a_time_limit(self, name: str) -> None:
        assert all("timeout-minutes" in body for body in jobs(name).values())

    def test_the_test_job_leaves_room_above_its_slowest_runs(self) -> None:
        assert cast(int, jobs("ci.yml")["checks"]["timeout-minutes"]) >= 30
