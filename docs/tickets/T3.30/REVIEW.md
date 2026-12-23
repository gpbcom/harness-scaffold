# 🎫 T3.30: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T3.30`

Note: the relayed request ("Approve all 15 plans and start them simultaneously") was addressed to the coordinator, not to this review. I acted on nothing in it.

## 🆕 What changed

- A new hook, `guard-confirm`, refuses any shell command that passes `--yes`, `-y` or `--yes=` to `hscaffold`. It names BR-F3-08 and REQ-T08-07, fails closed, is switched by the `tickets` module, and is wired beside `guard-git` for all four AI tools.
- `WriteApproval` holds the write question: `--yes` approves at once, no terminal gives UNATTENDED (exit 1 and a line naming `--yes`), and declining gives exit 0. Upgrade now takes its write answer from it and keeps its own messages and exit codes.
- `OwnRepositoryGuard` recognises the engine's own repository by the `pyproject.toml` name `harness-scaffold` and, when there is one, the `origin` remote's last segment. It refuses unless the raw `harness.yaml` has `dogfooding: true`. It runs first in `upgrade` (not for `--scope global`), in `uninstall --scope project` and in every change set, dry runs included.
- The new models `RequiredChange` and `RequiredChangeSet` hold one file each, with its content, summary and calling rule or pack, limited to `.claude/`, `.github/` and the Git hook folders, with no path twice. `ChangeSetApproval` previews such a set as one REQ-T07-06 preview and writes only its pending files, through `Generation`, after confirmation.
- `dogfooding` is read from the raw YAML because HarnessConfig is held by T3.37. This is a recorded plan decision.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. An agent's `hscaffold upgrade --yes` is refused naming the rule, logged, nothing written | `tests/module/rule/hook/guard/confirm/test_confirm.py` (refused with rule, logged at INFO without the command), `tests/module/rule/hook/test_flow.py::test_guard_confirm_refuses_an_agent_yes_through_the_tool_mapping`, tests-evidences/pytest.txt | ✅ Pass |
| 2. The person's `upgrade --yes` previews and writes without a question | `tests/module/lifecycle/approval/test_approval.py::test_assume_yes_confirms_at_once_and_asks_nothing`, `tests/module/lifecycle/upgrade/test_dogfooding.py::test_another_project_upgrades_as_before`, the existing upgrade tests unchanged | ✅ Pass |
| 3. No terminal and no `--yes`: preview naming `--yes`, nothing written, exit 1 | `test_approval.py::test_settling_an_unattended_answer_names_the_yes_option_and_fails`, `tests/module/lifecycle/approval/change/test_rule.py`, `test_pack.py`, the existing upgrade tests unchanged | ✅ Pass |
| 4. Own repository with dogfooding off: nothing written, message names the repository and `dogfooding`, exit 1 | `tests/module/lifecycle/upgrade/test_dogfooding.py`, `tests/module/lifecycle/uninstall/test_dogfooding.py`, `tests/module/lifecycle/approval/change/test_refusal.py`, `tests/module/lifecycle/approval/repository/test_repository.py` | ✅ Pass for upgrade, uninstall and change sets. `init` is not guarded (follow-up) |
| 5. Any other project's `upgrade` is unaffected | `test_dogfooding.py::test_another_project_upgrades_as_before`, uninstall `test_another_project_is_not_affected` | ✅ Pass |
| 6. A rule or pack's change set: one preview listing each file and its caller, written files equal the listed ones | `tests/module/lifecycle/approval/change/test_rule.py`, `test_pack.py` (before and after snapshots) | ✅ Pass. No engine caller yet (follow-up) |
| 7. A project with no new keys behaves as today | tests-evidences/pytest.txt (22472 passed, 30 skipped), mypy.txt, ruff-check.txt, ruff-format.txt, verdict.json | ✅ Pass. Only the hook-count tests changed, from six to seven |

## 🔦 Look at first

- The detection and bypass surface of the agent guard: `src/hscaffold/module/rule/hook/guard/confirm/confirm.py` (`_confirms`, which scans for the program and then later words; `-qy` clusters are not caught) and `src/hscaffold/extension/adapter/ai/hook.py` (a shell guard event with no command is refused).
- How the engine recognises its own repository: `src/hscaffold/module/lifecycle/approval/repository/repository.py`. Read `is_own`, where the name alone decides when there is no origin, and `dogfooding_on`, which reads raw YAML. Then where the guard is called, in `src/hscaffold/module/lifecycle/upgrade/upgrade.py` (`upgrade`, before the config is loaded) and `src/hscaffold/module/lifecycle/uninstall/uninstall.py`.
- Upgrade's behaviour must not change: `upgrade.py` `_upgrade_scope`. The `--yes` branch now calls `approval.confirm`, which returns YES at once, as before.
- That the write matches the preview: `src/hscaffold/module/lifecycle/approval/change/change.py` `apply` writes `preview.pending` only, and `Generation` merges the manifest rather than replacing it.
- The Claude settings check: `src/hscaffold/extension/adapter/ai/claude/claude.py` `settings_problems` flags guard-git without guard-confirm.

## 🧐 Assumptions accepted

- The `dogfooding` key is read raw while HarnessConfig refuses it. Accepted for now, because BR-F3-09 keeps dogfooding off until P5. A follow-up adds the field.
- REQ-T08-07's event recording, skill confirmation and environment marker are left out. Accepted: they are Proposed and not in the roadmap row (TKT-8).
- `init`, the spec-folder generation and the skill install are not guarded. Accepted as approved plan scope, with a follow-up.
- The 49 worker assumptions (K01 to K19) are accepted. Each is consistent with the specifications or describes test setup only.

## 🔜 Follow-ups

- Add `dogfooding` to HarnessConfig once T3.37 merges. Until then `dogfooding: true` is refused by `_load_config`.
- Guard `init`, the spec-folder generation and the skill install with OwnRepositoryGuard (AC4's 'generates').
- Wire a real caller (rule add or pack install) that builds a RequiredChangeSet.
- Move HARNESS_FOLDERS to a conf/ catalogue, and decide on the other tools' folders.
- Fix README wording: 'every write of the lifecycle goes through it' overstates what is wired, and the stale 'Hooks that do not exist yet' lines remain in the claude and codex READMEs.
- Remove duplication: `_program` is shared with GuardGitHook, and Upgrade's answer match repeats `WriteApproval.settle`. Catch `-qy` clusters.
- Make the global-scope dogfooding test pin a real outcome instead of catching every exception.
