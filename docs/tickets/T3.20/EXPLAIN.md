# 🎫 T3.20: Workflow constants and agent tiers as provider-neutral data

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The ticket run's constants (parallel agents, fix rounds, outline parts) and each agent kind's tier, reasoning level and turn limit are data in one file, and the workflow reads them.
- The data names no provider: a catalogue in the same file maps each tier to a model and each reasoning level to an effort.
- Every agent call of a run writes one log line with its agent, tier, model and reasoning level.
- Each agent's instructions end with its turn limit, and a test fails when the number differs from the setting.
- Every agent runs on the model it ran on before, and a run without the settings keeps today's values.

## 🏗️ How it works

1. **The data:** [`.claude/harness.json`](../../../.claude/harness.json) holds the `workflows` map ([`harness.json:18-24`](../../../.claude/harness.json#L18-L24)), the `agents` map with `tier`, `reasoning` and `max_turns` per kind ([`harness.json:25-91`](../../../.claude/harness.json#L25-L91)) and the `catalogue` ([`harness.json:92-104`](../../../.claude/harness.json#L92-L104)).
2. **Defaults:** the workflow starts with today's values in `DEFAULT_WORKFLOW`, and `MAX_PARALLEL`, `MAX_FIX_ROUNDS` and `OUTLINE_PARTS` are `let` variables, in [`ticket-run.js:20-23`](../../../.claude/workflows/ticket-run.js#L20-L23).
3. **Recording wrapper:** the Workflow tool's `agent` is replaced by `recordedAgent`, which runs the call and then logs its step, or queues it while the settings are unknown, in [`ticket-run.js:47-55`](../../../.claude/workflows/ticket-run.js#L47-L55).
4. **The step record:** `stepRecordOf` looks the kind up in `agents`, turns its tier into a model through the catalogue, and writes `not known` for anything missing, in [`ticket-run.js:29-43`](../../../.claude/workflows/ticket-run.js#L29-L43).
5. **The gate reads the file:** a new `settings` gate step runs `cat .claude/harness.json` in the gate's one runner call, at [`ticket-run.js:903`](../../../.claude/workflows/ticket-run.js#L903), and its output is handed to `applySettings` at [`ticket-run.js:906`](../../../.claude/workflows/ticket-run.js#L906).
6. **Validation and fallback:** `settingsOf` keeps a value only when it is an integer above its lower bound, and logs the D47 fallback line when the file is not read, in [`ticket-run.js:56-68`](../../../.claude/workflows/ticket-run.js#L56-L68).
7. **Applying:** `applySettings` sets the three constants and logs the steps queued during the gate, in [`ticket-run.js:69-75`](../../../.claude/workflows/ticket-run.js#L69-L75). The outline step then uses `OUTLINE_PARTS` at [`ticket-run.js:945`](../../../.claude/workflows/ticket-run.js#L945).
8. **Turn limits:** each file of [`.claude/agents/`](../../../.claude/agents/planner.md) ends with `**Turn limit:** <n> turns.`, for example [`planner.md:83`](../../../.claude/agents/planner.md#L83), and [`test_agent_turn_limits.py:20`](../../../tests/harness/wiring/turns/test_agent_turn_limits.py#L20) compares it with the frontmatter and the setting.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.claude/agents/doc-writer.md`](../../../.claude/agents/doc-writer.md) | Modified | [44-45](../../../.claude/agents/doc-writer.md#L44) | +2 | −0 |
| [`.claude/agents/efficiency-analyst.md`](../../../.claude/agents/efficiency-analyst.md) | Modified | [28-29](../../../.claude/agents/efficiency-analyst.md#L28) | +2 | −0 |
| [`.claude/agents/explainer.md`](../../../.claude/agents/explainer.md) | Modified | [61-62](../../../.claude/agents/explainer.md#L61) | +2 | −0 |
| [`.claude/agents/frontend-implementer.md`](../../../.claude/agents/frontend-implementer.md) | Modified | [43-44](../../../.claude/agents/frontend-implementer.md#L43) | +2 | −0 |
| [`.claude/agents/implementer.md`](../../../.claude/agents/implementer.md) | Modified | [53-54](../../../.claude/agents/implementer.md#L53) | +2 | −0 |
| [`.claude/agents/integrator.md`](../../../.claude/agents/integrator.md) | Modified | [66-67](../../../.claude/agents/integrator.md#L66) | +2 | −0 |
| [`.claude/agents/planner.md`](../../../.claude/agents/planner.md) | Modified | [82-83](../../../.claude/agents/planner.md#L82) | +2 | −0 |
| [`.claude/agents/reviewer.md`](../../../.claude/agents/reviewer.md) | Modified | [82-83](../../../.claude/agents/reviewer.md#L82) | +2 | −0 |
| [`.claude/agents/runner.md`](../../../.claude/agents/runner.md) | Modified | [28-29](../../../.claude/agents/runner.md#L28) | +2 | −0 |
| [`.claude/agents/scribe.md`](../../../.claude/agents/scribe.md) | Modified | [44-45](../../../.claude/agents/scribe.md#L44) | +2 | −0 |
| [`.claude/agents/test-writer.md`](../../../.claude/agents/test-writer.md) | Modified | [58-59](../../../.claude/agents/test-writer.md#L58) | +2 | −0 |
| [`.claude/agents/ticket-writer.md`](../../../.claude/agents/ticket-writer.md) | Modified | [47-48](../../../.claude/agents/ticket-writer.md#L47) | +2 | −0 |
| [`.claude/agents/verifier.md`](../../../.claude/agents/verifier.md) | Modified | [63-64](../../../.claude/agents/verifier.md#L63) | +2 | −0 |
| [`.claude/harness.json`](../../../.claude/harness.json) | Modified | [17-102](../../../.claude/harness.json#L17) | +86 | −0 |
| [`.claude/rules/enforcement.json`](../../../.claude/rules/enforcement.json) | Modified | [421-440](../../../.claude/rules/enforcement.json#L421) | +20 | −0 |
| [`.claude/workflows/ticket-run.js`](../../../.claude/workflows/ticket-run.js) | Modified | [19-75](../../../.claude/workflows/ticket-run.js#L19), [903](../../../.claude/workflows/ticket-run.js#L903), [906](../../../.claude/workflows/ticket-run.js#L906), [removed after 943](../../../.claude/workflows/ticket-run.js#L943) | +59 | −3 |
| [`docs/harness/rules/tkt-7.md`](../../../docs/harness/rules/tkt-7.md) | Modified | [14-24](../../../docs/harness/rules/tkt-7.md#L14), [58-62](../../../docs/harness/rules/tkt-7.md#L58) | +16 | −1 |
| [`tests/harness/wiring/settings/test_workflow_settings.py`](../../../tests/harness/wiring/settings/test_workflow_settings.py) | Added | [1-87](../../../tests/harness/wiring/settings/test_workflow_settings.py#L1) | +87 | −0 |
| [`tests/harness/wiring/steps/test_step_records.py`](../../../tests/harness/wiring/steps/test_step_records.py) | Added | [1-94](../../../tests/harness/wiring/steps/test_step_records.py#L1) | +94 | −0 |
| [`tests/harness/wiring/tiers/test_agent_tiers.py`](../../../tests/harness/wiring/tiers/test_agent_tiers.py) | Added | [1-127](../../../tests/harness/wiring/tiers/test_agent_tiers.py#L1) | +127 | −0 |
| [`tests/harness/wiring/turns/test_agent_turn_limits.py`](../../../tests/harness/wiring/turns/test_agent_turn_limits.py) | Added | [1-68](../../../tests/harness/wiring/turns/test_agent_turn_limits.py#L1) | +68 | −0 |
| **21 files** | | | **+583** | **−4** |
<!-- /changes -->

- The 13 files of `.claude/agents/` (for example [`doc-writer.md`](../../../.claude/agents/doc-writer.md), [`planner.md`](../../../.claude/agents/planner.md), [`verifier.md`](../../../.claude/agents/verifier.md)): one last line, `**Turn limit:** <n> turns.`, equal to the frontmatter `maxTurns`. Model and effort are untouched (D47).
- [`.claude/harness.json`](../../../.claude/harness.json), lines [`18-104`](../../../.claude/harness.json#L18-L104): the new `workflows`, `agents` and `catalogue` maps; the keys it had before stay.
- [`.claude/workflows/ticket-run.js`](../../../.claude/workflows/ticket-run.js), lines [`19-75`](../../../.claude/workflows/ticket-run.js#L19-L75) and [`903-906`](../../../.claude/workflows/ticket-run.js#L903-L906): the defaults, the recording wrapper, the settings parsing and the new gate step. No prompt, label or schema changes.
- [`docs/harness/rules/tkt-7.md`](../../../docs/harness/rules/tkt-7.md), lines [`14-24`](../../../docs/harness/rules/tkt-7.md#L14-L24) and [`58-62`](../../../docs/harness/rules/tkt-7.md#L58-L62): three bullets on where the settings live and the Check paragraph naming the four tests. The rule table is unchanged, as its test parses it.
- [`.claude/rules/enforcement.json`](../../../.claude/rules/enforcement.json), lines [`421-440`](../../../.claude/rules/enforcement.json#L421-L440): the four tests as enforcers of TKT-7.
- [`test_agent_tiers.py`](../../../tests/harness/wiring/tiers/test_agent_tiers.py): tiers and reasoning per kind, the catalogue mapping, and no provider, model or tool name outside the catalogue ([`neutral_problems`, line 59](../../../tests/harness/wiring/tiers/test_agent_tiers.py#L59)).
- [`test_agent_turn_limits.py`](../../../tests/harness/wiring/turns/test_agent_turn_limits.py): the turn-limit line against frontmatter and setting, with copies that break each way.
- [`test_workflow_settings.py`](../../../tests/harness/wiring/settings/test_workflow_settings.py): the constants come from the settings, with today's fallback and the log line.
- [`test_step_records.py`](../../../tests/harness/wiring/steps/test_step_records.py): one step line per agent call, `not known` without settings, and the same prompts and labels with and without settings.

## 🧪 How to test it

```bash
uv run pytest tests/harness/wiring/tiers tests/harness/wiring/turns tests/harness/wiring/settings tests/harness/wiring/steps -n 2
uv run pytest tests/harness -n 2
uv run pytest tests/conventions -n 2
```

The first shows the four new test files, the second the whole harness suite unchanged, the third the conventions.

## 🧾 Evidence

- [Harness tests](tests-evidences/pytest-harness.txt): 2973 passed.
- [Convention tests](tests-evidences/pytest-conventions.txt): 221 passed.
- [Ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt).
- [Checks on the changes merged onto develop](tests-evidences/onto-develop.txt).
- [Plan view](tests-evidences/plan-view.txt), [ticket references](tests-evidences/ticket-refs.txt), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [planner facts](tests-evidences/planner-facts.md) and the [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

- K01: `neutral_problems` matches forbidden words as case-insensitive substrings under workflows and agents, and leaves the catalogue out, where model names belong (D43).
- K01: the injected-model-name test and the old-keys test pass before the feature, as guards.
- K02: `max_turns` is read from `harness.json` `agents[stem]` and the frontmatter `maxTurns` is compared too.
- K02: the tmp-copy tests use `planner.md` and remove any existing Turn limit line first.
- K03: two simulations run in two sub-folders of `tmp_path`, because `simulate` writes fixed file names.
- K03: the "no longer hard-codes" test compares whole lines.
- K04: the reasoning catalogue maps each level to itself, as the frontmatter efforts are low, medium and high (D47).
- K04: the integrator, explainer and scribe tiers in the test settings are test-only data that no assertion checks.
- K04: "one step line per call" matches on a `Step <label>: ` prefix.
- K05: the turn-limit line is appended after one blank line, the frontmatter is untouched, and every agent keeps its model and effort (D47).
- K06: the Workflow tool lets the `agent` binding be reassigned, with a logged fallback otherwise.
- K06: the settings step comes last in the gate steps with no `when` guard, as it is read-only.
- K06: a gate silent twice still applies empty settings before it stops.
- K06: until `harness.json` holds the new keys every step reads `not known`; the ticket's own file now holds them.
- K07: the TKT-7 table is kept byte for byte and the settings are described in bullets below it.
- K07: the four new tests are named in Check and ran in the harness evidence (2973 passed).
- K08: the `what` sentences of `enforcement.json` cite IDs briefly.
- The ticket's own: only model and reasoning are recorded (provider, turns and tokens are left to T5.25), and the `harness.json` shape was proposed by the planner.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`ticket-run.js:903`](../../../.claude/workflows/ticket-run.js#L903), [`test_workflow_settings.py`](../../../tests/harness/wiring/settings/test_workflow_settings.py) | The `settings` step runs `cat .claude/harness.json`, so the haiku runner copies back about 105 lines. With no `when` guard, a runner that drops its marks gets the gate retried and then stopped, and one that drops body lines makes the run fall back quietly. Print one compact JSON line instead and test it. Owner: K06 |
| [`ticket-run.js:56-68`](../../../.claude/workflows/ticket-run.js#L56-L68), [`test_workflow_settings.py`](../../../tests/harness/wiring/settings/test_workflow_settings.py) | `settingsOf` has only lower bounds. A `max_parallel` above 8 would break TKT-4 and nothing caps `outline_parts` or `max_fix_rounds`. Add upper bounds that fall back to the default, and a test with `max_parallel` 20. Owner: K06 |
| [`tkt-7.md`](../../../docs/harness/rules/tkt-7.md) | The bullet says the step records show in [`PROGRESS.md`](PROGRESS.md), but they go only to the run's log. Say so, and wrap the Check line that runs past 120 characters. Owner: K07 |
| [`ticket-run.js:47-55`](../../../.claude/workflows/ticket-run.js#L47-L55) | Recording relies on the real Workflow tool allowing `agent` to be reassigned, and a silent failure would record nothing. Check that `Step ...` lines appear on the first real run, else use an explicit `agentStep(...)` wrapper. Owner: K06 |
| [`test_step_records.py:11`](../../../tests/harness/wiring/steps/test_step_records.py#L11) | The test settings put the explainer on `light`/`low`, the real file on `mid`/`medium`. Match the real tier. Owner: K04 |
