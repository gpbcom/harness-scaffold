from __future__ import annotations

import json
from pathlib import Path

import pytest

from tests.harness.guard_ownership.helpers import (
    add_worktree,
    blockers_file,
    guard,
    make_main,
    make_team,
    read_blockers,
    reason,
    run_hook,
)

TOOLS = ["Write", "Edit", "MultiEdit", "NotebookEdit"]


class TestGuardOwnership:
    def test_a_write_to_an_owned_file_is_allowed(self, tmp_path: Path) -> None:
        team = make_team(tmp_path)
        assert guard("Write", team["tree"] / "docs" / "notes.md", team["tree"]) == {}
        assert read_blockers(team["main"]) == []

    def test_a_write_under_an_owned_folder_is_allowed(self, tmp_path: Path) -> None:
        team = make_team(tmp_path)
        target = team["tree"] / "backend" / "orders" / "src" / "deep" / "order.py"
        assert guard("Write", target, team["tree"]) == {}
        assert read_blockers(team["main"]) == []

    def test_an_exact_path_entry_does_not_own_its_siblings(self, tmp_path: Path) -> None:
        team = make_team(tmp_path)
        decision = guard("Write", team["tree"] / "docs" / "notes.md.bak", team["tree"])
        assert "notes.md.bak" in reason(decision)

    def test_a_write_to_a_file_of_another_role_is_denied_and_names_its_owner(self, tmp_path: Path) -> None:
        team = make_team(tmp_path)
        text = reason(guard("Write", team["tree"] / "frontend" / "backoffice" / "app.ts", team["tree"]))
        assert "frontend/backoffice/app.ts" in text
        assert "Frontend Engineer" in text

    def test_a_denied_write_is_recorded_as_a_blocker(self, tmp_path: Path) -> None:
        team = make_team(tmp_path)
        guard("Edit", team["tree"] / "frontend" / "backoffice" / "app.ts", team["tree"])
        entries = read_blockers(team["main"])
        assert len(entries) == 1
        assert entries[0]["file"] == "frontend/backoffice/app.ts"
        assert entries[0]["tool"] == "Edit"
        assert entries[0]["owner"] == "Frontend Engineer"
        assert entries[0]["at"]

    def test_each_denied_write_appends_one_entry(self, tmp_path: Path) -> None:
        team = make_team(tmp_path)
        guard("Write", team["tree"] / "frontend" / "backoffice" / "a.ts", team["tree"])
        guard("Write", team["tree"] / "frontend" / "backoffice" / "b.ts", team["tree"])
        assert [entry["file"] for entry in read_blockers(team["main"])] == [
            "frontend/backoffice/a.ts",
            "frontend/backoffice/b.ts",
        ]

    def test_a_file_no_role_owns_is_denied_with_no_owner(self, tmp_path: Path) -> None:
        team = make_team(tmp_path)
        decision = guard("Write", team["tree"] / "README.md", team["tree"])
        assert "README.md" in reason(decision)
        entries = read_blockers(team["main"])
        assert len(entries) == 1
        assert entries[0]["file"] == "README.md"
        assert entries[0]["owner"] is None

    def test_a_path_outside_the_worktree_is_denied_and_recorded(self, tmp_path: Path) -> None:
        team = make_team(tmp_path)
        target = team["main"] / "backend" / "orders" / "order.py"
        decision = guard("Write", target, team["tree"])
        assert str(target) in reason(decision)
        entries = read_blockers(team["main"])
        assert len(entries) == 1
        assert entries[0]["owner"] is None

    @pytest.mark.parametrize("tool", TOOLS)
    def test_every_write_tool_is_guarded(self, tmp_path: Path, tool: str) -> None:
        team = make_team(tmp_path)
        denied = guard(tool, team["tree"] / "frontend" / "backoffice" / "app.ts", team["tree"])
        assert "frontend/backoffice/app.ts" in reason(denied)
        assert read_blockers(team["main"])[0]["tool"] == tool

    @pytest.mark.parametrize("tool", TOOLS)
    def test_every_write_tool_is_allowed_on_an_owned_file(self, tmp_path: Path, tool: str) -> None:
        team = make_team(tmp_path)
        assert guard(tool, team["tree"] / "backend" / "orders" / "x.py", team["tree"]) == {}

    def test_a_plain_checkout_allows_anything_and_writes_nothing(self, tmp_path: Path) -> None:
        main = make_main(tmp_path)
        assert guard("Write", main / "README.md", main) == {}
        assert not (main / ".git" / "erp").exists()

    def test_a_worker_worktree_without_a_marker_allows_anything_and_writes_nothing(self, tmp_path: Path) -> None:
        main = make_main(tmp_path)
        tree = add_worktree(main, tmp_path, "worktree-wf_1", "worker")
        assert guard("Write", tree / "README.md", tree) == {}
        assert not (main / ".git" / "erp").exists()

    def test_a_marker_without_a_team_record_denies_the_write(self, tmp_path: Path) -> None:
        team = make_team(tmp_path)
        team["record"].unlink()
        decision = guard("Write", team["tree"] / "backend" / "orders" / "x.py", team["tree"])
        assert reason(decision)

    def test_an_unreadable_team_record_denies_the_write(self, tmp_path: Path) -> None:
        team = make_team(tmp_path)
        team["record"].write_text("{not json", encoding="utf-8")
        decision = guard("Write", team["tree"] / "backend" / "orders" / "x.py", team["tree"])
        assert reason(decision)

    def test_a_record_with_no_entry_for_the_role_denies_the_write(self, tmp_path: Path) -> None:
        team = make_team(tmp_path)
        data = json.loads(team["record"].read_text(encoding="utf-8"))
        del data["ownership"]["Backend Engineer"]
        team["record"].write_text(json.dumps(data), encoding="utf-8")
        decision = guard("Write", team["tree"] / "backend" / "orders" / "x.py", team["tree"])
        assert reason(decision)

    @pytest.mark.parametrize("payload", ["", "   ", "not json", "[]", "{}", '{"tool_name": "Write"}'])
    def test_an_empty_or_malformed_payload_outside_team_mode_prints_nothing(self, tmp_path: Path, payload: str) -> None:
        main = make_main(tmp_path)
        assert run_hook(payload, main).stdout.strip() == ""
        assert not blockers_file(main).exists()

    def test_a_tool_that_does_not_write_is_not_guarded(self, tmp_path: Path) -> None:
        team = make_team(tmp_path)
        payload = {"tool_name": "Read", "tool_input": {"file_path": str(team["main"] / "x")}, "cwd": str(team["tree"])}
        assert run_hook(json.dumps(payload), team["tree"]).stdout.strip() == ""
