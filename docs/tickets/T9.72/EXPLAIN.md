# 🎫 T9.72: The push run reuses the passing verdict of the ticket's own tree

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- After the person's push approval, the done check can reuse the last passing verdict, even when the base branch has moved, provided the project's CI runs the whole suite on the merge.
- On such a reuse the push run still checks the merge onto the base branch, each language pack's convention suite and the ticket's documents.
- A change to one of the ticket's own files or to the checks' own code, or no readable passing verdict, runs every check again.
- A reused verdict says from which run it comes and onto which commit of the base branch the merge was checked.
- Outside the push run, a verdict is reused only when the starting commit is also unchanged.

## 🏗️ How it works

1. **The finish asks for the push run:** when an own file changed, `TicketFinish` builds a `DoneCheck` with a `MergePipeline` on its Git host and calls it with `push=True`, in [`src/hscaffold/module/ticket/finish/finish.py:192-194`](../../../src/hscaffold/module/ticket/finish/finish.py#L192-L194).
2. **The tree and the two fingerprints:** the clean tree is built, then the checks' own code is hashed, and the ticket's code files only when the tree has no conflict, in [`src/hscaffold/module/ticket/done/check/check.py:483-488`](../../../src/hscaffold/module/ticket/done/check/check.py#L483-L488).
3. **The checks' own code:** the engine's version, each pack's ID, interface version, toolchain and commands, and a digest of the harness file, the overrides folder and the packs' configuration files are hashed as one JSON array, in [`src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py:121-144`](../../../src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py#L121-L144).
4. **Is the last verdict usable:** it must exist, be readable, have passed, hold the same code digest, file list and suite digest, and name its run, in [`src/hscaffold/module/ticket/done/check/check.py:197-225`](../../../src/hscaffold/module/ticket/done/check/check.py#L197-L225).
5. **Does the base branch allow it:** the same starting commit is enough. A moved one is accepted only on the push run and only when `MergePipeline.covers` says yes, in [`src/hscaffold/module/ticket/done/check/check.py:243-248`](../../../src/hscaffold/module/ticket/done/check/check.py#L243-L248).
6. **Does CI run the whole suite:** the host must not be plain Git nor degrade its pipeline files, a reader must exist for it, every CI file must be readable, and each selected pack's test command must appear in a job, in [`src/hscaffold/module/ticket/push/pipeline/pipeline.py:141-156`](../../../src/hscaffold/module/ticket/push/pipeline/pipeline.py#L141-L156). Any doubt means no.
7. **What still runs:** on a reuse, the push run keeps only the convention steps and any other reusing run keeps no step, in [`src/hscaffold/module/ticket/done/check/check.py:492-498`](../../../src/hscaffold/module/ticket/done/check/check.py#L492-L498). The convention step is the pack's test command followed by the suite folder, after the install steps, in [`src/hscaffold/module/ticket/done/check/convention/convention.py:59-74`](../../../src/hscaffold/module/ticket/done/check/convention/convention.py#L59-L74).
8. **Documents:** they are checked again on every run, in [`src/hscaffold/module/ticket/done/check/check.py:501-503`](../../../src/hscaffold/module/ticket/done/check/check.py#L501-L503).
9. **The record is written:** a full run records its suite digest and run ID. A reused run keeps the previous checks, replaces those it ran again, and names the original full run and the merge commit in `reuse`, in [`src/hscaffold/module/ticket/done/check/check.py:296-329`](../../../src/hscaffold/module/ticket/done/check/check.py#L296-L329).
10. **The event and the report:** the event in the ticket's progress page gets the source run and merge commit appended, in [`src/hscaffold/module/ticket/done/check/check.py:526-535`](../../../src/hscaffold/module/ticket/done/check/check.py#L526-L535), and the printed report names the run, in [`src/hscaffold/module/ticket/done/check/check.py:429-431`](../../../src/hscaffold/module/ticket/done/check/check.py#L429-L431).

```mermaid
flowchart TD
    F[TicketFinish: push=True] --> T[Clean tree and fingerprints]
    T --> R{Last verdict passed, same code, files and suite?}
    R -- no --> A[Merge and every check]
    R -- yes --> B{Same starting commit?}
    B -- yes --> Q[Reuse: merge, conventions, documents]
    B -- no --> C{CI runs the whole suite?}
    C -- yes --> Q
    C -- no --> A
    A --> V[Verdict file, event, report]
    Q --> V
```

## 🧱 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/technical/parity.md`](../../../docs/technical/parity.md) | Modified | [145-156](../../../docs/technical/parity.md#L145), [removed after 163](../../../docs/technical/parity.md#L163) | +12 | −3 |
| [`src/hscaffold/model/module/ticket/README.md`](../../../src/hscaffold/model/module/ticket/README.md) | Modified | [40-41](../../../src/hscaffold/model/module/ticket/README.md#L40), [90-91](../../../src/hscaffold/model/module/ticket/README.md#L90), [196-198](../../../src/hscaffold/model/module/ticket/README.md#L196), [242-249](../../../src/hscaffold/model/module/ticket/README.md#L242), [331-335](../../../src/hscaffold/model/module/ticket/README.md#L331), [370-371](../../../src/hscaffold/model/module/ticket/README.md#L370), [581-582](../../../src/hscaffold/model/module/ticket/README.md#L581) | +24 | −8 |
| [`src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py`](../../../src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py) | Modified | [10-12](../../../src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py#L10), [24-26](../../../src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py#L24) | +6 | −0 |
| [`src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py`](../../../src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py) | Modified | [30-41](../../../src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py#L30) | +12 | −0 |
| [`src/hscaffold/model/module/ticket/verdict/record/record.py`](../../../src/hscaffold/model/module/ticket/verdict/record/record.py) | Modified | [5](../../../src/hscaffold/model/module/ticket/verdict/record/record.py#L5), [19-21](../../../src/hscaffold/model/module/ticket/verdict/record/record.py#L19), [25](../../../src/hscaffold/model/module/ticket/verdict/record/record.py#L25), [45-47](../../../src/hscaffold/model/module/ticket/verdict/record/record.py#L45), [70-72](../../../src/hscaffold/model/module/ticket/verdict/record/record.py#L70), [223-296](../../../src/hscaffold/model/module/ticket/verdict/record/record.py#L223) | +85 | −1 |
| [`src/hscaffold/model/module/ticket/verdict/reuse/__init__.py`](../../../src/hscaffold/model/module/ticket/verdict/reuse/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/model/module/ticket/verdict/reuse/exception/__init__.py`](../../../src/hscaffold/model/module/ticket/verdict/reuse/exception/__init__.py) | Added | [1-13](../../../src/hscaffold/model/module/ticket/verdict/reuse/exception/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/model/module/ticket/verdict/reuse/exception/verdict_reuse_exceptions.py`](../../../src/hscaffold/model/module/ticket/verdict/reuse/exception/verdict_reuse_exceptions.py) | Added | [1-15](../../../src/hscaffold/model/module/ticket/verdict/reuse/exception/verdict_reuse_exceptions.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/ticket/verdict/reuse/reuse.py`](../../../src/hscaffold/model/module/ticket/verdict/reuse/reuse.py) | Added | [1-80](../../../src/hscaffold/model/module/ticket/verdict/reuse/reuse.py#L1) | +80 | −0 |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | Modified | [825-828](../../../src/hscaffold/module/ticket/README.md#L825), [832](../../../src/hscaffold/module/ticket/README.md#L832), [892-934](../../../src/hscaffold/module/ticket/README.md#L892), [939-940](../../../src/hscaffold/module/ticket/README.md#L939), [942-946](../../../src/hscaffold/module/ticket/README.md#L942), [948](../../../src/hscaffold/module/ticket/README.md#L948), [950](../../../src/hscaffold/module/ticket/README.md#L950), [1825-1826](../../../src/hscaffold/module/ticket/README.md#L1825), [1866](../../../src/hscaffold/module/ticket/README.md#L1866), [1876](../../../src/hscaffold/module/ticket/README.md#L1876), [1879-1881](../../../src/hscaffold/module/ticket/README.md#L1879) | +64 | −24 |
| [`src/hscaffold/module/ticket/done/check/check.py`](../../../src/hscaffold/module/ticket/done/check/check.py) | Modified | [4](../../../src/hscaffold/module/ticket/done/check/check.py#L4), [7](../../../src/hscaffold/module/ticket/done/check/check.py#L7), [13](../../../src/hscaffold/module/ticket/done/check/check.py#L13), [19](../../../src/hscaffold/module/ticket/done/check/check.py#L19), [21](../../../src/hscaffold/module/ticket/done/check/check.py#L21), [23](../../../src/hscaffold/module/ticket/done/check/check.py#L23), [34](../../../src/hscaffold/module/ticket/done/check/check.py#L34), [37](../../../src/hscaffold/module/ticket/done/check/check.py#L37), [51-52](../../../src/hscaffold/module/ticket/done/check/check.py#L51), [54-55](../../../src/hscaffold/module/ticket/done/check/check.py#L54), [61-67](../../../src/hscaffold/module/ticket/done/check/check.py#L61), [80-81](../../../src/hscaffold/module/ticket/done/check/check.py#L80), [88](../../../src/hscaffold/module/ticket/done/check/check.py#L88), [97](../../../src/hscaffold/module/ticket/done/check/check.py#L97), [102-103](../../../src/hscaffold/module/ticket/done/check/check.py#L102), [197-198](../../../src/hscaffold/module/ticket/done/check/check.py#L197), [204](../../../src/hscaffold/module/ticket/done/check/check.py#L204), [207-208](../../../src/hscaffold/module/ticket/done/check/check.py#L207), [218-219](../../../src/hscaffold/module/ticket/done/check/check.py#L218), [221-224](../../../src/hscaffold/module/ticket/done/check/check.py#L221) … and 17 more | +166 | −46 |
| [`src/hscaffold/module/ticket/done/check/convention/__init__.py`](../../../src/hscaffold/module/ticket/done/check/convention/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/done/check/convention/convention.py`](../../../src/hscaffold/module/ticket/done/check/convention/convention.py) | Added | [1-93](../../../src/hscaffold/module/ticket/done/check/convention/convention.py#L1) | +93 | −0 |
| [`src/hscaffold/module/ticket/finish/finish.py`](../../../src/hscaffold/module/ticket/finish/finish.py) | Modified | [33](../../../src/hscaffold/module/ticket/finish/finish.py#L33), [77-79](../../../src/hscaffold/module/ticket/finish/finish.py#L77), [176](../../../src/hscaffold/module/ticket/finish/finish.py#L176), [182-185](../../../src/hscaffold/module/ticket/finish/finish.py#L182), [192-194](../../../src/hscaffold/module/ticket/finish/finish.py#L192) | +12 | −3 |
| [`src/hscaffold/module/ticket/push/pipeline/__init__.py`](../../../src/hscaffold/module/ticket/push/pipeline/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/push/pipeline/pipeline.py`](../../../src/hscaffold/module/ticket/push/pipeline/pipeline.py) | Added | [1-156](../../../src/hscaffold/module/ticket/push/pipeline/pipeline.py#L1) | +156 | −0 |
| [`src/hscaffold/module/ticket/verdict/fingerprint/suite/__init__.py`](../../../src/hscaffold/module/ticket/verdict/fingerprint/suite/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py`](../../../src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py) | Added | [1-144](../../../src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py#L1) | +144 | −0 |
| [`src/hscaffold/module/ticket/verdict/record/record.py`](../../../src/hscaffold/module/ticket/verdict/record/record.py) | Modified | [111-112](../../../src/hscaffold/module/ticket/verdict/record/record.py#L111), [123-124](../../../src/hscaffold/module/ticket/verdict/record/record.py#L123), [127-131](../../../src/hscaffold/module/ticket/verdict/record/record.py#L127), [137-139](../../../src/hscaffold/module/ticket/verdict/record/record.py#L137), [147-148](../../../src/hscaffold/module/ticket/verdict/record/record.py#L147) | +14 | −2 |
| [`tests/model/module/ticket/verdict/record/test_record.py`](../../../tests/model/module/ticket/verdict/record/test_record.py) | Modified | [20-22](../../../tests/model/module/ticket/verdict/record/test_record.py#L20), [27](../../../tests/model/module/ticket/verdict/record/test_record.py#L27), [41-43](../../../tests/model/module/ticket/verdict/record/test_record.py#L41), [57-59](../../../tests/model/module/ticket/verdict/record/test_record.py#L57), [74-76](../../../tests/model/module/ticket/verdict/record/test_record.py#L74), [86-88](../../../tests/model/module/ticket/verdict/record/test_record.py#L86), [97-107](../../../tests/model/module/ticket/verdict/record/test_record.py#L97), [112-114](../../../tests/model/module/ticket/verdict/record/test_record.py#L112), [161-184](../../../tests/model/module/ticket/verdict/record/test_record.py#L161), [213-215](../../../tests/model/module/ticket/verdict/record/test_record.py#L213), [226-228](../../../tests/model/module/ticket/verdict/record/test_record.py#L226), [275-277](../../../tests/model/module/ticket/verdict/record/test_record.py#L275), [286-292](../../../tests/model/module/ticket/verdict/record/test_record.py#L286) | +70 | −1 |
| [`tests/model/module/ticket/verdict/reuse/test_reuse.py`](../../../tests/model/module/ticket/verdict/reuse/test_reuse.py) | Added | [1-110](../../../tests/model/module/ticket/verdict/reuse/test_reuse.py#L1) | +110 | −0 |
| [`tests/module/ticket/done/check/convention/test_convention.py`](../../../tests/module/ticket/done/check/convention/test_convention.py) | Added | [1-124](../../../tests/module/ticket/done/check/convention/test_convention.py#L1) | +124 | −0 |
| [`tests/module/ticket/done/check/push/helpers.py`](../../../tests/module/ticket/done/check/push/helpers.py) | Added | [1-112](../../../tests/module/ticket/done/check/push/helpers.py#L1) | +112 | −0 |
| [`tests/module/ticket/done/check/push/suite_pack.py`](../../../tests/module/ticket/done/check/push/suite_pack.py) | Added | [1-23](../../../tests/module/ticket/done/check/push/suite_pack.py#L1) | +23 | −0 |
| [`tests/module/ticket/done/check/push/test_pipeline.py`](../../../tests/module/ticket/done/check/push/test_pipeline.py) | Added | [1-87](../../../tests/module/ticket/done/check/push/test_pipeline.py#L1) | +87 | −0 |
| [`tests/module/ticket/done/check/push/test_rerun.py`](../../../tests/module/ticket/done/check/push/test_rerun.py) | Added | [1-118](../../../tests/module/ticket/done/check/push/test_rerun.py#L1) | +118 | −0 |
| [`tests/module/ticket/done/check/push/test_reuse.py`](../../../tests/module/ticket/done/check/push/test_reuse.py) | Added | [1-148](../../../tests/module/ticket/done/check/push/test_reuse.py#L1) | +148 | −0 |
| [`tests/module/ticket/done/check/reuse/test_reuse.py`](../../../tests/module/ticket/done/check/reuse/test_reuse.py) | Modified | [39-42](../../../tests/module/ticket/done/check/reuse/test_reuse.py#L39), [82-85](../../../tests/module/ticket/done/check/reuse/test_reuse.py#L82), [90](../../../tests/module/ticket/done/check/reuse/test_reuse.py#L90), [97-98](../../../tests/module/ticket/done/check/reuse/test_reuse.py#L97), [226-231](../../../tests/module/ticket/done/check/reuse/test_reuse.py#L226) | +17 | −2 |
| [`tests/module/ticket/finish/finish/check/test_reuse.py`](../../../tests/module/ticket/finish/finish/check/test_reuse.py) | Added | [1-111](../../../tests/module/ticket/finish/finish/check/test_reuse.py#L1) | +111 | −0 |
| [`tests/module/ticket/push/pipeline/test_pipeline.py`](../../../tests/module/ticket/push/pipeline/test_pipeline.py) | Added | [1-177](../../../tests/module/ticket/push/pipeline/test_pipeline.py#L1) | +177 | −0 |
| [`tests/module/ticket/verdict/fingerprint/suite/test_suite.py`](../../../tests/module/ticket/verdict/fingerprint/suite/test_suite.py) | Added | [1-137](../../../tests/module/ticket/verdict/fingerprint/suite/test_suite.py#L1) | +137 | −0 |
| [`tests/module/ticket/verdict/record/test_record.py`](../../../tests/module/ticket/verdict/record/test_record.py) | Modified | [12-15](../../../tests/module/ticket/verdict/record/test_record.py#L12), [100-126](../../../tests/module/ticket/verdict/record/test_record.py#L100) | +31 | −0 |
| **32 files** | | | **+2161** | **−90** |
<!-- /changes -->

- [`docs/technical/parity.md`](../../../docs/technical/parity.md), lines [`145-155`](../../../docs/technical/parity.md#L145-L155): a new section for the speed-ups already built, and the T9.72 bullet leaves the list still to build.
- [`src/hscaffold/model/module/ticket/README.md`](../../../src/hscaffold/model/module/ticket/README.md): documents the new fields, the `VerdictReuse` model and its exceptions.
- [`src/hscaffold/model/module/ticket/verdict/record/record.py`](../../../src/hscaffold/model/module/ticket/verdict/record/record.py), lines [`70-72`](../../../src/hscaffold/model/module/ticket/verdict/record/record.py#L70-L72) and [`223-295`](../../../src/hscaffold/model/module/ticket/verdict/record/record.py#L223-L295): the optional `suite`, `run` and `reuse` fields and their validators. Their three exceptions are in [`src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py:30-39`](../../../src/hscaffold/model/module/ticket/verdict/record/exception/verdict_record_exceptions.py#L30-L39), re-exported by [`src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py`](../../../src/hscaffold/model/module/ticket/verdict/record/exception/__init__.py).
- [`src/hscaffold/model/module/ticket/verdict/reuse/reuse.py`](../../../src/hscaffold/model/module/ticket/verdict/reuse/reuse.py), with its package files and exceptions: the new `VerdictReuse` model, a run ID and a merge commit, written with the keys `run` and `merge-commit`.
- [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md), lines [`890-935`](../../../src/hscaffold/module/ticket/README.md#L890-L935): how a passed verdict is reused, with the diagrams and the tree of files.
- [`src/hscaffold/module/ticket/done/check/check.py`](../../../src/hscaffold/module/ticket/done/check/check.py), lines [`197-329`](../../../src/hscaffold/module/ticket/done/check/check.py#L197-L329) and [`450-538`](../../../src/hscaffold/module/ticket/done/check/check.py#L450-L538): the reuse rules, the `push` argument and the rewritten record.
- [`src/hscaffold/module/ticket/done/check/convention/convention.py`](../../../src/hscaffold/module/ticket/done/check/convention/convention.py): new `ConventionSelection`, which chooses the convention steps and runs nothing.
- [`src/hscaffold/module/ticket/finish/finish.py`](../../../src/hscaffold/module/ticket/finish/finish.py), lines [`175-196`](../../../src/hscaffold/module/ticket/finish/finish.py#L175-L196): the finish runs the done check as the push run.
- [`src/hscaffold/module/ticket/push/pipeline/pipeline.py`](../../../src/hscaffold/module/ticket/push/pipeline/pipeline.py): new `MergePipeline`, the conservative test of the project's CI.
- [`src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py`](../../../src/hscaffold/module/ticket/verdict/fingerprint/suite/suite.py): new `SuiteFingerprint`, the digest of the checks' own code.
- [`src/hscaffold/module/ticket/verdict/record/record.py`](../../../src/hscaffold/module/ticket/verdict/record/record.py), lines [`103-149`](../../../src/hscaffold/module/ticket/verdict/record/record.py#L103-L149): `build` passes the suite and the run to the record.
- Tests of the models and the builder: [`tests/model/module/ticket/verdict/record/test_record.py`](../../../tests/model/module/ticket/verdict/record/test_record.py), [`tests/model/module/ticket/verdict/reuse/test_reuse.py`](../../../tests/model/module/ticket/verdict/reuse/test_reuse.py) and [`tests/module/ticket/verdict/record/test_record.py`](../../../tests/module/ticket/verdict/record/test_record.py).
- Tests of the new parts: [`tests/module/ticket/verdict/fingerprint/suite/test_suite.py`](../../../tests/module/ticket/verdict/fingerprint/suite/test_suite.py), [`tests/module/ticket/push/pipeline/test_pipeline.py`](../../../tests/module/ticket/push/pipeline/test_pipeline.py) and [`tests/module/ticket/done/check/convention/test_convention.py`](../../../tests/module/ticket/done/check/convention/test_convention.py).
- Tests of the push run: [`tests/module/ticket/done/check/push/test_reuse.py`](../../../tests/module/ticket/done/check/push/test_reuse.py), [`tests/module/ticket/done/check/push/test_rerun.py`](../../../tests/module/ticket/done/check/push/test_rerun.py) and [`tests/module/ticket/done/check/push/test_pipeline.py`](../../../tests/module/ticket/done/check/push/test_pipeline.py), with [`tests/module/ticket/done/check/push/helpers.py`](../../../tests/module/ticket/done/check/push/helpers.py) and the stand-in [`tests/module/ticket/done/check/push/suite_pack.py`](../../../tests/module/ticket/done/check/push/suite_pack.py).
- [`tests/module/ticket/done/check/reuse/test_reuse.py`](../../../tests/module/ticket/done/check/reuse/test_reuse.py) now expects the suite, the run, the reuse and the longer event. [`tests/module/ticket/finish/finish/check/test_reuse.py`](../../../tests/module/ticket/finish/finish/check/test_reuse.py) covers the finish as the push run.

## 🧪 How to test it

The tests of the new behaviour, then the whole suite and the static checks:

```bash
uv run pytest tests/module/ticket/done tests/module/ticket/push tests/module/ticket/verdict tests/module/ticket/finish tests/model/module/ticket/verdict -n 2
uv run pytest -n 2
uv run ruff check src tests
uv run mypy src
```

## 🧾 Evidence

- [Tests](tests-evidences/pytest.txt): 7271 passed, 6 skipped.
- [Type check](tests-evidences/mypy.txt): no issues.
- [Lint](tests-evidences/ruff-check.txt): all checks passed.
- [Format](tests-evidences/ruff-format.txt): files already formatted.
- [Onto develop](tests-evidences/onto-develop.txt): the code checks ran on the commit that holds `origin/develop`.
- [Ticket references](tests-evidences/ticket-refs.txt) and [folder structure with open tickets](tests-evidences/structure-with-open-tickets.txt): nothing reported over a limit.
- [Verdict](tests-evidences/verdict.json): passed.
- [Check times](tests-evidences/check-times.json): the time each check took.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`docs/technical/parity.md`](../../../docs/technical/parity.md) | The sentence saying that the push run is built by [`src/hscaffold/module/ticket/push/pipeline/pipeline.py`](../../../src/hscaffold/module/ticket/push/pipeline/pipeline.py) is wrong: that file holds `MergePipeline`, which only tells whether CI runs the whole suite on the merge. The push run is `DoneCheck.check(push=True)`, called by `TicketFinish._check`. Reword the sentence, and change the intro of the speed-ups still to build from "Five speed-ups" to four. |
| [`src/hscaffold/module/ticket/README.md`](../../../src/hscaffold/module/ticket/README.md) | In both Mermaid diagrams the decision node asks about the base or starting commit and then branches on "base moved, push run". Reword the node to ask only about the code, the files and the suite, and branch on the starting commit after it. |
| [`src/hscaffold/module/ticket/finish/finish.py`](../../../src/hscaffold/module/ticket/finish/finish.py) | The class notes say that a host whose hosting features are off keeps every check (D47). That holds only when the base moved: with the base unchanged the verdict is still reused. Say so. |
| [`src/hscaffold/module/ticket/push/pipeline/pipeline.py`](../../../src/hscaffold/module/ticket/push/pipeline/pipeline.py) | The substring match on the joined arguments counts any job whose command merely begins with the test command as the whole suite (`uv run pytest tests/convention` covers `uv run pytest`). The job's trigger (pull request or merge) is not checked either. Consider a token-aware match and a trigger check in a later ticket, with the plan change it needs. |
| [`src/hscaffold/module/ticket/done/check/convention/convention.py`](../../../src/hscaffold/module/ticket/done/check/convention/convention.py) | The suite is looked for below the pack's folder, but the step runs from the command's working folder. For a pack whose test working folder is not `.`, the lookup and the run disagree. It fails loudly, but should be aligned. |
| [`tests/module/ticket/finish/finish/check/test_reuse.py`](../../../tests/module/ticket/finish/finish/check/test_reuse.py) | The test patches `pipeline_files` on the stand-in host instance and calls a private helper of another test class (`_nothing_published`). A stand-in host with a real pipeline and a shared helper would be cleaner. |
| [`tests/module/ticket/done/check/push/test_reuse.py`](../../../tests/module/ticket/done/check/push/test_reuse.py) | No test asserts that `show()` prints the reused run through `DoneCheck.reused_run`. Add an output assertion. |
| [`src/hscaffold/model/module/ticket/README.md`](../../../src/hscaffold/model/module/ticket/README.md) | The numbered list of how the models work repeats numbers after the new item 13. Renumber it. |
