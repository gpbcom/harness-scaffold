from __future__ import annotations

# Standard library imports
from pathlib import Path


class AdapterSuite:
    """Where a registered adapter runs its contract suite.

    Notes:
        - A first-party adapter that calls a real service runs the contract against its own recording, in the test
          folder that mirrors its package: ``hscaffold.extension.adapter.pm.jira.adapter`` runs in
          ``tests/contract/pm/jira/`` when that folder holds a ``conftest.py``.
        - The generic suite leaves such an adapter out, since it would build it with no recording and reach the real
          service.
    """

    def __init__(self, package: str, root: Path) -> None:
        self.package = package
        self.root = root

    def has_own(self, adapter: type) -> bool:
        module = adapter.__module__
        if not module.startswith(self.package + "."):
            return False
        parts = module[len(self.package) + 1 :].split(".")[:-1]
        return bool(parts) and (self.root.joinpath(*parts) / "conftest.py").is_file()
