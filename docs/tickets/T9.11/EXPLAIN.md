# 🎫 T9.11: README with the owner's logo

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The root page of the repository now has the shape of the source project's, with an Architecture diagram, an install command for each channel, the first run and a link to the documentation site.
- The logo kept by the owner is described as the owner's, no longer as a placeholder.
- A developer can ask a README check for every gap: a missing or misordered section, a broken relative link and a Mermaid block that does not parse.
- Tests compare the Quick start with the sources of each install channel, and check measurable properties of the logo files.

## 🏗️ How it works

The work is test-side: nothing is added to the engine. Running the tests of the folder runs these steps.

1. **Scan the page:** the check splits the file into the lines outside code fences and the fenced blocks, closing a fence by the same character, at least as long, with no info string, in [`tests/layout/documentation/readme/check/check.py:46-64`](../../../tests/layout/documentation/readme/check/check.py#L46-L64).
2. **Collect the gaps:** one method runs the header, section, Quick start step, diagram, footer, link and Mermaid checks and concatenates their sentences in that order, in [`tests/layout/documentation/readme/check/check.py:181-192`](../../../tests/layout/documentation/readme/check/check.py#L181-L192).
3. **Order the sections and steps:** one helper reports missing names first, then each name that comes after a later one, in [`tests/layout/documentation/readme/check/check.py:95-105`](../../../tests/layout/documentation/readme/check/check.py#L95-L105); the section check inserts the unexpected sections between the two, in [`tests/layout/documentation/readme/check/check.py:107-111`](../../../tests/layout/documentation/readme/check/check.py#L107-L111).
4. **Check the links:** every relative target must name a file, and an anchor on a Markdown file must match a heading slug or an `id` or `name` attribute, in [`tests/layout/documentation/readme/check/check.py:140-165`](../../../tests/layout/documentation/readme/check/check.py#L140-L165).
5. **Parse each Mermaid block:** the diagram type and the flowchart direction are checked, then each line, in [`tests/layout/documentation/readme/mermaid/mermaid.py:104-131`](../../../tests/layout/documentation/readme/mermaid/mermaid.py#L104-L131).
6. **Balance and match the lines:** a stack balances brackets and quotes, in [`tests/layout/documentation/readme/mermaid/mermaid.py:56-69`](../../../tests/layout/documentation/readme/mermaid/mermaid.py#L56-L69); a flowchart line must be a `direction`, a styling statement, a node or an edge chain, in [`tests/layout/documentation/readme/mermaid/mermaid.py:71-77`](../../../tests/layout/documentation/readme/mermaid/mermaid.py#L71-L77); `subgraph` and sequence blocks must be closed, in [`tests/layout/documentation/readme/mermaid/mermaid.py:79-102`](../../../tests/layout/documentation/readme/mermaid/mermaid.py#L79-L102).
7. **Judge the real page:** the root page must have no gap, in [`tests/layout/documentation/readme/test_readme.py:62-63`](../../../tests/layout/documentation/readme/test_readme.py#L62-L63), and keeps the checks of the former test that the generic check does not cover, in [`tests/layout/documentation/readme/test_readme.py:65-97`](../../../tests/layout/documentation/readme/test_readme.py#L65-L97).
8. **Judge the Quick start:** expected install commands are built from each channel's own source, in [`tests/layout/documentation/readme/test_quickstart.py:99-113`](../../../tests/layout/documentation/readme/test_quickstart.py#L99-L113), and every `hscaffold` subcommand shown is run with `--help`, in [`tests/layout/documentation/readme/test_quickstart.py:160-165`](../../../tests/layout/documentation/readme/test_quickstart.py#L160-L165).
9. **Judge the logo:** the SVG files are parsed and checked for a glow, saturated colours, a background and no script or external link, in [`tests/layout/documentation/readme/test_logo.py:26-96`](../../../tests/layout/documentation/readme/test_logo.py#L26-L96).

```mermaid
flowchart LR
    tests[TestRootReadme] --> check[ReadmeCheck.gaps]
    check --> block[MermaidBlock.problems]
    check --> page[Root page]
    quick[TestQuickStart] --> page
    quick --> sources[packaging sources and console script]
    logo[TestLogo] --> svg[SVG files of assets]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`README.md`](../../../README.md) | Modified | [3](../../../README.md#L3), [14-17](../../../README.md#L14), [22-25](../../../README.md#L22), [54-62](../../../README.md#L54), [92-96](../../../README.md#L92), [100-122](../../../README.md#L100), [125-130](../../../README.md#L125), [132-142](../../../README.md#L132), [146](../../../README.md#L146), [149](../../../README.md#L149), [158-165](../../../README.md#L158), [170-171](../../../README.md#L170), [175-185](../../../README.md#L175), [205](../../../README.md#L205), [212](../../../README.md#L212), [240-242](../../../README.md#L240), [245-247](../../../README.md#L245), [276-277](../../../README.md#L276), [286](../../../README.md#L286) | +97 | −51 |
| [`assets/README.md`](../../../assets/README.md) | Modified | [17-20](../../../assets/README.md#L17), [47-48](../../../assets/README.md#L47), [76-77](../../../assets/README.md#L76), [95-98](../../../assets/README.md#L95), [102-103](../../../assets/README.md#L102) | +14 | −8 |
| [`tests/layout/README.md`](../../../tests/layout/README.md) | Modified | [14-15](../../../tests/layout/README.md#L14), [47-48](../../../tests/layout/README.md#L47), [64-65](../../../tests/layout/README.md#L64), [78-82](../../../tests/layout/README.md#L78), [96-100](../../../tests/layout/README.md#L96), [109-158](../../../tests/layout/README.md#L109), [240-249](../../../tests/layout/README.md#L240), [267](../../../tests/layout/README.md#L267), [270-272](../../../tests/layout/README.md#L270) | +80 | −20 |
| [`tests/layout/documentation/readme/check/check.py`](../../../tests/layout/documentation/readme/check/check.py) | Added | [1-192](../../../tests/layout/documentation/readme/check/check.py#L1) | +192 | −0 |
| [`tests/layout/documentation/readme/check/test_check.py`](../../../tests/layout/documentation/readme/check/test_check.py) | Added | [1-370](../../../tests/layout/documentation/readme/check/test_check.py#L1) | +370 | −0 |
| [`tests/layout/documentation/readme/mermaid/mermaid.py`](../../../tests/layout/documentation/readme/mermaid/mermaid.py) | Added | [1-131](../../../tests/layout/documentation/readme/mermaid/mermaid.py#L1) | +131 | −0 |
| [`tests/layout/documentation/readme/mermaid/test_mermaid.py`](../../../tests/layout/documentation/readme/mermaid/test_mermaid.py) | Added | [1-235](../../../tests/layout/documentation/readme/mermaid/test_mermaid.py#L1) | +235 | −0 |
| [`tests/layout/documentation/readme/test_logo.py`](../../../tests/layout/documentation/readme/test_logo.py) | Added | [1-99](../../../tests/layout/documentation/readme/test_logo.py#L1) | +99 | −0 |
| [`tests/layout/documentation/readme/test_quickstart.py`](../../../tests/layout/documentation/readme/test_quickstart.py) | Added | [1-165](../../../tests/layout/documentation/readme/test_quickstart.py#L1) | +165 | −0 |
| [`tests/layout/documentation/readme/test_readme.py`](../../../tests/layout/documentation/readme/test_readme.py) | Added | [1-137](../../../tests/layout/documentation/readme/test_readme.py#L1) | +137 | −0 |
| `tests/layout/documentation/test_root_readme.py` | Deleted | ➖ deleted | +0 | −123 |
| **11 files** | | | **+1520** | **−202** |
<!-- /changes -->

- [`README.md`](../../../README.md), lines [`README.md:3`](../../../README.md#L3), [`README.md:14-25`](../../../README.md#L14-L25), [`README.md:52-62`](../../../README.md#L52-L62), [`README.md:90-165`](../../../README.md#L90-L165), [`README.md:167-185`](../../../README.md#L167-L185), [`README.md:238-247`](../../../README.md#L238-L247) and [`README.md:276-286`](../../../README.md#L276-L286): the logo is named as the owner's; the pitch and status note are rewrapped and brought up to date; shipped features name their command; the Quick start lists every channel, marked as coming with 1.0, then `hscaffold --version` and `hscaffold init`; the roadmap table shows each phase's state; the documentation section links the site; the security text names the `credentials` command.
- [`assets/README.md`](../../../assets/README.md), lines [`assets/README.md:16-20`](../../../assets/README.md#L16-L20), [`assets/README.md:47-48`](../../../assets/README.md#L47-L48), [`assets/README.md:76-77`](../../../assets/README.md#L76-L77) and [`assets/README.md:95-104`](../../../assets/README.md#L95-L104): records that the owner kept Claude's proposal on 2026-12-28 ([D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md)), and names the tests of the logo and the licence requirement.
- [`tests/layout/README.md`](../../../tests/layout/README.md), lines [`tests/layout/README.md:14-15`](../../../tests/layout/README.md#L14-L15), [`tests/layout/README.md:64-65`](../../../tests/layout/README.md#L64-L65) and the section on the README check: describes the new test folder and the order of the gaps.
- [`tests/layout/documentation/readme/check/check.py`](../../../tests/layout/documentation/readme/check/check.py): `ReadmeCheck`, lines [`tests/layout/documentation/readme/check/check.py:12-41`](../../../tests/layout/documentation/readme/check/check.py#L12-L41) for its constants and constructor, [`tests/layout/documentation/readme/check/check.py:43-173`](../../../tests/layout/documentation/readme/check/check.py#L43-L173) for its helpers and [`tests/layout/documentation/readme/check/check.py:175-192`](../../../tests/layout/documentation/readme/check/check.py#L175-L192) for `sections`, `blocks` and `gaps`.
- [`tests/layout/documentation/readme/mermaid/mermaid.py`](../../../tests/layout/documentation/readme/mermaid/mermaid.py): `MermaidBlock`, the structural parse, with its grammar in [`tests/layout/documentation/readme/mermaid/mermaid.py:33-44`](../../../tests/layout/documentation/readme/mermaid/mermaid.py#L33-L44).
- [`tests/layout/documentation/readme/check/test_check.py`](../../../tests/layout/documentation/readme/check/test_check.py) and [`tests/layout/documentation/readme/mermaid/test_mermaid.py`](../../../tests/layout/documentation/readme/mermaid/test_mermaid.py): tests of the two classes on sample text, written before them.
- [`tests/layout/documentation/readme/test_readme.py`](../../../tests/layout/documentation/readme/test_readme.py), [`tests/layout/documentation/readme/test_quickstart.py`](../../../tests/layout/documentation/readme/test_quickstart.py) and [`tests/layout/documentation/readme/test_logo.py`](../../../tests/layout/documentation/readme/test_logo.py): tests of the real page, its Quick start and the logo files.
- The former root page test of T0.11 (`tests/layout/documentation/test_root_readme.py`) is deleted; its checks are carried by `ReadmeCheck` and `TestRootReadme`.

## 🧪 How to test it

```bash
uv run pytest tests/layout/documentation/readme -q
```

It runs the tests of the root page, its Quick start, the logo, the README check and the Mermaid parse. A failing test of the root page lists each gap. A passing run still prints pytest's dots and summary.

## 🧾 Evidence

- [Verdict](tests-evidences/verdict.json): passed; the check of the structure with other open tickets was skipped, as no other ticket was open.
- [Merge onto develop](tests-evidences/onto-develop.txt): the code checks ran on the ticket's changes merged onto `origin/develop` `b1b7f4fd7f73`.
- [ruff check](tests-evidences/ruff-check.txt): passed.
- [ruff format](tests-evidences/ruff-format.txt): passed.
- [mypy](tests-evidences/mypy.txt): passed.
- [pytest](tests-evidences/pytest.txt): 43813 passed, 59 skipped, 73 xfailed.
- [Ticket references](tests-evidences/ticket-refs.txt): passed.
- [Plan view](tests-evidences/plan-view.txt): passed.
- [Facts gathered for the plan](tests-evidences/planner-facts.md): notes of the planner.

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`tests/layout/documentation/readme/mermaid/mermaid.py`](../../../tests/layout/documentation/readme/mermaid/mermaid.py), [`tests/layout/documentation/readme/mermaid/test_mermaid.py`](../../../tests/layout/documentation/readme/mermaid/test_mermaid.py) | Brackets are balanced line by line for every diagram type. A valid erDiagram (`A \|\|--o{ B : has`) and a multi-line classDiagram body (`class A {` ... `}`) would be reported as unbalanced. A trailing `;` on a flowchart line, which Mermaid accepts, is also refused. No README uses these today. Limit the bracket rule to flowchart, graph and sequenceDiagram, or skip the `{`/`}` of erDiagram relations. This needs a change to the plan's interface. |
| [`tests/layout/README.md`](../../../tests/layout/README.md) | `uv run pytest tests/layout/documentation/readme -q` is not quiet: pytest prints dots and a summary. Either name a command that prints the gaps and nothing else, or state that "prints nothing" means `ReadmeCheck.gaps()` is empty. |
| [`docs/tickets/T9.11/TICKET.md`](TICKET.md) | The first assumption ("The owner has not yet provided the logo") is out of date now that [D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md) records the owner's keep of 2026-12-28. Update it so that criterion 2 reads as not applying. |
| [`tests/layout/documentation/readme/test_readme.py`](../../../tests/layout/documentation/readme/test_readme.py), [`tests/layout/documentation/readme/test_quickstart.py`](../../../tests/layout/documentation/readme/test_quickstart.py) | Both test classes scan fences with their own toggle on a line starting with three backticks, apart from `ReadmeCheck._scan`, which follows CommonMark. Reuse `ReadmeCheck` (for example a public sections or lines reader) so that a nested fence is read the same way everywhere. |
| [`tests/layout/README.md:64-65`](../../../tests/layout/README.md#L64-L65) | The fix adds a second bullet that also starts "**The root README keeps one shape**", right below the existing one. Merge the two, or start the new one with "**Every folder README keeps the readme skill's shape**". Line 114 is also longer than the 120 characters of the other prose lines, so wrap it. |
| [`README.md:54-59`](../../../README.md#L54-L59) | Lines 54 to 56 and 59 run past 120 characters, unlike the rest of the page. Wrap them as the neighbouring bullets are wrapped. |
| [`README.md:3`](../../../README.md#L3) | [D23](../../specs/06-decisions/distribution/d23-logo-provided-by-the-owner.md) records that the owner kept Claude's proposal on 2026-12-28. "Provided by the owner (D23)" follows D23's title, so it can stay. "The owner's logo, kept on 2026-12-28 (D23)" would match D23's consequence more closely. |
| [`README.md:59`](../../../README.md#L59) | The rewritten "Board and GitFlow" bullet is one long line that strings four "through" clauses together. Wrap it at 120 characters and consider shorter wording, for example "The branches and their pruning (`branches`, `prune`), publishing with automerge (`publish`) and the release (`release`)." |
