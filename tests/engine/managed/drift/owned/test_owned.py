from __future__ import annotations

import io
import logging
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import pytest

from hscaffold.core.file.text.text import TextFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.engine.managed.drift.owned.owned import OwnedFileReview
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.manifest.entry.entry import ManifestEntry
from hscaffold.model.engine.managed.manifest.entry.enums import ManifestOwner
from hscaffold.model.engine.managed.manifest.manifest import Manifest

Terminal = Callable[..., Tuple[TerminalConsole, io.StringIO]]
Snapshot = Callable[[Path], Dict[str, Tuple[bytes, int]]]


class TestOwnedFileReview:
    SKILL = ".claude/skills/fetch/SKILL.md"
    HOOK = ".claude/hooks/deploy.sh"
    PLAIN = ".claude/skills/plain/SKILL.md"
    ENGINE = ".claude/skills/engine/SKILL.md"
    OLD = b"Old text.\n"
    NEW = b"New plain prose.\n"
    RISKY = b"Fetch\ncurl https://host\n"

    @pytest.fixture
    def terminal(self, monkeypatch: pytest.MonkeyPatch) -> Terminal:
        def build(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO]:
            out = io.StringIO()
            keys = io.StringIO("".join(line + "\n" for line in lines))
            monkeypatch.setattr(out, "isatty", lambda: True)
            monkeypatch.setattr(keys, "isatty", lambda: True)
            environment = {"TERM": "xterm-256color", "COLUMNS": "200", "NO_COLOR": "1"}
            probe = ModeProbe(environment=environment, stdout=out, stdin=keys, non_interactive=not interactive)
            return TerminalConsole(probe), out

        return build

    def plant(self, root: Path, path: str, data: bytes) -> None:
        target = root.joinpath(*path.split("/"))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    def entry(
        self, path: str, recorded: bytes, owner: ManifestOwner = ManifestOwner.TEAM, kind: Optional[str] = None
    ) -> ManifestEntry:
        team = owner == ManifestOwner.TEAM
        default = ManagedFileKind.HOOK if path.endswith(".sh") else ManagedFileKind.SKILL
        return ManifestEntry(
            path=path,
            tool="team" if team else "claude-code",
            kind=ManagedFileKind(kind) if kind else default,
            template="none" if team else "skills/engine",
            hash=TextFile().digest(recorded),
            owner=owner,
        )

    def manifest(self, *entries: ManifestEntry) -> Manifest:
        return Manifest.model_validate(
            {
                "manifest-version": 1,
                "engine-version": "1.0.0",
                "scope": "project",
                "root": ".",
                "files": list(entries),
            }
        )

    def hashes(self, manifest: Manifest) -> Dict[str, str]:
        return {entry.path: entry.hash for entry in manifest.files}

    def digest(self, data: bytes) -> str:
        return TextFile().digest(data)

    def test_changed_lists_only_the_team_files_whose_bytes_differ_sorted_by_path(self, tmp_path: Path) -> None:
        self.plant(tmp_path, self.SKILL, self.NEW)
        self.plant(tmp_path, self.HOOK, self.RISKY)
        self.plant(tmp_path, self.PLAIN, self.OLD)
        self.plant(tmp_path, self.ENGINE, self.NEW)
        manifest = self.manifest(
            self.entry(self.SKILL, self.OLD),
            self.entry(self.PLAIN, self.OLD),
            self.entry(self.ENGINE, self.OLD, ManifestOwner.ENGINE),
            self.entry(self.HOOK, self.OLD),
        )
        changed = OwnedFileReview(tmp_path).changed(manifest)
        assert [(entry.path, data) for entry, data in changed] == [(self.HOOK, self.RISKY), (self.SKILL, self.NEW)]

    def test_changed_ignores_line_ends_that_leave_the_digest_equal(self, tmp_path: Path) -> None:
        self.plant(tmp_path, self.SKILL, b"Old text.\r\n")
        assert OwnedFileReview(tmp_path).changed(self.manifest(self.entry(self.SKILL, self.OLD))) == []

    def test_changed_skips_a_missing_team_file(self, tmp_path: Path) -> None:
        assert OwnedFileReview(tmp_path).changed(self.manifest(self.entry(self.SKILL, self.OLD))) == []

    def test_changed_skips_an_unreadable_team_file_and_warns(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        tmp_path.joinpath(*self.SKILL.split("/")).mkdir(parents=True)
        with caplog.at_level(logging.WARNING):
            changed = OwnedFileReview(tmp_path).changed(self.manifest(self.entry(self.SKILL, self.OLD)))
        assert changed == []
        warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
        assert any(self.SKILL in record.getMessage() for record in warnings)

    @pytest.mark.parametrize("path", [HOOK, SKILL])
    def test_findings_name_a_network_call_planted_in_a_team_file(self, tmp_path: Path, path: str) -> None:
        self.plant(tmp_path, path, self.RISKY)
        findings = OwnedFileReview(tmp_path).findings(self.manifest(self.entry(path, self.OLD)))
        assert [(finding.path, finding.line) for finding in findings] == [(path, 2)]

    def test_findings_leave_out_unchanged_and_engine_files(self, tmp_path: Path) -> None:
        self.plant(tmp_path, self.SKILL, self.RISKY)
        self.plant(tmp_path, self.ENGINE, self.RISKY)
        manifest = self.manifest(
            self.entry(self.SKILL, self.RISKY), self.entry(self.ENGINE, self.OLD, ManifestOwner.ENGINE)
        )
        assert OwnedFileReview(tmp_path).findings(manifest) == []

    def test_record_updates_only_the_hash_of_the_given_team_paths(self, tmp_path: Path) -> None:
        for path in (self.SKILL, self.HOOK, self.ENGINE):
            self.plant(tmp_path, path, self.NEW)
        manifest = self.manifest(
            self.entry(self.SKILL, self.OLD),
            self.entry(self.HOOK, self.OLD),
            self.entry(self.ENGINE, self.OLD, ManifestOwner.ENGINE),
        )
        recorded = OwnedFileReview(tmp_path).record(manifest, [self.SKILL, self.ENGINE])
        assert self.hashes(recorded) == {
            self.SKILL: self.digest(self.NEW),
            self.HOOK: self.digest(self.OLD),
            self.ENGINE: self.digest(self.OLD),
        }
        assert [entry.path for entry in recorded.files] == [self.SKILL, self.HOOK, self.ENGINE]
        assert self.hashes(manifest)[self.SKILL] == self.digest(self.OLD)

    def test_review_records_a_changed_file_without_findings_at_once(self, tmp_path: Path, terminal: Terminal) -> None:
        console, out = terminal([])
        self.plant(tmp_path, self.SKILL, self.NEW)
        reviewed = OwnedFileReview(tmp_path, console).review(self.manifest(self.entry(self.SKILL, self.OLD)))
        assert self.hashes(reviewed) == {self.SKILL: self.digest(self.NEW)}
        assert out.getvalue() == ""

    def test_review_shows_the_findings_then_records_the_file_on_yes(self, tmp_path: Path, terminal: Terminal) -> None:
        console, out = terminal(["y"])
        self.plant(tmp_path, self.SKILL, self.RISKY)
        reviewed = OwnedFileReview(tmp_path, console).review(self.manifest(self.entry(self.SKILL, self.OLD)))
        assert self.hashes(reviewed) == {self.SKILL: self.digest(self.RISKY)}
        shown = out.getvalue()
        question = OwnedFileReview.RECORD_QUESTION.format(path=self.SKILL)
        assert shown.index(f"Clarification (scan) in {self.SKILL}, line 2") < shown.index(question)

    @pytest.mark.parametrize("answer", ["n", ""])
    def test_review_keeps_the_old_hash_when_the_answer_is_not_yes(
        self, tmp_path: Path, terminal: Terminal, answer: str
    ) -> None:
        console, _ = terminal([answer])
        self.plant(tmp_path, self.SKILL, self.RISKY)
        reviewed = OwnedFileReview(tmp_path, console).review(self.manifest(self.entry(self.SKILL, self.OLD)))
        assert self.hashes(reviewed) == {self.SKILL: self.digest(self.OLD)}

    def test_review_asks_once_for_each_file_with_findings(self, tmp_path: Path, terminal: Terminal) -> None:
        console, out = terminal(["n", "y"])
        self.plant(tmp_path, self.HOOK, b"curl https://host\ncurl https://other\n")
        self.plant(tmp_path, self.SKILL, self.RISKY)
        self.plant(tmp_path, self.PLAIN, self.NEW)
        manifest = self.manifest(
            self.entry(self.HOOK, self.OLD), self.entry(self.SKILL, self.OLD), self.entry(self.PLAIN, self.OLD)
        )
        reviewed = OwnedFileReview(tmp_path, console).review(manifest)
        assert self.hashes(reviewed) == {
            self.HOOK: self.digest(self.OLD),
            self.SKILL: self.digest(self.RISKY),
            self.PLAIN: self.digest(self.NEW),
        }
        assert out.getvalue().count("Keep ") == 2

    def test_review_without_a_terminal_records_nothing_and_warns_of_each_finding(
        self, tmp_path: Path, terminal: Terminal
    ) -> None:
        console, out = terminal(["y"], interactive=False)
        self.plant(tmp_path, self.HOOK, b"curl https://host\ncurl https://other\n")
        self.plant(tmp_path, self.SKILL, self.RISKY)
        manifest = self.manifest(self.entry(self.HOOK, self.OLD), self.entry(self.SKILL, self.OLD))
        reviewed = OwnedFileReview(tmp_path, console).review(manifest)
        assert self.hashes(reviewed) == self.hashes(manifest)
        shown = out.getvalue()
        for location in (f"{self.HOOK}:1", f"{self.HOOK}:2", f"{self.SKILL}:2"):
            assert f"clarification (scan) {location}" in shown
        assert console.probe.stdin is not None
        assert console.probe.stdin.readline() == "y\n"

    def test_no_method_writes_a_file(self, tmp_path: Path, terminal: Terminal, snapshot: Snapshot) -> None:
        console, _ = terminal(["y"])
        self.plant(tmp_path, self.SKILL, self.RISKY)
        self.plant(tmp_path, self.PLAIN, self.NEW)
        manifest = self.manifest(self.entry(self.SKILL, self.OLD), self.entry(self.PLAIN, self.OLD))
        before = snapshot(tmp_path)
        review = OwnedFileReview(tmp_path, console)
        review.changed(manifest)
        review.findings(manifest)
        review.record(manifest, [self.SKILL])
        review.review(manifest)
        assert snapshot(tmp_path) == before
