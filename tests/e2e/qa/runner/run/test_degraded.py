from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.model.module.qa.runner.enums import RunStatus
from hscaffold.model.module.qa.verdict.exception import SERunVerdictDegradedPass
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from tests.e2e.qa.runner.run.helpers import a_run, execute


class TestDegradedRun:
    def test_a_run_without_a_contract_is_degraded_and_cannot_pass(self, tmp_path: Path) -> None:
        run = execute(a_run(tmp_path, contract=None))
        assert run.record is not None
        assert run.record.degraded is True
        assert run.record.status is RunStatus.COMPLETED
        with pytest.raises(SERunVerdictDegradedPass):
            RunVerdict.model_validate(
                {
                    "run-id": run.record.run_id,
                    "run-key": run.record.run_key,
                    "script-results": [],
                    "persona-verdicts": {"buyer": "usable"},
                    "release-status": "pass",
                    "degraded": True,
                    "counts": {},
                    "coverage": {"covered": 1, "delivered": 1},
                }
            )

    def test_a_run_with_a_contract_is_not_degraded(self, tmp_path: Path) -> None:
        run = execute(a_run(tmp_path, contract="http://127.0.0.1:9/contract"))
        assert run.record is not None
        assert run.record.degraded is False
