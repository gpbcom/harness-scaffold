from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# First-party imports
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.module.adoption.scan.place.place import PlaceFinder
from hscaffold.module.adoption.scan.tree.tree import ProjectTree


class TestPlaceFinder:
    def _finder(self, root: Path, files: List[str]) -> PlaceFinder:
        for name in files:
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("x\n", encoding="utf-8")
        return PlaceFinder(ProjectTree(root))

    def _language(self, *folders: str) -> LanguageFinding:
        return LanguageFinding(id="python", name="Python", folders=list(folders))

    def _paths(self, findings: list) -> List[str]:
        return [str(finding.path).rstrip("/") for finding in findings]

    def test_the_interface_constants_are_pinned(self) -> None:
        assert PlaceFinder.HOOK_PLACES == (".pre-commit-config.yaml", ".githooks", ".husky")
        assert PlaceFinder.OWNER_FILE == "CODEOWNERS"
        assert PlaceFinder.SPECIFICATION_FOLDERS == (
            "docs/specs",
            "docs/specifications",
            "specs",
            "specifications",
        )
        assert PlaceFinder.PAGE_PLACES == ("index.html", "public/index.html", "src/index.html")

    def test_the_usual_hook_places_are_found(self, tmp_path: Path) -> None:
        finder = self._finder(tmp_path, [".pre-commit-config.yaml", ".githooks/pre-push", ".husky/pre-commit"])

        assert self._paths(finder.hooks()) == [".pre-commit-config.yaml", ".githooks", ".husky"]

    def test_a_hook_folder_holds_its_file_count(self, tmp_path: Path) -> None:
        finder = self._finder(tmp_path, [".githooks/pre-push", ".githooks/commit-msg"])

        hooks = finder.hooks()

        assert hooks[0].file_count == 2
        assert str(hooks[0].path).endswith("/")

    def test_the_sample_hooks_of_git_are_left_out(self, tmp_path: Path) -> None:
        finder = self._finder(
            tmp_path, [".git/hooks/pre-commit.sample", ".git/hooks/pre-push", ".git/hooks/update.sample"]
        )

        assert self._paths(finder.hooks()) == [".git/hooks/pre-push"]

    def test_no_hook_is_found_in_an_empty_project(self, tmp_path: Path) -> None:
        assert self._finder(tmp_path, []).hooks() == []

    def test_a_code_owners_file_at_the_root_is_found(self, tmp_path: Path) -> None:
        assert self._paths(self._finder(tmp_path, ["CODEOWNERS"]).code_owners()) == ["CODEOWNERS"]

    def test_a_code_owners_file_in_docs_is_found(self, tmp_path: Path) -> None:
        assert self._paths(self._finder(tmp_path, ["docs/CODEOWNERS"]).code_owners()) == ["docs/CODEOWNERS"]

    def test_a_code_owners_file_in_a_hidden_folder_is_found(self, tmp_path: Path) -> None:
        assert self._paths(self._finder(tmp_path, [".github/CODEOWNERS"]).code_owners()) == [".github/CODEOWNERS"]

    def test_a_code_owners_file_in_the_git_folder_is_left_out(self, tmp_path: Path) -> None:
        assert self._finder(tmp_path, [".git/CODEOWNERS"]).code_owners() == []

    def test_a_code_owners_file_in_a_visible_folder_is_left_out(self, tmp_path: Path) -> None:
        assert self._finder(tmp_path, ["src/CODEOWNERS"]).code_owners() == []

    def test_every_code_owners_place_is_found_together(self, tmp_path: Path) -> None:
        finder = self._finder(tmp_path, ["CODEOWNERS", "docs/CODEOWNERS", ".github/CODEOWNERS"])

        assert sorted(self._paths(finder.code_owners())) == [".github/CODEOWNERS", "CODEOWNERS", "docs/CODEOWNERS"]

    def test_a_specifications_folder_with_a_file_is_found(self, tmp_path: Path) -> None:
        assert self._finder(tmp_path, ["docs/specs/a.md"]).specifications() == ["docs/specs"]

    def test_a_specifications_folder_without_a_file_is_left_out(self, tmp_path: Path) -> None:
        (tmp_path / "docs" / "specs").mkdir(parents=True)

        assert PlaceFinder(ProjectTree(tmp_path)).specifications() == []

    def test_several_specifications_folders_are_found_in_order(self, tmp_path: Path) -> None:
        finder = self._finder(tmp_path, ["specs/a.md", "docs/specifications/b.md"])

        assert finder.specifications() == ["docs/specifications", "specs"]

    def test_a_front_end_at_the_root_is_found(self, tmp_path: Path) -> None:
        finder = self._finder(tmp_path, ["index.html"])

        assert finder.front_ends([self._language(".")]) == ["."]

    def test_a_front_end_in_a_recognised_sub_folder_is_found(self, tmp_path: Path) -> None:
        finder = self._finder(tmp_path, ["web/public/index.html"])

        assert finder.front_ends([self._language("web")]) == ["web"]

    def test_a_language_folder_with_no_page_is_left_out(self, tmp_path: Path) -> None:
        finder = self._finder(tmp_path, ["api/main.py"])

        assert finder.front_ends([self._language("api")]) == []

    def test_front_ends_are_sorted_without_duplicates(self, tmp_path: Path) -> None:
        finder = self._finder(tmp_path, ["web/src/index.html", "app/index.html"])
        languages = [self._language("web", "app"), self._language("app")]

        assert finder.front_ends(languages) == ["app", "web"]

    def test_a_page_in_an_unrecognised_folder_is_left_out(self, tmp_path: Path) -> None:
        finder = self._finder(tmp_path, ["other/index.html"])

        assert finder.front_ends([self._language("web")]) == []

    def test_nothing_is_found_when_nothing_is_written(self, tmp_path: Path) -> None:
        finder = self._finder(tmp_path, [])

        assert finder.hooks() == []
        assert finder.code_owners() == []
        assert finder.specifications() == []
        assert finder.front_ends([]) == []
