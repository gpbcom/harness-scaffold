from __future__ import annotations

from typing import List, Optional, Sequence

import pytest

from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.enums import ReleaseDefinitionState, ReleaseStepKind
from hscaffold.model.module.board.release.definition.status.status import ReleaseStatus
from hscaffold.module.board.release.definition.choice.choice import ReleaseChoice
from hscaffold.module.board.release.exception import SEReleaseNotReached, SEReleaseOutOfOrder


class TestReleaseChoice:
    def _definition(self, version: str = "1.0.0", artefacts: Sequence[str] = ()) -> ReleaseDefinition:
        return ReleaseDefinition(
            version=version,
            name="Alpha",
            step_kind=ReleaseStepKind.PHASE,
            step=["P1"],
            artefacts=list(artefacts),
            line=5,
        )

    def _statuses(self, *states: str) -> List[ReleaseStatus]:
        return [
            ReleaseStatus(
                definition=self._definition(f"{major}.0.0"),
                state=ReleaseDefinitionState(state),
                left=["T2.01", "T2.02"] if state == "pending" else [],
            )
            for major, state in enumerate(states, start=1)
        ]

    @pytest.mark.parametrize(
        ("states", "expected"),
        [
            (["reached", "pending"], 0),
            (["released", "reached", "reached"], 1),
            (["pending", "reached"], 1),
            (["failed", "reached"], 1),
        ],
    )
    def test_with_no_version_the_first_reached_release_is_taken(self, states: List[str], expected: int) -> None:
        statuses = self._statuses(*states)

        assert ReleaseChoice().choose(statuses, None) == statuses[expected]

    @pytest.mark.parametrize("states", [[], ["pending", "pending"], ["released", "pending"]])
    def test_with_no_version_nothing_is_taken_when_none_is_reached(self, states: List[str]) -> None:
        assert ReleaseChoice().choose(self._statuses(*states), None) is None

    @pytest.mark.parametrize("states", [[], ["pending"], ["reached"]])
    def test_a_version_no_definition_has_is_a_release_by_hand(self, states: List[str]) -> None:
        assert ReleaseChoice().choose(self._statuses(*states), "9.9.9") is None

    def test_a_pending_release_is_refused_with_the_tickets_left(self) -> None:
        with pytest.raises(SEReleaseNotReached) as caught:
            ReleaseChoice().choose(self._statuses("pending"), "1.0.0")

        assert "T2.01, T2.02" in str(caught.value)

    @pytest.mark.parametrize("first", ["reached", "failed"])
    @pytest.mark.parametrize("second", ["reached", "failed"])
    def test_the_second_of_two_reached_releases_waits_for_the_first(self, first: str, second: str) -> None:
        with pytest.raises(SEReleaseOutOfOrder) as caught:
            ReleaseChoice().choose(self._statuses(first, second), "2.0.0")

        assert "1.0.0" in str(caught.value)

    @pytest.mark.parametrize(
        ("states", "wanted"),
        [
            (["reached", "reached"], "1.0.0"),
            (["failed"], "1.0.0"),
            (["released", "reached"], "2.0.0"),
            (["pending", "reached"], "2.0.0"),
            (["reached", "released"], "2.0.0"),
            (["released"], "1.0.0"),
        ],
    )
    def test_the_release_asked_for_is_returned(self, states: List[str], wanted: str) -> None:
        statuses = self._statuses(*states)

        chosen = ReleaseChoice().choose(statuses, wanted)

        assert chosen is not None
        assert chosen == next(status for status in statuses if status.definition.version == wanted)

    @pytest.mark.parametrize(
        ("artefacts", "expected"),
        [
            ([], None),
            (["all"], None),
            (["none"], []),
            (["pypi-package"], ["pypi-package"]),
            (["pypi-package", "binaries"], ["pypi-package", "binaries"]),
            (["binaries", "pypi-package"], ["binaries", "pypi-package"]),
        ],
    )
    def test_the_artefact_names_of_a_definition(self, artefacts: List[str], expected: Optional[List[str]]) -> None:
        assert ReleaseChoice().artefact_names(self._definition(artefacts=artefacts)) == expected

    def test_a_release_with_no_definition_has_no_artefact_names(self) -> None:
        assert ReleaseChoice().artefact_names(None) is None
