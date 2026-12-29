# 🎫 T9.34: The QA fleet on a pull request's build

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A project can say, in the `qa.build-environment` key of its harness.yaml, which command starts the test environment of a commit.
- The QA fleet can now be run against the build of one commit: the regression scripts of the delivered releases and the scenarios about what the ticket delivers.
- The answer is a verdict that lets a fix go on only on `pass`, or on `pass-with-findings` with nothing new since the head before the fix.
- A project with the QA module off or with no such command is told that the fleet is not set up, and nothing passes.
- The comment fixer of a later ticket (T9.33) is the caller. No command line was added.

## 🏗️ How it works

1. **Configuration:** `QaConfig` accepts `build-environment` as a list of at least one non-blank argument, in [`src/hscaffold/model/core/config/module/qa/config.py:30`](../../../src/hscaffold/model/core/config/module/qa/config.py#L30). `HarnessConfig` gains the optional `qa` field, in [`src/hscaffold/model/core/config/harness/config/config.py:73`](../../../src/hscaffold/model/core/config/harness/config/config.py#L73).
2. **Building the run:** `CommitRunFactory` creates one `CommitRun` per commit, in [`src/hscaffold/module/qa/runner/commit/factory/factory.py:114`](../../../src/hscaffold/module/qa/runner/commit/factory/factory.py#L114).
3. **Set up or not:** `initialize` asks `set_up` (the `qa` module on and the command given). Otherwise it stores the `not-set-up` verdict and starts nothing, in [`src/hscaffold/module/qa/runner/commit/commit.py:216`](../../../src/hscaffold/module/qa/runner/commit/commit.py#L216).
4. **Starting the environment:** `BuildEnvironmentProcess` runs the command with the commit as last argument and as `HSCAFFOLD_COMMIT`, in [`src/hscaffold/module/qa/runner/environment/environment.py:187`](../../../src/hscaffold/module/qa/runner/environment/environment.py#L187).
5. **Reading what it prints:** lines of standard output are read until one validates as `BuildEnvironment`. Other lines are counted as noise and never logged, in [`src/hscaffold/module/qa/runner/environment/environment.py:98`](../../../src/hscaffold/module/qa/runner/environment/environment.py#L98). The rest of the output is then drained so the command never blocks on a full pipe ([line 132](../../../src/hscaffold/module/qa/runner/environment/environment.py#L132)). A command that fails or is too slow gives an `aborted` verdict ([`src/hscaffold/module/qa/runner/commit/commit.py:228`](../../../src/hscaffold/module/qa/runner/commit/commit.py#L228)).
6. **Choosing the scenarios:** `TicketItems` reads the specification IDs in the link labels of the ticket's file, in [`src/hscaffold/module/qa/scenario/commit/item/item.py:42`](../../../src/hscaffold/module/qa/scenario/commit/item/item.py#L42). `CommitScenarios` takes every scenario of the delivered releases, then the current release's scenarios that cite one of those IDs, in [`src/hscaffold/module/qa/scenario/commit/commit.py:38`](../../../src/hscaffold/module/qa/scenario/commit/commit.py#L38).
7. **Running the fleet:** the run is named `commit-` and the first twelve characters of the commit, and goes through the existing `IsolatedRun` with the same runner settings, the scenario IDs appended to the container command, in [`src/hscaffold/module/qa/runner/commit/commit.py:153`](../../../src/hscaffold/module/qa/runner/commit/commit.py#L153). A runner error gives `aborted` ([line 244](../../../src/hscaffold/module/qa/runner/commit/commit.py#L244)).
8. **Reading the results:** the verdict file is read only for a completed run, in [`src/hscaffold/module/qa/runner/commit/commit.py:185`](../../../src/hscaffold/module/qa/runner/commit/commit.py#L185), through the new `VerdictStore.read` ([`src/hscaffold/module/qa/verdict/store/store.py:57`](../../../src/hscaffold/module/qa/verdict/store/store.py#L57)). The fingerprints of this run and of the baseline run come from the bug ledger ([`src/hscaffold/module/qa/runner/commit/fingerprint/fingerprint.py:33`](../../../src/hscaffold/module/qa/runner/commit/fingerprint/fingerprint.py#L33)).
9. **Judging:** `CommitVerdictRule` turns the run verdict and the two fingerprint lists into a `CommitVerdict`, in [`src/hscaffold/module/qa/runner/commit/rule/rule.py:78`](../../../src/hscaffold/module/qa/runner/commit/rule/rule.py#L78). The model refuses a verdict whose fields contradict its reason ([`src/hscaffold/model/module/qa/commit/verdict/verdict.py:225`](../../../src/hscaffold/model/module/qa/commit/verdict/verdict.py#L225)).
10. **Closing:** `close` terminates the environment command, and kills it if it does not stop in time, in [`src/hscaffold/module/qa/runner/environment/environment.py:156`](../../../src/hscaffold/module/qa/runner/environment/environment.py#L156).

```mermaid
sequenceDiagram
    participant C as Caller (T9.33)
    participant R as CommitRun
    participant E as BuildEnvironmentProcess
    participant I as IsolatedRun
    participant V as CommitVerdictRule
    C->>R: execute
    R->>E: initialize (command, commit)
    E-->>R: address, build
    R->>I: execute (selected scenario IDs)
    I-->>R: record, run folder
    R->>V: judge (verdict, fingerprints, baseline)
    V-->>R: CommitVerdict
    R->>E: close
```

An unreadable ticket, bug ledger or scenario file is not turned into a verdict: the error reaches the caller.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md) | Modified | [704-728](../../../src/hscaffold/model/core/config/README.md#L704) | +25 | −0 |
| [`src/hscaffold/model/core/config/harness/config/config.py`](../../../src/hscaffold/model/core/config/harness/config/config.py) | Modified | [23](../../../src/hscaffold/model/core/config/harness/config/config.py#L23), [52](../../../src/hscaffold/model/core/config/harness/config/config.py#L52), [73](../../../src/hscaffold/model/core/config/harness/config/config.py#L73), [192-205](../../../src/hscaffold/model/core/config/harness/config/config.py#L192) | +17 | −0 |
| [`src/hscaffold/model/core/config/module/qa/__init__.py`](../../../src/hscaffold/model/core/config/module/qa/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/core/config/module/qa/config.py`](../../../src/hscaffold/model/core/config/module/qa/config.py) | Added | [1-52](../../../src/hscaffold/model/core/config/module/qa/config.py#L1) | +52 | −0 |
| [`src/hscaffold/model/core/config/module/qa/exception/__init__.py`](../../../src/hscaffold/model/core/config/module/qa/exception/__init__.py) | Added | [1-11](../../../src/hscaffold/model/core/config/module/qa/exception/__init__.py#L1) | +11 | −0 |
| [`src/hscaffold/model/core/config/module/qa/exception/qa_config_exceptions.py`](../../../src/hscaffold/model/core/config/module/qa/exception/qa_config_exceptions.py) | Added | [1-12](../../../src/hscaffold/model/core/config/module/qa/exception/qa_config_exceptions.py#L1) | +12 | −0 |
| [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md) | Modified | [32](../../../src/hscaffold/model/module/qa/README.md#L32), [305-338](../../../src/hscaffold/model/module/qa/README.md#L305), [420-424](../../../src/hscaffold/model/module/qa/README.md#L420) | +40 | −0 |
| [`src/hscaffold/model/module/qa/commit/__init__.py`](../../../src/hscaffold/model/module/qa/commit/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/commit/enums.py`](../../../src/hscaffold/model/module/qa/commit/enums.py) | Added | [1-27](../../../src/hscaffold/model/module/qa/commit/enums.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/qa/commit/environment/__init__.py`](../../../src/hscaffold/model/module/qa/commit/environment/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/commit/environment/environment.py`](../../../src/hscaffold/model/module/qa/commit/environment/environment.py) | Added | [1-89](../../../src/hscaffold/model/module/qa/commit/environment/environment.py#L1) | +89 | −0 |
| [`src/hscaffold/model/module/qa/commit/environment/exception/__init__.py`](../../../src/hscaffold/model/module/qa/commit/environment/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/qa/commit/environment/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/qa/commit/environment/exception/build_environment_exceptions.py`](../../../src/hscaffold/model/module/qa/commit/environment/exception/build_environment_exceptions.py) | Added | [1-20](../../../src/hscaffold/model/module/qa/commit/environment/exception/build_environment_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/model/module/qa/commit/verdict/__init__.py`](../../../src/hscaffold/model/module/qa/commit/verdict/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/qa/commit/verdict/exception/__init__.py`](../../../src/hscaffold/model/module/qa/commit/verdict/exception/__init__.py) | Added | [1-25](../../../src/hscaffold/model/module/qa/commit/verdict/exception/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/model/module/qa/commit/verdict/exception/commit_verdict_exceptions.py`](../../../src/hscaffold/model/module/qa/commit/verdict/exception/commit_verdict_exceptions.py) | Added | [1-40](../../../src/hscaffold/model/module/qa/commit/verdict/exception/commit_verdict_exceptions.py#L1) | +40 | −0 |
| [`src/hscaffold/model/module/qa/commit/verdict/verdict.py`](../../../src/hscaffold/model/module/qa/commit/verdict/verdict.py) | Added | [1-253](../../../src/hscaffold/model/module/qa/commit/verdict/verdict.py#L1) | +253 | −0 |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md) | Modified | [47](../../../src/hscaffold/module/qa/README.md#L47), [725-781](../../../src/hscaffold/module/qa/README.md#L725), [910-917](../../../src/hscaffold/module/qa/README.md#L910) | +66 | −0 |
| [`src/hscaffold/module/qa/runner/commit/__init__.py`](../../../src/hscaffold/module/qa/runner/commit/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/runner/commit/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/runner/commit/commit.py`](../../../src/hscaffold/module/qa/runner/commit/commit.py) | Added | [1-262](../../../src/hscaffold/module/qa/runner/commit/commit.py#L1) | +262 | −0 |
| [`src/hscaffold/module/qa/runner/commit/factory/__init__.py`](../../../src/hscaffold/module/qa/runner/commit/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/commit/factory/factory.py`](../../../src/hscaffold/module/qa/runner/commit/factory/factory.py) | Added | [1-141](../../../src/hscaffold/module/qa/runner/commit/factory/factory.py#L1) | +141 | −0 |
| [`src/hscaffold/module/qa/runner/commit/fingerprint/__init__.py`](../../../src/hscaffold/module/qa/runner/commit/fingerprint/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/runner/commit/fingerprint/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/runner/commit/fingerprint/fingerprint.py`](../../../src/hscaffold/module/qa/runner/commit/fingerprint/fingerprint.py) | Added | [1-53](../../../src/hscaffold/module/qa/runner/commit/fingerprint/fingerprint.py#L1) | +53 | −0 |
| [`src/hscaffold/module/qa/runner/commit/rule/__init__.py`](../../../src/hscaffold/module/qa/runner/commit/rule/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/runner/commit/rule/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/runner/commit/rule/rule.py`](../../../src/hscaffold/module/qa/runner/commit/rule/rule.py) | Added | [1-116](../../../src/hscaffold/module/qa/runner/commit/rule/rule.py#L1) | +116 | −0 |
| [`src/hscaffold/module/qa/runner/environment/__init__.py`](../../../src/hscaffold/module/qa/runner/environment/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/environment/environment.py`](../../../src/hscaffold/module/qa/runner/environment/environment.py) | Added | [1-239](../../../src/hscaffold/module/qa/runner/environment/environment.py#L1) | +239 | −0 |
| [`src/hscaffold/module/qa/runner/environment/factory/__init__.py`](../../../src/hscaffold/module/qa/runner/environment/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/qa/runner/environment/factory/factory.py`](../../../src/hscaffold/module/qa/runner/environment/factory/factory.py) | Added | [1-59](../../../src/hscaffold/module/qa/runner/environment/factory/factory.py#L1) | +59 | −0 |
| [`src/hscaffold/module/qa/runner/exception/__init__.py`](../../../src/hscaffold/module/qa/runner/exception/__init__.py) | Modified | [6](../../../src/hscaffold/module/qa/runner/exception/__init__.py#L6), [17](../../../src/hscaffold/module/qa/runner/exception/__init__.py#L17) | +2 | −0 |
| [`src/hscaffold/module/qa/runner/exception/qa_runner_errors.py`](../../../src/hscaffold/module/qa/runner/exception/qa_runner_errors.py) | Modified | [42-54](../../../src/hscaffold/module/qa/runner/exception/qa_runner_errors.py#L42) | +13 | −0 |
| [`src/hscaffold/module/qa/scenario/commit/__init__.py`](../../../src/hscaffold/module/qa/scenario/commit/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/scenario/commit/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/scenario/commit/commit.py`](../../../src/hscaffold/module/qa/scenario/commit/commit.py) | Added | [1-73](../../../src/hscaffold/module/qa/scenario/commit/commit.py#L1) | +73 | −0 |
| [`src/hscaffold/module/qa/scenario/commit/item/__init__.py`](../../../src/hscaffold/module/qa/scenario/commit/item/__init__.py) | Added | [1](../../../src/hscaffold/module/qa/scenario/commit/item/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/module/qa/scenario/commit/item/item.py`](../../../src/hscaffold/module/qa/scenario/commit/item/item.py) | Added | [1-72](../../../src/hscaffold/module/qa/scenario/commit/item/item.py#L1) | +72 | −0 |
| [`src/hscaffold/module/qa/scenario/exception/__init__.py`](../../../src/hscaffold/module/qa/scenario/exception/__init__.py) | Modified | [10](../../../src/hscaffold/module/qa/scenario/exception/__init__.py#L10), [22](../../../src/hscaffold/module/qa/scenario/exception/__init__.py#L22) | +2 | −0 |
| [`src/hscaffold/module/qa/scenario/exception/scenario_errors.py`](../../../src/hscaffold/module/qa/scenario/exception/scenario_errors.py) | Modified | [74-83](../../../src/hscaffold/module/qa/scenario/exception/scenario_errors.py#L74) | +10 | −0 |
| [`src/hscaffold/module/qa/verdict/store/store.py`](../../../src/hscaffold/module/qa/verdict/store/store.py) | Modified | [9-11](../../../src/hscaffold/module/qa/verdict/store/store.py#L9), [13](../../../src/hscaffold/module/qa/verdict/store/store.py#L13), [57-76](../../../src/hscaffold/module/qa/verdict/store/store.py#L57) | +24 | −0 |
| [`tests/e2e/qa/runner/exception/test_runner_errors.py`](../../../tests/e2e/qa/runner/exception/test_runner_errors.py) | Modified | [14](../../../tests/e2e/qa/runner/exception/test_runner_errors.py#L14), [25](../../../tests/e2e/qa/runner/exception/test_runner_errors.py#L25), [73](../../../tests/e2e/qa/runner/exception/test_runner_errors.py#L73) | +3 | −0 |
| [`tests/model/core/config/harness/config/test_config.py`](../../../tests/model/core/config/harness/config/test_config.py) | Modified | [34-35](../../../tests/model/core/config/harness/config/test_config.py#L34), [338](../../../tests/model/core/config/harness/config/test_config.py#L338), [636-671](../../../tests/model/core/config/harness/config/test_config.py#L636) | +39 | −0 |
| [`tests/model/core/config/module/qa/test_config.py`](../../../tests/model/core/config/module/qa/test_config.py) | Added | [1-67](../../../tests/model/core/config/module/qa/test_config.py#L1) | +67 | −0 |
| [`tests/model/module/qa/commit/environment/test_environment.py`](../../../tests/model/module/qa/commit/environment/test_environment.py) | Added | [1-107](../../../tests/model/module/qa/commit/environment/test_environment.py#L1) | +107 | −0 |
| [`tests/model/module/qa/commit/test_enums.py`](../../../tests/model/module/qa/commit/test_enums.py) | Added | [1-36](../../../tests/model/module/qa/commit/test_enums.py#L1) | +36 | −0 |
| [`tests/model/module/qa/commit/verdict/test_verdict.py`](../../../tests/model/module/qa/commit/verdict/test_verdict.py) | Added | [1-246](../../../tests/model/module/qa/commit/verdict/test_verdict.py#L1) | +246 | −0 |
| [`tests/module/qa/runner/commit/commit/conftest.py`](../../../tests/module/qa/runner/commit/commit/conftest.py) | Added | [1-15](../../../tests/module/qa/runner/commit/commit/conftest.py#L1) | +15 | −0 |
| [`tests/module/qa/runner/commit/commit/helpers.py`](../../../tests/module/qa/runner/commit/commit/helpers.py) | Added | [1-206](../../../tests/module/qa/runner/commit/commit/helpers.py#L1) | +206 | −0 |
| [`tests/module/qa/runner/commit/commit/test_determinism.py`](../../../tests/module/qa/runner/commit/commit/test_determinism.py) | Added | [1-31](../../../tests/module/qa/runner/commit/commit/test_determinism.py#L1) | +31 | −0 |
| [`tests/module/qa/runner/commit/commit/test_run.py`](../../../tests/module/qa/runner/commit/commit/test_run.py) | Added | [1-192](../../../tests/module/qa/runner/commit/commit/test_run.py#L1) | +192 | −0 |
| [`tests/module/qa/runner/commit/commit/test_setup.py`](../../../tests/module/qa/runner/commit/commit/test_setup.py) | Added | [1-75](../../../tests/module/qa/runner/commit/commit/test_setup.py#L1) | +75 | −0 |
| [`tests/module/qa/runner/commit/factory/test_factory.py`](../../../tests/module/qa/runner/commit/factory/test_factory.py) | Added | [1-68](../../../tests/module/qa/runner/commit/factory/test_factory.py#L1) | +68 | −0 |
| [`tests/module/qa/runner/commit/fingerprint/test_fingerprint.py`](../../../tests/module/qa/runner/commit/fingerprint/test_fingerprint.py) | Added | [1-65](../../../tests/module/qa/runner/commit/fingerprint/test_fingerprint.py#L1) | +65 | −0 |
| [`tests/module/qa/runner/commit/rule/test_rule.py`](../../../tests/module/qa/runner/commit/rule/test_rule.py) | Added | [1-141](../../../tests/module/qa/runner/commit/rule/test_rule.py#L1) | +141 | −0 |
| [`tests/module/qa/runner/commit/stand_in_environment.py`](../../../tests/module/qa/runner/commit/stand_in_environment.py) | Added | [1-25](../../../tests/module/qa/runner/commit/stand_in_environment.py#L1) | +25 | −0 |
| [`tests/module/qa/runner/environment/factory/test_factory.py`](../../../tests/module/qa/runner/environment/factory/test_factory.py) | Added | [1-45](../../../tests/module/qa/runner/environment/factory/test_factory.py#L1) | +45 | −0 |
| [`tests/module/qa/runner/environment/stand_in_environment.py`](../../../tests/module/qa/runner/environment/stand_in_environment.py) | Added | [1-42](../../../tests/module/qa/runner/environment/stand_in_environment.py#L1) | +42 | −0 |
| [`tests/module/qa/runner/environment/test_environment.py`](../../../tests/module/qa/runner/environment/test_environment.py) | Added | [1-224](../../../tests/module/qa/runner/environment/test_environment.py#L1) | +224 | −0 |
| [`tests/module/qa/scenario/commit/item/test_item.py`](../../../tests/module/qa/scenario/commit/item/test_item.py) | Added | [1-90](../../../tests/module/qa/scenario/commit/item/test_item.py#L1) | +90 | −0 |
| [`tests/module/qa/scenario/commit/test_commit.py`](../../../tests/module/qa/scenario/commit/test_commit.py) | Added | [1-125](../../../tests/module/qa/scenario/commit/test_commit.py#L1) | +125 | −0 |
| [`tests/module/qa/scenario/exception/test_scenario_errors.py`](../../../tests/module/qa/scenario/exception/test_scenario_errors.py) | Modified | [17](../../../tests/module/qa/scenario/exception/test_scenario_errors.py#L17), [28](../../../tests/module/qa/scenario/exception/test_scenario_errors.py#L28), [65](../../../tests/module/qa/scenario/exception/test_scenario_errors.py#L65) | +3 | −0 |
| [`tests/module/qa/verdict/store/test_store.py`](../../../tests/module/qa/verdict/store/test_store.py) | Modified | [6](../../../tests/module/qa/verdict/store/test_store.py#L6), [9](../../../tests/module/qa/verdict/store/test_store.py#L9), [76-115](../../../tests/module/qa/verdict/store/test_store.py#L76) | +42 | −0 |
| **61 files** | | | **+3650** | **−0** |
<!-- /changes -->

- [`src/hscaffold/model/core/config/README.md`](../../../src/hscaffold/model/core/config/README.md), the [qa section](../../../src/hscaffold/model/core/config/README.md#L704): documents the `qa` key and what the command receives and prints.
- [`src/hscaffold/model/core/config/harness/config/config.py`](../../../src/hscaffold/model/core/config/harness/config/config.py): the `qa` field ([line 73](../../../src/hscaffold/model/core/config/harness/config/config.py#L73)) and its before-validator ([lines 192-205](../../../src/hscaffold/model/core/config/harness/config/config.py#L192-L205)), so that `QaConfig` raises its own exceptions. Without the field, a `qa` key was refused as unknown.
- [`src/hscaffold/model/core/config/module/qa/config.py`](../../../src/hscaffold/model/core/config/module/qa/config.py), [lines 14-52](../../../src/hscaffold/model/core/config/module/qa/config.py#L14-L52), with its [exceptions](../../../src/hscaffold/model/core/config/module/qa/exception/qa_config_exceptions.py): the new `QaConfig`.
- [`src/hscaffold/model/module/qa/README.md`](../../../src/hscaffold/model/module/qa/README.md), [from line 305](../../../src/hscaffold/model/module/qa/README.md#L305): the three commit models.
- [`src/hscaffold/model/module/qa/commit/enums.py`](../../../src/hscaffold/model/module/qa/commit/enums.py), [lines 8-27](../../../src/hscaffold/model/module/qa/commit/enums.py#L8-L27): `CommitVerdictReason`, the seven reasons of a verdict.
- [`src/hscaffold/model/module/qa/commit/environment/environment.py`](../../../src/hscaffold/model/module/qa/commit/environment/environment.py), [lines 18-89](../../../src/hscaffold/model/module/qa/commit/environment/environment.py#L18-L89), with its [exceptions](../../../src/hscaffold/model/module/qa/commit/environment/exception/build_environment_exceptions.py): the `BuildEnvironment` the command prints.
- [`src/hscaffold/model/module/qa/commit/verdict/verdict.py`](../../../src/hscaffold/model/module/qa/commit/verdict/verdict.py), [lines 58-74](../../../src/hscaffold/model/module/qa/commit/verdict/verdict.py#L58-L74) and [225-253](../../../src/hscaffold/model/module/qa/commit/verdict/verdict.py#L225-L253), with its [exceptions](../../../src/hscaffold/model/module/qa/commit/verdict/exception/commit_verdict_exceptions.py): `CommitVerdict` and its consistency check.
- [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md), the [commit run](../../../src/hscaffold/module/qa/README.md#L725): the flow and the verdict table.
- [`src/hscaffold/module/qa/runner/commit/commit.py`](../../../src/hscaffold/module/qa/runner/commit/commit.py) and its [factory](../../../src/hscaffold/module/qa/runner/commit/factory/factory.py): `CommitRun`, an `AsyncRunnable`, [lines 34-262](../../../src/hscaffold/module/qa/runner/commit/commit.py#L34-L262).
- [`src/hscaffold/module/qa/runner/commit/fingerprint/fingerprint.py`](../../../src/hscaffold/module/qa/runner/commit/fingerprint/fingerprint.py) and [`src/hscaffold/module/qa/runner/commit/rule/rule.py`](../../../src/hscaffold/module/qa/runner/commit/rule/rule.py): the two small pieces of the judgement.
- [`src/hscaffold/module/qa/runner/environment/environment.py`](../../../src/hscaffold/module/qa/runner/environment/environment.py) and its [factory](../../../src/hscaffold/module/qa/runner/environment/factory/factory.py): the process of the test environment.
- [`src/hscaffold/module/qa/runner/exception/qa_runner_errors.py`](../../../src/hscaffold/module/qa/runner/exception/qa_runner_errors.py), [lines 42-52](../../../src/hscaffold/module/qa/runner/exception/qa_runner_errors.py#L42-L52): `SEQaRunnerEnvironmentFailed`, re-exported by its [package](../../../src/hscaffold/module/qa/runner/exception/__init__.py).
- [`src/hscaffold/module/qa/scenario/commit/commit.py`](../../../src/hscaffold/module/qa/scenario/commit/commit.py) and [`src/hscaffold/module/qa/scenario/commit/item/item.py`](../../../src/hscaffold/module/qa/scenario/commit/item/item.py): the selection of the scenarios and the reading of the ticket's items.
- [`src/hscaffold/module/qa/scenario/exception/scenario_errors.py`](../../../src/hscaffold/module/qa/scenario/exception/scenario_errors.py), [lines 74-81](../../../src/hscaffold/module/qa/scenario/exception/scenario_errors.py#L74-L81): `SEScenarioTicketUnreadable`, re-exported by its [package](../../../src/hscaffold/module/qa/scenario/exception/__init__.py).
- [`src/hscaffold/module/qa/verdict/store/store.py`](../../../src/hscaffold/module/qa/verdict/store/store.py), [lines 57-75](../../../src/hscaffold/module/qa/verdict/store/store.py#L57-L75): `VerdictStore.read`.
- The existing tests that changed: the [configuration order](../../../tests/model/core/config/harness/config/test_config.py#L338), the [runner errors](../../../tests/e2e/qa/runner/exception/test_runner_errors.py), the [scenario errors](../../../tests/module/qa/scenario/exception/test_scenario_errors.py) and the [verdict store](../../../tests/module/qa/verdict/store/test_store.py#L82).
- The new tests mirror the code: the [setting](../../../tests/model/core/config/module/qa/test_config.py), the [environment model](../../../tests/model/module/qa/commit/environment/test_environment.py), the [verdict model](../../../tests/model/module/qa/commit/verdict/test_verdict.py), the [enum](../../../tests/model/module/qa/commit/test_enums.py), the [commit run](../../../tests/module/qa/runner/commit/commit/test_run.py) (with its [helpers](../../../tests/module/qa/runner/commit/commit/helpers.py), [fixtures](../../../tests/module/qa/runner/commit/commit/conftest.py), [set-up](../../../tests/module/qa/runner/commit/commit/test_setup.py) and [determinism](../../../tests/module/qa/runner/commit/commit/test_determinism.py) tests and its [stand-in](../../../tests/module/qa/runner/commit/stand_in_environment.py)), the [run factory](../../../tests/module/qa/runner/commit/factory/test_factory.py), the [fingerprints](../../../tests/module/qa/runner/commit/fingerprint/test_fingerprint.py), the [rule](../../../tests/module/qa/runner/commit/rule/test_rule.py), the [environment process](../../../tests/module/qa/runner/environment/test_environment.py) (with its [stand-in](../../../tests/module/qa/runner/environment/stand_in_environment.py) and [factory](../../../tests/module/qa/runner/environment/factory/test_factory.py) test), the [selection](../../../tests/module/qa/scenario/commit/test_commit.py) and the [ticket items](../../../tests/module/qa/scenario/commit/item/test_item.py).

## 🧪 How to test it

The first command runs the tests of the QA module, its models and the configuration models. The second runs the convention rules.

```bash
uv run pytest tests/module/qa tests/model/module/qa tests/model/core/config tests/e2e/qa/runner -n 2
uv run pytest tests/convention -n 2
```

## 🧾 Evidence

- [Tests](tests-evidences/pytest.txt): 46738 passed, 59 skipped, 72 expected failures, on the ticket's own files (harness and CI tests left out).
- [Types](tests-evidences/mypy.txt): no issues in 7387 source files.
- [Lint](tests-evidences/ruff-check.txt): all checks passed.
- [Format](tests-evidences/ruff-format.txt): 65 files already formatted.
- [Onto develop](tests-evidences/onto-develop.txt): checked on commit 71cbd977936a, which holds `origin/develop`.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit with T9.67.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.
- [Verdict of the checks](tests-evidences/verdict.json): every check passed.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/qa/runner/commit/commit.py`](../../../src/hscaffold/module/qa/runner/commit/commit.py#L216-L232) and [`tests/module/qa/runner/commit/commit/test_setup.py`](../../../tests/module/qa/runner/commit/commit/test_setup.py) | The commit is validated only when `CommitVerdict` is built, which happens after `BuildEnvironmentProcess` has already passed it to the project's command as its last argument. A value such as `--force` would reach that command as an option. Before starting the command in `initialize`, check the commit against `CommitVerdict.COMMIT_PATTERN`, and add a test for this. The risk is low today because T9.33 passes a SHA from git. |
| [`src/hscaffold/module/qa/runner/environment/environment.py`](../../../src/hscaffold/module/qa/runner/environment/environment.py#L203) | `assert output is not None` in `src/` disappears under `python -O`. Replace it with an explicit check that logs at `ERROR` and raises `SEQaRunnerEnvironmentFailed`, or narrow the type another way. |
| [`tests/module/qa/runner/commit/commit/test_determinism.py`](../../../tests/module/qa/runner/commit/commit/test_determinism.py) | The second run is a duplicate of the stored first run (`isolated.duplicate` is `True`), so the fleet does not play twice. Determinism is shown by the run key and the stored verdict, not by two real runs. Consider a case where the second run replays in a fresh runs folder with the same planted verdict and gives an equal `CommitVerdict`. |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md#L30) | The Status callout still says T8.07 builds the rest of the module. Update it to cover the commit run this ticket adds. |
| [`src/hscaffold/module/qa/README.md`](../../../src/hscaffold/module/qa/README.md#L725) | Under "The commit run", the new sentence of step 2 about `TicketItems` runs far past the wrap width of its neighbours. Re-wrap it. Markdown only, no change to behaviour. |
