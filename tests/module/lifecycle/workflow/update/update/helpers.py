from __future__ import annotations

# Standard library imports
import os
import stat
import sys
from asyncio import run
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.extension.registry.source.lock.lock import PackLockFile
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.extension.registry.source.store.store import PackStore
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from hscaffold.model.extension.registry.source.preview.preview import PackPreview
from hscaffold.module.lifecycle.workflow.update.update import WorkflowUpdate
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.tty import TtyProbe

ENGINE = "0.5.0"
RANGE = ">=0.4,<0.6"
LATER_RANGE = ">=0.7"
FIRST = "1.0.0"
NEWER = "1.1.0"
WORKFLOW_NAME = "team"
CATALOGUE_NAME = "acme"
FIRST_TURNS = 40
NEWER_TURNS = 55
CANNOT_DENY_WRITES = sys.platform == "win32" or os.geteuid() == 0


def workflow_text(name: str, version: str = "1", turns: int = FIRST_TURNS) -> str:
    """The shipped ``default`` pack under another name, every control kept."""
    pack = WorkflowPackFile(version=ENGINE).read("default")
    data = pack.model_dump(mode="json", by_alias=True, exclude_none=True)
    data["name"] = name
    data["version"] = version
    plan = next(step for step in data["steps"] if step["name"] == "plan")
    plan["max-turns"] = turns
    return yaml.safe_dump(data, sort_keys=False)


def catalogue_text(provider: str, newer: bool = False) -> str:
    models: List[JsonValue] = [
        {
            "name": f"{provider}-{size}",
            "turn-limit": 40,
            "context-tokens": 100000,
            "input-usd-per-token": 0.000003,
            "output-usd-per-token": 0.000015,
        }
        for size in ("large", "medium", "small")
    ]
    data: Dict[str, JsonValue] = {
        "provider": provider,
        "version": "2" if newer else "1",
        "reasoning-kind": "effort",
        "tiers": {"strong": f"{provider}-large", "mid": f"{provider}-medium", "light": f"{provider}-small"},
        "reasoning": {"low": "low", "medium": "medium", "high": "high"},
        "models": models,
    }
    if newer:
        data["tiers"] = {"strong": f"{provider}-medium", "mid": f"{provider}-medium", "light": f"{provider}-small"}
        data["reasoning"] = {"low": "low", "medium": "medium", "high": "very-high"}
        models[0] = {
            "name": f"{provider}-large",
            "turn-limit": 60,
            "context-tokens": 100000,
            "input-usd-per-token": 0.000004,
            "output-usd-per-token": 0.000015,
        }
    return yaml.safe_dump(data, sort_keys=False)


def publish(
    source: LocalSource,
    kind: PackKind,
    name: str,
    text: str,
    tag: str,
    signing: str = "trusted",
    engine: str = RANGE,
) -> LocalSource:
    return source.with_manifest(kind.value, name, engine).with_file(f"{name}.yaml", text).tag(tag, signing)


def pin_first(root: Path, kind: PackKind, source: LocalSource) -> PackPin:
    packs = PackSource(root, ENGINE)
    return packs.install(run(packs.preview(kind, source.url, FIRST)))


def pinned_workflow(
    local_source: Callable[[str], LocalSource], root: Path, name: str = WORKFLOW_NAME, folder: str = "workflow"
) -> LocalSource:
    source = publish(local_source(folder), PackKind.WORKFLOW, name, workflow_text(name), FIRST)
    pin_first(root, PackKind.WORKFLOW, source)
    return source


def pinned_catalogue(
    local_source: Callable[[str], LocalSource], root: Path, name: str = CATALOGUE_NAME, folder: str = "catalogue"
) -> LocalSource:
    source = publish(local_source(folder), PackKind.CATALOGUE, name, catalogue_text(name), FIRST)
    pin_first(root, PackKind.CATALOGUE, source)
    return source


def offer_workflow(
    source: LocalSource,
    name: str = WORKFLOW_NAME,
    signing: str = "trusted",
    engine: str = RANGE,
    extra: str = "",
) -> None:
    text = workflow_text(name, "2", NEWER_TURNS) + extra
    publish(source, PackKind.WORKFLOW, name, text, NEWER, signing, engine)


def offer_catalogue(source: LocalSource, name: str = CATALOGUE_NAME) -> None:
    publish(source, PackKind.CATALOGUE, name, catalogue_text(name, newer=True), NEWER)


def build_update(
    root: Path,
    answers: str = "",
    interactive: bool = True,
    dry_run: bool = False,
    assume_yes: bool = False,
    source: Optional[PackSource] = None,
) -> Tuple[WorkflowUpdate, TtyProbe]:
    probe = TtyProbe(answers=answers, interactive=interactive)
    update = WorkflowUpdate(
        root,
        ENGINE,
        dry_run=dry_run,
        assume_yes=assume_yes,
        console=TerminalConsole(probe=probe),
        source=source,
    )
    return update, probe


def printed(probe: TtyProbe) -> str:
    """The output with every run of spaces and line breaks made one space, so wrapping does not matter."""
    return " ".join(probe.output.getvalue().split())


def pin_of(root: Path, kind: PackKind, name: str) -> PackPin:
    pin = PackLockFile().read(root).find(kind, name)
    assert pin is not None
    return pin


def tree(root: Path) -> Dict[str, Tuple[Optional[bytes], int]]:
    """Every file of a folder with its bytes and modification time, and every folder with None."""
    result: Dict[str, Tuple[Optional[bytes], int]] = {}
    for path in sorted(root.rglob("*")):
        key = path.relative_to(root).as_posix()
        result[key] = (path.read_bytes(), path.stat().st_mtime_ns) if path.is_file() else (None, 0)
    return result


def contents(root: Path) -> Dict[str, Optional[bytes]]:
    """The bytes of the lock and of every file and folder of the pack store."""
    found = {key: value[0] for key, value in tree(root).items()}
    return {
        key: value
        for key, value in found.items()
        if key == PackLockFile.FILE_NAME or key.startswith(".hscaffold/packs")
    }


def leftovers(root: Path) -> List[str]:
    """The temporary checkouts and snapshots left beside the pack store."""
    folder = root / ".hscaffold"
    if not folder.exists():
        return []
    return sorted(item.name for item in folder.iterdir() if item.name.startswith(("pack-", "snapshot-")))


class ReadOnlyStoreSource(PackSource):
    """A real source whose store folder of one kind is read-only while a pack of that kind is installed.

    The permission comes back right after, so that only the install fails, not what puts the files back.
    """

    def __init__(self, root: Path, failing: PackKind) -> None:
        super().__init__(root, ENGINE)
        self.failing = failing

    ############################
    # Publicly Exposed Methods #
    ############################

    def install(self, preview: PackPreview, trusted_name: Optional[str] = None) -> PackPin:
        if preview.pin.kind != self.failing:
            return super().install(preview, trusted_name)
        folder = PackStore(self.root).folder(preview.pin.kind, preview.pin.name).parent
        mode = stat.S_IMODE(folder.stat().st_mode)
        folder.chmod(stat.S_IRUSR | stat.S_IXUSR)
        try:
            return super().install(preview, trusted_name)
        finally:
            folder.chmod(mode)
