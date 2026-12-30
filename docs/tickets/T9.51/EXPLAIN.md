# 🎫 T9.51: A replay suite and a plain-session baseline

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md)
## 🔭 What it does

- A maintainer can replay three frozen reference tickets under the current engine and a changed one, and read a page that compares them ticket by ticket, with the spread of the runs.
- A change that is worse on the done check or the review findings is flagged, and a decision line in the release notes is the way to ship it.
- A smaller model tier, a review lens or a higher `max-agents` can be judged by a rule rather than by eye.
- The head-to-head now has a plain session of the same AI tool as a contender, and its page says for each criterion whether Harness-Scaffold beats it.
- No engine module changes behaviour. Only stand-in runs are shown as done: the paid runs are left to the maintainer.

## 🏗️ How it works

1. **Settings:** `ReplayCatalog` reads the `replay` section of `app.yaml`: the tickets, measures, directions, number of runs, baseline tier and finding cost ceiling. See [`src/hscaffold/conf/app.yaml:8298-8308`](../../../src/hscaffold/conf/app.yaml#L8298-L8308) and [`tests/e2e/replay/catalog/catalog.py:13`](../../../tests/e2e/replay/catalog/catalog.py#L13).
2. **Frozen tickets:** `ReferenceSuite.check` wants three to five tickets, no repeated name or id, and each ticket complete, in [`tests/e2e/replay/reference/suite.py:51`](../../../tests/e2e/replay/reference/suite.py#L51). `FrozenTicket.check` wants the ticket page, an approved plan, the harness file, at least one specification page and a sound descriptor, in [`tests/e2e/replay/reference/ticket.py:286`](../../../tests/e2e/replay/reference/ticket.py#L286).
3. **Start of a ticket:** `FrozenTicket.start` copies the sample project, lays the frozen files over it and commits them under a local identity, with every `GIT_*` variable left out, in [`tests/e2e/replay/reference/ticket.py:326`](../../../tests/e2e/replay/reference/ticket.py#L326).
4. **Replay under a variant:** a variant is a name, an `hscaffold` script and extra placeholders, in [`tests/e2e/replay/run/variant.py:8`](../../../tests/e2e/replay/run/variant.py#L8). `ReplayRun.run` refuses an override named like one of its own placeholders, then replays each ticket, in [`tests/e2e/replay/run/run.py:192`](../../../tests/e2e/replay/run/run.py#L192). Each replay runs the frozen steps through the head-to-head's `StepRunner`, in [`tests/e2e/replay/run/run.py:138`](../../../tests/e2e/replay/run/run.py#L138).
5. **Judging:** the done check runs against hidden acceptance tests and its result is written as the engine's verdict record, in [`tests/e2e/replay/run/run.py:83`](../../../tests/e2e/replay/run/run.py#L83).
6. **Measures:** done check passed, tokens, cost and time come from the verdict and the frozen steps. Rework rounds and findings come from the engine's review record, in [`tests/e2e/replay/run/run.py:116`](../../../tests/e2e/replay/run/run.py#L116).
7. **Spread and flag:** `ReplayComparison` reuses the head-to-head's `RunSummary`, in [`tests/e2e/replay/comparison/comparison.py:81`](../../../tests/e2e/replay/comparison/comparison.py#L81). A measure is worse when the changed median leaves the current low to high range on the worse side, in [`tests/e2e/replay/comparison/comparison.py:59`](../../../tests/e2e/replay/comparison/comparison.py#L59). Only the flag measures flag the change, in [`tests/e2e/replay/comparison/comparison.py:125`](../../../tests/e2e/replay/comparison/comparison.py#L125).
8. **Trials:** `TierTrial` allows one role to change tier at a time and keeps it only when no measure is worse, in [`tests/e2e/replay/trial/tier.py:55`](../../../tests/e2e/replay/trial/tier.py#L55) and [`tests/e2e/replay/trial/tier.py:75`](../../../tests/e2e/replay/trial/tier.py#L75). `AdditionTrial` lets an addition in only when it finds more, worsens no done check and each extra finding costs at most the ceiling, in [`tests/e2e/replay/trial/addition.py:95`](../../../tests/e2e/replay/trial/addition.py#L95).
9. **Page, baseline and decision:** `ReplayPage.render` writes the change, the comparison, the verdict and the cost, in [`tests/e2e/replay/result/page.py:108`](../../../tests/e2e/replay/result/page.py#L108). `ReplayBaseline` writes and reads the JSON baseline, in [`tests/e2e/replay/baseline/baseline.py:106`](../../../tests/e2e/replay/baseline/baseline.py#L106). `ReleaseDecision.ships` allows a flagged change only when the notes record a decision, in [`tests/e2e/replay/result/decision.py:55`](../../../tests/e2e/replay/result/decision.py#L55). No release step calls it yet.
10. **The paid run:** the maintainer sets `HSCAFFOLD_REPLAY_FULL=1`. The test replays the current and the changed engine, compares the two fresh runs, writes the page and then records the current engine's spreads, in [`tests/e2e/replay/test_paid.py:53-91`](../../../tests/e2e/replay/test_paid.py#L53-L91). It does not read the stored baseline.
11. **Plain session:** the contender's plan makes one `claude` call per step on `opus`, with no engine, in [`tests/e2e/benchmark/contender/plain-session.yaml:1`](../../../tests/e2e/benchmark/contender/plain-session.yaml#L1). It is listed beside the others in [`tests/e2e/benchmark/contender/contender.py:34-36`](../../../tests/e2e/benchmark/contender/contender.py#L34-L36).
12. **Verdict against it:** `PlainSessionComparison.verdicts` gives yes, no or not measured for each criterion, a tie counting as no, in [`tests/e2e/benchmark/session/comparison.py:59`](../../../tests/e2e/benchmark/session/comparison.py#L59). `ResultPage.render` adds that section after the gaps, only when verdicts are given, in [`tests/e2e/benchmark/page/page.py:215-219`](../../../tests/e2e/benchmark/page/page.py#L215-L219).

```mermaid
flowchart LR
    catalog[replay section] --> suite[reference tickets]
    suite --> run[replay per variant]
    run --> compare[comparison and flag]
    compare --> trials[tier and addition trials]
    compare --> page[result page]
    run --> baseline[baseline.json]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/head-to-head/README.md`](../../../docs/head-to-head/README.md) | Modified | [27-29](../../../docs/head-to-head/README.md#L27), [42-44](../../../docs/head-to-head/README.md#L42), [85-86](../../../docs/head-to-head/README.md#L85), [146-165](../../../docs/head-to-head/README.md#L146), [216-218](../../../docs/head-to-head/README.md#L216) | +31 | −6 |
| [`docs/head-to-head/baseline.json`](../../../docs/head-to-head/baseline.json) | Added | [1-6](../../../docs/head-to-head/baseline.json#L1) | +6 | −0 |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [39](../../../src/hscaffold/conf/README.md#L39), [125](../../../src/hscaffold/conf/README.md#L125), [542](../../../src/hscaffold/conf/README.md#L542) | +3 | −2 |
| [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml) | Modified | [8297-8309](../../../src/hscaffold/conf/app.yaml#L8297) | +13 | −0 |
| [`tests/e2e/benchmark/README.md`](../../../tests/e2e/benchmark/README.md) | Modified | [36-40](../../../tests/e2e/benchmark/README.md#L36), [58](../../../tests/e2e/benchmark/README.md#L58), [68-70](../../../tests/e2e/benchmark/README.md#L68), [105](../../../tests/e2e/benchmark/README.md#L105), [107](../../../tests/e2e/benchmark/README.md#L107), [117-123](../../../tests/e2e/benchmark/README.md#L117), [148](../../../tests/e2e/benchmark/README.md#L148), [155-156](../../../tests/e2e/benchmark/README.md#L155), [170-171](../../../tests/e2e/benchmark/README.md#L170), [193](../../../tests/e2e/benchmark/README.md#L193) | +24 | −3 |
| [`tests/e2e/benchmark/contender/contender.py`](../../../tests/e2e/benchmark/contender/contender.py) | Modified | [25](../../../tests/e2e/benchmark/contender/contender.py#L25), [34](../../../tests/e2e/benchmark/contender/contender.py#L34), [36](../../../tests/e2e/benchmark/contender/contender.py#L36) | +3 | −1 |
| [`tests/e2e/benchmark/contender/plain-session.yaml`](../../../tests/e2e/benchmark/contender/plain-session.yaml) | Added | [1-142](../../../tests/e2e/benchmark/contender/plain-session.yaml#L1) | +142 | −0 |
| [`tests/e2e/benchmark/contender/test_plain.py`](../../../tests/e2e/benchmark/contender/test_plain.py) | Added | [1-74](../../../tests/e2e/benchmark/contender/test_plain.py#L1) | +74 | −0 |
| [`tests/e2e/benchmark/page/page.py`](../../../tests/e2e/benchmark/page/page.py) | Modified | [5](../../../tests/e2e/benchmark/page/page.py#L5), [9](../../../tests/e2e/benchmark/page/page.py#L9), [21-22](../../../tests/e2e/benchmark/page/page.py#L21), [38](../../../tests/e2e/benchmark/page/page.py#L38), [123-139](../../../tests/e2e/benchmark/page/page.py#L123), [179-186](../../../tests/e2e/benchmark/page/page.py#L179), [194-195](../../../tests/e2e/benchmark/page/page.py#L194), [215-219](../../../tests/e2e/benchmark/page/page.py#L215), [221](../../../tests/e2e/benchmark/page/page.py#L221) | +38 | −3 |
| [`tests/e2e/benchmark/page/test_page.py`](../../../tests/e2e/benchmark/page/test_page.py) | Modified | [15](../../../tests/e2e/benchmark/page/test_page.py#L15), [170-221](../../../tests/e2e/benchmark/page/test_page.py#L170) | +53 | −0 |
| [`tests/e2e/benchmark/session/comparison.py`](../../../tests/e2e/benchmark/session/comparison.py) | Added | [1-78](../../../tests/e2e/benchmark/session/comparison.py#L1) | +78 | −0 |
| [`tests/e2e/benchmark/session/test_comparison.py`](../../../tests/e2e/benchmark/session/test_comparison.py) | Added | [1-83](../../../tests/e2e/benchmark/session/test_comparison.py#L1) | +83 | −0 |
| [`tests/e2e/benchmark/session/test_stand_in.py`](../../../tests/e2e/benchmark/session/test_stand_in.py) | Added | [1-153](../../../tests/e2e/benchmark/session/test_stand_in.py#L1) | +153 | −0 |
| [`tests/e2e/benchmark/session/verdict.py`](../../../tests/e2e/benchmark/session/verdict.py) | Added | [1-23](../../../tests/e2e/benchmark/session/verdict.py#L1) | +23 | −0 |
| [`tests/e2e/benchmark/test_full.py`](../../../tests/e2e/benchmark/test_full.py) | Modified | [21](../../../tests/e2e/benchmark/test_full.py#L21), [54](../../../tests/e2e/benchmark/test_full.py#L54), [82-83](../../../tests/e2e/benchmark/test_full.py#L82) | +4 | −1 |
| [`tests/e2e/replay/README.md`](../../../tests/e2e/replay/README.md) | Added | [1-204](../../../tests/e2e/replay/README.md#L1) | +204 | −0 |
| [`tests/e2e/replay/baseline/baseline.py`](../../../tests/e2e/replay/baseline/baseline.py) | Added | [1-135](../../../tests/e2e/replay/baseline/baseline.py#L1) | +135 | −0 |
| [`tests/e2e/replay/baseline/record.py`](../../../tests/e2e/replay/baseline/record.py) | Added | [1-26](../../../tests/e2e/replay/baseline/record.py#L1) | +26 | −0 |
| [`tests/e2e/replay/baseline/test_baseline.py`](../../../tests/e2e/replay/baseline/test_baseline.py) | Added | [1-113](../../../tests/e2e/replay/baseline/test_baseline.py#L1) | +113 | −0 |
| [`tests/e2e/replay/catalog/catalog.py`](../../../tests/e2e/replay/catalog/catalog.py) | Added | [1-198](../../../tests/e2e/replay/catalog/catalog.py#L1) | +198 | −0 |
| [`tests/e2e/replay/catalog/test_catalog.py`](../../../tests/e2e/replay/catalog/test_catalog.py) | Added | [1-190](../../../tests/e2e/replay/catalog/test_catalog.py#L1) | +190 | −0 |
| [`tests/e2e/replay/comparison/comparison.py`](../../../tests/e2e/replay/comparison/comparison.py) | Added | [1-134](../../../tests/e2e/replay/comparison/comparison.py#L1) | +134 | −0 |
| [`tests/e2e/replay/comparison/delta.py`](../../../tests/e2e/replay/comparison/delta.py) | Added | [1-27](../../../tests/e2e/replay/comparison/delta.py#L1) | +27 | −0 |
| [`tests/e2e/replay/comparison/test_comparison.py`](../../../tests/e2e/replay/comparison/test_comparison.py) | Added | [1-205](../../../tests/e2e/replay/comparison/test_comparison.py#L1) | +205 | −0 |
| [`tests/e2e/replay/reference/archive/PLAN.md`](../../../tests/e2e/replay/reference/archive/PLAN.md) | Added | [1-113](../../../tests/e2e/replay/reference/archive/PLAN.md#L1) | +113 | −0 |
| [`tests/e2e/replay/reference/archive/TICKET.md`](../../../tests/e2e/replay/reference/archive/TICKET.md) | Added | [1-34](../../../tests/e2e/replay/reference/archive/TICKET.md#L1) | +34 | −0 |
| [`tests/e2e/replay/reference/archive/acceptance/test-archive.py.txt`](../../../tests/e2e/replay/reference/archive/acceptance/test-archive.py.txt) | Added | [1-35](../../../tests/e2e/replay/reference/archive/acceptance/test-archive.py.txt#L1) | +35 | −0 |
| [`tests/e2e/replay/reference/archive/harness.yaml`](../../../tests/e2e/replay/reference/archive/harness.yaml) | Added | [1-24](../../../tests/e2e/replay/reference/archive/harness.yaml#L1) | +24 | −0 |
| [`tests/e2e/replay/reference/archive/roadmap.md`](../../../tests/e2e/replay/reference/archive/roadmap.md) | Added | [1-7](../../../tests/e2e/replay/reference/archive/roadmap.md#L1) | +7 | −0 |
| [`tests/e2e/replay/reference/archive/spec/archive.md`](../../../tests/e2e/replay/reference/archive/spec/archive.md) | Added | [1-13](../../../tests/e2e/replay/reference/archive/spec/archive.md#L1) | +13 | −0 |
| [`tests/e2e/replay/reference/archive/start/src/reading/reading.py.txt`](../../../tests/e2e/replay/reference/archive/start/src/reading/reading.py.txt) | Added | [1-45](../../../tests/e2e/replay/reference/archive/start/src/reading/reading.py.txt#L1) | +45 | −0 |
| [`tests/e2e/replay/reference/archive/ticket-graph.json`](../../../tests/e2e/replay/reference/archive/ticket-graph.json) | Added | [1-31](../../../tests/e2e/replay/reference/archive/ticket-graph.json#L1) | +31 | −0 |
| [`tests/e2e/replay/reference/archive/ticket.yaml`](../../../tests/e2e/replay/reference/archive/ticket.yaml) | Added | [1-17](../../../tests/e2e/replay/reference/archive/ticket.yaml#L1) | +17 | −0 |
| [`tests/e2e/replay/reference/monthly/PLAN.md`](../../../tests/e2e/replay/reference/monthly/PLAN.md) | Added | [1-113](../../../tests/e2e/replay/reference/monthly/PLAN.md#L1) | +113 | −0 |
| [`tests/e2e/replay/reference/monthly/TICKET.md`](../../../tests/e2e/replay/reference/monthly/TICKET.md) | Added | [1-31](../../../tests/e2e/replay/reference/monthly/TICKET.md#L1) | +31 | −0 |
| [`tests/e2e/replay/reference/monthly/acceptance/test-monthly.py.txt`](../../../tests/e2e/replay/reference/monthly/acceptance/test-monthly.py.txt) | Added | [1-25](../../../tests/e2e/replay/reference/monthly/acceptance/test-monthly.py.txt#L1) | +25 | −0 |
| [`tests/e2e/replay/reference/monthly/harness.yaml`](../../../tests/e2e/replay/reference/monthly/harness.yaml) | Added | [1-24](../../../tests/e2e/replay/reference/monthly/harness.yaml#L1) | +24 | −0 |
| [`tests/e2e/replay/reference/monthly/roadmap.md`](../../../tests/e2e/replay/reference/monthly/roadmap.md) | Added | [1-7](../../../tests/e2e/replay/reference/monthly/roadmap.md#L1) | +7 | −0 |
| [`tests/e2e/replay/reference/monthly/spec/monthly-total.md`](../../../tests/e2e/replay/reference/monthly/spec/monthly-total.md) | Added | [1-13](../../../tests/e2e/replay/reference/monthly/spec/monthly-total.md#L1) | +13 | −0 |
| [`tests/e2e/replay/reference/monthly/ticket-graph.json`](../../../tests/e2e/replay/reference/monthly/ticket-graph.json) | Added | [1-31](../../../tests/e2e/replay/reference/monthly/ticket-graph.json#L1) | +31 | −0 |
| [`tests/e2e/replay/reference/monthly/ticket.yaml`](../../../tests/e2e/replay/reference/monthly/ticket.yaml) | Added | [1-13](../../../tests/e2e/replay/reference/monthly/ticket.yaml#L1) | +13 | −0 |
| [`tests/e2e/replay/reference/reading/PLAN.md`](../../../tests/e2e/replay/reference/reading/PLAN.md) | Added | [1-113](../../../tests/e2e/replay/reference/reading/PLAN.md#L1) | +113 | −0 |
| [`tests/e2e/replay/reference/reading/TICKET.md`](../../../tests/e2e/replay/reference/reading/TICKET.md) | Added | [1-33](../../../tests/e2e/replay/reference/reading/TICKET.md#L1) | +33 | −0 |
| [`tests/e2e/replay/reference/reading/acceptance/test-reading.py.txt`](../../../tests/e2e/replay/reference/reading/acceptance/test-reading.py.txt) | Added | [1-25](../../../tests/e2e/replay/reference/reading/acceptance/test-reading.py.txt#L1) | +25 | −0 |
| [`tests/e2e/replay/reference/reading/harness.yaml`](../../../tests/e2e/replay/reference/reading/harness.yaml) | Added | [1-24](../../../tests/e2e/replay/reference/reading/harness.yaml#L1) | +24 | −0 |
| [`tests/e2e/replay/reference/reading/roadmap.md`](../../../tests/e2e/replay/reference/reading/roadmap.md) | Added | [1-7](../../../tests/e2e/replay/reference/reading/roadmap.md#L1) | +7 | −0 |
| [`tests/e2e/replay/reference/reading/spec/reading-list.md`](../../../tests/e2e/replay/reference/reading/spec/reading-list.md) | Added | [1-16](../../../tests/e2e/replay/reference/reading/spec/reading-list.md#L1) | +16 | −0 |
| [`tests/e2e/replay/reference/reading/ticket-graph.json`](../../../tests/e2e/replay/reference/reading/ticket-graph.json) | Added | [1-31](../../../tests/e2e/replay/reference/reading/ticket-graph.json#L1) | +31 | −0 |
| [`tests/e2e/replay/reference/reading/ticket.yaml`](../../../tests/e2e/replay/reference/reading/ticket.yaml) | Added | [1-17](../../../tests/e2e/replay/reference/reading/ticket.yaml#L1) | +17 | −0 |
| [`tests/e2e/replay/reference/suite.py`](../../../tests/e2e/replay/reference/suite.py) | Added | [1-69](../../../tests/e2e/replay/reference/suite.py#L1) | +69 | −0 |
| [`tests/e2e/replay/reference/test_suite.py`](../../../tests/e2e/replay/reference/test_suite.py) | Added | [1-86](../../../tests/e2e/replay/reference/test_suite.py#L1) | +86 | −0 |
| [`tests/e2e/replay/reference/test_ticket.py`](../../../tests/e2e/replay/reference/test_ticket.py) | Added | [1-269](../../../tests/e2e/replay/reference/test_ticket.py#L1) | +269 | −0 |
| [`tests/e2e/replay/reference/ticket.py`](../../../tests/e2e/replay/reference/ticket.py) | Added | [1-361](../../../tests/e2e/replay/reference/ticket.py#L1) | +361 | −0 |
| [`tests/e2e/replay/result/decision.py`](../../../tests/e2e/replay/result/decision.py) | Added | [1-66](../../../tests/e2e/replay/result/decision.py#L1) | +66 | −0 |
| [`tests/e2e/replay/result/page.py`](../../../tests/e2e/replay/result/page.py) | Added | [1-150](../../../tests/e2e/replay/result/page.py#L1) | +150 | −0 |
| [`tests/e2e/replay/result/test_decision.py`](../../../tests/e2e/replay/result/test_decision.py) | Added | [1-51](../../../tests/e2e/replay/result/test_decision.py#L1) | +51 | −0 |
| [`tests/e2e/replay/result/test_page.py`](../../../tests/e2e/replay/result/test_page.py) | Added | [1-111](../../../tests/e2e/replay/result/test_page.py#L1) | +111 | −0 |
| [`tests/e2e/replay/run/run.py`](../../../tests/e2e/replay/run/run.py) | Added | [1-208](../../../tests/e2e/replay/run/run.py#L1) | +208 | −0 |
| [`tests/e2e/replay/run/stand_in_engine.py`](../../../tests/e2e/replay/run/stand_in_engine.py) | Added | [1-81](../../../tests/e2e/replay/run/stand_in_engine.py#L1) | +81 | −0 |
| [`tests/e2e/replay/run/test_run.py`](../../../tests/e2e/replay/run/test_run.py) | Added | [1-246](../../../tests/e2e/replay/run/test_run.py#L1) | +246 | −0 |
| [`tests/e2e/replay/run/variant.py`](../../../tests/e2e/replay/run/variant.py) | Added | [1-19](../../../tests/e2e/replay/run/variant.py#L1) | +19 | −0 |
| [`tests/e2e/replay/test_mechanics.py`](../../../tests/e2e/replay/test_mechanics.py) | Added | [1-172](../../../tests/e2e/replay/test_mechanics.py#L1) | +172 | −0 |
| [`tests/e2e/replay/test_paid.py`](../../../tests/e2e/replay/test_paid.py) | Added | [1-91](../../../tests/e2e/replay/test_paid.py#L1) | +91 | −0 |
| [`tests/e2e/replay/trial/addition.py`](../../../tests/e2e/replay/trial/addition.py) | Added | [1-112](../../../tests/e2e/replay/trial/addition.py#L1) | +112 | −0 |
| [`tests/e2e/replay/trial/test_addition.py`](../../../tests/e2e/replay/trial/test_addition.py) | Added | [1-136](../../../tests/e2e/replay/trial/test_addition.py#L1) | +136 | −0 |
| [`tests/e2e/replay/trial/test_tier.py`](../../../tests/e2e/replay/trial/test_tier.py) | Added | [1-142](../../../tests/e2e/replay/trial/test_tier.py#L1) | +142 | −0 |
| [`tests/e2e/replay/trial/tier.py`](../../../tests/e2e/replay/trial/tier.py) | Added | [1-88](../../../tests/e2e/replay/trial/tier.py#L1) | +88 | −0 |
| **67 files** | | | **+5260** | **−16** |
<!-- /changes -->

- [`src/hscaffold/conf/app.yaml`](../../../src/hscaffold/conf/app.yaml), lines [`8297-8308`](../../../src/hscaffold/conf/app.yaml#L8297-L8308): the new `replay` section.
- [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md), line [`125`](../../../src/hscaffold/conf/README.md#L125): what each key of the section means and who reads it.
- [`tests/e2e/replay/catalog/catalog.py`](../../../tests/e2e/replay/catalog/catalog.py), lines [`13-198`](../../../tests/e2e/replay/catalog/catalog.py#L13-L198): the reader of the section, with its refusals.
- [`tests/e2e/replay/reference/ticket.py`](../../../tests/e2e/replay/reference/ticket.py) and [`tests/e2e/replay/reference/suite.py`](../../../tests/e2e/replay/reference/suite.py): the readers of the frozen tickets.
- Frozen tickets: [`tests/e2e/replay/reference/reading/ticket.yaml`](../../../tests/e2e/replay/reference/reading/ticket.yaml), [`tests/e2e/replay/reference/archive/ticket.yaml`](../../../tests/e2e/replay/reference/archive/ticket.yaml) and [`tests/e2e/replay/reference/monthly/ticket.yaml`](../../../tests/e2e/replay/reference/monthly/ticket.yaml), each with its ticket page, approved plan, specification, harness file, roadmap and hidden tests beside it.
- [`tests/e2e/replay/run/run.py`](../../../tests/e2e/replay/run/run.py) and [`tests/e2e/replay/run/variant.py`](../../../tests/e2e/replay/run/variant.py): one replay under a variant. [`tests/e2e/replay/run/stand_in_engine.py`](../../../tests/e2e/replay/run/stand_in_engine.py) is the engine CI uses in its place.
- [`tests/e2e/replay/comparison/comparison.py`](../../../tests/e2e/replay/comparison/comparison.py) and [`tests/e2e/replay/comparison/delta.py`](../../../tests/e2e/replay/comparison/delta.py): the spread, the delta and the flag.
- [`tests/e2e/replay/trial/tier.py`](../../../tests/e2e/replay/trial/tier.py) and [`tests/e2e/replay/trial/addition.py`](../../../tests/e2e/replay/trial/addition.py): the two trial rules.
- [`tests/e2e/replay/baseline/baseline.py`](../../../tests/e2e/replay/baseline/baseline.py), [`tests/e2e/replay/baseline/record.py`](../../../tests/e2e/replay/baseline/record.py) and [`docs/head-to-head/baseline.json`](../../../docs/head-to-head/baseline.json): the baseline, shipped as `pending`.
- [`tests/e2e/replay/result/page.py`](../../../tests/e2e/replay/result/page.py) and [`tests/e2e/replay/result/decision.py`](../../../tests/e2e/replay/result/decision.py): the page and the release decision line.
- [`tests/e2e/replay/test_mechanics.py`](../../../tests/e2e/replay/test_mechanics.py) runs the whole chain with stand-ins, and [`tests/e2e/replay/test_paid.py`](../../../tests/e2e/replay/test_paid.py) is the paid run.
- Tests of the parts: [`tests/e2e/replay/catalog/test_catalog.py`](../../../tests/e2e/replay/catalog/test_catalog.py), [`tests/e2e/replay/reference/test_ticket.py`](../../../tests/e2e/replay/reference/test_ticket.py), [`tests/e2e/replay/reference/test_suite.py`](../../../tests/e2e/replay/reference/test_suite.py), [`tests/e2e/replay/run/test_run.py`](../../../tests/e2e/replay/run/test_run.py), [`tests/e2e/replay/comparison/test_comparison.py`](../../../tests/e2e/replay/comparison/test_comparison.py), [`tests/e2e/replay/trial/test_tier.py`](../../../tests/e2e/replay/trial/test_tier.py), [`tests/e2e/replay/trial/test_addition.py`](../../../tests/e2e/replay/trial/test_addition.py), [`tests/e2e/replay/baseline/test_baseline.py`](../../../tests/e2e/replay/baseline/test_baseline.py), [`tests/e2e/replay/result/test_page.py`](../../../tests/e2e/replay/result/test_page.py) and [`tests/e2e/replay/result/test_decision.py`](../../../tests/e2e/replay/result/test_decision.py).
- Plain session: [`tests/e2e/benchmark/contender/plain-session.yaml`](../../../tests/e2e/benchmark/contender/plain-session.yaml), [`tests/e2e/benchmark/contender/contender.py`](../../../tests/e2e/benchmark/contender/contender.py), [`tests/e2e/benchmark/session/comparison.py`](../../../tests/e2e/benchmark/session/comparison.py) and [`tests/e2e/benchmark/session/verdict.py`](../../../tests/e2e/benchmark/session/verdict.py).
- [`tests/e2e/benchmark/page/page.py`](../../../tests/e2e/benchmark/page/page.py), lines [`123-138`](../../../tests/e2e/benchmark/page/page.py#L123-L138) and [`215-219`](../../../tests/e2e/benchmark/page/page.py#L215-L219): the new page section. [`tests/e2e/benchmark/test_full.py`](../../../tests/e2e/benchmark/test_full.py), lines [`82-83`](../../../tests/e2e/benchmark/test_full.py#L82-L83), passes the verdicts to it.
- Tests of the plain session: [`tests/e2e/benchmark/contender/test_plain.py`](../../../tests/e2e/benchmark/contender/test_plain.py), [`tests/e2e/benchmark/session/test_comparison.py`](../../../tests/e2e/benchmark/session/test_comparison.py), [`tests/e2e/benchmark/session/test_stand_in.py`](../../../tests/e2e/benchmark/session/test_stand_in.py) and [`tests/e2e/benchmark/page/test_page.py`](../../../tests/e2e/benchmark/page/test_page.py).
- READMEs: [`tests/e2e/replay/README.md`](../../../tests/e2e/replay/README.md), [`tests/e2e/benchmark/README.md`](../../../tests/e2e/benchmark/README.md) and [`docs/head-to-head/README.md`](../../../docs/head-to-head/README.md), lines [`154-164`](../../../docs/head-to-head/README.md#L154-L164) for the baseline.

## 🧪 How to test it

The stand-in suites, with no paid call:

```bash
uv run pytest tests/e2e/replay -n 2
uv run pytest tests/e2e/benchmark -n 2
uv run pytest tests/convention -n 2
```

The paid replay run, for the maintainer only:

```bash
HSCAFFOLD_REPLAY_FULL=1 HSCAFFOLD_REPLAY_CHANGE=<change> HSCAFFOLD_REPLAY_KIND=<kind> \
HSCAFFOLD_REPLAY_RELEASE=<release> HSCAFFOLD_REPLAY_CHANGED=<hscaffold script> \
uv run pytest tests/e2e/replay/test_paid.py
```

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): passed.
- [Tests](tests-evidences/pytest.txt): 49734 passed, 61 skipped, 61 xfailed.
- [Types](tests-evidences/mypy.txt): passed.
- [Lint](tests-evidences/ruff-check.txt) and [format](tests-evidences/ruff-format.txt): passed.
- [Ticket references](tests-evidences/ticket-refs.txt): checked.
- [Merged onto develop](tests-evidences/onto-develop.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`tests/e2e/replay/test_paid.py`](../../../tests/e2e/replay/test_paid.py) | Nothing reads the kept [`docs/head-to-head/baseline.json`](../../../docs/head-to-head/baseline.json) back for a comparison, and the paid run records the current engine's spreads even when the changed engine is the one that ships. Consider comparing the changed engine with the recorded baseline when its mode is `full`, and recording the spreads of the engine that ships. This follows the approved plan, so it is a follow-up. |
| [`tests/e2e/replay/result/decision.py`](../../../tests/e2e/replay/result/decision.py) | `ReleaseDecision.ships` is not called by any release step. The release workflow is dormant here (TKT-26), so the rule that a flagged change ships only with a recorded decision is a helper for now. Wire it into the release check once the release workflow exists. |
| [`tests/e2e/replay/baseline/baseline.py`](../../../tests/e2e/replay/baseline/baseline.py), [`tests/e2e/replay/baseline/record.py`](../../../tests/e2e/replay/baseline/record.py) | The class docstrings cite "REQ-T11-07, criterion 7". The kept baseline is criterion 8. |
| [`tests/e2e/benchmark/test_full.py`](../../../tests/e2e/benchmark/test_full.py) | The test name still says three contenders, but the run now has four, the plain session included. |
| [`tests/e2e/replay/reference/monthly/ticket.yaml`](../../../tests/e2e/replay/reference/monthly/ticket.yaml), [`tests/e2e/replay/reference/monthly/TICKET.md`](../../../tests/e2e/replay/reference/monthly/TICKET.md) | The monthly reference ticket sums refunds, while the sample's requirements leave them out. The reading ticket's hidden tests do not check the 50-title limit. Have the maintainer confirm both when the (Proposed) items of REQ-T11-07 are settled. |
| [`tests/e2e/replay/run/run.py`](../../../tests/e2e/replay/run/run.py) | It has a module docstring and its neighbours have none. Move the sentence into the `ReplayRun` class Notes. |
| [`tests/e2e/replay/catalog/catalog.py:179`](../../../tests/e2e/replay/catalog/catalog.py#L179) | The docstring of `ReplayCatalog.baseline_tier` still reads "Give the model tier of the plain session baseline". The key is the tier every role uses in the strong-tier baseline run of `TierTrial`, as the corrected [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) now says. Reword the docstring to match. Owner: K19. |
| [`docs/head-to-head/README.md`](../../../docs/head-to-head/README.md) | The sentence "Each paid run compares the changed engine with a fresh run of the current one, for each shipped pack, agent pack or catalogue tier that changed" suggests that one run covers several changes. [`tests/e2e/replay/test_paid.py`](../../../tests/e2e/replay/test_paid.py) takes one change (`HSCAFFOLD_REPLAY_CHANGE`, of one `HSCAFFOLD_REPLAY_KIND`) per run. Consider "for the one shipped pack, agent pack or catalogue tier change it is given". Owner: K18. |
