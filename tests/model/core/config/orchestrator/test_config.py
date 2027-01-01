from __future__ import annotations

# Standard library imports
import json
from typing import Dict, List, Optional, Tuple, Type

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigInvalidSection,
    SEHarnessConfigUnknownKey,
)
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.core.config.orchestrator.exception import (
    SEInvalidOrchestratorConfigException,
    SEOrchestratorConfigInvalidCiRoles,
    SEOrchestratorConfigInvalidCredit,
    SEOrchestratorConfigInvalidHandBackWait,
    SEOrchestratorConfigInvalidMaxAgents,
    SEOrchestratorConfigInvalidMaxCpuPercent,
    SEOrchestratorConfigInvalidMaxMemoryPercent,
    SEOrchestratorConfigInvalidReportInterval,
    SEOrchestratorConfigInvalidRouting,
    SEOrchestratorConfigInvalidStallAfter,
    SEOrchestratorConfigInvalidThrottle,
    SEOrchestratorConfigInvalidWorkflow,
)
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.core.entry.listing.listing import ListEntry
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.engine.orchestrator.limit.credit.budget.exception import (
    SECreditBudgetInvalidRequestsPerMinute,
)
from hscaffold.model.engine.orchestrator.limit.credit.policy.exception import SECreditPolicyInvalidBudgets
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy


class TestOrchestratorConfig:
    SECTION_YAML = """
max-agents: 4
ci-roles:
  reviewer:
  - Read
  author:
  - Edit
  - Bash(git status)
routing:
  reviewer: codex
  implementer: claude-code
"""

    def test_defaults(self) -> None:
        config = OrchestratorConfig()
        assert config.max_agents == 8
        assert config.max_cpu_percent == 85
        assert config.max_memory_percent == 80
        assert config.report_interval_s == 120
        assert config.ci_roles is None
        assert config.routing is None
        assert config.credit is None
        assert OrchestratorConfig.SECTION == "orchestrator"

    def test_full_valid_construction(self) -> None:
        config = OrchestratorConfig.model_validate(
            {
                "max-agents": 3,
                "max-cpu-percent": 50,
                "max-memory-percent": 60,
                "report-interval-s": 30,
                "ci-roles": {"worker": ["Read"]},
                "credit": {"budgets": {"claude": {"requests-per-minute": 10, "tokens-per-minute": 1000}}},
            }
        )
        assert config.max_agents == 3
        assert config.max_cpu_percent == 50
        assert config.max_memory_percent == 60
        assert config.report_interval_s == 30
        assert config.ci_roles == [ListEntry(key="worker", values=["Read"])]
        assert config.credit is not None
        budget = config.credit.budget_for("claude")
        assert budget is not None
        assert (budget.requests_per_minute, budget.tokens_per_minute) == (10, 1000)

    def test_none_becomes_the_default(self) -> None:
        config = OrchestratorConfig.model_validate(
            {
                "max-agents": None,
                "max-cpu-percent": None,
                "max-memory-percent": None,
                "report-interval-s": None,
                "ci-roles": None,
                "credit": None,
            }
        )
        assert config == OrchestratorConfig()

    @pytest.mark.parametrize(
        ("key", "value", "error"),
        [
            ("max-agents", 0, SEOrchestratorConfigInvalidMaxAgents),
            ("max-agents", True, SEOrchestratorConfigInvalidMaxAgents),
            ("max-agents", 2.5, SEOrchestratorConfigInvalidMaxAgents),
            ("max-agents", "4", SEOrchestratorConfigInvalidMaxAgents),
            ("max-cpu-percent", 0, SEOrchestratorConfigInvalidMaxCpuPercent),
            ("max-cpu-percent", 101, SEOrchestratorConfigInvalidMaxCpuPercent),
            ("max-cpu-percent", True, SEOrchestratorConfigInvalidMaxCpuPercent),
            ("max-cpu-percent", 85.5, SEOrchestratorConfigInvalidMaxCpuPercent),
            ("max-cpu-percent", "85", SEOrchestratorConfigInvalidMaxCpuPercent),
            ("max-memory-percent", 0, SEOrchestratorConfigInvalidMaxMemoryPercent),
            ("max-memory-percent", 101, SEOrchestratorConfigInvalidMaxMemoryPercent),
            ("max-memory-percent", False, SEOrchestratorConfigInvalidMaxMemoryPercent),
            ("max-memory-percent", 80.5, SEOrchestratorConfigInvalidMaxMemoryPercent),
            ("max-memory-percent", "80", SEOrchestratorConfigInvalidMaxMemoryPercent),
            ("report-interval-s", 0, SEOrchestratorConfigInvalidReportInterval),
            ("report-interval-s", True, SEOrchestratorConfigInvalidReportInterval),
            ("report-interval-s", 1.5, SEOrchestratorConfigInvalidReportInterval),
            ("report-interval-s", "120", SEOrchestratorConfigInvalidReportInterval),
            ("ci-roles", ["worker"], SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", "worker", SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", [], SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", [{"key": "Worker", "values": ["Read"]}], SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", [{"key": "worker", "values": []}], SEOrchestratorConfigInvalidCiRoles),
            (
                "ci-roles",
                [{"key": "worker", "values": ["Read"]}, {"key": "worker", "values": ["Edit"]}],
                SEOrchestratorConfigInvalidCiRoles,
            ),
            (
                "routing",
                [{"key": "reviewer", "value": "codex"}, {"key": "reviewer", "value": "claude-code"}],
                SEOrchestratorConfigInvalidRouting,
            ),
            ("routing", [{"key": "boss", "value": "codex"}], SEOrchestratorConfigInvalidRouting),
            ("routing", [{"key": "reviewer", "value": "Claude Code"}], SEOrchestratorConfigInvalidRouting),
            ("ci-roles", {"": ["Read"]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"  ": ["Read"]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"Worker": ["Read"]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"ci_worker": ["Read"]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"-worker": ["Read"]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"a--b": ["Read"]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"worker": []}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"worker": "Read"}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"worker": [""]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"worker": ["  "]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"worker": [5]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"worker": [None]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"worker": ["Bash(git status"]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"worker": ["Bash()"]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"worker": ["Bash(  )"]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"worker": ["(git status)"]}, SEOrchestratorConfigInvalidCiRoles),
            ("ci-roles", {"worker": ["Read Write"]}, SEOrchestratorConfigInvalidCiRoles),
            ("credit", [], SEOrchestratorConfigInvalidCredit),
            ("credit", ["budgets"], SEOrchestratorConfigInvalidCredit),
            ("credit", "default", SEOrchestratorConfigInvalidCredit),
            ("credit", 3, SEOrchestratorConfigInvalidCredit),
            ("credit", True, SEOrchestratorConfigInvalidCredit),
        ],
    )
    def test_rejects_bad_values(self, key: str, value: JsonValue, error: Type[SEInvalidModelException]) -> None:
        with pytest.raises(error):
            OrchestratorConfig.model_validate({key: value})

    @pytest.mark.parametrize("key", ["colour", "max_agents", "max_cpu_percent", "report_interval_s"])
    def test_rejects_unknown_keys(self, key: str) -> None:
        data: Dict[str, JsonValue] = {key: 3}
        with pytest.raises(SEHarnessConfigUnknownKey):
            OrchestratorConfig.model_validate(data)

    def test_round_trip(self) -> None:
        config = OrchestratorConfig.model_validate({"max-agents": 2, "report-interval-s": 10})
        dumped = config.model_dump()
        assert "stall-after-s" in dumped
        keys = [key for key in dumped if key != "stall-after-s"]
        assert keys == ["max-agents", "max-cpu-percent", "max-memory-percent", "report-interval-s", "ci-roles"]
        assert OrchestratorConfig.model_validate(dumped) == config

    def test_a_missing_or_null_ci_roles_is_none(self) -> None:
        assert OrchestratorConfig.model_validate({}).ci_roles is None
        assert OrchestratorConfig.model_validate({"ci-roles": None}).ci_roles is None

    def test_ci_roles_keep_their_order(self) -> None:
        data: Dict[str, JsonValue] = {"ci-roles": {"reviewer": ["Read"], "author": ["Edit"], "a1-b2": ["Write"]}}

        config = OrchestratorConfig.model_validate(data)

        assert config.ci_roles is not None
        assert [entry.key for entry in config.ci_roles] == ["reviewer", "author", "a1-b2"]

    @pytest.mark.parametrize(
        "tools",
        [["Read"], ["Bash(git status)"], ["Read", "Bash(git status)", "Edit"], ["  Read  ", " Bash(git diff) "]],
    )
    def test_a_tool_is_a_name_or_a_name_with_a_command_prefix(self, tools: List[str]) -> None:
        config = OrchestratorConfig.model_validate({"ci-roles": {"worker": tools}})

        assert config.ci_roles == [ListEntry(key="worker", values=[tool.strip() for tool in tools])]

    def test_ci_roles_survive_a_round_trip_through_the_alias(self) -> None:
        config = OrchestratorConfig.model_validate({"ci-roles": {"worker": ["Read", "Bash(git status)"]}})

        dumped = config.model_dump(by_alias=True, exclude_none=True)

        assert dumped["ci-roles"] == {"worker": ["Read", "Bash(git status)"]}
        assert OrchestratorConfig.model_validate(dumped) == config

    @pytest.mark.parametrize(
        ("field", "annotation"), [("ci_roles", Optional[List[ListEntry]]), ("routing", Optional[List[TextEntry]])]
    )
    def test_ci_roles_and_routing_are_typed_as_optional_entry_lists(self, field: str, annotation: type) -> None:
        assert OrchestratorConfig.model_fields[field].annotation == annotation

    def test_entries_and_their_mappings_are_accepted_as_ci_roles_and_routing(self) -> None:
        config = OrchestratorConfig.model_validate(
            {
                "ci-roles": [ListEntry(key="reviewer", values=["Read"]), {"key": "author", "values": ["Edit"]}],
                "routing": [TextEntry(key="reviewer", value="codex"), {"key": "implementer", "value": "claude-code"}],
            }
        )

        dumped = config.model_dump(mode="json", by_alias=True)

        assert dumped["ci-roles"] == {"reviewer": ["Read"], "author": ["Edit"]}
        assert dumped["routing"] == {"reviewer": "codex", "implementer": "claude-code"}

    @pytest.mark.parametrize("keys", [("ci-roles", "routing"), ("ci-roles",), ("routing",), ()])
    def test_a_section_of_harness_yaml_is_read_and_written_back_exactly(self, keys: Tuple[str, ...]) -> None:
        full = yaml.safe_load(self.SECTION_YAML)
        section = {key: item for key, item in full.items() if key in keys or key == "max-agents"}

        config = OrchestratorConfig.model_validate(section)
        dumped = config.model_dump(mode="json", by_alias=True, exclude_unset=True)

        assert yaml.safe_dump(dumped, sort_keys=False) == yaml.safe_dump(section, sort_keys=False)
        assert json.loads(config.model_dump_json(by_alias=True, exclude_unset=True)) == section
        assert OrchestratorConfig.model_validate(dumped) == config

    def test_an_absent_ci_roles_and_routing_are_dumped_as_before(self) -> None:
        dumped = OrchestratorConfig().model_dump()

        assert dumped["ci-roles"] is None
        assert "routing" not in dumped

    @pytest.mark.parametrize(
        "error",
        [
            SEOrchestratorConfigInvalidCiRoles,
            SEOrchestratorConfigInvalidMaxAgents,
            SEOrchestratorConfigInvalidMaxCpuPercent,
            SEOrchestratorConfigInvalidMaxMemoryPercent,
            SEOrchestratorConfigInvalidReportInterval,
        ],
    )
    def test_every_exception_is_an_invalid_orchestrator_config_exception(
        self, error: Type[SEInvalidModelException]
    ) -> None:
        assert issubclass(error, SEInvalidOrchestratorConfigException)
        assert issubclass(error, SEInvalidModelException)

    @pytest.mark.parametrize("data", [None, {}, {"workflow": None, "routing": None}])
    def test_a_missing_or_null_workflow_and_routing_are_none(self, data: Optional[Dict[str, JsonValue]]) -> None:
        config = OrchestratorConfig() if data is None else OrchestratorConfig.model_validate(data)

        assert config.workflow is None
        assert config.routing is None

    @pytest.mark.parametrize(("value", "workflow"), [("default", "default"), (" quick ", "quick")])
    def test_a_workflow_pack_name_is_kept_stripped(self, value: str, workflow: str) -> None:
        config = OrchestratorConfig.model_validate({"workflow": value})

        assert config.workflow == workflow

    @pytest.mark.parametrize("value", ["", "Not Kebab", 3, True])
    def test_a_workflow_that_is_no_kebab_case_name_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEOrchestratorConfigInvalidWorkflow):
            OrchestratorConfig.model_validate({"workflow": value})

    @pytest.mark.parametrize(
        ("value", "routing"),
        [
            (
                {"reviewer": "codex", "implementer": "claude-code"},
                [TextEntry(key="reviewer", value="codex"), TextEntry(key="implementer", value="claude-code")],
            ),
            ({"test-writer": "  codex  "}, [TextEntry(key="test-writer", value="codex")]),
        ],
    )
    def test_a_routing_of_agent_kinds_to_tools_is_kept(self, value: JsonValue, routing: List[TextEntry]) -> None:
        config = OrchestratorConfig.model_validate({"routing": value})

        assert config.routing == routing

    @pytest.mark.parametrize(
        "value",
        [
            {},
            [],
            ["reviewer"],
            {"boss": "codex"},
            {"reviewer": ""},
            {"reviewer": "Claude Code"},
            {"reviewer": "claude_code"},
            {"reviewer": 3},
            {"reviewer": None},
            {"reviewer": ["codex"]},
        ],
    )
    def test_a_badly_shaped_routing_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEOrchestratorConfigInvalidRouting):
            OrchestratorConfig.model_validate({"routing": value})

    def test_workflow_and_routing_survive_a_round_trip_through_their_keys(self) -> None:
        config = OrchestratorConfig.model_validate({"workflow": "quick", "routing": {"reviewer": "codex"}})

        dumped = config.model_dump(by_alias=True, exclude_none=True)

        assert dumped["workflow"] == "quick"
        assert dumped["routing"] == {"reviewer": "codex"}
        assert OrchestratorConfig.model_validate(dumped) == config

    @pytest.mark.parametrize("error", [SEOrchestratorConfigInvalidRouting, SEOrchestratorConfigInvalidWorkflow])
    def test_a_workflow_or_routing_exception_is_an_invalid_orchestrator_config_exception(
        self, error: Type[SEInvalidModelException]
    ) -> None:
        assert issubclass(error, SEInvalidOrchestratorConfigException)

    def test_an_absent_throttle_is_none_and_left_out_of_the_dump(self) -> None:
        for config in (OrchestratorConfig(), OrchestratorConfig.model_validate({"throttle": None})):
            assert config.throttle is None
            assert "throttle" not in config.model_dump()

    def test_a_mapping_under_throttle_becomes_a_throttle_config(self) -> None:
        config = OrchestratorConfig.model_validate({"throttle": {"max-running": 3}})

        assert isinstance(config.throttle, OrchestratorThrottleConfig)
        assert config.throttle.max_running == 3
        assert OrchestratorConfig.model_validate(config.model_dump()) == config

    def test_a_throttle_config_is_accepted_as_the_throttle(self) -> None:
        throttle = OrchestratorThrottleConfig.model_validate({"max-running": 2})

        config = OrchestratorConfig.model_validate({"throttle": throttle})

        assert config.throttle == throttle

    @pytest.mark.parametrize("value", [[], ["max-running"], "default", 3, True])
    def test_a_throttle_that_is_no_mapping_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEOrchestratorConfigInvalidThrottle):
            OrchestratorConfig.model_validate({"throttle": value})

    def test_an_absent_hand_back_wait_is_none_and_left_out_of_the_dump(self) -> None:
        for config in (OrchestratorConfig(), OrchestratorConfig.model_validate({"hand-back-wait-s": None})):
            assert config.hand_back_wait_s is None
            assert "hand-back-wait-s" not in config.model_dump()

    @pytest.mark.parametrize("value", [1, 600])
    def test_a_hand_back_wait_is_read_and_dumped(self, value: int) -> None:
        config = OrchestratorConfig.model_validate({"hand-back-wait-s": value})

        assert config.hand_back_wait_s == value
        assert config.effective_hand_back_wait_s == value
        assert config.model_dump()["hand-back-wait-s"] == value
        assert OrchestratorConfig.model_validate(config.model_dump()) == config

    @pytest.mark.parametrize("value", [0, -1, True, False, 1.5, "600"])
    def test_a_hand_back_wait_that_is_no_positive_integer_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEOrchestratorConfigInvalidHandBackWait):
            OrchestratorConfig.model_validate({"hand-back-wait-s": value})

    def test_an_absent_hand_back_wait_is_effectively_twenty_minutes(self) -> None:
        assert OrchestratorConfig().effective_hand_back_wait_s == 1200

    @pytest.mark.parametrize("error", [SEOrchestratorConfigInvalidHandBackWait, SEOrchestratorConfigInvalidThrottle])
    def test_a_throttle_or_hand_back_wait_exception_is_an_invalid_orchestrator_config_exception(
        self, error: Type[SEInvalidModelException]
    ) -> None:
        assert issubclass(error, SEInvalidOrchestratorConfigException)

    def test_an_absent_stall_after_is_twenty_minutes(self) -> None:
        config = OrchestratorConfig()

        assert config.stall_after_s == 1200
        assert config.model_dump()["stall-after-s"] == 1200
        assert OrchestratorConfig.STALL_AFTER_S_MIN == 1

    def test_a_null_stall_after_becomes_the_default(self) -> None:
        config = OrchestratorConfig.model_validate({"stall-after-s": None})

        assert config.stall_after_s == 1200

    @pytest.mark.parametrize("value", [1, 1_000_000_000])
    def test_a_stall_after_is_read_and_dumped_under_its_key(self, value: int) -> None:
        config = OrchestratorConfig.model_validate({"stall-after-s": value})

        assert config.stall_after_s == value
        assert config.model_dump()["stall-after-s"] == value
        assert config.model_dump(by_alias=True, exclude_none=True)["stall-after-s"] == value
        assert "stall_after_s" not in config.model_dump()
        assert OrchestratorConfig.model_validate(config.model_dump()) == config

    @pytest.mark.parametrize("value", [0, -5, True, False, 1.5, 1200.0, "1200"])
    def test_a_stall_after_that_is_no_positive_integer_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEOrchestratorConfigInvalidStallAfter):
            OrchestratorConfig.model_validate({"stall-after-s": value})

    def test_a_stall_after_written_as_its_python_name_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey):
            OrchestratorConfig.model_validate({"stall_after_s": 600})

    def test_a_stall_after_exception_is_an_invalid_orchestrator_config_exception(self) -> None:
        assert issubclass(SEOrchestratorConfigInvalidStallAfter, SEInvalidOrchestratorConfigException)

    def test_an_absent_credit_is_none_and_left_out_of_the_dump(self) -> None:
        for config in (OrchestratorConfig(), OrchestratorConfig.model_validate({"credit": None})):
            assert config.credit is None
            assert "credit" not in config.model_dump()

    @pytest.mark.parametrize(
        "value",
        [
            {},
            {"budgets": {}},
            {"budgets": []},
            {"budgets": {"claude": {"requests-per-minute": 10, "tokens-per-minute": 1000}}},
            {"budgets": {"claude": {"requests-per-minute": 10}, "open-ai": {"tokens-per-minute": 1000}}},
        ],
    )
    def test_a_mapping_under_credit_becomes_a_credit_policy(self, value: Dict[str, JsonValue]) -> None:
        config = OrchestratorConfig.model_validate({"credit": value})

        assert config.credit == CreditPolicy.model_validate(value)

    def test_a_credit_policy_is_accepted_as_the_credit(self) -> None:
        credit = CreditPolicy.model_validate({"budgets": {"claude": {"requests-per-minute": 10}}})

        config = OrchestratorConfig.model_validate({"credit": credit})

        assert config.credit == credit

    @pytest.mark.parametrize(
        ("value", "cause"),
        [
            ({"colour": 1}, ValidationError),
            ({"budgets": "claude"}, SECreditPolicyInvalidBudgets),
            ({"budgets": {"Claude": {}}}, SECreditPolicyInvalidBudgets),
            ({"budgets": {"claude": 3}}, SEHarnessConfigInvalidSection),
            ({"budgets": {"claude": {"requests-per-minute": 0}}}, SECreditBudgetInvalidRequestsPerMinute),
            ({"budgets": {"claude": {"requests_per_minute": 10}}}, SEHarnessConfigUnknownKey),
        ],
    )
    def test_a_mapping_the_credit_policy_refuses_is_refused_with_its_cause(
        self, value: Dict[str, JsonValue], cause: Type[Exception]
    ) -> None:
        with pytest.raises(SEOrchestratorConfigInvalidCredit) as raised:
            OrchestratorConfig.model_validate({"credit": value})

        assert isinstance(raised.value.__cause__, cause)

    def test_a_credit_survives_a_round_trip_through_its_keys(self) -> None:
        budgets = {"claude": {"requests-per-minute": 10, "tokens-per-minute": 1000}}
        config = OrchestratorConfig.model_validate({"credit": {"budgets": budgets}})

        dumped = config.model_dump()

        assert dumped["credit"] == {"budgets": budgets}
        assert OrchestratorConfig.model_validate(dumped) == config

    def test_a_credit_exception_is_an_invalid_orchestrator_config_exception(self) -> None:
        assert issubclass(SEOrchestratorConfigInvalidCredit, SEInvalidOrchestratorConfigException)
