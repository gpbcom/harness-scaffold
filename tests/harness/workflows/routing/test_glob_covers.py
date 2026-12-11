from __future__ import annotations

import json
import subprocess
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import RUN, js_function, repo_root

FIXTURE = "tests/harness/plan_paths/globs/glob-readings.json"
TIMEOUT_S = 60


def read_with_node(expansions: List[str], coverings: List[Dict[str, str]]) -> Dict[str, JsonValue]:
    script = "\n".join(
        [
            js_function(RUN, "expandBraces"),
            js_function(RUN, "globCovers"),
            "const given = JSON.parse(process.argv[1])",
            "process.stdout.write(JSON.stringify({",
            "  expansions: given.expansions.map(e => expandBraces(e)),",
            "  coverings: given.coverings.map(c => globCovers(c.entry, c.path)),",
            "}))",
        ]
    )
    given = json.dumps({"expansions": expansions, "coverings": coverings})
    done = subprocess.run(
        ["node", "-e", script, given],
        capture_output=True,
        text=True,
        timeout=TIMEOUT_S,
        check=True,
    )
    return json.loads(done.stdout)


class TestGlobCovers:
    def test_the_javascript_reading_of_every_fixture_glob_matches_the_python_one(self) -> None:
        fixture = json.loads((repo_root() / FIXTURE).read_text(encoding="utf-8"))
        read = read_with_node(
            [e["entry"] for e in fixture["expansions"]],
            [{"entry": c["entry"], "path": c["path"]} for c in fixture["coverings"]],
        )
        wrong: List[str] = []
        for want, got in zip(fixture["expansions"], read["expansions"], strict=True):
            if got != want["expanded"]:
                wrong.append(f"expandBraces({want['entry']!r}) gave {got!r}, expected {want['expanded']!r}")
        for want, got in zip(fixture["coverings"], read["coverings"], strict=True):
            if got != want["covers"]:
                wrong.append(
                    f"globCovers({want['entry']!r}, {want['path']!r}) gave {got!r}, expected {want['covers']!r}"
                )
        assert not wrong, "\n".join(wrong)

    def test_nested_brace_groups_are_expanded_and_a_recursive_glob_covers_zero_folders(self) -> None:
        read = read_with_node(["a/{b,c{1,2}}/d"], [{"entry": "t/**/b.py", "path": "t/b.py"}])
        assert read["expansions"] == [["a/b/d", "a/c1/d", "a/c2/d"]]
        assert read["coverings"] == [True]
