from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Tuple

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from tests.module.lifecycle.echo import EchoAdapter


class FolderEchoAdapter(EchoAdapter):
    """The echo adapter, owning the ``.claude`` folder at project scope, so a name clash can be found."""

    TOOL_FOLDERS: ClassVar[Dict[AiToolScope, Tuple[str, ...]]] = {AiToolScope.PROJECT: (".claude",)}
