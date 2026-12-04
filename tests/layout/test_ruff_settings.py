from __future__ import annotations

import tomllib
from pathlib import Path
from typing import List


class TestRuffSettings:
    ROOT = Path(__file__).resolve().parents[2]

    def _decorators(self) -> List[str]:
        settings = tomllib.loads((self.ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        return list(settings["tool"]["ruff"]["lint"]["pep8-naming"]["classmethod-decorators"])

    def test_both_pydantic_validators_take_cls_without_a_classmethod(self) -> None:
        assert {"pydantic.field_validator", "pydantic.model_validator"} <= set(self._decorators())
