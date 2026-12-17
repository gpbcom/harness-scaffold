from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import Callable, Iterator, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.entry_point import EntryPointScanner
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.extension.registry.throw_away_package import ThrowAwayPackage
from tests.module.lifecycle.tty import TtyProbe

MULTI = "tests.module.setup.wizard.step.language.fake.multi_toolchain_pack:MultiToolchainPack"
SINGLE = "tests.module.setup.wizard.step.language.fake.single_toolchain_pack:SingleToolchainPack"


@pytest.fixture
def site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    folder = tmp_path / "site"
    folder.mkdir()
    monkeypatch.syspath_prepend(str(folder))
    yield folder
    root = str(folder.resolve())
    for name, module in list(sys.modules.items()):
        file = getattr(module, "__file__", None)
        if file and str(Path(file).resolve()).startswith(root):
            del sys.modules[name]


@pytest.fixture
def registry(site: Path) -> Registry:
    group = RegistryKind.LANGUAGE_PACK.group
    ThrowAwayPackage(site, "fake-packs").declare(group, "multi", MULTI).declare(group, "solo", SINGLE).install()
    return Registry(scanner=EntryPointScanner(paths=[str(site)]))


@pytest.fixture
def empty_registry(tmp_path: Path) -> Registry:
    folder = tmp_path / "empty"
    folder.mkdir()
    return Registry(scanner=EntryPointScanner(paths=[str(folder)]))


@pytest.fixture
def console_for() -> Callable[[str], Tuple[TerminalConsole, TtyProbe]]:
    def build(answers: str) -> Tuple[TerminalConsole, TtyProbe]:
        probe = TtyProbe(answers=answers)
        return TerminalConsole(probe=probe), probe

    return build


@pytest.fixture
def tool_folder(tmp_path: Path) -> str:
    folder = tmp_path / "bin"
    folder.mkdir()
    for tool in ("alpha", "npm", "npx", "jest", "solo-pm"):
        program = folder / (f"{tool}.cmd" if sys.platform == "win32" else tool)
        program.write_text("#!/bin/sh\n", encoding="utf-8")
        program.chmod(0o755)
    return str(folder)
