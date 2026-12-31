from __future__ import annotations

import asyncio

from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from tests.module.lifecycle.doctor.helpers import a_doctor

REPLACEMENT = "A rate-limited run ends as a failed run, and no hold is reported from the tool."


def _rate_limit_lack() -> Lack:
    """Return the one rate-limit lack that the real Claude Code adapter lists."""
    found = [lack for lack in ClaudeCodeAdapter().lacks() if lack.capability == AdapterCapability.RATE_LIMIT_ANSWER]
    assert len(found) == 1
    return found[0]


class TestDoctorRateLimitLack:
    def test_the_lack_is_one_warning_of_the_adapter_with_its_message(self, healthy: ScopeRoots) -> None:
        lack = _rate_limit_lack()
        diagnostic = asyncio.run(a_doctor(healthy, lacks=[lack])[0].diagnose())
        warnings = [check for check in diagnostic.checks if check.status == CheckStatus.WARN]
        assert [(check.section, check.subject, check.detail) for check in warnings] == [
            (CheckSection.PROJECT_SCOPE, "claude-code", lack.message)
        ]

    def test_the_message_of_the_lack_ends_with_what_replaces_it(self) -> None:
        lack = _rate_limit_lack()
        assert lack.replacement == REPLACEMENT
        assert lack.message.endswith(lack.replacement)

    def test_the_printed_report_says_the_lack_and_its_replacement(self, healthy: ScopeRoots) -> None:
        lack = _rate_limit_lack()
        doctor, probe = a_doctor(healthy, lacks=[lack])
        assert asyncio.run(doctor.doctor()) == ExitCode.SUCCESS
        assert lack.message in probe.output.getvalue()
