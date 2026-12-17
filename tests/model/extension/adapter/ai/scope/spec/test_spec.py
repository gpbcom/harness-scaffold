from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.enums import FileKind
from hscaffold.model.extension.adapter.ai.scope.spec.exception import (
    SEInvalidScopeSpecException,
    SEScopeSpecInvalidKinds,
    SEScopeSpecInvalidName,
    SEScopeSpecInvalidRoot,
    SEScopeSpecRepositoryOnlyKind,
)
from hscaffold.model.extension.adapter.ai.scope.spec.spec import ScopeSpec

ALL_KINDS: List[FileKind] = list(FileKind)
REPOSITORY_ONLY: List[FileKind] = [FileKind.RULE, FileKind.HOOK, FileKind.CI, FileKind.SKELETON]


class TestScopeSpec:
    def test_defaults(self) -> None:
        for missing in ("name", "root", "kinds"):
            data = {"name": "project", "root": ".", "kinds": ["agent"]}
            del data[missing]
            with pytest.raises(ValidationError):
                ScopeSpec.model_validate(data)
        assert frozenset(REPOSITORY_ONLY) == ScopeSpec.REPOSITORY_ONLY_KINDS

    def test_full_valid_construction(self) -> None:
        spec = ScopeSpec(name=AiToolScope.GLOBAL, root="~/.claude", kinds=[FileKind.AGENT, FileKind.SKILL])
        assert spec.name is AiToolScope.GLOBAL
        assert spec.root == "~/.claude"
        assert spec.kinds == [FileKind.AGENT, FileKind.SKILL]

    def test_none_becomes_the_default(self) -> None:
        for field in ("name", "root", "kinds"):
            data = {"name": "project", "root": ".", "kinds": ["agent"], field: None}
            with pytest.raises((SEInvalidScopeSpecException, ValidationError)):
                ScopeSpec.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "universe", SEScopeSpecInvalidName),
            ("name", 3, SEScopeSpecInvalidName),
            ("root", "", SEScopeSpecInvalidRoot),
            ("root", "   ", SEScopeSpecInvalidRoot),
            ("root", 3, SEScopeSpecInvalidRoot),
            ("root", ".claude\\agents", SEScopeSpecInvalidRoot),
            ("kinds", [], SEScopeSpecInvalidKinds),
            ("kinds", "agent", SEScopeSpecInvalidKinds),
            ("kinds", ["agent", "agent"], SEScopeSpecInvalidKinds),
            ("kinds", ["unknown"], SEScopeSpecInvalidKinds),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        data = {"name": "project", "root": ".", "kinds": ["agent"], field: value}
        with pytest.raises(exception) as raised:
            ScopeSpec.model_validate(data)
        assert isinstance(raised.value, SEInvalidScopeSpecException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidScopeSpecException, ValidationError)):
            ScopeSpec.model_validate({"name": "project", "root": ".", "kinds": ["agent"], "colour": "red"})

    def test_round_trip(self) -> None:
        spec = ScopeSpec(name=AiToolScope.PROJECT, root=".claude", kinds=ALL_KINDS)
        assert ScopeSpec.model_validate(spec.model_dump()) == spec
        assert ScopeSpec.model_validate_json(spec.model_dump_json()) == spec

    @pytest.mark.parametrize("kind", REPOSITORY_ONLY)
    def test_a_global_scope_holding_a_repository_only_kind_is_refused(self, kind: FileKind) -> None:
        with pytest.raises(SEScopeSpecRepositoryOnlyKind) as raised:
            ScopeSpec(name=AiToolScope.GLOBAL, root="~/.claude", kinds=[FileKind.AGENT, kind])
        assert kind.value in str(raised.value)

    def test_a_project_scope_may_hold_every_kind(self) -> None:
        spec = ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=ALL_KINDS)
        assert spec.kinds == ALL_KINDS

    def test_a_global_scope_may_hold_the_kinds_that_are_not_repository_only(self) -> None:
        kinds = [kind for kind in FileKind if kind not in REPOSITORY_ONLY]
        assert ScopeSpec(name=AiToolScope.GLOBAL, root="~/.claude", kinds=kinds).kinds == kinds

    def test_a_root_with_a_backslash_is_refused(self) -> None:
        with pytest.raises(SEScopeSpecInvalidRoot):
            ScopeSpec(name=AiToolScope.PROJECT, root="a\\b", kinds=[FileKind.AGENT])

    def test_the_model_is_frozen(self) -> None:
        spec = ScopeSpec(name=AiToolScope.PROJECT, root=".", kinds=[FileKind.AGENT])
        with pytest.raises(ValidationError):
            spec.root = "x"
