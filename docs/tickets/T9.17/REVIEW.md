# 🎫 T9.17: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T9.17`

Round 2 (confirm fixes). Both blocking findings of round 1 are fixed. The fix diff changes only four READMEs and adds the checks evidence.

## 🆕 What changed

- The 11 role kinds of REQ-T06-21 join `AgentKind`, so there are 24 kinds. Each one has a `tier`, `tools` and `timeout-s` entry in `agent-kinds` of `app.yaml`. The request builder reads its tiers, its tools and its read-only kinds from that section.
- `ticket-writer` and `efficiency-analyst` become read-only (D59). Every other kind that existed before keeps its tier and its tools.
- The new kinds can be routed, and a step of a workflow pack can name one. No agent definition is rendered for any of them.
- Fix round: the README of the orchestrator and the README of `conf/` now list all ten read-only kinds. The Claude and Codex READMEs list only the 13 rendered agents again.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. AgentKind holds the 11 new kinds, each with its tier and tools | tests-evidences/pytest.txt (tests/model/engine/orchestrator/run/agent/kind/test_enums.py, entry/test_entry.py) | ✅ Pass |
| 2. EfficiencyReportWriting, TicketIntegration and TicketAgent keep their kinds | tests-evidences/pytest.txt | ✅ Pass |
| 3. `agent-kinds` has one entry per kind, read by the request builder | tests-evidences/pytest.txt (tests/engine/orchestrator/run/agent/test_request.py) | ✅ Pass |
| 4. A kind with no entry, or an entry that names no kind, fails a test | tests-evidences/pytest.txt (kind/catalog/test_catalog.py) | ✅ Pass |
| 5. Today's kinds keep their tier and tools, but ticket-writer and efficiency-analyst are read-only | tests-evidences/pytest.txt | ✅ Pass |
| 6. A new kind can be routed through `orchestrator.routing` | tests-evidences/pytest.txt (tests/engine/orchestrator/routing/test_kind.py) | ✅ Pass |
| 7. With no routing, a kind runs on the first tool, and the T5.20 tests pass unchanged | tests-evidences/pytest.txt | ✅ Pass |
| 8. A workflow-pack step can name a new kind | tests-evidences/pytest.txt (tests/model/engine/orchestrator/pack/step/test_step.py, pack/default/test_parity.py) | ✅ Pass |
| 9. No agent definition is rendered for the new kinds | tests-evidences/pytest.txt (test_no_role_kind_brings_a_new_agent_definition) | ✅ Pass |

The full run in tests-evidences/verdict.json passed on the ticket merged onto origin/develop: ruff, mypy, 47,023 pytest tests, the structure check and ticket refs.

## 🔦 Look at first

- Which kinds are read-only. Read-only kinds run in a throwaway worktree (REQ-T06-23), so this list is what stops a reader from writing files: src/hscaffold/conf/app.yaml `agent-kinds` and src/hscaffold/engine/orchestrator/run/agent/request.py (`read_only_kinds`).
- The fixed README passages, read against the code: src/hscaffold/engine/orchestrator/README.md:234, src/hscaffold/conf/README.md:160-164, src/hscaffold/extension/adapter/ai/claude/README.md:227-235, src/hscaffold/extension/adapter/ai/codex/README.md:217-225.
- This ticket touches no identity, permissions or company data.

## 🧐 Assumptions accepted

- No new assumption came in this round. The ones accepted in round 1 still stand.

## 🔜 Follow-ups

- src/hscaffold/engine/orchestrator/README.md:234-235: the passage ends with the broken fragment 'The four of [D59](...)).', which also has a stray ')'. Finish it as conf/README.md does, or drop it.
- src/hscaffold/conf/README.md:163: 'The four names of D59' does not say which four. Name them, or link the passage of D59 meant.
