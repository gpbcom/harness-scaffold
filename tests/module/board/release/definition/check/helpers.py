from __future__ import annotations

from typing import List, Optional, Sequence, Tuple

from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.release.definition.row.row import ReleaseRow
from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.board.release.definition.check.check import ReleaseDefinitionCheck
from hscaffold.module.board.release.definition.step.step import ReleaseSteps

PAGE = "00-vision/roadmap/releases.md"
ARTEFACTS: Tuple[str, ...] = ("pypi-package", "binaries")
TAGS: Tuple[str, ...] = ("v0.9.0",)
UNTIL_FIXED = "The page defines no release until it is fixed."

# Each entry is the ID and its parent; the records of a phase are deliberately not in ticket order.
ROADMAP: Tuple[Tuple[str, Optional[str]], ...] = (
    ("P1", None),
    ("E1.1", "P1"),
    ("T1.02", "E1.1"),
    ("T1.01", "E1.1"),
    ("E1.2", "P1"),
    ("T1.03", "E1.2"),
    ("P2", None),
    ("E2.1", "P2"),
    ("T2.01", "E2.1"),
    ("T2.02", "E2.1"),
    ("P3", None),
    ("E3.1", "P3"),
    ("T3.01", "E3.1"),
)
KINDS = {"P": BoardItemKind.PHASE, "E": BoardItemKind.EPIC, "T": BoardItemKind.TICKET}


def a_record(roadmap_id: str, parent: Optional[str]) -> BoardRecord:
    return BoardRecord(roadmap_id=roadmap_id, kind=KINDS[roadmap_id[0]], title=f"Item {roadmap_id}", parent=parent)


def sample_records() -> List[BoardRecord]:
    return [a_record(roadmap_id, parent) for roadmap_id, parent in ROADMAP]


def a_row(
    line: int = 3,
    version: str = "1.0.0",
    name: str = "First public release",
    reached_when: str = "P1",
    artefacts: str = "",
) -> ReleaseRow:
    return ReleaseRow(line=line, version=version, name=name, reached_when=reached_when, artefacts=artefacts)


def a_check(artefacts: Sequence[str] = ARTEFACTS, tags: Sequence[str] = TAGS) -> ReleaseDefinitionCheck:
    return ReleaseDefinitionCheck(ReleaseSteps(sample_records()), artefacts, tags)


def findings_of(
    rows: Optional[Sequence[ReleaseRow]], artefacts: Sequence[str] = ARTEFACTS, tags: Sequence[str] = TAGS
) -> List[SpecFinding]:
    findings = a_check(artefacts, tags).findings(PAGE, rows)
    for finding in findings:
        assert finding.page == PAGE
        assert finding.check == SpecCheckName.RELEASES
        assert finding.message.endswith(f" {UNTIL_FIXED}")
    return findings
