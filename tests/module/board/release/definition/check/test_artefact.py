from __future__ import annotations

from typing import List

import pytest

from tests.module.board.release.definition.check.helpers import a_check, a_row, findings_of


class TestReleaseArtefactCheck:
    @pytest.mark.parametrize("artefacts", ["", "all", "none", "pypi-package", "pypi-package, binaries"])
    def test_declared_artefacts_give_no_finding(self, artefacts: str) -> None:
        assert findings_of([a_row(artefacts=artefacts)]) == []

    def test_an_undeclared_artefact_is_named_with_its_row(self) -> None:
        findings = findings_of([a_row(line=4, artefacts="pypi-package, docker-image")])

        assert [finding.line for finding in findings] == [4]
        assert "1.0.0" in findings[0].message
        assert "docker-image" in findings[0].message
        assert "release.artefacts" in findings[0].message

    @pytest.mark.parametrize(("artefacts", "refused"), [("none, pypi-package", "none"), ("all, binaries", "all")])
    def test_all_or_none_among_other_names_is_refused(self, artefacts: str, refused: str) -> None:
        findings = findings_of([a_row(artefacts=artefacts)])

        assert len(findings) == 1
        assert f"artefact {refused} " in findings[0].message
        assert "release.artefacts" in findings[0].message

    def test_a_name_is_refused_when_nothing_is_declared(self) -> None:
        findings = findings_of([a_row(artefacts="binaries")], artefacts=[])

        assert len(findings) == 1
        assert "binaries" in findings[0].message

    @pytest.mark.parametrize(
        ("cell", "expected"),
        [
            ("", []),
            ("all", ["all"]),
            ("none", ["none"]),
            ("pypi-package,  binaries", ["pypi-package", "binaries"]),
        ],
    )
    def test_the_definition_holds_the_artefacts_of_the_cell(self, cell: str, expected: List[str]) -> None:
        definitions = a_check().definitions([a_row(artefacts=cell)])

        assert definitions[0].artefacts == expected
