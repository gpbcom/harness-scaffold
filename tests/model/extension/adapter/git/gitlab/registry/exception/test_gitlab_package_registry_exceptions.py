from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.git.gitlab.registry import exception as registry_exception
from hscaffold.model.extension.adapter.git.gitlab.registry.exception import (
    SEGitLabPackageRegistryInvalidKind,
    SEGitLabPackageRegistryInvalidPackage,
    SEInvalidGitLabPackageRegistryException,
)


class TestGitLabPackageRegistryExceptions:
    def test_the_base_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidGitLabPackageRegistryException, SEInvalidModelException)

    @pytest.mark.parametrize(
        "exception",
        [
            SEGitLabPackageRegistryInvalidKind,
            SEGitLabPackageRegistryInvalidPackage,
        ],
    )
    def test_each_exception_subclasses_the_base(self, exception: Type[SEInvalidGitLabPackageRegistryException]) -> None:
        assert issubclass(exception, SEInvalidGitLabPackageRegistryException)

    def test_the_package_re_exports_every_exception_in_a_sorted_list(self) -> None:
        assert registry_exception.__all__ == [
            "SEGitLabPackageRegistryInvalidKind",
            "SEGitLabPackageRegistryInvalidPackage",
            "SEInvalidGitLabPackageRegistryException",
        ]
