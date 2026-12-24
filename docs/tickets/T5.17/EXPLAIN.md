# 🎫 T5.17: Provider neutrality checked on every adapter

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The engine can now tell whether a workflow pack or a text of an agent pack names a provider, an AI coding tool or a model, and refuses it with the pack, the line and the word.
- The packs the engine ships (`default`, `quick`, `thorough`) pass that check.
- A pack run that is given an AI coding tool's adapter reports what the tool lacks, and does not start when the pack needs a headless mode the tool has not got.
- A contract suite renders the agents' files of every registered adapter and runs the shipped packs on each adapter through a stand-in executable.
- The command `hscaffold workflow check` does not exist yet: T5.19 builds it and will call the check. A run given no adapter behaves as before.

## 🏗️ How it works

**The neutrality check** (not part of a run):

1. **Read the pack:** `check()` reads and validates the pack with the existing reader, then checks its text, in [`src/hscaffold/engine/orchestrator/pack/check/check.py:180-200`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L180-L200).
2. **Take the text:** for a folder of packs it is the file itself; for a shipped pack it is the YAML dump of its entry of `app.yaml`, in [`src/hscaffold/engine/orchestrator/pack/check/check.py:158-178`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L158-L178).
3. **Collect the words:** the vendor words that [`src/hscaffold/extension/registry/source/manifest/manifest.py:142-151`](../../../src/hscaffold/extension/registry/source/manifest/manifest.py#L142-L151) gives, plus every provider id, model name and tier model of the provider catalogues, in lower case, without the placeholder `default`, in [`src/hscaffold/engine/orchestrator/pack/check/check.py:82-96`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L82-L96).
4. **Match them:** one whole-word, case-insensitive pattern, longest word first, applied line by line; each match becomes a `PackWordFinding`, in [`src/hscaffold/engine/orchestrator/pack/check/check.py:111-123`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L111-L123).
5. **Refuse at the first one:** an `ERROR` log with the pack and the line (not the word), then `SEWorkflowPackCheckNotNeutral` naming pack, word and line, in [`src/hscaffold/engine/orchestrator/pack/check/check.py:136-143`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L136-L143).
6. **Check every pack:** `check_all()` checks each available pack and stops at the first refusal, in [`src/hscaffold/engine/orchestrator/pack/check/check.py:216-220`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L216-L220).

**The capability check** (part of a run that has an adapter):

7. **Build the run:** the factory passes its optional adapter to each run it creates, in [`src/hscaffold/engine/orchestrator/pack/run/factory/factory.py:59`](../../../src/hscaffold/engine/orchestrator/pack/run/factory/factory.py#L59).
8. **Initialise:** the run first checks that every step kind has a performer, as before, then, only with an adapter, asks `PackCapabilityCheck`, in [`src/hscaffold/engine/orchestrator/pack/run/run.py:65-75`](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L65-L75).
9. **List the needs:** each capability the steps name, once, in order of first appearance, in [`src/hscaffold/engine/orchestrator/pack/check/capability/capability.py:51-53`](../../../src/hscaffold/engine/orchestrator/pack/check/capability/capability.py#L51-L53).
10. **List the lacks:** each needed capability that is not in the adapter's `CAPABILITIES`, with the adapter's own lack when it lists one, otherwise a fixed replacement and message, each logged at `WARNING`, in [`src/hscaffold/engine/orchestrator/pack/check/capability/capability.py:65-81`](../../../src/hscaffold/engine/orchestrator/pack/check/capability/capability.py#L65-L81).
11. **Stop without headless:** a headless lack raises `SEWorkflowPackCheckHeadlessMissing`; other lacks are returned and kept in `run.lacks`, in [`src/hscaffold/engine/orchestrator/pack/check/capability/capability.py:95-103`](../../../src/hscaffold/engine/orchestrator/pack/check/capability/capability.py#L95-L103).
12. **Run:** the steps are then performed in order, unchanged, in [`src/hscaffold/engine/orchestrator/pack/run/run.py:79-83`](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L79-L83).

```mermaid
flowchart LR
    F[WorkflowPackFile] --> C[WorkflowPackCheck]
    W[vendor words and provider catalogues] --> C
    C --> N[PackWordFinding or refusal]
    R[WorkflowPackRun] -->|adapter given| P[PackCapabilityCheck]
    A[AiToolAdapter] --> P
    P --> L[lacks, or refusal without headless]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md) | Modified | [30-31](../../../src/hscaffold/engine/orchestrator/README.md#L30), [70](../../../src/hscaffold/engine/orchestrator/README.md#L70), [296](../../../src/hscaffold/engine/orchestrator/README.md#L296), [298](../../../src/hscaffold/engine/orchestrator/README.md#L298), [331-348](../../../src/hscaffold/engine/orchestrator/README.md#L331), [580](../../../src/hscaffold/engine/orchestrator/README.md#L580), [615-618](../../../src/hscaffold/engine/orchestrator/README.md#L615), [767-769](../../../src/hscaffold/engine/orchestrator/README.md#L767) | +31 | −0 |
| [`src/hscaffold/engine/orchestrator/pack/check/__init__.py`](../../../src/hscaffold/engine/orchestrator/pack/check/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/engine/orchestrator/pack/check/capability/__init__.py`](../../../src/hscaffold/engine/orchestrator/pack/check/capability/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/engine/orchestrator/pack/check/capability/capability.py`](../../../src/hscaffold/engine/orchestrator/pack/check/capability/capability.py) | Added | [1-103](../../../src/hscaffold/engine/orchestrator/pack/check/capability/capability.py#L1) | +103 | −0 |
| [`src/hscaffold/engine/orchestrator/pack/check/check.py`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py) | Added | [1-220](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L1) | +220 | −0 |
| [`src/hscaffold/engine/orchestrator/pack/check/exception/__init__.py`](../../../src/hscaffold/engine/orchestrator/pack/check/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/engine/orchestrator/pack/check/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/engine/orchestrator/pack/check/exception/workflow_pack_check_errors.py`](../../../src/hscaffold/engine/orchestrator/pack/check/exception/workflow_pack_check_errors.py) | Added | [1-16](../../../src/hscaffold/engine/orchestrator/pack/check/exception/workflow_pack_check_errors.py#L1) | +16 | −0 |
| [`src/hscaffold/engine/orchestrator/pack/run/factory/factory.py`](../../../src/hscaffold/engine/orchestrator/pack/run/factory/factory.py) | Modified | [11](../../../src/hscaffold/engine/orchestrator/pack/run/factory/factory.py#L11), [22](../../../src/hscaffold/engine/orchestrator/pack/run/factory/factory.py#L22), [27-31](../../../src/hscaffold/engine/orchestrator/pack/run/factory/factory.py#L27), [38-39](../../../src/hscaffold/engine/orchestrator/pack/run/factory/factory.py#L38), [45](../../../src/hscaffold/engine/orchestrator/pack/run/factory/factory.py#L45), [59](../../../src/hscaffold/engine/orchestrator/pack/run/factory/factory.py#L59) | +11 | −2 |
| [`src/hscaffold/engine/orchestrator/pack/run/run.py`](../../../src/hscaffold/engine/orchestrator/pack/run/run.py) | Modified | [9](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L9), [12](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L12), [15](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L15), [24-25](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L24), [31-35](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L31), [42-43](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L42), [49-50](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L49), [59](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L59), [63](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L63), [73-75](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L73) | +19 | −2 |
| [`src/hscaffold/model/engine/orchestrator/pack/README.md`](../../../src/hscaffold/model/engine/orchestrator/pack/README.md) | Modified | [23-24](../../../src/hscaffold/model/engine/orchestrator/pack/README.md#L23), [59-60](../../../src/hscaffold/model/engine/orchestrator/pack/README.md#L59), [106-110](../../../src/hscaffold/model/engine/orchestrator/pack/README.md#L106), [161-166](../../../src/hscaffold/model/engine/orchestrator/pack/README.md#L161), [182-186](../../../src/hscaffold/model/engine/orchestrator/pack/README.md#L182), [217-218](../../../src/hscaffold/model/engine/orchestrator/pack/README.md#L217) | +22 | −1 |
| [`src/hscaffold/model/engine/orchestrator/pack/finding/__init__.py`](../../../src/hscaffold/model/engine/orchestrator/pack/finding/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/engine/orchestrator/pack/finding/exception/__init__.py`](../../../src/hscaffold/model/engine/orchestrator/pack/finding/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/engine/orchestrator/pack/finding/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/engine/orchestrator/pack/finding/exception/pack_word_finding_exceptions.py`](../../../src/hscaffold/model/engine/orchestrator/pack/finding/exception/pack_word_finding_exceptions.py) | Added | [1-20](../../../src/hscaffold/model/engine/orchestrator/pack/finding/exception/pack_word_finding_exceptions.py#L1) | +20 | −0 |
| [`src/hscaffold/model/engine/orchestrator/pack/finding/finding.py`](../../../src/hscaffold/model/engine/orchestrator/pack/finding/finding.py) | Added | [1-87](../../../src/hscaffold/model/engine/orchestrator/pack/finding/finding.py#L1) | +87 | −0 |
| [`tests/README.md`](../../../tests/README.md) | Modified | [15](../../../tests/README.md#L15), [51](../../../tests/README.md#L51), [176](../../../tests/README.md#L176) | +3 | −3 |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Modified | [41-42](../../../tests/contract/README.md#L41), [548-586](../../../tests/contract/README.md#L548), [848-856](../../../tests/contract/README.md#L848), [1084-1086](../../../tests/contract/README.md#L1084) | +53 | −0 |
| [`tests/contract/ai/pack/conftest.py`](../../../tests/contract/ai/pack/conftest.py) | Added | [1-68](../../../tests/contract/ai/pack/conftest.py#L1) | +68 | −0 |
| [`tests/contract/ai/pack/fake/performer.py`](../../../tests/contract/ai/pack/fake/performer.py) | Added | [1-57](../../../tests/contract/ai/pack/fake/performer.py#L1) | +57 | −0 |
| [`tests/contract/ai/pack/fake/tool.py`](../../../tests/contract/ai/pack/fake/tool.py) | Added | [1-70](../../../tests/contract/ai/pack/fake/tool.py#L1) | +70 | −0 |
| [`tests/contract/ai/pack/test_check.py`](../../../tests/contract/ai/pack/test_check.py) | Added | [1-50](../../../tests/contract/ai/pack/test_check.py#L1) | +50 | −0 |
| [`tests/contract/ai/pack/test_lack.py`](../../../tests/contract/ai/pack/test_lack.py) | Added | [1-71](../../../tests/contract/ai/pack/test_lack.py#L1) | +71 | −0 |
| [`tests/contract/ai/pack/test_rendering.py`](../../../tests/contract/ai/pack/test_rendering.py) | Added | [1-96](../../../tests/contract/ai/pack/test_rendering.py#L1) | +96 | −0 |
| [`tests/contract/ai/pack/test_run.py`](../../../tests/contract/ai/pack/test_run.py) | Added | [1-61](../../../tests/contract/ai/pack/test_run.py#L1) | +61 | −0 |
| [`tests/engine/orchestrator/pack/check/capability/test_capability.py`](../../../tests/engine/orchestrator/pack/check/capability/test_capability.py) | Added | [1-149](../../../tests/engine/orchestrator/pack/check/capability/test_capability.py#L1) | +149 | −0 |
| [`tests/engine/orchestrator/pack/check/exception/test_workflow_pack_check_errors.py`](../../../tests/engine/orchestrator/pack/check/exception/test_workflow_pack_check_errors.py) | Added | [1-51](../../../tests/engine/orchestrator/pack/check/exception/test_workflow_pack_check_errors.py#L1) | +51 | −0 |
| [`tests/engine/orchestrator/pack/check/test_check.py`](../../../tests/engine/orchestrator/pack/check/test_check.py) | Added | [1-211](../../../tests/engine/orchestrator/pack/check/test_check.py#L1) | +211 | −0 |
| [`tests/engine/orchestrator/pack/run/factory/test_factory.py`](../../../tests/engine/orchestrator/pack/run/factory/test_factory.py) | Modified | [8](../../../tests/engine/orchestrator/pack/run/factory/test_factory.py#L8), [57-77](../../../tests/engine/orchestrator/pack/run/factory/test_factory.py#L57) | +22 | −0 |
| [`tests/engine/orchestrator/pack/run/test_run.py`](../../../tests/engine/orchestrator/pack/run/test_run.py) | Modified | [4](../../../tests/engine/orchestrator/pack/run/test_run.py#L4), [9](../../../tests/engine/orchestrator/pack/run/test_run.py#L9), [12-15](../../../tests/engine/orchestrator/pack/run/test_run.py#L12), [18](../../../tests/engine/orchestrator/pack/run/test_run.py#L18), [35-36](../../../tests/engine/orchestrator/pack/run/test_run.py#L35), [44-51](../../../tests/engine/orchestrator/pack/run/test_run.py#L44), [125-193](../../../tests/engine/orchestrator/pack/run/test_run.py#L125) | +86 | −1 |
| [`tests/model/engine/orchestrator/pack/finding/test_finding.py`](../../../tests/model/engine/orchestrator/pack/finding/test_finding.py) | Added | [1-109](../../../tests/model/engine/orchestrator/pack/finding/test_finding.py#L1) | +109 | −0 |
| **29 files** | | | **+1714** | **−9** |
<!-- /changes -->

- [`src/hscaffold/engine/orchestrator/README.md`](../../../src/hscaffold/engine/orchestrator/README.md): documents the two checks, the new errors and the files ([`src/hscaffold/engine/orchestrator/README.md:30-31`](../../../src/hscaffold/engine/orchestrator/README.md#L30-L31), [`src/hscaffold/engine/orchestrator/README.md:331-348`](../../../src/hscaffold/engine/orchestrator/README.md#L331-L348), [`src/hscaffold/engine/orchestrator/README.md:580`](../../../src/hscaffold/engine/orchestrator/README.md#L580)); the flowchart draws `WorkflowPackCheck` as a side branch outside the run path ([`src/hscaffold/engine/orchestrator/README.md:296`](../../../src/hscaffold/engine/orchestrator/README.md#L296)).
- [`src/hscaffold/engine/orchestrator/pack/check/__init__.py`](../../../src/hscaffold/engine/orchestrator/pack/check/__init__.py), [`src/hscaffold/engine/orchestrator/pack/check/capability/__init__.py`](../../../src/hscaffold/engine/orchestrator/pack/check/capability/__init__.py): empty files that make the new folders packages.
- [`src/hscaffold/engine/orchestrator/pack/check/capability/capability.py`](../../../src/hscaffold/engine/orchestrator/pack/check/capability/capability.py): `PackCapabilityCheck` with `needs` ([`src/hscaffold/engine/orchestrator/pack/check/capability/capability.py:42-53`](../../../src/hscaffold/engine/orchestrator/pack/check/capability/capability.py#L42-L53)), `lacks` ([`src/hscaffold/engine/orchestrator/pack/check/capability/capability.py:55-81`](../../../src/hscaffold/engine/orchestrator/pack/check/capability/capability.py#L55-L81)) and `ensure_startable` ([`src/hscaffold/engine/orchestrator/pack/check/capability/capability.py:83-103`](../../../src/hscaffold/engine/orchestrator/pack/check/capability/capability.py#L83-L103)).
- [`src/hscaffold/engine/orchestrator/pack/check/check.py`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py): `WorkflowPackCheck` ([`src/hscaffold/engine/orchestrator/pack/check/check.py:26-66`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L26-L66)), its words, findings and refusal ([`src/hscaffold/engine/orchestrator/pack/check/check.py:72-143`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L72-L143)), the text of a pack and the checks of one or all packs ([`src/hscaffold/engine/orchestrator/pack/check/check.py:145-220`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py#L145-L220)).
- [`src/hscaffold/engine/orchestrator/pack/check/exception/__init__.py`](../../../src/hscaffold/engine/orchestrator/pack/check/exception/__init__.py), [`src/hscaffold/engine/orchestrator/pack/check/exception/workflow_pack_check_errors.py`](../../../src/hscaffold/engine/orchestrator/pack/check/exception/workflow_pack_check_errors.py): the new family `SEWorkflowPackCheckError` with its two errors ([`src/hscaffold/engine/orchestrator/pack/check/exception/workflow_pack_check_errors.py:7-16`](../../../src/hscaffold/engine/orchestrator/pack/check/exception/workflow_pack_check_errors.py#L7-L16)), under the existing `SEWorkflowPackError`.
- [`src/hscaffold/engine/orchestrator/pack/run/factory/factory.py`](../../../src/hscaffold/engine/orchestrator/pack/run/factory/factory.py): an optional `adapter`, kept and passed to each run ([`src/hscaffold/engine/orchestrator/pack/run/factory/factory.py:30`](../../../src/hscaffold/engine/orchestrator/pack/run/factory/factory.py#L30), [`src/hscaffold/engine/orchestrator/pack/run/factory/factory.py:59`](../../../src/hscaffold/engine/orchestrator/pack/run/factory/factory.py#L59)).
- [`src/hscaffold/engine/orchestrator/pack/run/run.py`](../../../src/hscaffold/engine/orchestrator/pack/run/run.py): an optional `adapter` and the list `lacks` ([`src/hscaffold/engine/orchestrator/pack/run/run.py:49-50`](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L49-L50)), and the capability check in `initialize` ([`src/hscaffold/engine/orchestrator/pack/run/run.py:73-75`](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L73-L75)).
- [`src/hscaffold/model/engine/orchestrator/pack/README.md`](../../../src/hscaffold/model/engine/orchestrator/pack/README.md): documents the finding model ([`src/hscaffold/model/engine/orchestrator/pack/README.md:161-166`](../../../src/hscaffold/model/engine/orchestrator/pack/README.md#L161-L166)).
- [`src/hscaffold/model/engine/orchestrator/pack/finding/__init__.py`](../../../src/hscaffold/model/engine/orchestrator/pack/finding/__init__.py), [`src/hscaffold/model/engine/orchestrator/pack/finding/exception/__init__.py`](../../../src/hscaffold/model/engine/orchestrator/pack/finding/exception/__init__.py), [`src/hscaffold/model/engine/orchestrator/pack/finding/exception/pack_word_finding_exceptions.py`](../../../src/hscaffold/model/engine/orchestrator/pack/finding/exception/pack_word_finding_exceptions.py), [`src/hscaffold/model/engine/orchestrator/pack/finding/finding.py`](../../../src/hscaffold/model/engine/orchestrator/pack/finding/finding.py): the frozen model `PackWordFinding` (pack, line, word, [`src/hscaffold/model/engine/orchestrator/pack/finding/finding.py:28-34`](../../../src/hscaffold/model/engine/orchestrator/pack/finding/finding.py#L28-L34)), its validators ([`src/hscaffold/model/engine/orchestrator/pack/finding/finding.py:36-87`](../../../src/hscaffold/model/engine/orchestrator/pack/finding/finding.py#L36-L87)) and its exceptions ([`src/hscaffold/model/engine/orchestrator/pack/finding/exception/pack_word_finding_exceptions.py:7-20`](../../../src/hscaffold/model/engine/orchestrator/pack/finding/exception/pack_word_finding_exceptions.py#L7-L20)).
- [`tests/README.md`](../../../tests/README.md), [`tests/contract/README.md`](../../../tests/contract/README.md): describe the pack suite ([`tests/contract/README.md:548-586`](../../../tests/contract/README.md#L548-L586)).
- [`tests/contract/ai/pack/conftest.py`](../../../tests/contract/ai/pack/conftest.py): the fixtures of the suite; one stand-in launcher per adapter ([`tests/contract/ai/pack/conftest.py:41-68`](../../../tests/contract/ai/pack/conftest.py#L41-L68)).
- [`tests/contract/ai/pack/fake/performer.py`](../../../tests/contract/ai/pack/fake/performer.py), [`tests/contract/ai/pack/fake/tool.py`](../../../tests/contract/ai/pack/fake/tool.py): the step performer that runs agent steps through an adapter, and the stand-in executable that answers five tools.
- [`tests/contract/ai/pack/test_check.py`](../../../tests/contract/ai/pack/test_check.py), [`tests/contract/ai/pack/test_rendering.py`](../../../tests/contract/ai/pack/test_rendering.py): the shipped packs pass, a pack naming a word is refused with its line, and no adapter's agent files name a vendor word or a tool name ([`tests/contract/ai/pack/test_rendering.py:65-96`](../../../tests/contract/ai/pack/test_rendering.py#L65-L96)).
- [`tests/contract/ai/pack/test_run.py`](../../../tests/contract/ai/pack/test_run.py), [`tests/contract/ai/pack/test_lack.py`](../../../tests/contract/ai/pack/test_lack.py): the three packs give the same results on every headless adapter ([`tests/contract/ai/pack/test_run.py:25-61`](../../../tests/contract/ai/pack/test_run.py#L25-L61)), and the lacks are exactly the missing capabilities ([`tests/contract/ai/pack/test_lack.py:43-71`](../../../tests/contract/ai/pack/test_lack.py#L43-L71)).
- [`tests/engine/orchestrator/pack/check/capability/test_capability.py`](../../../tests/engine/orchestrator/pack/check/capability/test_capability.py), [`tests/engine/orchestrator/pack/check/exception/test_workflow_pack_check_errors.py`](../../../tests/engine/orchestrator/pack/check/exception/test_workflow_pack_check_errors.py), [`tests/engine/orchestrator/pack/check/test_check.py`](../../../tests/engine/orchestrator/pack/check/test_check.py): unit tests of the capability check, the errors and the neutrality check.
- [`tests/engine/orchestrator/pack/run/factory/test_factory.py`](../../../tests/engine/orchestrator/pack/run/factory/test_factory.py), [`tests/engine/orchestrator/pack/run/test_run.py`](../../../tests/engine/orchestrator/pack/run/test_run.py): new tests for the optional adapter; the earlier tests are left as they were ([`tests/engine/orchestrator/pack/run/factory/test_factory.py:57-77`](../../../tests/engine/orchestrator/pack/run/factory/test_factory.py#L57-L77), [`tests/engine/orchestrator/pack/run/test_run.py:125-193`](../../../tests/engine/orchestrator/pack/run/test_run.py#L125-L193)).
- [`tests/model/engine/orchestrator/pack/finding/test_finding.py`](../../../tests/model/engine/orchestrator/pack/finding/test_finding.py): the model tests of `PackWordFinding`.

## 🧪 How to test it

```bash
uv run pytest tests/contract/ai/pack -n 2
uv run pytest tests/engine/orchestrator/pack -n 2
uv run pytest tests/model/engine/orchestrator/pack/finding
```

The first runs the pack suite on every registered adapter, the second the unit tests of the checks and the run, the third the tests of the finding model.

## 🧾 Evidence

- [Overall verdict](tests-evidences/verdict.json): passed.
- [Merge onto develop](tests-evidences/onto-develop.txt): the checks ran on a commit that holds `origin/develop`.
- [ruff check](tests-evidences/ruff-check.txt): passed.
- [ruff format](tests-evidences/ruff-format.txt): 25 files already formatted.
- [mypy](tests-evidences/mypy.txt): no issues in 5740 source files.
- [pytest](tests-evidences/pytest.txt): 37262 passed, 58 skipped.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.
- [Planner's facts](tests-evidences/planner-facts.md): the facts gathered for the plan.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/engine/orchestrator/pack/check/check.py`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py) | Say so in the Notes of `text_of()`, or map the finding back to the entry's line in `app.yaml`. This does not affect today's shipped packs, which pass. Owning task: K10. |
| [`src/hscaffold/engine/orchestrator/pack/check/check.py`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py) | Read the words once per check, for example lazily into an attribute, and reuse the compiled pattern. Owning task: K10. |
| [`src/hscaffold/engine/orchestrator/pack/check/check.py`](../../../src/hscaffold/engine/orchestrator/pack/check/check.py) | Prefer a scanner rule that skips the attribute name in front of `(Type):` over a docstring form that departs from the convention. Recorded for the person, since the repository already uses this form elsewhere. Owning task: K10. |
| [`tests/contract/README.md`](../../../tests/contract/README.md) | Name every registered adapter, or write 'each registered adapter'. Owning task: K14. |
| [`tests/contract/ai/pack/test_check.py`](../../../tests/contract/ai/pack/test_check.py), [`tests/engine/orchestrator/pack/check/test_check.py`](../../../tests/engine/orchestrator/pack/check/test_check.py) | Add one case that calls `ensure_text` on an agent-file text holding a tool's own name and checks the cause. Owning tasks: K07 and K03. |
