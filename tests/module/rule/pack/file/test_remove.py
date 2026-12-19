from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.module.rule.pack.file.file import RulePackFiles
from tests.module.rule.pack.file.helpers import (
    OWN_RULE,
    PACK,
    a_backlog,
    a_project,
    a_rule,
    index_ids,
    registry_rules,
    settings,
    snapshot,
    write_pack,
)


class TestRemove:
    def test_the_entry_the_page_the_rule_file_the_backlog_and_the_registry_key_leave_together(
        self, tmp_path: Path
    ) -> None:
        root = tmp_path / "project"
        config = a_project(root)
        write_pack(root, tmp_path)

        RulePackFiles(root).remove(config, PACK, ["PY-1"])

        assert index_ids(root, config) == [OWN_RULE]
        assert not (root / config.pages_dir / "PY-1.md").exists()
        assert not (root / config.pages_dir / "PY-1.yaml").exists()
        assert not (root / "rules" / "backlogs" / "PY-1.yaml").exists()
        assert "PY-1" not in registry_rules(root, config)

    def test_an_example_another_rule_still_names_stays(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        config = a_project(root)
        first = a_rule("PY-1")
        second = a_rule("PY-2", broken="examples/py-2-broken.py", clean="examples/py-1-clean.py")
        write_pack(root, tmp_path, rules=[first, second], backlogs=[a_backlog("PY-1"), a_backlog("PY-2")])
        folder = root / "rules" / "packs" / PACK

        RulePackFiles(root).remove(config, PACK, ["PY-1"])

        assert not (folder / "examples" / "py-1-broken.py").exists()
        assert (folder / "examples" / "py-1-clean.py").is_file()
        assert index_ids(root, config) == [OWN_RULE, "PY-2"]

    def test_a_file_no_removed_rule_named_stays_unless_the_whole_pack_goes(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        config = a_project(root)
        write_pack(root, tmp_path)

        RulePackFiles(root).remove(config, PACK, ["PY-1"])

        assert (root / "rules" / "packs" / PACK / "deep" / "er" / "file.txt").is_file()

    def test_removing_the_whole_pack_leaves_the_rules_of_the_project_as_they_were(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        config = a_project(root)
        before = snapshot(root)
        write_pack(root, tmp_path)

        RulePackFiles(root).remove(config, PACK, ["PY-1"], whole=True)

        assert snapshot(root) == before
        assert not (root / "rules" / "packs" / PACK).exists()

    def test_a_file_already_absent_is_no_error(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        config = a_project(root)
        write_pack(root, tmp_path)
        files = RulePackFiles(root)
        files.remove(config, PACK, ["PY-1"], whole=True)

        files.remove(config, PACK, ["PY-1"], whole=True)

        assert index_ids(root, config) == [OWN_RULE]

    def test_removing_from_a_project_with_nothing_written_is_no_error(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        root.mkdir()

        RulePackFiles(root).remove(settings(), PACK, ["PY-1"], whole=True)

        assert snapshot(root) == {}
