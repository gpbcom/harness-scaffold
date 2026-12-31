from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple, Union

# First-party imports
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from tests.module.board.release.release.stand_in_host import StandInHost


class AssetHost(StandInHost):
    """The stand-in host, which records every ``create_release`` call and the files its releases hold.

    As the real hosts do, it uploads a file only when the release does not hold its name yet. A ``degraded`` host
    attaches and lists nothing, and the files named in ``refused`` are never held.
    """

    ATTACH_REASON: ClassVar[str] = "The stand-in attaches no file."
    ATTACH_INSTEAD: ClassVar[str] = "Attach the files by hand."
    LIST_REASON: ClassVar[str] = "The stand-in lists no file."
    LIST_INSTEAD: ClassVar[str] = "Check the files on the host."

    def __init__(self, degraded: bool = False, refused: Sequence[str] = ()) -> None:
        super().__init__()
        self.degraded = degraded
        self.refused = set(refused)
        self.releases: List[Tuple[str, str, List[Path]]] = []
        self.held: Dict[str, List[str]] = {}
        self.uploads: List[str] = []

    async def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]:
        if self.degraded:
            return Degradation(operation="create_release", reason=self.ATTACH_REASON, instead=self.ATTACH_INSTEAD)
        held = self.held.setdefault(tag, [])
        for asset in assets:
            assert asset.is_file(), asset
            if asset.name not in held and asset.name not in self.refused:
                held.append(asset.name)
                self.uploads.append(asset.name)
        return None

    async def create_release(
        self, tag: str, notes: str, assets: Optional[Sequence[Path]] = None
    ) -> Optional[Degradation]:
        self.releases.append((tag, notes, list(assets or [])))
        return await super().create_release(tag, notes, assets)

    async def release_assets(self, tag: str) -> Union[List[str], Degradation]:
        if self.degraded:
            return Degradation(operation="release_assets", reason=self.LIST_REASON, instead=self.LIST_INSTEAD)
        return sorted(self.held.get(tag, []))
