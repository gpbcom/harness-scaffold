from __future__ import annotations

from pathlib import Path
from typing import Dict, Type

import pytest

from tests.convention.base.rule import RuleScanner
from tests.convention.scanner.enumeration.enum_placement import EnumPlacementScanner
from tests.convention.scanner.enumeration.enum_unique import EnumUniqueScanner
from tests.convention.scanner.name.kebab_value import KebabValueScanner


class TestClassIndex:
    ENUM_SCANNERS = (EnumPlacementScanner, EnumUniqueScanner, KebabValueScanner)
    ENUM_FILE = (
        "from __future__ import annotations\n\nfrom enum import StrEnum, unique\n\n\n"
        '@unique\nclass ReviewDecision(StrEnum):\n    APPROVE = "approve"\n'
    )
    MODEL_FILE = (
        "from __future__ import annotations\n\nfrom pydantic import BaseModel\n\n\n"
        'class ReviewDecision(BaseModel):\n    label = "review_decision"\n'
    )

    def _tree(self, root: Path, files: Dict[str, str]) -> Path:
        for name, text in files.items():
            path = root / "src" / "hscaffold" / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return root

    @pytest.mark.parametrize("scanner", ENUM_SCANNERS, ids=lambda scanner: scanner.__name__)
    def test_a_class_that_only_shares_the_name_of_an_enum_is_no_enum(
        self, scanner: Type[RuleScanner], tmp_path: Path
    ) -> None:
        files = {
            "model/ticket/review/enums.py": self.ENUM_FILE,
            "model/adoption/review/decision/decision.py": self.MODEL_FILE,
        }
        assert scanner(self._tree(tmp_path, files)).breaches() == []

    def test_a_subclass_of_an_enum_imported_under_a_shared_name_is_an_enum(self, tmp_path: Path) -> None:
        files = {
            "model/ticket/review/enums.py": self.ENUM_FILE.replace('    APPROVE = "approve"\n', '    """Empty."""\n'),
            "model/adoption/review/decision/decision.py": self.MODEL_FILE,
            "model/ticket/review/kind/kind.py": (
                "from __future__ import annotations\n\n"
                "from hscaffold.model.ticket.review.enums import ReviewDecision\n\n\n"
                'class ReviewKind(ReviewDecision):\n    FULL = "full"\n'
            ),
        }
        breaches = EnumPlacementScanner(self._tree(tmp_path, files)).breaches()
        assert breaches == ["src/hscaffold/model/ticket/review/kind/kind.py:6 ReviewKind is an enum outside enums.py"]

    def test_a_subclass_of_a_model_imported_under_a_shared_name_is_no_enum(self, tmp_path: Path) -> None:
        files = {
            "model/ticket/review/enums.py": self.ENUM_FILE,
            "model/adoption/review/decision/decision.py": self.MODEL_FILE,
            "model/adoption/review/final/final.py": (
                "from __future__ import annotations\n\n"
                "from hscaffold.model.adoption.review.decision.decision import ReviewDecision\n\n\n"
                "class FinalDecision(ReviewDecision):\n    pass\n"
            ),
        }
        assert EnumPlacementScanner(self._tree(tmp_path, files)).breaches() == []
