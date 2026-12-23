# 🎫 T3.35: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- Eight acceptance criteria: listing by kind, "Nothing cites", exit 2 with closest IDs, JSON, several IDs, a warning for an unreadable folder, no write and a stable order, and this repository's pages ([TICKET.md](TICKET.md)).
- Command classes hold no logic and Typer stays in `command/` ([`AGENT.md`](../../../AGENT.md)).
- One class per file, no module-level code, at most five files per folder, and every multi-statement function logs ([`AGENT.md`](../../../AGENT.md)).
- About 1,000 pages and 500 tickets in under 10 seconds, Proposed in UC-F4-10 ([`docs/specs/05-non-functional/performance.md`](../../../docs/specs/05-non-functional/performance.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the cross-field task/kind rule of a citation lives | a `model_validator(mode=after)` | Check inside `validate_task` | a noqa comment for one place that judges both cases |
| [📜 D2](#d2) | How the asked IDs are searched | one pattern built from the bounds of `SpecTree`, with a plain `in` test first | Write the bounds again | a coupling to `SpecTree` for a single definition |
| [📜 D3](#d3) | How a plan's tasks are found with their lines | a hand-written walk over `raw_decode` | `json.loads` then search each task's re-dumped text | more code for exact lines; each item is decoded twice (again in `of_plan` to get its end), which is cheap |
| [📜 D4](#d4) | Where the footer of a page is skipped | by its position (last non-blank line after a `---` line) | `document.footer()` only | a second definition of a footer |
| [📜 D5](#d5) | How the project is walked and read | `os.walk` pruned in place, one binary open per file | Filter paths after the walk | a longer reader, for the 10 s budget of UC-F4-10 |
| [📜 D6](#d6) | When the plan reader runs | only when the asked-ID pattern matches the text | Always call `of_plan` | the regex is run on every file, noted as a follow-up |
| [📜 D7](#d7) | Where the allocated IDs come from | every `ids.md` found with `rglob` | Reuse `tree.paths()` exclusions | dot folders are read too |
| [📜 D8](#d8) | How the missing-folder error is made | reuse `SpecCheck.FOLDER_KEY` and `MISSING_ACTION` | Duplicate the constants | a coupling between sibling flows |
| [📜 D9](#d9) | Where the command lives | its own class in `command/spec/impact.py`, registered after `check` | A method of `SpecCommand` | one extra file |
| [📜 D10](#d10) | How the READMEs document the flow | a Mermaid flowchart plus numbered steps | A sequence or class diagram | length for consistency with the sibling sections |
| [📜 D11](#d11) | How the tests build their fixtures | private helper methods in each test class and one `ImpactProject` helper class | A `helpers.py` per folder | slight duplication; expected lines are computed from the fixture text, so the helpers must be right |
| [📜 D12](#d12) | Where the command test sits | a sub-folder of its own, `impact/` | `test_impact_command.py` | a generic name, which other folders already use |
| [📜 D13](#d13) | How the speed test sets its limit | 15 s, the Measure margin above the Proposed 10 s | Assert 10 s | a looser assertion than UC-F4-10 |

## <a id="d1"></a>📜 D1: Where the cross-field task/kind rule of a citation lives

**Chosen:** a `model_validator(mode=after)` · **Where:** [`src/hscaffold/model/module/spec/impact/citation/citation.py:159`](../../../src/hscaffold/model/module/spec/impact/citation/citation.py#L159) · **Source:** K08

| Option | For | Against |
| --- | --- | --- |
| ✅ `model_validator(mode=after)` | Matches the existing `ScopeSpec` and `AgentResult` validators; handles a missing and a wrong task in one place | Needs a `noqa: N804` on `self` |
| Check inside `validate_task` | One validator per field | Needs the kind through `ValidationInfo` and depends on field order |

**Trade-off:** a noqa comment for one place that judges both cases.

**Revisit when:** another model needs the same rule.

## <a id="d2"></a>📜 D2: How the asked IDs are searched

**Chosen:** one pattern built from the bounds of `SpecTree`, with a plain `in` test first · **Where:** [`src/hscaffold/module/spec/impact/search/search.py:21`](../../../src/hscaffold/module/spec/impact/search/search.py#L21) · **Source:** K10

| Option | For | Against |
| --- | --- | --- |
| ✅ `SpecTree.BEFORE` + escaped alternation + `SpecTree.AFTER` | One definition of an ID's bounds shared with `spec check`; files with no match skip the regex | The pattern depends on `SpecTree` |
| Write the bounds again | Independent of `SpecTree` | Two definitions that can drift |
| Always run the regex | Simpler | Costs more on files with no match |

**Trade-off:** a coupling to `SpecTree` for a single definition.

**Revisit when:** the bounds of an ID change.

## <a id="d3"></a>📜 D3: How a plan's tasks are found with their lines

**Chosen:** a hand-written walk over `raw_decode` · **Where:** [`src/hscaffold/module/spec/impact/plan/plan.py:55`](../../../src/hscaffold/module/spec/impact/plan/plan.py#L55) · **Source:** K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Array walk with `raw_decode` and a `_skip` helper | Exact lines whatever the key order or layout; a bad item gives `None` without raising | More code |
| `json.loads` then search each task's re-dumped text | Short | Loses the lines |
| A regex split of the block | Short | Fragile on layout |

**Trade-off:** more code for exact lines; each item is decoded twice (again in `of_plan` to get its end), which is cheap.

**Revisit when:** the plan format stops being a JSON array.

## <a id="d4"></a>📜 D4: Where the footer of a page is skipped

**Chosen:** by its position (last non-blank line after a `---` line) · **Where:** [`src/hscaffold/module/spec/impact/page/page.py:50`](../../../src/hscaffold/module/spec/impact/page/page.py#L50) · **Source:** K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Own detection by position | A footer without the up arrow is not counted as a citation | Slightly wider than `SpecDocument`'s own rule |
| `document.footer()` only | One definition | Needs the up arrow, so a footer without it would be listed |

**Trade-off:** a second definition of a footer.

**Revisit when:** `SpecDocument.footer()` stops requiring the arrow.

## <a id="d5"></a>📜 D5: How the project is walked and read

**Chosen:** `os.walk` pruned in place, one binary open per file · **Where:** [`src/hscaffold/module/spec/impact/project/project.py:163`](../../../src/hscaffold/module/spec/impact/project/project.py#L163) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ `_prune` edits `dirnames`; `_read` opens once, tests `HEAD_BYTES` for a null byte, then decodes UTF-8 | Skipped folders are never entered; one open per file; exact control of binary and encoding cases | More code |
| Filter paths after the walk | Simple | Enters skipped folders |
| `Path.read_text` | Short | No binary check before decoding |

**Trade-off:** a longer reader, for the 10 s budget of UC-F4-10.

**Revisit when:** the budget is measured and found loose.

## <a id="d6"></a>📜 D6: When the plan reader runs

**Chosen:** only when the asked-ID pattern matches the text · **Where:** [`src/hscaffold/module/spec/impact/project/project.py:216`](../../../src/hscaffold/module/spec/impact/project/project.py#L216) · **Source:** K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Match first | No JSON parsed needlessly; a broken plan without the ID gives no warning, as the tests require | The regex runs before the cheaper `in` test (follow-up) |
| Always call `of_plan` | Simpler | Parses every plan, and would warn on unrelated plans |

**Trade-off:** the regex is run on every file, noted as a follow-up.

**Revisit when:** the `_of_file` follow-up is done.

## <a id="d7"></a>📜 D7: Where the allocated IDs come from

**Chosen:** every `ids.md` found with `rglob` · **Where:** [`src/hscaffold/module/spec/impact/impact.py:164`](../../../src/hscaffold/module/spec/impact/impact.py#L164) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ `sorted(base.rglob('ids.md'))` and `SpecIdAllocator.recorded` | Simple and deterministic | Also reads `ids.md` inside dot folders |
| Reuse `tree.paths()` exclusions | Same exclusions as the tree | Reason for not choosing it not recorded |
| Read only the folder's own `ids.md` | Cheaper | Misses IDs recorded in sub-folders |

**Trade-off:** dot folders are read too.

**Revisit when:** a dot folder holds an `ids.md` that must not count.

## <a id="d8"></a>📜 D8: How the missing-folder error is made

**Chosen:** reuse `SpecCheck.FOLDER_KEY` and `MISSING_ACTION` · **Where:** [`src/hscaffold/module/spec/impact/impact.py:138`](../../../src/hscaffold/module/spec/impact/impact.py#L138) · **Source:** K14

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse | The strings stay in one place | Couples two flows |
| Duplicate the constants | Independent flows | Two copies to keep equal |

**Trade-off:** a coupling between sibling flows.

**Revisit when:** a third flow needs the same strings, then move them to a shared base.

## <a id="d9"></a>📜 D9: Where the command lives

**Chosen:** its own class in `command/spec/impact.py`, registered after `check` · **Where:** [`src/hscaffold/command/spec/impact.py:16`](../../../src/hscaffold/command/spec/impact.py#L16) · **Source:** K15

| Option | For | Against |
| --- | --- | --- |
| ✅ `SpecImpactCommand` in its own file | Follows the `HookCommand` pattern; `SpecCommand` changes by one line | One more file and import |
| A method of `SpecCommand` | No new file | Grows `SpecCommand` |

**Trade-off:** one extra file.

**Revisit when:** the `spec` group is reorganised.

## <a id="d10"></a>📜 D10: How the READMEs document the flow

**Chosen:** a Mermaid flowchart plus numbered steps · **Where:** [`src/hscaffold/module/spec/README.md`](../../../src/hscaffold/module/spec/README.md) · **Source:** K16, K17, K18

| Option | For | Against |
| --- | --- | --- |
| ✅ Flowchart and ordered steps | Matches sibling sections; shows the refusal branch before the walk | Longer |
| A sequence or class diagram | Shows classes or fields | Hides the order of validation and the refusal branch |
| Prose only | Short | Gives no picture of the flow |

**Trade-off:** length for consistency with the sibling sections.

**Revisit when:** the flow gains branches the diagram cannot hold.

## <a id="d11"></a>📜 D11: How the tests build their fixtures

**Chosen:** private helper methods in each test class and one `ImpactProject` helper class · **Where:** [`tests/module/spec/impact/helpers.py`](../../../tests/module/spec/impact/helpers.py) · **Source:** K03, K04, K05, K06, K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Methods and one helper class | The module-level-code rule forbids module constants and functions; the five-file folder limit holds | Some duplication, such as `_write` |
| A `helpers.py` per folder | No duplication | Adds files to folders near the limit |
| Hard-coded line numbers | Plain | Break when a template or layout changes |

**Trade-off:** slight duplication; expected lines are computed from the fixture text, so the helpers must be right.

**Revisit when:** a folder has room for a `helpers.py`.

## <a id="d12"></a>📜 D12: Where the command test sits

**Chosen:** a sub-folder of its own, `impact/` · **Where:** [`tests/command/spec/impact/test_command.py`](../../../tests/command/spec/impact/test_command.py) · **Source:** K07

| Option | For | Against |
| --- | --- | --- |
| ✅ Sub-folder with a generic name | Passes `entity-folders`; no basename clash with the module test of the flow | Generic file name |
| `test_impact_command.py` | Descriptive | Fails `entity-folders` |
| `test_impact.py` | Short | Shares a basename with another test file |

**Trade-off:** a generic name, which other folders already use.

**Revisit when:** the convention changes.

## <a id="d13"></a>📜 D13: How the speed test sets its limit

**Chosen:** 15 s, the Measure margin above the Proposed 10 s · **Where:** [`tests/module/spec/impact/test_speed.py`](../../../tests/module/spec/impact/test_speed.py) · **Source:** K06

| Option | For | Against |
| --- | --- | --- |
| ✅ 15 s | Does not flake on a loaded machine; matches the speed test of `spec check` | Looser than the Proposed budget |
| Assert 10 s | Exact budget | Flaky on a loaded machine |

**Trade-off:** a looser assertion than UC-F4-10.

**Revisit when:** the 10 s budget is confirmed.

## 🧐 Assumptions behind the choices

None.
