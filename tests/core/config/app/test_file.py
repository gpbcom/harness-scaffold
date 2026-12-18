from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
import hscaffold
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile


class TestAppConfigFile:
    DOCUMENT = "alpha:\n  beta:\n    gamma: 3\n  list:\n  - one\n  - two\n"

    def write(self, folder: Path) -> Path:
        path = folder / "app.yaml"
        path.write_text(self.DOCUMENT, encoding="utf-8")
        return path

    def test_the_shipped_file_is_found_without_a_path(self) -> None:
        expected = Path(hscaffold.__file__).resolve().parent / "conf" / "app.yaml"
        assert expected.is_file()
        assert AppConfigFile().section("pack", "python", "rules") == AppConfigFile(expected).section(
            "pack", "python", "rules"
        )

    def test_a_section_gives_the_value_under_nested_keys(self, tmp_path: Path) -> None:
        file = AppConfigFile(self.write(tmp_path))
        assert file.section("alpha", "beta", "gamma") == 3
        assert file.section("alpha", "list") == ["one", "two"]

    def test_a_missing_key_raises_and_names_the_keys(self, tmp_path: Path) -> None:
        file = AppConfigFile(self.write(tmp_path))
        with pytest.raises(SEAppConfigSectionMissing) as caught:
            file.section("alpha", "absent")
        assert "alpha" in str(caught.value)
        assert "absent" in str(caught.value)

    def test_find_gives_none_for_a_missing_key(self, tmp_path: Path) -> None:
        file = AppConfigFile(self.write(tmp_path))
        assert file.find("alpha", "absent") is None
        assert file.find("alpha", "beta", "gamma") == 3

    def test_a_missing_file_is_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SEAppConfigUnreadable):
            AppConfigFile(tmp_path / "absent.yaml").section("alpha")

    def test_a_file_that_is_not_yaml_is_unreadable(self, tmp_path: Path) -> None:
        path = tmp_path / "app.yaml"
        path.write_text("alpha: [unclosed\n  - : :", encoding="utf-8")
        with pytest.raises(SEAppConfigUnreadable):
            AppConfigFile(path).section("alpha")

    def test_the_file_is_read_once_per_instance(self, tmp_path: Path) -> None:
        path = self.write(tmp_path)
        file = AppConfigFile(path)
        assert file.section("alpha", "beta", "gamma") == 3
        path.unlink()
        assert file.section("alpha", "list") == ["one", "two"]

    def test_two_instances_share_the_document_of_an_unchanged_file(self, tmp_path: Path) -> None:
        path = self.write(tmp_path)
        assert AppConfigFile(path).section("alpha") is AppConfigFile(path).section("alpha")

    def test_a_changed_file_is_read_again_by_a_new_instance(self, tmp_path: Path) -> None:
        path = self.write(tmp_path)
        assert AppConfigFile(path).section("alpha", "beta", "gamma") == 3
        path.write_text(self.DOCUMENT.replace("gamma: 3", "gamma: 42"), encoding="utf-8")
        assert AppConfigFile(path).section("alpha", "beta", "gamma") == 42

    def test_a_path_given_to_the_constructor_is_used(self, tmp_path: Path) -> None:
        file = AppConfigFile(self.write(tmp_path))
        with pytest.raises(SEAppConfigSectionMissing):
            file.section("pack")

    def test_the_templates_folder_is_beside_the_file_read(self, tmp_path: Path) -> None:
        file = AppConfigFile(self.write(tmp_path))
        assert file.templates() == tmp_path / "templates"
        assert file.templates("pack", "python") == tmp_path / "templates" / "pack" / "python"
