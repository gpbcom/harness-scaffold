from __future__ import annotations

from pathlib import Path
from typing import Optional

import pytest
import yaml

from hscaffold.model.module.rule.pack.backlog.backlog import RuleBacklog
from hscaffold.module.rule.pack.backlog.backlog import RuleBacklogFile
from hscaffold.module.rule.pack.exception import SERulePackBacklogUnreadableError
from tests.module.rule.pack.backlog.helpers import RULE_ID, a_config, settings_of, write


class TestFile:
    @pytest.mark.parametrize("rules_dir", [None, "custom/rules"])
    def test_the_path_of_a_backlog_follows_the_rules_folder(self, tmp_path: Path, rules_dir: Optional[str]) -> None:
        settings = settings_of(a_config(rules_dir=rules_dir))
        path = RuleBacklogFile(tmp_path).path(settings, RULE_ID)
        assert path == tmp_path / settings.rules_dir / "backlogs" / f"{RULE_ID}.yaml"

    def test_an_absent_file_gives_none(self, tmp_path: Path) -> None:
        settings = settings_of(a_config())
        assert RuleBacklogFile(tmp_path).read(settings, RULE_ID) is None

    def test_a_rendered_backlog_has_the_keys_rule_and_files_and_one_final_line_end(self, tmp_path: Path) -> None:
        text = RuleBacklogFile(tmp_path).render(RuleBacklog(rule=RULE_ID, files=["a.py", "b/c.py"]))
        assert yaml.safe_load(text) == {"rule": RULE_ID, "files": ["a.py", "b/c.py"]}
        assert text.endswith("\n")
        assert not text.endswith("\n\n")

    def test_a_backlog_rendered_and_written_is_read_back_equal(self, tmp_path: Path) -> None:
        backlog_file = RuleBacklogFile(tmp_path)
        settings = settings_of(a_config())
        backlog = RuleBacklog(rule=RULE_ID, files=["a.py", "b/c.py"])
        path = backlog_file.path(settings, RULE_ID)
        write(tmp_path, path.relative_to(tmp_path).as_posix(), backlog_file.render(backlog))
        assert backlog_file.read(settings, RULE_ID) == backlog

    @pytest.mark.parametrize(
        "text",
        [
            "rule: [unclosed\nfiles: []\n",
            "- a.py\n- b.py\n",
            f"rule: {RULE_ID}\nfiles: 3\n",
            "rule: RULE-2\nfiles: []\n",
        ],
        ids=["invalid-yaml", "a-list-instead-of-a-mapping", "files-not-a-list", "another-rules-id"],
    )
    def test_an_unreadable_file_is_refused(self, tmp_path: Path, text: str) -> None:
        backlog_file = RuleBacklogFile(tmp_path)
        settings = settings_of(a_config())
        write(tmp_path, backlog_file.path(settings, RULE_ID).relative_to(tmp_path).as_posix(), text)
        with pytest.raises(SERulePackBacklogUnreadableError):
            backlog_file.read(settings, RULE_ID)
