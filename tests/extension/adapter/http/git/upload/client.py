from __future__ import annotations

# Standard library imports
from typing import ClassVar, Tuple

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.http.git import GitHostClient
from hscaffold.model.core.credential.enums import CredentialName
from hscaffold.model.core.credential.token.token import CredentialToken


class UploadingClient(GitHostClient):
    """The smallest client of a Git host, on the address of a local server, with ``localhost`` as its upload host.

    Attributes:
        ADAPTER_ID (ClassVar[str]): The id the errors name.
        SERVICE (ClassVar[str]): The name of the service.
        CREDENTIAL (ClassVar[CredentialName]): The credential the token is read from.
        UPLOAD_HOSTS (ClassVar[Tuple[str, ...]]): The host that may receive an upload besides the API one.
        TOKEN (ClassVar[str]): The token of the stand-in credential store.
    """

    ADAPTER_ID: ClassVar[str] = "uploading"
    SERVICE: ClassVar[str] = "Uploading"
    CREDENTIAL: ClassVar[CredentialName] = CredentialName.GITHUB
    UPLOAD_HOSTS: ClassVar[Tuple[str, ...]] = ("localhost",)
    TOKEN: ClassVar[str] = "stand-in-upload-token"

    def __init__(self, address: str) -> None:
        store = CredentialStore(environment={CredentialToken.variable_of(self.CREDENTIAL): self.TOKEN}, masks=[])
        super().__init__(address, address, store, timeout_s=5.0, retries_max=0)
