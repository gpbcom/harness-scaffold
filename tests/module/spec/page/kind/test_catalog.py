from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.spec.kind.enums import SpecOwnerKind
from hscaffold.module.spec.exception import SESpecKindCatalogUnreadable, SESpecKindUnknown
from hscaffold.module.spec.page.kind.kind import SpecKindCatalog
from hscaffold.module.spec.page.template.template import SpecPageTemplate


class TestSpecKindCatalog:
    SHIPPED: ClassVar[List[Tuple[str, str, str, str, str, Optional[str], SpecOwnerKind, int]]] = [
        ("uc", "UC", "use-case", "📝", "02-functional", "use-cases", SpecOwnerKind.FUNCTIONAL, 2),
        ("fl", "FL", "flow", "🔀", "02-functional", "flows", SpecOwnerKind.FUNCTIONAL, 2),
        ("br", "BR", "business-rule", "📏", "02-functional", "business-rules", SpecOwnerKind.FUNCTIONAL, 2),
        ("e", "E", "entity", "🗃️", "02-functional", "data", SpecOwnerKind.FUNCTIONAL, 2),
        ("s", "S", "screen", "🖥️", "02-functional", "screens", SpecOwnerKind.FUNCTIONAL, 2),
        ("req", "REQ", "requirement", "📌", "03-technical", "requirements", SpecOwnerKind.TECHNICAL, 2),
        ("i", "I", "interface", "🔌", "03-technical", "interfaces", SpecOwnerKind.TECHNICAL, 2),
        ("d", "D", "decision", "📜", "06-decisions", None, SpecOwnerKind.NONE, 1),
        ("q", "Q", "question", "❓", "07-questions", None, SpecOwnerKind.NONE, 1),
    ]

    @staticmethod
    def entry(code: str = "uc", prefix: str = "UC") -> str:
        return (
            f"  - code: {code}\n"
            f"    prefix: {prefix}\n"
            "    template: use-case\n"
            '    icon: "x"\n'
            "    section: 02-functional\n"
            "    folder: use-cases\n"
            "    owner: functional\n"
            "    digits: 2\n"
        )

    @staticmethod
    def written(folder: Path, text: str) -> Path:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "kinds.yaml").write_text(text, encoding="utf-8")
        return folder

    def test_the_shipped_catalogue_gives_the_nine_kinds_in_order(self) -> None:
        kinds = SpecKindCatalog().kinds()

        actual = [(k.code, k.prefix, k.template, k.icon, k.section, k.folder, k.owner, k.digits) for k in kinds]
        assert actual == self.SHIPPED

    def test_every_template_names_a_shipped_template(self) -> None:
        ids = {entry.id for entry in SpecPageTemplate().entries()}

        for kind in SpecKindCatalog().kinds():
            assert kind.template in ids

    @pytest.mark.parametrize("text", [" BR ", "br", "Br"])
    def test_a_code_is_found_stripped_and_lower_cased(self, text: str) -> None:
        assert SpecKindCatalog().find(text).code == "br"

    def test_an_unknown_kind_lists_every_code(self) -> None:
        with pytest.raises(SESpecKindUnknown) as raised:
            SpecKindCatalog().find("nfr")

        assert "uc, fl, br, e, s, req, i, d, q" in raised.value.cause

    def test_a_catalogue_written_to_a_folder_is_read(self, tmp_path: Path) -> None:
        folder = self.written(tmp_path, "kinds:\n" + self.entry() + self.entry("fl", "FL"))

        assert [k.code for k in SpecKindCatalog(folder).kinds()] == ["uc", "fl"]

    @pytest.mark.parametrize(
        "text",
        [
            "kinds: [\n",
            "- a\n- b\n",
            "other: []\n",
            "kinds: {}\n",
            "kinds:\n  - code: uc\n",
            "kinds:\n  - nope\n",
            "kinds:\n" + entry("uc", "UC") + entry("uc", "XX"),
            "kinds:\n" + entry("uc", "UC") + entry("fl", "UC"),
        ],
        ids=[
            "not-yaml",
            "not-a-mapping",
            "no-kinds",
            "kinds-not-a-list",
            "refused",
            "not-an-entry",
            "dup-code",
            "dup-prefix",
        ],
    )
    def test_a_bad_catalogue_is_refused(self, tmp_path: Path, text: str) -> None:
        folder = self.written(tmp_path, text)

        with pytest.raises(SESpecKindCatalogUnreadable):
            SpecKindCatalog(folder).kinds()

    def test_a_missing_catalogue_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SESpecKindCatalogUnreadable):
            SpecKindCatalog(tmp_path).kinds()

    def test_find_on_a_missing_catalogue_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SESpecKindCatalogUnreadable):
            SpecKindCatalog(tmp_path).find("uc")
