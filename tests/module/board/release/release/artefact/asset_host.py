from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Union

# First-party imports
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import CheckState
from tests.module.board.release.release.stand_in_host import StandInHost


class AssetHost(StandInHost):
    """The stand-in host, which also keeps the files attached to its releases and holds every secret.

    As the real hosts do, it uploads a file only when the release does not hold its name yet.
    """

    def __init__(self, final: CheckState = CheckState.SUCCESS) -> None:
        super().__init__(final=final)
        self.uploads: List[str] = []

    async def _attach_assets(self, tag: str, assets: List[Path]) -> Optional[Degradation]:
        held = self.attached.setdefault(tag, [])
        for asset in assets:
            assert asset.is_file(), asset
            if asset.name not in [path.name for path in held]:
                held.append(asset)
                self.uploads.append(asset.name)
        return None

    async def release_assets(self, tag: str) -> Union[List[str], Degradation]:
        return sorted(path.name for path in self.attached.get(tag, []))

    async def secret_exists(self, name: str) -> Union[bool, Degradation]:
        return True
