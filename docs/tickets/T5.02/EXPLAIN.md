# 🎫 T5.02: Agent runs through each AI coding tool's headless mode

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The orchestrator turns a task of a given agent kind into an agent request with the right tier and tool limits, and never names a tool.
- It runs that request through the adapter of any AI coding tool (Claude Code, Codex, Gemini CLI, Cursor), with a timeout, and reads the answer back as an agent result.
- A tool that is missing, has no headless mode or gives an unreadable answer raises a named error that says the tool and the fix, never a crash.
- Cursor's agent now runs as `grok -p` with the prompt on standard input (Proposed until Q9 is answered).

## 🏗️ How it works

1. **Build the request:** [`AgentRunRequestBuilder.build`](../../../src/hscaffold/orchestrator/agent_runs/agent_run_request.py#L88) asks the tier of the kind in [`tier_for`](../../../src/hscaffold/orchestrator/agent_runs/agent_run_request.py#L60) (table [`KIND_TIERS`](../../../src/hscaffold/orchestrator/agent_runs/agent_run_request.py#L23-L37)) and its tools in [`tools_for`](../../../src/hscaffold/orchestrator/agent_runs/agent_run_request.py#L73): the planner and the reviewer ([`READ_ONLY_KINDS`](../../../src/hscaffold/orchestrator/agent_runs/agent_run_request.py#L38)) get read and search only.
2. **Check the tool:** [`AgentRunner.run_agent`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L281) first calls [`_check_available`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L76), which refuses a missing executable or a tool with no headless mode with `SEAgentUnavailable` through [`_unsupported`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L62).
3. **Report the lacks:** [`_run_lacks`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L101) keeps the adapter's lacks of tiers, tool limits and structured output, each logged at warning.
4. **Ask for the command:** [`_command`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L112) calls the adapter's `headless_command`; an unknown tier or missing headless mode becomes `SEAgentUnavailable`.
5. **Start the process:** [`_start`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L129) copies `os.environ`, adds the command's environment, and starts it in a new process group (Windows, [line 146](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L146)) or a new session (other systems, [line 158](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L158)). An `OSError` becomes `SEAgentUnavailable`.
6. **Wait within the timeout:** [`_communicate`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L204) sends the prompt on standard input and waits for `timeout_s`. On expiry it calls `_stop` and raises `SEAgentTimeout`.
7. **Stop a timed-out run:** [`_stop`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L177) runs `taskkill /F /T` then `process.kill()` on Windows ([lines 188-195](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L188-L195)), `os.killpg` elsewhere ([line 198](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L198)), then reaps with `communicate()` ([line 201](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L201)) so a grandchild holding the pipes cannot keep the run waiting.
8. **Read the answer back:** [`_read`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L232) asks the adapter's `read_output`; failure becomes `SEAgentOutputUnreadable`. [`_status_of`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L261) takes `done`, `blocked` or `failed` from the structured answer, and `done` when none.
9. **Return the result:** `run_agent` builds an [`AgentResult`](../../../src/hscaffold/models/agent_runs/results/result.py#L26) from [line 303](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L303) with the task id, status, output, UTC times and lacks.
10. **Cursor:** [`CursorAdapter._headless_command`](../../../src/hscaffold/adapters/ai/cursor/cursor.py#L217) builds `[executable, "-p"]` with the prompt on stdin, from [`PROMPT_OPTION`](../../../src/hscaffold/adapters/ai/cursor/cursor.py#L55).

```mermaid
flowchart LR
  B[AgentRunRequestBuilder] --> R[AgentRunner.run_agent]
  R --> A[adapter: check, command, read_output]
  R --> P[subprocess with timeout]
  P --> S[_stop on timeout]
  R --> X[AgentResult]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/adapters/ai/cursor/README.md`](../../../src/hscaffold/adapters/ai/cursor/README.md) | Modified | [20](../../../src/hscaffold/adapters/ai/cursor/README.md#L20), [124-130](../../../src/hscaffold/adapters/ai/cursor/README.md#L124), [141](../../../src/hscaffold/adapters/ai/cursor/README.md#L141), [192-193](../../../src/hscaffold/adapters/ai/cursor/README.md#L192) | +11 | −6 |
| [`src/hscaffold/adapters/ai/cursor/cursor.py`](../../../src/hscaffold/adapters/ai/cursor/cursor.py) | Modified | [25](../../../src/hscaffold/adapters/ai/cursor/cursor.py#L25), [49](../../../src/hscaffold/adapters/ai/cursor/cursor.py#L49), [55](../../../src/hscaffold/adapters/ai/cursor/cursor.py#L55), [218](../../../src/hscaffold/adapters/ai/cursor/cursor.py#L218), [227-230](../../../src/hscaffold/adapters/ai/cursor/cursor.py#L227), [232-233](../../../src/hscaffold/adapters/ai/cursor/cursor.py#L232) | +10 | −3 |
| [`src/hscaffold/models/agent_runs/enums.py`](../../../src/hscaffold/models/agent_runs/enums.py) | Modified | [7-56](../../../src/hscaffold/models/agent_runs/enums.py#L7) | +50 | −0 |
| [`src/hscaffold/models/agent_runs/results/__init__.py`](../../../src/hscaffold/models/agent_runs/results/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/models/agent_runs/results/exceptions/__init__.py`](../../../src/hscaffold/models/agent_runs/results/exceptions/__init__.py) | Added | [1-23](../../../src/hscaffold/models/agent_runs/results/exceptions/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/models/agent_runs/results/exceptions/agent_result_exceptions.py`](../../../src/hscaffold/models/agent_runs/results/exceptions/agent_result_exceptions.py) | Added | [1-35](../../../src/hscaffold/models/agent_runs/results/exceptions/agent_result_exceptions.py#L1) | +35 | −0 |
| [`src/hscaffold/models/agent_runs/results/result.py`](../../../src/hscaffold/models/agent_runs/results/result.py) | Added | [1-222](../../../src/hscaffold/models/agent_runs/results/result.py#L1) | +222 | −0 |
| [`src/hscaffold/orchestrator/README.md`](../../../src/hscaffold/orchestrator/README.md) | Modified | [21-23](../../../src/hscaffold/orchestrator/README.md#L21), [53-54](../../../src/hscaffold/orchestrator/README.md#L53), [80-82](../../../src/hscaffold/orchestrator/README.md#L80), [103-106](../../../src/hscaffold/orchestrator/README.md#L103), [244-280](../../../src/hscaffold/orchestrator/README.md#L244), [287-288](../../../src/hscaffold/orchestrator/README.md#L287), [301-305](../../../src/hscaffold/orchestrator/README.md#L301), [369-373](../../../src/hscaffold/orchestrator/README.md#L369) | +61 | −5 |
| [`src/hscaffold/orchestrator/agent_runs/__init__.py`](../../../src/hscaffold/orchestrator/agent_runs/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/orchestrator/agent_runs/agent_run.py`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py) | Added | [1-312](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L1) | +312 | −0 |
| [`src/hscaffold/orchestrator/agent_runs/agent_run_request.py`](../../../src/hscaffold/orchestrator/agent_runs/agent_run_request.py) | Added | [1-110](../../../src/hscaffold/orchestrator/agent_runs/agent_run_request.py#L1) | +110 | −0 |
| [`src/hscaffold/orchestrator/agent_runs/exceptions/__init__.py`](../../../src/hscaffold/orchestrator/agent_runs/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/orchestrator/agent_runs/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py`](../../../src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py) | Added | [1-38](../../../src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py#L1) | +38 | −0 |
| [`tests/adapters/ai/cursor/cursor/test_cursor_headless.py`](../../../tests/adapters/ai/cursor/cursor/test_cursor_headless.py) | Modified | [17](../../../tests/adapters/ai/cursor/cursor/test_cursor_headless.py#L17), [37](../../../tests/adapters/ai/cursor/cursor/test_cursor_headless.py#L37), [46](../../../tests/adapters/ai/cursor/cursor/test_cursor_headless.py#L46), [50](../../../tests/adapters/ai/cursor/cursor/test_cursor_headless.py#L50), [89-97](../../../tests/adapters/ai/cursor/cursor/test_cursor_headless.py#L89) | +13 | −3 |
| [`tests/contracts/.graphify/GRAPH_REPORT.md`](../../../tests/contracts/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +45 | −37 |
| [`tests/contracts/.graphify/graph.svg`](../../../tests/contracts/.graphify/graph.svg) | Modified | 🔄 generated | +10481 | −8832 |
| [`tests/contracts/README.md`](../../../tests/contracts/README.md) | Modified | [27-29](../../../tests/contracts/README.md#L27), [160-166](../../../tests/contracts/README.md#L160), [282-318](../../../tests/contracts/README.md#L282), [384-388](../../../tests/contracts/README.md#L384), [443-446](../../../tests/contracts/README.md#L443), [474-482](../../../tests/contracts/README.md#L474) | +65 | −1 |
| [`tests/contracts/ai_adapters/headless/conftest.py`](../../../tests/contracts/ai_adapters/headless/conftest.py) | Added | [1-133](../../../tests/contracts/ai_adapters/headless/conftest.py#L1) | +133 | −0 |
| [`tests/contracts/ai_adapters/headless/stand_in_tool.py`](../../../tests/contracts/ai_adapters/headless/stand_in_tool.py) | Added | [1-69](../../../tests/contracts/ai_adapters/headless/stand_in_tool.py#L1) | +69 | −0 |
| [`tests/contracts/ai_adapters/headless/test_headless_contract.py`](../../../tests/contracts/ai_adapters/headless/test_headless_contract.py) | Added | [1-136](../../../tests/contracts/ai_adapters/headless/test_headless_contract.py#L1) | +136 | −0 |
| [`tests/contracts/ai_adapters/headless/test_headless_unavailable.py`](../../../tests/contracts/ai_adapters/headless/test_headless_unavailable.py) | Added | [1-43](../../../tests/contracts/ai_adapters/headless/test_headless_unavailable.py#L1) | +43 | −0 |
| [`tests/exceptions/test_exception_catalog.py`](../../../tests/exceptions/test_exception_catalog.py) | Modified | [47-48](../../../tests/exceptions/test_exception_catalog.py#L47) | +2 | −0 |
| [`tests/models/agent_runs/results/test_result.py`](../../../tests/models/agent_runs/results/test_result.py) | Added | [1-178](../../../tests/models/agent_runs/results/test_result.py#L1) | +178 | −0 |
| [`tests/models/agent_runs/test_enums.py`](../../../tests/models/agent_runs/test_enums.py) | Modified | [11](../../../tests/models/agent_runs/test_enums.py#L11), [27-40](../../../tests/models/agent_runs/test_enums.py#L27), [42-57](../../../tests/models/agent_runs/test_enums.py#L42), [61](../../../tests/models/agent_runs/test_enums.py#L61), [67](../../../tests/models/agent_runs/test_enums.py#L67), [75-76](../../../tests/models/agent_runs/test_enums.py#L75), [81-82](../../../tests/models/agent_runs/test_enums.py#L81), [86-89](../../../tests/models/agent_runs/test_enums.py#L86) | +41 | −4 |
| [`tests/orchestrator/agent_runs/conftest.py`](../../../tests/orchestrator/agent_runs/conftest.py) | Added | [1-67](../../../tests/orchestrator/agent_runs/conftest.py#L1) | +67 | −0 |
| [`tests/orchestrator/agent_runs/exceptions/test_agent_run_errors.py`](../../../tests/orchestrator/agent_runs/exceptions/test_agent_run_errors.py) | Added | [1-42](../../../tests/orchestrator/agent_runs/exceptions/test_agent_run_errors.py#L1) | +42 | −0 |
| [`tests/orchestrator/agent_runs/stand_in_ai_tool.py`](../../../tests/orchestrator/agent_runs/stand_in_ai_tool.py) | Added | [1-83](../../../tests/orchestrator/agent_runs/stand_in_ai_tool.py#L1) | +83 | −0 |
| [`tests/orchestrator/agent_runs/stand_in_output.py`](../../../tests/orchestrator/agent_runs/stand_in_output.py) | Added | [1-28](../../../tests/orchestrator/agent_runs/stand_in_output.py#L1) | +28 | −0 |
| [`tests/orchestrator/agent_runs/test_agent_run.py`](../../../tests/orchestrator/agent_runs/test_agent_run.py) | Added | [1-194](../../../tests/orchestrator/agent_runs/test_agent_run.py#L1) | +194 | −0 |
| [`tests/orchestrator/agent_runs/test_agent_run_request.py`](../../../tests/orchestrator/agent_runs/test_agent_run_request.py) | Added | [1-95](../../../tests/orchestrator/agent_runs/test_agent_run_request.py#L1) | +95 | −0 |
| [`tests/orchestrator/test_tool_neutrality.py`](../../../tests/orchestrator/test_tool_neutrality.py) | Added | [1-43](../../../tests/orchestrator/test_tool_neutrality.py#L1) | +43 | −0 |
| **31 files** | | | **+12645** | **−8891** |
<!-- /changes -->

- [`src/hscaffold/orchestrator/agent_runs/agent_run.py`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py), lines [`33-312`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L33-L312): the `AgentRunner`, steps 2 to 9 above.
- [`src/hscaffold/orchestrator/agent_runs/agent_run_request.py`](../../../src/hscaffold/orchestrator/agent_runs/agent_run_request.py), lines [`12-110`](../../../src/hscaffold/orchestrator/agent_runs/agent_run_request.py#L12-L110): the request builder, with the tier table of BR-F5-10.
- [`src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py`](../../../src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py), lines [`7-38`](../../../src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py#L7-L38) and its [`__init__.py`](../../../src/hscaffold/orchestrator/agent_runs/exceptions/__init__.py): `SEAgentRunError` and its three subclasses, each carrying the task id, the tool, the cause and the fix.
- [`src/hscaffold/models/agent_runs/enums.py`](../../../src/hscaffold/models/agent_runs/enums.py), lines [`7-55`](../../../src/hscaffold/models/agent_runs/enums.py#L7-L55): `AgentKind` and `AgentStatus`.
- [`src/hscaffold/models/agent_runs/results/result.py`](../../../src/hscaffold/models/agent_runs/results/result.py), lines [`26-222`](../../../src/hscaffold/models/agent_runs/results/result.py#L26-L222), with its [exceptions](../../../src/hscaffold/models/agent_runs/results/exceptions/agent_result_exceptions.py): the `AgentResult` model and the validators that refuse a bad field.
- [`src/hscaffold/adapters/ai/cursor/cursor.py`](../../../src/hscaffold/adapters/ai/cursor/cursor.py), lines [`25`](../../../src/hscaffold/adapters/ai/cursor/cursor.py#L25), [`49`](../../../src/hscaffold/adapters/ai/cursor/cursor.py#L49), [`55`](../../../src/hscaffold/adapters/ai/cursor/cursor.py#L55) and [`217-233`](../../../src/hscaffold/adapters/ai/cursor/cursor.py#L217-L233): the `grok -p` command line, replacing the bare executable. Its [README](../../../src/hscaffold/adapters/ai/cursor/README.md) follows.
- [`src/hscaffold/orchestrator/README.md`](../../../src/hscaffold/orchestrator/README.md), lines [`245-260`](../../../src/hscaffold/orchestrator/README.md#L245-L260): the agent runs section, with the per-system stop.
- [`tests/orchestrator/agent_runs/`](../../../tests/orchestrator/agent_runs/test_agent_run.py): the runner against a stand-in adapter ([`test_agent_run.py`](../../../tests/orchestrator/agent_runs/test_agent_run.py), including the grandchild test at [line 166](../../../tests/orchestrator/agent_runs/test_agent_run.py#L166) and its [fixture](../../../tests/orchestrator/agent_runs/conftest.py#L62)), the [builder](../../../tests/orchestrator/agent_runs/test_agent_run_request.py), the [errors](../../../tests/orchestrator/agent_runs/exceptions/test_agent_run_errors.py), and two stand-ins ([`stand_in_ai_tool.py`](../../../tests/orchestrator/agent_runs/stand_in_ai_tool.py), [`stand_in_output.py`](../../../tests/orchestrator/agent_runs/stand_in_output.py)).
- [`tests/orchestrator/test_tool_neutrality.py`](../../../tests/orchestrator/test_tool_neutrality.py): scans the orchestrator so that no file names a tool or imports an adapter but the interface.
- [`tests/contracts/ai_adapters/headless/`](../../../tests/contracts/ai_adapters/headless/test_headless_contract.py): the contract suite, with a real stand-in executable per tool ([`stand_in_tool.py`](../../../tests/contracts/ai_adapters/headless/stand_in_tool.py), [`conftest.py`](../../../tests/contracts/ai_adapters/headless/conftest.py), [`test_headless_unavailable.py`](../../../tests/contracts/ai_adapters/headless/test_headless_unavailable.py)); its [README](../../../tests/contracts/README.md) and graph are updated.
- [`tests/models/agent_runs/results/test_result.py`](../../../tests/models/agent_runs/results/test_result.py), [`tests/models/agent_runs/test_enums.py`](../../../tests/models/agent_runs/test_enums.py), [`tests/adapters/ai/cursor/cursor/test_cursor_headless.py`](../../../tests/adapters/ai/cursor/cursor/test_cursor_headless.py) and [`tests/exceptions/test_exception_catalog.py`](../../../tests/exceptions/test_exception_catalog.py): tests of the model, the enums, the Cursor command and the exception catalogue.
- The `.graphify` files of the touched folders are regenerated.

## 🧪 How to test it

```bash
uv run pytest tests/orchestrator/agent_runs tests/orchestrator/test_tool_neutrality.py tests/models/agent_runs -n 2
uv run pytest tests/contracts/ai_adapters/headless tests/adapters/ai/cursor -n 2
```

The first shows the runner, the builder, the timeout and the model; the second the command line of each tool against its stand-in.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 9280 passed, 13 skipped (Linux only).
- [verdict](tests-evidences/verdict.json): every check passed.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt), [mypy](tests-evidences/mypy.txt).
- [onto develop](tests-evidences/onto-develop.txt), [ticket refs](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/orchestrator/agent_runs/agent_run.py`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py), [`tests/orchestrator/agent_runs/test_agent_run.py`](../../../tests/orchestrator/agent_runs/test_agent_run.py) | `_start` gives the agent a full copy of `os.environ`. Once the credential store exists, remove the engine's `HSCAFFOLD_*_TOKEN` variables from it and test that a token variable does not reach the stand-in. For now no store or token variable exists and the names are Proposed. |
| [`tests-evidences/pytest.txt`](tests-evidences/pytest.txt) | The only evidence is the Linux run. Label the pull request `full-matrix` so that `ci.yml` runs the headless suite on windows-latest and macos-latest before the merge. The `.cmd` launcher and the `%*` passing of comma-separated tool lists are tested only on Windows. |
| [`src/hscaffold/orchestrator/agent_runs/agent_run.py`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py) | `AgentRunner` starts and stops a subprocess but is neither a `Runnable` nor built by a factory, unlike `FixedCommand` beside it, and its private `_start` and `_stop` look like the lifecycle names. Decide whether `run_agent` stays a plain service (as I-T06-01 names it) or becomes a `Runnable`, and record it in [IMPLEMENTATION.md](IMPLEMENTATION.md). |
| [`docs/specs/07-questions/`](../../specs/07-questions/README.md) | Nothing checks sign-in before the start. A tool that is not signed in starts and ends as `SEAgentOutputUnreadable`, never as a pass. Accepted as the conservative assumption. Ask the owner, in a question page, how each tool's sign-in should be probed. |
| [`tests/orchestrator/agent_runs/test_agent_run.py`](../../../tests/orchestrator/agent_runs/test_agent_run.py) | The first timeout test checks only the direct child. Add a POSIX case that checks the grandchild is gone after `SEAgentTimeout`, sharing the grandchild fixture. |
| [`tests/orchestrator/agent_runs/conftest.py`](../../../tests/orchestrator/agent_runs/conftest.py), [`tests/orchestrator/agent_runs/test_agent_run.py`](../../../tests/orchestrator/agent_runs/test_agent_run.py) | On Windows, `Popen` defaults to `close_fds=True`, so the grandchild may not inherit the outer stdout pipe and the test may pass without `taskkill`. Start the grandchild with `stdout=sys.stdout, stderr=sys.stderr, close_fds=False`, then confirm on windows-latest (`full-matrix`) that the test fails when the `taskkill` call is removed. On Linux and macOS it passes either way. |
| [`src/hscaffold/orchestrator/agent_runs/agent_run.py`](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py) | The `taskkill` call has no timeout and no `OSError` guard ([line 189](../../../src/hscaffold/orchestrator/agent_runs/agent_run.py#L189)). Add `timeout=` and log a WARNING on `OSError` or `TimeoutExpired`, then go on to `process.kill()`. |
| [`src/hscaffold/orchestrator/README.md`](../../../src/hscaffold/orchestrator/README.md) | Step 4 breaks its line mid-sentence and step 5 runs past 120 characters. Re-wrap both to the README's width. |
