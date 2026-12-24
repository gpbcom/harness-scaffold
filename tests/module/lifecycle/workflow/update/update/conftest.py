from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from tests.extension.registry.source.local_source import LocalSource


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


@pytest.fixture
def root(tmp_path: Path) -> Path:
    folder = tmp_path / "project"
    folder.mkdir()
    return folder
