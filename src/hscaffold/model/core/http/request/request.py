from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Mapping, Optional, Tuple, Union

# Third-party imports
from pydantic import BaseModel, ConfigDict, Field, JsonValue, field_serializer, field_validator

# First-party imports
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.core.http.enums import HttpMethod
from hscaffold.model.core.http.request.exception import (
    SEHttpRequestInvalidAddress,
    SEHttpRequestInvalidBody,
    SEHttpRequestInvalidHeaders,
    SEHttpRequestInvalidMethod,
    SEHttpRequestInvalidTimeoutS,
    SEHttpRequestInvalidTrustEnv,
)


class HttpRequest(BaseModel):
    """One HTTP request as the engine sends it.

    Attributes:
        model_config (ConfigDict): Unknown keys refused, and frozen.
        TIMEOUT_S_MIN (ClassVar[float]): The bound a timeout must be above, in seconds.
        TIMEOUT_S_MAX (ClassVar[float]): The longest timeout, in seconds.
        method (HttpMethod): The method of the request.
        address (str): Where the request is sent.
        headers (List[TextEntry]): The headers, each name once, in the order given.
        body (Optional[bytes]): The bytes sent, if any.
        timeout_s (float): How long the request may take, in seconds.
        trust_env (bool): Whether the proxy and certificate variables of the environment apply.

    Notes:
        - **No refusal of the address, the headers or the body quotes the value given**, which may hold a credential.
        - The scheme of the address is not checked here.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    TIMEOUT_S_MIN: ClassVar[float] = 0.0
    TIMEOUT_S_MAX: ClassVar[float] = 3600.0

    method: HttpMethod = Field(description="The method of the request.")
    address: str = Field(description="Where the request is sent.")
    headers: List[TextEntry] = Field(default=[], description="The headers, by name.")
    body: Optional[bytes] = Field(default=None, description="The bytes sent, if any.")
    timeout_s: float = Field(default=30.0, description="How long the request may take, in seconds.")
    trust_env: bool = Field(
        default=False, description="Whether the proxy and certificate variables of the environment apply."
    )

    @field_validator("method", mode="before")
    def validate_method(cls, value: JsonValue) -> HttpMethod:
        """Check the method.

        Args:
            value (JsonValue): The raw method, a member or its name in any case.

        Returns:
            HttpMethod: The member.

        Raises:
            SEHttpRequestInvalidMethod: If it is not one of the methods.
        """
        if isinstance(value, str):
            name = value.strip().lower()
            if name in [method.value for method in HttpMethod]:
                return HttpMethod(name)
        raise SEHttpRequestInvalidMethod(
            f"Invalid method: {value!r}.",
            f"Must be one of {', '.join(method.value for method in HttpMethod)}.",
        )

    @field_validator("address", mode="before")
    def validate_address(cls, value: JsonValue) -> str:
        """Check the address.

        Args:
            value (JsonValue): The raw address.

        Returns:
            str: The stripped address.

        Raises:
            SEHttpRequestInvalidAddress: If it is not a string, or is empty.
        """
        if isinstance(value, str) and value.strip():
            return value.strip()
        raise SEHttpRequestInvalidAddress("Invalid address.", "Must be a non-empty string.")

    @field_validator("headers", mode="before")
    def validate_headers(cls, value: Union[JsonValue, List[TextEntry]]) -> List[TextEntry]:
        """Check the headers.

        Args:
            value (Union[JsonValue, List[TextEntry]]): The raw mapping of names to values, the raw list of entries or
                of their mappings, or None.

        Returns:
            List[TextEntry]: The entries with stripped names, in the order given, or an empty list.

        Raises:
            SEHttpRequestInvalidHeaders: If it does not hold distinct non-empty names with strings.
        """
        if value is None:
            return []
        pairs: Optional[List[Tuple[JsonValue, JsonValue]]] = None
        size = 0
        if isinstance(value, Mapping):
            size = len(value)
            pairs = list(value.items())
        elif isinstance(value, list):
            size = len(value)
            pairs = [
                (item.key, item.value) if isinstance(item, TextEntry) else (item["key"], item["value"])
                for item in value
                if isinstance(item, TextEntry) or (isinstance(item, Mapping) and set(item) == {"key", "value"})
            ]
        if pairs is not None and len(pairs) == size:
            headers = {
                name.strip(): text
                for name, text in pairs
                if isinstance(name, str) and name.strip() and isinstance(text, str)
            }
            if len(headers) == len(pairs):
                return [TextEntry(key=name, value=text) for name, text in headers.items()]
        raise SEHttpRequestInvalidHeaders(
            "Invalid headers.",
            "Must be a mapping of distinct non-empty names to strings, or a list of such entries.",
        )

    @field_serializer("headers")
    def serialize_headers(self, headers: List[TextEntry]) -> Dict[str, str]:
        """Write the headers back as a mapping.

        Args:
            headers (List[TextEntry]): The entries.

        Returns:
            Dict[str, str]: The values by name, in the order of the entries.
        """
        return {entry.key: entry.value for entry in headers}

    @field_validator("body", mode="before")
    def validate_body(cls, value: Union[JsonValue, bytes]) -> Optional[bytes]:
        """Check the body.

        Args:
            value (Union[JsonValue, bytes]): The raw body, or None.

        Returns:
            Optional[bytes]: The bytes, or None.

        Raises:
            SEHttpRequestInvalidBody: If it is neither None nor bytes.
        """
        if value is None or isinstance(value, bytes):
            return value
        raise SEHttpRequestInvalidBody("Invalid body.", "Must be bytes, or left out.")

    @field_validator("timeout_s", mode="before")
    def validate_timeout_s(cls, value: JsonValue) -> float:
        """Check the timeout.

        Args:
            value (JsonValue): The raw number of seconds, or None.

        Returns:
            float: The number of seconds, or the default.

        Raises:
            SEHttpRequestInvalidTimeoutS: If it is not a number within its bounds.
        """
        if value is None:
            return 30.0
        if (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and cls.TIMEOUT_S_MIN < value <= cls.TIMEOUT_S_MAX
        ):
            return float(value)
        raise SEHttpRequestInvalidTimeoutS(
            f"Invalid timeout_s: {value!r}.",
            f"Must be a number above {cls.TIMEOUT_S_MIN} and at most {cls.TIMEOUT_S_MAX}.",
        )

    @field_validator("trust_env", mode="before")
    def validate_trust_env(cls, value: JsonValue) -> bool:
        """Check whether the environment applies.

        Args:
            value (JsonValue): The raw boolean, or None.

        Returns:
            bool: The boolean, or the default.

        Raises:
            SEHttpRequestInvalidTrustEnv: If it is not a boolean.
        """
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        raise SEHttpRequestInvalidTrustEnv(f"Invalid trust_env: {value!r}.", "Must be true or false.")
