from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.spec.check.structure.page.flowchart import SpecFlowchartCheck
from hscaffold.module.spec.tree.tree import SpecTree

FENCE = "```"
FLOW_MESSAGE = (
    'No mermaid flowchart under "## Flowchart". '
    'Every use case and every flow needs one, starting "flowchart TD" or "flowchart LR".'
)
SEQUENCE_MESSAGE = 'No mermaid sequenceDiagram under "## Sequence diagram". Every use case and every flow needs one.'
UC = "uc-f4-01-create.md"


def _tree(folder: Path, pages: Dict[str, str]) -> SpecTree:
    for name, text in pages.items():
        (folder / name).write_text(text, encoding="utf-8")
    tree = SpecTree(folder)
    for path in tree.paths():
        tree.add(path)
    return tree


def _check(folder: Path, pages: Dict[str, str]) -> List[SpecFinding]:
    return SpecFlowchartCheck().check(_tree(folder, pages))


def _finding(page: str, line: int, message: str) -> SpecFinding:
    return SpecFinding(page=page, line=line, check=SpecCheckName.FLOWCHARTS, message=message)


def _block(*lines: str) -> str:
    return "\n".join([f"{FENCE}mermaid", *lines, FENCE]) + "\n"


def _page(flowchart: str, sequence: str) -> str:
    return f"# Title\n\n## Flowchart\n\n{flowchart}\n## Sequence diagram\n\n{sequence}"


GOOD_FLOW = _block("flowchart TD", "  a --> b")
GOOD_SEQUENCE = _block("sequenceDiagram", "  A->>B: call")


class TestSpecFlowchartCheck:
    def test_the_check_is_named_flowcharts_and_judges_use_cases_and_flows(self) -> None:
        assert SpecFlowchartCheck.NAME == SpecCheckName.FLOWCHARTS
        assert SpecFlowchartCheck.KINDS == ("uc", "fl")

    @pytest.mark.parametrize("name", [UC, "fl-f4-01-specify.md"])
    def test_a_clean_use_case_and_a_clean_flow_pass(self, tmp_path: Path, name: str) -> None:
        assert _check(tmp_path, {name: _page(GOOD_FLOW, GOOD_SEQUENCE)}) == []

    def test_a_left_to_right_flowchart_is_accepted(self, tmp_path: Path) -> None:
        assert _check(tmp_path, {UC: _page(_block("flowchart LR", "  a --> b"), GOOD_SEQUENCE)}) == []

    def test_a_flowchart_reading_none_is_refused_at_its_heading(self, tmp_path: Path) -> None:
        assert _check(tmp_path, {UC: _page("None\n", GOOD_SEQUENCE)}) == [_finding(UC, 3, FLOW_MESSAGE)]

    def test_a_missing_sequence_diagram_is_refused_at_its_heading(self, tmp_path: Path) -> None:
        text = f"# Title\n\n## Flowchart\n\n{GOOD_FLOW}\n## Sequence diagram\n\nNone\n"
        assert _check(tmp_path, {UC: text}) == [_finding(UC, 10, SEQUENCE_MESSAGE)]

    def test_a_flow_with_only_a_flowchart_has_no_sequence_diagram(self, tmp_path: Path) -> None:
        text = f"# Title\n\n## Flowchart\n\n{GOOD_FLOW}\n## Sequence diagram\n\nText.\n"
        assert _check(tmp_path, {"fl-f4-01-x.md": text}) == [_finding("fl-f4-01-x.md", 10, SEQUENCE_MESSAGE)]

    @pytest.mark.parametrize(
        "flowchart",
        [
            _block(),
            _block("flowchart TD"),
            _block("graph TD", "  a --> b"),
            _block("flowchart TB", "  a --> b"),
            _block("%% only a comment"),
        ],
        ids=["empty-block", "keyword-only", "graph-td", "flowchart-tb", "only-comment"],
    )
    def test_a_flowchart_block_that_is_not_one_is_refused(self, tmp_path: Path, flowchart: str) -> None:
        assert _check(tmp_path, {UC: _page(flowchart, GOOD_SEQUENCE)}) == [_finding(UC, 3, FLOW_MESSAGE)]

    @pytest.mark.parametrize(
        "sequence",
        [_block(), _block("sequenceDiagram"), _block("flowchart TD", "  a --> b")],
        ids=["empty-block", "keyword-only", "wrong-keyword"],
    )
    def test_a_sequence_block_that_is_not_one_is_refused(self, tmp_path: Path, sequence: str) -> None:
        assert _check(tmp_path, {UC: _page(GOOD_FLOW, sequence)}) == [_finding(UC, 10, SEQUENCE_MESSAGE)]

    def test_both_diagrams_absent_give_two_findings_in_line_order(self, tmp_path: Path) -> None:
        findings = _check(tmp_path, {UC: _page("None\n", "None\n")})
        assert findings == [_finding(UC, 3, FLOW_MESSAGE), _finding(UC, 7, SEQUENCE_MESSAGE)]

    def test_a_section_with_no_heading_is_reported_at_the_title(self, tmp_path: Path) -> None:
        assert _check(tmp_path, {UC: "# Title\n\nText.\n"}) == [
            _finding(UC, 1, FLOW_MESSAGE),
            _finding(UC, 1, SEQUENCE_MESSAGE),
        ]

    def test_a_business_rule_with_no_diagram_is_fine(self, tmp_path: Path) -> None:
        assert _check(tmp_path, {"br-f4-01-rule.md": "# Title\n\n## Statement\n\nText.\n"}) == []
