# 🎫 T5.13: Specifications generated from `INTERVIEW.md` by writer and reviewer agents

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold spec generate --from <record>` turns a confirmed interview record into decision pages (one per answer) and question pages (one per open topic), with the next free IDs.
- A writer agent per topic writes the pages, and a read-only reviewer agent refuses any statement the record does not hold. The specification check must also pass, within three tries per topic.
- A ledger beside the specifications makes a second run change nothing, and a changed answer rewrites its own page.
- A record that is not confirmed exits non-zero and writes nothing. No agent commits and the record is never written.

## 🏗️ How it works

1. **Registration:** the `spec` group adds the command, from [`src/hscaffold/command/spec/spec.py:96`](../../../src/hscaffold/command/spec/spec.py#L96). The command class is in [`src/hscaffold/command/spec/generation/generate.py:15`](../../../src/hscaffold/command/spec/generation/generate.py#L15), with its options in [`generate.py:61`](../../../src/hscaffold/command/spec/generation/generate.py#L61), and calls the module without logic.
2. **Entry:** `SpecGeneration.generate()` at [`src/hscaffold/module/spec/generation/generation.py:519`](../../../src/hscaffold/module/spec/generation/generation.py#L519) builds the report and runs `_generate`, printing the message of any `SEException` and returning its exit code.
3. **The record:** `GenerationSource.read` at [`src/hscaffold/module/spec/generation/source/source.py:49`](../../../src/hscaffold/module/spec/generation/source/source.py#L49) reads the record and refuses it when it is missing, conflicted, unparsable or not confirmed, before anything is written.
4. **Items and ledger:** `_generate` ([`generation.py:383`](../../../src/hscaffold/module/spec/generation/generation.py#L383)) lists the items with `GenerationItems.items` ([`item.py:50`](../../../src/hscaffold/module/spec/generation/item/item.py#L50)), reads the ledger with `GenerationLedgerFile.read` ([`ledger.py:56`](../../../src/hscaffold/module/spec/generation/ledger/ledger.py#L56)) and keeps the items whose digest ([`item.py:39`](../../../src/hscaffold/module/spec/generation/item/item.py#L39)) is new or changed, with `pending` ([`item.py:89`](../../../src/hscaffold/module/spec/generation/item/item.py#L89)). With none pending, `write_nothing` ([`report.py:95`](../../../src/hscaffold/module/spec/generation/report/report.py#L95)) is printed and the run ends.
5. **Recovery of refused further pages:** a further page a reviewer refused has no digest. If the person deleted its file, `_generate` drops its entry, saves the ledger and logs it, in [`generation.py:411-416`](../../../src/hscaffold/module/spec/generation/generation.py#L411-L416).
6. **Page creation:** `_create` ([`generation.py:159`](../../../src/hscaffold/module/spec/generation/generation.py#L159)) makes the page of each new item and writes the ledger, through `GenerationLedgerFile.write` ([`ledger.py:84`](../../../src/hscaffold/module/spec/generation/ledger/ledger.py#L84)), atomic and unchanged when the bytes are the same.
7. **One topic at a time:** the loop at [`generation.py:424`](../../../src/hscaffold/module/spec/generation/generation.py#L424) calls `_topic` ([`generation.py:326`](../../../src/hscaffold/module/spec/generation/generation.py#L326)), which tries up to `TRIES_MAX` times ([`generation.py:364`](../../../src/hscaffold/module/spec/generation/generation.py#L364)): a writer in its own worktree ([`agent.py:227`](../../../src/hscaffold/module/spec/generation/agent/agent.py#L227), run by `_write` at [`generation.py:448`](../../../src/hscaffold/module/spec/generation/generation.py#L448)), then the reviewers ([`agent.py:285`](../../../src/hscaffold/module/spec/generation/agent/agent.py#L285), run by `_review` at [`generation.py:482`](../../../src/hscaffold/module/spec/generation/generation.py#L482)), then the specification check on the pages judged (`_findings`, [`generation.py:274`](../../../src/hscaffold/module/spec/generation/generation.py#L274)).
8. **Refusal:** after the last try, `_refuse` ([`generation.py:298`](../../../src/hscaffold/module/spec/generation/generation.py#L298)) prints the refused pages and raises. The pages and the ledger of what was accepted stay.
9. **Further pages:** a page a writer makes beyond the listed ones is reviewed and checked like the others and kept in the ledger as `page:...`. `_remember` ([`generation.py:241`](../../../src/hscaffold/module/spec/generation/generation.py#L241)) records it, and drops it with a warning when its file vanished before acceptance ([`generation.py:263-267`](../../../src/hscaffold/module/spec/generation/generation.py#L263-L267)).
10. **Report:** `write_pages` ([`report.py:45`](../../../src/hscaffold/module/spec/generation/report/report.py#L45)) lists what was created, updated and added, and `write_proposed` ([`report.py:68`](../../../src/hscaffold/module/spec/generation/report/report.py#L68)) names what the specifications only propose.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) | Modified | [259-261](../../../src/hscaffold/command/README.md#L259), [587-597](../../../src/hscaffold/command/README.md#L587), [752](../../../src/hscaffold/command/README.md#L752), [827-829](../../../src/hscaffold/command/README.md#L827), [900](../../../src/hscaffold/command/README.md#L900), [1128-1130](../../../src/hscaffold/command/README.md#L1128) | +22 | −0 |
| [`src/hscaffold/command/spec/generation/__init__.py`](../../../src/hscaffold/command/spec/generation/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/command/spec/generation/generate.py`](../../../src/hscaffold/command/spec/generation/generate.py) | Added | [1-82](../../../src/hscaffold/command/spec/generation/generate.py#L1) | +82 | −0 |
| [`src/hscaffold/command/spec/spec.py`](../../../src/hscaffold/command/spec/spec.py) | Modified | [13](../../../src/hscaffold/command/spec/spec.py#L13), [96](../../../src/hscaffold/command/spec/spec.py#L96) | +2 | −0 |
| [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md) | Modified | [210](../../../src/hscaffold/conf/README.md#L210) | +1 | −0 |
| [`src/hscaffold/conf/templates/spec/generation/reviewer.md`](../../../src/hscaffold/conf/templates/spec/generation/reviewer.md) | Added | [1-29](../../../src/hscaffold/conf/templates/spec/generation/reviewer.md#L1) | +29 | −0 |
| [`src/hscaffold/conf/templates/spec/generation/writer.md`](../../../src/hscaffold/conf/templates/spec/generation/writer.md) | Added | [1-40](../../../src/hscaffold/conf/templates/spec/generation/writer.md#L1) | +40 | −0 |
| [`src/hscaffold/model/module/spec/generation/__init__.py`](../../../src/hscaffold/model/module/spec/generation/__init__.py) | Added | [1](../../../src/hscaffold/model/module/spec/generation/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/spec/generation/item/__init__.py`](../../../src/hscaffold/model/module/spec/generation/item/__init__.py) | Added | [1](../../../src/hscaffold/model/module/spec/generation/item/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/spec/generation/item/enums.py`](../../../src/hscaffold/model/module/spec/generation/item/enums.py) | Added | [1-17](../../../src/hscaffold/model/module/spec/generation/item/enums.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/spec/generation/item/exception/__init__.py`](../../../src/hscaffold/model/module/spec/generation/item/exception/__init__.py) | Added | [1-19](../../../src/hscaffold/model/module/spec/generation/item/exception/__init__.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/spec/generation/item/exception/generation_item_exceptions.py`](../../../src/hscaffold/model/module/spec/generation/item/exception/generation_item_exceptions.py) | Added | [1-27](../../../src/hscaffold/model/module/spec/generation/item/exception/generation_item_exceptions.py#L1) | +27 | −0 |
| [`src/hscaffold/model/module/spec/generation/item/item.py`](../../../src/hscaffold/model/module/spec/generation/item/item.py) | Added | [1-151](../../../src/hscaffold/model/module/spec/generation/item/item.py#L1) | +151 | −0 |
| [`src/hscaffold/model/module/spec/generation/ledger/__init__.py`](../../../src/hscaffold/model/module/spec/generation/ledger/__init__.py) | Added | [1](../../../src/hscaffold/model/module/spec/generation/ledger/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/spec/generation/ledger/entry/__init__.py`](../../../src/hscaffold/model/module/spec/generation/ledger/entry/__init__.py) | Added | [1](../../../src/hscaffold/model/module/spec/generation/ledger/entry/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/spec/generation/ledger/entry/entry.py`](../../../src/hscaffold/model/module/spec/generation/ledger/entry/entry.py) | Added | [1-141](../../../src/hscaffold/model/module/spec/generation/ledger/entry/entry.py#L1) | +141 | −0 |
| [`src/hscaffold/model/module/spec/generation/ledger/entry/exception/__init__.py`](../../../src/hscaffold/model/module/spec/generation/ledger/entry/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/spec/generation/ledger/entry/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/spec/generation/ledger/entry/exception/generation_entry_exceptions.py`](../../../src/hscaffold/model/module/spec/generation/ledger/entry/exception/generation_entry_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/spec/generation/ledger/entry/exception/generation_entry_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/spec/generation/ledger/exception/__init__.py`](../../../src/hscaffold/model/module/spec/generation/ledger/exception/__init__.py) | Added | [1-15](../../../src/hscaffold/model/module/spec/generation/ledger/exception/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/model/module/spec/generation/ledger/exception/generation_ledger_exceptions.py`](../../../src/hscaffold/model/module/spec/generation/ledger/exception/generation_ledger_exceptions.py) | Added | [1-19](../../../src/hscaffold/model/module/spec/generation/ledger/exception/generation_ledger_exceptions.py#L1) | +19 | −0 |
| [`src/hscaffold/model/module/spec/generation/ledger/ledger.py`](../../../src/hscaffold/model/module/spec/generation/ledger/ledger.py) | Added | [1-116](../../../src/hscaffold/model/module/spec/generation/ledger/ledger.py#L1) | +116 | −0 |
| [`src/hscaffold/model/module/spec/generation/verdict/__init__.py`](../../../src/hscaffold/model/module/spec/generation/verdict/__init__.py) | Added | [1](../../../src/hscaffold/model/module/spec/generation/verdict/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/model/module/spec/generation/verdict/exception/__init__.py`](../../../src/hscaffold/model/module/spec/generation/verdict/exception/__init__.py) | Added | [1-17](../../../src/hscaffold/model/module/spec/generation/verdict/exception/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/model/module/spec/generation/verdict/exception/generation_verdict_exceptions.py`](../../../src/hscaffold/model/module/spec/generation/verdict/exception/generation_verdict_exceptions.py) | Added | [1-23](../../../src/hscaffold/model/module/spec/generation/verdict/exception/generation_verdict_exceptions.py#L1) | +23 | −0 |
| [`src/hscaffold/model/module/spec/generation/verdict/verdict.py`](../../../src/hscaffold/model/module/spec/generation/verdict/verdict.py) | Added | [1-130](../../../src/hscaffold/model/module/spec/generation/verdict/verdict.py#L1) | +130 | −0 |
| [`src/hscaffold/module/spec/generation/__init__.py`](../../../src/hscaffold/module/spec/generation/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/generation/agent/__init__.py`](../../../src/hscaffold/module/spec/generation/agent/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/generation/agent/agent.py`](../../../src/hscaffold/module/spec/generation/agent/agent.py) | Added | [1-318](../../../src/hscaffold/module/spec/generation/agent/agent.py#L1) | +318 | −0 |
| [`src/hscaffold/module/spec/generation/exception/__init__.py`](../../../src/hscaffold/module/spec/generation/exception/__init__.py) | Added | [1-23](../../../src/hscaffold/module/spec/generation/exception/__init__.py#L1) | +23 | −0 |
| [`src/hscaffold/module/spec/generation/exception/spec_generation_errors.py`](../../../src/hscaffold/module/spec/generation/exception/spec_generation_errors.py) | Added | [1-92](../../../src/hscaffold/module/spec/generation/exception/spec_generation_errors.py#L1) | +92 | −0 |
| [`src/hscaffold/module/spec/generation/generation.py`](../../../src/hscaffold/module/spec/generation/generation.py) | Added | [1-536](../../../src/hscaffold/module/spec/generation/generation.py#L1) | +536 | −0 |
| [`src/hscaffold/module/spec/generation/item/__init__.py`](../../../src/hscaffold/module/spec/generation/item/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/generation/item/item.py`](../../../src/hscaffold/module/spec/generation/item/item.py) | Added | [1-105](../../../src/hscaffold/module/spec/generation/item/item.py#L1) | +105 | −0 |
| [`src/hscaffold/module/spec/generation/ledger/__init__.py`](../../../src/hscaffold/module/spec/generation/ledger/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/generation/ledger/ledger.py`](../../../src/hscaffold/module/spec/generation/ledger/ledger.py) | Added | [1-117](../../../src/hscaffold/module/spec/generation/ledger/ledger.py#L1) | +117 | −0 |
| [`src/hscaffold/module/spec/generation/report/__init__.py`](../../../src/hscaffold/module/spec/generation/report/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/generation/report/report.py`](../../../src/hscaffold/module/spec/generation/report/report.py) | Added | [1-102](../../../src/hscaffold/module/spec/generation/report/report.py#L1) | +102 | −0 |
| [`src/hscaffold/module/spec/generation/source/__init__.py`](../../../src/hscaffold/module/spec/generation/source/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/module/spec/generation/source/source.py`](../../../src/hscaffold/module/spec/generation/source/source.py) | Added | [1-76](../../../src/hscaffold/module/spec/generation/source/source.py#L1) | +76 | −0 |
| [`tests/command/spec/generation/test_generate.py`](../../../tests/command/spec/generation/test_generate.py) | Added | [1-106](../../../tests/command/spec/generation/test_generate.py#L1) | +106 | −0 |
| [`tests/command/spec/test_spec.py`](../../../tests/command/spec/test_spec.py) | Modified | [116](../../../tests/command/spec/test_spec.py#L116) | +1 | −0 |
| [`tests/model/module/spec/generation/item/test_enums.py`](../../../tests/model/module/spec/generation/item/test_enums.py) | Added | [1-30](../../../tests/model/module/spec/generation/item/test_enums.py#L1) | +30 | −0 |
| [`tests/model/module/spec/generation/item/test_item.py`](../../../tests/model/module/spec/generation/item/test_item.py) | Added | [1-182](../../../tests/model/module/spec/generation/item/test_item.py#L1) | +182 | −0 |
| [`tests/model/module/spec/generation/ledger/entry/test_entry.py`](../../../tests/model/module/spec/generation/ledger/entry/test_entry.py) | Added | [1-139](../../../tests/model/module/spec/generation/ledger/entry/test_entry.py#L1) | +139 | −0 |
| [`tests/model/module/spec/generation/ledger/test_ledger.py`](../../../tests/model/module/spec/generation/ledger/test_ledger.py) | Added | [1-127](../../../tests/model/module/spec/generation/ledger/test_ledger.py#L1) | +127 | −0 |
| [`tests/model/module/spec/generation/verdict/test_verdict.py`](../../../tests/model/module/spec/generation/verdict/test_verdict.py) | Added | [1-125](../../../tests/model/module/spec/generation/verdict/test_verdict.py#L1) | +125 | −0 |
| [`tests/module/document/template/test_icon.py`](../../../tests/module/document/template/test_icon.py) | Modified | [16-18](../../../tests/module/document/template/test_icon.py#L16), [22](../../../tests/module/document/template/test_icon.py#L22), [48-50](../../../tests/module/document/template/test_icon.py#L48) | +7 | −3 |
| [`tests/module/spec/generation/agent/conftest.py`](../../../tests/module/spec/generation/agent/conftest.py) | Added | [1-19](../../../tests/module/spec/generation/agent/conftest.py#L1) | +19 | −0 |
| [`tests/module/spec/generation/agent/stand_in_agent.py`](../../../tests/module/spec/generation/agent/stand_in_agent.py) | Added | [1-135](../../../tests/module/spec/generation/agent/stand_in_agent.py#L1) | +135 | −0 |
| [`tests/module/spec/generation/agent/stand_in_tool.py`](../../../tests/module/spec/generation/agent/stand_in_tool.py) | Added | [1-93](../../../tests/module/spec/generation/agent/stand_in_tool.py#L1) | +93 | −0 |
| [`tests/module/spec/generation/agent/test_agent.py`](../../../tests/module/spec/generation/agent/test_agent.py) | Added | [1-222](../../../tests/module/spec/generation/agent/test_agent.py#L1) | +222 | −0 |
| [`tests/module/spec/generation/conftest.py`](../../../tests/module/spec/generation/conftest.py) | Added | [1-29](../../../tests/module/spec/generation/conftest.py#L1) | +29 | −0 |
| [`tests/module/spec/generation/exception/test_spec_generation_errors.py`](../../../tests/module/spec/generation/exception/test_spec_generation_errors.py) | Added | [1-71](../../../tests/module/spec/generation/exception/test_spec_generation_errors.py#L1) | +71 | −0 |
| [`tests/module/spec/generation/helpers.py`](../../../tests/module/spec/generation/helpers.py) | Added | [1-108](../../../tests/module/spec/generation/helpers.py#L1) | +108 | −0 |
| [`tests/module/spec/generation/item/test_item.py`](../../../tests/module/spec/generation/item/test_item.py) | Added | [1-162](../../../tests/module/spec/generation/item/test_item.py#L1) | +162 | −0 |
| [`tests/module/spec/generation/ledger/test_ledger.py`](../../../tests/module/spec/generation/ledger/test_ledger.py) | Added | [1-85](../../../tests/module/spec/generation/ledger/test_ledger.py#L1) | +85 | −0 |
| [`tests/module/spec/generation/source/test_source.py`](../../../tests/module/spec/generation/source/test_source.py) | Added | [1-116](../../../tests/module/spec/generation/source/test_source.py#L1) | +116 | −0 |
| [`tests/module/spec/generation/test_generation.py`](../../../tests/module/spec/generation/test_generation.py) | Added | [1-339](../../../tests/module/spec/generation/test_generation.py#L1) | +339 | −0 |
| **58 files** | | | **+4361** | **−3** |
<!-- /changes -->

- [`src/hscaffold/model/module/spec/generation/`](../../../src/hscaffold/model/module/spec/generation/item/item.py): the Pydantic models of an item, a ledger entry, the ledger and a reviewer verdict, with their enums and exceptions.
- [`src/hscaffold/module/spec/generation/`](../../../src/hscaffold/module/spec/generation/generation.py): the flow ([`generation.py`](../../../src/hscaffold/module/spec/generation/generation.py)), the agents ([`agent.py`](../../../src/hscaffold/module/spec/generation/agent/agent.py)), the items, the ledger file, the record source, the report and the errors ([`spec_generation_errors.py`](../../../src/hscaffold/module/spec/generation/exception/spec_generation_errors.py)).
- [`src/hscaffold/conf/templates/spec/generation/writer.md`](../../../src/hscaffold/conf/templates/spec/generation/writer.md) and [`reviewer.md`](../../../src/hscaffold/conf/templates/spec/generation/reviewer.md): the two AI briefs, with no icon or badge.
- [`src/hscaffold/command/spec/generation/generate.py`](../../../src/hscaffold/command/spec/generation/generate.py) and [`spec.py`](../../../src/hscaffold/command/spec/spec.py): the command sits in a new sub-folder because `command/spec/` already holds five Python files, and is registered at line 96.
- [`src/hscaffold/command/README.md`](../../../src/hscaffold/command/README.md) and [`src/hscaffold/conf/README.md`](../../../src/hscaffold/conf/README.md): the command and the templates are documented.
- [`tests/module/spec/generation/test_generation.py`](../../../tests/module/spec/generation/test_generation.py): the acceptance tests, among them the two-run recovery test at lines [207-231](../../../tests/module/spec/generation/test_generation.py#L207-L231).
- [`tests/module/spec/generation/`](../../../tests/module/spec/generation/helpers.py), [`tests/model/module/spec/generation/`](../../../tests/model/module/spec/generation/ledger/test_ledger.py) and [`tests/command/spec/generation/test_generate.py`](../../../tests/command/spec/generation/test_generate.py): the tests of each layer, with a stand-in AI tool.
- [`tests/module/document/template/test_icon.py`](../../../tests/module/document/template/test_icon.py), lines [16-24](../../../tests/module/document/template/test_icon.py#L16-L24): the two new briefs join the mock-up brief as AI briefs that hold no icon.

## 🧪 How to test it

```bash
uv run pytest tests/module/spec/generation tests/model/module/spec/generation tests/command/spec -q -n 2
uv run pytest tests/convention -n 2
```

The first runs the generation tests, the second the convention rules over the new files.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 30114 passed, 39 skipped.
- [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt): the checks on the ticket's files.
- [Merged onto develop](tests-evidences/onto-develop.txt): the checks ran on the commit that holds origin/develop.
- [Structure with open tickets](tests-evidences/structure-with-open-tickets.txt), [ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md), [review findings](tests-evidences/review-findings.json) and [verdict](tests-evidences/verdict.json).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/module/spec/generation/generation.py`](../../../src/hscaffold/module/spec/generation/generation.py), [`tests/module/spec/generation/test_generation.py`](../../../tests/module/spec/generation/test_generation.py) | The guard in `_remember` ([lines 264-267](../../../src/hscaffold/module/spec/generation/generation.py#L264-L267)) has no test of its own: the new test only reaches the cleanup in `_generate`. Add a test where a further page is deleted before the reviewers accept it and the ledger ends with no `page:` entry. Also, `Recorded %d further pages` ([line 272](../../../src/hscaffold/module/spec/generation/generation.py#L272)) counts `len(made)`, which includes dropped pages: count only the pages recorded. |
| [`docs/tickets/T5.13/tests-evidences/pytest.txt`](tests-evidences/pytest.txt), [`onto-develop.txt`](tests-evidences/onto-develop.txt) | The headers say `on the main checkout` and `the shared branch's commit`, but the ticket ran in its own worktree on `feature/T5.13`. Re-run `checks.py` from the worktree, or confirm that is the wording `checks.py` writes for a worktree ticket. |
