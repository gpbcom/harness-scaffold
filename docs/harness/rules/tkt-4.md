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
- **Tests written first use only the interface the approved plan pins** (TKT-3, L-184): every name of `src/` they
  import or call is in the tree already, or written in the `interface` or the brief of a task of `PLAN.md`. A name the
  plan leaves open is reported as blocked, never invented for the implementers to follow. The stop hook sends a
  ticket's worker back on an import of `src/` that neither its tree nor the plan holds (`interface`, in
  `.claude/hooks/layer-checks.json`); a method a test calls is read by the reviewer, since telling it from a
  helper's without running the code would refuse sound tests.
- Within a wave, a file belongs to one task only; a task that needs a file owned by another waits for the next wave.
- **Every importer of a changed name has an owner** (L-210, TKT-3): a caller no task owns is met mid-run as a file
  nobody may change, and costs a stop.
- **A test-writer writes tests only** (L-187): `ticket_tree.py adopt` never gives it a file that is no test (a file
  outside every `tests`, `test`, `e2e` or `__tests__` folder, not named as a test). A fix task made of a test-writer and
  a coding task gives such a file to the coding task; otherwise it is refused with `tests_only` true and a reason that
  names the coding tasks whose folder holds it, and the run stops for the plan change that gives it to one of them,
  approved by the person (TKT-11). In T5.26 the test-writer K02 was given `agent.py` of `src/`.
- **Shared files have their owner in the plan** (LV-P0-02): `check_plan.py` refuses a plan in which a README folder
  above its files that holds a project (no container) has no task owning its `README.md` (its `.graphify/` is owned by no task, since no
  ticket draws a graph, TKT-29), or in which a root manifest and its lock file (`pyproject.toml` and `uv.lock`, `package.json` and
  `pnpm-lock.yaml`) belong to different tasks. `tests/harness/check_plan/test_check_plan_shared_files.py` fails when
  such a plan passes, when a container's README is required, or when a README's graph is required.
- At most **8 agents run at once** (balanced tier).
- Documentation and specification updates are separate tasks running beside the code.

**Why:** the person's review is the bottleneck ([⛓️ Parallel plan](../../specs/00-vision/roadmap/phases/parallel-plan.md));
the more of a ticket runs in parallel, the more tickets each sprint can close. In P0, tests that did not load were
found only by the implementer that ran them: 25 rounds sent 49 files back to their owner, with 65 fix steps of the
test-writer (LV-P0-03 of [the P0 report](../../tickets/HARNESS-EFFICIENCY-P0.md)). On 2026-12-24 the fix of T9.13's
test-writer K01 improvised a dataclass interface the plan did not state, and the run was stopped for a plan change.

**Check:** `tests/harness/check_plan/importer/test_check_plan_importers.py` fails when a plan leaves an importer of a
changed name, inside the ticket's areas, to no task; the workflow moves any task that shares a file with another of its wave to the next wave, and logs it; the
tests of `tests/harness/check_touched/runs/test_check_touched_tests_first.py` (code not written yet is expected, a
test of its own fault sends the test-writer back) and `tests/harness/wiring/test_agent_definitions.py` (the
test-writer runs the three loads) pass;
`tests/harness/check_touched/others/test_check_touched_pinned_imports.py` fails when a test importing a name of
`src/` that neither the tree nor the plan pins does not send the worker back, or when one the tree or the plan holds
does; `tests/harness/ticket_tree/fixer_files/test_ticket_tree_adopt.py` fails when `adopt` gives a test-writer a file
that is no test, or no longer gives it a test file, and `tests/harness/workflows/adoption/test_refused_adoptions.py`
when such a refusal does not stop the run for the plan change, naming the file and the reason (L-187).
