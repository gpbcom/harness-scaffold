from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.technical.signature.signature import InterfaceSignature

SOURCE = '''
import abc
from abc import ABC, abstractmethod


class Pack(ABC):
    """A pack."""

    def __init__(self, name: str) -> None:
        """Build."""
        self.name = name

    @abstractmethod
    def _version(self) -> str:
        """Version."""

    @abc.abstractmethod
    def _other(self) -> int:
        ...

    def _helper(self) -> None:
        return None

    @property
    def title(self) -> str:
        """Title."""
        return "x"

    def scan(
        self,
        path: str,
        flag: bool = False,
    ) -> List[str]:
        """Scan."""
        return []

    async def run(self, count: int = 1) -> None:
        pass
'''

BLOCK = """
class Pack(ABC):
    def __init__(self, name: str) -> None: ...
    def _version(self) -> str: ...
    def _other(self) -> int: ...
    def title(self) -> str: ...
    def scan(self, path: str, flag: bool = False) -> List[str]: ...
    async def run(self, count: int = 1) -> None: ...
"""


class TestInterfaceSignature:
    def setup_method(self) -> None:
        self.tool = InterfaceSignature("Pack")

    def test_a_block_that_copies_the_source_gives_no_difference(self) -> None:
        code = self.tool.from_source(SOURCE)
        page = self.tool.from_block(BLOCK)
        assert self.tool.differences(page, code) == []

    @pytest.mark.parametrize(
        ("old", "new"),
        [
            ("path: str", "file: str"),
            ("List[str]", "List[int]"),
            ("flag: bool = False", "flag: bool = True"),
            ("async def run", "def run"),
        ],
    )
    def test_a_changed_signature_gives_one_differs_line(self, old: str, new: str) -> None:
        page = self.tool.from_block(BLOCK.replace(old, new))
        lines = self.tool.differences(page, self.tool.from_source(SOURCE))
        assert len(lines) == 1
        assert lines[0].startswith("differs: ")

    def test_async_added_gives_one_differs_line(self) -> None:
        page = self.tool.from_block(BLOCK.replace("def title", "async def title"))
        lines = self.tool.differences(page, self.tool.from_source(SOURCE))
        assert [line.split(":")[0:2] for line in lines] == [["differs", " title"]]

    def test_a_public_method_left_off_the_page_is_reported(self) -> None:
        page = self.tool.from_block(
            BLOCK.replace("    def scan(self, path: str, flag: bool = False) -> List[str]: ...\n", "")
        )
        assert self.tool.differences(page, self.tool.from_source(SOURCE)) == ["missing on the page: scan"]

    def test_an_extra_def_on_the_page_is_reported(self) -> None:
        page = self.tool.from_block(BLOCK + "    def extra(self) -> None: ...\n")
        assert self.tool.differences(page, self.tool.from_source(SOURCE)) == ["not in the code: extra"]

    def test_private_helpers_are_left_out_but_init_and_abstract_hooks_are_kept(self) -> None:
        code = self.tool.from_source(SOURCE)
        assert "_helper" not in code
        assert {"__init__", "_version", "_other"} <= set(code)

    def test_decorators_docstrings_and_line_breaks_make_no_difference(self) -> None:
        code = self.tool.from_source(SOURCE)
        assert code["scan"] == "def scan(self, path: str, flag: bool=False) -> List[str]:\n    ..."
        assert code["title"] == "def title(self) -> str:\n    ..."

    def test_a_missing_class_in_the_source_raises_naming_it(self) -> None:
        with pytest.raises(AssertionError, match="Absent"):
            InterfaceSignature("Absent").from_source(SOURCE)

    def test_a_missing_class_in_the_block_raises_naming_it(self) -> None:
        with pytest.raises(AssertionError, match="Absent"):
            InterfaceSignature("Absent").from_block(BLOCK)

    def test_the_real_language_pack_has_describe_and_scan(self) -> None:
        path = Path(__file__).resolve().parents[5] / "src/hscaffold/extension/pack/pack.py"
        found = InterfaceSignature("LanguagePack").from_source(path.read_text(encoding="utf-8"))
        assert {"describe", "scan"} <= set(found)
