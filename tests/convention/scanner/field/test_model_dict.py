from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from tests.convention.scanner.field.model_dict import ModelDictFieldScanner


class TestModelDict:
    FILE = "src/hscaffold/model/order/order.py"

    def _write(self, root: Path, file: str, content: str) -> None:
        path = root / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def _breaches(self, root: Path, file: str, content: str) -> List[str]:
        self._write(root, file, content)
        return ModelDictFieldScanner(root).breaches()

    def _model(self, annotation: str, base: str = "BaseModel") -> str:
        return f"from pydantic import {base}\n\n\nclass Order({base}):\n    lines: {annotation}\n"

    @pytest.mark.parametrize("wrapper", ["{}", "Optional[{}]", "Union[str, {}]", "List[{}]"])
    @pytest.mark.parametrize("dictionary", ["Dict", "dict", "Mapping", "MutableMapping", "DefaultDict", "OrderedDict"])
    def test_a_dictionary_field_is_refused(self, dictionary: str, wrapper: str, tmp_path: Path) -> None:
        annotation = wrapper.format(f"{dictionary}[str, int]")
        assert self._breaches(tmp_path, self.FILE, self._model(annotation)) == [
            f"{self.FILE}:5 Order.lines is a dictionary: {annotation}"
        ]

    @pytest.mark.parametrize(
        "annotation", ["Dict", "dict", "Mapping", "MutableMapping", "DefaultDict", "OrderedDict", "Optional[dict]"]
    )
    def test_a_dictionary_without_a_subscript_is_refused(self, annotation: str, tmp_path: Path) -> None:
        assert self._breaches(tmp_path, self.FILE, self._model(annotation)) == [
            f"{self.FILE}:5 Order.lines is a dictionary: {annotation}"
        ]

    @pytest.mark.parametrize(
        "annotation",
        [
            "typing.Dict[str, int]",
            "typing.Mapping[str, int]",
            "collections.OrderedDict[str, int]",
            "typing.Optional[typing.Dict[str, int]]",
            "typing.Union[str, typing.MutableMapping[str, int]]",
            "typing.List[typing.DefaultDict[str, int]]",
        ],
    )
    def test_a_dictionary_written_as_an_attribute_is_refused(self, annotation: str, tmp_path: Path) -> None:
        assert self._breaches(tmp_path, self.FILE, self._model(annotation)) == [
            f"{self.FILE}:5 Order.lines is a dictionary: {annotation}"
        ]

    @pytest.mark.parametrize(
        "annotation",
        ["Dict[str, int]", "dict", "Optional[Dict[str, int]]", "Union[str, Mapping[str, int]]", "List[dict]"],
    )
    def test_a_dictionary_in_a_string_annotation_is_refused(self, annotation: str, tmp_path: Path) -> None:
        assert self._breaches(tmp_path, self.FILE, self._model(f'"{annotation}"')) == [
            f"{self.FILE}:5 Order.lines is a dictionary: '{annotation}'"
        ]

    def test_a_dictionary_field_with_a_default_is_refused(self, tmp_path: Path) -> None:
        content = self._model("Dict[str, int] = Field(default_factory=dict)")
        assert self._breaches(tmp_path, self.FILE, content) == [
            f"{self.FILE}:5 Order.lines is a dictionary: Dict[str, int]"
        ]

    @pytest.mark.parametrize(
        ("imported", "base"),
        [
            ("import pydantic", "pydantic.BaseModel"),
            ("from pydantic import BaseModel as Model", "Model"),
            ("from pydantic import RootModel", "RootModel[List[str]]"),
            ("import pydantic", "pydantic.RootModel[List[str]]"),
        ],
    )
    def test_a_field_of_every_kind_of_model_is_refused(self, imported: str, base: str, tmp_path: Path) -> None:
        content = f"{imported}\n\n\nclass Order({base}):\n    lines: Dict[str, int]\n"
        assert self._breaches(tmp_path, self.FILE, content) == [
            f"{self.FILE}:5 Order.lines is a dictionary: Dict[str, int]"
        ]

    def test_a_field_of_a_model_derived_from_one_of_another_file_is_refused(self, tmp_path: Path) -> None:
        self._write(
            tmp_path,
            "src/hscaffold/model/order/base.py",
            "from pydantic import BaseModel\n\n\nclass Base(BaseModel):\n    name: str\n",
        )
        self._write(
            tmp_path,
            "src/hscaffold/model/order/middle.py",
            "from hscaffold.model.order.base import Base\n\n\nclass Middle(Base):\n    count: int\n",
        )
        content = "from hscaffold.model.order.middle import Middle\n\n\nclass Order(Middle):\n    lines: dict\n"
        assert self._breaches(tmp_path, self.FILE, content) == [f"{self.FILE}:5 Order.lines is a dictionary: dict"]

    @pytest.mark.parametrize(
        "base",
        [
            "RootModel[Dict[str, int]]",
            "RootModel[dict]",
            "RootModel[Mapping[str, int]]",
            "RootModel[MutableMapping[str, int]]",
            "RootModel[DefaultDict[str, int]]",
            "RootModel[OrderedDict[str, int]]",
            "RootModel[Optional[Dict[str, int]]]",
            "RootModel[Union[str, Dict[str, int]]]",
            "RootModel[List[Dict[str, int]]]",
            "pydantic.RootModel[typing.Dict[str, int]]",
        ],
    )
    def test_a_root_model_over_a_dictionary_is_refused(self, base: str, tmp_path: Path) -> None:
        content = f"from pydantic import RootModel\n\n\nclass Lines({base}):\n    pass\n"
        assert self._breaches(tmp_path, self.FILE, content) == [f"{self.FILE}:4 Lines.root is a dictionary: {base}"]

    @pytest.mark.parametrize(
        ("content", "breach"),
        [
            (
                "from pydantic import BaseModel\n\n\nclass Order(BaseModel):\n    lines: Dict[str, int]\n",
                "5 Order.lines is a dictionary: Dict[str, int]",
            ),
            (
                "from pydantic import RootModel\n\n\nclass Lines(RootModel[Dict[str, int]]):\n    pass\n",
                "4 Lines.root is a dictionary: RootModel[Dict[str, int]]",
            ),
        ],
    )
    def test_a_model_of_the_packaging_is_judged(self, content: str, breach: str, tmp_path: Path) -> None:
        file = "packaging/release/order.py"
        assert self._breaches(tmp_path, file, content) == [f"{file}:{breach}"]

    def test_the_breaches_of_every_file_are_sorted(self, tmp_path: Path) -> None:
        self._write(tmp_path, self.FILE, self._model("dict"))
        content = self._model("Dict[str, int]")
        assert self._breaches(tmp_path, "packaging/release/order.py", content) == [
            "packaging/release/order.py:5 Order.lines is a dictionary: Dict[str, int]",
            f"{self.FILE}:5 Order.lines is a dictionary: dict",
        ]

    @pytest.mark.parametrize(
        "body",
        [
            "    NAMES: ClassVar[Dict[str, str]] = {}",
            "    NAMES: typing.ClassVar[dict] = {}",
            '    NAMES: "ClassVar[Dict[str, str]]" = {}',
            "    model_config: Dict[str, str] = {}",
            "    _cache: Dict[str, int] = PrivateAttr(default_factory=dict)",
            '    @field_validator("name", mode="before")\n'
            "    def validate_name(cls, value: Dict[str, str]) -> Dict[str, str]:\n"
            "        return value",
            "    @model_serializer\n    def serialise(self) -> Dict[str, str]:\n        return {}",
            "    def add(self, lines: Dict[str, int]) -> None:\n        pass",
            "    async def add(self, lines: dict) -> dict:\n        return lines",
            "    def add(self) -> None:\n        lines: Dict[str, int] = {}",
            '    kind: Literal["dict"]',
            '    kind: Optional[Literal["Dict", "Mapping"]]',
            '    kind: typing.Literal["OrderedDict"]',
            "    lines: List[str]",
            '    lines: "List[str]"',
        ],
    )
    def test_what_is_no_dictionary_field_passes(self, body: str, tmp_path: Path) -> None:
        content = f"from pydantic import BaseModel\n\n\nclass Order(BaseModel):\n{body}\n"
        assert self._breaches(tmp_path, self.FILE, content) == []

    @pytest.mark.parametrize("header", ["class Order:", "class Order(Protocol):", "class Order(NamedTuple):"])
    def test_a_class_that_is_not_a_model_passes(self, header: str, tmp_path: Path) -> None:
        assert self._breaches(tmp_path, self.FILE, f"{header}\n    lines: Dict[str, int]\n") == []

    @pytest.mark.parametrize("file", ["tests/model/order/test_order.py", ".claude/scripts/order/order.py"])
    @pytest.mark.parametrize(
        "content",
        [
            "from pydantic import BaseModel\n\n\nclass Order(BaseModel):\n    lines: Dict[str, int]\n",
            "from pydantic import RootModel\n\n\nclass Lines(RootModel[Dict[str, int]]):\n    pass\n",
        ],
    )
    def test_a_model_outside_the_engine_and_the_packaging_passes(self, content: str, file: str, tmp_path: Path) -> None:
        assert self._breaches(tmp_path, file, content) == []
