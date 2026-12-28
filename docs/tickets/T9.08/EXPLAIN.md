# 🎫 T9.08: User manual

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- A reader gets a user manual: a home page, an install page with each install channel, and one chapter for each of F1 to F11.
- The commands a chapter shows with their output are run by a test on a small sample project, so a page that no longer matches the program fails.
- A developer who adds a command or an option to the command line is told by a test when the manual does not mention it.
- Commands that need an AI coding tool, a Git host or an account are shown with their help or described in prose, not with invented output.

## 🏗️ How it works

```mermaid
flowchart LR
    Pages[Manual pages] --> Transcript[ManualTranscript]
    Transcript --> Sandbox[ManualSandbox]
    Sandbox --> Mask[OutputMask]
    Mask --> Run[TestManualRun]
    Pages --> Page[ManualPage and page tests]
    Help[Typer command tree] --> Coverage[TestManualHelpCoverage]
    Pages --> Coverage
```

1. **The pages are listed:** every page of the folder but its README is read, in name order, by [`tests/layout/documentation/manual/transcript/transcript.py:111`](../../../tests/layout/documentation/manual/transcript/transcript.py#L111).
2. **Transcripts are parsed:** a single fence reader returns the blocks of the wanted languages with their line numbers, in [`tests/layout/documentation/manual/transcript/transcript.py:41`](../../../tests/layout/documentation/manual/transcript/transcript.py#L41). [`tests/layout/documentation/manual/transcript/transcript.py:68`](../../../tests/layout/documentation/manual/transcript/transcript.py#L68) turns each `$ hscaffold` line of a `console` block into a command with the output the page shows.
3. **Stray lines are refused:** a `console` block that runs another program is reported by [`tests/layout/documentation/manual/transcript/transcript.py:82`](../../../tests/layout/documentation/manual/transcript/transcript.py#L82), and an `hscaffold` line in a `shell` or `powershell` block by [`tests/layout/documentation/manual/transcript/transcript.py:96`](../../../tests/layout/documentation/manual/transcript/transcript.py#L96). Two tests assert both lists are empty, from [`tests/layout/documentation/manual/run/test_run.py:18`](../../../tests/layout/documentation/manual/run/test_run.py#L18).
4. **A sample project is built:** for each page with commands, [`tests/layout/documentation/manual/sandbox/sandbox.py:100`](../../../tests/layout/documentation/manual/sandbox/sandbox.py#L100) writes a small Python project with its configuration ([`tests/layout/documentation/manual/sandbox/sandbox.py:55-61`](../../../tests/layout/documentation/manual/sandbox/sandbox.py#L55-L61)) and commits it once on `main`.
5. **The run is closed off:** [`tests/layout/documentation/manual/sandbox/sandbox.py:136`](../../../tests/layout/documentation/manual/sandbox/sandbox.py#L136) drops the caller's settings that would change output, puts only Git's folder on the `PATH`, and sets a stand-in token, a closed proxy and the null keyring. [`tests/layout/documentation/manual/sandbox/sandbox.py:174`](../../../tests/layout/documentation/manual/sandbox/sandbox.py#L174) then runs the installed script with no terminal.
6. **Commands run in page order:** [`tests/layout/documentation/manual/run/test_run.py:25`](../../../tests/layout/documentation/manual/run/test_run.py#L25) runs every command of a page on the same sample, so a later command sees what an earlier one wrote.
7. **Both sides are masked:** [`tests/layout/documentation/manual/mask/mask.py:67`](../../../tests/layout/documentation/manual/mask/mask.py#L67) normalises line endings, cuts each log record to its level and message ([`tests/layout/documentation/manual/mask/mask.py:32-36`](../../../tests/layout/documentation/manual/mask/mask.py#L32-L36)), then replaces folders, version, dates, times and durations. The page and the run must then be equal, and every mismatch of the page is listed at once.
8. **Every command and option is covered:** [`tests/layout/documentation/manual/help/tree.py:47`](../../../tests/layout/documentation/manual/help/tree.py#L47) walks the Typer application, and [`tests/layout/documentation/manual/help/test_coverage.py:33`](../../../tests/layout/documentation/manual/help/test_coverage.py#L33) and [`tests/layout/documentation/manual/help/test_coverage.py:37`](../../../tests/layout/documentation/manual/help/test_coverage.py#L37) require each command in a page, and each long option in a page that names its command.
9. **The pages are checked as text:** titles, specification links, British English, em dashes and the rich-form line in [`tests/layout/documentation/manual/test_chapter.py:15`](../../../tests/layout/documentation/manual/test_chapter.py#L15), the install channels in [`tests/layout/documentation/manual/test_install.py:13`](../../../tests/layout/documentation/manual/test_install.py#L13), credentials in [`tests/layout/documentation/manual/test_credential.py:14`](../../../tests/layout/documentation/manual/test_credential.py#L14) and the navigation of [`mkdocs.yml:39-52`](../../../mkdocs.yml#L39-L52) in [`tests/layout/documentation/manual/test_navigation.py:14`](../../../tests/layout/documentation/manual/test_navigation.py#L14).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`docs/README.md`](../../../docs/README.md) | Modified | [14-15](../../../docs/README.md#L14), [101](../../../docs/README.md#L101) | +3 | −3 |
| [`docs/manual/README.md`](../../../docs/manual/README.md) | Modified | [13-19](../../../docs/manual/README.md#L13), [42-47](../../../docs/manual/README.md#L42), [57-66](../../../docs/manual/README.md#L57), [75-103](../../../docs/manual/README.md#L75), [105-106](../../../docs/manual/README.md#L105), [118](../../../docs/manual/README.md#L118), [134-148](../../../docs/manual/README.md#L134) | +70 | −25 |
| [`docs/manual/f01-project-setup.md`](../../../docs/manual/f01-project-setup.md) | Modified | [3-164](../../../docs/manual/f01-project-setup.md#L3) | +162 | −1 |
| [`docs/manual/f02-project-adoption.md`](../../../docs/manual/f02-project-adoption.md) | Modified | [3-97](../../../docs/manual/f02-project-adoption.md#L3) | +95 | −1 |
| [`docs/manual/f03-harness-lifecycle.md`](../../../docs/manual/f03-harness-lifecycle.md) | Modified | [3-161](../../../docs/manual/f03-harness-lifecycle.md#L3) | +159 | −1 |
| [`docs/manual/f04-specifications.md`](../../../docs/manual/f04-specifications.md) | Modified | [3-291](../../../docs/manual/f04-specifications.md#L3) | +289 | −1 |
| [`docs/manual/f05-tickets.md`](../../../docs/manual/f05-tickets.md) | Modified | [3-161](../../../docs/manual/f05-tickets.md#L3) | +159 | −1 |
| [`docs/manual/f06-board-gitflow-and-release.md`](../../../docs/manual/f06-board-gitflow-and-release.md) | Modified | [4-172](../../../docs/manual/f06-board-gitflow-and-release.md#L4) | +169 | −0 |
| [`docs/manual/f07-rules-and-enforcement.md`](../../../docs/manual/f07-rules-and-enforcement.md) | Modified | [4-305](../../../docs/manual/f07-rules-and-enforcement.md#L4) | +302 | −0 |
| [`docs/manual/f08-qa-persona-fleet.md`](../../../docs/manual/f08-qa-persona-fleet.md) | Modified | [4-99](../../../docs/manual/f08-qa-persona-fleet.md#L4) | +96 | −0 |
| [`docs/manual/f09-team-collaboration.md`](../../../docs/manual/f09-team-collaboration.md) | Modified | [3-219](../../../docs/manual/f09-team-collaboration.md#L3) | +217 | −1 |
| [`docs/manual/f10-ui-mock-ups-and-screenshots.md`](../../../docs/manual/f10-ui-mock-ups-and-screenshots.md) | Modified | [4-132](../../../docs/manual/f10-ui-mock-ups-and-screenshots.md#L4) | +129 | −0 |
| [`docs/manual/f11-requirements-interview.md`](../../../docs/manual/f11-requirements-interview.md) | Modified | [4-121](../../../docs/manual/f11-requirements-interview.md#L4) | +118 | −0 |
| [`docs/manual/index.md`](../../../docs/manual/index.md) | Modified | [3-5](../../../docs/manual/index.md#L3), [7-25](../../../docs/manual/index.md#L7) | +22 | −13 |
| [`docs/manual/install.md`](../../../docs/manual/install.md) | Modified | [3-115](../../../docs/manual/install.md#L3) | +113 | −1 |
| [`tests/layout/README.md`](../../../tests/layout/README.md) | Modified | [15-16](../../../tests/layout/README.md#L15), [35](../../../tests/layout/README.md#L35), [48](../../../tests/layout/README.md#L48), [65-67](../../../tests/layout/README.md#L65), [86-93](../../../tests/layout/README.md#L86), [109-158](../../../tests/layout/README.md#L109), [254-293](../../../tests/layout/README.md#L254), [302-304](../../../tests/layout/README.md#L302), [308-309](../../../tests/layout/README.md#L308) | +110 | −18 |
| [`tests/layout/documentation/manual/help/entry.py`](../../../tests/layout/documentation/manual/help/entry.py) | Added | [1-11](../../../tests/layout/documentation/manual/help/entry.py#L1) | +11 | −0 |
| [`tests/layout/documentation/manual/help/test_coverage.py`](../../../tests/layout/documentation/manual/help/test_coverage.py) | Added | [1-44](../../../tests/layout/documentation/manual/help/test_coverage.py#L1) | +44 | −0 |
| [`tests/layout/documentation/manual/help/test_tree.py`](../../../tests/layout/documentation/manual/help/test_tree.py) | Added | [1-67](../../../tests/layout/documentation/manual/help/test_tree.py#L1) | +67 | −0 |
| [`tests/layout/documentation/manual/help/tree.py`](../../../tests/layout/documentation/manual/help/tree.py) | Added | [1-49](../../../tests/layout/documentation/manual/help/tree.py#L1) | +49 | −0 |
| [`tests/layout/documentation/manual/mask/mask.py`](../../../tests/layout/documentation/manual/mask/mask.py) | Added | [1-84](../../../tests/layout/documentation/manual/mask/mask.py#L1) | +84 | −0 |
| [`tests/layout/documentation/manual/mask/test_mask.py`](../../../tests/layout/documentation/manual/mask/test_mask.py) | Added | [1-98](../../../tests/layout/documentation/manual/mask/test_mask.py#L1) | +98 | −0 |
| [`tests/layout/documentation/manual/page/page.py`](../../../tests/layout/documentation/manual/page/page.py) | Added | [1-104](../../../tests/layout/documentation/manual/page/page.py#L1) | +104 | −0 |
| [`tests/layout/documentation/manual/page/test_page.py`](../../../tests/layout/documentation/manual/page/test_page.py) | Added | [1-119](../../../tests/layout/documentation/manual/page/test_page.py#L1) | +119 | −0 |
| [`tests/layout/documentation/manual/run/test_run.py`](../../../tests/layout/documentation/manual/run/test_run.py) | Added | [1-40](../../../tests/layout/documentation/manual/run/test_run.py#L1) | +40 | −0 |
| [`tests/layout/documentation/manual/sandbox/outcome.py`](../../../tests/layout/documentation/manual/sandbox/outcome.py) | Added | [1-25](../../../tests/layout/documentation/manual/sandbox/outcome.py#L1) | +25 | −0 |
| [`tests/layout/documentation/manual/sandbox/sandbox.py`](../../../tests/layout/documentation/manual/sandbox/sandbox.py) | Added | [1-187](../../../tests/layout/documentation/manual/sandbox/sandbox.py#L1) | +187 | −0 |
| [`tests/layout/documentation/manual/sandbox/test_sandbox.py`](../../../tests/layout/documentation/manual/sandbox/test_sandbox.py) | Added | [1-78](../../../tests/layout/documentation/manual/sandbox/test_sandbox.py#L1) | +78 | −0 |
| [`tests/layout/documentation/manual/test_chapter.py`](../../../tests/layout/documentation/manual/test_chapter.py) | Added | [1-104](../../../tests/layout/documentation/manual/test_chapter.py#L1) | +104 | −0 |
| [`tests/layout/documentation/manual/test_credential.py`](../../../tests/layout/documentation/manual/test_credential.py) | Added | [1-61](../../../tests/layout/documentation/manual/test_credential.py#L1) | +61 | −0 |
| [`tests/layout/documentation/manual/test_install.py`](../../../tests/layout/documentation/manual/test_install.py) | Added | [1-45](../../../tests/layout/documentation/manual/test_install.py#L1) | +45 | −0 |
| [`tests/layout/documentation/manual/test_navigation.py`](../../../tests/layout/documentation/manual/test_navigation.py) | Added | [1-29](../../../tests/layout/documentation/manual/test_navigation.py#L1) | +29 | −0 |
| [`tests/layout/documentation/manual/transcript/command.py`](../../../tests/layout/documentation/manual/transcript/command.py) | Added | [1-22](../../../tests/layout/documentation/manual/transcript/command.py#L1) | +22 | −0 |
| [`tests/layout/documentation/manual/transcript/test_transcript.py`](../../../tests/layout/documentation/manual/transcript/test_transcript.py) | Added | [1-84](../../../tests/layout/documentation/manual/transcript/test_transcript.py#L1) | +84 | −0 |
| [`tests/layout/documentation/manual/transcript/transcript.py`](../../../tests/layout/documentation/manual/transcript/transcript.py) | Added | [1-116](../../../tests/layout/documentation/manual/transcript/transcript.py#L1) | +116 | −0 |
| **35 files** | | | **+3580** | **−66** |
<!-- /changes -->

- [`docs/README.md:14-15`](../../../docs/README.md#L14-L15): the status note and the tree comment say the manual is now written and its commands are run ([`docs/README.md:101`](../../../docs/README.md#L101)).
- [`docs/manual/README.md:42-47`](../../../docs/manual/README.md#L42-L47) states which blocks are run and that no page shows a token; [`docs/manual/README.md:69-106`](../../../docs/manual/README.md#L69-L106) describes the checks, the masks and exactly what the sandbox drops and sets.
- [`docs/manual/index.md:1-25`](../../../docs/manual/index.md#L1-L25) lists the chapters. [`docs/manual/install.md:11-82`](../../../docs/manual/install.md#L11-L82) gives each channel of D17, [`docs/manual/install.md:84-94`](../../../docs/manual/install.md#L84-L94) the version check that is run, and [`docs/manual/install.md:96-115`](../../../docs/manual/install.md#L96-L115) checksums, the unsigned programs and the telemetry default.
- [`docs/manual/f01-project-setup.md:1-164`](../../../docs/manual/f01-project-setup.md#L1-L164): the setup wizard and telemetry. [`docs/manual/f02-project-adoption.md:19-44`](../../../docs/manual/f02-project-adoption.md#L19-L44): the scan and dry run of the managed sample, and the other options in prose.
- [`docs/manual/f03-harness-lifecycle.md:11-147`](../../../docs/manual/f03-harness-lifecycle.md#L11-L147): upgrade, uninstall, doctor and workflow, with real output for the offline commands.
- [`docs/manual/f04-specifications.md:23-291`](../../../docs/manual/f04-specifications.md#L23-L291): the specification commands, each shown with what it prints on the sample, including its refusals.
- [`docs/manual/f05-tickets.md:14-45`](../../../docs/manual/f05-tickets.md#L14-L45): the real refusal of `ticket open` without a roadmap, then help for the rest of the group. [`docs/manual/f09-team-collaboration.md:9-11`](../../../docs/manual/f09-team-collaboration.md#L9-L11) says why `whoami` and `claim` show help, and [`docs/manual/f09-team-collaboration.md:140-148`](../../../docs/manual/f09-team-collaboration.md#L140-L148) covers credentials.
- [`docs/manual/f06-board-gitflow-and-release.md:1-172`](../../../docs/manual/f06-board-gitflow-and-release.md#L1-L172) and [`docs/manual/f08-qa-persona-fleet.md:1-99`](../../../docs/manual/f08-qa-persona-fleet.md#L1-L99): commands that reach a host, an AI tool or the network, shown as help with prose.
- [`docs/manual/f07-rules-and-enforcement.md:41-129`](../../../docs/manual/f07-rules-and-enforcement.md#L41-L129): a rule written, enforced, checked and measured in sequence on the sample. [`docs/manual/f07-rules-and-enforcement.md:293-302`](../../../docs/manual/f07-rules-and-enforcement.md#L293-L302): the status line.
- [`docs/manual/f10-ui-mock-ups-and-screenshots.md:44-59`](../../../docs/manual/f10-ui-mock-ups-and-screenshots.md#L44-L59) and [`docs/manual/f11-requirements-interview.md:45-53`](../../../docs/manual/f11-requirements-interview.md#L45-L53): the real output of `spec gui check` and of `interview --report` with no record.
- [`tests/layout/README.md:109-157`](../../../tests/layout/README.md#L109-L157): the new test files and how the manual's tests work.
- [`tests/layout/documentation/manual/page/page.py:1-104`](../../../tests/layout/documentation/manual/page/page.py#L1-L104) with [`tests/layout/documentation/manual/page/test_page.py:1-119`](../../../tests/layout/documentation/manual/page/test_page.py#L1-L119): the reader of a page (title, sections, blocks, links) and its tests.
- [`tests/layout/documentation/manual/test_chapter.py:1-104`](../../../tests/layout/documentation/manual/test_chapter.py#L1-L104), [`tests/layout/documentation/manual/test_install.py:1-45`](../../../tests/layout/documentation/manual/test_install.py#L1-L45), [`tests/layout/documentation/manual/test_credential.py:1-61`](../../../tests/layout/documentation/manual/test_credential.py#L1-L61) and [`tests/layout/documentation/manual/test_navigation.py:1-29`](../../../tests/layout/documentation/manual/test_navigation.py#L1-L29): the checks on the pages.
- [`tests/layout/documentation/manual/transcript/transcript.py:1-116`](../../../tests/layout/documentation/manual/transcript/transcript.py#L1-L116), [`tests/layout/documentation/manual/transcript/command.py:1-22`](../../../tests/layout/documentation/manual/transcript/command.py#L1-L22) and [`tests/layout/documentation/manual/transcript/test_transcript.py:1-84`](../../../tests/layout/documentation/manual/transcript/test_transcript.py#L1-L84): the transcript reader, one command of it, and their tests.
- [`tests/layout/documentation/manual/mask/mask.py:1-84`](../../../tests/layout/documentation/manual/mask/mask.py#L1-L84) and [`tests/layout/documentation/manual/mask/test_mask.py:1-98`](../../../tests/layout/documentation/manual/mask/test_mask.py#L1-L98): the masks and their tests.
- [`tests/layout/documentation/manual/sandbox/sandbox.py:1-187`](../../../tests/layout/documentation/manual/sandbox/sandbox.py#L1-L187), [`tests/layout/documentation/manual/sandbox/outcome.py:1-25`](../../../tests/layout/documentation/manual/sandbox/outcome.py#L1-L25) and [`tests/layout/documentation/manual/sandbox/test_sandbox.py:1-78`](../../../tests/layout/documentation/manual/sandbox/test_sandbox.py#L1-L78): the sample project, the result of one run and their tests.
- [`tests/layout/documentation/manual/run/test_run.py:1-40`](../../../tests/layout/documentation/manual/run/test_run.py#L1-L40): the test that runs every command of every page.
- [`tests/layout/documentation/manual/help/tree.py:1-49`](../../../tests/layout/documentation/manual/help/tree.py#L1-L49), [`tests/layout/documentation/manual/help/entry.py:1-11`](../../../tests/layout/documentation/manual/help/entry.py#L1-L11), [`tests/layout/documentation/manual/help/test_tree.py:1-67`](../../../tests/layout/documentation/manual/help/test_tree.py#L1-L67) and [`tests/layout/documentation/manual/help/test_coverage.py:1-44`](../../../tests/layout/documentation/manual/help/test_coverage.py#L1-L44): the command tree and the coverage of the help.

## 🧪 How to test it

From the repository root. The first command runs the manual's tests, which need Git and the installed `hscaffold`; the second builds the site and fails on any warning.

```bash
uv run pytest tests/layout/documentation/manual -n 2
uv run mkdocs build --strict
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 44075 passed, 59 skipped, 73 xfailed.
- [mypy](tests-evidences/mypy.txt): no issue in 7061 source files.
- [ruff check](tests-evidences/ruff-check.txt): all checks passed.
- [ruff format](tests-evidences/ruff-format.txt): 19 files already formatted.
- [onto develop](tests-evidences/onto-develop.txt): the checks ran on a commit that holds `origin/develop`.
- [ticket references](tests-evidences/ticket-refs.txt): no finding.
- [structure with open tickets](tests-evidences/structure-with-open-tickets.txt): no folder goes over the limit.
- [verdict](tests-evidences/verdict.json): the checks passed.

## 🧐 Assumptions accepted

- Inline code in the prose is an accepted way to write a command the sandbox cannot run, such as `ticket plan`, `approve`, `run` and `claim take` or `handover`. AC3 is read as applying to the console transcripts.
- The sandbox's configuration (`project.name: demo-project`, `languages: []`, `git.host: plain`, `project-management.tool: none`, `ai-tools: []`) invents no value. It is the smallest file that `HarnessConfigFile` accepts, and [`tests/layout/documentation/manual/sandbox/test_sandbox.py:43`](../../../tests/layout/documentation/manual/sandbox/test_sandbox.py#L43) loads it.
- The exit codes the prose states (spec check 0, spec change new 1, findings 2, doctor 2) are not compared by the test. They match the Notes of [`src/hscaffold/command/spec/spec.py`](../../../src/hscaffold/command/spec/spec.py) and [`src/hscaffold/command/spec/change.py`](../../../src/hscaffold/command/spec/change.py), and doctor prints its own code.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`docs/manual/index.md`](../../../docs/manual/index.md), [`docs/manual/f04-specifications.md`](../../../docs/manual/f04-specifications.md) | Say once that a log line is shown as its level and message: a real run prints the time, logger, process, thread and file and line before it. |
| [`docs/manual/f03-harness-lifecycle.md:8`](../../../docs/manual/f03-harness-lifecycle.md#L8), [`docs/manual/f04-specifications.md:11`](../../../docs/manual/f04-specifications.md#L11), [`tests/layout/documentation/manual/sandbox/sandbox.py:32`](../../../tests/layout/documentation/manual/sandbox/sandbox.py#L32) | Write "a plain Git host" instead of "a plain Git remote": the sample has no remote. |
| [`tests/layout/documentation/manual/transcript/transcript.py:96`](../../../tests/layout/documentation/manual/transcript/transcript.py#L96), [`tests/layout/documentation/manual/transcript/test_transcript.py`](../../../tests/layout/documentation/manual/transcript/test_transcript.py) | Also report `bash` and `sh` fences and the `hscaffold.exe` and `& hscaffold` forms, with a test for each. |
| [`docs/manual/f10-ui-mock-ups-and-screenshots.md:11`](../../../docs/manual/f10-ui-mock-ups-and-screenshots.md#L11) | Wrap the line longer than 120 characters, and fix the rich-help note ([`docs/manual/f10-ui-mock-ups-and-screenshots.md:61`](../../../docs/manual/f10-ui-mock-ups-and-screenshots.md#L61)) under output that is no longer help. |
| [`docs/manual/f07-rules-and-enforcement.md:63-64`](../../../docs/manual/f07-rules-and-enforcement.md#L63-L64) | Rewrite the sentence that gives an odd reason for not showing the `rule new` help. |
| [`docs/manual/f02-project-adoption.md:23-38`](../../../docs/manual/f02-project-adoption.md#L23-L38), [`tests/layout/documentation/manual/sandbox/sandbox.py`](../../../tests/layout/documentation/manual/sandbox/sandbox.py) | Show a real scan of a project that is not adopted yet. |
| [`docs/manual/f01-project-setup.md`](../../../docs/manual/f01-project-setup.md), [`docs/manual/f06-board-gitflow-and-release.md`](../../../docs/manual/f06-board-gitflow-and-release.md), [`docs/manual/f08-qa-persona-fleet.md`](../../../docs/manual/f08-qa-persona-fleet.md), [`docs/manual/f09-team-collaboration.md`](../../../docs/manual/f09-team-collaboration.md) | Check whether `telemetry on`, `board branches`, `board prune`, `qa doctor`, `claim release` and `claim idle` run offline, and show their real output where they do. |
| [`docs/manual/README.md:85-92`](../../../docs/manual/README.md#L85-L92) | Name `PYTHON_KEYRING_BACKEND` and the Git date variables in the list of what the sandbox sets. |
