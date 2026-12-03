from __future__ import annotations

from pathlib import Path

import pytest

from bootstrap_harness.team.models.exceptions import SETeamContractFactsError
from tests.harness.worker_contract.helpers import (
    NOW,
    a_draft,
    a_repository,
    an_approved_file,
    facts,
    lifecycle,
    write,
)


class TestWorkerContract:
    def test_an_approved_contract_gives_each_role_its_files(self, tmp_path: Path) -> None:
        sha = a_repository(tmp_path / "repo")
        path = an_approved_file(tmp_path, sha)
        loaded = facts().load_contract(str(path), str(tmp_path / "repo"))
        assert loaded.path == str(path)
        assert loaded.version == 1
        assert loaded.ownership == {
            "Test Engineer": ["tests/a.py"],
            "Backend Engineer": ["backend/a.py"],
            "Frontend Engineer": ["frontend/a.ts"],
            "Code Reviewer": [],
        }

    def test_only_the_roles_with_tasks_have_task_ids(self, tmp_path: Path) -> None:
        sha = a_repository(tmp_path / "repo")
        path = an_approved_file(tmp_path, sha)
        loaded = facts().load_contract(str(path), str(tmp_path / "repo"))
        assert loaded.tasks == {
            "Test Engineer": ["K01"],
            "Backend Engineer": ["K02"],
            "Frontend Engineer": ["K03"],
        }
        assert "Code Reviewer" not in loaded.tasks

    def test_the_starting_commit_is_the_full_sha(self, tmp_path: Path) -> None:
        sha = a_repository(tmp_path / "repo")
        path = an_approved_file(tmp_path, sha)
        loaded = facts().load_contract(str(path), str(tmp_path / "repo"))
        assert loaded.starting_commit == sha
        assert len(sha) == 40

    def test_an_abbreviated_starting_commit_is_resolved_to_its_full_sha(self, tmp_path: Path) -> None:
        sha = a_repository(tmp_path / "repo")
        path = an_approved_file(tmp_path, sha[:7])
        loaded = facts().load_contract(str(path), str(tmp_path / "repo"))
        assert loaded.starting_commit == sha

    def test_contract_wide_required_checks_go_to_every_role_with_tasks(self, tmp_path: Path) -> None:
        sha = a_repository(tmp_path / "repo")
        path = an_approved_file(tmp_path, sha)
        loaded = facts().load_contract(str(path), str(tmp_path / "repo"))
        every = ["pytest", "ruff check ."]
        assert loaded.required_checks == {
            "Test Engineer": every,
            "Backend Engineer": every,
            "Frontend Engineer": every,
        }

    def test_per_role_required_checks_stay_with_their_role(self, tmp_path: Path) -> None:
        sha = a_repository(tmp_path / "repo")
        path = an_approved_file(
            tmp_path,
            sha,
            {"Test Engineer": ["pytest tests/a"], "Backend Engineer": ["pytest", "mypy"], "Frontend Engineer": []},
        )
        loaded = facts().load_contract(str(path), str(tmp_path / "repo"))
        assert loaded.required_checks["Test Engineer"] == ["pytest tests/a"]
        assert loaded.required_checks["Backend Engineer"] == ["pytest", "mypy"]
        assert loaded.required_checks["Frontend Engineer"] == []

    @pytest.mark.parametrize("state", ["Draft", "Proposed"])
    def test_a_contract_that_is_not_approved_is_refused(self, tmp_path: Path, state: str) -> None:
        sha = a_repository(tmp_path / "repo")
        draft = a_draft(sha)
        contract = draft if state == "Draft" else lifecycle().propose(draft, NOW)
        path = write(tmp_path, contract)
        with pytest.raises(SETeamContractFactsError):
            facts().load_contract(str(path), str(tmp_path / "repo"))

    def test_an_approved_contract_edited_after_its_approval_is_refused(self, tmp_path: Path) -> None:
        sha = a_repository(tmp_path / "repo")
        path = an_approved_file(tmp_path, sha)
        text = path.read_text(encoding="utf-8").replace('"base_branch": "develop"', '"base_branch": "main"')
        path.write_text(text, encoding="utf-8")
        with pytest.raises(SETeamContractFactsError):
            facts().load_contract(str(path), str(tmp_path / "repo"))

    def test_an_unknown_starting_commit_is_refused(self, tmp_path: Path) -> None:
        a_repository(tmp_path / "repo")
        path = an_approved_file(tmp_path, "deadbeefdeadbeef")
        with pytest.raises(SETeamContractFactsError):
            facts().load_contract(str(path), str(tmp_path / "repo"))

    def test_an_unreadable_file_is_refused(self, tmp_path: Path) -> None:
        a_repository(tmp_path / "repo")
        with pytest.raises(SETeamContractFactsError):
            facts().load_contract(str(tmp_path / "missing.json"), str(tmp_path / "repo"))
