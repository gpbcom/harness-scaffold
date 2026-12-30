from __future__ import annotations

from typing import List

import pytest

from hscaffold.model.core.config.release.artefact.config import ReleaseArtefactConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.release.change.change import ReleaseChange
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.enums import ReleaseStepKind
from hscaffold.module.board.release.summary.summary import ReleaseSummary


class TestReleaseSummary:
    def _definition(self, step_kind: ReleaseStepKind, step: List[str]) -> ReleaseDefinition:
        return ReleaseDefinition(version="1.0.0", name="First public release", step_kind=step_kind, step=step, line=3)

    def _ticket(self, roadmap_id: str, title: str) -> BoardRecord:
        return BoardRecord(roadmap_id=roadmap_id, kind=BoardItemKind.TICKET, title=title)

    def _package(self) -> ReleaseArtefactConfig:
        return ReleaseArtefactConfig.model_validate(
            {"name": "library", "kind": "package", "pack": "python", "publish-to": "https://pypi.example.org/legacy/"}
        )

    def _archive(self) -> ReleaseArtefactConfig:
        return ReleaseArtefactConfig(name="docs", kind=ArtefactKind.ARCHIVE, paths=["docs"])

    def _step(self, name: str, *arguments: str) -> CiStep:
        return CiStep(name=name, arguments=list(arguments))

    def test_a_definition_lists_its_tickets_the_numbered_changes_and_each_artefact(self) -> None:
        lines = ReleaseSummary().lines(
            "1.0.0",
            self._definition(ReleaseStepKind.PHASE, ["P3"]),
            [self._ticket("T3.01", "Read the releases page"), self._ticket("T3.02", "Build the artefacts")],
            [
                ReleaseChange(number=12, title="Fix the login"),
                ReleaseChange(title="A commit without a pull request"),
                ReleaseChange(number=13, title="Add the archive kind"),
            ],
            [self._package(), self._archive()],
        )

        assert lines == [
            "Release 1.0.0: First public release, reached when P3 is done.",
            "  T3.01 Read the releases page",
            "  T3.02 Build the artefacts",
            "  #12 Fix the login",
            "  #13 Add the archive kind",
            "  library (package): https://pypi.example.org/legacy/",
            "  docs (archive): attached to the host's release",
        ]

    def test_a_step_of_several_tickets_joins_their_ids_with_commas(self) -> None:
        lines = ReleaseSummary().lines(
            "1.0.0", self._definition(ReleaseStepKind.TICKETS, ["T3.01", "T3.02"]), [], [], []
        )

        assert lines == [
            "Release 1.0.0: First public release, reached when T3.01, T3.02 is done.",
            "No artefact is built.",
        ]

    def test_without_a_definition_there_is_no_version_line(self) -> None:
        lines = ReleaseSummary().lines(
            "1.2.0", None, [], [ReleaseChange(number=12, title="Fix the login")], [self._archive()]
        )

        assert lines == ["  #12 Fix the login", "  docs (archive): attached to the host's release"]

    @pytest.mark.parametrize(
        "changes",
        [[], [ReleaseChange(title="A commit without a pull request")]],
        ids=["no-change", "no-numbered-change"],
    )
    def test_no_artefact_is_said_in_one_line(self, changes: List[ReleaseChange]) -> None:
        lines = ReleaseSummary().lines("1.2.0", None, [], changes, [])

        assert lines == ["No artefact is built."]

    def test_a_dry_run_puts_each_command_under_its_artefact_and_the_others_under_version(self) -> None:
        lines = ReleaseSummary().lines(
            "1.0.0",
            None,
            [],
            [],
            [self._package(), self._archive()],
            [
                self._step("write-version", "uv", "version", "1.0.0"),
                self._step("build-library", "uv", "build", "--out-dir", "dist/release notes"),
                self._step("build-docs", "tar", "-czf", "docs.tar.gz", "docs"),
                self._step("lock-versions", "uv", "lock"),
                self._step("publish-library", "uv", "publish"),
            ],
        )

        assert lines == [
            "  library (package): https://pypi.example.org/legacy/",
            "    build-library: uv build --out-dir 'dist/release notes'",
            "    publish-library: uv publish",
            "  docs (archive): attached to the host's release",
            "    build-docs: tar -czf docs.tar.gz docs",
            "  version",
            "    write-version: uv version 1.0.0",
            "    lock-versions: uv lock",
        ]

    def test_a_dry_run_without_an_artefact_still_lists_the_version_steps(self) -> None:
        lines = ReleaseSummary().lines(
            "1.0.0", None, [], [], [], [self._step("write-version", "uv", "version", "1.0.0")]
        )

        assert lines == ["No artefact is built.", "  version", "    write-version: uv version 1.0.0"]
