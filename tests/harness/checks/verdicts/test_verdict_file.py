from __future__ import annotations

# Standard library imports
import json
from dataclasses import replace
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.checks.models.check_entry import CheckEntry
from bootstrap_harness.checks.models.check_status import CheckStatus
from bootstrap_harness.checks.models.exceptions import SEVerdictFileError
from bootstrap_harness.checks.verdicts.verdict_file import VerdictFile

TICKET = "T9.01"


def failure(index: int, detail: str = "broken") -> Dict[str, Union[str, bool]]:
    return {"check": f"check-{index}", "file": f"src/file_{index}.py", "detail": detail, "environment": False}


def entry(
    name: str,
    status: CheckStatus = CheckStatus.PASSED,
    failures: Tuple[Dict[str, Union[str, bool]], ...] = (),
    reason: str = "",
) -> CheckEntry:
    return CheckEntry(
        name=name,
        command=f"run {name}",
        exit_code=None if status in (CheckStatus.SKIPPED, CheckStatus.TIMED_OUT) else int(status is CheckStatus.FAILED),
        status=status,
        output=f"/out/{name}.log",
        reason=reason,
        failures=failures,
    )


def failing(count: int, detail: str = "broken") -> List[CheckEntry]:
    return [entry(f"check-{i}", CheckStatus.FAILED, (failure(i, detail),)) for i in range(count)]


class TestVerdictFile:
    def test_write_makes_the_verdict_file_under_the_ticket_and_returns_its_path(self, tmp_path: Path) -> None:
        path = VerdictFile(tmp_path).write(TICKET, {"passed": True}, [entry("lint")])
        assert path == tmp_path / "docs" / "tickets" / TICKET / "tests-evidences" / "verdict.json"
        assert path.is_file()
        assert VerdictFile(tmp_path).path(TICKET) == path

    def test_every_check_is_written_with_its_fields(self, tmp_path: Path) -> None:
        item = entry("unit", CheckStatus.FAILED, (failure(1),), reason="two failed")
        VerdictFile(tmp_path).write(TICKET, {"passed": False}, [item])
        document = json.loads(VerdictFile(tmp_path).path(TICKET).read_text(encoding="utf-8"))
        assert document["ticket"] == TICKET
        assert document["checks"] == [
            {
                "name": "unit",
                "command": "run unit",
                "exit_code": 1,
                "status": "failed",
                "output": "/out/unit.log",
                "reason": "two failed",
                "failures": [failure(1)],
            }
        ]

    @pytest.mark.parametrize(
        ("verdict_passed", "statuses", "expected"),
        [
            (True, [CheckStatus.PASSED, CheckStatus.SKIPPED], True),
            (True, [CheckStatus.PASSED, CheckStatus.FAILED], False),
            (True, [CheckStatus.PASSED, CheckStatus.TIMED_OUT], False),
            (True, [CheckStatus.SKIPPED, CheckStatus.TIMED_OUT, CheckStatus.FAILED], False),
            (False, [CheckStatus.PASSED, CheckStatus.SKIPPED], False),
        ],
    )
    def test_passed_is_true_only_when_the_verdict_and_every_check_pass(
        self, tmp_path: Path, verdict_passed: bool, statuses: List[CheckStatus], expected: bool
    ) -> None:
        entries = [entry(f"c{i}", status) for i, status in enumerate(statuses)]
        VerdictFile(tmp_path).write(TICKET, {"passed": verdict_passed}, entries)
        assert VerdictFile(tmp_path).read(TICKET)["passed"] is expected

    def test_a_verdict_without_passed_is_not_a_pass(self, tmp_path: Path) -> None:
        VerdictFile(tmp_path).write(TICKET, {}, [entry("lint")])
        assert VerdictFile(tmp_path).read(TICKET)["passed"] is False

    @pytest.mark.parametrize(
        ("status", "text"),
        [(CheckStatus.SKIPPED, "skipped"), (CheckStatus.TIMED_OUT, "timed-out")],
    )
    def test_a_skipped_and_a_timed_out_check_keep_their_status(
        self, tmp_path: Path, status: CheckStatus, text: str
    ) -> None:
        VerdictFile(tmp_path).write(TICKET, {"passed": True}, [entry("slow", status)])
        assert VerdictFile(tmp_path).read(TICKET)["checks"][0]["status"] == text

    def test_reused_is_copied_when_the_verdict_has_it(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        verdict_file.write(TICKET, {"passed": True, "reused": True}, [entry("lint")])
        assert verdict_file.read(TICKET)["reused"] is True

    def test_reused_is_absent_when_the_verdict_has_none(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        verdict_file.write(TICKET, {"passed": True}, [entry("lint")])
        assert "reused" not in verdict_file.read(TICKET)

    def test_writing_the_same_input_twice_gives_a_byte_identical_file(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        entries = [*failing(3), entry("ok"), entry("skip", CheckStatus.SKIPPED)]
        path = verdict_file.write(TICKET, {"passed": False, "reused": False}, entries)
        first = path.read_bytes()
        verdict_file.write(TICKET, {"passed": False, "reused": False}, entries)
        assert path.read_bytes() == first
        assert first.endswith(b"\n")

    def test_clear_removes_the_file(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        path = verdict_file.write(TICKET, {"passed": True}, [entry("lint")])
        verdict_file.clear(TICKET)
        assert not path.exists()

    def test_clear_does_nothing_when_there_is_no_file(self, tmp_path: Path) -> None:
        VerdictFile(tmp_path).clear(TICKET)
        assert not VerdictFile(tmp_path).path(TICKET).exists()

    def test_read_refuses_a_missing_file(self, tmp_path: Path) -> None:
        with pytest.raises(SEVerdictFileError):
            VerdictFile(tmp_path).read(TICKET)

    @pytest.mark.parametrize("content", ["not json {", "[1, 2]", '{"ticket": "T9.01"}', '{"checks": "none"}'])
    def test_read_refuses_a_file_that_is_not_a_verdict(self, tmp_path: Path, content: str) -> None:
        path = VerdictFile(tmp_path).path(TICKET)
        path.parent.mkdir(parents=True)
        path.write_text(content, encoding="utf-8")
        with pytest.raises(SEVerdictFileError):
            VerdictFile(tmp_path).read(TICKET)

    def test_every_page_holds_whole_checks_within_the_size(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        verdict_file.write(TICKET, {"passed": False}, failing(12))
        size = 700
        offset: Optional[int] = 0
        while offset is not None:
            page = verdict_file.page(TICKET, offset, size)
            checks = page["checks"]
            assert checks
            assert len(checks) == 1 or sum(len(json.dumps(check)) for check in checks) <= size
            offset = page["next_offset"]

    def test_a_check_bigger_than_the_page_is_alone_and_never_cut(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        big = entry("big", CheckStatus.FAILED, (failure(0, "x" * 2000),))
        verdict_file.write(TICKET, {"passed": False}, [big, entry("small", CheckStatus.FAILED, (failure(1),))])
        page = verdict_file.page(TICKET, 0, 100)
        assert [check["name"] for check in page["checks"]] == ["big"]
        assert page["checks"][0] == big.to_json()
        assert page["next_offset"] == 1

    def test_a_page_cuts_a_long_command_but_keeps_its_failures_whole(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        long = entry("ruff check", CheckStatus.FAILED, (failure(0, "y" * 3000),))
        long = replace(long, command="uv run ruff check " + " ".join(f"src/file_{i}.py" for i in range(5000)))
        verdict_file.write(TICKET, {"passed": False}, [long])
        shown = verdict_file.page(TICKET, 0)["checks"][0]
        limit = VerdictFile.COMMAND_CHARS_MAX
        assert shown["command"].startswith(long.command[:limit])
        assert f"{len(long.command) - limit} more characters" in shown["command"]
        assert len(shown["command"]) < limit + 100
        assert shown["failures"] == long.to_json()["failures"]
        assert len(json.dumps(verdict_file.page(TICKET, 0))) < VerdictFile.PAGE_SIZE_CHARS

    def test_the_file_and_its_routes_keep_the_whole_command(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        long = replace(entry("mypy", CheckStatus.FAILED, (failure(0),)), command="uv run mypy " + "a" * 50000)
        verdict_file.write(TICKET, {"passed": False}, [long])
        verdict_file.page(TICKET, 0)
        assert verdict_file.read(TICKET)["checks"][0]["command"] == long.command
        assert verdict_file.routes(TICKET) == [failure(0)]

    def test_following_next_offset_gives_every_check_once_in_order(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        verdict_file.write(TICKET, {"passed": False}, failing(15))
        names: List[str] = []
        offset: Optional[int] = 0
        while offset is not None:
            page = verdict_file.page(TICKET, offset, 900)
            names.extend(check["name"] for check in page["checks"])
            offset = page["next_offset"]
        assert names == [f"check-{i}" for i in range(15)]

    def test_a_page_reports_the_total_and_the_ticket(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        verdict_file.write(TICKET, {"passed": False}, failing(4))
        page = verdict_file.page(TICKET, 1, 100000)
        assert page["total"] == 4
        assert page["ticket"] == TICKET
        assert page["passed"] is False
        assert page["offset"] == 1
        assert page["size_chars"] == 100000
        assert page["next_offset"] is None

    def test_an_offset_at_the_total_gives_an_empty_page(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        verdict_file.write(TICKET, {"passed": False}, failing(3))
        page = verdict_file.page(TICKET, 3, 500)
        assert page["checks"] == []
        assert page["next_offset"] is None

    @pytest.mark.parametrize(("offset", "size_chars"), [(-1, 500), (4, 500), (0, 0), (0, -5)])
    def test_a_page_out_of_range_is_refused(self, tmp_path: Path, offset: int, size_chars: int) -> None:
        verdict_file = VerdictFile(tmp_path)
        verdict_file.write(TICKET, {"passed": False}, failing(3))
        with pytest.raises(SEVerdictFileError):
            verdict_file.page(TICKET, offset, size_chars)

    def test_a_page_of_a_missing_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEVerdictFileError):
            VerdictFile(tmp_path).page(TICKET)

    def test_without_a_size_the_default_page_size_applies(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        verdict_file.write(TICKET, {"passed": False}, failing(2))
        assert VerdictFile.PAGE_SIZE_CHARS == 20000
        assert verdict_file.page(TICKET)["size_chars"] == 20000

    def test_routes_gives_every_failure_of_every_check_in_file_order(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        entries = [
            entry("a", CheckStatus.FAILED, (failure(1), failure(2))),
            entry("b"),
            entry("c", CheckStatus.TIMED_OUT, (failure(3),)),
        ]
        verdict_file.write(TICKET, {"passed": False}, entries)
        assert verdict_file.routes(TICKET) == [failure(1), failure(2), failure(3)]

    def test_routes_read_twice_are_the_same_and_equal_the_failures_of_the_pages(self, tmp_path: Path) -> None:
        verdict_file = VerdictFile(tmp_path)
        verdict_file.write(TICKET, {"passed": False}, failing(10))
        gathered: List[Dict[str, Union[str, bool]]] = []
        offset: Optional[int] = 0
        while offset is not None:
            page = verdict_file.page(TICKET, offset, 600)
            for check in page["checks"]:
                gathered.extend(check["failures"])
            offset = page["next_offset"]
        assert verdict_file.routes(TICKET) == verdict_file.routes(TICKET)
        assert verdict_file.routes(TICKET) == gathered

    def test_routes_of_a_missing_file_are_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SEVerdictFileError):
            VerdictFile(tmp_path).routes(TICKET)
