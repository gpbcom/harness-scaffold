from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.pack.exception import (
    SEInvalidRulePackException,
    SERulePackInvalidName,
    SERulePackInvalidOff,
    SERulePackInvalidRules,
    SERulePackInvalidSignature,
    SERulePackInvalidSource,
    SERulePackInvalidVersion,
    SERulePackRuleOnAndOff,
)
from hscaffold.model.module.rule.pack.off.off import RuleOff
from hscaffold.model.module.rule.pack.pack import RulePack


def a_pack_data() -> Dict[str, JsonValue]:
    return {"name": "python", "version": "1.2.0", "source": "registry"}


class TestRulePack:
    def test_defaults(self) -> None:
        pack = RulePack.model_validate(a_pack_data())

        assert pack.signature is None
        assert pack.rules == []
        assert pack.off == []

    def test_full_valid_construction(self) -> None:
        pack = RulePack.model_validate(
            {
                "name": " house-rules ",
                "version": " 2.0 ",
                "source": " https://example.com/rules.git ",
                "signature": " abc123 ",
                "rules": ["PY-2", "PY-1", "one-class-per-file"],
                "off": [{"rule": "PY-3", "reason": "Not used."}, RuleOff(rule="enum-order", reason="Legacy.")],
            }
        )

        assert pack.name == "house-rules"
        assert pack.version == "2.0"
        assert pack.source == "https://example.com/rules.git"
        assert pack.signature == "abc123"
        assert pack.rules == ["PY-2", "PY-1", "one-class-per-file"]
        assert pack.off == [RuleOff(rule="PY-3", reason="Not used."), RuleOff(rule="enum-order", reason="Legacy.")]

    @pytest.mark.parametrize("field", ["signature", "rules", "off"])
    def test_none_becomes_the_default(self, field: str) -> None:
        data = a_pack_data()
        data[field] = None

        pack = RulePack.model_validate(data)

        assert getattr(pack, field) == ([] if field != "signature" else None)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("name", SERulePackInvalidName), ("version", SERulePackInvalidVersion), ("source", SERulePackInvalidSource)],
    )
    def test_a_missing_or_none_required_field_is_refused(self, field: str, exception: Type[Exception]) -> None:
        missing = a_pack_data()
        del missing[field]
        none = a_pack_data()
        none[field] = None

        with pytest.raises(ValidationError):
            RulePack.model_validate(missing)
        with pytest.raises(exception):
            RulePack.model_validate(none)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "Python", SERulePackInvalidName),
            ("name", "py_thon", SERulePackInvalidName),
            ("name", "-py", SERulePackInvalidName),
            ("name", "", SERulePackInvalidName),
            ("name", 5, SERulePackInvalidName),
            ("version", "", SERulePackInvalidVersion),
            ("version", "  ", SERulePackInvalidVersion),
            ("version", 1.2, SERulePackInvalidVersion),
            ("version", True, SERulePackInvalidVersion),
            ("source", "", SERulePackInvalidSource),
            ("source", "  ", SERulePackInvalidSource),
            ("source", "two\nlines", SERulePackInvalidSource),
            ("source", 5, SERulePackInvalidSource),
            ("signature", "", SERulePackInvalidSignature),
            ("signature", "   ", SERulePackInvalidSignature),
            ("signature", 5, SERulePackInvalidSignature),
            ("rules", "PY-1", SERulePackInvalidRules),
            ("rules", ["py_1"], SERulePackInvalidRules),
            ("rules", ["PY-0"], SERulePackInvalidRules),
            ("rules", [5], SERulePackInvalidRules),
            ("off", "PY-1", SERulePackInvalidOff),
            ("off", [5], SERulePackInvalidOff),
            ("off", [{"rule": "PY-1"}], SERulePackInvalidOff),
            ("off", [{"rule": "PY-1", "reason": "A."}, {"rule": "PY-1", "reason": "B."}], SERulePackInvalidOff),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_pack_data()
        data[field] = value

        with pytest.raises(exception):
            RulePack.model_validate(data)

    def test_a_rule_both_on_and_off_is_refused(self) -> None:
        data = a_pack_data()
        data["rules"] = ["PY-1", "PY-2"]
        data["off"] = [{"rule": "PY-2", "reason": "Not here."}]

        with pytest.raises(SERulePackRuleOnAndOff):
            RulePack.model_validate(data)

    def test_the_same_rule_twice_in_off_is_refused(self) -> None:
        data = a_pack_data()
        data["off"] = [{"rule": "PY-2", "reason": "A."}, {"rule": "PY-2", "reason": "B."}]

        with pytest.raises(SERulePackInvalidOff):
            RulePack.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [
            SERulePackInvalidName,
            SERulePackInvalidOff,
            SERulePackInvalidRules,
            SERulePackInvalidSignature,
            SERulePackInvalidSource,
            SERulePackInvalidVersion,
            SERulePackRuleOnAndOff,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRulePackException)
        assert issubclass(SEInvalidRulePackException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data = a_pack_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            RulePack.model_validate(data)

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        pack = RulePack.model_validate(a_pack_data())

        with pytest.raises(ValidationError):
            pack.name = "other"

    def test_is_language_is_true_only_for_the_source_registry(self) -> None:
        language = RulePack.model_validate(a_pack_data())
        data = a_pack_data()
        data["source"] = "../rules"
        local = RulePack.model_validate(data)

        assert RulePack.REGISTRY == "registry"
        assert language.is_language is True
        assert local.is_language is False

    def test_reason_of_gives_the_reason_or_none(self) -> None:
        data = a_pack_data()
        data["rules"] = ["PY-1"]
        data["off"] = [{"rule": "PY-3", "reason": "Not used."}]
        pack = RulePack.model_validate(data)

        assert pack.reason_of("PY-3") == "Not used."
        assert pack.reason_of("PY-1") is None
        assert pack.reason_of("PY-9") is None

    def test_the_dump_for_harness_yaml_leaves_out_an_absent_signature(self) -> None:
        data = RulePack.model_validate(a_pack_data()).model_dump(mode="json", exclude_none=True)

        assert list(data) == ["name", "version", "source", "rules", "off"]
        assert data == {"name": "python", "version": "1.2.0", "source": "registry", "rules": [], "off": []}

    def test_the_dump_for_harness_yaml_keeps_the_field_order_and_the_signature(self) -> None:
        pack = RulePack.model_validate(
            {
                **a_pack_data(),
                "signature": "abc",
                "rules": ["PY-1"],
                "off": [{"rule": "PY-3", "reason": "Not used."}],
            }
        )

        data = pack.model_dump(mode="json", exclude_none=True)

        assert list(data) == ["name", "version", "source", "signature", "rules", "off"]
        assert data["off"] == [{"rule": "PY-3", "reason": "Not used."}]
        assert list(data["off"][0]) == ["rule", "reason"]
        assert RulePack.model_validate(data) == pack

    def test_no_method_returns_the_mapping_of_the_pack(self) -> None:
        assert not hasattr(RulePack, "to_data")

    def test_the_patterns_are_pinned(self) -> None:
        assert RulePack.NAME_PATTERN == r"^[a-z0-9]+(-[a-z0-9]+)*$"

    def test_round_trip(self) -> None:
        pack = RulePack.model_validate(
            {**a_pack_data(), "signature": "abc", "rules": ["PY-1"], "off": [{"rule": "PY-3", "reason": "Not."}]}
        )

        assert RulePack.model_validate(pack.model_dump()) == pack
        assert RulePack.model_validate_json(pack.model_dump_json()) == pack
