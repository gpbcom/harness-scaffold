from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.inference.config.config import InferenceConfig
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.model.module.adoption.state.exception import (
    SEAdoptStateInvalidExtends,
    SEAdoptStateInvalidImportFrom,
    SEAdoptStateInvalidInference,
    SEAdoptStateInvalidNotRead,
    SEAdoptStateInvalidRoot,
    SEAdoptStateInvalidRules,
    SEAdoptStateInvalidScan,
    SEInvalidAdoptStateException,
)
from hscaffold.model.module.adoption.state.state import AdoptState


class TestAdoptState:
    @pytest.fixture
    def root(self) -> Path:
        return Path("/work/project")

    @pytest.fixture
    def a_rule(self) -> ExtractedRule:
        source = RuleSource(kind=RuleSourceKind.CI, path="ci.yml", read_by="ci")
        return ExtractedRule(id="AR-01", statement="Run the tests.", origin=ExtractedRuleOrigin.CI, sources=[source])

    @pytest.fixture
    def a_gap(self) -> ScanGap:
        return ScanGap(kind=GapKind.NOT_READ, part=ScanPart.CI, subject="ci.yml", reason="It is not valid YAML.")

    def test_defaults(self, root: Path) -> None:
        state = AdoptState(root=root)
        assert state.root == root
        assert state.scan is None
        assert state.rules == []
        assert state.not_read == []
        assert state.inference == InferenceConfig()
        assert state.extends is None

    def test_a_missing_root_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            AdoptState.model_validate({})

    def test_full_valid_construction(self, root: Path, a_rule: ExtractedRule) -> None:
        scan = ScanResult(root=root, duration_s=1.0)
        rule = a_rule
        state = AdoptState(root=root, scan=scan, rules=[rule])
        assert state.scan == scan
        assert state.rules == [rule]

    def test_full_valid_construction_with_not_read(self, root: Path, a_gap: ScanGap) -> None:
        state = AdoptState(root=root, not_read=[a_gap])
        assert state.not_read == [a_gap]

    def test_not_read_holds_dicts_as_scan_gaps(self, root: Path, a_gap: ScanGap) -> None:
        gap: Dict[str, str] = {"kind": "not-read", "part": "ci", "subject": "ci.yml", "reason": "It is not valid YAML."}
        state = AdoptState.model_validate({"root": root, "not-read": [gap]})
        assert state.not_read == [a_gap]

    def test_not_read_is_written_under_its_kebab_case_alias(self, root: Path, a_gap: ScanGap) -> None:
        dumped = AdoptState(root=root, not_read=[a_gap]).model_dump(by_alias=True)
        assert "not-read" in dumped
        assert "not_read" not in dumped

    def test_it_is_built_from_python_names_and_serialised_by_alias(self, root: Path) -> None:
        state = AdoptState.model_validate({"root": root, "scan": ScanResult(root=root)})
        assert state.model_dump(by_alias=True)["root"] == root

    def test_none_becomes_the_default(self, root: Path) -> None:
        state = AdoptState.model_validate({"root": root, "scan": None, "rules": None, "not-read": None})
        assert state.scan is None
        assert state.rules == []
        assert state.not_read == []

    def test_none_for_the_root_raises_its_own_exception(self) -> None:
        with pytest.raises(SEAdoptStateInvalidRoot):
            AdoptState.model_validate({"root": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("root", "relative/path", SEAdoptStateInvalidRoot),
            ("root", Path("relative/path"), SEAdoptStateInvalidRoot),
            ("root", "", SEAdoptStateInvalidRoot),
            ("root", 7, SEAdoptStateInvalidRoot),
            ("root", True, SEAdoptStateInvalidRoot),
            ("scan", "scan", SEAdoptStateInvalidScan),
            ("scan", 3, SEAdoptStateInvalidScan),
            ("rules", "rule", SEAdoptStateInvalidRules),
            ("rules", [3], SEAdoptStateInvalidRules),
            ("not-read", "gap", SEAdoptStateInvalidNotRead),
            ("not-read", [3], SEAdoptStateInvalidNotRead),
        ],
    )
    def test_rejects_bad_values(
        self,
        root: Path,
        field: str,
        value: Union[str, int, bool, Path, List[int]],
        exception: Type[SEInvalidAdoptStateException],
    ) -> None:
        with pytest.raises(exception):
            AdoptState.model_validate({"root": root, field: value})

    def test_rejects_unknown_keys(self, root: Path) -> None:
        with pytest.raises(ValidationError):
            AdoptState.model_validate({"root": root, "colour": "red"})

    def test_round_trip(self, root: Path, a_rule: ExtractedRule, a_gap: ScanGap) -> None:
        state = AdoptState(root=root, scan=ScanResult(root=root), rules=[a_rule], not_read=[a_gap])
        assert AdoptState.model_validate(state.model_dump(by_alias=True)) == state
        assert AdoptState.model_validate(state.model_dump(by_alias=True)).not_read == [a_gap]

    def test_the_state_can_be_changed(self, root: Path) -> None:
        state = AdoptState(root=root)
        result = ScanResult(root=root, duration_s=2.0)
        state.scan = result
        assert state.scan == result

    def test_the_rules_can_be_replaced(self, root: Path, a_rule: ExtractedRule) -> None:
        state = AdoptState(root=root)
        rule = a_rule
        state.rules = [rule]
        assert state.rules == [rule]

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("root", "relative/path", SEAdoptStateInvalidRoot),
            ("scan", "scan", SEAdoptStateInvalidScan),
            ("rules", "rule", SEAdoptStateInvalidRules),
            ("rules", [3], SEAdoptStateInvalidRules),
            ("not_read", "gap", SEAdoptStateInvalidNotRead),
            ("not_read", [3], SEAdoptStateInvalidNotRead),
        ],
    )
    def test_an_assignment_is_validated(
        self,
        root: Path,
        field: str,
        value: Union[str, List[int]],
        exception: Type[SEInvalidAdoptStateException],
    ) -> None:
        state = AdoptState(root=root)
        with pytest.raises(exception):
            setattr(state, field, value)

    def test_the_not_read_list_can_be_replaced(self, root: Path, a_gap: ScanGap) -> None:
        state = AdoptState(root=root)
        state.not_read = [a_gap]
        assert state.not_read == [a_gap]

    def test_import_from_defaults_to_none(self, root: Path) -> None:
        assert AdoptState(root=root).import_from is None

    @pytest.mark.parametrize("source", list(ImportSource))
    def test_import_from_accepts_an_import_source(self, root: Path, source: ImportSource) -> None:
        assert AdoptState(root=root, import_from=source).import_from is source

    @pytest.mark.parametrize("source", list(ImportSource))
    def test_import_from_accepts_the_value_of_an_import_source(self, root: Path, source: ImportSource) -> None:
        assert AdoptState.model_validate({"root": root, "import-from": source.value}).import_from is source

    def test_none_for_import_from_stays_none(self, root: Path) -> None:
        assert AdoptState.model_validate({"root": root, "import-from": None}).import_from is None

    @pytest.mark.parametrize("value", ["unknown", "", 3, True, ["bmad"]])
    def test_a_bad_import_from_raises_its_own_exception(
        self, root: Path, value: Union[str, int, bool, List[str]]
    ) -> None:
        with pytest.raises(SEAdoptStateInvalidImportFrom):
            AdoptState.model_validate({"root": root, "import-from": value})

    def test_import_from_is_written_under_its_kebab_case_alias(self, root: Path) -> None:
        dumped = AdoptState(root=root, import_from=ImportSource.BMAD).model_dump(by_alias=True)
        assert dumped["import-from"] == ImportSource.BMAD
        assert "import_from" not in dumped

    def test_import_from_survives_a_round_trip(self, root: Path) -> None:
        state = AdoptState(root=root, import_from=ImportSource.OPENSPEC)
        assert AdoptState.model_validate(state.model_dump(by_alias=True)) == state

    def test_an_import_from_assignment_is_validated(self, root: Path) -> None:
        state = AdoptState(root=root)
        field = "import_from"
        with pytest.raises(SEAdoptStateInvalidImportFrom):
            setattr(state, field, "unknown")

    def test_inference_accepts_a_dict_with_kebab_case_keys(self, root: Path) -> None:
        inference = {"enabled": False, "ai-tool": "claude-code", "timeout-s": 60}
        state = AdoptState.model_validate({"root": root, "inference": inference})
        assert state.inference == InferenceConfig(enabled=False, ai_tool="claude-code", timeout_s=60)

    def test_inference_accepts_an_inference_config(self, root: Path) -> None:
        config = InferenceConfig(enabled=False)
        assert AdoptState(root=root, inference=config).inference == config

    def test_none_for_inference_becomes_the_default(self, root: Path) -> None:
        assert AdoptState.model_validate({"root": root, "inference": None}).inference == InferenceConfig()

    @pytest.mark.parametrize("value", ["on", "", 3, True, ["claude-code"]])
    def test_a_bad_inference_raises_its_own_exception(
        self, root: Path, value: Union[str, int, bool, List[str]]
    ) -> None:
        with pytest.raises(SEAdoptStateInvalidInference):
            AdoptState.model_validate({"root": root, "inference": value})

    def test_inference_survives_a_round_trip(self, root: Path) -> None:
        state = AdoptState(root=root, inference=InferenceConfig(ai_tool="codex"))
        dumped = state.model_dump(by_alias=True)
        assert dumped["inference"]["ai-tool"] == "codex"
        assert AdoptState.model_validate(dumped) == state

    def test_an_inference_assignment_is_validated(self, root: Path) -> None:
        state = AdoptState(root=root)
        field = "inference"
        with pytest.raises(SEAdoptStateInvalidInference):
            setattr(state, field, "on")

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidAdoptStateException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception",
        [
            SEAdoptStateInvalidExtends,
            SEAdoptStateInvalidImportFrom,
            SEAdoptStateInvalidInference,
            SEAdoptStateInvalidNotRead,
            SEAdoptStateInvalidRoot,
            SEAdoptStateInvalidRules,
            SEAdoptStateInvalidScan,
        ],
    )
    def test_every_field_exception_is_an_error_of_the_model(
        self, exception: Type[SEInvalidAdoptStateException]
    ) -> None:
        assert isinstance(exception("Invalid field: 'x'.", "Must be valid."), SEInvalidAdoptStateException)

    @pytest.mark.parametrize(
        "value",
        ["https://github.com/acme/company.git@v1.2.0", "git@host:acme/company.git@v1.2.0"],
    )
    def test_an_exact_extends_is_kept(self, root: Path, value: str) -> None:
        assert AdoptState.model_validate({"root": root, "extends": value}).extends == value

    def test_none_for_extends_stays_none(self, root: Path) -> None:
        assert AdoptState.model_validate({"root": root, "extends": None}).extends is None

    @pytest.mark.parametrize(
        "value",
        [
            "https://github.com/acme/company.git@latest",
            "https://github.com/acme/company.git@^1.2.0",
            "https://github.com/acme/company.git@>=1.0.0",
            "https://github.com/acme/company.git@1.x",
            "https://github.com/acme/company.git",
            "",
            7,
        ],
    )
    def test_an_extends_that_is_no_exact_version_is_refused(self, root: Path, value: Union[str, int]) -> None:
        with pytest.raises(SEAdoptStateInvalidExtends):
            AdoptState.model_validate({"root": root, "extends": value})

    def test_extends_survives_a_round_trip(self, root: Path) -> None:
        state = AdoptState(root=root, extends="https://github.com/acme/company.git@v1.2.0")
        assert AdoptState.model_validate(state.model_dump(by_alias=True)) == state

    def test_an_extends_assignment_is_validated(self, root: Path) -> None:
        state = AdoptState(root=root)
        field = "extends"
        with pytest.raises(SEAdoptStateInvalidExtends):
            setattr(state, field, "https://github.com/acme/company.git@latest")
