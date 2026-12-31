from __future__ import annotations

import time
from typing import ClassVar, Dict, List, Optional, Tuple

from pydantic import JsonValue

from hscaffold.extension.adapter.http.pm import ProjectToolClient
from hscaffold.model.core.credential.enums import CredentialName


class SampleClient(ProjectToolClient):
    ADAPTER_ID: ClassVar[str] = "sample"
    SERVICE: ClassVar[str] = "Sample"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.LINEAR
    sent_s: Optional[List[float]] = None

    async def read(self, operation: str = "read") -> JsonValue:
        headers = {"Authorization": self._token(operation)}
        status, _, raw = await self._send_async(operation, "GET", self.address + "/secret-path", headers)
        return self._decoded(operation, status, raw)

    async def _exchange(
        self, operation: str, method: str, url: str, headers: Dict[str, str], data: Optional[bytes]
    ) -> Tuple[int, Dict[str, str], bytes]:
        if self.sent_s is None:
            self.sent_s = []
        self.sent_s.append(time.monotonic())
        return await super()._exchange(operation, method, url, headers, data)
