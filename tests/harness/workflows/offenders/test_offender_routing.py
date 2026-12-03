"""Every offender a verify failure names goes to the task that owns it, in the same round (L-45, TKT-6).

In T1.40 the verifier returned the five offenders of a convention test as one failure, its file the first offender or
a wrong one, once without ``.py``. ``ownersOf`` read paths from ``file`` only, so each 7½-minute round sent one file to
one fixer, sometimes the wrong one, and the run ran out of rounds with five offenders left.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import RUN, gate_commands, simulate, step

K03 = [
    "backend/devops/src/erp_devops/storage/configuration/configuration_repository.py",
    "backend/devops/tests/storage/configuration/test_configuration_repository.py",
    "backend/devops/tests/storage/request/request_repository/test_writes.py",
    "backend/devops/tests/storage/request/request_repository/test_reads.py",
]
K06 = [
    "backend/devops/src/erp_devops/service/user_feature/user_feature_service.py",
    "backend/devops/tests/service/user_feature/test_user_feature_service.py",
    "backend/devops/tests/service/user_ticket/user_ticket_service/test_lists.py",
]
TASKS: List[Dict[str, JsonValue]] = [
    {"id": "K03", "title": "Storage", "agent": "implementer", "depends_on": [], "files": list(K03), "wave": 1},
    {"id": "K06", "title": "Service", "agent": "implementer", "depends_on": [], "files": list(K06), "wave": 1},
]
OFFENCES = [
    f"{K03[1]}:49 TestConfigurationRepository.test_a after async test_b",
    f"{K03[2]}:93 TestWrites.test_c after async test_d",
    f"{K03[3]}:71 TestReads.test_e after async test_f",
    f"{K06[1]}:55 TestUserFeatureService.test_g after async test_h",
    f"{K06[2]}:55 TestLists.test_i after async test_j",
]
CONVENTION = "tests/conventions/test_structure.py"
DETAIL = (
    f"FAILED {CONVENTION}::TestStructure::test_async_methods_come_after_the_sync_methods_of_their_section\n"
    f"E       AssertionError: assert not {OFFENCES!r}"
)
PASSED: Dict[str, JsonValue] = {"passed": True, "failures": []}


def verdict(file: str) -> Dict[str, JsonValue]:
    return {"passed": False, "failures": [{"check": "pytest", "file": file, "detail": DETAIL}]}


def fix_prompts(ran: Dict[str, JsonValue], round_label: str) -> Dict[str, str]:
    calls = ran["calls"]
    assert isinstance(calls, list)
    labels = [str(c["label"]) for c in calls if isinstance(c, dict)]
    start = labels.index(round_label)
    end = labels.index("verifier round 2")
    found: Dict[str, str] = {}
    for call in calls[start + 1 : end]:
        assert isinstance(call, dict)
        if str(call["label"]).endswith("(fix)"):
            found[str(call["label"])] = str(call["prompt"])
    return found


def run_with(tmp_path: Path, file: str) -> Dict[str, str]:
    commands = gate_commands(**{"plan.py outline": step([json.dumps(TASKS)])})
    ran = simulate(tmp_path, RUN, commands, {"verifier": [verdict(file), PASSED]})
    return fix_prompts(ran, "verifier round 1")


class TestOffenderRouting:
    def test_every_offender_named_in_the_detail_reaches_its_owner_in_the_first_round(self, tmp_path: Path) -> None:
        prompts = run_with(tmp_path, K03[1])
        assert sorted(prompts) == ["K03 implementer (fix)", "K06 implementer (fix)"]
        for path in K03[1:]:
            assert f'"file":"{path}"' in prompts["K03 implementer (fix)"]
            assert f'"file":"{path}"' not in prompts["K06 implementer (fix)"]
        for path in K06[1:]:
            assert f'"file":"{path}"' in prompts["K06 implementer (fix)"]
            assert f'"file":"{path}"' not in prompts["K03 implementer (fix)"]

    def test_a_failure_filed_under_a_folder_still_reaches_every_owner(self, tmp_path: Path) -> None:
        assert sorted(run_with(tmp_path, "tests")) == ["K03 implementer (fix)", "K06 implementer (fix)"]

    def test_a_path_without_its_extension_and_with_its_line_finds_its_owner(self, tmp_path: Path) -> None:
        commands = gate_commands(**{"plan.py outline": step([json.dumps(TASKS)])})
        failure = {"check": "pytest", "file": f"{K06[2].removesuffix('.py')}:55", "detail": "TestLists.test_i"}
        ran = simulate(tmp_path, RUN, commands, {"verifier": [{"passed": False, "failures": [failure]}, PASSED]})
        assert sorted(fix_prompts(ran, "verifier round 1")) == ["K06 implementer (fix)"]

    def test_a_file_of_another_ticket_named_in_the_detail_gets_no_fixer(self, tmp_path: Path) -> None:
        prompts = run_with(tmp_path, K03[1])
        assert not [label for label in prompts if CONVENTION in label]
        assert all(f'"file":"{CONVENTION}"' not in prompt for prompt in prompts.values())
