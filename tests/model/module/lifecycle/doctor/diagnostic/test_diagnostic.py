from __future__ import annotations

# Standard library imports
import json
from typing import Dict, List, Optional, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckStatus
from hscaffold.model.module.lifecycle.doctor.check.exception import SEDoctorCheckInvalidDetail
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.lifecycle.doctor.diagnostic.exception import (
    SEDiagnosticInvalidChecks,
    SEDiagnosticInvalidEngineVersion,
    SEDiagnosticInvalidManifests,
    SEDiagnosticInvalidUsageError,
    SEDiagnosticInvalidUsageFix,
    SEInvalidDiagnosticException,
)
from hscaffold.model.module.lifecycle.doctor.diagnostic.manifest.manifest import DiagnosticManifests

Values = Dict[str, JsonValue]


def a_check(status: str = "ok", detail: str = "fine") -> Dict[str, JsonValue]:
    return {"section": "drift", "status": status, "subject": "claude-code", "detail": detail}


class TestDiagnostic:
    @pytest.fixture
    def values(self) -> Values:
        return {"engine_version": "0.1.0"}

    def test_defaults(self, values: Values) -> None:
        diagnostic = Diagnostic.model_validate(values)
        assert diagnostic.manifests == DiagnosticManifests()
        assert diagnostic.checks == []
        assert diagnostic.usage_error is None
        assert diagnostic.usage_fix is None
        assert Diagnostic.model_fields["engine_version"].is_required()

    def test_full_valid_construction(self, values: Values) -> None:
        values.update(
            {
                "engine_version": " 0.1.0 ",
                "manifests": {"project": ".claude/manifest.json", "global": "~/.claude/manifest.json"},
                "checks": [a_check(), a_check("warn")],
                "usage_error": " nothing installed ",
                "usage_fix": " hs install ",
            }
        )
        diagnostic = Diagnostic.model_validate(values)
        assert diagnostic.engine_version == "0.1.0"
        assert diagnostic.manifests == DiagnosticManifests.model_validate(
            {"project": ".claude/manifest.json", "global_": "~/.claude/manifest.json"}
        )
        assert [check.status for check in diagnostic.checks] == [CheckStatus.OK, CheckStatus.WARN]
        assert diagnostic.usage_error == "nothing installed"
        assert diagnostic.usage_fix == "hs install"

    def test_a_check_already_built_is_kept(self) -> None:
        check = DoctorCheck.model_validate(a_check("warn"))
        assert Diagnostic.model_validate({"engine_version": "0.1.0", "checks": [check]}).checks == [check]

    def test_the_paths_of_a_manifests_mapping_are_stripped(self, values: Values) -> None:
        values["manifests"] = {"project": " a.json "}
        assert Diagnostic.model_validate(values).manifests.project == "a.json"

    @pytest.mark.parametrize(
        "manifests",
        [DiagnosticManifests(project="a.json"), {"project": "a.json"}],
    )
    def test_a_manifests_instance_or_its_mapping_is_accepted(self, values: Values, manifests: JsonValue) -> None:
        values["manifests"] = manifests
        assert Diagnostic.model_validate(values).manifests == DiagnosticManifests(project="a.json")

    @pytest.mark.parametrize(
        "manifests",
        [{}, {"project": "p.json"}, {"global": "g.json"}, {"project": "p.json", "global": "g.json"}],
    )
    def test_a_manifests_mapping_of_today_is_dumped_back_unchanged(
        self, values: Values, manifests: Dict[str, JsonValue]
    ) -> None:
        values["manifests"] = manifests
        diagnostic = Diagnostic.model_validate(values)
        assert diagnostic.model_dump()["manifests"] == manifests
        assert diagnostic.model_dump(mode="json", by_alias=True)["manifests"] == manifests
        written = json.dumps(manifests, separators=(",", ":"))
        assert f'"manifests":{written}' in diagnostic.model_dump_json()

    @pytest.mark.parametrize(
        ("field", "default"),
        [("manifests", DiagnosticManifests()), ("checks", []), ("usage_error", None), ("usage_fix", None)],
    )
    def test_none_becomes_the_default(
        self, values: Values, field: str, default: Union[DiagnosticManifests, List[JsonValue], None]
    ) -> None:
        values[field] = None
        assert getattr(Diagnostic.model_validate(values), field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("engine_version", "", SEDiagnosticInvalidEngineVersion),
            ("engine_version", "  ", SEDiagnosticInvalidEngineVersion),
            ("engine_version", None, SEDiagnosticInvalidEngineVersion),
            ("engine_version", 1, SEDiagnosticInvalidEngineVersion),
            ("manifests", {"user": "a.json"}, SEDiagnosticInvalidManifests),
            ("manifests", {"project": ""}, SEDiagnosticInvalidManifests),
            ("manifests", {"project": "  "}, SEDiagnosticInvalidManifests),
            ("manifests", ["project"], SEDiagnosticInvalidManifests),
            ("manifests", "project", SEDiagnosticInvalidManifests),
            ("manifests", {"project": 3}, SEDiagnosticInvalidManifests),
            ("manifests", 3, SEDiagnosticInvalidManifests),
            ("checks", "ok", SEDiagnosticInvalidChecks),
            ("checks", 3, SEDiagnosticInvalidChecks),
            ("checks", {"a": 1}, SEDiagnosticInvalidChecks),
            ("usage_error", "", SEDiagnosticInvalidUsageError),
            ("usage_error", "   ", SEDiagnosticInvalidUsageError),
            ("usage_error", 3, SEDiagnosticInvalidUsageError),
            ("usage_fix", "", SEDiagnosticInvalidUsageFix),
            ("usage_fix", "   ", SEDiagnosticInvalidUsageFix),
            ("usage_fix", 3, SEDiagnosticInvalidUsageFix),
        ],
    )
    def test_rejects_bad_values(
        self, values: Values, field: str, value: Optional[JsonValue], exception: Type[SEInvalidDiagnosticException]
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            Diagnostic.model_validate(values)

    def test_a_bad_check_in_the_list_raises_its_own_exception(self, values: Values) -> None:
        values["checks"] = [a_check(detail="")]
        with pytest.raises(SEDoctorCheckInvalidDetail):
            Diagnostic.model_validate(values)

    def test_every_exception_is_a_diagnostic_exception(self) -> None:
        for exception in (
            SEDiagnosticInvalidChecks,
            SEDiagnosticInvalidEngineVersion,
            SEDiagnosticInvalidManifests,
            SEDiagnosticInvalidUsageError,
            SEDiagnosticInvalidUsageFix,
        ):
            assert issubclass(exception, SEInvalidDiagnosticException)

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            Diagnostic.model_validate(values)

    def test_the_order_of_the_checks_is_kept(self, values: Values) -> None:
        values["checks"] = [a_check(detail="first"), a_check(detail="second"), a_check(detail="third")]
        assert [check.detail for check in Diagnostic.model_validate(values).checks] == ["first", "second", "third"]

    def test_problems_and_warnings_count_their_statuses(self, values: Values) -> None:
        values["checks"] = [a_check("fail"), a_check("fail"), a_check("warn"), a_check("ok"), a_check("info")]
        diagnostic = Diagnostic.model_validate(values)
        assert diagnostic.problems == 2
        assert diagnostic.warnings == 1

    def test_no_check_counts_nothing(self, values: Values) -> None:
        diagnostic = Diagnostic.model_validate(values)
        assert diagnostic.problems == 0
        assert diagnostic.warnings == 0

    def test_a_usage_error_gives_the_usage_exit_code(self, values: Values) -> None:
        values["usage_error"] = "nothing installed"
        assert Diagnostic.model_validate(values).exit_code is ExitCode.USAGE

    def test_a_usage_error_wins_over_a_failed_check(self, values: Values) -> None:
        values.update({"usage_error": "bad harness.yaml", "checks": [a_check("fail")]})
        assert Diagnostic.model_validate(values).exit_code is ExitCode.USAGE

    def test_a_failed_check_gives_the_failure_exit_code(self, values: Values) -> None:
        values["checks"] = [a_check("ok"), a_check("fail")]
        assert Diagnostic.model_validate(values).exit_code is ExitCode.FAILURE

    def test_warnings_alone_give_the_success_exit_code(self, values: Values) -> None:
        values["checks"] = [a_check("warn"), a_check("info"), a_check("ok")]
        assert Diagnostic.model_validate(values).exit_code is ExitCode.SUCCESS

    def test_a_healthy_report_gives_the_success_exit_code(self, values: Values) -> None:
        assert Diagnostic.model_validate(values).exit_code is ExitCode.SUCCESS

    def test_round_trip(self, values: Values) -> None:
        values.update(
            {
                "manifests": {"project": ".claude/manifest.json"},
                "checks": [a_check("fail")],
                "usage_error": "nothing installed",
                "usage_fix": "hs install",
            }
        )
        diagnostic = Diagnostic.model_validate(values)
        assert Diagnostic.model_validate(diagnostic.model_dump(mode="json")) == diagnostic
