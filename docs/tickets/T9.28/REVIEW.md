# 🎫 T9.28: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T9.28`

## 🆕 What changed

- `process-runnable` now refuses network calls (urlopen, http.client, httpx, asyncio streams, socket) anywhere outside an `AsyncRunnable`, and threads, pools, `to_thread` and `run_in_executor` anywhere but `TelemetryWorker` (matched by path and name, even inside a runnable). It reads `packaging/` as well as `src/hscaffold/`.
- New `agent-run-path` rule (outside `engine/`, nothing calls `AgentRunFactory`, `AgentRun` or `AgentRequest`; `module/` names neither `AgentTier` nor `AgentTool` and holds no `TIER`) and new `async-sleep` rule (no `time.sleep` in an `async def`). Both match calls through a shared `CallTarget` import resolver.
- A `ConventionRule` can now have several forms, each in its own folder `fixtures/<rule>/<form>/` with its own culprit and tested on its own. The three rules have 16, 6 and 2 forms.
- The 14 existing breaches are removed with no exemption:
  - work that used threads now runs on the event loop: the scratch areas, the release files, the assignee's questions, and `TicketStatus`, which now awaits Git;
  - the finish lock is awaited with the new `FileLock.wait`;
  - the webhook sends through `HttpExchange`.
- The wheel installer runs `PackageDownload` and `PackagingProcess`, both new in `core/packaging/` (`RegistryListing` is now built on `PackagingProcess`). The marketplace bundle carries those standard-library-only engine files beside `wheel.py`.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Each network-call form outside an `AsyncRunnable` fails, naming file and line, one fixture per form | `test_broken_fixtures.py::test_a_broken_fixture_fails_its_rule_once_and_names_the_file[process-runnable]` (forms urlopen … create-connection); tests-evidences/pytest.txt | ✅ Pass |
| 2. Threads, pools, `to_thread` and `run_in_executor` fail everywhere but in `TelemetryWorker`, which the rule names | same test (forms thread, thread-pool, process-pool, to-thread, run-in-executor; the thread form includes an allowed `TelemetryWorker`); `ProcessScanner.THREAD_OWNER` | ✅ Pass |
| 3. `packaging/` is read like `src/hscaffold/`, and a new folder is covered with no change to the tests | `RuleScanner.packaging_files`, form packaging-process (`packaging/release/`), async-sleep form imported-sleep | ✅ Pass |
| 4. `agent-run-path` fails a call outside `engine/` and `AgentTier`/`AgentTool` in `module/`, with fixtures | forms run-factory, run, request, tier, tool | ✅ Pass |
| 5. A `module/` class holds no `TIER` and names neither kind | form tier-constant; `test_repository_conventions.py` | ✅ Pass |
| 6. `time.sleep` in an `async def` fails `async-sleep` | forms time-sleep, imported-sleep | ✅ Pass |
| 7. Each fixture fails once and names its file; develop has no breach | `test_broken_fixtures.py`, `test_repository_conventions.py`, tests-evidences/onto-develop.txt, pytest.txt (58652 passed) | ✅ Pass |
| 8. `AGENT.md` has a row for each of the three rules, with scanner and fixture | `test_agent_md.py`; `AGENT.md` rules table | ✅ Pass |

## 🔦 Look at first

- **The scanner logic.** A thread is refused even inside a runnable, and the only exemption is `TelemetryWorker` at its exact path. Process and network calls are judged per top-level class: `tests/convention/scanner/lifecycle/process.py` (`_refusal`, `_file_breaches`) and `tests/convention/scanner/call/target.py`.
- **Secrets.** The webhook address is a keyring secret. It now goes to `HttpExchange`, which never logs the address. The sink keeps `from None` and logs only the error type: `src/hscaffold/engine/orchestrator/notify/sink/webhook/webhook.py`.
- **The installer bundle.** `wheel.py` now imports `hscaffold.core.packaging.*` from the `scripts/hscaffold/` folder the bundle carries. `ENGINE_FILES` must stay standard-library only, and `test_the_script_and_the_engine_files_it_carries_import_only_the_standard_library_and_one_another` and the `python -S` run check it: `packaging/marketplaces/plugin.py`, `packaging/marketplaces/wheel.py`, `src/hscaffold/core/packaging/download/download.py`, `src/hscaffold/core/packaging/process/process.py`.
- **Blocking work now on the loop.** The assignee's questions and the full-project digest of `UnisolatedFolder` now block the event loop while they run. You approved this trade-off in the plan: `src/hscaffold/module/ticket/assignee/assignee.py`, `src/hscaffold/engine/orchestrator/worktree/scratch/unisolated/unisolated.py`.
- **A public API change.** `TicketStatus.record_stop` and `sources` are now coroutines. `status()` is their only caller: `src/hscaffold/module/ticket/progress/status/status.py`.

## 🧐 Assumptions accepted

- The rule names come from the proposed REQs: accepted as the conservative reading.
- No exemption beyond `TelemetryWorker`; threads are removed, not wrapped: accepted, because you decided it in the plan and it matches REQ-T01-10 criterion 2 and D59.
- The bundle carries the standard-library engine files, and `PackageDownload` uses urllib: accepted, because the installer runs before httpx exists and `python -S` proves it works.
- In the webhook, a status of 300 or more is a failed sink and `trust_env=True`: accepted. It is pinned in the plan and tested.
- `TIER` means a class-level constant, and names are matched exactly: accepted, as the conservative reading of REQ-T06-21 criterion 7.
- K29 put its sentence on the paragraph's last line: accepted. The content is right; wrapping the line is a follow-up.
- K12 took the count of 62 from the catalogue, summarised the process-runnable row, and left the graph untouched: accepted. The count matches and TKT-29 is respected.
- K09 narrows to `ast.expr`/`ast.stmt`: accepted. It is typed and behaves the same.

## 🔜 Follow-ups

- `tests/convention/README.md`: two items are numbered "3.". "Sixteen ways … reaches the network or starts a thread" leaves out the two process forms, and the `all_files` wording is unclear (K12).
- `AGENT.md`: "Scanners read `src/hscaffold/` and `tests/`" should name `packaging/` too, and the long line should be wrapped (K29).
- `UnisolatedFolder`: digesting the whole project on the loop could later become a child-process runnable (K21).
- `wheel.py`: catching `TimeoutError` is redundant, since it is a subclass of `OSError` (K26).
- The board and ticket READMEs have lines over 120 characters (K28).
