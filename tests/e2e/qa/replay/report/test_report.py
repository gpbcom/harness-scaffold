from __future__ import annotations

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.module.qa.bug.body.body import BugBody
from hscaffold.module.qa.bug.fingerprint.fingerprint import BugFingerprint
from hscaffold.module.qa.contract.contract import FleetContract


class TestReport:
    def test_the_replay_command_names_the_fingerprint(self) -> None:
        fingerprint = "bug-5c0d2f19a7e3b641"
        assert BugFingerprint().replay(fingerprint) == f"hscaffold qa replay {fingerprint}"

    def test_the_body_of_a_report_holds_its_replay_command(self) -> None:
        report = BugReport.model_validate(FleetContract(ContractName.BUG_REPORT).example())
        body = BugBody().body(report)
        section = body.split("## Replay", 1)[1]
        assert f"`hscaffold qa replay {report.fingerprint}`" in section
