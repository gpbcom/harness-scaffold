# 🎫 T3.15: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The verdict, its exit code and the checks of a passing run stay as today ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), criterion 6 of [TICKET.md](TICKET.md)).
- One verdict file, read in pages that never cut a check, with routes that repeat ([REQ-T06-12](../../specs/03-technical/t06-orchestrator/requirements/req-t06-12-the-done-check-writes-one-verdict-file.md)).
- A skipped or timed-out check is never a pass (criterion 4).
- Harness code follows AGENT.md (TKT-33): one class per file, a log before each `raise`, nothing at module level, no `Any`.
- A file that cannot be read must not stop the run (D47).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the workflow gets its verdict | Run the verifier, then read the file, fall back to the report | Read the file alone | One extra agent call per round |
| [📜 D2](#d2) | A verifier with no report | Return null before reading the file | Read the file anyway | A stale file is still trusted when the verifier reports without running checks |
| [📜 D3](#d3) | Unreadable pages | All or nothing, null on any failure | Keep a partial verdict | Falls back to the report more often |
| [📜 D4](#d4) | How a page is cut | Whole checks within a size, first always taken | Cut by characters | Size is approximate |
| [📜 D5](#d5) | Recording entries | `judge` wraps `_decide` and appends | Entry at each return, or try/finally | One extra method |
| [📜 D6](#d6) | When the file is written | `write_verdict` called by each path before returning | Write in the command or in `verdict_of` | Three call sites |
| [📜 D7](#d7) | Reused runs | Synthetic PASSED and SKIPPED entries | Write only the new entries | Entries without command or output |
| [📜 D8](#d8) | When the old file is cleared | Right after ticket validation | Only before running checks | A reused run also loses the old file |
| [📜 D9](#d9) | Which worktree is kept | Latest marker time per task or tree, verdict reopened only if deletable | Always rewrite the last verdict | Reloads ticket state per candidate |
| [📜 D10](#d10) | Failures of an entry | Slice of `self.failures` added during the call | `_decide` returns them | None noted |
| [📜 D11](#d11) | Routes | Read back from the file | Recompute from entries | A file read |
| [📜 D12](#d12) | Logging before raises | Inline `logger.error` | A shared `_fail` helper | Two repeated lines |
| [📜 D13](#d13) | Tests | Real objects in `tmp_path`, module-level or private helpers, whole-workflow simulator | Fakes, a helpers file, isolated function tests | Coarser failures |

## <a id="d1"></a>📜 D1: Where the workflow gets its verdict

**Chosen:** run the verifier agent, then read the file · **Where:** [`ticket-run.js:322`](../../../.claude/workflows/ticket-run.js#L322) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Verifier then file, report as fallback | `verifyPrompt`, the VERDICT schema and the agent call stay as they are (D47); the file is authoritative when it reads | One agent call per round |
| Read the file alone | One call fewer | Changes today's flow; no fallback |
| Read the file only when the report says failed | Cheaper on a pass | A pass would still rest on the report |

**Trade-off:** one agent call per round for unchanged behaviour.

**Revisit when:** the verdict file records the tree it judged (see the follow-ups of [EXPLAIN.md](EXPLAIN.md)).

## <a id="d2"></a>📜 D2: A verifier with no report

**Chosen:** return null before `verdictFromFile` · **Where:** [`ticket-run.js:324`](../../../.claude/workflows/ticket-run.js#L324) · **Source:** FIX-K13+K05, review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Null at once | Restores the old stop with "the verifier did not report"; an earlier tree's file cannot pass the ticket | Does not cover a verifier that reports without running `checks.py` |
| Have `verdict.json` record the tree and refuse a mismatch | Closes that case too | Needs changes to `checks.py`, outside the fixer's files |

**Trade-off:** a minimal fix that closes the two cases of the blocking finding.

**Revisit when:** the follow-up on the recorded tree is taken.

## <a id="d3"></a>📜 D3: Unreadable pages

**Chosen:** collect every page first; null on an unreadable page, a non-increasing `next_offset` or more than `VERDICT_PAGES_MAX` pages · **Where:** [`ticket-run.js:300`](../../../.claude/workflows/ticket-run.js#L300) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ All or nothing | A partial file could hide failures and pass a bad tree; no endless loop | More fallbacks to the report |
| Page by page, keep a partial result | Uses what was read | Risk named above |

**Trade-off:** safety over reuse of a partial read. **Revisit when:** a page count check against `total` is added (follow-up).

## <a id="d4"></a>📜 D4: How a page is cut

**Chosen:** one pass taking whole checks while the sum of `len(json.dumps(check))` fits, always the first · **Where:** [`verdict_file.py:130`](../../../.claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py#L130) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Whole checks | Never cuts a check (criterion 2) | Size approximates the printed page |
| Cut by characters | Exact size | Cuts checks |
| Count the indented file | Closer to the file | Not what the interface says |

**Trade-off:** approximate size. **Revisit when:** a runner truncates pages (a smaller `PAGE_SIZE_CHARS`, [`verdict_file.py:35`](../../../.claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py#L35)).

## <a id="d5"></a>📜 D5: Recording entries

**Chosen:** old body moved to `_decide`, `judge` appends the entry · **Where:** [`ticket_checks.py:169`](../../../.claude/scripts/bootstrap_harness/checks/ticket_checks.py#L169) · **Source:** K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Wrapper | Verdict logic unchanged (criterion 6); entry built once | One more method |
| Entry at each return | No new method | Repeated at every return |
| try/finally | Always records | Records on exceptions too |

**Trade-off:** one method. **Revisit when:** `_decide` is reworked.

## <a id="d6"></a>📜 D6: When the file is written

**Chosen:** public `write_verdict`, called by each path before it returns · **Where:** [`ticket_verifier.py:172`](../../../.claude/scripts/bootstrap_harness/checks/ticket_verifier.py#L172) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Each path calls it | `verdict_of` stays pure, so the printed verdict is unchanged | Three call sites |
| Write in the command | One site | The command would need the entries |
| Write in `verdict_of` | One site | Side effect in a pure method |

**Trade-off:** three calls. **Revisit when:** a fourth path is added.

## <a id="d7"></a>📜 D7: Reused runs

**Chosen:** reused passes become PASSED entries, not-applicable strings SKIPPED, split on the first `: ` · **Where:** [`ticket_verifier.py:230`](../../../.claude/scripts/bootstrap_harness/checks/ticket_verifier.py#L230) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Synthetic entries | The file keeps the earlier verdict's checks | No command or output |
| Write only the new entries | Simple | The file would lose earlier checks |

**Trade-off:** entries are synthetic. **Revisit when:** the reuse record holds commands.

## <a id="d8"></a>📜 D8: When the old file is cleared

**Chosen:** right after validation, before develop and reuse · **Where:** [`checks_command.py:273`](../../../.claude/scripts/bootstrap_harness/checks/commands/checks_command.py#L273) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Early | No old verdict survives a run, even a killed one | A reused run clears too (it rewrites it) |
| Only before running checks | Keeps the file on reuse | An old file can survive |

**Trade-off:** none beyond the above. **Revisit when:** the clearing test of the follow-ups shows a problem.

## <a id="d9"></a>📜 D9: Which worktree is kept

**Chosen:** group by `(ticket, task)` or `(ticket, tree)`, take `max` of (marker mtime, path); reopen the verdict only when deletable; `_candidate` helper; open ids read once · **Where:** [`task_worktrees.py:164`](../../../.claude/scripts/bootstrap_harness/tickets/cleanup/task_worktrees.py#L164) · **Source:** K14, K15

| Option | For | Against |
| --- | --- | --- |
| ✅ Single pass, float mtime | Simple; matches the test's `utime` granularity | Ticket state reloaded per candidate |
| Sort then dedupe, or `mtime_ns` | Finer ordering | Not needed here |
| Always rewrite the last verdict | Simpler | An open verdict would lose its own reason (D47) |

For `clean`, kept worktrees print before the cleaner runs, dry run or not ([`branch_verdicts.py:94`](../../../.claude/scripts/bootstrap_harness/tickets/cleanup/branch_verdicts.py#L94)), so what is protected is always shown (K15).

**Trade-off:** a small repeated read. **Revisit when:** cleanup is slow with many worktrees.

## <a id="d10"></a>📜 D10: Failures of an entry

**Chosen:** `tuple(self.failures[start:])` · **Where:** [`ticket_checks.py:187`](../../../.claude/scripts/bootstrap_harness/checks/ticket_checks.py#L187) · **Source:** K09, K08

| Option | For | Against |
| --- | --- | --- |
| ✅ Slice of the list | Return values of `_decide` unchanged | Relies on the list growing during the call |
| `_decide` returns them | Explicit | Changes today's return values |

Failures are a tuple of dicts so the frozen entry stays hashable ([`check_entry.py:30`](../../../.claude/scripts/bootstrap_harness/checks/models/check_entry.py#L30)). **Trade-off:** a less typed dict. **Revisit when:** a typed failure model exists.

## <a id="d11"></a>📜 D11: Routes read from the file

**Chosen:** `routes` reads the file · **Where:** [`verdict_file.py:181`](../../../.claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py#L181) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Read the file | Same file, same routes (criterion 3) | A file read |
| Recompute from entries | No read | Routes could differ from the pages |

**Trade-off:** a read. **Revisit when:** never needed unless reads become costly.

## <a id="d12"></a>📜 D12: Logging before raises

**Chosen:** inline `logger.error` before each `raise` · **Where:** [`verdict_file.py:107`](../../../.claude/scripts/bootstrap_harness/checks/verdicts/verdict_file.py#L107) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline | The raise-log scanner sees the log before each raise | Two lines repeated |
| A `_fail` helper | Less repetition | The scanner would not see it |

**Trade-off:** repetition. **Revisit when:** the scanner learns helpers.

## <a id="d13"></a>📜 D13: How the tests are built

**Chosen:** real `TicketChecks`, files in `tmp_path`, a whole-workflow simulator for routing, page loops that follow `next_offset`, helpers as module-level functions or private test methods · **Where:** [`test_verdict_entries.py:22`](../../../tests/harness/checks/verdicts/test_verdict_entries.py#L22), [`test_verdict_pages_routing.py:60`](../../../tests/harness/workflows/verdict_pages/test_verdict_pages_routing.py#L60) · **Source:** K01 to K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Real objects, end to end | No mocks (AGENT.md); tests check invariants, not exact page lengths | Coarser failures; cannot pin `VERDICT_PAGES_MAX` |
| A `helpers.py` or fixtures | Shared helpers | An extra file in a folder near the five-file limit |
| `verdictFromFile` alone | Finer failures | Depends on the function's internals |

K02 and K03 note that module-level helpers in a test file may be flagged by the module-level-code rule; the conventions tests pass (221). **Trade-off:** coarser failures. **Revisit when:** a cap test is added (follow-up).

## 🧐 Assumptions behind the choices

None.
