# 🎫 T5.20: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets`

## 🆕 What changed

- `AgentRouting` picks a tool from `ai-tools` for each agent kind, through `orchestrator.routing`. A kind the routing does not name runs on the first tool. Adapters are loaded on first use, and `provider_for` gives the provider whose budget the kind uses.
- When `harness.yaml` is loaded, a routing to a tool that is not in `ai-tools` is refused (`SEOrchestratorConfigInvalidRouting`). The message names the file, the tool and the tools of `ai-tools`.
- `TicketRun` builds a routing when it is given no adapter. Before any worktree is made, it checks that each routed tool is installed and headless. Workers, the integrator, the reviewer and the fixers each start on the tool of their kind.
- The journal records the `tool` of each task when it starts, and keeps it through the end and the integration. A start with no tool writes the same bytes as before.
- `RoutedStepPerformer` wraps a pack's performer. It records each agent step's tool and changes neither the step nor the pack.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Reviewer on the second tool, workers on the first, each with its provider's tier and level | `test_the_reviewer_runs_on_the_second_tool_and_every_worker_on_the_first`, `test_the_model_of_a_kind_is_the_routed_tool_s_model_of_its_tier` | ✅ Pass |
| 2. A routing to a tool not in `ai-tools` is refused when loaded, naming the tools | `test_loading_a_route_to_a_tool_not_in_ai_tools_is_refused_with_the_path_and_the_tools` | ✅ Pass |
| 3. No routing: every kind runs on the first tool, and the T5.07 tests are unchanged | `test_with_no_routing_every_kind_runs_on_the_first_tool`, `tests-evidences/pytest.txt` (35406 passed) | ✅ Pass |
| 4. A routed tool that is not installed is reported with its kind and tool, as an error | `test_a_routed_tool_that_is_not_installed_is_refused_before_any_worktree_or_agent`, `test_an_unusable_routed_tool_is_refused_with_its_kind_and_tool` | ✅ Pass |
| 5. Default pack routed across two stand-ins: each kind goes to its tool, the journal records it, and no agent starts on an unnamed tool | `test_each_agent_step_of_the_default_pack_gets_the_tool_of_its_kind`, `test_no_step_gets_a_tool_the_routing_does_not_name`, `test_each_worker_runs_on_the_tool_of_its_kind_and_the_journal_records_it` | ✅ Pass |
| 6. Two providers: a 429 holds only that provider's agents | `test_a_rate_limit_of_the_reviewer_s_provider_does_not_hold_the_workers` | ✅ Pass (unit level: no run meters credits yet, T5.14) |
| 7. A routing changes no control of a pack | `test_a_routed_run_hands_on_every_step_and_changes_no_control_of_the_pack`, `test_the_configuration_is_never_changed` | ✅ Pass |
| 8. No new keys: behaves as today | `test_a_file_without_a_routing_loads_as_before`, `test_a_start_without_a_tool_writes_the_same_bytes_as_before`, `tests-evidences/pytest.txt` | ✅ Pass |

## 🔦 Look at first

- **Agents that ignore the routing:** `/ticket-plan`'s planner, the ticket writer and the efficiency analyst still start on the first tool. A `planner: codex` route loads without error and is then ignored. The criteria cover only the ticket run, so this is a follow-up. Decide whether you want it before release: `src/hscaffold/module/ticket/plan/planning.py:201`, `src/hscaffold/module/ticket/opening/opening.py:265`, `src/hscaffold/module/rule/efficiency/writing/writing.py:90`.
- **The default path has changed:** with no adapter given, `TicketRun.initialize` now always builds an `AgentRouting`. As a result, each task records `tool: <first tool>` and the first tool is checked twice: `src/hscaffold/module/ticket/run/run.py:176-200`.
- **The routing check runs after the models:** `src/hscaffold/core/config/file.py:286-309, 413`. The refused tool goes into the exception, never into the log.
- **Each worker gets its adapter:** the adapter is resolved inside the slot's try block, and the tool is passed to `task_started`: `src/hscaffold/module/ticket/run/wave/wave.py:263-275`. The same is done in the fix round: `src/hscaffold/module/ticket/review/fix/fix.py:130-136`.
- There is no identity, permission or company-data surface, and no secret appears in code or logs.

## 🧐 Assumptions accepted

- Tests use real `AiToolId` names served by stand-in adapters (K01, K02, K05): accepted, because the configuration stays validated.
- With no routing set, the journal still records the first tool (K11): accepted, because the change only adds data, old journals load, and the byte-for-byte test covers runs with no tool.
- An unusable `harness.yaml` is now reported before the plan approval, and the gate still checks the first tool (K11): accepted, because the run still stops with an error and the T5.07 tests are unchanged.
- A restart with no tool removes the earlier tool, and the model checks only the kebab-case shape (K04, K09): accepted, because they follow the pinned interface and the file class checks membership in `ai-tools`.
- The new constructor case in `test_catalog.py`: accepted as normal upkeep, with nothing exempted or weakened (TKT-19).
- Everything else the workers reported (K03, K06 to K08, K12 to K15) is accepted, because it follows REQ-T06-16 and TKT-29.

## 🔜 Follow-ups

- Route the planner, the ticket writer and the efficiency analyst through `AgentRouting`. Until then, the READMEs should say these agents are not routed (`engine/orchestrator/README.md` says "spend a planner on one provider"), and should not say a caller passes `provider_for` to the credit check, since none does yet.
- `module/ticket/README.md` says the routing was built "by T6.16"; it should say T5.20. Also say that a routing is built only when no adapter is given either.
- The README examples use `claude` and `other-tool` as tool ids; the real id is `claude-code`.
- Stop checking the first tool twice on the default path (`run.py`).
- Merge the three pairs of stand-in tools in the tests into one shared pair.
- In the run test, also check the reasoning level of each request.
- Update the Notes of `validate_routing` in `model/core/config/orchestrator/config.py` after T6.02 merges.
- `provider_for` should read the provider an `OpenAgentAdapter` keeps on its instance (T5.26).
