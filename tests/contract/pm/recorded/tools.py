from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Type

# First-party imports
from hscaffold.adapter.pm.linear.graphql.client import LinearGraphqlClient
from hscaffold.adapter.pm.linear.linear import LinearAdapter
from hscaffold.adapter.pm.project_tool import ProjectToolAdapter
from hscaffold.credential.store import CredentialStore
from hscaffold.model.config.pm.config import ProjectManagementConfig
from hscaffold.model.pm.column.mapping.mapping import ColumnMapping
from tests.contract.pm.linear.fake.server import LinearStandIn
from tests.credential.keyring.stand_in_keyring import StandInKeyring


class RecordedTools:
    """Builds adapters bound to the recorded API of their tool, and closes the stand-ins it started."""

    RECORDING = Path(__file__).resolve().parents[1] / "linear" / "recording" / "workspace.json"

    def __init__(self) -> None:
        self.stand_ins: List[LinearStandIn] = []

    def build(self, adapter_class: Type[ProjectToolAdapter], mapping: ColumnMapping) -> ProjectToolAdapter:
        if adapter_class.ID != "linear":
            return adapter_class(mapping=mapping)
        stand_in = LinearStandIn(self.RECORDING)
        stand_in.listen()
        self.stand_ins.append(stand_in)
        store = CredentialStore(
            environment={"HSCAFFOLD_LINEAR_TOKEN": LinearStandIn.TOKEN}, backend=StandInKeyring(), masks=[]
        )
        return LinearAdapter(
            project=ProjectManagementConfig.model_validate({"tool": "linear", "project": "ENG"}),
            mapping=mapping,
            client=LinearGraphqlClient(endpoint=stand_in.url, store=store, retry_wait_s=0.0),
        )

    def close(self) -> None:
        for stand_in in self.stand_ins:
            stand_in.close()
        self.stand_ins = []
