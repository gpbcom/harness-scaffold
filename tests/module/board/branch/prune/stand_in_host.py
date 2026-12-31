from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError


class StandInHost(PlainGitAdapter):
    """Plain Git that refuses to delete the branches it was given, and notes whether a bundle was already written."""

    def __init__(self, config: GitConfig, root: Path, refused: Optional[List[str]] = None) -> None:
        super().__init__(config, root=root)
        self.refused = refused if refused is not None else []
        self.bundle_existed: List[bool] = []
        self.attempts: List[str] = []

    async def _delete_branch(self, name: str) -> Optional[Degradation]:
        backups = self.root / ".git" / "hscaffold" / "backups"
        self.bundle_existed.append(backups.is_dir() and any(backups.iterdir()))
        self.attempts.append(name)
        if name in self.refused:
            raise SEGitHostRefusedError(
                self.ID,
                "delete_branch",
                f"The host refuses to delete {name}.",
                "Delete it on the host by hand.",
            )
        return await super()._delete_branch(name)
