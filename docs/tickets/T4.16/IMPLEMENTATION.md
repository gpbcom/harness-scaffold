# 🎫 T4.16: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A finding never refuses a write on its own, and with no terminal it is a warning with the exit code unchanged (criteria 3 and 4 of [TICKET.md](TICKET.md), D47).
- The person's answer is applied only with their approval (criterion 5, BR-F3-08, D49).
- The scan reads and never runs, and no output holds a secret: a finding names the file and the line only (NFR-SEC-06 and NFR-SEC-02, listed under Budgets touched in [TICKET.md](TICKET.md)).
- The shipped skills and hooks raise only the findings a test lists as accepted (criterion 6).
- A project that sets no new key behaves as today (criterion 7).
- The engine's file-shape rules: one class per file, no module-level code, internal helpers prefixed `_`, a logger per class, docstrings on everything ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Which files the scan reads | By kind: `CI`, `HOOK`, `PERMISSIONS`, `SKILL` | Scan any file whose content declares hooks | Settings files with no hooks are scanned too |
| [📜 D2](#d2) | When the manifest is rebuilt after the review | Only when files were left out | Always build it after the review | One extra manifest build when files are left out |
| [📜 D3](#d3) | Where `Generation` gets its review | `review if review else ScanReview()` in the constructor | A default argument value | Each `Generation` builds a `ScanReview` with its own console |
| [📜 D4](#d4) | What a typed "other" answer does | Read, discarded, file written as it is | Record or apply it | The answer is not recorded yet |
| [📜 D5](#d5) | What the scan logs | Path, counts and skip notices | The check name of each finding | Less detail in the logs |
| [📜 D6](#d6) | How lines and the byte order mark are handled | `splitlines()` and `TextFile` constants | Normalise line ends, or redefine the constants | Splits on other separators too |
| [📜 D7](#d7) | Shape of the terminal flow | Helpers `_warn` and `_ask` under `review` | One long `review` | More methods |
| [📜 D8](#d8) | How the options are printed | One loop with an optional prefix | The first option on its own, then a loop | None worth naming |
| [📜 D9](#d9) | How the shipped files are chosen in the test | An explicit list of settings files | Glob every `.json` of the templates | MCP and config templates are not covered |
| [📜 D10](#d10) | Where the README explains the scan | A section of its own with a flowchart | Fold it into the batch-generation steps | One more diagram |
| [📜 D11](#d11) | How a type is narrowed in a test | `assert console.probe.stdin is not None` | `cast` or `type: ignore` | None |

## <a id="d1"></a>📜 D1: Which files the scan reads

**Chosen:** the kinds `CI`, `HOOK`, `PERMISSIONS` and `SKILL` · **Where:** [`scan.py:31`](../../../src/hscaffold/managed/scans/scan.py#L31) · **Source:** the review fix (FIX-K11+K04+K05+K08+K15)

| Option | For | Against |
| --- | --- | --- |
| ✅ Scan by kind | Simple and predictable. Claude Code and Gemini keep their hooks in settings files, so a team override that adds a `curl ... \| sh` hook to [`.claude/settings.json`](../../../.claude/settings.json) gets a question. A finding asks and never refuses (D47), so an extra file costs little. | Also scans settings and MCP or config files that hold no hooks. |
| Scan any file whose content declares hooks | Narrower. | Needs a parser per format and would miss a hook written in a format it does not recognise. |

**Trade-off:** a few more small files are read per batch, for no hook left unscanned.

**Revisit when:** a shipped `PERMISSIONS` or `CI` file raises findings that are noise, or slash commands (kind `COMMAND`) are brought in, as the review's follow-up asks.

## <a id="d2"></a>📜 D2: When the manifest is rebuilt after the review

**Chosen:** rebuild the entries and the manifest only when files were left out · **Where:** [`generation.py:246-249`](../../../src/hscaffold/managed/generations/generation.py#L246-L249) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Rebuild only when the batch shrank | The whole batch is still validated first, as the brief requires, and the common case builds the manifest once. | One extra build when files are left out. |
| Always build the manifest after the review | One code path. | A batch refused by validation would only be found after the questions were asked. |

**Trade-off:** a second manifest build, only when the person left files out.

**Revisit when:** the manifest build becomes costly enough to matter on large batches. No measure of this is recorded.

## <a id="d3"></a>📜 D3: Where `Generation` gets its review

**Chosen:** `self.review = review if review else ScanReview()` · **Where:** [`generation.py:66`](../../../src/hscaffold/managed/generations/generation.py#L66) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Built in the constructor when none is given | Built per instance, and no caller of `Generation` needs a change (criterion 7). | Each `Generation` builds a `ScanReview` with its own `TerminalConsole`. |
| A default argument value | Shorter. | Built once at definition time and shared, which [`AGENT.md`](../../../AGENT.md) avoids for objects. |

**Trade-off:** the review's questions and warnings bypass the command's console, its probe and its report. The review lists this as a follow-up.

**Revisit when:** the callers (`Upgrade`, `Writer`, `InterviewSkillInstall`) pass their console down, as the follow-up says.

## <a id="d4"></a>📜 D4: What a typed "other" answer does

**Chosen:** the text is read, discarded, and the file is written as it is · **Where:** [`scan_review.py:98-104`](../../../src/hscaffold/managed/scans/scan_review.py#L98-L104) · **Source:** K13 and the review

| Option | For | Against |
| --- | --- | --- |
| ✅ Discard it and say so | Safe: a typed answer changes no file on its own (BR-F3-08). Its text, which may hold a secret, is never logged. The log only gets the chosen option, one of a fixed set ([`scan_review.py:95`](../../../src/hscaffold/managed/scans/scan_review.py#L95)). | D47 says the answer is recorded, and it is not. |
| Log nothing about answers | Nothing can leak. | Loses the trace of which option was chosen. |

**Trade-off:** the answer is not kept. No store for clarification questions exists yet.

**Revisit when:** the clarification-question store exists, then record the answer there, still without logging its text.

## <a id="d5"></a>📜 D5: What the scan logs

**Chosen:** the path, the counts and the skip notices · **Where:** [`scan.py:83`](../../../src/hscaffold/managed/scans/scan.py#L83) and [`scan.py:102`](../../../src/hscaffold/managed/scans/scan.py#L102) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Path, counts, skips | Safer against leaking a secret (NFR-SEC-02). | Less detail in the logs. |
| Log the check name of each finding | More to read when debugging. | More surface to leak, for little use: the findings are already shown to the person. |

**Trade-off:** less detail in the logs, for no line content ever logged.

**Revisit when:** a debugging need appears that the shown questions do not meet.

## <a id="d6"></a>📜 D6: Lines and the byte order mark

**Chosen:** `str.splitlines()` and the `TextFile.BYTE_ORDER_MARK` and `TextFile.ENCODING` constants · **Where:** [`scan.py:67-70`](../../../src/hscaffold/managed/scans/scan.py#L67-L70) and [`scan.py:100`](../../../src/hscaffold/managed/scans/scan.py#L100) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ `splitlines()` and `TextFile`'s constants | Handles LF, CRLF and CR directly, matches the pinned specification, and keeps one source of truth. | Also splits on other separators such as a form feed, and couples the scan to `TextFile`. |
| Normalise line ends with `TextFile`, then split on LF | Splits on line feeds only. | An extra step. |
| Redefine the constants in `SafetyScan` | No coupling. | Two sources of truth. |

**Trade-off:** line numbers follow `splitlines`, which may count a form feed as a line end.

**Revisit when:** a file shows a line number that differs from the editor's.

## <a id="d7"></a>📜 D7: Shape of the terminal flow

**Chosen:** private helpers `_warn` and `_ask`, with `review` as the orchestrator · **Where:** [`scan_review.py:67-105`](../../../src/hscaffold/managed/scans/scan_review.py#L67-L105) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Helpers | Each is short and the internal-helper rules of [`AGENT.md`](../../../AGENT.md) are met. | More methods. |
| One long `review` | One place to read. | Mixes the warning path, the question loop and the confirmation. |

**Trade-off:** three methods instead of one.

**Revisit when:** the flow grows more branches, such as the follow-up that treats the end of input as no terminal.

## <a id="d8"></a>📜 D8: How the options are printed

**Chosen:** one loop with an optional prefix · **Where:** [`scan_question_view.py:62-64`](../../../src/hscaffold/managed/scans/scan_question_view.py#L62-L64) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ One loop, prefix on the first | Shorter, with one format string for both cases. | None worth naming. |
| The first option on its own, then a loop | Explicit. | Two format strings. |

**Trade-off:** none worth naming.

**Revisit when:** the recommended option stops being the first.

## <a id="d9"></a>📜 D9: How the shipped files are chosen in the test

**Chosen:** the settings files are listed by relative path in `SETTINGS` · **Where:** [`test_scan_shipped.py:17`](../../../tests/managed/scans/scan/test_scan_shipped.py#L17) · **Source:** FIX-K11+K04+K05+K08+K15

| Option | For | Against |
| --- | --- | --- |
| ✅ An explicit list | Narrow: it does not drag in unrelated JSON such as `mcp.json`. | Misses the other `PERMISSIONS` files the batch scan now reads (MCP and config templates), which are clean today. |
| Glob every `.json` in the templates | Wider. | Takes in unrelated files. |

**Trade-off:** four clean files are outside the test. The review follow-up proposes selecting by declared kind.

**Revisit when:** a template reads a token such as `${GITHUB_TOKEN}`.

## <a id="d10"></a>📜 D10: Where the README explains the scan

**Chosen:** a new section with its own flowchart, before Errors, and a code-graph paragraph that names `ScanReview` first · **Where:** [`README.md:467-494`](../../../src/hscaffold/managed/README.md#L467-L494) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ A section and a diagram | Keeps the terminal and no-terminal branches readable. The prose follows the redrawn graph's hubs. | One more diagram, and the prose must change if the hubs change. |
| Fold the scan into the batch-generation steps | No new section. | Buries the two branches. |

**Trade-off:** the README has more to keep up to date.

**Revisit when:** the graph's hubs change.

## <a id="d11"></a>📜 D11: Narrowing a type in a test

**Chosen:** `assert console.probe.stdin is not None` · **Where:** [`test_scan_review.py:84`](../../../tests/managed/scans/test_scan_review.py#L84) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ An `assert` | Narrows the type and fails clearly if the probe has no stdin. | None. |
| `cast` or `type: ignore` | Silences the checker. | A `type: ignore` would hide the problem. |

**Trade-off:** none.

**Revisit when:** the probe exposes a typed stdin.

## 🧐 Assumptions behind the choices

- Scanning every `PERMISSIONS` and `CI` file is the conservative choice under REQ-T08-06 and D47: supports [D1](#d1).
- `ACCEPTED` stays empty because the shipped settings files match none of the 17 pinned patterns: supports [D9](#d9).
