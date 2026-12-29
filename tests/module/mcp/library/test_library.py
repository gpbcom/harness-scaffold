from __future__ import annotations

import sys
from pathlib import Path
from types import ModuleType

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.mcp.exception import SEMcpError, SEMcpLibraryMissing
from hscaffold.module.mcp.library.library import McpLibrary


class TestMcpLibrary:
    ABSENT = "hscaffold_absent_library"

    def _refusal(self, library: McpLibrary) -> SEMcpLibraryMissing:
        with pytest.raises(SEMcpLibraryMissing) as refusal:
            library.require()
        return refusal.value

    def test_the_library_is_the_optional_extra_of_the_package(self) -> None:
        assert McpLibrary.MODULE == "mcp"
        assert McpLibrary.EXTRA == "harness-scaffold[mcp]"

    def test_the_default_library_is_available_as_the_dev_group_installs_it(self) -> None:
        library = McpLibrary()
        assert library.available()
        library.require()

    def test_a_module_of_the_default_library_is_loaded(self) -> None:
        module = McpLibrary().load("mcp.types")
        assert isinstance(module, ModuleType)
        assert module.__name__ == "mcp.types"

    def test_a_missing_library_is_not_available(self) -> None:
        assert not McpLibrary(module=self.ABSENT).available()

    def test_requiring_a_missing_library_names_the_extra_and_how_to_install_it(self) -> None:
        refusal = self._refusal(McpLibrary(module=self.ABSENT))
        assert refusal.cause == "The MCP library is not installed."
        assert refusal.action == (
            "Install the extra: pip install 'harness-scaffold[mcp]', or uv tool install 'harness-scaffold[mcp]'."
        )

    def test_a_missing_library_is_a_failure_of_the_mcp_family(self) -> None:
        refusal = self._refusal(McpLibrary(module=self.ABSENT))
        assert isinstance(refusal, SEMcpError)
        assert refusal.exit_code == ExitCode.FAILURE

    def test_loading_from_a_missing_library_is_refused(self) -> None:
        with pytest.raises(SEMcpLibraryMissing):
            McpLibrary(module=self.ABSENT).load("mcp.types")

    def test_probing_a_library_never_imports_it(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        name = "hscaffold_probed_library"
        source = 'raise RuntimeError("The probe imported the library.")\n'
        (tmp_path / f"{name}.py").write_text(source, encoding="utf-8")
        monkeypatch.syspath_prepend(str(tmp_path))
        library = McpLibrary(module=name)
        assert library.available()
        library.require()
        assert name not in sys.modules
