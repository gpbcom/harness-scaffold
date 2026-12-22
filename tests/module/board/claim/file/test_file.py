from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from hscaffold.model.module.board.claim.enums import ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.module.board.claim.exception import SEClaimFileInvalid, SEClaimFileUnwritable
from hscaffold.module.board.claim.file.file import ClaimFile


def a_register() -> ClaimRegister:
    moment = datetime(2026, 12, 1, 9, 30, tzinfo=UTC)
    record = ClaimRecord(
        ticket="T6.09",
        person="ana",
        verified=ClaimVerification.STATED,
        claimed_at=moment,
        last_activity_at=moment,
        handed_over_from="ben",
    )
    return ClaimRegister(claims=[record])


class TestClaimFile:
    def test_the_path_is_under_the_git_folder_of_a_clone(self, tmp_path: Path) -> None:
        (tmp_path / ".git").mkdir()
        assert ClaimFile(tmp_path).path() == tmp_path / ".git" / "hscaffold" / "claims.json"

    def test_the_path_follows_the_gitdir_line_of_a_worktree(self, tmp_path: Path) -> None:
        real = tmp_path / "main" / ".git" / "worktrees" / "wt"
        real.mkdir(parents=True)
        work = tmp_path / "wt"
        work.mkdir()
        (work / ".git").write_text(f"gitdir: {real}\n", encoding="utf-8")
        assert ClaimFile(work).path() == real / "hscaffold" / "claims.json"

    def test_a_relative_gitdir_line_is_resolved_against_the_root(self, tmp_path: Path) -> None:
        (tmp_path / "elsewhere").mkdir()
        (tmp_path / ".git").write_text("gitdir: elsewhere\n", encoding="utf-8")
        assert ClaimFile(tmp_path).path().resolve() == (tmp_path / "elsewhere" / "hscaffold" / "claims.json").resolve()

    def test_a_missing_file_reads_as_an_empty_register(self, tmp_path: Path) -> None:
        (tmp_path / ".git").mkdir()
        assert ClaimFile(tmp_path).read() == ClaimRegister()

    def test_a_write_then_a_read_give_back_an_equal_register(self, tmp_path: Path) -> None:
        (tmp_path / ".git").mkdir()
        ClaimFile(tmp_path).write(a_register())
        assert ClaimFile(tmp_path).read() == a_register()

    def test_the_file_is_kebab_case_utf_8_with_lf_line_ends(self, tmp_path: Path) -> None:
        (tmp_path / ".git").mkdir()
        claim_file = ClaimFile(tmp_path)
        claim_file.write(a_register())
        data = claim_file.path().read_bytes()
        assert b"\r" not in data
        assert data.endswith(b"\n")
        keys = set(json.loads(data.decode("utf-8"))["claims"][0])
        assert {"claimed-at", "last-activity-at", "handed-over-from"} <= keys
        assert not any("_" in key for key in keys)

    def test_two_writes_of_one_register_give_the_same_bytes(self, tmp_path: Path) -> None:
        (tmp_path / ".git").mkdir()
        claim_file = ClaimFile(tmp_path)
        claim_file.write(a_register())
        first = claim_file.path().read_bytes()
        claim_file.write(a_register())
        assert claim_file.path().read_bytes() == first

    def test_the_parent_folders_are_created(self, tmp_path: Path) -> None:
        (tmp_path / ".git").mkdir()
        ClaimFile(tmp_path).write(ClaimRegister())
        assert (tmp_path / ".git" / "hscaffold").is_dir()

    @pytest.mark.parametrize("text", ["this is not json", "", "[1, 2]", '{"claims": [], "surprise": 1}'])
    def test_a_file_that_is_not_a_valid_register_is_refused(self, tmp_path: Path, text: str) -> None:
        (tmp_path / ".git").mkdir()
        claim_file = ClaimFile(tmp_path)
        claim_file.path().parent.mkdir()
        claim_file.path().write_text(text, encoding="utf-8")
        with pytest.raises(SEClaimFileInvalid):
            claim_file.read()

    def test_a_write_where_the_folder_is_a_plain_file_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / ".git").mkdir()
        (tmp_path / ".git" / "hscaffold").write_text("not a folder", encoding="utf-8")
        with pytest.raises(SEClaimFileUnwritable):
            ClaimFile(tmp_path).write(a_register())
