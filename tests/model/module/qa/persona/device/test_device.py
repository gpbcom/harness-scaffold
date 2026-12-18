from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.persona.device.device import PersonaDevice
from hscaffold.model.module.qa.persona.device.exception import (
    SEInvalidPersonaDeviceException,
    SEPersonaDeviceInvalidTerminal,
    SEPersonaDeviceInvalidViewport,
    SEPersonaDeviceNoSize,
)


def a_device(**changes: JsonValue) -> PersonaDevice:
    data: Dict[str, JsonValue] = {"viewport": [1366, 768]}
    data.update(changes)
    return PersonaDevice.model_validate(data)


class TestPersonaDevice:
    def test_defaults(self) -> None:
        device = PersonaDevice(terminal=(80, 24))
        assert device.viewport is None

    def test_neither_size_is_refused(self) -> None:
        with pytest.raises(SEPersonaDeviceNoSize):
            PersonaDevice.model_validate({})

    def test_full_valid_construction(self) -> None:
        device = PersonaDevice(viewport=(1366, 768), terminal=(120, 40))
        assert (device.viewport, device.terminal) == ((1366, 768), (120, 40))

    def test_a_terminal_alone_is_accepted(self) -> None:
        assert a_device(viewport=None, terminal=[80, 24]).terminal == (80, 24)

    def test_none_becomes_the_default(self) -> None:
        device = a_device(terminal=None)
        assert device.terminal is None
        assert device.viewport == (1366, 768)

    def test_none_for_both_sizes_is_refused(self) -> None:
        with pytest.raises(SEPersonaDeviceNoSize):
            a_device(viewport=None, terminal=None)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("viewport", [0, 768], SEPersonaDeviceInvalidViewport),
            ("viewport", [1366, -1], SEPersonaDeviceInvalidViewport),
            ("viewport", [1366], SEPersonaDeviceInvalidViewport),
            ("viewport", [1, 2, 3], SEPersonaDeviceInvalidViewport),
            ("viewport", [True, 768], SEPersonaDeviceInvalidViewport),
            ("viewport", ["1366", 768], SEPersonaDeviceInvalidViewport),
            ("viewport", "1366x768", SEPersonaDeviceInvalidViewport),
            ("viewport", 7, SEPersonaDeviceInvalidViewport),
            ("terminal", [0, 24], SEPersonaDeviceInvalidTerminal),
            ("terminal", [80, 0], SEPersonaDeviceInvalidTerminal),
            ("terminal", [80], SEPersonaDeviceInvalidTerminal),
            ("terminal", [False, 24], SEPersonaDeviceInvalidTerminal),
            ("terminal", "80x24", SEPersonaDeviceInvalidTerminal),
            ("terminal", 7, SEPersonaDeviceInvalidTerminal),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_device(**{field: bad})

    @pytest.mark.parametrize(
        ("field", "key"),
        [("viewport", "viewport"), ("terminal", "terminal")],
    )
    def test_the_message_names_the_key(self, field: str, key: str) -> None:
        bad: Dict[str, JsonValue] = {field: [0, 0]}
        with pytest.raises(SEInvalidPersonaDeviceException, match=key):
            a_device(**bad)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_device(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_device().viewport = (1, 1)

    @pytest.mark.parametrize(
        "exception",
        [SEPersonaDeviceInvalidTerminal, SEPersonaDeviceInvalidViewport, SEPersonaDeviceNoSize],
    )
    def test_each_device_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidPersonaDeviceException)
        assert issubclass(SEInvalidPersonaDeviceException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        device = a_device(terminal=[80, 24])
        assert PersonaDevice.model_validate(device.model_dump(by_alias=True)) == device
        assert PersonaDevice.model_validate_json(device.model_dump_json(by_alias=True)) == device
