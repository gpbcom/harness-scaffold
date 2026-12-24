# 🎫 T5.19: Workflow commands: update, new, check and explain

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold workflow update [--dry-run] [--yes]` previews the newer versions of the pinned workflow packs and model catalogues, and writes them only once the person approves. A refused version is named with its reason.
- `hscaffold workflow update --rollback <pack>` offers the previous version of one pinned pack.
- `hscaffold workflow new --from default [--name]` copies a shipped pack into the project's `.hscaffold/workflows/`, so that a team can make its own.
- `hscaffold workflow check [NAME]` validates a pack, and `hscaffold workflow explain [NAME]` prints its steps as a Mermaid flowchart.
- Nothing is written without the person's approval, and an update of several packs is written whole or not at all.

## 🏗️ How it works

### Update and rollback

1. **Command:** the application registers the group, in [`src/hscaffold/command/hscaffold.py:137`](../../../src/hscaffold/command/hscaffold.py#L137). `update` builds the flow with the project root and runs it with `asyncio.run`, in [`src/hscaffold/command/workflow.py:105-107`](../../../src/hscaffold/command/workflow.py#L105-L107).
2. **Plan or rollback:** `update` calls `plan()`, or `plan_rollback(name)` when a pack is named, in [`src/hscaffold/module/lifecycle/workflow/update/update.py:297`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L297).
3. **Which versions:** `plan()` keeps the workflow and catalogue pins of the lock and wants the first version the source lists when it differs from the pin, in [`src/hscaffold/module/lifecycle/workflow/update/update.py:251-268`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L251-L268). A rollback wants the pin's `previous` version, and refuses a name that is not pinned, is pinned as two kinds, or has no previous version, in [`src/hscaffold/module/lifecycle/workflow/update/update.py:116-151`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L116-L151).
4. **Offer or refuse:** each wanted version is fetched as a checkout. A signature, engine range or neutrality error becomes a refusal, and so does an unsigned version over a signed pin, in [`src/hscaffold/module/lifecycle/workflow/update/update.py:153-180`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L153-L180). Any other failure discards the checkouts already taken, in [`src/hscaffold/module/lifecycle/workflow/update/update.py:182-206`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L182-L206).
5. **Differences:** the stored folder of the pack is compared with the checkout, in [`src/hscaffold/module/lifecycle/workflow/difference/difference.py:211-243`](../../../src/hscaffold/module/lifecycle/workflow/difference/difference.py#L211-L243): steps and their turn limit, tier and reasoning for a workflow pack, and models, reasoning settings, entries, turn limits and prices for a catalogue.
6. **Models:** the offers and refusals are held by `WorkflowUpdatePlan`, which refuses two changes of one pack, in [`src/hscaffold/model/module/lifecycle/workflow/plan/plan.py:45-69`](../../../src/hscaffold/model/module/lifecycle/workflow/plan/plan.py#L45-L69).
7. **Preview:** the "Packs and catalogues" block prints the changes, then the refusals, then "Already up to date." when there is no change, in [`src/hscaffold/module/lifecycle/workflow/preview/preview.py:93-105`](../../../src/hscaffold/module/lifecycle/workflow/preview/preview.py#L93-L105).
8. **Approval:** an idle plan or a dry run stops with exit code 0. Otherwise one question is asked: no terminal gives exit code 1, and a declined answer gives 0, in [`src/hscaffold/module/lifecycle/workflow/update/update.py:300-305`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L300-L305).
9. **One write:** `apply` takes a snapshot of the lock and of each affected pack folder, installs every change, restores the snapshot when an install fails, and always discards it, in [`src/hscaffold/module/lifecycle/workflow/update/update.py:212-238`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L212-L238).
10. **Snapshot:** the copy is taken in `.hscaffold/snapshot-*`, in [`src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py:124-161`](../../../src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py#L124-L161). The restore tries every item and then names those it could not put back, in [`src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py:163-194`](../../../src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py#L163-L194).
11. **Clean up:** the checkouts of the plan are removed whatever happened, in [`src/hscaffold/module/lifecycle/workflow/update/update.py:310-311`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L310-L311).

```mermaid
sequenceDiagram
    participant C as WorkflowCommand
    participant U as WorkflowUpdate
    participant S as PackSource
    participant V as Preview and approval
    participant N as PackSnapshot
    C->>U: update(rollback)
    U->>S: pinned, versions, preview
    S-->>U: checkout or a refusal
    U->>V: display the plan, ask once
    U->>N: take
    U->>S: install each change
    alt an install fails
        U->>N: restore
    end
    U->>N: discard
    U->>S: discard the checkouts
```

### New, check and explain

1. **New:** the shipped pack is read, renamed and validated again, in [`src/hscaffold/module/lifecycle/workflow/custom/custom.py:77-97`](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py#L77-L97). An identical file already there is "Already up to date.", a different one is refused, and otherwise the person approves before the file is written through a temporary file, in [`src/hscaffold/module/lifecycle/workflow/custom/custom.py:159-198`](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py#L159-L198).
2. **Which file:** `check` and `explain` read the project's file first and the shipped pack otherwise, in [`src/hscaffold/module/lifecycle/workflow/custom/custom.py:143-157`](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py#L143-L157).
3. **Check:** it calls the `WorkflowPackCheck` of T5.17, in [`src/hscaffold/module/lifecycle/workflow/custom/custom.py:217`](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py#L217).
4. **Explain:** one node per step, each linked to the next, in [`src/hscaffold/module/lifecycle/workflow/diagram/diagram.py:55-68`](../../../src/hscaffold/module/lifecycle/workflow/diagram/diagram.py#L55-L68), written line by line without wrapping, in [`src/hscaffold/module/lifecycle/workflow/custom/custom.py:242-243`](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py#L242-L243).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [805-831](../../../src/hscaffold/command/README.md#L805), [867](../../../src/hscaffold/command/README.md#L867), [898](../../../src/hscaffold/command/README.md#L898), [979-984](../../../src/hscaffold/command/README.md#L979) | +35 | −0 |
| [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py) | Modified | [29](../../../src/hscaffold/command/hscaffold.py#L29), [105-106](../../../src/hscaffold/command/hscaffold.py#L105), [137](../../../src/hscaffold/command/hscaffold.py#L137) | +4 | −1 |
| [`src/hscaffold/command/workflow.py`](../../../src/hscaffold/command/workflow.py) | Added | [1-156](../../../src/hscaffold/command/workflow.py#L1) | +156 | −0 |
| [`src/hscaffold/model/module/lifecycle/README.md`](../../../src/hscaffold/model/module/lifecycle/README.md) | Modified | [22-24](../../../src/hscaffold/model/module/lifecycle/README.md#L22), [39](../../../src/hscaffold/model/module/lifecycle/README.md#L39), [49](../../../src/hscaffold/model/module/lifecycle/README.md#L49), [51-54](../../../src/hscaffold/model/module/lifecycle/README.md#L51), [65](../../../src/hscaffold/model/module/lifecycle/README.md#L65), [90-92](../../../src/hscaffold/model/module/lifecycle/README.md#L90), [327-397](../../../src/hscaffold/model/module/lifecycle/README.md#L327), [439-449](../../../src/hscaffold/model/module/lifecycle/README.md#L439), [removed after 63](../../../src/hscaffold/model/module/lifecycle/README.md#L63) | +95 | −5 |
| [`src/hscaffold/model/module/lifecycle/workflow/__init__.py`](../../../src/hscaffold/model/module/lifecycle/workflow/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/lifecycle/workflow/change/__init__.py`](../../../src/hscaffold/model/module/lifecycle/workflow/change/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/lifecycle/workflow/change/change.py`](../../../src/hscaffold/model/module/lifecycle/workflow/change/change.py) | Added | [1-114](../../../src/hscaffold/model/module/lifecycle/workflow/change/change.py#L1) | +114 | −0 |
| [`src/hscaffold/model/module/lifecycle/workflow/change/exception/__init__.py`](../../../src/hscaffold/model/module/lifecycle/workflow/change/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/lifecycle/workflow/change/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/lifecycle/workflow/change/exception/pack_change_exceptions.py`](../../../src/hscaffold/model/module/lifecycle/workflow/change/exception/pack_change_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/lifecycle/workflow/change/exception/pack_change_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/lifecycle/workflow/plan/__init__.py`](../../../src/hscaffold/model/module/lifecycle/workflow/plan/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/lifecycle/workflow/plan/exception/__init__.py`](../../../src/hscaffold/model/module/lifecycle/workflow/plan/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/lifecycle/workflow/plan/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/lifecycle/workflow/plan/exception/workflow_update_plan_exceptions.py`](../../../src/hscaffold/model/module/lifecycle/workflow/plan/exception/workflow_update_plan_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/lifecycle/workflow/plan/exception/workflow_update_plan_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/lifecycle/workflow/plan/plan.py`](../../../src/hscaffold/model/module/lifecycle/workflow/plan/plan.py) | Added | [1-90](../../../src/hscaffold/model/module/lifecycle/workflow/plan/plan.py#L1) | +90 | −0 |
| [`src/hscaffold/model/module/lifecycle/workflow/refusal/__init__.py`](../../../src/hscaffold/model/module/lifecycle/workflow/refusal/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/lifecycle/workflow/refusal/enums.py`](../../../src/hscaffold/model/module/lifecycle/workflow/refusal/enums.py) | Added | [1-21](../../../src/hscaffold/model/module/lifecycle/workflow/refusal/enums.py#L1) | +21 | −0 |
| [`src/hscaffold/model/module/lifecycle/workflow/refusal/exception/__init__.py`](../../../src/hscaffold/model/module/lifecycle/workflow/refusal/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/lifecycle/workflow/refusal/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/lifecycle/workflow/refusal/exception/pack_refusal_exceptions.py`](../../../src/hscaffold/model/module/lifecycle/workflow/refusal/exception/pack_refusal_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/lifecycle/workflow/refusal/exception/pack_refusal_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/lifecycle/workflow/refusal/refusal.py`](../../../src/hscaffold/model/module/lifecycle/workflow/refusal/refusal.py) | Added | [1-121](../../../src/hscaffold/model/module/lifecycle/workflow/refusal/refusal.py#L1) | +121 | −0 |
| [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) | Modified | [21](../../../src/hscaffold/module/lifecycle/README.md#L21), [47-48](../../../src/hscaffold/module/lifecycle/README.md#L47), [54](../../../src/hscaffold/module/lifecycle/README.md#L54), [78-82](../../../src/hscaffold/module/lifecycle/README.md#L78), [115-118](../../../src/hscaffold/module/lifecycle/README.md#L115), [364-412](../../../src/hscaffold/module/lifecycle/README.md#L364), [428-433](../../../src/hscaffold/module/lifecycle/README.md#L428), [454-459](../../../src/hscaffold/module/lifecycle/README.md#L454), [461-462](../../../src/hscaffold/module/lifecycle/README.md#L461), [507-521](../../../src/hscaffold/module/lifecycle/README.md#L507), [542-552](../../../src/hscaffold/module/lifecycle/README.md#L542), [559-561](../../../src/hscaffold/module/lifecycle/README.md#L559), [570](../../../src/hscaffold/module/lifecycle/README.md#L570) | +106 | −3 |
| [`src/hscaffold/module/lifecycle/workflow/__init__.py`](../../../src/hscaffold/module/lifecycle/workflow/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/custom/__init__.py`](../../../src/hscaffold/module/lifecycle/workflow/custom/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/custom/custom.py`](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py) | Added | [1-245](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py#L1) | +245 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/diagram/__init__.py`](../../../src/hscaffold/module/lifecycle/workflow/diagram/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/diagram/diagram.py`](../../../src/hscaffold/module/lifecycle/workflow/diagram/diagram.py) | Added | [1-68](../../../src/hscaffold/module/lifecycle/workflow/diagram/diagram.py#L1) | +68 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/difference/__init__.py`](../../../src/hscaffold/module/lifecycle/workflow/difference/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/difference/difference.py`](../../../src/hscaffold/module/lifecycle/workflow/difference/difference.py) | Added | [1-243](../../../src/hscaffold/module/lifecycle/workflow/difference/difference.py#L1) | +243 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/exception/__init__.py`](../../../src/hscaffold/module/lifecycle/workflow/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/module/lifecycle/workflow/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/exception/workflow_errors.py`](../../../src/hscaffold/module/lifecycle/workflow/exception/workflow_errors.py) | Added | [1-68](../../../src/hscaffold/module/lifecycle/workflow/exception/workflow_errors.py#L1) | +68 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/preview/__init__.py`](../../../src/hscaffold/module/lifecycle/workflow/preview/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/preview/preview.py`](../../../src/hscaffold/module/lifecycle/workflow/preview/preview.py) | Added | [1-105](../../../src/hscaffold/module/lifecycle/workflow/preview/preview.py#L1) | +105 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/snapshot/__init__.py`](../../../src/hscaffold/module/lifecycle/workflow/snapshot/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py`](../../../src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py) | Added | [1-204](../../../src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py#L1) | +204 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/update/__init__.py`](../../../src/hscaffold/module/lifecycle/workflow/update/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/lifecycle/workflow/update/update.py`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py) | Added | [1-311](../../../src/hscaffold/module/lifecycle/workflow/update/update.py#L1) | +311 | −0 |
| [`tests/command/workflow/test_workflow.py`](../../../tests/command/workflow/test_workflow.py) | Added | [1-88](../../../tests/command/workflow/test_workflow.py#L1) | +88 | −0 |
| [`tests/model/module/lifecycle/workflow/change/test_change.py`](../../../tests/model/module/lifecycle/workflow/change/test_change.py) | Added | [1-143](../../../tests/model/module/lifecycle/workflow/change/test_change.py#L1) | +143 | −0 |
| [`tests/model/module/lifecycle/workflow/plan/test_plan.py`](../../../tests/model/module/lifecycle/workflow/plan/test_plan.py) | Added | [1-144](../../../tests/model/module/lifecycle/workflow/plan/test_plan.py#L1) | +144 | −0 |
| [`tests/model/module/lifecycle/workflow/refusal/test_enums.py`](../../../tests/model/module/lifecycle/workflow/refusal/test_enums.py) | Added | [1-32](../../../tests/model/module/lifecycle/workflow/refusal/test_enums.py#L1) | +32 | −0 |
| [`tests/model/module/lifecycle/workflow/refusal/test_refusal.py`](../../../tests/model/module/lifecycle/workflow/refusal/test_refusal.py) | Added | [1-140](../../../tests/model/module/lifecycle/workflow/refusal/test_refusal.py#L1) | +140 | −0 |
| [`tests/module/lifecycle/workflow/custom/custom/test_check.py`](../../../tests/module/lifecycle/workflow/custom/custom/test_check.py) | Added | [1-80](../../../tests/module/lifecycle/workflow/custom/custom/test_check.py#L1) | +80 | −0 |
| [`tests/module/lifecycle/workflow/custom/custom/test_explain.py`](../../../tests/module/lifecycle/workflow/custom/custom/test_explain.py) | Added | [1-53](../../../tests/module/lifecycle/workflow/custom/custom/test_explain.py#L1) | +53 | −0 |
| [`tests/module/lifecycle/workflow/custom/custom/test_new.py`](../../../tests/module/lifecycle/workflow/custom/custom/test_new.py) | Added | [1-95](../../../tests/module/lifecycle/workflow/custom/custom/test_new.py#L1) | +95 | −0 |
| [`tests/module/lifecycle/workflow/diagram/test_diagram.py`](../../../tests/module/lifecycle/workflow/diagram/test_diagram.py) | Added | [1-68](../../../tests/module/lifecycle/workflow/diagram/test_diagram.py#L1) | +68 | −0 |
| [`tests/module/lifecycle/workflow/difference/test_difference.py`](../../../tests/module/lifecycle/workflow/difference/test_difference.py) | Added | [1-318](../../../tests/module/lifecycle/workflow/difference/test_difference.py#L1) | +318 | −0 |
| [`tests/module/lifecycle/workflow/exception/test_workflow_errors.py`](../../../tests/module/lifecycle/workflow/exception/test_workflow_errors.py) | Added | [1-66](../../../tests/module/lifecycle/workflow/exception/test_workflow_errors.py#L1) | +66 | −0 |
| [`tests/module/lifecycle/workflow/preview/test_preview.py`](../../../tests/module/lifecycle/workflow/preview/test_preview.py) | Added | [1-130](../../../tests/module/lifecycle/workflow/preview/test_preview.py#L1) | +130 | −0 |
| [`tests/module/lifecycle/workflow/snapshot/test_snapshot.py`](../../../tests/module/lifecycle/workflow/snapshot/test_snapshot.py) | Added | [1-229](../../../tests/module/lifecycle/workflow/snapshot/test_snapshot.py#L1) | +229 | −0 |
| [`tests/module/lifecycle/workflow/update/update/conftest.py`](../../../tests/module/lifecycle/workflow/update/update/conftest.py) | Added | [1-49](../../../tests/module/lifecycle/workflow/update/update/conftest.py#L1) | +49 | −0 |
| [`tests/module/lifecycle/workflow/update/update/helpers.py`](../../../tests/module/lifecycle/workflow/update/update/helpers.py) | Added | [1-212](../../../tests/module/lifecycle/workflow/update/update/helpers.py#L1) | +212 | −0 |
| [`tests/module/lifecycle/workflow/update/update/test_dry_run.py`](../../../tests/module/lifecycle/workflow/update/update/test_dry_run.py) | Added | [1-111](../../../tests/module/lifecycle/workflow/update/update/test_dry_run.py#L1) | +111 | −0 |
| [`tests/module/lifecycle/workflow/update/update/test_refusal.py`](../../../tests/module/lifecycle/workflow/update/update/test_refusal.py) | Added | [1-115](../../../tests/module/lifecycle/workflow/update/update/test_refusal.py#L1) | +115 | −0 |
| [`tests/module/lifecycle/workflow/update/update/test_rollback.py`](../../../tests/module/lifecycle/workflow/update/update/test_rollback.py) | Added | [1-85](../../../tests/module/lifecycle/workflow/update/update/test_rollback.py#L1) | +85 | −0 |
| [`tests/module/lifecycle/workflow/update/update/test_write.py`](../../../tests/module/lifecycle/workflow/update/update/test_write.py) | Added | [1-140](../../../tests/module/lifecycle/workflow/update/update/test_write.py#L1) | +140 | −0 |
| **53 files** | | | **+4417** | **−9** |
<!-- /changes -->

- [`src/hscaffold/command/workflow.py`](../../../src/hscaffold/command/workflow.py): the new `WorkflowCommand`, with no logic. It registers the four commands ([`src/hscaffold/command/workflow.py:73-85`](../../../src/hscaffold/command/workflow.py#L73-L85)) and calls the two flows.
- [`src/hscaffold/command/hscaffold.py`](../../../src/hscaffold/command/hscaffold.py): registers the group ([`src/hscaffold/command/hscaffold.py:137`](../../../src/hscaffold/command/hscaffold.py#L137)).
- [`src/hscaffold/model/module/lifecycle/workflow/change/change.py`](../../../src/hscaffold/model/module/lifecycle/workflow/change/change.py), [`src/hscaffold/model/module/lifecycle/workflow/plan/plan.py`](../../../src/hscaffold/model/module/lifecycle/workflow/plan/plan.py), [`src/hscaffold/model/module/lifecycle/workflow/refusal/refusal.py`](../../../src/hscaffold/model/module/lifecycle/workflow/refusal/refusal.py) and [`src/hscaffold/model/module/lifecycle/workflow/refusal/enums.py`](../../../src/hscaffold/model/module/lifecycle/workflow/refusal/enums.py): the models `PackChange`, `WorkflowUpdatePlan`, `PackRefusal` and `PackRefusalReason`, each with its exceptions in an `exception/` package.
- [`src/hscaffold/module/lifecycle/workflow/update/update.py`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py): `WorkflowUpdate`, the update and rollback flow.
- [`src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py`](../../../src/hscaffold/module/lifecycle/workflow/snapshot/snapshot.py): `PackSnapshot`, the all-or-nothing write.
- [`src/hscaffold/module/lifecycle/workflow/difference/difference.py`](../../../src/hscaffold/module/lifecycle/workflow/difference/difference.py) and [`src/hscaffold/module/lifecycle/workflow/preview/preview.py`](../../../src/hscaffold/module/lifecycle/workflow/preview/preview.py): what an update changes, and how it is printed.
- [`src/hscaffold/module/lifecycle/workflow/custom/custom.py`](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py) and [`src/hscaffold/module/lifecycle/workflow/diagram/diagram.py`](../../../src/hscaffold/module/lifecycle/workflow/diagram/diagram.py): the team's own pack and its diagram.
- [`src/hscaffold/module/lifecycle/workflow/exception/workflow_errors.py`](../../../src/hscaffold/module/lifecycle/workflow/exception/workflow_errors.py): the `SEWorkflowError` family. An ambiguous, unpinned or never updated name exits with the usage code.
- [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md), [`src/hscaffold/model/module/lifecycle/README.md`](../../../src/hscaffold/model/module/lifecycle/README.md) and [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md): the new commands, models and flows.
- Tests of the models and the command: [`tests/model/module/lifecycle/workflow/change/test_change.py`](../../../tests/model/module/lifecycle/workflow/change/test_change.py), [`tests/model/module/lifecycle/workflow/plan/test_plan.py`](../../../tests/model/module/lifecycle/workflow/plan/test_plan.py), [`tests/model/module/lifecycle/workflow/refusal/test_refusal.py`](../../../tests/model/module/lifecycle/workflow/refusal/test_refusal.py), [`tests/model/module/lifecycle/workflow/refusal/test_enums.py`](../../../tests/model/module/lifecycle/workflow/refusal/test_enums.py) and [`tests/command/workflow/test_workflow.py`](../../../tests/command/workflow/test_workflow.py).
- Tests of the module, in `tests/module/lifecycle/workflow/`: the update flow against a stand-in Git source ([`tests/module/lifecycle/workflow/update/update/helpers.py`](../../../tests/module/lifecycle/workflow/update/update/helpers.py) and the tests beside it), the snapshot ([`tests/module/lifecycle/workflow/snapshot/test_snapshot.py`](../../../tests/module/lifecycle/workflow/snapshot/test_snapshot.py)), the differences, preview, diagram, errors and the team's own pack.

## 🧪 How to test it

```bash
uv run pytest tests/module/lifecycle/workflow -n 2
uv run pytest tests/model/module/lifecycle/workflow -n 2
uv run pytest tests/command/workflow -n 2
uv run pytest tests/convention -n 2
uv run hscaffold workflow update --dry-run
uv run hscaffold workflow explain default
```

The first four run the tests of the flows, the models, the command and the conventions. The last two show the preview of the project's pins and the diagram of the shipped pack, and write nothing.

## 🧾 Evidence

- [Merged onto `origin/develop`](tests-evidences/onto-develop.txt): the code checks ran on f6654f571d2f.
- [`ruff check`](tests-evidences/ruff-check.txt): all checks passed.
- [`ruff format --check`](tests-evidences/ruff-format.txt): 50 files already formatted.
- [`mypy`](tests-evidences/mypy.txt): no issues found in 6010 source files.
- [`pytest`](tests-evidences/pytest.txt): 38846 passed, 59 skipped, 1 warning.
- [Ticket references](tests-evidences/ticket-refs.txt): the check printed no finding.
- [Folder limits with the open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit with T5.26 and T6.13.
- [Verdict](tests-evidences/verdict.json): passed.
- [Plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- The command names, `--rollback`, the keys, the lock and store names are Proposed and taken as written (UC-F3-08, E-F3-04, S-F3-01).
- No release channel is defined, so the source of each pin is used and tests use a stand-in source.
- The signature check of T3.27 is reused and no new scheme is added.
- `workflow update` writes only `hscaffold.lock` and the pack store, never `harness.yaml`. The versions, signatures and hashes of E-F3-04 live in the lock, and a test checks that `harness.yaml` stays byte for byte the same.
- A declined confirmation exits 0, as the UC-F3-08 flowchart shows. No terminal and no `--yes` exits 1.
- The team's pack goes to `.hscaffold/workflows/<name>.yaml` and not to `.hscaffold/overrides/`, so `upgrade` and `doctor` do not report it as an orphan (D47).
- An unsigned version over a signed pin is refused as unsigned. An unsigned version over an unsigned pin is offered (see the first follow-up).
- K01, K02 and K09: the model exception and message choices (an item that is neither a model nor a mapping, differences only as a list, a nested model's own exception, the name pattern duplicated and tested equal) are conservative and tested.
- K03 and K11: a catalogue file that only the folder before holds gives no line. A step setting outside turn limit, tier and reasoning gives no line. A missing `<name>.yaml` in a given folder before raises `SEWorkflowPackMissing`.
- K04 and K12: the restore is best effort, always removes the snapshot, names every failed path and points to version control. A second take discards the first. Links are copied as links. Only the pins given are touched.
- K05, K06 and K13: the preview order is title, changes, refusals, "Already up to date.". Whitespace is collapsed in the assertions because the console wraps. Every refusal reason but the engine range reads "not offered". A run whose only newer version is refused exits with success.
- K07, K08 and K17: tests use engine 1.0.0, inside the shipped range. The project folder, not `HOME`, is what "writes nothing" is judged on. The help texts are free wording, and only the `--yes` help is pinned.
- K14 and K16: step names go into Mermaid labels unescaped (they are kebab-case by model). `explain` writes lines unwrapped so the output stays valid Mermaid. A write `OSError` in `new` propagates after the temporary file is removed.
- K15: the causes and actions of the rollback errors and the unsigned detail are short sentences naming the pack. `plan()` lists every source's tags before fetching. The relayed request to start the tickets was left to the coordinator.
- K11, K17, K18 and K19: the README scope choices are fine. The code graph sections and `.graphify/` are untouched, as TKT-29 requires. The repaired model README table is accepted.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/lifecycle/workflow/update/update.py`](../../../src/hscaffold/module/lifecycle/workflow/update/update.py), [`src/hscaffold/module/lifecycle/workflow/preview/preview.py`](../../../src/hscaffold/module/lifecycle/workflow/preview/preview.py), [`tests/module/lifecycle/workflow/preview/test_preview.py`](../../../tests/module/lifecycle/workflow/preview/test_preview.py), [`tests/module/lifecycle/workflow/update/update/test_refusal.py`](../../../tests/module/lifecycle/workflow/update/update/test_refusal.py) | `apply` always passes the pin's name as the trusted name, so when the pin in force is unsigned, a newer unsigned version is installed under the general question, or under `--yes`, without being confirmed by name. The approved plan accepts this. Even so, the preview line should mark an unsigned offered version, and a test should cover the unsigned over unsigned case. |
| [`src/hscaffold/module/lifecycle/workflow/custom/custom.py`](../../../src/hscaffold/module/lifecycle/workflow/custom/custom.py), [`tests/module/lifecycle/workflow/custom/custom/test_check.py`](../../../tests/module/lifecycle/workflow/custom/custom/test_check.py) | `check` and `explain` build the path from the name argument without checking it is kebab-case, so a name such as `../x` reads a file outside `.hscaffold/workflows/`. It only reads, and the name is the person's own input. Refuse a name that is not a pack name before building the path. |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | It says each workflow command uses the roots of the current folder and the home folder. `WorkflowCommand` passes only the project root: say so. |
| [`src/hscaffold/module/lifecycle/README.md`](../../../src/hscaffold/module/lifecycle/README.md) | Remove the doubled blank line added after the errors table. |
