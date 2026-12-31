"""Local company configurations, signed with real keys, and the projects that extend them."""

from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable, Dict, List, Mapping, Optional, Sequence, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.tty import TtyProbe

ENGINE = "0.5.0"
RANGE = ">=0.4,<0.6"
UNFIT_RANGE = ">=9,<10"
NAME = "acme"
LICENCE = "MIT"
PROJECT_YAML = (
    "project:\n"
    "  name: acme-api\n"
    "  description: Billing API for Acme\n"
    "languages:\n"
    "- python\n"
    "git:\n"
    "  host: github\n"
    "  main-branch: main\n"
    "  development-branch: develop\n"
    "project-management:\n"
    "  tool: jira\n"
    "  site: https://acme.atlassian.net\n"
    "  project: PRJ\n"
    "ai-tools:\n"
    "- id: claude-code\n"
    "  scope: project\n"
    "modules:\n"
    "  tickets: true\n"
    "  specs: true\n"
    "  board: true\n"
    "  rules: true\n"
    "  qa: false\n"
)
SETTINGS = "release:\n  artefacts-dir: dist\n"
OVERRIDES: Dict[str, str] = {"CLAUDE.md": "company\n"}


def signing_world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], LocalSource]:
    """Point Git at a configuration that trusts one new key, and give a builder of local repositories."""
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


def publish(
    source: LocalSource,
    version: str,
    settings: str = SETTINGS,
    overrides: Optional[Mapping[str, str]] = None,
    lock: Optional[str] = None,
    engine: str = RANGE,
    signing: str = LocalSource.TRUSTED,
) -> LocalSource:
    """Tag one version of a company configuration, whose overrides are exactly the ones given."""
    wanted = {f"overrides/{path}": text for path, text in (OVERRIDES if overrides is None else overrides).items()}
    for path in [item for item in source.files if item.startswith("overrides/") and item not in wanted]:
        del source.files[path]
        (source.folder / path).unlink()
    manifest = f"kind: company\nname: {NAME}\nengine: '{engine}'\nlicence: {LICENCE}\n"
    source.with_file(LocalSource.MANIFEST, manifest).with_file("harness.yaml", settings)
    for path, text in wanted.items():
        source.with_file(path, text)
    if lock is not None:
        source.with_file("hscaffold.lock", lock)
    return source.tag(version, signing)


def a_rule_pack(build: Callable[[str], LocalSource], folder: str, name: str = "demo") -> LocalSource:
    source = build(folder).with_manifest("rule", name, RANGE).with_file("rules/one.md", f"{folder}\n")
    return source.tag("1.0.0")


def engine_source(root: Path) -> PackSource:
    return PackSource(root, engine_version=ENGINE)


def install_pack(root: Path, source: LocalSource, kind: PackKind, version: str = "1.0.0") -> PackPin:
    packs = engine_source(root)
    return packs.install(run(packs.preview(kind, source.url, version)))


def lock_of(scratch: Path, packs: Sequence[Tuple[PackKind, LocalSource]]) -> str:
    """Give the text of a real lock that pins the packs, made in a scratch project."""
    for kind, source in packs:
        install_pack(scratch, source, kind)
    return (scratch / PackLockFile.FILE_NAME).read_text(encoding="utf-8")


def a_project(root: Path, extends: Optional[str] = None, extra: str = "") -> Path:
    root.mkdir(parents=True, exist_ok=True)
    line = f"extends: {extends}\n" if extends else ""
    (root / "harness.yaml").write_bytes((PROJECT_YAML + extra + line).encode("utf-8"))
    return root


def extending_project(root: Path, company: LocalSource, version: str = "1.0.0", extra: str = "") -> Path:
    """Make a project that extends a company configuration installed at a version."""
    a_project(root, f"{company.url}@{version}", extra)
    install_pack(root, company, PackKind.COMPANY, version)
    return root


def a_console(answers: str = "", interactive: bool = True) -> Tuple[TerminalConsole, TtyProbe]:
    probe = TtyProbe(answers=answers, interactive=interactive)
    return TerminalConsole(probe=probe), probe


def versions_of(root: Path) -> Dict[str, str]:
    return {pin.name: pin.version for pin in engine_source(root).pinned()}


def checkouts(root: Path) -> List[str]:
    return sorted(path.name for path in (root / ".hscaffold").glob("pack-*"))


def contents(root: Path) -> Dict[str, bytes]:
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}
