# 🎫 T8.02: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T8.02`

## 🆕 What changed

- `hscaffold qa personas [--dry-run]` is a new `qa` Typer group. The command holds no logic and calls `PersonaFlow`.
- The flow does these steps in order:
  - checks `modules.qa`;
  - indexes the IDs of `docs/specs` and checksums them;
  - copies the specifications to a temporary folder outside the project;
  - runs a read-only headless agent (read and search tools only) through the AI tool adapter.
- The agent's YAML answer is retried once with the cause of the refusal. After a second bad answer the flow raises `agent-output-invalid` and writes nothing.
- `PersonaRoster` checks every record against the T8.01 contract with the known IDs, refusing unknown or empty `spec-refs` and naming the persona and the ID. It then merges with the records on disk, so a persona's id never changes. New personas are drafts, approved ones stay approved, and personas no longer drawn are retired.
- `PersonaStore` writes `<id>.yaml` and `index.yaml` (new model `PersonaInventory`: the checksum and the sorted ids) as UTF-8 bytes with `\n` line ends, and skips any file whose bytes are unchanged. If the checksum is unchanged, the flow prints the table and starts no agent.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. One record per persona, each citing an existing ID | `test_flow.py::test_one_record_per_persona_and_an_index_are_written`, `tests-evidences/pytest.txt` (Linux only; writes are bytes with `\n`) | ✅ Pass |
| 2. Unknown ID refused, persona and ID named, valid ones written | `test_refusal.py::test_a_record_citing_an_unknown_id_is_refused_and_the_valid_one_is_written` | ✅ Pass |
| 3. Empty `spec-refs` refused | `test_refusal.py::test_a_record_with_no_specification_reference_is_refused`, `test_roster.py` | ✅ Pass |
| 4. `--dry-run` writes nothing, prints the inventory | `test_flow.py::test_a_dry_run_writes_nothing_and_prints_the_inventory`, `tests/command/qa/test_personas.py::test_a_dry_run_prints_the_inventory_and_writes_nothing` | ✅ Pass |
| 5. Re-run on unchanged specs: same ids, byte-identical files | `test_rerun.py` (both tests), `test_personas.py::test_unchanged_specifications_print_the_table_and_leave_every_file_byte_identical`, `test_store.py` (mtime check) | ✅ Pass |
| 6. A read outside the specs is denied and named in the log | `test_flow.py::test_the_agent_works_outside_the_project_on_the_specification_files_only`, `test_flow.py::test_a_denied_read_is_named_by_a_warning` | ✅ Pass (denial is reported by the agent itself; real enforcement is T8.04's, see follow-ups) |
| 7. Module off: says so, gives the line to add, writes nothing | `test_flow.py::test_a_project_with_the_qa_module_off_is_refused_and_writes_nothing`, `test_personas.py` (same name) | ✅ Pass |
| 8. Invalid YAML: one retry, then `agent-output-invalid`, previous records kept | `test_refusal.py::test_two_answers_that_are_not_yaml_raise_agent_output_invalid_and_keep_the_records`, `test_agent.py::test_an_invalid_first_answer_is_retried_with_the_parse_error` | ✅ Pass |

The checks ran on the ticket's changes merged onto `origin/develop` 6d83368b1 (ruff, format, mypy and pytest: 23519 passed), per `tests-evidences/verdict.json`.

## 🔦 Look at first

- **Isolation (BR-F8-01):** the copy to a temporary folder, and a request with only `READ` and `SEARCH`. A denied read is only what the agent lists under `denied`: `src/hscaffold/module/qa/persona/flow.py` (`_draw`), `src/hscaffold/module/qa/persona/agent/agent.py` (`_request`, `parse`), `src/hscaffold/module/qa/persona/bundle/bundle.py` (`files`, `export`).
- **Stable ids and statuses on merge:** `src/hscaffold/module/qa/persona/roster/roster.py` (`merge`).
- **Nothing from a prompt or an answer is logged or quoted:** the parse error is reduced to its class name and raised `from None` (`agent.py:127-131`), and store errors carry only file names (`store.py`).
- **The unchanged-checksum shortcut** (`flow.py:153-158`) is what makes AC5 hold. Any change to the specifications runs the agent again.

## 🧐 Assumptions accepted

- The Proposed names (command, `qa/personas`, `index.yaml`, `agent-output-invalid`) are used as Proposed. Accepted, since the specifications leave them open.
- `docs/specs` is a constant because there is no `specs.root` key yet. Accepted, consistent with the spec module.
- The parse error is passed as its class name only. Accepted, because no answer text can leak.
- The adapter is chosen inside `PersonaFlow`, not through `TicketAgent`. Accepted, as it avoids coupling two modules.
- Records whose id matches but whose name differs are treated as the same persona. Accepted, as it keeps ids stable. The collision case is a follow-up.
- The test stand-in is a real child process run through `AgentRun`. Accepted, as it gives a full flow with no mocks.
- The README node counts were kept from develop (K20). Accepted for the merge, with a follow-up to recount.

## 🔜 Follow-ups

- The tool, not the agent, must enforce and report denied reads before real runs (T8.04): `agent.py`, `flow.py`.
- `merge` can silently drop one of two drawn personas that resolve to the same previous persona: `roster.py`.
- A persona with id `index` is overwritten by `index.yaml`, so reserve that id: `roster.py`, `store.py`.
- `SpecBundle.files` follows symlinks out of `docs/specs` into the agent's copy: `bundle.py`.
- The exit-code tables omit the other exit-1 errors (`agent-output-invalid`, missing specifications, no AI tool, store errors): `module/qa/README.md`, `command/README.md`, the `personas.py` Notes.
- The Code graph paragraph of `command/README.md` should be recounted from the redrawn graph.
