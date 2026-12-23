# 🎫 T8.02: Personas from the specifications

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A new command, `hscaffold qa personas [--dry-run]`, draws the QA personas of a product from its specifications and prints them as a table.
- Each persona is a record of its own, `<id>.yaml`, with an `index.yaml` holding the specifications checksum and the sorted ids.
- A re-run on unchanged specifications draws nothing and leaves every file byte-identical; a changed specification keeps each persona's id and its approved status.
- A record citing an unknown or empty specification ID is refused with the persona and the ID named; the valid ones are still written.

## 🏗️ How it works

1. **Command:** the `qa` group is registered on the root application in [`src/hscaffold/command/hscaffold.py:129`](../../../src/hscaffold/command/hscaffold.py#L129). [`src/hscaffold/command/qa/qa.py:41`](../../../src/hscaffold/command/qa/qa.py#L41) builds the group and `QaPersonasCommand.personas` holds one statement that calls the flow ([`src/hscaffold/command/qa/personas.py:50-67`](../../../src/hscaffold/command/qa/personas.py#L50-L67)).
2. **Module check:** `PersonaFlow.personas` loads `harness.yaml` and raises `SEPersonaModuleOff`, with the line to add, when `modules.qa` is false, before anything is read ([`src/hscaffold/module/qa/persona/flow.py:131-147`](../../../src/hscaffold/module/qa/persona/flow.py#L131-L147)).
3. **Index and checksum:** `SpecBundle` lists the files of `docs/specs` without hidden folders ([`src/hscaffold/module/qa/persona/bundle/bundle.py:56-78`](../../../src/hscaffold/module/qa/persona/bundle/bundle.py#L56-L78)), the IDs ([`bundle.py:80`](../../../src/hscaffold/module/qa/persona/bundle/bundle.py#L80)) and a checksum of the bytes ([`bundle.py:102`](../../../src/hscaffold/module/qa/persona/bundle/bundle.py#L102)).
4. **Unchanged shortcut:** when the stored checksum equals the new one and records exist, the flow prints the table and starts no agent ([`flow.py:153-158`](../../../src/hscaffold/module/qa/persona/flow.py#L153-L158)). `PersonaStore.records` and `inventory` read the disk ([`src/hscaffold/module/qa/persona/store/store.py:91-147`](../../../src/hscaffold/module/qa/persona/store/store.py#L91-L147)).
5. **Isolated agent run:** `_draw` copies the specifications into a temporary folder outside the project, removed at the end ([`flow.py:112-125`](../../../src/hscaffold/module/qa/persona/flow.py#L112-L125), [`bundle.py:122-140`](../../../src/hscaffold/module/qa/persona/bundle/bundle.py#L122-L140)). The adapter is the one given or the first configured AI tool ([`flow.py:87-110`](../../../src/hscaffold/module/qa/persona/flow.py#L87-L110)). The request carries the read and search tools only and that folder as working folder ([`src/hscaffold/module/qa/persona/agent/agent.py:92-113`](../../../src/hscaffold/module/qa/persona/agent/agent.py#L92-L113)).
6. **Answer and one retry:** `draw` runs the agent up to `ATTEMPTS_MAX` times, retrying with the cause ([`agent.py:149-178`](../../../src/hscaffold/module/qa/persona/agent/agent.py#L149-L178)); `parse` accepts a YAML mapping with a list of mappings, reduces a YAML error to its class name, raises `from None`, and warns for each denied path the agent lists ([`agent.py:115-147`](../../../src/hscaffold/module/qa/persona/agent/agent.py#L115-L147)). After the last bad answer it raises `agent-output-invalid` and nothing is written.
7. **Validation:** `PersonaRoster.validate` checks each record against the T8.01 contract with the known IDs, refusing a bad record with a message naming it, and keeps the valid ones ([`src/hscaffold/module/qa/persona/roster/roster.py:98-130`](../../../src/hscaffold/module/qa/persona/roster/roster.py#L98-L130)).
8. **Merge:** `merge` matches each drawn persona to a previous one by folded spec-name, then by id, keeps the old id, keeps `approved`, makes the rest `draft`, and retires the personas no longer drawn ([`roster.py:132-170`](../../../src/hscaffold/module/qa/persona/roster/roster.py#L132-L170)).
9. **Output and write:** the flow prints the table ([`src/hscaffold/module/qa/persona/table/table.py:50`](../../../src/hscaffold/module/qa/persona/table/table.py#L50)), the added and retired ids and the refusals. Unless `--dry-run`, `PersonaStore.write` writes each record and `index.yaml` as UTF-8, skipping any file whose bytes are the same ([`store.py:149-183`](../../../src/hscaffold/module/qa/persona/store/store.py#L149-L183)). The index is the new `PersonaInventory` model ([`src/hscaffold/model/module/qa/persona/inventory/inventory.py:18`](../../../src/hscaffold/model/module/qa/persona/inventory/inventory.py#L18)).
10. **Exit:** any refusal gives `FAILURE` ([`flow.py:175-177`](../../../src/hscaffold/module/qa/persona/flow.py#L175-L177)). Every `SEPersona*` error carries `EXIT_CODE` `FAILURE` ([`src/hscaffold/module/qa/persona/exception/persona_errors.py:11-78`](../../../src/hscaffold/module/qa/persona/exception/persona_errors.py#L11-L78)).

```mermaid
flowchart LR
    C[qa personas] --> F[PersonaFlow]
    F --> B[SpecBundle: ids, checksum, export]
    F --> S[PersonaStore: records, index]
    F --> A[PersonaAgent: read-only run, one retry]
    A --> R[PersonaRoster: validate, merge]
    R --> S
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [623-635](../../../src/hscaffold/command/README.md#L623), [658-659](../../../src/hscaffold/command/README.md#L658), [704-707](../../../src/hscaffold/command/README.md#L704), [745-746](../../../src/hscaffold/command/README.md#L745), [942-951](../../../src/hscaffold/command/README.md#L942) | +31 | −0 |
| [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py) | Modified | [18](../../../src/hscaffold/command/hscaffold.py#L18), [101](../../../src/hscaffold/command/hscaffold.py#L101), [129](../../../src/hscaffold/command/hscaffold.py#L129) | +3 | −1 |
| [`src/hscaffold/command/qa/__init__.py`](../../../src/hscaffold/command/qa/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/command/qa/personas.py`](../../../src/hscaffold/command/qa/personas.py) | Added | [1-67](../../../src/hscaffold/command/qa/personas.py#L1) | +67 | −0 |
| [`src/hscaffold/command/qa/qa.py`](../../../src/hscaffold/command/qa/qa.py) | Added | [1-50](../../../src/hscaffold/command/qa/qa.py#L1) | +50 | −0 |
| [`src/hscaffold/model/module/qa/.graphify/graph.svg`](../../../src/hscaffold/model/module/qa/.graphify/graph.svg) | Modified | 🔄 generated | +9559 | −9088 |
| [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md) | Modified | [21-22](../../../src/hscaffold/model/module/qa/README.md#L21), [44](../../../src/hscaffold/model/module/qa/README.md#L44), [166-171](../../../src/hscaffold/model/module/qa/README.md#L166), [225](../../../src/hscaffold/model/module/qa/README.md#L225), [240](../../../src/hscaffold/model/module/qa/README.md#L240), [258-267](../../../src/hscaffold/model/module/qa/README.md#L258) | +21 | −6 |
| [`src/hscaffold/model/module/qa/persona/inventory/__init__.py`](../../../src/hscaffold/model/module/qa/persona/inventory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/persona/inventory/exception/__init__.py`](../../../src/hscaffold/model/module/qa/persona/inventory/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/qa/persona/inventory/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/qa/persona/inventory/exception/persona_inventory_exceptions.py`](../../../src/hscaffold/model/module/qa/persona/inventory/exception/persona_inventory_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/module/qa/persona/inventory/exception/persona_inventory_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/qa/persona/inventory/inventory.py`](../../../src/hscaffold/model/module/qa/persona/inventory/inventory.py) | Added | [1-82](../../../src/hscaffold/model/module/qa/persona/inventory/inventory.py#L1) | +82 | −0 |
| [`src/hscaffold/module/qa/.graphify/graph.svg`](../../../src/hscaffold/module/qa/.graphify/graph.svg) | Modified | 🔄 generated | +5434 | −1852 |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | Modified | [8](../../../src/hscaffold/module/qa/README.md#L8), [16-17](../../../src/hscaffold/module/qa/README.md#L16), [22](../../../src/hscaffold/module/qa/README.md#L22), [24-26](../../../src/hscaffold/module/qa/README.md#L24), [33](../../../src/hscaffold/module/qa/README.md#L33), [57](../../../src/hscaffold/module/qa/README.md#L57), [118-191](../../../src/hscaffold/module/qa/README.md#L118), [280-284](../../../src/hscaffold/module/qa/README.md#L280), [295-302](../../../src/hscaffold/module/qa/README.md#L295), [309-318](../../../src/hscaffold/module/qa/README.md#L309), [324-326](../../../src/hscaffold/module/qa/README.md#L324) | +109 | −10 |
| [`src/hscaffold/module/qa/persona/__init__.py`](../../../src/hscaffold/module/qa/persona/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/persona/agent/__init__.py`](../../../src/hscaffold/module/qa/persona/agent/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/persona/agent/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/persona/agent/agent.py`](../../../src/hscaffold/module/qa/persona/agent/agent.py) | Added | [1-180](../../../src/hscaffold/module/qa/persona/agent/agent.py#L1) | +180 | −0 |
| [`src/hscaffold/module/qa/persona/bundle/__init__.py`](../../../src/hscaffold/module/qa/persona/bundle/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/persona/bundle/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/persona/bundle/bundle.py`](../../../src/hscaffold/module/qa/persona/bundle/bundle.py) | Added | [1-140](../../../src/hscaffold/module/qa/persona/bundle/bundle.py#L1) | +140 | −0 |
| [`src/hscaffold/module/qa/persona/exception/__init__.py`](../../../src/hscaffold/module/qa/persona/exception/__init__.py) | Added | [1-21](../../../src/hscaffold/module/qa/persona/exception/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/module/qa/persona/exception/persona_errors.py`](../../../src/hscaffold/module/qa/persona/exception/persona_errors.py) | Added | [1-78](../../../src/hscaffold/module/qa/persona/exception/persona_errors.py#L1) | +78 | −0 |
| [`src/hscaffold/module/qa/persona/flow.py`](../../../src/hscaffold/module/qa/persona/flow.py) | Added | [1-177](../../../src/hscaffold/module/qa/persona/flow.py#L1) | +177 | −0 |
| [`src/hscaffold/module/qa/persona/roster/__init__.py`](../../../src/hscaffold/module/qa/persona/roster/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/persona/roster/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/persona/roster/roster.py`](../../../src/hscaffold/module/qa/persona/roster/roster.py) | Added | [1-170](../../../src/hscaffold/module/qa/persona/roster/roster.py#L1) | +170 | −0 |
| [`src/hscaffold/module/qa/persona/store/__init__.py`](../../../src/hscaffold/module/qa/persona/store/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/persona/store/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/persona/store/store.py`](../../../src/hscaffold/module/qa/persona/store/store.py) | Added | [1-183](../../../src/hscaffold/module/qa/persona/store/store.py#L1) | +183 | −0 |
| [`src/hscaffold/module/qa/persona/table/__init__.py`](../../../src/hscaffold/module/qa/persona/table/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/persona/table/table.py`](../../../src/hscaffold/module/qa/persona/table/table.py) | Added | [1-67](../../../src/hscaffold/module/qa/persona/table/table.py#L1) | +67 | −0 |
| [`tests/command/qa/test_personas.py`](../../../tests/command/qa/test_personas.py) | Added | [1-131](../../../tests/command/qa/test_personas.py#L1) | +131 | −0 |
| [`tests/command/qa/test_qa.py`](../../../tests/command/qa/test_qa.py) | Added | [1-34](../../../tests/command/qa/test_qa.py#L1) | +34 | −0 |
| [`tests/model/module/qa/persona/inventory/test_inventory.py`](../../../tests/model/module/qa/persona/inventory/test_inventory.py) | Added | [1-74](../../../tests/model/module/qa/persona/inventory/test_inventory.py#L1) | +74 | −0 |
| [`tests/module/qa/persona/agent/test_agent.py`](../../../tests/module/qa/persona/agent/test_agent.py) | Added | [1-85](../../../tests/module/qa/persona/agent/test_agent.py#L1) | +85 | −0 |
| [`tests/module/qa/persona/bundle/test_bundle.py`](../../../tests/module/qa/persona/bundle/test_bundle.py) | Added | [1-100](../../../tests/module/qa/persona/bundle/test_bundle.py#L1) | +100 | −0 |
| [`tests/module/qa/persona/exception/test_persona_errors.py`](../../../tests/module/qa/persona/exception/test_persona_errors.py) | Added | [1-62](../../../tests/module/qa/persona/exception/test_persona_errors.py#L1) | +62 | −0 |
| [`tests/module/qa/persona/fake/adapter.py`](../../../tests/module/qa/persona/fake/adapter.py) | Added | [1-101](../../../tests/module/qa/persona/fake/adapter.py#L1) | +101 | −0 |
| [`tests/module/qa/persona/flow/conftest.py`](../../../tests/module/qa/persona/flow/conftest.py) | Added | [1-106](../../../tests/module/qa/persona/flow/conftest.py#L1) | +106 | −0 |
| [`tests/module/qa/persona/flow/helpers.py`](../../../tests/module/qa/persona/flow/helpers.py) | Added | [1-26](../../../tests/module/qa/persona/flow/helpers.py#L1) | +26 | −0 |
| [`tests/module/qa/persona/flow/test_flow.py`](../../../tests/module/qa/persona/flow/test_flow.py) | Added | [1-184](../../../tests/module/qa/persona/flow/test_flow.py#L1) | +184 | −0 |
| [`tests/module/qa/persona/flow/test_refusal.py`](../../../tests/module/qa/persona/flow/test_refusal.py) | Added | [1-98](../../../tests/module/qa/persona/flow/test_refusal.py#L1) | +98 | −0 |
| [`tests/module/qa/persona/flow/test_rerun.py`](../../../tests/module/qa/persona/flow/test_rerun.py) | Added | [1-107](../../../tests/module/qa/persona/flow/test_rerun.py#L1) | +107 | −0 |
| [`tests/module/qa/persona/roster/test_roster.py`](../../../tests/module/qa/persona/roster/test_roster.py) | Added | [1-181](../../../tests/module/qa/persona/roster/test_roster.py#L1) | +181 | −0 |
| [`tests/module/qa/persona/store/test_store.py`](../../../tests/module/qa/persona/store/test_store.py) | Added | [1-149](../../../tests/module/qa/persona/store/test_store.py#L1) | +149 | −0 |
| [`tests/module/qa/persona/table/test_table.py`](../../../tests/module/qa/persona/table/test_table.py) | Added | [1-98](../../../tests/module/qa/persona/table/test_table.py#L1) | +98 | −0 |
| **42 files** | | | **+17940** | **−10957** |
<!-- /changes -->

- [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py), lines [`18`](../../../src/hscaffold/command/hscaffold.py#L18) and [`129`](../../../src/hscaffold/command/hscaffold.py#L129): imports and registers the `qa` group.
- [`src/hscaffold/command/qa/qa.py`](../../../src/hscaffold/command/qa/qa.py) and [`src/hscaffold/command/qa/personas.py`](../../../src/hscaffold/command/qa/personas.py): the group and its logic-free command, on `LifecycleCommand` for the shared roots and exit codes. [`src/hscaffold/command/qa/__init__.py`](../../../src/hscaffold/command/qa/__init__.py) is the package marker.
- [`src/hscaffold/model/module/qa/persona/inventory/inventory.py`](../../../src/hscaffold/model/module/qa/persona/inventory/inventory.py) with its [`exception package`](../../../src/hscaffold/model/module/qa/persona/inventory/exception/persona_inventory_exceptions.py): the checksum and sorted ids of `index.yaml`, lines [`27-82`](../../../src/hscaffold/model/module/qa/persona/inventory/inventory.py#L27-L82). Package files: [`inventory/__init__.py`](../../../src/hscaffold/model/module/qa/persona/inventory/__init__.py), [`exception/__init__.py`](../../../src/hscaffold/model/module/qa/persona/inventory/exception/__init__.py).
- [`src/hscaffold/module/qa/persona/flow.py`](../../../src/hscaffold/module/qa/persona/flow.py): the orchestration above, one entity per folder below it: [`agent.py`](../../../src/hscaffold/module/qa/persona/agent/agent.py), [`bundle.py`](../../../src/hscaffold/module/qa/persona/bundle/bundle.py), [`roster.py`](../../../src/hscaffold/module/qa/persona/roster/roster.py), [`store.py`](../../../src/hscaffold/module/qa/persona/store/store.py), [`table.py`](../../../src/hscaffold/module/qa/persona/table/table.py) and [`persona_errors.py`](../../../src/hscaffold/module/qa/persona/exception/persona_errors.py). Package markers: [`persona/__init__.py`](../../../src/hscaffold/module/qa/persona/__init__.py), [`agent/__init__.py`](../../../src/hscaffold/module/qa/persona/agent/__init__.py), [`bundle/__init__.py`](../../../src/hscaffold/module/qa/persona/bundle/__init__.py), [`exception/__init__.py`](../../../src/hscaffold/module/qa/persona/exception/__init__.py), [`roster/__init__.py`](../../../src/hscaffold/module/qa/persona/roster/__init__.py), [`store/__init__.py`](../../../src/hscaffold/module/qa/persona/store/__init__.py), [`table/__init__.py`](../../../src/hscaffold/module/qa/persona/table/__init__.py).
- READMEs and graphs: [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) (section on how the personas are drawn), [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) (the qa group), [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md), and the redrawn graphs [`command`](../../../src/hscaffold/command/.graphify/graph.svg), [`model qa`](../../../src/hscaffold/model/module/qa/.graphify/graph.svg), [`module qa`](../../../src/hscaffold/module/qa/.graphify/graph.svg).
- Tests, with real files and a real child process, no mocks: the stand-in adapter [`tests/module/qa/persona/fake/adapter.py`](../../../tests/module/qa/persona/fake/adapter.py); the full flow in [`conftest.py`](../../../tests/module/qa/persona/flow/conftest.py), [`helpers.py`](../../../tests/module/qa/persona/flow/helpers.py), [`test_flow.py`](../../../tests/module/qa/persona/flow/test_flow.py), [`test_refusal.py`](../../../tests/module/qa/persona/flow/test_refusal.py) and [`test_rerun.py`](../../../tests/module/qa/persona/flow/test_rerun.py); units in [`test_agent.py`](../../../tests/module/qa/persona/agent/test_agent.py), [`test_bundle.py`](../../../tests/module/qa/persona/bundle/test_bundle.py), [`test_persona_errors.py`](../../../tests/module/qa/persona/exception/test_persona_errors.py), [`test_roster.py`](../../../tests/module/qa/persona/roster/test_roster.py), [`test_store.py`](../../../tests/module/qa/persona/store/test_store.py), [`test_table.py`](../../../tests/module/qa/persona/table/test_table.py), [`test_inventory.py`](../../../tests/model/module/qa/persona/inventory/test_inventory.py); the command in [`test_qa.py`](../../../tests/command/qa/test_qa.py) and [`test_personas.py`](../../../tests/command/qa/test_personas.py).

## 🧪 How to test it

```bash
uv run pytest tests/module/qa/persona tests/model/module/qa/persona tests/command/qa -n 2
uv run pytest tests/convention -n 2
uv run mypy src/hscaffold
```

The first runs the flow, units and command tests; the others check the conventions and the types.

## 🧾 Evidence

- [Onto develop](tests-evidences/onto-develop.txt): the ticket's changes merge onto `origin/develop`.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): clean.
- [mypy](tests-evidences/mypy.txt): clean.
- [pytest](tests-evidences/pytest.txt): 23519 passed.
- [Verdict](tests-evidences/verdict.json): every check passed.
- [Plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt) and [ticket refs](tests-evidences/ticket-refs.txt): planning checks.

## 🧐 Assumptions accepted

- The command name, `--dry-run`, `qa/personas`, `index.yaml` and `agent-output-invalid` are Proposed and used as such.
- A tool with no headless mode stops the command (`SEAdapterHeadlessUnavailable` propagates), the most conservative reading of Q9.
- The specifications folder is the constant `docs/specs`, as there is no `specs.root` key yet.
- `index.yaml` is read with `yaml.safe_load` and `PersonaInventory.model_validate`, errors wrapped without quoting record values.
- When a drawn persona's name changed but its id matches a previous one, it keeps that id; the collision case is a follow-up.
- The parse error reaches the retry as the YAML error class name only, raised `from None`, so no answer text leaks (BR-F8-01).
- The adapter is chosen in `PersonaFlow`, not through `TicketAgent`, so the qa module does not depend on the ticket module.
- The temporary export folder lies outside the project and is removed after the run; tested.
- The stand-in adapter runs a real child process through `AgentRun`, so the flow tests are full-flow.
- The mypy fixes in test helpers (`JsonValue`, `typer.testing.Result`, a `Tuple` ClassVar) leave the mypy evidence clean.
- Each README lists all seven cited pages under Related documentation; the repetition is accepted.
- The two earlier convention failures were in other tasks' files and are resolved.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`agent.py`](../../../src/hscaffold/module/qa/persona/agent/agent.py), [`flow.py`](../../../src/hscaffold/module/qa/persona/flow.py), [`test_flow.py`](../../../tests/module/qa/persona/flow/test_flow.py) | The only record of a denied read is the agent's own `denied` list ([`agent.py:139-145`](../../../src/hscaffold/module/qa/persona/agent/agent.py#L139-L145)). The engine enforces only `tools=[READ, SEARCH]` and a temporary folder, and the Claude adapter turns that into `--allowedTools`, which does not stop an absolute-path read outside the export. Before real runs, have the tool's deny rules (or the T8.04 isolated runner) enforce and report the denial, and log what the tool reports. AC6 is accepted for this ticket as isolation is T8.04's scope. |
| [`roster.py`](../../../src/hscaffold/module/qa/persona/roster/roster.py), [`test_roster.py`](../../../tests/module/qa/persona/roster/test_roster.py) | In `merge` ([`roster.py:153-161`](../../../src/hscaffold/module/qa/persona/roster/roster.py#L153-L161)), two drawn personas resolving to the same previous persona overwrite each other in `written`, so a valid persona vanishes unnamed. Refuse the second with a named message, or give it its own id, and test it. |
| [`roster.py`](../../../src/hscaffold/module/qa/persona/roster/roster.py), [`store.py`](../../../src/hscaffold/module/qa/persona/store/store.py), [`test_store.py`](../../../tests/module/qa/persona/store/test_store.py) | The persona id `index` is a valid slug, but `index.yaml` then overwrites its record, and `records()` skips it next run. Reserve the id with a named refusal and test it. |
| [`bundle.py`](../../../src/hscaffold/module/qa/persona/bundle/bundle.py), [`test_bundle.py`](../../../tests/module/qa/persona/bundle/test_bundle.py) | `files()` keeps symlinked files, so a link in the specifications to code or secrets is copied into the agent's folder. Skip or refuse links that leave the folder (resolve, then `is_relative_to`) and test it. |
| [`module/qa/README.md`](../../../src/hscaffold/module/qa/README.md), [`command/README.md`](../../../src/hscaffold/command/README.md), [`personas.py`](../../../src/hscaffold/command/qa/personas.py) | The exit-code tables and Notes list exit 1 only for a module off or a refused record. `agent-output-invalid`, missing specifications, no AI tool and an unreadable or unwritable store also exit 1. List them. |
| [`command/README.md`](../../../src/hscaffold/command/README.md) | K20 kept develop's wording and node counts for the Code graph paragraph while [the graph](../../../src/hscaffold/command/.graphify/graph.svg) was redrawn with the qa group. Recount the most connected nodes and update the paragraph. |
