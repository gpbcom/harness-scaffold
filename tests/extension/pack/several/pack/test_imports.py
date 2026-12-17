from __future__ import annotations

from pathlib import Path

from tests.convention.helpers import SOURCE_FOLDER
from tests.convention.scanner.layout.pack_adapter_import import PackAdapterImportScanner


class TestPackImports:
    def _write(self, root: Path, relative: str, text: str) -> None:
        path = root / SOURCE_FOLDER / "extension" / "pack" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_no_pack_of_the_repository_imports_another_pack(self) -> None:
        root = Path(__file__).resolve().parents[5]
        breaches = PackAdapterImportScanner(root).breaches()
        assert [line for line in breaches if f"{SOURCE_FOLDER}/extension/pack/" in line] == []

    def test_a_pack_importing_another_pack_is_reported_once(self, tmp_path: Path) -> None:
        self._write(
            tmp_path,
            "alpha/alpha_pack.py",
            "from __future__ import annotations\n\nfrom hscaffold.extension.pack.beta.beta_pack import BetaPack\n",
        )
        self._write(tmp_path, "beta/beta_pack.py", "from __future__ import annotations\n")
        breaches = PackAdapterImportScanner(tmp_path).breaches()
        assert len(breaches) == 1
        assert "pack/alpha" in breaches[0]
        assert "pack/beta" in breaches[0]

    def test_importing_the_interface_module_is_no_breach(self, tmp_path: Path) -> None:
        self._write(
            tmp_path,
            "alpha/alpha_pack.py",
            "from __future__ import annotations\n\nfrom hscaffold.extension.pack import LanguagePack\n",
        )
        self._write(tmp_path, "beta/beta_pack.py", "from __future__ import annotations\n")
        assert PackAdapterImportScanner(tmp_path).breaches() == []
