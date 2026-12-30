from __future__ import annotations

from typing import ClassVar

from pydantic import JsonValue

from hscaffold.extension.adapter.http.pm import ProjectToolClient
from hscaffold.model.core.credential.enums import CredentialName


class SampleClient(ProjectToolClient):
    ADAPTER_ID: ClassVar[str] = "sample"
    SERVICE: ClassVar[str] = "Sample"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.LINEAR

    def read(self, operation: str = "read") -> JsonValue:
        headers = {"Authorization": self._token(operation)}
        status, _, raw = self._send(operation, "GET", self.address + "/secret-path", headers)
        return self._decoded(operation, status, raw)

    async def read_async(self, operation: str = "read") -> JsonValue:
        headers = {"Authorization": self._token(operation)}
        status, _, raw = await self._send_async(operation, "GET", self.address + "/secret-path", headers)
        return self._decoded(operation, status, raw)
