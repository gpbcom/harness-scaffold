# 🎫 T3.20: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

## 🆕 What changed

- `.claude/harness.json` now holds, as data that names no provider, the ticket-run constants (`max_parallel` 8, `max_fix_rounds` 2, `outline_parts` 3), each agent kind's `tier`, `reasoning` and `max_turns`, and a `catalogue` that maps each tier to the model (strong to opus, mid to sonnet, light to haiku) and each reasoning level to its effort.
- The run gate reads that file in its one runner step (a new `settings` step). `MAX_PARALLEL`, `MAX_FIX_ROUNDS` and `OUTLINE_PARTS` are set from it. If it cannot be read, the run keeps today's values and logs the D47 fallback line.
- Every `agent(...)` call goes through one recording wrapper that logs `Step <label>: agent <kind>, tier <t>, model <m>, reasoning <r>` (`not known` when there are no settings). Calls made before the gate returns are held and logged after it. No prompt, label or schema changes.
- Each file in `.claude/agents/` now ends with `**Turn limit:** <n> turns.`, equal to its frontmatter `maxTurns` and its `max_turns` setting. The frontmatter model and effort are unchanged, so every agent runs on the model it ran on before.
- The TKT-7 page and `enforcement.json` name the four new wiring tests.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Constants and tiers come from `.claude/harness.json` as provider-neutral data | `test_workflow_settings.py::test_the_outline_parts_come_from_the_settings`, `::test_the_fix_rounds_bound_the_review_rounds`, `test_agent_tiers.py::test_workflows_and_agents_name_no_model_provider_or_tool` | ✅ Pass |
| 2. Each agent's instructions end with its turn limit, and the test fails when they differ | `test_agent_turn_limits.py::test_every_agent_ends_with_its_turn_limit`, `::test_a_copy_with_another_number_is_found`, `::test_a_copy_without_the_line_is_found` | ✅ Pass |
| 3. When a step ends, its model and reasoning level are recorded | `test_step_records.py::test_the_logs_hold_the_model_and_reasoning_of_each_kind_of_step`, `::test_every_agent_call_has_exactly_one_step_line` | ✅ Pass (in the simulator; see the follow-up on the real Workflow tool) |
| 4. Each kind's tier is the model it ran on before (BR-F5-10) | `test_agent_tiers.py::test_each_agent_kind_is_on_its_tier_and_reasoning_level`, `::test_the_catalogue_maps_each_agent_to_the_model_and_effort_it_ran_on` | ✅ Pass |
| 5. A run recorded before is shown as before | `test_step_records.py::test_the_prompts_and_labels_are_the_same_with_and_without_settings`, `test_workflow_settings.py::test_without_settings_the_run_has_today_values_and_says_so`; no progress reader was changed | ✅ Pass |
| 6. The existing harness tests pass as they are | `tests-evidences/pytest-harness.txt` (2973 passed), `tests-evidences/pytest-conventions.txt` (221 passed) | ✅ Pass |

## 🔦 Look at first

- The recording wrapper and the deferred settings: `.claude/workflows/ticket-run.js` lines 19-75 (`recordedAgent`, `agent = recordedAgent`, `settingsOf`, `applySettings`). This relies on `agent` being assignable in the real Workflow tool.
- The new gate step and how its output is read: `.claude/workflows/ticket-run.js` around lines 902-906. The whole of harness.json goes through the haiku runner.
- The data itself: `.claude/harness.json` (the `agents` and `catalogue` maps), checked against the agents' frontmatter by `tests/harness/wiring/tiers/test_agent_tiers.py`.
- No identity, permission or company-data path is touched. The change stays inside the bootstrap harness.

## 🧐 Assumptions accepted

- The ticket's own assumptions (only model and reasoning are recorded, since provider, turns and tokens are left for T5.25; the harness.json shape was proposed by the planner): accepted. They match the roadmap row and D43.
- K01 to K08: all accepted (see `assumptions_accepted`). The only one to check in real use is K06, that `agent` can be reassigned in the real Workflow tool.

## 🔜 Follow-ups

- Print harness.json as one compact JSON line in the gate's `settings` step, so the runner does not have to copy back about 105 lines (K06).
- Add upper bounds in `settingsOf`, with `max_parallel` at most 8 (TKT-4) (K06).
- TKT-7 page: the step records go to the run's log, not to PROGRESS.md. Also wrap the long Check line (K07).
- Confirm that `Step ...` lines appear on the first real run. If they do not, use an explicit wrapper at the call sites (K06).
- Make the explainer's tier in the test SETTINGS of `test_step_records.py` match the real one (mid) (K04).
