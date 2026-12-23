# 🎫 T3.07: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A command class holds no logic and calls a module ([`AGENT.md`](../../../AGENT.md), "The rule that is reversed").
- Every raise is logged at `ERROR` just before, and every class has one file ([`AGENT.md`](../../../AGENT.md), `raise-log` and `one-class-per-file`).
- Exit codes 0, 1 and 2, nothing printed on a clean tree, the folder named `specs.folder` when missing ([TICKET.md](TICKET.md), criteria 1 and 8).
- 1,000 pages in under 10 seconds, NFR-PERF-03, Proposed ([TICKET.md](TICKET.md), budgets touched).
- Every finding on `docs/specs/` is fixed or listed ([TICKET.md](TICKET.md), criterion 9).
- The `SpecFinding` model rejects a line below 1 ([`finding.py`](../../../src/hscaffold/model/spec/check/finding/finding.py)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How to key the known findings | Page, check and message | Add the line number | Repeated findings share one entry |
| [📜 D2](#d2) | Where the command leaves with its exit code | Module returns the code, command calls `_leave` | Handle exit codes in the command | None of note |
| [📜 D3](#d3) | Progress display | `ProgressTracker` on a rich terminal only | Always use the tracker | An extra branch with no test yet |
| [📜 D4](#d4) | Where the template sections are computed | Private `_templates` inside `findings` | Build in `check()`, pass to `findings()` | Templates re-read per `findings` call |
| [📜 D5](#d5) | The line of the footer finding on an empty page | `max(1, len(lines))` | Change `LINE_MIN`, or skip the finding | Reported on a line that is not one |
| [📜 D6](#d6) | How the title is matched to the ID | Whole ID between the boundary patterns | Compare words, or a length check | One regex search per page |
| [📜 D7](#d7) | The duplicate-ID test fixture | A copy named `br-f4-01-other-rule.md` | Change what counts as an ID, or rename the file | None for production |
| [📜 D8](#d8) | How the known-findings file is quoted | JSON-style strings | Hand-quoted YAML | Less pretty |
| [📜 D9](#d9) | How the READMEs were written | Rewrite one, edit two | Edit all three | Mixed method |
| [📜 D10](#d10) | Where the check flow is documented | A subsection of How it works | Business logic only | A longer README |
| [📜 D11](#d11) | Typing the `extra` dicts of the link tests | `Dict[str, Union[str, bytes]]` | Make `judge` take a `Mapping` | None |
| [📜 D12](#d12) | Sorting the findings | A lambda over `ORDER.index` | A sort-key class | None |
| [📜 D13](#d13) | How the empty-page tests assert | Tuples with every line at least 1 | Assert the full list | Weaker assertion |
| [📜 D14](#d14) | The wording of the known-findings count | One sentence naming 119 entries and 121 findings | State only 121 | A longer sentence |
| [📜 D15](#d15) | The README on blank sections and code | Say a code fence counts as content | Drop the sentence, or move it | Sections row longer |
| [📜 D16](#d16) | The README on masking | Limit to links and cited IDs, name the flowchart check | Remove it, or add a table | Less detail |

## <a id="d1"></a>📜 D1: How to key the known findings

**Chosen:** page, check and message · **Where:** [`tests/module/spec/check/repository/test_repository.py:30`](../../../tests/module/spec/check/repository/test_repository.py#L30) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ Page, check, message | An edit elsewhere in a page does not break the test | A repeated finding, for example D377 on two lines of `technical-coverage.md`, is one entry |
| Key on the line as well | Exact | Every edit above a finding changes its line and breaks the test |
| Page and check only | Smaller list | A new finding of the same check on a known page passes unseen |

**Trade-off:** a second identical finding on the same page is hidden.

**Revisit when:** stale entries are reported (see the follow-ups), or the list is shortened by fixing pages.

## <a id="d2"></a>📜 D2: Where the command leaves with its exit code

**Chosen:** `SpecCheckCommand` copies `SpecNewCommand`: it calls `SpecCheck` and `_leave` · **Where:** [`src/hscaffold/command/spec/check.py:58`](../../../src/hscaffold/command/spec/check.py#L58) · **Source:** K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Module returns the code, command leaves | The command holds no logic, as the layout rule requires | None given |
| Handle exit codes in the command | Everything in one place | A branch in a command class breaks `command-logic` |

**Trade-off:** none worth recording.

**Revisit when:** the command gains options such as `--format json` that change the exit.

## <a id="d3"></a>📜 D3: Progress display

**Chosen:** `ProgressTracker` only when the console is not plain, ended `FAILED` before the re-raise · **Where:** [`src/hscaffold/module/spec/check/check.py:93`](../../../src/hscaffold/module/spec/check/check.py#L93) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Tracker on a rich terminal only | Plain output stays exactly the report | An ERROR log is needed before the re-raise for `raise-log`; the branches have no test (follow-up) |
| Always use the tracker | One path | Plain output would no longer be only the report |
| Catch the error inside the tracker | Not stated by the worker | Not stated by the worker |

**Trade-off:** two untested branches.

**Revisit when:** the interactive test of the follow-up is added.

## <a id="d4"></a>📜 D4: Where the template sections are computed

**Chosen:** a private `_templates`, called once per `findings` run · **Where:** [`src/hscaffold/module/spec/check/check.py:69`](../../../src/hscaffold/module/spec/check/check.py#L69) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ `_templates` in `findings` | The pinned signature `findings(tree, config)` takes no mapping, and `findings` stays self-contained | Templates are read again on each call |
| Build in `check()` and pass in | Read once | Changes the pinned signature |

**Trade-off:** a re-read per call; `check()` calls `findings` once, so the cost is paid once per run.

**Revisit when:** `findings` is called in a loop.

## <a id="d5"></a>📜 D5: The line of the footer finding on an empty page

**Chosen:** `max(1, len(document.lines))` · **Where:** [`src/hscaffold/module/spec/check/structure/navigation.py:116`](../../../src/hscaffold/module/spec/check/structure/navigation.py#L116) · **Source:** FIX-K15+K05+K07

| Option | For | Against |
| --- | --- | --- |
| ✅ `max(1, ...)` | Keeps the model's rule and still reports the empty page | Line 1 does not exist in an empty page |
| Change `SpecFinding` `LINE_MIN` | The line could be 0 | Weakens the model for every check |
| Skip the footer finding | No odd line | An empty page would lose a finding; the round 1 crash was the missing handling |

**Trade-off:** one finding sits on a line the page lacks.

**Revisit when:** a finding with no line is allowed by the report.

## <a id="d6"></a>📜 D6: How the title is matched to the ID

**Chosen:** `SpecTree.BEFORE + re.escape(id) + SpecTree.AFTER` · **Where:** [`src/hscaffold/module/spec/check/structure/id.py:85`](../../../src/hscaffold/module/spec/check/structure/id.py#L85) · **Source:** FIX-K14+K04

| Option | For | Against |
| --- | --- | --- |
| ✅ Boundary patterns | Reuses what the citation search uses, so the two rules agree; `D12` no longer passes for `D1` | One regex search per page |
| Split into words and compare | Simple | Not stated beyond the worker's list |
| Keep the substring test plus a length check | Small change | Not stated beyond the worker's list |

**Trade-off:** one regex per page.

**Revisit when:** the boundary patterns change.

## <a id="d7"></a>📜 D7: The duplicate-ID test fixture

**Chosen:** a copy of `br-f4-01-first-rule.md` named `br-f4-01-other-rule.md` · **Where:** [`tests/module/spec/check/test_check.py:54`](../../../tests/module/spec/check/test_check.py#L54) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Copy under a second name | Leaves the production check alone, and the test covers the file-name ID rule | Pages are otherwise identical |
| Change what `SpecIdCheck` treats as an ID | Not needed | Changes production for a test |
| Rename the second rule's file to a `br-f4-01` name | Same effect | It is the same idea, as the copy |

**Trade-off:** none.

**Revisit when:** BR-F4-02 gives another way for two pages to share an ID.

## <a id="d8"></a>📜 D8: How the known-findings file is quoted

**Chosen:** JSON-style double-quoted strings · **Where:** [`tests/module/spec/check/repository/known-findings.yaml:4`](../../../tests/module/spec/check/repository/known-findings.yaml#L4) · **Source:** K19

| Option | For | Against |
| --- | --- | --- |
| ✅ JSON strings | Messages hold double quotes, which break naive quoting; a JSON string is always valid YAML | Less readable |
| Hand-quoted YAML | More readable | Easily broken by the quotes in messages |

**Trade-off:** readability for safety.

**Revisit when:** the file is written by a tool.

## <a id="d9"></a>📜 D9: How the READMEs were written

**Chosen:** the model README rewritten whole, the module and command READMEs edited in place · **Where:** [`src/hscaffold/model/spec/README.md`](../../../src/hscaffold/model/spec/README.md) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Rewrite one, edit two | The model README was short and its structure tree malformed; the longer ones keep their text | A broken link was kept in the rewrite (follow-up) |
| Targeted edits on all three | Smaller diff | The malformed tree would remain |

**Trade-off:** a larger diff on one file.

**Revisit when:** not applicable.

## <a id="d10"></a>📜 D10: Where the check flow is documented

**Chosen:** its own subsection of How it works, with a Mermaid flowchart and a table of the five checks · **Where:** [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ How it works | The flow and checks are mechanism; Business logic stays short | A longer section |
| Business logic only | One place | Mixes rules and mechanism |

**Trade-off:** length.

**Revisit when:** more checks arrive (T3.32 and after).

## <a id="d11"></a>📜 D11: Typing the `extra` dicts of the link tests

**Chosen:** `Dict[str, Union[str, bytes]]` · **Where:** [`tests/module/spec/check/structure/test_link.py:54`](../../../tests/module/spec/check/structure/test_link.py#L54) · **Source:** K05

| Option | For | Against |
| --- | --- | --- |
| ✅ Annotate each dict | Keeps the helper's signature | Repeated at five places |
| Make `judge` take a `Mapping` | Would also work | Changes the helper |

**Trade-off:** repetition.

**Revisit when:** a sixth test needs the same dict.

## <a id="d12"></a>📜 D12: Sorting the findings

**Chosen:** a lambda key built on `SpecCheckReport.ORDER.index` · **Where:** [`src/hscaffold/module/spec/check/check.py:150`](../../../src/hscaffold/module/spec/check/check.py#L150) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Lambda key | Short, passes the convention scanners | Inline logic |
| A sort-key class | Named | One more class and file for one line |

**Trade-off:** none.

**Revisit when:** the sort grows a second key.

## <a id="d13"></a>📜 D13: How the empty-page tests assert

**Chosen:** findings read as tuples, each line checked to be at least 1 · **Where:** [`tests/module/spec/check/structure/test_navigation.py`](../../../tests/module/spec/check/structure/test_navigation.py) · **Source:** FIX-K15+K05+K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Tuples, line at least 1 | Tests the crash fix and survives other navigation changes | Does not pin the full list |
| Assert the full list | Exact | Fixes the order and number of unrelated findings |

**Trade-off:** a weaker assertion.

**Revisit when:** the navigation findings settle.

## <a id="d14"></a>📜 D14: The wording of the known-findings count

**Chosen:** one sentence naming 119 entries and 121 findings, with the merge rule · **Where:** [`src/hscaffold/module/spec/README.md:436-440`](../../../src/hscaffold/module/spec/README.md#L436-L440) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Name both | Explicit about the merge rule from D1 | A longer sentence |
| State only 121 | Short | The list would seem to hold 121 |
| Keep the old wording, with one number | No edit | Disagrees with the code |

**Trade-off:** line length.

**Revisit when:** the list is shortened.

## <a id="d15"></a>📜 D15: The README on blank sections and code

**Chosen:** say a code fence counts as content and a missing template section is refused · **Where:** [`src/hscaffold/module/spec/README.md:291`](../../../src/hscaffold/module/spec/README.md#L291) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Say it in the sections row | Self-contained | A longer row |
| Drop the sentence | Shorter | The README would disagree with the code |
| Describe it in Business logic | Fewer words in the table | The row loses its meaning |

**Trade-off:** a longer row.

**Revisit when:** the blank rule changes.

## <a id="d16"></a>📜 D16: The README on masking

**Chosen:** limit the masking sentence to links and cited IDs, and name the flowchart check as reading fenced diagrams · **Where:** [`src/hscaffold/module/spec/README.md:297-298`](../../../src/hscaffold/module/spec/README.md#L297-L298) · **Source:** K20

| Option | For | Against |
| --- | --- | --- |
| ✅ Limit the sentence | Accurate for the two checks that mask | Less general |
| Remove it | Shorter | Hides a real behaviour |
| A table per check | Complete | A new table for two checks |

**Trade-off:** brevity over completeness.

**Revisit when:** a third check masks text.

## 🧐 Assumptions behind the choices

- The command name, exit codes and 10 second budget are Proposed and taken as written: supports [D2](#d2).
- The findings on `docs/specs/` are listed and not fixed: supports [D1](#d1) and [D14](#d14).
- BR-F4-01 is read literally, so every page but a README needs an ID in its file name: supports [D6](#d6) and [D7](#d7).
