from __future__ import annotations

from logging import Logger, getLogger
from typing import Dict, List, Union

import pytest

from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.registry.enums import RegistryKind


class TestPythonPackDescription:
    def _description(self) -> PackDescription:
        return PythonPack().describe()

    def test_describe_returns_a_pack_description(self) -> None:
        assert isinstance(self._description(), PackDescription)

    @pytest.mark.parametrize(
        ("field", "expected"),
        [
            ("id", "python"),
            ("name", "Python"),
            ("extensions", [".py"]),
            ("interface_version", LanguagePack.INTERFACE_VERSION),
            ("toolchains", ["default", "poetry"]),
            ("comment_styles", {".py": "hash", ".toml": "hash"}),
        ],
    )
    def test_describe_states_the_python_pack(self, field: str, expected: Union[str, List[str], Dict[str, str]]) -> None:
        assert self._description().model_dump()[field] == expected

    def test_the_interface_version_is_one(self) -> None:
        assert self._description().interface_version == "1"

    def test_the_default_toolchain_comes_first(self) -> None:
        assert self._description().toolchains[0] == PythonPack.DEFAULT_TOOLCHAIN

    def test_the_class_variables_agree_with_describe(self) -> None:
        description = self._description()
        assert description.id == PythonPack.ID
        assert description.name == PythonPack.NAME
        assert list(PythonPack.EXTENSIONS) == description.extensions
        assert list(PythonPack.TOOLCHAINS) == description.toolchains

    def test_two_calls_of_describe_give_equal_answers(self) -> None:
        pack = PythonPack()
        assert pack.describe() == pack.describe()

    def test_the_logger_is_a_logger_by_default(self) -> None:
        assert isinstance(PythonPack().logger, Logger)

    def test_a_logger_given_to_the_constructor_is_stored(self) -> None:
        logger = getLogger("a-given-logger")
        assert PythonPack(logger).logger is logger

    def test_the_registry_lists_the_python_pack(self) -> None:
        registry = Registry(contracts=[LanguagePack.CONTRACT])
        assert "python" in registry.names(RegistryKind.LANGUAGE_PACK)

    def test_the_registry_finds_the_python_pack_class(self) -> None:
        registry = Registry(contracts=[LanguagePack.CONTRACT])
        assert registry.get(RegistryKind.LANGUAGE_PACK, "python") is PythonPack
