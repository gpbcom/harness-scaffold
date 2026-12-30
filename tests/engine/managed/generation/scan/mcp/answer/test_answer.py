from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.generation.scan.mcp.answer.answer import McpAnswerFile
from hscaffold.engine.managed.generation.scan.mcp.exception import (
    SEMcpAnswerFileUnreadable,
    SEMcpAnswerFileUnwritable,
)
from hscaffold.model.engine.managed.safety.mcp.answer.answer import McpAnswerRecord
from hscaffold.model.engine.managed.safety.mcp.enums import McpAnswer, McpFindingKind
from hscaffold.model.engine.managed.safety.mcp.finding.finding import McpFinding

DIGEST = "sha256:" + "1" * 64


class TestMcpAnswerFile:
    def record(
        self,
        server: str = "notes",
        path: str = ".mcp.json",
        kind: McpFindingKind = McpFindingKind.REMOTE_HOST,
        subject: str = "mcp.example.com",
        answer: McpAnswer = McpAnswer.ACCEPT,
        digest: str = DIGEST,
    ) -> McpAnswerRecord:
        return McpAnswerRecord(server=server, path=path, digest=digest, kind=kind, subject=subject, answer=answer)

    def unsorted(self) -> List[McpAnswerRecord]:
        return [
            self.record(server="zulu"),
            self.record(subject="b.example.com"),
            self.record(kind=McpFindingKind.NOT_HTTPS, answer=McpAnswer.SKIP),
            self.record(subject="a.example.com"),
            self.record(server="zulu", path=".codex/config.toml"),
        ]

    def test_the_file_is_in_the_harness_folder_of_the_root(self, tmp_path: Path) -> None:
        assert McpAnswerFile().location(tmp_path) == tmp_path / ".hscaffold" / "mcp-answers.json"

    def test_an_absent_file_gives_no_record(self, tmp_path: Path) -> None:
        assert McpAnswerFile().read(tmp_path) == []

    def test_saved_records_are_written_sorted_indented_and_ending_with_a_line_feed(self, tmp_path: Path) -> None:
        answers = McpAnswerFile()

        answers.save(tmp_path, self.unsorted())

        text = answers.location(tmp_path).read_text(encoding="utf-8")
        document = json.loads(text)
        assert text.endswith("}\n")
        assert text.startswith('{\n  "answers": [\n    {')
        assert list(document) == ["answers"]
        assert [(r["path"], r["server"], r["kind"], r["subject"]) for r in document["answers"]] == [
            (".codex/config.toml", "zulu", "remote-host", "mcp.example.com"),
            (".mcp.json", "notes", "not-https", "mcp.example.com"),
            (".mcp.json", "notes", "remote-host", "a.example.com"),
            (".mcp.json", "notes", "remote-host", "b.example.com"),
            (".mcp.json", "zulu", "remote-host", "mcp.example.com"),
        ]

    def test_records_read_back_equal_those_saved(self, tmp_path: Path) -> None:
        answers = McpAnswerFile()
        records = [self.record(), self.record(server="zulu", answer=McpAnswer.SKIP)]

        answers.save(tmp_path, records)

        assert answers.read(tmp_path) == records

    @pytest.mark.parametrize(
        "content",
        [b"{not json", b"[]", b'{"other": []}', b'{"answers": [{"server": "notes"}]}', b"\xff\xfe"],
    )
    def test_an_unreadable_or_invalid_file_is_refused(self, tmp_path: Path, content: bytes) -> None:
        location = McpAnswerFile().location(tmp_path)
        location.parent.mkdir()
        location.write_bytes(content)

        with pytest.raises(SEMcpAnswerFileUnreadable):
            McpAnswerFile().read(tmp_path)

    def test_a_file_that_cannot_be_written_is_refused(self, tmp_path: Path) -> None:
        (tmp_path / ".hscaffold").write_bytes(b"not a folder")

        with pytest.raises(SEMcpAnswerFileUnwritable):
            McpAnswerFile().save(tmp_path, [self.record()])

    def finding(self, path: str, kind: McpFindingKind, subject: str) -> McpFinding:
        return McpFinding(server="notes", path=path, kind=kind, subject=subject, what="Reaches a remote host.")

    def test_the_answer_of_the_same_digest_path_kind_and_subject_is_given(self) -> None:
        finding = self.finding(".mcp.json", McpFindingKind.REMOTE_HOST, "mcp.example.com")

        answered = McpAnswerFile().answered([self.record(answer=McpAnswer.SKIP)], DIGEST, finding)

        assert answered == McpAnswer.SKIP

    @pytest.mark.parametrize(
        ("digest", "path", "kind", "subject"),
        [
            ("sha256:" + "2" * 64, ".mcp.json", McpFindingKind.REMOTE_HOST, "mcp.example.com"),
            (DIGEST, ".cursor/mcp.json", McpFindingKind.REMOTE_HOST, "mcp.example.com"),
            (DIGEST, ".mcp.json", McpFindingKind.NOT_HTTPS, "mcp.example.com"),
            (DIGEST, ".mcp.json", McpFindingKind.REMOTE_HOST, "other.example.com"),
        ],
    )
    def test_no_answer_is_given_when_one_part_differs(
        self, digest: str, path: str, kind: McpFindingKind, subject: str
    ) -> None:
        finding = self.finding(path, kind, subject)

        assert McpAnswerFile().answered([self.record()], digest, finding) is None
