from __future__ import annotations

import asyncio
from typing import Callable, Dict

import pytest
from pydantic import JsonValue

from hscaffold.model.module.qa.bug.filing.enums import FilingStatus
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.module.qa.bug.filing.filing import BugFiling
from hscaffold.module.qa.bug.fingerprint.fingerprint import BugFingerprint
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.bug.sink.tool.tool import ToolBugSink
from tests.module.qa.bug.stand_in_tool import StandInTool


class TestItem:
    def test_a_bug_without_a_specification_is_refused_and_never_filed(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        ledger: BugLedger,
    ) -> None:
        tool = StandInTool()
        bug = make_finding("closed order accepts a line", spec_refs=[])
        summary = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file([bug]))
        assert summary.unclassified == [f"{bug['fingerprint']}: SEBugReportNoSpecRefs"]
        assert tool.filed == []
        assert ledger.read(str(bug["fingerprint"])) is None

    def test_a_bug_that_cites_an_unknown_id_is_unclassified(
        self, filing: Callable[..., BugFiling], make_finding: Callable[..., Dict[str, JsonValue]]
    ) -> None:
        tool = StandInTool()
        unknown = make_finding("closed order accepts a line", spec_refs=["UC-ZZ-99"])
        known = make_finding("closed order loses a line", spec_refs=["UC-A1-04"])
        summary = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0), known_ids=["UC-A1-04"]).file([unknown, known]))
        assert summary.unclassified == [f"{unknown['fingerprint']}: SEBugReportUnknownSpecRef"]
        assert [item[3] for item in tool.filed] == [str(known["fingerprint"])]

    def test_a_finding_without_a_fingerprint_is_listed_by_its_index(self, filing: Callable[..., BugFiling]) -> None:
        summary = asyncio.run(filing(ToolBugSink(StandInTool(), delay_s=0.0)).file([{"kind": "bug"}]))
        assert len(summary.unclassified) == 1
        assert summary.unclassified[0].startswith("#0: ")

    @pytest.mark.parametrize("kind", [FindingKind.TEST_DEFECT, FindingKind.NOT_YET_DELIVERED])
    def test_a_finding_that_is_no_defect_of_the_product_is_never_filed(
        self,
        filing: Callable[..., BugFiling],
        make_finding: Callable[..., Dict[str, JsonValue]],
        ledger: BugLedger,
        kind: FindingKind,
    ) -> None:
        tool = StandInTool()
        finding = make_finding("closed order accepts a line", kind=kind)
        summary = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file([finding]))
        assert [entry.status for entry in summary.entries] == [FilingStatus.NOT_FILED]
        assert tool.filed == []
        assert ledger.read(str(finding["fingerprint"])) is None

    def test_a_filed_item_carries_its_replay_command_and_fingerprint_label(
        self, filing: Callable[..., BugFiling], make_finding: Callable[..., Dict[str, JsonValue]]
    ) -> None:
        tool = StandInTool()
        bug = make_finding("closed order accepts a line")
        fingerprint = str(bug["fingerprint"])
        summary = asyncio.run(filing(ToolBugSink(tool, delay_s=0.0)).file([bug]))
        replay = BugFingerprint().replay(fingerprint)
        _, body, labels, _, _ = tool.filed[0]
        entry = summary.entries[0]
        assert replay == f"hscaffold qa replay {fingerprint}"
        assert replay in body
        assert f"qa-fp-{fingerprint}" in labels
        assert entry.replay == replay
        assert entry.status == FilingStatus.FILED
        assert entry.spec_ref == "UC-A1-04"
        assert entry.remote == "PROJ-1"
