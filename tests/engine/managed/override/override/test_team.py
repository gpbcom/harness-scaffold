from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.entry.text.text import TextEntry
from tests.engine.managed.override.override.helpers import TARGET, snapshot, write_override

OTHER = ".claude/agents/reviewer.md"
WINDOWS_TARGET = TARGET.replace("/", "\\")


class TestTeamOwnedOverride:
    def texts(self, entries: List[TextEntry]) -> Dict[str, str]:
        return {entry.key: entry.value for entry in entries}

    def team_folder(self, root: Path, *paths: str) -> OverrideFolder:
        return OverrideFolder(root, team_owned=list(paths))

    def test_the_team_owned_paths_are_read_with_forward_slashes(self, scope_root: Path) -> None:
        assert self.team_folder(scope_root, WINDOWS_TARGET, OTHER).team_owned == frozenset({TARGET, OTHER})

    def test_no_path_is_team_owned_by_default(self, override_folder: OverrideFolder) -> None:
        assert override_folder.team_owned == frozenset()

    def test_the_override_of_a_team_owned_file_is_refused(self, scope_root: Path) -> None:
        write_override(scope_root, TARGET, b"mine\n")
        before = snapshot(scope_root)
        with pytest.raises(SEOverrideInvalid) as raised:
            self.team_folder(scope_root, TARGET).read(TARGET)
        assert raised.value.cause == OverrideFolder.TEAM_OWNED_CAUSE.format(path=TARGET)
        assert raised.value.action == OverrideFolder.TEAM_OWNED_ACTION.format(path=TARGET)
        assert snapshot(scope_root) == before

    def test_the_refusal_names_the_file_and_tells_to_edit_it(self) -> None:
        assert OverrideFolder.TEAM_OWNED_CAUSE == "The override of {path} targets a team-owned file."
        assert OverrideFolder.TEAM_OWNED_ACTION == (
            "The team edits its own file directly: move the change into {path} and remove the override."
        )

    @pytest.mark.parametrize(
        ("team_owned", "target"),
        [
            pytest.param(WINDOWS_TARGET, TARGET, id="backslash-team-owned"),
            pytest.param(TARGET, WINDOWS_TARGET, id="backslash-target"),
        ],
    )
    def test_a_backslash_path_is_the_same_team_owned_file(self, scope_root: Path, team_owned: str, target: str) -> None:
        write_override(scope_root, TARGET, b"mine\n")
        with pytest.raises(SEOverrideInvalid):
            self.team_folder(scope_root, team_owned).read(target)

    def test_the_refusal_is_logged_as_an_error(self, scope_root: Path, caplog: pytest.LogCaptureFixture) -> None:
        write_override(scope_root, TARGET, b"mine\n")
        with caplog.at_level(logging.ERROR), pytest.raises(SEOverrideInvalid):
            self.team_folder(scope_root, TARGET).read(TARGET)
        assert any(TARGET in r.getMessage() for r in caplog.records if r.levelno == logging.ERROR)

    def test_a_team_owned_file_without_an_override_reads_as_none(self, scope_root: Path) -> None:
        assert self.team_folder(scope_root, TARGET).read(TARGET) is None

    def test_the_override_of_another_file_is_still_read(self, scope_root: Path) -> None:
        write_override(scope_root, OTHER, b"theirs\n")
        override = self.team_folder(scope_root, TARGET).read(OTHER)
        assert override is not None
        assert override.content == "theirs\n"

    def test_refused_lists_the_overridden_team_owned_targets_sorted(self, scope_root: Path) -> None:
        write_override(scope_root, OTHER, b"b\n")
        write_override(scope_root, TARGET, b"a\n")
        write_override(scope_root, "free.md", b"c\n")
        folder = self.team_folder(scope_root, OTHER, TARGET, "no-override.md")
        assert folder.refused() == [TARGET, OTHER]

    def test_nothing_is_refused_without_team_owned_files(
        self, scope_root: Path, override_folder: OverrideFolder
    ) -> None:
        write_override(scope_root, TARGET, b"a\n")
        assert override_folder.refused() == []

    def test_a_team_owned_target_is_no_orphan(self, scope_root: Path) -> None:
        write_override(scope_root, TARGET, b"a\n")
        write_override(scope_root, "gone/old.md", b"old\n")
        folder = self.team_folder(scope_root, TARGET)
        assert folder.orphans([]) == ["gone/old.md"]

    def test_a_generation_skips_the_override_of_a_team_owned_file(self, scope_root: Path) -> None:
        write_override(scope_root, TARGET, b"mine\n")
        before = snapshot(scope_root)
        report = self.team_folder(scope_root, TARGET).merge_all({TARGET: "plain\n", "other.md": "other\n"})
        assert self.texts(report.skipped) == {TARGET: OverrideFolder.TEAM_OWNED_CAUSE.format(path=TARGET)}
        assert self.texts(report.merged) == {"other.md": "other\n"}
        assert report.applied == []
        assert report.orphans == []
        assert snapshot(scope_root) == before
