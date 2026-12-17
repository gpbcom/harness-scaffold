from __future__ import annotations

# Standard library imports
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalUnreadable, SEJournalUnwritable
from hscaffold.engine.orchestrator.run.journal.state_file import JournalStateFile
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal

DIGEST_A = "sha256:" + "a" * 64
DIGEST_B = "sha256:" + "b" * 64
DIGEST_C = "sha256:" + "c" * 64
REPOSITORY_ROOT = Path(__file__).resolve().parents[5]

CHILD_SCRIPT = """
import json
import os
import sys
from pathlib import Path

from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal
from hscaffold.engine.orchestrator.run.journal.state_file import JournalStateFile

git_dir = Path(sys.argv[1])
first = RunJournal.model_validate(json.loads(sys.argv[2]))
second = RunJournal.model_validate(json.loads(sys.argv[3]))
state_file = JournalStateFile()
state_file.save(first, git_dir)


def kill(*arguments):
    os._exit(1)


os.replace = kill
state_file.save(second, git_dir)
os._exit(0)
"""


def journal_data(
    ticket: str = "T5.04", state: str = "pending", extra: Optional[Dict[str, JsonValue]] = None
) -> Dict[str, JsonValue]:
    middle: Dict[str, JsonValue] = {"id": "K03", "digest": DIGEST_A, "state": state}
    if state == "running":
        middle["started"] = "2026-12-03T09:12:00Z"
    if extra:
        middle.update(extra)
    return {
        "ticket": ticket,
        "plan-digest": DIGEST_C,
        "own-files": ["src/hscaffold/b.py", "src/hscaffold/a.py"],
        "tasks": [
            {"id": "K09", "digest": DIGEST_B},
            middle,
            {"id": "K01", "digest": DIGEST_B},
        ],
    }


def a_journal(ticket: str = "T5.04", state: str = "pending") -> RunJournal:
    return RunJournal.model_validate(journal_data(ticket, state))


class TestJournalStateFile:
    def test_the_location_is_the_state_file_of_the_ticket_folder(self, tmp_path: Path) -> None:
        location = JournalStateFile().location(tmp_path, "T5.04")

        assert location == tmp_path / "hscaffold" / "T5.04" / "state.json"

    def test_exists_follows_the_file(self, tmp_path: Path) -> None:
        state_file = JournalStateFile()
        assert state_file.exists(tmp_path, "T5.04") is False

        state_file.save(a_journal(), tmp_path)

        assert state_file.exists(tmp_path, "T5.04") is True

    def test_reading_without_a_file_gives_none(self, tmp_path: Path) -> None:
        assert JournalStateFile().read(tmp_path, "T5.04") is None

    @pytest.mark.parametrize("state", ["pending", "running"])
    def test_a_saved_journal_is_read_back_equal(self, tmp_path: Path, state: str) -> None:
        state_file = JournalStateFile()
        journal = a_journal(state=state)

        target = state_file.save(journal, tmp_path)

        assert target == state_file.location(tmp_path, "T5.04")
        assert state_file.read(tmp_path, "T5.04") == journal

    def test_the_json_has_sorted_keys_and_the_task_order(self) -> None:
        text = JournalStateFile().to_json(a_journal(state="running"))
        data = json.loads(text)

        assert list(data) == sorted(data)
        assert [task["id"] for task in data["tasks"]] == ["K09", "K03", "K01"]
        assert list(data["tasks"][1]) == sorted(data["tasks"][1])
        assert data["own-files"] == ["src/hscaffold/b.py", "src/hscaffold/a.py"]

    def test_the_json_ends_with_one_line_feed(self) -> None:
        text = JournalStateFile().to_json(a_journal())

        assert text.endswith("}\n")
        assert not text.endswith("\n\n")

    def test_the_timestamps_end_with_z(self) -> None:
        text = JournalStateFile().to_json(a_journal(state="running"))
        data = json.loads(text)

        assert data["tasks"][1]["started"] == "2026-12-03T09:12:00Z"

    def test_the_saved_bytes_are_the_json_with_unix_line_ends(self, tmp_path: Path) -> None:
        state_file = JournalStateFile()
        journal = a_journal()

        target = state_file.save(journal, tmp_path)

        assert target.read_bytes() == state_file.to_json(journal).encode("utf-8")
        assert b"\r" not in target.read_bytes()

    def test_a_second_save_of_the_same_journal_leaves_the_file_untouched(self, tmp_path: Path) -> None:
        state_file = JournalStateFile()
        journal = a_journal()
        target = state_file.save(journal, tmp_path)
        os.utime(target, ns=(1_000_000_000, 1_000_000_000))
        before_bytes = target.read_bytes()
        before_mtime = target.stat().st_mtime_ns

        state_file.save(journal, tmp_path)

        assert target.read_bytes() == before_bytes
        assert target.stat().st_mtime_ns == before_mtime

    def test_a_successful_save_leaves_no_temporary_file(self, tmp_path: Path) -> None:
        state_file = JournalStateFile()

        state_file.save(a_journal(), tmp_path)

        assert state_file.leftovers(tmp_path, "T5.04") == []

    def test_a_killed_save_keeps_the_first_journal_and_the_next_save_cleans_up(self, tmp_path: Path) -> None:
        state_file = JournalStateFile()
        first = journal_data()
        second = journal_data(state="running")

        result = subprocess.run(
            [sys.executable, "-c", CHILD_SCRIPT, str(tmp_path), json.dumps(first), json.dumps(second)],
            cwd=REPOSITORY_ROOT,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )

        assert result.returncode == 1, result.stderr
        assert state_file.read(tmp_path, "T5.04") == RunJournal.model_validate(first)
        leftovers = state_file.leftovers(tmp_path, "T5.04")
        assert len(leftovers) == 1
        assert leftovers[0].name.startswith(".state.json.")
        assert leftovers[0].name.endswith(".tmp")

        state_file.save(RunJournal.model_validate(second), tmp_path)

        assert state_file.leftovers(tmp_path, "T5.04") == []
        assert state_file.read(tmp_path, "T5.04") == RunJournal.model_validate(second)

    def test_the_leftovers_are_sorted_and_only_the_temporary_files(self, tmp_path: Path) -> None:
        state_file = JournalStateFile()
        state_file.save(a_journal(), tmp_path)
        folder = state_file.location(tmp_path, "T5.04").parent
        (folder / ".state.json.b.tmp").write_text("x", encoding="utf-8")
        (folder / ".state.json.a.tmp").write_text("x", encoding="utf-8")
        (folder / "other.txt").write_text("x", encoding="utf-8")

        names = [path.name for path in state_file.leftovers(tmp_path, "T5.04")]

        assert names == [".state.json.a.tmp", ".state.json.b.tmp"]

    @pytest.mark.parametrize(
        "content",
        [
            b'{"ticket": "T5.04", "plan-dig',
            b"this is not json",
            b"\xff\xfe\x00\x80",
            b'{"ticket": "T5.04"}\n',
            b"[]\n",
        ],
        ids=["truncated", "not-json", "not-utf-8", "schema-invalid", "not-an-object"],
    )
    def test_an_unreadable_file_raises_and_names_the_file(self, tmp_path: Path, content: bytes) -> None:
        state_file = JournalStateFile()
        location = state_file.location(tmp_path, "T5.04")
        location.parent.mkdir(parents=True)
        location.write_bytes(content)

        with pytest.raises(SEJournalUnreadable) as caught:
            state_file.read(tmp_path, "T5.04")

        assert str(location) in caught.value.cause

    def test_a_journal_of_another_ticket_is_unreadable(self, tmp_path: Path) -> None:
        state_file = JournalStateFile()
        location = state_file.location(tmp_path, "T5.04")
        location.parent.mkdir(parents=True)
        location.write_text(state_file.to_json(a_journal("T9.99")), encoding="utf-8")

        with pytest.raises(SEJournalUnreadable) as caught:
            state_file.read(tmp_path, "T5.04")

        assert str(location) in caught.value.cause

    def test_parse_reads_a_file_by_its_path(self, tmp_path: Path) -> None:
        state_file = JournalStateFile()
        journal = a_journal()
        target = state_file.save(journal, tmp_path)

        assert state_file.parse(target) == journal

    def test_parse_of_a_missing_file_raises_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SEJournalUnreadable):
            JournalStateFile().parse(tmp_path / "missing.json")

    def test_saving_where_the_folder_cannot_be_created_raises_unwritable(self, tmp_path: Path) -> None:
        state_file = JournalStateFile()
        git_dir = tmp_path / "git"
        git_dir.mkdir()
        (git_dir / "hscaffold").write_text("a file stands here", encoding="utf-8")

        with pytest.raises(SEJournalUnwritable):
            state_file.save(a_journal(), git_dir)

        leftovers: List[Path] = list(git_dir.rglob(".state.json.*.tmp"))
        assert leftovers == []
