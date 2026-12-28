# 🎫 T5.27: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- One row per rule, command and script; a test per row; a failing row holds the removal and is named (criteria 1 to 6 of [TICKET.md](TICKET.md), from [REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)).
- The check changes no file of the bootstrap ([D34](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)).
- Today's behaviour is unchanged ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- The tests run on temporary folders on the three systems ([Platforms](../../specs/05-non-functional/platforms.md#measure)).
- No missing engine feature is built by this ticket, and no drop is decided without the owner ([TICKET.md](TICKET.md), assumptions).
- At most five Python files a folder ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | A failing feature in the test suite | Strict expected failure and a failing row | A plain failing test | CI is green while the removal is held |
| [📜 D2](#d2) | Where the checker lives | Test code in the parity folder | An engine module and command | No command asks whether the bootstrap may be removed |
| [📜 D3](#d3) | Where the rows are written | One Markdown table on the documentation page | A data file that generates the page | A test parses Markdown |
| [📜 D4](#d4) | How the list of items is known | Read the bootstrap from disk | A list written in the test | A script without a main block is not an item |
| [📜 D5](#d5) | What the Engine feature column holds | The source class the test runs, or prose if failing | Classes of the engine layer only | The class names are not checked by a test |
| [📜 D6](#d6) | One test per row, and its state | One named test; failing if any test of the item is an expected failure | Judge the state by the named test only, or list every test | The any-test rule is applied by hand |
| [📜 D7](#d7) | Features not carried on purpose | Mark none as dropped, list them as failing | Drop the dormant rules | Rules with nothing to act on here still hold the removal |
| [📜 D8](#d8) | How a row's test is verified to exist | Parse the file's syntax tree | Collect the tests with pytest | Inherited and generated tests are not seen |
| [📜 D9](#d9) | Types and errors of the checker | Named tuples and built-in errors | Pydantic models and engine exceptions | No field validators |
| [📜 D10](#d10) | How the row tests are grouped | Nine folders, one per feature area | One file per source (rules, commands, scripts) | The area of an item is the planner's reading |

## <a id="d1"></a>📜 D1: A failing feature in the test suite

**Chosen:** strict expected failure and a failing row · **Where:** [`tests/e2e/parity/review/test_done.py:99`](../../../tests/e2e/parity/review/test_done.py#L99) and [`tests/e2e/parity/check/test_repository.py:73-80`](../../../tests/e2e/parity/check/test_repository.py#L73-L80) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Strict expected failure | CI stays green; an unexpected pass turns the suite red, so the row cannot go stale; the repository test checks the mark | Green CI hides 49 lacking features unless the page or the verdict is read |
| A plain failing test | Impossible to overlook | The ticket could not merge, since done needs passing checks (TKT-6), and it builds no missing feature |
| Skip the test | Green and cheap | Nothing would signal that the feature had arrived |

**Trade-off:** Visibility in CI was given up for a suite that can merge. Many expected failures do not state which exception they expect, so they would also pass as expected on an unrelated error.

**Revisit when:** An expected failure is found to hide a broken test fixture: then require the expected exception on every mark.

## <a id="d2"></a>📜 D2: Where the checker lives

**Chosen:** test code in the parity folder · **Where:** [`tests/e2e/parity/check/check.py:16`](../../../tests/e2e/parity/check/check.py#L16) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Test code | No engine source changes, so the default pack keeps today's behaviour (D47); it goes away with the bootstrap (D34); the benchmark tests were written the same way | It is reachable only through pytest |
| An engine module and a command | A person could ask for the verdict directly | No command for the removal is specified, and it would ship code in the product for a one-off event |

**Trade-off:** The verdict is only seen by running the tests. That is enough while the removal is a maintainer's act.

**Revisit when:** A removal command is specified.

## <a id="d3"></a>📜 D3: Where the rows are written

**Chosen:** one Markdown table on the documentation page · **Where:** [`docs/technical/parity.md:54`](../../../docs/technical/parity.md#L54) and [`tests/e2e/parity/checklist/checklist.py:58`](../../../tests/e2e/parity/checklist/checklist.py#L58) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Markdown table | The ticket places the checklist in the technical documentation; one source that people read and tests check | A reader has to parse Markdown, and a pipe inside a cell would split it |
| A YAML file and a generated page | Structured input | AGENT.md allows YAML only in the engine's configuration folder, and a generator would be more code to keep |

**Trade-off:** Hand-edited cells, guarded by strict validation. A follow-up notes that the writer of the page used a generator that was not committed.

**Revisit when:** Keeping the table by hand becomes error-prone.

## <a id="d4"></a>📜 D4: How the list of items is known

**Chosen:** read the bootstrap from disk · **Where:** [`tests/e2e/parity/inventory/inventory.py:85`](../../../tests/e2e/parity/inventory/inventory.py#L85) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Read from disk | A new rule, command or script makes the check fail at once, as criterion 2 asks | What counts as a script rests on one line of text; modules of the bootstrap package are not items |
| A written list | Exact and explicit | A new script would be missed unless someone added it |

**Trade-off:** Precision at module level was given up for automatic detection of new entry points.

**Revisit when:** A feature of the bootstrap is found that no rule, command or entry point names.

## <a id="d5"></a>📜 D5: What the Engine feature column holds

**Chosen:** the source class the test runs, or prose if failing · **Where:** [`docs/technical/parity.md:56-62`](../../../docs/technical/parity.md#L56-L62) and [`tests/e2e/parity/check/verdict.py:56`](../../../tests/e2e/parity/check/verdict.py#L56) · **Source:** reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Class for carried, prose for failing | A carried row points to the code its test runs; a failing row gives a true held line, "fails, the engine lacks ..." | Two kinds of content in one column, not yet explained on the page; a renamed class leaves a stale cell |
| Classes of the engine layer only | One uniform kind of name | Rejected in review: it named wrong classes, and the held line said an existing class was missing |

**Trade-off:** The reviewer checked by hand that the named classes exist and are used. Nothing checks it again.

**Revisit when:** A class is renamed or moved: then add a test that resolves each carried class.

## <a id="d6"></a>📜 D6: One test per row, and its state

**Chosen:** one named test; failing if any test of the item is an expected failure · **Where:** [`docs/technical/parity.md:46-47`](../../../docs/technical/parity.md#L46-L47) · **Source:** K16, accepted by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ One test, strictest state | One short row per item; no item counts as carried with part of it lacking | No check enforces it: the repository test reads only the decorators of the one test named, not marks on parameters |
| State of the named test only | Exactly what the repository test enforces | An item could be carried while part of it is lacking |
| List every test in the row | A check could verify the state | Long cells and a more complex reader |

**Trade-off:** Mechanical proof of the rule was given up for a short table.

**Revisit when:** The follow-up is taken: match the test docstrings that name an item against its state.

## <a id="d7"></a>📜 D7: Features not carried on purpose

**Chosen:** mark none as dropped, list them as failing · **Where:** [`docs/technical/parity.md:43-44`](../../../docs/technical/parity.md#L43-L44) and [`tests/e2e/parity/check/check.py:104`](../../../tests/e2e/parity/check/check.py#L104) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Failing rows | No owner decision is recorded, and criterion 5 wants one for every drop; TKT-8 forbids inventing it | The removal is held by rules such as TKT-21 and TKT-31, which are dormant here |
| Drop the dormant rules | A shorter failing list | A silent decision that only the owner may take |

**Trade-off:** A longer list of failing rows, until the owner decides.

**Revisit when:** The owner records a decision for a row: move it to dropped with its reason.

## <a id="d8"></a>📜 D8: How a row's test is verified to exist

**Chosen:** parse the file's syntax tree · **Where:** [`tests/e2e/parity/check/check.py:61-72`](../../../tests/e2e/parity/check/check.py#L61-L72) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Parse the file | No import and no side effect; works on sample projects whose tests are not importable; read-only, as criterion 7 asks | Only a function written directly in a top-level class counts |
| Collect with pytest | Sees exactly what would run | Needs a second pytest run inside a test and imports every test module |

**Trade-off:** Completeness of discovery was given up for a simple read-only check.

**Revisit when:** A row needs to name an inherited or generated test.

## <a id="d9"></a>📜 D9: Types and errors of the checker

**Chosen:** named tuples and built-in errors · **Where:** [`tests/e2e/parity/checklist/row.py:7`](../../../tests/e2e/parity/checklist/row.py#L7) and [`tests/e2e/parity/checklist/checklist.py:99-121`](../../../tests/e2e/parity/checklist/checklist.py#L99-L121) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Named tuples and ValueError | Standard library only, as other test helpers; the reader validates rows itself and names the line | Unlike models of the engine, nothing validates a row built directly |
| Pydantic models and SE exceptions | The style of the engine's code | Much more code for test helpers that are removed with the bootstrap |

**Trade-off:** Validation lives in the reader alone.

**Revisit when:** The checker moves into the engine.

## <a id="d10"></a>📜 D10: How the row tests are grouped

**Chosen:** nine folders, one per feature area · **Where:** [`docs/technical/parity.md:56-59`](../../../docs/technical/parity.md#L56-L59) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ By feature area | Nine tasks could write them at once without sharing files (TKT-4); related rows share fixtures; folders stay within five files | A row's test is found only through the page |
| By source | Follows the page's order | The same feature would be tested in several files, and a folder of one source could pass the five-file limit |

**Trade-off:** Finding a test takes one look at the table.

**Revisit when:** An area folder reaches its file limit.

## 🧐 Assumptions behind the choices

- The checklist takes three sources of items (rules, commands, scripts and workflows): supports [D4](#d4).
- No command for the removal is specified, and the failing check is what holds it: supports [D2](#d2).
- No row is dropped without an owner's decision: supports [D7](#d7).
- A row is failing when any test of its item is an expected failure: supports [D6](#d6).
- The roadmap places the ticket in the tests and the documentation, and it builds no missing feature: supports [D1](#d1) and [D2](#d2).
