from __future__ import annotations

from typing import List, Optional

import pytest

from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.release.artefact.record.record import ReleaseArtefactRecord
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.enums import ReleaseStepKind
from hscaffold.module.board.release.document.note.note import ReleaseNote


class TestReleaseNote:
    SHA_FIRST = "a" * 64
    SHA_SECOND = "b" * 64

    def _artefact(
        self,
        name: str,
        file: str,
        sha256: str,
        kind: ArtefactKind = ArtefactKind.PACKAGE,
        publish_to: Optional[str] = None,
        address: Optional[str] = None,
    ) -> ReleaseArtefactRecord:
        return ReleaseArtefactRecord(
            name=name, kind=kind, file=file, sha256=sha256, publish_to=publish_to, address=address
        )

    def _records(self) -> List[ReleaseArtefactRecord]:
        return [
            self._artefact("wheel", "dist/demo.whl", self.SHA_SECOND, publish_to="pypi"),
            self._artefact("binaries", "dist/demo", self.SHA_FIRST, kind=ArtefactKind.BINARY),
        ]

    def _definition(self, step_kind: ReleaseStepKind, step: List[str]) -> ReleaseDefinition:
        return ReleaseDefinition(version="1.2.0", name="Board", step_kind=step_kind, step=step, line=5)

    def test_the_heading_of_a_release_with_no_definition_is_empty(self) -> None:
        assert ReleaseNote().heading(None) == ""

    @pytest.mark.parametrize(
        ("step_kind", "step", "expected"),
        [
            (ReleaseStepKind.PHASE, ["P1"], "Board, reached when P1 is done."),
            (ReleaseStepKind.EPIC, ["E1.2"], "Board, reached when E1.2 is done."),
            (ReleaseStepKind.TICKETS, ["T1.02", "T1.01"], "Board, reached when T1.02, T1.01 is done."),
        ],
    )
    def test_the_heading_names_the_release_and_its_step(
        self, step_kind: ReleaseStepKind, step: List[str], expected: str
    ) -> None:
        assert ReleaseNote().heading(self._definition(step_kind, step)) == expected

    def test_the_tickets_are_listed_one_per_line_in_the_order_given(self) -> None:
        tickets = [
            BoardRecord(roadmap_id="T1.02", kind=BoardItemKind.TICKET, title="Add the cache"),
            BoardRecord(roadmap_id="T1.01", kind=BoardItemKind.TICKET, title="Add the board"),
        ]

        assert ReleaseNote().tickets(tickets) == "- T1.02 Add the cache\n- T1.01 Add the board"

    def test_no_ticket_is_said(self) -> None:
        assert ReleaseNote().tickets([]) == "No ticket."

    def test_the_artefacts_are_listed_one_per_line_sorted_by_file(self) -> None:
        assert ReleaseNote().artefacts(self._records()) == (
            f"- binaries (binary): dist/demo, SHA-256 {self.SHA_FIRST}, attached to the host's release\n"
            f"- wheel (package): dist/demo.whl, SHA-256 {self.SHA_SECOND}, pypi"
        )

    @pytest.mark.parametrize(
        ("publish_to", "address", "target"),
        [
            ("pypi", "https://example.com/demo.whl", "https://example.com/demo.whl"),
            (None, "https://example.com/demo.whl", "https://example.com/demo.whl"),
            ("pypi", None, "pypi"),
            (None, None, ReleaseNote.ATTACHED_ONLY),
        ],
    )
    def test_the_line_of_an_artefact_ends_with_its_address_then_its_target(
        self, publish_to: Optional[str], address: Optional[str], target: str
    ) -> None:
        record = self._artefact("wheel", "dist/demo.whl", self.SHA_FIRST, publish_to=publish_to, address=address)

        assert ReleaseNote().artefacts([record]) == (
            f"- wheel (package): dist/demo.whl, SHA-256 {self.SHA_FIRST}, {target}"
        )

    def test_no_artefact_is_said(self) -> None:
        assert ReleaseNote.NO_ARTEFACT == "No artefact was built."
        assert ReleaseNote().artefacts([]) == ReleaseNote.NO_ARTEFACT

    def test_the_target_of_an_artefact_published_nowhere_is_the_release_of_the_host(self) -> None:
        assert ReleaseNote.ATTACHED_ONLY == "attached to the host's release"

    def test_the_artefact_list_is_a_table_sorted_by_file(self) -> None:
        assert ReleaseNote().artefact_list("1.2.0", self._records()) == (
            "# Artefacts of v1.2.0\n"
            "\n"
            "| Name | Kind | File | SHA-256 | Published to |\n"
            "| --- | --- | --- | --- | --- |\n"
            f"| binaries | binary | dist/demo | {self.SHA_FIRST} | attached to the host's release |\n"
            f"| wheel | package | dist/demo.whl | {self.SHA_SECOND} | pypi |\n"
        )

    def test_the_last_cell_of_the_table_is_the_target_and_never_the_address(self) -> None:
        record = self._artefact("wheel", "dist/demo.whl", self.SHA_FIRST, address="https://example.com/demo.whl")

        text = ReleaseNote().artefact_list("1.2.0", [record])

        assert text.splitlines()[-1] == (
            f"| wheel | package | dist/demo.whl | {self.SHA_FIRST} | {ReleaseNote.ATTACHED_ONLY} |"
        )
        assert "https://example.com/demo.whl" not in text

    def test_the_artefact_list_of_a_release_with_no_artefact_says_so(self) -> None:
        assert ReleaseNote().artefact_list("1.2.0", []) == (f"# Artefacts of v1.2.0\n\n{ReleaseNote.NO_ARTEFACT}\n")
