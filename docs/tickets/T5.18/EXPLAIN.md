# 🎫 T5.18: The `quick` and `thorough` packs, chosen per ticket

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Two workflow packs ship beside `default`: `quick` for a small ticket and `thorough` for a risky one.
- `hscaffold ticket plan` accepts `--workflow <pack>`. Without it, a pack is proposed from the size of the ticket and the person is asked in a terminal. Without a terminal, the ticket keeps its current pack and a warning shows the proposal.
- A plan made with a pack other than `default` records the pack's name and version, and the plan view names it. A `default` plan is written as before.
- **Limit:** `hscaffold ticket run` does not yet follow the recorded pack. The pack can be read back from the plan, and the tests run each pack's steps with a stand-in performer (see Follow-ups).

## 🏗️ How it works

1. **The option:** `ticket plan` takes `--workflow` and only passes it on, in [`src/hscaffold/command/ticket/ticket.py:101`](../../../src/hscaffold/command/ticket/ticket.py#L101) and [`src/hscaffold/command/ticket/ticket.py:111`](../../../src/hscaffold/command/ticket/ticket.py#L111).
2. **One ticket or several:** a single ticket goes to the ticket planning with the named pack and may be asked about a proposal, in [`src/hscaffold/module/ticket/group/planning/planning.py:126-129`](../../../src/hscaffold/module/ticket/group/planning/planning.py#L126-L129). Several tickets are planned at once with `ask=False`, so none of them is asked, in [`src/hscaffold/module/ticket/group/planning/planning.py:99-100`](../../../src/hscaffold/module/ticket/group/planning/planning.py#L99-L100).
3. **A plan already there:** an approved plan is refused, and an awaiting one is shown unchanged, in [`src/hscaffold/module/ticket/plan/planning.py:294-304`](../../../src/hscaffold/module/ticket/plan/planning.py#L294-L304). If another pack was named, a warning says the plan keeps its own, in [`src/hscaffold/module/ticket/plan/planning.py:189-209`](../../../src/hscaffold/module/ticket/plan/planning.py#L189-L209).
4. **The selection:** otherwise the pack is selected before any planner call, so a refused pack writes nothing, in [`src/hscaffold/module/ticket/plan/planning.py:305`](../../../src/hscaffold/module/ticket/plan/planning.py#L305).
5. **A named pack** is read and checked, in [`src/hscaffold/module/ticket/pack/selection/selection.py:140-142`](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L140-L142). Any pack error becomes `SETicketPackRefused`, naming the pack and the problem, in [`src/hscaffold/module/ticket/pack/selection/selection.py:84-92`](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L84-L92).
6. **The current pack** is the one the project pins with `orchestrator.workflow`, else `default`, in [`src/hscaffold/module/ticket/pack/selection/selection.py:143`](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L143).
7. **The proposal:** the size of the ticket is read from the ticket graph, in [`src/hscaffold/module/ticket/opening/roadmap/roadmap.py:345-364`](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L345-L364), and mapped to a pack by the `workflow-proposal` section ([`src/hscaffold/conf/app.yaml:8054-8056`](../../../src/hscaffold/conf/app.yaml#L8054-L8056)), in [`src/hscaffold/module/ticket/pack/proposal/proposal.py:66-82`](../../../src/hscaffold/module/ticket/pack/proposal/proposal.py#L66-L82). No size, or a size with no entry, proposes nothing and the current pack is used, in [`src/hscaffold/module/ticket/pack/selection/selection.py:144-147`](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L144-L147).
8. **The question:** an unusable proposed pack is left aside with a warning, in [`src/hscaffold/module/ticket/pack/selection/selection.py:148-155`](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L148-L155). Otherwise the person chooses between the proposed pack (the default answer) and the current one, in [`src/hscaffold/module/ticket/pack/selection/selection.py:156-170`](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L156-L170). With `ask=False` or no terminal, the current pack is kept with a warning.
9. **The record:** the plan is written with the pack only when it is not `default`, in [`src/hscaffold/module/ticket/plan/planning.py:308`](../../../src/hscaffold/module/ticket/plan/planning.py#L308). The `**Workflow:**` line sits outside the view, in [`src/hscaffold/module/ticket/plan/document/document.py:416`](../../../src/hscaffold/module/ticket/plan/document/document.py#L416). It is read back in [`src/hscaffold/module/ticket/plan/document/document.py:524-545`](../../../src/hscaffold/module/ticket/plan/document/document.py#L524-L545) and printed by the plan view in [`src/hscaffold/module/ticket/plan/document/document.py:672-674`](../../../src/hscaffold/module/ticket/plan/document/document.py#L672-L674).
10. **An answer that rewrites the plan** (the plan questions) keeps the recorded pack. If that pack can no longer be used, nothing is written, in [`src/hscaffold/module/ticket/plan/question/review/review.py:250-256`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L250-L256).
11. **The packs themselves** are data: `quick` in [`src/hscaffold/conf/app.yaml:8019-8031`](../../../src/hscaffold/conf/app.yaml#L8019-L8031) and `thorough` from [`src/hscaffold/conf/app.yaml:8032`](../../../src/hscaffold/conf/app.yaml#L8032).

```mermaid
flowchart TD
    A["ticket plan, --workflow or not"] --> B{"Plan already there?"}
    B -->|"yes"| C["Show or refuse, the pack is kept"]
    B -->|"no"| D{"Pack named?"}
    D -->|"yes"| E["Read and check it"]
    D -->|"no"| F["Size from the ticket graph, proposed pack"]
    F --> G["Ask in a terminal, else keep the current pack"]
    E --> H["Planner, then PLAN.md"]
    G --> H
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [156-163](../../../src/hscaffold/command/README.md#L156), [692-694](../../../src/hscaffold/command/README.md#L692), [994](../../../src/hscaffold/command/README.md#L994) | +12 | −1 |
| [`src/hscaffold/command/ticket/ticket.py`](../../../src/hscaffold/command/ticket/ticket.py) | Modified | [31](../../../src/hscaffold/command/ticket/ticket.py#L31), [43-45](../../../src/hscaffold/command/ticket/ticket.py#L43), [101](../../../src/hscaffold/command/ticket/ticket.py#L101), [108](../../../src/hscaffold/command/ticket/ticket.py#L108), [111](../../../src/hscaffold/command/ticket/ticket.py#L111) | +7 | −1 |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [164-193](../../../src/hscaffold/conf/README.md#L164) | +30 | −0 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [8019-8056](../../../src/hscaffold/conf/app.yaml#L8019) | +38 | −0 |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | Modified | [31-33](../../../src/hscaffold/module/ticket/README.md#L31), [74](../../../src/hscaffold/module/ticket/README.md#L74), [78](../../../src/hscaffold/module/ticket/README.md#L78), [417-465](../../../src/hscaffold/module/ticket/README.md#L417), [1111-1114](../../../src/hscaffold/module/ticket/README.md#L1111), [1268-1270](../../../src/hscaffold/module/ticket/README.md#L1268) | +61 | −1 |
| [`src/hscaffold/module/ticket/group/planning/planning.py`](../../../src/hscaffold/module/ticket/group/planning/planning.py) | Modified | [44-45](../../../src/hscaffold/module/ticket/group/planning/planning.py#L44), [89](../../../src/hscaffold/module/ticket/group/planning/planning.py#L89), [94](../../../src/hscaffold/module/ticket/group/planning/planning.py#L94), [98-99](../../../src/hscaffold/module/ticket/group/planning/planning.py#L98), [112](../../../src/hscaffold/module/ticket/group/planning/planning.py#L112), [117](../../../src/hscaffold/module/ticket/group/planning/planning.py#L117), [129](../../../src/hscaffold/module/ticket/group/planning/planning.py#L129), [152](../../../src/hscaffold/module/ticket/group/planning/planning.py#L152) | +10 | −6 |
| [`src/hscaffold/module/ticket/opening/roadmap/roadmap.py`](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py) | Modified | [13-15](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L13), [247-248](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L247), [251](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L251), [254](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L254), [266-278](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L266), [280](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L280), [345-365](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L345) | +42 | −5 |
| [`src/hscaffold/module/ticket/pack/__init__.py`](../../../src/hscaffold/module/ticket/pack/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/pack/exception/__init__.py`](../../../src/hscaffold/module/ticket/pack/exception/__init__.py) | Added | [1-8](../../../src/hscaffold/module/ticket/pack/exception/__init__.py#L1) | +8 | −0 |
| [`src/hscaffold/module/ticket/pack/exception/ticket_pack_errors.py`](../../../src/hscaffold/module/ticket/pack/exception/ticket_pack_errors.py) | Added | [1-31](../../../src/hscaffold/module/ticket/pack/exception/ticket_pack_errors.py#L1) | +31 | −0 |
| [`src/hscaffold/module/ticket/pack/proposal/__init__.py`](../../../src/hscaffold/module/ticket/pack/proposal/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/pack/proposal/proposal.py`](../../../src/hscaffold/module/ticket/pack/proposal/proposal.py) | Added | [1-82](../../../src/hscaffold/module/ticket/pack/proposal/proposal.py#L1) | +82 | −0 |
| [`src/hscaffold/module/ticket/pack/selection/__init__.py`](../../../src/hscaffold/module/ticket/pack/selection/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/pack/selection/selection.py`](../../../src/hscaffold/module/ticket/pack/selection/selection.py) | Added | [1-187](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L1) | +187 | −0 |
| [`src/hscaffold/module/ticket/plan/document/document.py`](../../../src/hscaffold/module/ticket/plan/document/document.py) | Modified | [9](../../../src/hscaffold/module/ticket/plan/document/document.py#L9), [20](../../../src/hscaffold/module/ticket/plan/document/document.py#L20), [44-45](../../../src/hscaffold/module/ticket/plan/document/document.py#L44), [74](../../../src/hscaffold/module/ticket/plan/document/document.py#L74), [89-90](../../../src/hscaffold/module/ticket/plan/document/document.py#L89), [401](../../../src/hscaffold/module/ticket/plan/document/document.py#L401), [407](../../../src/hscaffold/module/ticket/plan/document/document.py#L407), [416](../../../src/hscaffold/module/ticket/plan/document/document.py#L416), [423](../../../src/hscaffold/module/ticket/plan/document/document.py#L423), [524-545](../../../src/hscaffold/module/ticket/plan/document/document.py#L524), [672-674](../../../src/hscaffold/module/ticket/plan/document/document.py#L672) | +36 | −2 |
| [`src/hscaffold/module/ticket/plan/planning.py`](../../../src/hscaffold/module/ticket/plan/planning.py) | Modified | [15-16](../../../src/hscaffold/module/ticket/plan/planning.py#L15), [37](../../../src/hscaffold/module/ticket/plan/planning.py#L37), [55](../../../src/hscaffold/module/ticket/plan/planning.py#L55), [62-65](../../../src/hscaffold/module/ticket/plan/planning.py#L62), [77](../../../src/hscaffold/module/ticket/plan/planning.py#L77), [189-211](../../../src/hscaffold/module/ticket/plan/planning.py#L189), [258](../../../src/hscaffold/module/ticket/plan/planning.py#L258), [263-264](../../../src/hscaffold/module/ticket/plan/planning.py#L263), [281](../../../src/hscaffold/module/ticket/plan/planning.py#L281), [303](../../../src/hscaffold/module/ticket/plan/planning.py#L303), [305](../../../src/hscaffold/module/ticket/plan/planning.py#L305), [308](../../../src/hscaffold/module/ticket/plan/planning.py#L308) | +39 | −4 |
| [`src/hscaffold/module/ticket/plan/question/review/review.py`](../../../src/hscaffold/module/ticket/plan/question/review/review.py) | Modified | [16](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L16), [22-23](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L22), [55-56](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L55), [250-256](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L250) | +12 | −1 |
| [`tests/command/ticket/test_workflow.py`](../../../tests/command/ticket/test_workflow.py) | Added | [1-57](../../../tests/command/ticket/test_workflow.py#L1) | +57 | −0 |
| [`tests/engine/orchestrator/pack/shipped/test_neutral.py`](../../../tests/engine/orchestrator/pack/shipped/test_neutral.py) | Added | [1-43](../../../tests/engine/orchestrator/pack/shipped/test_neutral.py#L1) | +43 | −0 |
| [`tests/engine/orchestrator/pack/shipped/test_quick.py`](../../../tests/engine/orchestrator/pack/shipped/test_quick.py) | Added | [1-81](../../../tests/engine/orchestrator/pack/shipped/test_quick.py#L1) | +81 | −0 |
| [`tests/engine/orchestrator/pack/shipped/test_sample.py`](../../../tests/engine/orchestrator/pack/shipped/test_sample.py) | Added | [1-134](../../../tests/engine/orchestrator/pack/shipped/test_sample.py#L1) | +134 | −0 |
| [`tests/engine/orchestrator/pack/shipped/test_thorough.py`](../../../tests/engine/orchestrator/pack/shipped/test_thorough.py) | Added | [1-98](../../../tests/engine/orchestrator/pack/shipped/test_thorough.py#L1) | +98 | −0 |
| [`tests/module/ticket/group/planning/test_workflow.py`](../../../tests/module/ticket/group/planning/test_workflow.py) | Added | [1-72](../../../tests/module/ticket/group/planning/test_workflow.py#L1) | +72 | −0 |
| [`tests/module/ticket/opening/roadmap/test_size.py`](../../../tests/module/ticket/opening/roadmap/test_size.py) | Added | [1-65](../../../tests/module/ticket/opening/roadmap/test_size.py#L1) | +65 | −0 |
| [`tests/module/ticket/pack/exception/test_ticket_pack_errors.py`](../../../tests/module/ticket/pack/exception/test_ticket_pack_errors.py) | Added | [1-23](../../../tests/module/ticket/pack/exception/test_ticket_pack_errors.py#L1) | +23 | −0 |
| [`tests/module/ticket/pack/proposal/test_proposal.py`](../../../tests/module/ticket/pack/proposal/test_proposal.py) | Added | [1-54](../../../tests/module/ticket/pack/proposal/test_proposal.py#L1) | +54 | −0 |
| [`tests/module/ticket/pack/selection/selection/helpers.py`](../../../tests/module/ticket/pack/selection/selection/helpers.py) | Added | [1-84](../../../tests/module/ticket/pack/selection/selection/helpers.py#L1) | +84 | −0 |
| [`tests/module/ticket/pack/selection/selection/test_named.py`](../../../tests/module/ticket/pack/selection/selection/test_named.py) | Added | [1-56](../../../tests/module/ticket/pack/selection/selection/test_named.py#L1) | +56 | −0 |
| [`tests/module/ticket/pack/selection/selection/test_proposed.py`](../../../tests/module/ticket/pack/selection/selection/test_proposed.py) | Added | [1-85](../../../tests/module/ticket/pack/selection/selection/test_proposed.py#L1) | +85 | −0 |
| [`tests/module/ticket/pack/selection/selection/test_recorded.py`](../../../tests/module/ticket/pack/selection/selection/test_recorded.py) | Added | [1-46](../../../tests/module/ticket/pack/selection/selection/test_recorded.py#L1) | +46 | −0 |
| [`tests/module/ticket/pack/selection/selection/test_unattended.py`](../../../tests/module/ticket/pack/selection/selection/test_unattended.py) | Added | [1-66](../../../tests/module/ticket/pack/selection/selection/test_unattended.py#L1) | +66 | −0 |
| [`tests/module/ticket/plan/document/workflow/test_record.py`](../../../tests/module/ticket/plan/document/workflow/test_record.py) | Added | [1-119](../../../tests/module/ticket/plan/document/workflow/test_record.py#L1) | +119 | −0 |
| [`tests/module/ticket/plan/document/workflow/test_show.py`](../../../tests/module/ticket/plan/document/workflow/test_show.py) | Added | [1-63](../../../tests/module/ticket/plan/document/workflow/test_show.py#L1) | +63 | −0 |
| [`tests/module/ticket/plan/planning/test_workflow.py`](../../../tests/module/ticket/plan/planning/test_workflow.py) | Added | [1-121](../../../tests/module/ticket/plan/planning/test_workflow.py#L1) | +121 | −0 |
| [`tests/module/ticket/plan/question/review/test_workflow.py`](../../../tests/module/ticket/plan/question/review/test_workflow.py) | Added | [1-45](../../../tests/module/ticket/plan/question/review/test_workflow.py#L1) | +45 | −0 |
| **35 files** | | | **+1907** | **−21** |
<!-- /changes -->

- [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md), lines [`156-163`](../../../src/hscaffold/command/README.md#L156-L163): describes the option and what the person is asked.
- [`src/hscaffold/command/ticket/ticket.py`](../../../src/hscaffold/command/ticket/ticket.py), lines [`101`](../../../src/hscaffold/command/ticket/ticket.py#L101) and [`111`](../../../src/hscaffold/command/ticket/ticket.py#L111): the `--workflow` option, its help text, and passing it on.
- [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md): describes the two packs and the size proposal.
- [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml), lines [`8019-8056`](../../../src/hscaffold/conf/app.yaml#L8019-L8056): the `quick` and `thorough` packs and the `workflow-proposal` section. `default` is unchanged.
- [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md): the business logic of choosing a pack, the new files and classes.
- [`src/hscaffold/module/ticket/group/planning/planning.py`](../../../src/hscaffold/module/ticket/group/planning/planning.py), lines [`89-100`](../../../src/hscaffold/module/ticket/group/planning/planning.py#L89-L100) and [`112-129`](../../../src/hscaffold/module/ticket/group/planning/planning.py#L112-L129): carries the named pack, and never asks when several tickets are planned.
- [`src/hscaffold/module/ticket/opening/roadmap/roadmap.py`](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py), lines [`247-268`](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L247-L268) and [`345-364`](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L345-L364): the loading of the graph is shared between the prerequisites and the new `size`.
- [`src/hscaffold/module/ticket/pack/exception/ticket_pack_errors.py`](../../../src/hscaffold/module/ticket/pack/exception/ticket_pack_errors.py), lines [`11-31`](../../../src/hscaffold/module/ticket/pack/exception/ticket_pack_errors.py#L11-L31): the `SETicketPackError` family, exit code `FAILURE`. The `__init__.py` files of the new [`pack/exception/__init__.py`](../../../src/hscaffold/module/ticket/pack/exception/__init__.py) re-export it.
- [`src/hscaffold/module/ticket/pack/proposal/proposal.py`](../../../src/hscaffold/module/ticket/pack/proposal/proposal.py): `WorkflowPackProposal`, from a size to a pack name. A malformed section logs a warning and proposes nothing ([`lines 51-60`](../../../src/hscaffold/module/ticket/pack/proposal/proposal.py#L51-L60)).
- [`src/hscaffold/module/ticket/pack/selection/selection.py`](../../../src/hscaffold/module/ticket/pack/selection/selection.py): `TicketPackSelection`, with `select` ([`lines 117-170`](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L117-L170)) and `recorded` ([`lines 172-187`](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L172-L187)).
- [`src/hscaffold/module/ticket/plan/document/document.py`](../../../src/hscaffold/module/ticket/plan/document/document.py): `write` takes an optional pack, `workflow()` reads the line back, and the view prints it.
- [`src/hscaffold/module/ticket/plan/planning.py`](../../../src/hscaffold/module/ticket/plan/planning.py): selects the pack, records it, and warns when an existing plan keeps another one.
- [`src/hscaffold/module/ticket/plan/question/review/review.py`](../../../src/hscaffold/module/ticket/plan/question/review/review.py): keeps the recorded pack when an answer rewrites the plan.
- The test files: the shipped packs ([`tests/engine/orchestrator/pack/shipped/test_quick.py`](../../../tests/engine/orchestrator/pack/shipped/test_quick.py), [`tests/engine/orchestrator/pack/shipped/test_thorough.py`](../../../tests/engine/orchestrator/pack/shipped/test_thorough.py), [`tests/engine/orchestrator/pack/shipped/test_neutral.py`](../../../tests/engine/orchestrator/pack/shipped/test_neutral.py)), the two sample tickets run with a stand-in performer ([`tests/engine/orchestrator/pack/shipped/test_sample.py`](../../../tests/engine/orchestrator/pack/shipped/test_sample.py)), and the tests of the size, the proposal, the selection, the errors, the plan file, the planning flows, the answers and the command.

## 🧪 How to test it

```bash
uv run pytest tests/engine/orchestrator/pack/shipped -n 2   # the two packs, neutrality, the sample tickets
uv run pytest tests/module/ticket/pack -n 2                 # the proposal, the selection and the errors
uv run pytest tests/module/ticket/plan -n 2                 # the recorded pack, the planning and the answers
uv run pytest tests/module/ticket/group -n 2                # several tickets, no question
uv run pytest tests/module/ticket/opening -n 2              # the size read from the ticket graph
uv run pytest tests/command/ticket -n 2                     # the --workflow option
uv run pytest tests/convention -n 2                         # the code rules
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 36147 passed, 58 skipped.
- [mypy](tests-evidences/mypy.txt): no issues in 5576 source files.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): 31 files already formatted.
- [Merge onto develop](tests-evidences/onto-develop.txt): the code checks ran on a commit that holds `origin/develop`.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.
- [Plan check](tests-evidences/plan-view.txt) and [ticket references](tests-evidences/ticket-refs.txt): nothing to report.
- [Verdict](tests-evidences/verdict.json): passed.
- [Planner facts](tests-evidences/planner-facts.md): what the planner was given.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/ticket/run/`](../../../src/hscaffold/module/ticket/run) | `hscaffold ticket run` still does not read the pack the plan records: `TicketPackSelection.recorded` is used only by the plan-question review, and the shipped packs' steps are run only through `WorkflowPackRun` with a stand-in performer in the tests. The approved plan states and accepts this ("left to a later ticket, the owner is to confirm"). Record it so that the ticket that wires step performers into `TicketRun` also makes the run follow the recorded pack. |
| [`src/hscaffold/module/ticket/pack/selection/selection.py`](../../../src/hscaffold/module/ticket/pack/selection/selection.py) | `recorded()` reads the pack by name only and drops the recorded version. Once packs are versioned apart from the engine (T5.19, UC-F3-08), a plan written with `quick` v1 would silently run a later version. Compare the recorded version with the installed one and warn or refuse when they differ. |
| [`src/hscaffold/module/ticket/pack/proposal/proposal.py`](../../../src/hscaffold/module/ticket/pack/proposal/proposal.py) | The `workflow-proposal` section is checked inline as a raw dict, and only logs a warning when it is malformed. Load it through a small model of `model/` (D56 catalogue section), so that a bad entry is refused with its own SE exception rather than silently proposing nothing. |
| [`src/hscaffold/module/ticket/pack/selection/selection.py`](../../../src/hscaffold/module/ticket/pack/selection/selection.py) | UC-F5-12 shows the question as "Plan it with quick? (recommended) / default". `ChoicePrompt` marks the proposed pack as the bracketed default (`[quick]`) and the word "recommended" never appears. Add it to `QUESTION`, or label the default as recommended. |
| [PLAN.md](PLAN.md) | The first nine assumptions are listed twice under "Assumptions". Remove the duplicates. |
| [tests-evidences/](tests-evidences) | The evidence holds no [`.claude/scripts/docs/readmes.py`](../../../.claude/scripts/docs/readmes.py) `check` output for the three README files changed. Add it with the README fixes. |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) and [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | The conf README says, correctly, that `quick` drops `default`'s reviewer agent step. The ticket module README says that "a pack never removes an approval, a check or a review" (BR-F5-12). The person's code review stays in `quick`, so a reader can square the two, but neither README says so. Add one clause saying that BR-F5-12's "review" is the person's code review (stop-for-person), which every pack keeps, and not the reviewer agent step. This only clarifies the docs and does not hold the merge. |
| [onto-develop.txt](tests-evidences/onto-develop.txt) | The regenerated evidence says the checks ran "on the main checkout", on the shared branch's commit `ddbf314aeee4`, which holds `origin/develop`. They actually ran in the ticket's worktree on `feature/T5.18`. Have [`.claude/scripts/tickets/checks.py`](../../../.claude/scripts/tickets/checks.py) name the worktree when it runs in one, so that a reader can tell where the evidence comes from. This is wording in a harness label. The checks pass (36147 passed, 58 skipped). |
