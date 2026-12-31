from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.config.personal.variant.enums import VariantPartKind
from hscaffold.model.core.config.personal.variant.part.exception import (
    SEVariantPartInvalidHash,
    SEVariantPartInvalidKind,
    SEVariantPartInvalidName,
    SEVariantPartInvalidVersion,
    SEVariantPartMissingHash,
    SEVariantPartMissingVersion,
)
from hscaffold.model.core.config.personal.variant.part.part import VariantPart


class TestVariantPart:
    HASH = "sha256:" + "0123456789abcdef" * 4

    def test_defaults(self) -> None:
        part = VariantPart(kind=VariantPartKind.WORKFLOW, name="default", version="1")

        assert part.hash is None
        assert VariantPart.model_fields["version"].default is None
        assert VariantPart.HASH_PATTERN == r"^sha256:[0-9a-f]{64}$"

    def test_full_valid_construction(self) -> None:
        part = VariantPart.model_validate(
            {"kind": "workflow", "name": "  default  ", "version": "  1.2  ", "hash": self.HASH}
        )

        assert part.kind is VariantPartKind.WORKFLOW
        assert part.name == "default"
        assert part.version == "1.2"
        assert part.hash == self.HASH

    @pytest.mark.parametrize(
        ("kind", "name"),
        [
            (VariantPartKind.OVERRIDE, "agents/reviewer.md"),
            (VariantPartKind.OVERRIDE, "notes..md"),
            (VariantPartKind.RULE, "TKT-3"),
        ],
    )
    def test_an_override_or_a_rule_is_known_by_its_hash(self, kind: VariantPartKind, name: str) -> None:
        part = VariantPart(kind=kind, name=name, hash=self.HASH)

        assert part.name == name
        assert part.version is None

    @pytest.mark.parametrize(
        ("kind", "given", "omitted"),
        [("workflow", "version", "hash"), ("override", "hash", "version"), ("rule", "hash", "version")],
    )
    def test_none_becomes_the_default(self, kind: str, given: str, omitted: str) -> None:
        value = "1" if given == "version" else self.HASH

        part = VariantPart.model_validate({"kind": kind, "name": "default", given: value, omitted: None})

        assert part.model_dump()[omitted] is None

    @pytest.mark.parametrize("value", ["skill", "Workflow", "", None, True, 7])
    def test_a_bad_kind_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEVariantPartInvalidKind):
            VariantPart.model_validate({"kind": value, "name": "default", "version": "1"})

    @pytest.mark.parametrize(
        "value",
        [
            "",
            "   ",
            None,
            True,
            7,
            ["default"],
            "/home/ana/rule.md",
            "  /etc/passwd",
            "~/rule.md",
            "~ana",
            "C:/rules/rule.md",
            "c:rule.md",
            "agents\\reviewer.md",
            "..",
            "../rule.md",
            "agents/../rule.md",
            "agents/..",
        ],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEVariantPartInvalidName):
            VariantPart.model_validate({"kind": "override", "name": value, "hash": self.HASH})

    @pytest.mark.parametrize("value", ["", "   ", True, 1, 1.5, ["1"]])
    def test_a_bad_version_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEVariantPartInvalidVersion):
            VariantPart.model_validate({"kind": "workflow", "name": "default", "version": value})

    @pytest.mark.parametrize(
        "value",
        [
            "",
            "0" * 64,
            "sha256:" + "0" * 63,
            "sha256:" + "0" * 65,
            "sha256:" + "A" * 64,
            "sha256:" + "g" * 64,
            "md5:" + "0" * 64,
            True,
            7,
        ],
    )
    def test_a_bad_hash_is_refused(self, value: JsonValue) -> None:
        with pytest.raises(SEVariantPartInvalidHash):
            VariantPart.model_validate({"kind": "rule", "name": "TKT-3", "hash": value})

    def test_a_workflow_part_without_a_version_is_refused(self) -> None:
        with pytest.raises(SEVariantPartMissingVersion):
            VariantPart(kind=VariantPartKind.WORKFLOW, name="default")

    @pytest.mark.parametrize("kind", [VariantPartKind.OVERRIDE, VariantPartKind.RULE])
    def test_an_override_or_a_rule_without_a_hash_is_refused(self, kind: VariantPartKind) -> None:
        with pytest.raises(SEVariantPartMissingHash):
            VariantPart(kind=kind, name="reviewer.md")

    @pytest.mark.parametrize("kind", [VariantPartKind.OVERRIDE, VariantPartKind.RULE])
    def test_a_version_on_an_override_or_a_rule_is_refused(self, kind: VariantPartKind) -> None:
        with pytest.raises(SEVariantPartInvalidVersion):
            VariantPart(kind=kind, name="reviewer.md", version="1", hash=self.HASH)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            VariantPart.model_validate({"kind": "rule", "name": "TKT-3", "hash": self.HASH, "path": "rules"})

    def test_round_trip(self) -> None:
        part = VariantPart(kind=VariantPartKind.RULE, name="TKT-3", hash=self.HASH)

        assert VariantPart.model_validate(part.model_dump()) == part
