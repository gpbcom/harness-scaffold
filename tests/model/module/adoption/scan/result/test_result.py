from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict, List, Type, Union

import pytest
from pydantic import ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.scan.enums import GapKind, ScanPart
from hscaffold.model.module.adoption.scan.file.file import FileFinding
from hscaffold.model.module.adoption.scan.gap.gap import ScanGap
from hscaffold.model.module.adoption.scan.host.host import HostFinding
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.model.module.adoption.scan.result.exception import (
    SEInvalidScanResultException,
    SEScanResultInvalidAiTools,
    SEScanResultInvalidCiFiles,
    SEScanResultInvalidCodeOwners,
    SEScanResultInvalidDurationS,
    SEScanResultInvalidFrontEnds,
    SEScanResultInvalidGaps,
    SEScanResultInvalidHooks,
    SEScanResultInvalidHost,
    SEScanResultInvalidLanguages,
    SEScanResultInvalidRoot,
    SEScanResultInvalidSpecifications,
)
from hscaffold.model.module.adoption.scan.result.result import ScanResult
from hscaffold.model.module.adoption.scan.tool.tool import ToolFinding


def _language() -> LanguageFinding:
    return LanguageFinding(id="python", name="Python", folders=["src"])


def _file() -> FileFinding:
    return FileFinding(path="ci.yml")


def _tool() -> ToolFinding:
    return ToolFinding(id="claude", name="Claude Code", files=[FileFinding(path="CLAUDE.md")])


def _gap() -> ScanGap:
    return ScanGap(kind=GapKind.NOT_READ, part=ScanPart.CI, subject="ci.yml", reason="Unreadable.")


_LISTS = ["languages", "ci_files", "hooks", "code_owners", "ai_tools", "specifications", "front_ends", "gaps"]

_ONE_OF_EACH: Dict[str, Callable[[], Union[LanguageFinding, FileFinding, ToolFinding, ScanGap, str]]] = {
    "languages": _language,
    "ci_files": _file,
    "hooks": _file,
    "code_owners": _file,
    "ai_tools": _tool,
    "specifications": lambda: "docs/specs",
    "front_ends": lambda: ".",
    "gaps": _gap,
}


class TestScanResult:
    @pytest.fixture
    def root(self) -> Path:
        return Path("/work/project")

    def test_defaults(self, root: Path) -> None:
        result = ScanResult(root=root)
        assert result.root == root
        assert result.duration_s == 0.0
        assert result.host is None
        for name in _LISTS:
            assert getattr(result, name) == []
        assert ScanResult.DURATION_S_MIN == 0.0

    def test_a_missing_root_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            ScanResult.model_validate({})

    def test_full_valid_construction(self, root: Path) -> None:
        result = ScanResult(
            root=root,
            duration_s=1.5,
            languages=[_language()],
            host=HostFinding(),
            ci_files=[_file()],
            hooks=[_file()],
            code_owners=[_file()],
            ai_tools=[_tool()],
            specifications=["docs/specs"],
            front_ends=[".", "frontend/app"],
            gaps=[_gap()],
        )
        assert result.duration_s == 1.5
        assert result.languages == [_language()]
        assert result.host == HostFinding()
        assert result.specifications == ["docs/specs"]
        assert result.front_ends == [".", "frontend/app"]
        assert result.gaps == [_gap()]

    def test_it_is_built_from_kebab_case_aliases_and_from_python_names(self, root: Path) -> None:
        by_alias = ScanResult.model_validate({"root": root, "duration-s": 2.0, "ci-files": [_file()]})
        by_name = ScanResult.model_validate({"root": root, "duration_s": 2.0, "ci_files": [_file()]})
        assert by_alias == by_name

    def test_it_is_serialised_by_alias(self, root: Path) -> None:
        dumped = ScanResult(root=root).model_dump()
        assert "duration-s" in dumped
        assert "ci-files" in dumped
        assert "code-owners" in dumped
        assert "ai-tools" in dumped
        assert "front-ends" in dumped

    @pytest.mark.parametrize("name", _LISTS)
    def test_none_becomes_the_default(self, root: Path, name: str) -> None:
        assert getattr(ScanResult.model_validate({"root": root, name: None}), name) == []

    def test_none_for_the_duration_becomes_the_default(self, root: Path) -> None:
        assert ScanResult.model_validate({"root": root, "duration_s": None}).duration_s == 0.0

    def test_none_for_the_host_stays_none(self, root: Path) -> None:
        assert ScanResult.model_validate({"root": root, "host": None}).host is None

    def test_none_for_the_root_raises_its_own_exception(self) -> None:
        with pytest.raises(SEScanResultInvalidRoot):
            ScanResult.model_validate({"root": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("root", "relative/path", SEScanResultInvalidRoot),
            ("root", Path("relative/path"), SEScanResultInvalidRoot),
            ("root", "", SEScanResultInvalidRoot),
            ("root", 7, SEScanResultInvalidRoot),
            ("root", True, SEScanResultInvalidRoot),
            ("duration_s", -0.5, SEScanResultInvalidDurationS),
            ("duration_s", "slow", SEScanResultInvalidDurationS),
            ("duration_s", True, SEScanResultInvalidDurationS),
            ("host", "github", SEScanResultInvalidHost),
            ("host", 3, SEScanResultInvalidHost),
            ("languages", "python", SEScanResultInvalidLanguages),
            ("languages", [3], SEScanResultInvalidLanguages),
            ("ci_files", "ci.yml", SEScanResultInvalidCiFiles),
            ("ci_files", [3], SEScanResultInvalidCiFiles),
            ("hooks", "hook", SEScanResultInvalidHooks),
            ("hooks", [3], SEScanResultInvalidHooks),
            ("code_owners", "CODEOWNERS", SEScanResultInvalidCodeOwners),
            ("code_owners", [3], SEScanResultInvalidCodeOwners),
            ("ai_tools", "claude", SEScanResultInvalidAiTools),
            ("ai_tools", [3], SEScanResultInvalidAiTools),
            ("specifications", "docs", SEScanResultInvalidSpecifications),
            ("specifications", [3], SEScanResultInvalidSpecifications),
            ("specifications", [""], SEScanResultInvalidSpecifications),
            ("specifications", ["/abs/docs"], SEScanResultInvalidSpecifications),
            ("specifications", ["../docs"], SEScanResultInvalidSpecifications),
            ("front_ends", "app", SEScanResultInvalidFrontEnds),
            ("front_ends", [3], SEScanResultInvalidFrontEnds),
            ("front_ends", [""], SEScanResultInvalidFrontEnds),
            ("front_ends", ["/abs/app"], SEScanResultInvalidFrontEnds),
            ("front_ends", ["../app"], SEScanResultInvalidFrontEnds),
            ("gaps", "gap", SEScanResultInvalidGaps),
            ("gaps", [3], SEScanResultInvalidGaps),
        ],
    )
    def test_rejects_bad_values(
        self,
        root: Path,
        field: str,
        value: Union[str, int, float, bool, Path, List[int], List[str]],
        exception: Type[SEInvalidScanResultException],
    ) -> None:
        with pytest.raises(exception):
            ScanResult.model_validate({"root": root, field: value})

    def test_rejects_unknown_keys(self, root: Path) -> None:
        with pytest.raises(ValidationError):
            ScanResult.model_validate({"root": root, "colour": "red"})

    def test_round_trip(self, root: Path) -> None:
        result = ScanResult(
            root=root,
            duration_s=0.25,
            languages=[_language()],
            host=HostFinding(),
            ai_tools=[_tool()],
            specifications=["docs/specs"],
            front_ends=["."],
            gaps=[_gap()],
        )
        assert ScanResult.model_validate(result.model_dump()) == result

    def test_the_model_is_frozen(self, root: Path) -> None:
        result = ScanResult(root=root)
        with pytest.raises(ValidationError):
            result.duration_s = 3.0

    def test_an_empty_result_is_empty(self, root: Path) -> None:
        assert ScanResult(root=root).is_empty() is True

    def test_a_result_with_a_host_that_has_no_remote_is_empty(self, root: Path) -> None:
        assert ScanResult(root=root, host=HostFinding()).is_empty() is True

    def test_a_duration_alone_does_not_make_a_result_non_empty(self, root: Path) -> None:
        assert ScanResult(root=root, duration_s=4.0).is_empty() is True

    @pytest.mark.parametrize("name", _LISTS)
    def test_a_result_with_one_entry_is_not_empty(self, root: Path, name: str) -> None:
        result = ScanResult.model_validate({"root": root, name: [_ONE_OF_EACH[name]()]})
        assert result.is_empty() is False

    def test_a_result_with_a_remote_is_not_empty(self, root: Path) -> None:
        host = HostFinding(remote="origin", address="example.com/team/project")
        assert ScanResult(root=root, host=host).is_empty() is False

    def test_the_model_exception_subclasses_the_invalid_model_root(self) -> None:
        assert issubclass(SEInvalidScanResultException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception",
        [
            SEScanResultInvalidAiTools,
            SEScanResultInvalidCiFiles,
            SEScanResultInvalidCodeOwners,
            SEScanResultInvalidDurationS,
            SEScanResultInvalidFrontEnds,
            SEScanResultInvalidGaps,
            SEScanResultInvalidHooks,
            SEScanResultInvalidHost,
            SEScanResultInvalidLanguages,
            SEScanResultInvalidRoot,
            SEScanResultInvalidSpecifications,
        ],
    )
    def test_every_field_exception_is_an_error_of_the_model(
        self, exception: Type[SEInvalidScanResultException]
    ) -> None:
        assert isinstance(exception("Invalid field: 'x'.", "Must be valid."), SEInvalidScanResultException)
