from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enums import EnforcerKind
from hscaffold.module.rule.index.page.page import RulePageFile
from hscaffold.module.rule.pack.file.file import RulePackFiles
from tests.module.rule.pack.file.helpers import (
    OWN_RULE,
    PACK,
    PAYLOAD,
    a_pathless_enforcer,
    a_project,
    a_rule,
    index_ids,
    registry_rules,
    settings,
    snapshot,
    write_pack,
)


class TestWrite:
    def test_a_rule_gets_its_entry_its_page_its_rule_file_and_its_backlog(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        config = a_project(root)

        write_pack(root, tmp_path)

        pages = RulePageFile()
        rule = a_rule(config=config)
        assert index_ids(root, config) == [OWN_RULE, "PY-1"]
        assert pages.page_path(root / config.pages_dir, "PY-1").read_text(encoding="utf-8") == rule.page
        assert pages.definition_path(root / config.pages_dir, "PY-1").read_text(
            encoding="utf-8"
        ) == pages.render_definition(rule.definition)
        backlog = root / "rules" / "backlogs" / "PY-1.yaml"
        assert "src/old.py" in backlog.read_text(encoding="utf-8")

    def test_an_enforcer_that_names_a_path_is_in_the_registry(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        config = a_project(root)

        write_pack(root, tmp_path)

        assert registry_rules(root, config)["PY-1"] == a_rule(config=config).definition.enforcers

    @pytest.mark.parametrize("kind", ["pattern", "command"])
    def test_an_enforcer_with_no_path_is_only_in_the_rule_file(self, tmp_path: Path, kind: str) -> None:
        root = tmp_path / "project"
        config = a_project(root)
        pathless = a_pathless_enforcer(kind)
        path_one = Enforcer(kind=EnforcerKind.TEST, path="rules/packs/acme/tests/py-1.py", what="tested")
        rule = a_rule(enforcers=[path_one, pathless])

        write_pack(root, tmp_path, rules=[rule])

        assert registry_rules(root, config)["PY-1"] == [path_one]
        definition = RulePageFile().definition_path(root / config.pages_dir, "PY-1")
        assert pathless.what in definition.read_text(encoding="utf-8")

    def test_the_other_files_of_the_pack_are_copied_below_its_folder(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        a_project(root)

        write_pack(root, tmp_path)

        for name in PAYLOAD:
            copy = root / "rules" / "packs" / PACK / name
            assert copy.read_text(encoding="utf-8") == f"content of {name}\n"

    def test_the_folder_of_a_pack_is_below_the_rules_folder(self, tmp_path: Path) -> None:
        assert RulePackFiles(tmp_path).folder(settings("docs/rules"), PACK) == "docs/rules/packs/acme"

    def test_a_project_with_no_index_gets_one(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        root.mkdir()
        config = settings()

        write_pack(root, tmp_path)

        assert index_ids(root, config) == ["PY-1"]

    def test_the_rules_of_the_project_are_unchanged(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        config = a_project(root)
        before = (root / config.index_path).read_text(encoding="utf-8")
        own_page = root / config.pages_dir / f"{OWN_RULE}.md"
        own_bytes = own_page.read_bytes()

        write_pack(root, tmp_path)

        assert (root / config.index_path).read_text(encoding="utf-8").startswith(before.rstrip("\n"))
        assert own_page.read_bytes() == own_bytes
        assert registry_rules(root, config)[OWN_RULE][0].path == "tests/own.py"

    def test_writing_again_replaces_the_entry_once_and_takes_away_a_file_the_pack_no_longer_has(
        self, tmp_path: Path
    ) -> None:
        root = tmp_path / "project"
        config = a_project(root)
        write_pack(root, tmp_path)
        newer = a_rule(enforcers=[Enforcer(kind=EnforcerKind.TEST, path="rules/packs/acme/tests/new.py", what="new")])
        newer = newer.model_copy(update={"page": newer.page + "\nMore text.\n"})

        write_pack(
            root, tmp_path / "again", payload=["examples/py-1-broken.py", "examples/py-1-clean.py"], rules=[newer]
        )

        assert index_ids(root, config).count("PY-1") == 1
        assert "More text." in (root / config.pages_dir / "PY-1.md").read_text(encoding="utf-8")
        assert [item.path for item in registry_rules(root, config)["PY-1"]] == ["rules/packs/acme/tests/new.py"]
        assert not (root / "rules" / "packs" / PACK / "tests" / "py-1.py").exists()
        assert not (root / "rules" / "packs" / PACK / "deep").exists()
        assert (root / "rules" / "packs" / PACK / "examples" / "py-1-clean.py").is_file()

    def test_the_paths_follow_the_settings(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        config = settings("docs/harness", "docs/index.md", "docs/pages", "docs/registry.json")
        a_project(root, config)

        write_pack(root, tmp_path, rules=[a_rule(config=config)], config=config)

        files = snapshot(root)
        assert "docs/pages/PY-1.md" in files
        assert "docs/pages/PY-1.yaml" in files
        assert "docs/harness/backlogs/PY-1.yaml" in files
        assert "docs/harness/packs/acme/tests/py-1.py" in files
        assert index_ids(root, config) == [OWN_RULE, "PY-1"]
        assert "PY-1" in registry_rules(root, config)
