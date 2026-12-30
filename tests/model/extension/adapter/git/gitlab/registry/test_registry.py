from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.extension.adapter.git.gitlab.registry.exception import (
    SEGitLabPackageRegistryInvalidKind,
    SEGitLabPackageRegistryInvalidPackage,
)
from hscaffold.model.extension.adapter.git.gitlab.registry.registry import GitLabPackageRegistry


def valid_data() -> Dict[str, JsonValue]:
    return {"kind": "nuget", "package": "artefacts"}


class TestGitLabPackageRegistry:
    def test_defaults(self) -> None:
        assert GitLabPackageRegistry.model_fields["kind"].is_required()
        assert GitLabPackageRegistry.model_fields["package"].is_required()
        with pytest.raises(ValidationError):
            GitLabPackageRegistry.model_validate({})

    def test_full_valid_construction(self) -> None:
        registry = GitLabPackageRegistry.model_validate({"kind": " nuget ", "package": " artefacts "})

        assert registry.kind == "nuget"
        assert registry.package == "artefacts"

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("kind", SEGitLabPackageRegistryInvalidKind),
            ("package", SEGitLabPackageRegistryInvalidPackage),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        """The fields have no default, so ``None`` is refused."""
        with pytest.raises(exception):
            GitLabPackageRegistry.model_validate({**valid_data(), field: None})

    @pytest.mark.parametrize("value", ["", "   ", 3, True, "a/b", "/", ["release"]])
    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("kind", SEGitLabPackageRegistryInvalidKind),
            ("package", SEGitLabPackageRegistryInvalidPackage),
        ],
    )
    def test_rejects_bad_values(self, field: str, exception: Type[Exception], value: JsonValue) -> None:
        with pytest.raises(exception):
            GitLabPackageRegistry.model_validate({**valid_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GitLabPackageRegistry.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        registry = GitLabPackageRegistry.model_validate(valid_data())

        assert GitLabPackageRegistry.model_validate(registry.model_dump()) == registry
        assert GitLabPackageRegistry.model_validate_json(registry.model_dump_json()) == registry

    def test_the_model_is_frozen(self) -> None:
        registry = GitLabPackageRegistry.model_validate(valid_data())

        with pytest.raises(ValidationError):
            registry.package = "other"

    def test_the_shipped_section_loads(self) -> None:
        assert GitLabPackageRegistry.SECTION == "gitlab-package-registry"

        registry = GitLabPackageRegistry.model_validate(AppConfigFile().section(GitLabPackageRegistry.SECTION))

        assert registry.kind == "generic"
        assert registry.package == "release"
