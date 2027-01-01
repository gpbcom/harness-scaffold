from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.pack.importer.exception import (
    SEInvalidNameImportersException,
    SENameImportersInvalidFile,
    SENameImportersInvalidImporters,
    SENameImportersInvalidName,
)
from hscaffold.model.extension.pack.importer.importer import NameImporters

VALID = {"name": "pkg.a.Customer", "file": "src/pkg/a.py", "importers": ["src/pkg/b.py"]}


class TestNameImporters:
    def test_defaults(self) -> None:
        assert NameImporters(name="pkg.a.Customer", file="src/pkg/a.py").importers == []

    def test_full_valid_construction(self) -> None:
        found = NameImporters(name="pkg.a.Customer", file="src/pkg/a.py", importers=["src/pkg/b.py", "tests/test_a.py"])
        assert found.name == "pkg.a.Customer"
        assert found.file == "src/pkg/a.py"
        assert found.importers == ["src/pkg/b.py", "tests/test_a.py"]
        assert NameImporters.NAME_PATTERN == r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+$"

    def test_none_becomes_the_default(self) -> None:
        assert NameImporters.model_validate({**VALID, "importers": None}).importers == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", None, SENameImportersInvalidName),
            ("name", "", SENameImportersInvalidName),
            ("name", "Customer", SENameImportersInvalidName),
            ("name", "pkg.", SENameImportersInvalidName),
            ("name", ".pkg.Customer", SENameImportersInvalidName),
            ("name", "pkg..Customer", SENameImportersInvalidName),
            ("name", "pkg.1Customer", SENameImportersInvalidName),
            ("name", "pkg/a.Customer", SENameImportersInvalidName),
            ("name", 3, SENameImportersInvalidName),
            ("name", True, SENameImportersInvalidName),
            ("file", None, SENameImportersInvalidFile),
            ("file", "", SENameImportersInvalidFile),
            ("file", "  ", SENameImportersInvalidFile),
            ("file", "src\\pkg\\a.py", SENameImportersInvalidFile),
            ("file", "/src/pkg/a.py", SENameImportersInvalidFile),
            ("file", "./src/pkg/a.py", SENameImportersInvalidFile),
            ("file", 3, SENameImportersInvalidFile),
            ("importers", "src/pkg/b.py", SENameImportersInvalidImporters),
            ("importers", 3, SENameImportersInvalidImporters),
            ("importers", True, SENameImportersInvalidImporters),
            ("importers", [""], SENameImportersInvalidImporters),
            ("importers", ["  "], SENameImportersInvalidImporters),
            ("importers", [3], SENameImportersInvalidImporters),
            ("importers", [None], SENameImportersInvalidImporters),
            ("importers", ["src\\pkg\\b.py"], SENameImportersInvalidImporters),
            ("importers", ["/src/pkg/b.py"], SENameImportersInvalidImporters),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            NameImporters.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidNameImportersException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            NameImporters.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        found = NameImporters.model_validate(VALID)
        assert NameImporters.model_validate(found.model_dump()) == found
        assert NameImporters.model_validate_json(found.model_dump_json()) == found

    def test_the_importers_are_stripped_sorted_and_deduplicated(self) -> None:
        values = ["tests/test_a.py", " src/pkg/c.py ", "src/pkg/b.py", "src/pkg/c.py"]
        found = NameImporters.model_validate({**VALID, "importers": values})
        assert found.importers == ["src/pkg/b.py", "src/pkg/c.py", "tests/test_a.py"]

    def test_the_name_and_the_file_are_stripped(self) -> None:
        found = NameImporters.model_validate({**VALID, "name": " pkg.a.Customer ", "file": " src/pkg/a.py "})
        assert (found.name, found.file) == ("pkg.a.Customer", "src/pkg/a.py")

    def test_the_model_is_frozen(self) -> None:
        found = NameImporters.model_validate(VALID)
        with pytest.raises(ValidationError):
            found.file = "src/pkg/z.py"
