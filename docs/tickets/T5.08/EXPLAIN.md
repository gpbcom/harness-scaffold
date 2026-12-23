# 🎫 T5.08: Done check from the language packs

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Builds a clean tree beside the main checkout, holding only the ticket's own files merged onto `origin/develop`, and removes it at the end.
- Runs the checks the language packs declare (install, lint, type check, tests) there as fixed commands, the exit code of each one being its verdict, with no agent in between.
- Keeps each command's output as one evidence file per check, with colour codes removed and secrets masked.
- Reports the first failures with the file and line the tool prints, and names a missing tool before any command runs.
- It is a flow only: no command of the command line reaches it yet.

## 🏗️ How it works

1. **Own files:** `DoneCheck.own_files` lists the ticket's folder first, then the files of each plan task, in [`src/hscaffold/module/ticket/done/check/check.py:203`](../../../src/hscaffold/module/ticket/done/check/check.py#L203).
2. **Entry point:** `DoneCheck.check` validates the ID, reads the configuration and builds the evidence writer and the tree, in [`src/hscaffold/module/ticket/done/check/check.py:257`](../../../src/hscaffold/module/ticket/done/check/check.py#L257).
3. **Clean tree:** `DoneTree.build` removes any earlier tree, fetches the development branch, adds a detached worktree, copies the own files in and stages them, in [`src/hscaffold/module/ticket/done/check/tree/tree.py:257`](../../../src/hscaffold/module/ticket/done/check/tree/tree.py#L257). The remote branch is fetched by [`tree.py:134`](../../../src/hscaffold/module/ticket/done/check/tree/tree.py#L134), the own files copied by [`tree.py:178`](../../../src/hscaffold/module/ticket/done/check/tree/tree.py#L178).
4. **Merge onto the base:** `_merge` applies the staged patch with `git apply --3way` onto `origin/develop`; a patch that does not apply fills `conflicts`, in [`tree.py:208-235`](../../../src/hscaffold/module/ticket/done/check/tree/tree.py#L208-L235). The main checkout is never moved.
5. **Merge verdict:** `DoneCheck._merge` turns the result into the first verdict: failed with one failure per conflicting file, not applicable when there is no base, else passed, in [`check.py:75-111`](../../../src/hscaffold/module/ticket/done/check/check.py#L75-L111). On a conflict no check runs ([`check.py:285`](../../../src/hscaffold/module/ticket/done/check/check.py#L285)).
6. **Selection:** `DoneSelection.select` asks each configured pack for its commands and, when a changed path calls for it, builds `DoneStep`s (the install command first, then the checks), in [`src/hscaffold/module/ticket/done/check/selection/selection.py:112`](../../../src/hscaffold/module/ticket/done/check/selection/selection.py#L112). A step knows its name, its cost class and its folder in the tree ([`src/hscaffold/model/module/ticket/done/step/step.py:121-154`](../../../src/hscaffold/model/module/ticket/done/step/step.py#L121-L154)).
7. **One gate:** `_verdicts` builds one `DoneGate` through `DoneGateFactory` for the steps of every pack and runs it, in [`check.py:176-197`](../../../src/hscaffold/module/ticket/done/check/check.py#L176-L197); `_ordered` then splits the verdicts back by pack ([`check.py:129`](../../../src/hscaffold/module/ticket/done/check/check.py#L129)).
8. **Tools before commands:** `DoneGate.initialize` lists the programs of the steps that apply and are installed nowhere and raises `SETicketToolMissing` naming them, in [`src/hscaffold/module/ticket/done/check/gate/gate.py:156-172`](../../../src/hscaffold/module/ticket/done/check/gate/gate.py#L156-L172).
9. **Heavy slot:** when a step is heavy, `HeavySlot.take` waits without blocking the loop for a free file lock, in [`src/hscaffold/module/ticket/done/check/slot/slot.py:95`](../../../src/hscaffold/module/ticket/done/check/slot/slot.py#L95); the OS frees the lock if the holder dies. `close` releases it ([`gate.py:193`](../../../src/hscaffold/module/ticket/done/check/gate/gate.py#L193)).
10. **Run each step:** `DoneGate.run` runs the steps in order, marks a step not applicable when its folder is absent or when its pack's install failed, and goes on after a failure, in [`gate.py:174-191`](../../../src/hscaffold/module/ticket/done/check/gate/gate.py#L174-L191). `_execute` runs a `FixedCommand` under a timeout and gives passed on exit code 0, failed otherwise or on a timeout ([`gate.py:107-150`](../../../src/hscaffold/module/ticket/done/check/gate/gate.py#L107-L150)).
11. **Evidence:** `EvidenceFile.write` writes the header and output of a check, cleaned by `clean` (ANSI codes removed, then secrets masked), in [`src/hscaffold/module/ticket/done/check/evidence/evidence.py:73-104`](../../../src/hscaffold/module/ticket/done/check/evidence/evidence.py#L73-L104).
12. **Failures:** on a non-zero exit, `ToolOutput.failures` reads the cleaned output line by line with each known form (ruff arrow, ESLint item, parenthesis, colon, FAILED) and keeps only files that exist in the tree, in [`src/hscaffold/module/ticket/done/check/output/output.py:162`](../../../src/hscaffold/module/ticket/done/check/output/output.py#L162). A line number below 1 is dropped ([`output.py:89`](../../../src/hscaffold/module/ticket/done/check/output/output.py#L89)).
13. **Verdict models:** `DoneVerdict` refuses a status that contradicts its exit code, then a not-applicable verdict with no reason, in [`src/hscaffold/model/module/ticket/done/verdict/verdict.py:194-216`](../../../src/hscaffold/model/module/ticket/done/verdict/verdict.py#L194-L216); `DoneReport.passed` is true when no verdict failed ([`src/hscaffold/model/module/ticket/done/report/report.py:153`](../../../src/hscaffold/model/module/ticket/done/report/report.py#L153)).
14. **Clean up and show:** `tree.remove()` runs in a `finally` ([`check.py:289-290`](../../../src/hscaffold/module/ticket/done/check/check.py#L289-L290)), then the event is written to [`PROGRESS.md`](PROGRESS.md) and `show` prints one line per verdict and each failure ([`check.py:232`](../../../src/hscaffold/module/ticket/done/check/check.py#L232), [`check.py:294-295`](../../../src/hscaffold/module/ticket/done/check/check.py#L294-L295)).

```mermaid
flowchart LR
    A[own_files] --> B[DoneTree.build]
    B --> C{conflict?}
    C -- yes --> F[failed merge verdict]
    C -- no --> D[DoneSelection]
    D --> E[DoneGate and HeavySlot]
    E --> G[EvidenceFile and ToolOutput]
    F --> H[DoneReport]
    G --> H
    H --> I[tree removed, event, show]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Modified | [155](../../../.github/workflows/README.md#L155) | +1 | −1 |
| [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml) | Modified | [221](../../../.github/workflows/ci.yml#L221) | +1 | −1 |
| [`src/hscaffold/.graphify/graph.svg`](../../../src/hscaffold/.graphify/graph.svg) | Modified | 🔄 generated | +223325 | −215569 |
| [`src/hscaffold/model/.graphify/graph.svg`](../../../src/hscaffold/model/.graphify/graph.svg) | Modified | 🔄 generated | +85721 | −82233 |
| [`src/hscaffold/model/module/ticket/.graphify/graph.svg`](../../../src/hscaffold/model/module/ticket/.graphify/graph.svg) | Modified | 🔄 generated | +5427 | −1859 |
| [`src/hscaffold/model/module/ticket/README.md`](../../../src/hscaffold/model/module/ticket/README.md) | Modified | [13-15](../../../src/hscaffold/model/module/ticket/README.md#L13), [20-25](../../../src/hscaffold/model/module/ticket/README.md#L20), [41-43](../../../src/hscaffold/model/module/ticket/README.md#L41), [50-54](../../../src/hscaffold/model/module/ticket/README.md#L50), [63-64](../../../src/hscaffold/model/module/ticket/README.md#L63), [86-92](../../../src/hscaffold/model/module/ticket/README.md#L86), [96-98](../../../src/hscaffold/model/module/ticket/README.md#L96), [106-109](../../../src/hscaffold/model/module/ticket/README.md#L106), [111](../../../src/hscaffold/model/module/ticket/README.md#L111), [124-140](../../../src/hscaffold/model/module/ticket/README.md#L124), [145](../../../src/hscaffold/model/module/ticket/README.md#L145), [162-177](../../../src/hscaffold/model/module/ticket/README.md#L162), [189-192](../../../src/hscaffold/model/module/ticket/README.md#L189), [206-207](../../../src/hscaffold/model/module/ticket/README.md#L206), [209-210](../../../src/hscaffold/model/module/ticket/README.md#L209), [221-247](../../../src/hscaffold/model/module/ticket/README.md#L221), [271-272](../../../src/hscaffold/model/module/ticket/README.md#L271) | +105 | −17 |
| [`src/hscaffold/model/module/ticket/done/__init__.py`](../../../src/hscaffold/model/module/ticket/done/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/done/enums.py`](../../../src/hscaffold/model/module/ticket/done/enums.py) | Added | [1-19](../../../src/hscaffold/model/module/ticket/done/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/ticket/done/failure/__init__.py`](../../../src/hscaffold/model/module/ticket/done/failure/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/done/failure/exception/__init__.py`](../../../src/hscaffold/model/module/ticket/done/failure/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/ticket/done/failure/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/ticket/done/failure/exception/done_failure_exceptions.py`](../../../src/hscaffold/model/module/ticket/done/failure/exception/done_failure_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/ticket/done/failure/exception/done_failure_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/ticket/done/failure/failure.py`](../../../src/hscaffold/model/module/ticket/done/failure/failure.py) | Added | [1-117](../../../src/hscaffold/model/module/ticket/done/failure/failure.py#L1) | +117 | −0 |
| [`src/hscaffold/model/module/ticket/done/report/__init__.py`](../../../src/hscaffold/model/module/ticket/done/report/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/done/report/exception/__init__.py`](../../../src/hscaffold/model/module/ticket/done/report/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/ticket/done/report/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/ticket/done/report/exception/done_report_exceptions.py`](../../../src/hscaffold/model/module/ticket/done/report/exception/done_report_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/ticket/done/report/exception/done_report_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/ticket/done/report/report.py`](../../../src/hscaffold/model/module/ticket/done/report/report.py) | Added | [1-168](../../../src/hscaffold/model/module/ticket/done/report/report.py#L1) | +168 | −0 |
| [`src/hscaffold/model/module/ticket/done/step/__init__.py`](../../../src/hscaffold/model/module/ticket/done/step/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/done/step/exception/__init__.py`](../../../src/hscaffold/model/module/ticket/done/step/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/ticket/done/step/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/ticket/done/step/exception/done_step_exceptions.py`](../../../src/hscaffold/model/module/ticket/done/step/exception/done_step_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/ticket/done/step/exception/done_step_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/ticket/done/step/step.py`](../../../src/hscaffold/model/module/ticket/done/step/step.py) | Added | [1-154](../../../src/hscaffold/model/module/ticket/done/step/step.py#L1) | +154 | −0 |
| [`src/hscaffold/model/module/ticket/done/verdict/__init__.py`](../../../src/hscaffold/model/module/ticket/done/verdict/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/done/verdict/exception/__init__.py`](../../../src/hscaffold/model/module/ticket/done/verdict/exception/__init__.py) | Added | [1-25](../../../src/hscaffold/model/module/ticket/done/verdict/exception/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/model/module/ticket/done/verdict/exception/done_verdict_exceptions.py`](../../../src/hscaffold/model/module/ticket/done/verdict/exception/done_verdict_exceptions.py) | Added | [1-39](../../../src/hscaffold/model/module/ticket/done/verdict/exception/done_verdict_exceptions.py#L1) | +39 | −0 |
| [`src/hscaffold/model/module/ticket/done/verdict/verdict.py`](../../../src/hscaffold/model/module/ticket/done/verdict/verdict.py) | Added | [1-216](../../../src/hscaffold/model/module/ticket/done/verdict/verdict.py#L1) | +216 | −0 |
| [`src/hscaffold/module/.graphify/graph.svg`](../../../src/hscaffold/module/.graphify/graph.svg) | Modified | 🔄 generated | +50844 | −46271 |
| [`src/hscaffold/module/ticket/.graphify/graph.svg`](../../../src/hscaffold/module/ticket/.graphify/graph.svg) | Modified | 🔄 generated | +10671 | −5880 |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | Modified | [85-93](../../../src/hscaffold/module/ticket/README.md#L85), [208-274](../../../src/hscaffold/module/ticket/README.md#L208), [306-313](../../../src/hscaffold/module/ticket/README.md#L306) | +84 | −0 |
| [`src/hscaffold/module/ticket/done/__init__.py`](../../../src/hscaffold/module/ticket/done/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/done/check/__init__.py`](../../../src/hscaffold/module/ticket/done/check/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/done/check/check.py`](../../../src/hscaffold/module/ticket/done/check/check.py) | Added | [1-297](../../../src/hscaffold/module/ticket/done/check/check.py#L1) | +297 | −0 |
| [`src/hscaffold/module/ticket/done/check/evidence/__init__.py`](../../../src/hscaffold/module/ticket/done/check/evidence/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/done/check/evidence/evidence.py`](../../../src/hscaffold/module/ticket/done/check/evidence/evidence.py) | Added | [1-104](../../../src/hscaffold/module/ticket/done/check/evidence/evidence.py#L1) | +104 | −0 |
| [`src/hscaffold/module/ticket/done/check/gate/__init__.py`](../../../src/hscaffold/module/ticket/done/check/gate/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/done/check/gate/factory/__init__.py`](../../../src/hscaffold/module/ticket/done/check/gate/factory/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/done/check/gate/factory/factory.py`](../../../src/hscaffold/module/ticket/done/check/gate/factory/factory.py) | Added | [1-66](../../../src/hscaffold/module/ticket/done/check/gate/factory/factory.py#L1) | +66 | −0 |
| [`src/hscaffold/module/ticket/done/check/gate/gate.py`](../../../src/hscaffold/module/ticket/done/check/gate/gate.py) | Added | [1-196](../../../src/hscaffold/module/ticket/done/check/gate/gate.py#L1) | +196 | −0 |
| [`src/hscaffold/module/ticket/done/check/output/__init__.py`](../../../src/hscaffold/module/ticket/done/check/output/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/done/check/output/output.py`](../../../src/hscaffold/module/ticket/done/check/output/output.py) | Added | [1-194](../../../src/hscaffold/module/ticket/done/check/output/output.py#L1) | +194 | −0 |
| [`src/hscaffold/module/ticket/done/check/selection/__init__.py`](../../../src/hscaffold/module/ticket/done/check/selection/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/done/check/selection/selection.py`](../../../src/hscaffold/module/ticket/done/check/selection/selection.py) | Added | [1-136](../../../src/hscaffold/module/ticket/done/check/selection/selection.py#L1) | +136 | −0 |
| [`src/hscaffold/module/ticket/done/check/slot/__init__.py`](../../../src/hscaffold/module/ticket/done/check/slot/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/done/check/slot/slot.py`](../../../src/hscaffold/module/ticket/done/check/slot/slot.py) | Added | [1-101](../../../src/hscaffold/module/ticket/done/check/slot/slot.py#L1) | +101 | −0 |
| [`src/hscaffold/module/ticket/done/check/tree/__init__.py`](../../../src/hscaffold/module/ticket/done/check/tree/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/done/check/tree/tree.py`](../../../src/hscaffold/module/ticket/done/check/tree/tree.py) | Added | [1-302](../../../src/hscaffold/module/ticket/done/check/tree/tree.py#L1) | +302 | −0 |
| [`tests/README.md`](../../../tests/README.md) | Modified | [134](../../../tests/README.md#L134), [323](../../../tests/README.md#L323) | +2 | −2 |
| [`tests/model/module/ticket/done/failure/test_failure.py`](../../../tests/model/module/ticket/done/failure/test_failure.py) | Added | [1-112](../../../tests/model/module/ticket/done/failure/test_failure.py#L1) | +112 | −0 |
| [`tests/model/module/ticket/done/report/test_report.py`](../../../tests/model/module/ticket/done/report/test_report.py) | Added | [1-166](../../../tests/model/module/ticket/done/report/test_report.py#L1) | +166 | −0 |
| [`tests/model/module/ticket/done/step/test_step.py`](../../../tests/model/module/ticket/done/step/test_step.py) | Added | [1-146](../../../tests/model/module/ticket/done/step/test_step.py#L1) | +146 | −0 |
| [`tests/model/module/ticket/done/test_enums.py`](../../../tests/model/module/ticket/done/test_enums.py) | Added | [1-24](../../../tests/model/module/ticket/done/test_enums.py#L1) | +24 | −0 |
| [`tests/model/module/ticket/done/verdict/test_verdict.py`](../../../tests/model/module/ticket/done/verdict/test_verdict.py) | Added | [1-181](../../../tests/model/module/ticket/done/verdict/test_verdict.py#L1) | +181 | −0 |
| [`tests/module/ticket/done/check/evidence/test_evidence.py`](../../../tests/module/ticket/done/check/evidence/test_evidence.py) | Added | [1-114](../../../tests/module/ticket/done/check/evidence/test_evidence.py#L1) | +114 | −0 |
| [`tests/module/ticket/done/check/fixed_pack_set.py`](../../../tests/module/ticket/done/check/fixed_pack_set.py) | Added | [1-19](../../../tests/module/ticket/done/check/fixed_pack_set.py#L1) | +19 | −0 |
| [`tests/module/ticket/done/check/gate/factory/test_factory.py`](../../../tests/module/ticket/done/check/gate/factory/test_factory.py) | Added | [1-36](../../../tests/module/ticket/done/check/gate/factory/test_factory.py#L1) | +36 | −0 |
| [`tests/module/ticket/done/check/gate/helpers.py`](../../../tests/module/ticket/done/check/gate/helpers.py) | Added | [1-72](../../../tests/module/ticket/done/check/gate/helpers.py#L1) | +72 | −0 |
| [`tests/module/ticket/done/check/gate/test_gate.py`](../../../tests/module/ticket/done/check/gate/test_gate.py) | Added | [1-197](../../../tests/module/ticket/done/check/gate/test_gate.py#L1) | +197 | −0 |
| [`tests/module/ticket/done/check/helpers.py`](../../../tests/module/ticket/done/check/helpers.py) | Added | [1-126](../../../tests/module/ticket/done/check/helpers.py#L1) | +126 | −0 |
| [`tests/module/ticket/done/check/output/test_output.py`](../../../tests/module/ticket/done/check/output/test_output.py) | Added | [1-201](../../../tests/module/ticket/done/check/output/test_output.py#L1) | +201 | −0 |
| [`tests/module/ticket/done/check/project/helpers.py`](../../../tests/module/ticket/done/check/project/helpers.py) | Added | [1-255](../../../tests/module/ticket/done/check/project/helpers.py#L1) | +255 | −0 |
| [`tests/module/ticket/done/check/project/test_python.py`](../../../tests/module/ticket/done/check/project/test_python.py) | Added | [1-58](../../../tests/module/ticket/done/check/project/test_python.py#L1) | +58 | −0 |
| [`tests/module/ticket/done/check/project/test_typescript.py`](../../../tests/module/ticket/done/check/project/test_typescript.py) | Added | [1-58](../../../tests/module/ticket/done/check/project/test_typescript.py#L1) | +58 | −0 |
| [`tests/module/ticket/done/check/selection/test_selection.py`](../../../tests/module/ticket/done/check/selection/test_selection.py) | Added | [1-126](../../../tests/module/ticket/done/check/selection/test_selection.py#L1) | +126 | −0 |
| [`tests/module/ticket/done/check/slot/test_slot.py`](../../../tests/module/ticket/done/check/slot/test_slot.py) | Added | [1-117](../../../tests/module/ticket/done/check/slot/test_slot.py#L1) | +117 | −0 |
| [`tests/module/ticket/done/check/stand_in_pack.py`](../../../tests/module/ticket/done/check/stand_in_pack.py) | Added | [1-66](../../../tests/module/ticket/done/check/stand_in_pack.py#L1) | +66 | −0 |
| [`tests/module/ticket/done/check/test_check.py`](../../../tests/module/ticket/done/check/test_check.py) | Added | [1-227](../../../tests/module/ticket/done/check/test_check.py#L1) | +227 | −0 |
| [`tests/module/ticket/done/check/test_refusal.py`](../../../tests/module/ticket/done/check/test_refusal.py) | Added | [1-76](../../../tests/module/ticket/done/check/test_refusal.py#L1) | +76 | −0 |
| [`tests/module/ticket/done/check/tree/conftest.py`](../../../tests/module/ticket/done/check/tree/conftest.py) | Added | [1-28](../../../tests/module/ticket/done/check/tree/conftest.py#L1) | +28 | −0 |
| [`tests/module/ticket/done/check/tree/test_tree.py`](../../../tests/module/ticket/done/check/tree/test_tree.py) | Added | [1-201](../../../tests/module/ticket/done/check/tree/test_tree.py#L1) | +201 | −0 |
| **67 files** | | | **+381035** | **−351833** |
<!-- /changes -->

- [`src/hscaffold/model/module/ticket/done/`](../../../src/hscaffold/model/module/ticket/done/enums.py): the five Pydantic models of the check, each in its folder with its exceptions: `DoneFailure` ([`failure.py`](../../../src/hscaffold/model/module/ticket/done/failure/failure.py)), `DoneStep` ([`step.py`](../../../src/hscaffold/model/module/ticket/done/step/step.py)), `DoneVerdict` ([`verdict.py`](../../../src/hscaffold/model/module/ticket/done/verdict/verdict.py)), `DoneReport` ([`report.py`](../../../src/hscaffold/model/module/ticket/done/report/report.py)) and the status enum ([`enums.py`](../../../src/hscaffold/model/module/ticket/done/enums.py)). They give the language of the flow: a failure needs a file when it has a line, a verdict follows its exit code.
- [`src/hscaffold/module/ticket/done/check/check.py`](../../../src/hscaffold/module/ticket/done/check/check.py): the flow `DoneCheck` that orders the steps above.
- [`tree/tree.py`](../../../src/hscaffold/module/ticket/done/check/tree/tree.py), [`selection/selection.py`](../../../src/hscaffold/module/ticket/done/check/selection/selection.py), [`gate/gate.py`](../../../src/hscaffold/module/ticket/done/check/gate/gate.py) and [`gate/factory/factory.py`](../../../src/hscaffold/module/ticket/done/check/gate/factory/factory.py), [`slot/slot.py`](../../../src/hscaffold/module/ticket/done/check/slot/slot.py), [`evidence/evidence.py`](../../../src/hscaffold/module/ticket/done/check/evidence/evidence.py), [`output/output.py`](../../../src/hscaffold/module/ticket/done/check/output/output.py): one class per file, as AGENT.md asks, each doing one stage of the list above.
- [`tests/model/module/ticket/done/`](../../../tests/model/module/ticket/done/test_enums.py) and [`tests/module/ticket/done/check/`](../../../tests/module/ticket/done/check/test_check.py): tests written first, using real Git repositories with a bare origin, real subprocesses and a stand-in pack ([`stand_in_pack.py`](../../../tests/module/ticket/done/check/stand_in_pack.py)). The two generated-project tests ([`test_python.py`](../../../tests/module/ticket/done/check/project/test_python.py), [`test_typescript.py`](../../../tests/module/ticket/done/check/project/test_typescript.py)) build a real project, plant a lint error and check the file and line.
- [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml), line [`221`](../../../.github/workflows/ci.yml#L221): the TypeScript done-check test joins the single-process generated-projects step of the `typescript-pack` job. [`.github/workflows/README.md`](../../../.github/workflows/README.md) says so.
- [`src/hscaffold/model/module/ticket/README.md`](../../../src/hscaffold/model/module/ticket/README.md), [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) and [`tests/README.md`](../../../tests/README.md): the READMEs of the folders changed (TKT-29), with the graphs redrawn in the `.graphify/graph.svg` files.
- [`docs/tickets/T5.08/`](.): the ticket's own documents and evidence.

## 🧪 How to test it

```bash
uv run pytest tests/model/module/ticket/done tests/module/ticket/done -n 2
HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/module/ticket/done/check/project/test_typescript.py -p no:xdist
uv run pytest tests/convention -n 2
```

The first runs the models, the tree, the gate and the end-to-end checks; the second builds a real TypeScript project; the third checks the repository's rules.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 15,399 passed, 21 skipped on Linux.
- [pytest, TypeScript project](tests-evidences/pytest-typescript.txt): 2 passed.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): clean.
- [onto develop](tests-evidences/onto-develop.txt): the ticket's files merge onto `origin/develop`.
- [verdict](tests-evidences/verdict.json), [ticket refs](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt) and [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): the check's verdict and the plan checks.

## 🧐 Assumptions accepted

- The fix rounds, the document checks of UC-F5-05 step 5 and the `hscaffold ticket check` command are left to later tickets: the roadmap row does not deliver them, and the README says they are not built.
- The pack interface of I-T02-01 is used as written. `PythonPack.checks` returns nothing yet, so the selection falls back on the toolchain's lint, typecheck and test commands, and the stand-in pack is used only in tests.
- Three systems means Windows, macOS and Linux, as UC-F5-05 acceptance criterion 7 states.
- No non-functional page gives this ticket a measure, so none is listed.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/ticket/done/check/check.py`](../../../src/hscaffold/module/ticket/done/check/check.py#L86-L94), [`tests/module/ticket/done/check/test_check.py`](../../../tests/module/ticket/done/check/test_check.py) | Lines 86-94 write no evidence for the merge verdict on a conflict, against the brief of K19, because `test_a_conflict_writes_no_pack_evidence` asserts an empty folder. After an earlier passing round, the old `onto-the-development-branch.txt`, which says that the files merge, and the old pack files stay beside a failed verdict. Write the merge evidence with the conflicting files, make the test assert only that there is no pack evidence, and remove or mark the evidence of checks that did not run in this round. |
| [`src/hscaffold/model/module/ticket/done/verdict/exception/done_verdict_exceptions.py`](../../../src/hscaffold/model/module/ticket/done/verdict/exception/done_verdict_exceptions.py#L35) | `SEDoneVerdictReasonMissing` (line 35) and `SEDoneVerdictStatusMismatch` (line 39) both read "Exception raised when InvalidExitCode." Say that a not-applicable verdict has no reason, and that the status contradicts the exit code. |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md), [`src/hscaffold/module/README.md`](../../../src/hscaffold/module/README.md), [`src/hscaffold/README.md`](../../../src/hscaffold/README.md) | The status callout of `module/ticket/README.md` still lists the done check among what comes in later tickets, while the same page now describes it as built. Its flowchart removes the tree after the event, but the code removes it before. The README of `module/` (line 46 and the tree at line 171) does not name `DoneCheck`. Say that the done check is built as a flow and that no command reaches it yet. T5.28 edits the same README, so this can be done once both are merged. |
| [`src/hscaffold/module/ticket/done/check/gate/gate.py`](../../../src/hscaffold/module/ticket/done/check/gate/gate.py), [`src/hscaffold/module/ticket/done/check/evidence/evidence.py`](../../../src/hscaffold/module/ticket/done/check/evidence/evidence.py), [`src/hscaffold/model/module/ticket/done/verdict/verdict.py`](../../../src/hscaffold/model/module/ticket/done/verdict/verdict.py) | `DoneVerdict.evidence` is documented as the name of the evidence file, but it holds the step name, with no suffix and not in kebab case. A step in a working folder such as `apps/My_App` has an evidence value that differs from its file's stem. Store the name of the path that `EvidenceFile.write` returns, and adapt the tests. |
| [`src/hscaffold/engine/orchestrator/run/command/command.py`](../../../src/hscaffold/engine/orchestrator/run/command/command.py) | On a timeout only the started process is killed. For `uv run pytest` or `pnpm run test`, the real tool is a child that can outlive the run and, on Windows, hold files of the tree being removed. The approved plan leaves this to a change of `FixedCommand` (T5.01): record it as work to do, as it applies to every real check here. |
| [`src/hscaffold/module/ticket/done/check/selection/selection.py`](../../../src/hscaffold/module/ticket/done/check/selection/selection.py), [`tests/module/ticket/done/check/selection/test_selection.py`](../../../tests/module/ticket/done/check/selection/test_selection.py) | The fallback looks only at the pack's source extensions, so a Python ticket that changes only [`pyproject.toml`](../../../pyproject.toml) or [`uv.lock`](../../../uv.lock) runs no check and passes as not applicable, while the TypeScript pack does count its configuration files. This follows the approved plan. Close it when `PythonPack` declares its own checks. |
| [`src/hscaffold/module/ticket/done/check/check.py`](../../../src/hscaffold/module/ticket/done/check/check.py), [`src/hscaffold/module/ticket/done/check/tree/tree.py`](../../../src/hscaffold/module/ticket/done/check/tree/tree.py) | The tree has one fixed path per ticket and `build` removes whatever is there, so a second check of the same ticket started while a first one runs deletes the first one's tree. Hold a lock per ticket, or have the run of T5.07 guarantee a single check at a time. |
| [`docs/tickets/T5.08/tests-evidences/pytest-typescript.txt`](tests-evidences/pytest-typescript.txt) | The file holds only "2 passed in 6.20s": neither the command, nor `HSCAFFOLD_NODE_PROJECTS=1`, nor the test names. Two passes with no skip match the two tests of `test_typescript.py`, so it is accepted. At the next run, keep the command line and use `-v`, so that the file proves by itself what ran. |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | The Failures paragraph and step 6 do not say two things the fixes added: the failures are read from the cleaned, masked text (`EvidenceFile.clean`), and a reported line below 1 keeps the file and gives no line. Nothing in the README is false, so add one sentence for each. |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md#L155) | Line 155, the sentence on the generated projects, is far longer than 120 characters. Wrap it like the lines around it. |
| [`tests/module/ticket/done/check/evidence/test_evidence.py`](../../../tests/module/ticket/done/check/evidence/test_evidence.py) | `EvidenceFile.clean` is now public but is tested only through `write` and the gate. Add one direct test: a text with ANSI codes inside a registered secret comes back plain and masked. |
