"""A dependency bump in a ``package.json`` never makes a graph stale, a new dependency does (TKT-29)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import ClassVar, Dict

from tests.harness.docs.helpers import GOOD_README, checker, repository, sources, stamp_graph, write


class TestReadmeManifests:
    FOLDER: ClassVar[str] = "frontend/packages/ui"
    CODE: ClassVar[Dict[str, str]] = {f"{FOLDER}/src/index.ts": "export const ui = 1;\n"}

    def manifest(self, dependencies: Dict[str, str]) -> str:
        return json.dumps(
            {
                "name": "@simpleerp/ui",
                "dependencies": {"vue": "3.5.46"},
                "devDependencies": dependencies,
                "engines": {"node": ">=22"},
            },
            indent=2,
        )

    def tree(self, tmp_path: Path) -> Path:
        files = {**self.CODE, f"{self.FOLDER}/README.md": GOOD_README}
        root = repository(tmp_path, {**files, f"{self.FOLDER}/package.json": self.manifest({"@types/node": "22.20.7"})})
        stamp_graph(root, self.FOLDER, nodes=3)
        return root

    def test_a_dependency_bump_does_not_make_a_graph_stale(self, tmp_path: Path) -> None:
        root = self.tree(tmp_path)
        write(root, {f"{self.FOLDER}/package.json": self.manifest({"@types/node": "26.0.0"})})
        assert checker(root).graph_problems(self.FOLDER, sources(root).sources(self.FOLDER)) == []

    def test_a_new_dependency_makes_a_graph_stale(self, tmp_path: Path) -> None:
        root = self.tree(tmp_path)
        write(root, {f"{self.FOLDER}/package.json": self.manifest({"@types/node": "22.20.7", "vitest": "5.1.2"})})
        problems = checker(root).graph_problems(self.FOLDER, sources(root).sources(self.FOLDER))
        assert any(".graphify/graph.svg: stale" in line for line in problems)

    def test_graphify_is_given_the_manifest_with_its_ranges_masked(self, tmp_path: Path) -> None:
        root = self.tree(tmp_path)
        manifest = json.loads(sources(root).content(f"{self.FOLDER}/package.json"))
        assert manifest["dependencies"] == {"vue": "*"}
        assert manifest["devDependencies"] == {"@types/node": "*"}
        assert manifest["engines"] == {"node": ">=22"}

    def test_code_and_a_manifest_that_does_not_parse_are_given_as_they_are(self, tmp_path: Path) -> None:
        root = self.tree(tmp_path)
        write(root, {f"{self.FOLDER}/package.json": '{"dependencies": {"vue": "3"}\n'})
        tree = sources(root)
        assert tree.content(f"{self.FOLDER}/package.json") == b'{"dependencies": {"vue": "3"}\n'
        assert tree.content(f"{self.FOLDER}/src/index.ts") == b"export const ui = 1;\n"
