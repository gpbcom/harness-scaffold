from __future__ import annotations

# Standard library imports
from asyncio import run
from inspect import iscoroutinefunction
from pathlib import Path
from typing import Callable, Optional

# Third-party imports
import pytest

# First-party imports
from tests.registry.source.local_source import LocalSource


@pytest.fixture
def local_source(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]:
    keys = tmp_path / "keys"
    lines = [
        "[user]",
        f"\tname = {LocalSource.NAME}",
        f"\temail = {LocalSource.EMAIL}",
        "[init]",
        "\tdefaultBranch = main",
        "[commit]",
        "\tgpgsign = false",
        "[tag]",
        "\tgpgsign = false",
    ]
    if LocalSource.available():
        LocalSource.make_keys(keys)
        signers = tmp_path / "allowed-signers"
        public = (keys / f"{LocalSource.TRUSTED}.pub").read_text(encoding="utf-8").strip()
        signers.write_bytes(f'* namespaces="git" {public}\n'.encode())
        lines += ["[gpg]", "\tformat = ssh", '[gpg "ssh"]', f"\tallowedSignersFile = {signers.as_posix()}"]
    configuration = tmp_path / "gitconfig"
    configuration.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(configuration))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")

    def build(name: str) -> LocalSource:
        return LocalSource(tmp_path / "sources" / name)

    return build


@pytest.hookimpl(tryfirst=True)
def pytest_pyfunc_call(pyfuncitem: pytest.Function) -> Optional[bool]:
    if not iscoroutinefunction(pyfuncitem.obj):
        return None
    names = pyfuncitem._fixtureinfo.argnames
    run(pyfuncitem.obj(**{name: pyfuncitem.funcargs[name] for name in names}))
    return True
