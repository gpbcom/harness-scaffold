from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.root.exception import (
    SEInvalidScopeRootsException,
    SEScopeRootsInvalidHome,
    SEScopeRootsInvalidProject,
)
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots

Values = Dict[str, Optional[JsonValue]]


class TestScopeRoots:
    @pytest.fixture
    def values(self) -> Values:
        return {"project": "/work/app", "home": "/home/ana"}

    def test_defaults(self) -> None:
        assert ScopeRoots.model_fields["project"].is_required()
        assert ScopeRoots.model_fields["home"].is_required()

    def test_full_valid_construction(self, values: Values) -> None:
        roots = ScopeRoots.model_validate(values)
        assert roots.project == Path("/work/app")
        assert roots.home == Path("/home/ana")

    def test_a_path_is_accepted_as_well_as_a_string(self, tmp_path: Path) -> None:
        roots = ScopeRoots.model_validate({"project": tmp_path, "home": tmp_path / "home"})
        assert roots.project == tmp_path
        assert roots.home == tmp_path / "home"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("project", SEScopeRootsInvalidProject), ("home", SEScopeRootsInvalidHome)],
    )
    def test_none_is_refused_as_there_is_no_default(
        self, values: Values, field: str, exception: Type[SEInvalidScopeRootsException]
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            ScopeRoots.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("project", "", SEScopeRootsInvalidProject),
            ("project", "   ", SEScopeRootsInvalidProject),
            ("project", 3, SEScopeRootsInvalidProject),
            ("project", True, SEScopeRootsInvalidProject),
            ("home", "", SEScopeRootsInvalidHome),
            ("home", "   ", SEScopeRootsInvalidHome),
            ("home", 3, SEScopeRootsInvalidHome),
            ("home", True, SEScopeRootsInvalidHome),
        ],
    )
    def test_rejects_bad_values(
        self, values: Values, field: str, value: Optional[JsonValue], exception: Type[SEInvalidScopeRootsException]
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            ScopeRoots.model_validate(values)

    def test_every_exception_is_a_scope_roots_exception(self) -> None:
        assert issubclass(SEScopeRootsInvalidHome, SEInvalidScopeRootsException)
        assert issubclass(SEScopeRootsInvalidProject, SEInvalidScopeRootsException)

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            ScopeRoots.model_validate(values)

    def test_the_project_scope_is_rooted_at_the_project(self, values: Values) -> None:
        assert ScopeRoots.model_validate(values).of(AiToolScope.PROJECT) == Path("/work/app")

    def test_the_global_scope_is_rooted_at_the_home(self, values: Values) -> None:
        assert ScopeRoots.model_validate(values).of(AiToolScope.GLOBAL) == Path("/home/ana")

    def test_round_trip(self, values: Values) -> None:
        roots = ScopeRoots.model_validate(values)
        assert ScopeRoots.model_validate(roots.model_dump(mode="json")) == roots
