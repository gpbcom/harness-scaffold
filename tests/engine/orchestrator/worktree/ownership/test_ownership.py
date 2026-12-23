from __future__ import annotations

from typing import Dict, List, Optional, Sequence

import pytest

from hscaffold.engine.orchestrator.worktree.ownership.ownership import FileOwnership


class TestFileOwnership:
    def an_ownership(self, **entries: Sequence[str]) -> FileOwnership:
        return FileOwnership(dict(entries))

    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("src\\a\\b.py", "src/a/b.py"),
            ("./src/a.py", "src/a.py"),
            ("./././src/a.py", "src/a.py"),
            ("src/a/", "src/a"),
            ("  src/a.py  ", "src/a.py"),
            ("Src/A.PY", "Src/A.PY"),
            (".\\src\\a\\", "src/a"),
        ],
    )
    def test_normalise_cleans_a_path_and_keeps_its_case(self, raw: str, expected: str) -> None:
        assert self.an_ownership().normalise(raw) == expected

    @pytest.mark.parametrize(
        ("pattern", "expected"),
        [
            ("src/{a,b}/x.py", ["src/a/x.py", "src/b/x.py"]),
            ("src/{a,b}/{x,y}.py", ["src/a/x.py", "src/a/y.py", "src/b/x.py", "src/b/y.py"]),
            ("src/{a,{b,c}}/x.py", ["src/a/x.py", "src/b/x.py", "src/c/x.py"]),
            ("src/{a}/x.py", ["src/{a}/x.py"]),
            ("src/{a,b/x.py", ["src/{a,b/x.py"]),
            ("src/a},b{/x.py", ["src/a},b{/x.py"]),
            ("src/{a,a,b}/x.py", ["src/a/x.py", "src/b/x.py"]),
            ("src/{b,a}/x.py", ["src/b/x.py", "src/a/x.py"]),
            ("./src/a/", ["src/a"]),
            ("src/x.py", ["src/x.py"]),
        ],
    )
    def test_expand_opens_every_brace_group_in_written_order(self, pattern: str, expected: List[str]) -> None:
        assert self.an_ownership().expand(pattern) == expected

    @pytest.mark.parametrize(
        ("pattern", "path"),
        [
            ("src/a.py", "src/a.py"),
            ("src/a", "src/a/b/c.py"),
            ("src/a/", "src/a/b.py"),
            ("src/*.py", "src/a.py"),
            ("src/**/a.py", "src/a.py"),
            ("src/**/a.py", "src/x/a.py"),
            ("src/**/a.py", "src/x/y/z/a.py"),
            ("src/**", "src/x/y.py"),
            ("src/a?.py", "src/ab.py"),
            ("src/[ab].py", "src/b.py"),
            ("src/[a-c].py", "src/c.py"),
            ("src/{a,b}/*.py", "src/b/x.py"),
            ("src/{a,b}/x.py", "src/a/x.py"),
            ("src/{a,b}", "src/b/deep/x.py"),
            ("Src/A.py", "src/a.py"),
            ("src/a.py", "SRC/A.PY"),
            ("src\\a.py", "./src/a.py"),
            ("pyproject.toml", "pyproject.toml"),
        ],
    )
    def test_a_pattern_matches_the_paths_it_covers(self, pattern: str, path: str) -> None:
        assert self.an_ownership().matches(pattern, path) is True

    @pytest.mark.parametrize(
        ("pattern", "path"),
        [
            ("src/a.py", "src/b.py"),
            ("src/a", "src/ab/c.py"),
            ("src/a/b.py", "src/a"),
            ("src/*.py", "src/x/a.py"),
            ("src/*", "src/x/a.py"),
            ("src/**/a.py", "src/a.pyc"),
            ("src/a?.py", "src/a/.py"),
            ("src/a?.py", "src/a.py"),
            ("src/[ab].py", "src/c.py"),
            ("src/{a,b}/x.py", "src/c/x.py"),
            ("src/{a}/x.py", "src/a/x.py"),
            ("src/*.py", "lib/a.py"),
        ],
    )
    def test_a_pattern_does_not_match_the_paths_it_does_not_cover(self, pattern: str, path: str) -> None:
        assert self.an_ownership().matches(pattern, path) is False

    def test_entries_are_normalised_and_empty_ones_dropped(self) -> None:
        ownership = FileOwnership({"K01": ["./src\\a/", "", "  "], "K02": []})
        assert ownership.entries == {"K01": ["src/a"], "K02": []}

    def test_the_plan_order_is_kept(self) -> None:
        ownership = FileOwnership({"K03": ["a"], "K01": ["b"], "K02": ["c"]})
        assert list(ownership.entries) == ["K03", "K01", "K02"]

    def test_owners_lists_every_matching_task_in_plan_order(self) -> None:
        ownership = FileOwnership({"K02": ["src/**"], "K01": ["src/a.py"], "K03": ["lib"]})
        assert ownership.owners("src/a.py") == ["K02", "K01"]

    def test_owner_is_the_first_owner(self) -> None:
        ownership = FileOwnership({"K02": ["src/**"], "K01": ["src/a.py"]})
        assert ownership.owner("src/a.py") == "K02"

    def test_an_unknown_path_has_no_owner(self) -> None:
        ownership = self.an_ownership(K01=["src/a.py"])
        assert ownership.owners("lib/x.py") == []
        assert ownership.owner("lib/x.py") is None

    def test_a_brace_glob_owns_a_path_after_expansion(self) -> None:
        ownership = self.an_ownership(K01=["src/{a,b}/x.py"])
        assert ownership.owner("src/b/x.py") == "K01"

    def test_a_task_owns_its_files_only(self) -> None:
        ownership = self.an_ownership(K01=["src/a.py"], K02=["lib"])
        assert ownership.owns("K01", "src/a.py") is True
        assert ownership.owns("K02", "src/a.py") is False
        assert ownership.owns("K02", "lib/x.py") is True

    def test_an_unknown_task_owns_nothing(self) -> None:
        assert self.an_ownership(K01=["src/a.py"]).owns("K99", "src/a.py") is False

    def test_a_file_at_the_repository_root_is_owned_like_any_other(self) -> None:
        ownership = self.an_ownership(K01=["src/a.py"], K02=["pyproject.toml"])
        assert ownership.owner("pyproject.toml") == "K02"
        assert ownership.owns("K02", "./pyproject.toml") is True

    def test_closest_is_the_owner_when_there_is_one(self) -> None:
        ownership = self.an_ownership(K01=["src/a/x.py"], K02=["src/a/y.py"])
        assert ownership.closest("src/a/y.py") == "K02"

    @pytest.mark.parametrize(
        ("entries", "path", "expected"),
        [
            ({"K01": ["src/a/x.py"], "K02": ["src/b/y.py"]}, "src/a/z.py", "K01"),
            ({"K01": ["src/a/x.py"], "K02": ["src/a/b/y.py"]}, "src/a/b/z.py", "K02"),
            ({"K01": ["src/a/b/*.py"], "K02": ["src/a/**"]}, "src/a/b/c/z.py", "K02"),
            ({"K01": ["src/{a,b}/x.py"]}, "src/b/z.py", "K01"),
            ({"K01": ["src/a/x.py"], "K02": ["lib/y.py"]}, "docs/z.md", None),
            ({"K01": ["pyproject.toml"]}, "README.md", None),
            ({"K01": ["src/a/x.py"], "K02": ["src/b/y.py"]}, "src/c/z.py", None),
            ({"K01": ["src/a/x.py"], "K02": ["src/a/y.py"]}, "src/a/z.py", None),
        ],
    )
    def test_closest_goes_to_the_task_sharing_the_most_leading_folders(
        self, entries: Dict[str, List[str]], path: str, expected: Optional[str]
    ) -> None:
        assert FileOwnership(entries).closest(path) == expected
