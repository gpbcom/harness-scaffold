from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Mapping, Optional, Sequence

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.model.extension.registry.source.lock.lock import PackLock
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML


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
def publish_index(local_source: Callable[[str], LocalSource]) -> Callable[..., str]:
    """Publish a pack index tagged ``v1`` whose entries map a name to its withdrawal reason, and give its URL."""

    def publish(entries: Mapping[str, Optional[str]], signing: str = "trusted") -> str:
        packs = []
        for name, reason in entries.items():
            entry = {"name": name, "kind": "rule", "source": f"https://example.com/{name}.git", "owner": "Acme"}
            if reason is not None:
                entry["withdrawn"] = reason
            packs.append(entry)
        source = local_source("index").with_file("hscaffold-index.yaml", yaml.safe_dump({"packs": packs}))
        return source.tag("v1", signing=signing).url

    return publish


@pytest.fixture
def configure() -> Callable[..., Path]:
    """Write a harness.yaml whose ``packs.index`` lists the URLs at ``v1``, or with no ``packs`` key for ``None``."""

    def write(root: Path, urls: Optional[Sequence[str]]) -> Path:
        text = HARNESS_YAML
        if urls is not None:
            text += yaml.safe_dump({"packs": {"index": [{"url": url, "tag": "v1"} for url in urls]}})
        path = root / "harness.yaml"
        path.write_text(text, encoding="utf-8")
        return path

    return write


@pytest.fixture
def pin() -> Callable[[Path, Mapping[str, Optional[str]]], None]:
    """Write a hscaffold.lock whose rule pins map a name to the URL of its index at ``v1``, or to no index."""

    def write(root: Path, pins: Mapping[str, Optional[str]]) -> None:
        packs = []
        for name, url in pins.items():
            data = {
                "kind": "rule",
                "name": name,
                "source": f"https://example.com/{name}.git",
                "version": "1.0.0",
                "engine": ">=0.4",
                "signature": PackPin.UNSIGNED,
                "hash": "sha256:" + "0" * 64,
            }
            if url is not None:
                data["index"] = f"{url}@v1"
            packs.append(PackPin.model_validate(data))
        PackLockFile().write(root, PackLock(packs=packs))

    return write
