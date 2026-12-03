# <a id="tkt-4"></a>TKT-4: Parallel by design

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-4).

**Rule:**

- Tasks are as small and as independent as possible: one concern, one layer or one package each.
- Tests come first: `test-writer` tasks are in the first wave, and each implementation task depends on its tests.
- **Tests written first load before their hand-off.** The test-writer proves it on the files it wrote:
  `uv run --all-packages pytest --collect-only -q <files>` for Python, the app's type check (`vue-tsc --noEmit`) for
  TypeScript, `playwright test --list` for Playwright. A collection error is its own failure to fix; the only expected
  one is an import of code not written yet that the brief's pinned interface names, which it reports. The SubagentStop
  hook runs the same collection on a change made only of tests (TKT-13), and sends it back on any other error.
- Within a wave, a file belongs to one task only; a task that needs a file owned by another waits for the next wave.
- At most **8 agents run at once** (balanced tier).
- Documentation and specification updates are separate tasks running beside the code.

**Why:** the person's review is the bottleneck ([⛓️ Parallel plan](../../specs/00-vision/roadmap/phases/parallel-plan.md));
the more of a ticket runs in parallel, the more tickets each sprint can close. In P0, tests that did not load were
found only by the implementer that ran them: 25 rounds sent 49 files back to their owner, with 65 fix steps of the
test-writer (LV-P0-03 of [the P0 report](../../tickets/HARNESS-EFFICIENCY-P0.md)).

**Check:** the workflow moves any task that shares a file with another of its wave to the next wave, and logs it; the
tests of `tests/harness/check_touched/runs/test_check_touched_tests_first.py` (code not written yet is expected, a
test of its own fault sends the test-writer back) and `tests/harness/wiring/test_agent_definitions.py` (the
test-writer runs the three loads) pass.
