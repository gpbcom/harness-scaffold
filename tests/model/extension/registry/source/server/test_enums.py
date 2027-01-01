from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.registry.source.server.enums import PackServerShape


class TestEnums:
    def test_the_server_shapes_are_sorted_by_name(self) -> None:
        assert [member.value for member in PackServerShape] == ["combined", "standard"]
        assert [member.name for member in PackServerShape] == ["COMBINED", "STANDARD"]

    def test_an_unknown_server_shape_is_refused(self) -> None:
        with pytest.raises(ValueError, match="flat"):
            PackServerShape("flat")
