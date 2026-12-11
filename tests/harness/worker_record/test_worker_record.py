from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.team.models.exceptions import SETeamRecordError
from tests.harness.worker_record.helpers import TICKET, add_worktree, git, load_module, make_repo


class TestWorkerRecord:
    @pytest.mark.parametrize(
        ("role", "slug"),
        [
            ("Backend Engineer", "backend-engineer"),
            ("  QA / Tester  ", "qa-tester"),
            ("front__end--dev", "front-end-dev"),
            ("Writer2", "writer2"),
        ],
    )
    def test_a_role_becomes_a_lower_case_slug(self, role: str, slug: str) -> None:
        assert load_module().role_slug(role) == slug

    def test_the_branch_name_holds_the_ticket_and_the_slug(self) -> None:
        assert load_module().branch_name("T1.10", "Backend Engineer") == "team/T1.10/backend-engineer"

    def test_the_worktree_path_sits_beside_the_main_checkout(self, tmp_path: Path) -> None:
        main = tmp_path / "simple-erp"
        expected = tmp_path / "simple-erp-team" / "T1.10" / "backend-engineer"
        assert load_module().worktree_path(main, "T1.10", "Backend Engineer") == expected

    def test_the_team_directory_is_in_the_git_common_directory(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        expected = (main / ".git" / "erp" / TICKET / "team").resolve()
        assert load_module().team_dir(main, TICKET).resolve() == expected

    def test_the_role_directory_is_under_the_team_directory(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        module = load_module()
        expected = module.team_dir(main, TICKET) / "backend-engineer"
        assert module.role_dir(main, TICKET, "Backend Engineer") == expected

    def test_the_team_record_round_trips_from_the_main_checkout(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        module = load_module()
        record = {"ticket": TICKET, "roles": ["backend-engineer"]}
        module.save_team(main, TICKET, record)
        assert module.load_team(main, TICKET) == record
        assert (module.team_dir(main, TICKET) / "team.json").is_file()

    def test_the_team_record_is_the_same_from_a_linked_worktree(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        linked = add_worktree(main, "linked")
        module = load_module()
        record = {"ticket": TICKET, "roles": ["tester"]}
        module.save_team(main, TICKET, record)
        assert module.load_team(linked, TICKET) == record
        assert module.team_dir(linked, TICKET).resolve() == module.team_dir(main, TICKET).resolve()

    def test_a_missing_team_record_is_refused(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        module = load_module()
        with pytest.raises(SETeamRecordError):
            module.load_team(main, TICKET)

    def test_an_invalid_team_record_is_refused(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        module = load_module()
        directory = module.team_dir(main, TICKET)
        directory.mkdir(parents=True)
        (directory / "team.json").write_text("{not json", encoding="utf-8")
        with pytest.raises(SETeamRecordError):
            module.load_team(main, TICKET)

    @pytest.mark.parametrize(
        ("path", "owner"),
        [
            ("backend/models/src/a.py", "models"),
            ("backend/models/src/deep/er/b.py", "models"),
            ("docs/spec.md", "docs"),
            ("docs/other.md", None),
            ("backend/devops/x.py", "devops"),
            ("backend/devops/tests/t.py", "devops"),
            ("backend/other/x.py", None),
            ("backend/modelsX/a.py", None),
            ("unowned.txt", None),
        ],
    )
    def test_ownership_follows_files_and_folders(self, path: str, owner: Optional[str]) -> None:
        ownership: Dict[str, List[str]] = {
            "models": ["backend/models/"],
            "docs": ["docs/spec.md"],
            "devops": ["backend/devops/"],
        }
        assert load_module().owner_of(path, ownership) == owner

    def test_a_file_entry_owns_that_path_and_what_is_below_it_like_the_gate_reads_it(self) -> None:
        module = load_module()
        ownership = {"docs": ["docs/spec.md"]}
        assert module.owner_of("docs/spec.md", ownership) == "docs"
        assert module.owner_of("docs/spec.md.bak", ownership) is None
        assert module.owner_of("docs/spec.md/inner.md", ownership) == "docs"

    def test_the_marker_is_written_in_the_worktree_own_git_directory(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        linked = add_worktree(main, "linked")
        module = load_module()
        module.write_marker(linked, TICKET, "Backend Engineer")
        own_git_dir = (linked / git(linked, "rev-parse", "--git-dir")).resolve()
        marker = own_git_dir / "erp-team-role.json"
        assert json.loads(marker.read_text(encoding="utf-8")) == {"ticket": TICKET, "role": "Backend Engineer"}
        assert not (main / ".git" / "erp-team-role.json").exists()
        assert module.read_marker(linked) == {"ticket": TICKET, "role": "Backend Engineer"}
        assert module.read_marker(main) is None

    def test_a_checkout_without_a_marker_reads_none(self, tmp_path: Path) -> None:
        main = make_repo(tmp_path)
        assert load_module().read_marker(main) is None

    def test_entries_are_appended_in_order(self, tmp_path: Path) -> None:
        module = load_module()
        path = tmp_path / "entries.json"
        module.append_entry(path, {"n": 1})
        module.append_entry(path, {"n": 2})
        module.append_entry(path, {"n": 3})
        assert module.read_entries(path) == [{"n": 1}, {"n": 2}, {"n": 3}]
        assert json.loads(path.read_text(encoding="utf-8")) == [{"n": 1}, {"n": 2}, {"n": 3}]

    def test_a_missing_entries_file_reads_as_empty(self, tmp_path: Path) -> None:
        assert load_module().read_entries(tmp_path / "none.json") == []
