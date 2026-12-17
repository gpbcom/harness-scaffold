from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.spec.check.structure.structure import StructuralCheck
from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree


class TestBase:
    def _concrete(self, document: SpecDocument) -> StructuralCheck:
        def check(self: StructuralCheck, tree: SpecTree) -> List[SpecFinding]:
            return [self._finding(document, 7, "Something is wrong.")]

        subclass = type("Concrete", (StructuralCheck,), {"NAME": SpecCheckName.LINKS, "check": check})
        return subclass()

    def test_the_base_cannot_be_built_without_a_check(self) -> None:
        with pytest.raises(TypeError):
            StructuralCheck()  # type: ignore[abstract]

    def test_a_finding_carries_the_name_of_the_check_and_the_relative_path_of_the_document(
        self, tmp_path: Path
    ) -> None:
        document = SpecDocument(tmp_path / "02-functional" / "p.md", "02-functional/p.md", "# T\n")
        findings = self._concrete(document).check(SpecTree(tmp_path))
        assert len(findings) == 1
        assert findings[0].page == "02-functional/p.md"
        assert findings[0].check == SpecCheckName.LINKS
        assert findings[0].line == 7
        assert findings[0].message == "Something is wrong."
