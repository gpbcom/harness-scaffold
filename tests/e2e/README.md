<p align="center">
  <h1 align="center">🧪 <code>e2e/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
</p>

<p align="center">
  <b>The end-to-end tests</b> run a whole <b>generation</b> of <code>hscaffold init</code> on a temporary folder, then check
  the project it writes: its toolchain commands pass, its <b>manifest</b> lists every managed file, and its outcomes are
  the ones the use case promises. They run the real steps, with no stand-in for the generation.
</p>

> [!NOTE]
> **Status:** `generations/` checks the generation that [`SetupGeneration`](../../src/hscaffold/modules/setup/generations/generation.py)
> runs (T2.07). The checks of Windows, macOS and Linux are judged by CI, not by the machine that writes the tests. No
> command calls the generation yet, so these tests call it directly.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the tests that run the product as a user does: a generation writes a project in a temporary folder, and
the test reads what it wrote. The tests of each module sit beside its code, in `tests/`; the tests here cross several
modules at once, so they live apart. Each file of `generations/` is one class, `TestOutcomes` or `TestToolchains`, and
each runs one generation per test.

The folder is specified by [02-functional](../../docs/specs/02-functional/README.md), with the generation of
[UC-F1-07](../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md),
and it is filled from P2 of the [roadmap](../../docs/specs/00-vision/roadmap/README.md) on.

## 💼 Business logic

The acceptance criteria 1 to 10 of [T2.07](../../docs/tickets/T2.07/TICKET.md) are the business checks. Each one is a test:

| Criterion | What it says | Test |
| --- | --- | --- |
| 1 | A Python project with its default toolchain passes `uv sync`, `uv run ruff check`, `uv run mypy` and `uv run pytest`, and holds `CLAUDE.md` and a manifest | `TestToolchains.test_a_python_project_with_its_default_toolchain_passes_uv_ruff_mypy_and_pytest` |
| 2 | A `harness.yaml` with a non-default toolchain gives that toolchain's skeleton, and the project passes its commands | `TestToolchains.test_a_python_project_with_the_poetry_toolchain_passes_the_poetry_commands` |
| 3 | The TypeScript pack passes `pnpm install`, `pnpm run lint`, `pnpm run test` and `pnpm run build` | `TestToolchains.test_a_typescript_project_passes_pnpm_install_lint_test_and_build` |
| 4 | `hscaffold doctor` reports the project healthy with exit code 0, and the manifest lists each managed file with its hash | `TestToolchains.test_hscaffold_doctor_reports_the_generated_project_healthy` and `TestToolchains.test_the_manifest_lists_each_managed_file_with_its_hash` |
| 5 | With `NO_COLOR` or no terminal, the progress is plain, one line at the start and one at the end of each step, with no question asked | `TestOutcomes.test_the_plain_output_has_no_escape_code_and_one_line_at_the_start_and_end_of_each_step` and `TestOutcomes.test_no_question_is_read_while_the_project_is_generated` |
| 6 | A failure in the third step leaves steps one and two `done`, the third `failed` with its cause, and no half-written file | `TestOutcomes.test_a_failure_in_the_third_step_leaves_the_first_two_done_and_the_third_failed` and `TestOutcomes.test_a_failure_leaves_no_half_written_file` |
| 7 | A file that exists and is in no manifest makes the step fail, names the file and leaves it unchanged | `TestOutcomes.test_an_existing_unmanaged_file_makes_the_step_fail_naming_it` and `TestOutcomes.test_an_existing_unmanaged_file_is_left_unchanged` |
| 8 | A Git host or a management tool whose adapter is not built is `skipped` with the reason `adapter not available yet`, and the exit code is 0 | `TestOutcomes.test_a_host_and_a_management_tool_without_adapter_are_skipped_and_the_exit_code_is_zero` |
| 9 | A summary that is not confirmed starts no generation, and the folder is as it was | `TestOutcomes.test_without_a_harness_file_the_generation_raises_and_the_folder_is_unchanged` (the closest check: without `harness.yaml`, nothing is written) |
| 10 | No key of `harness.yaml` and no generated file holds a credential | `TestToolchains.test_no_credential_of_the_environment_is_written_anywhere` |

Three more checks come from the same use case: two generations in two folders give the same bytes
(`TestOutcomes.test_two_generations_in_two_folders_give_the_same_bytes`), and a Python project with Claude Code is generated
in under five seconds (`TestOutcomes.test_a_python_project_with_claude_code_is_generated_in_under_five_seconds`).

### Commands skipped when their tool is missing

The toolchain commands run on the machine that runs the tests, so a test that needs a tool the machine does not have is
skipped, not failed. [`run_command()`](generations/helpers.py) checks the executable named by the first word of each command
with `require()`, and calls `pytest.skip` with its name when it is not on the `PATH`. The tests that need one of them are:

| Executable | Needed by |
| --- | --- |
| `uv` | The Python default toolchain (criterion 1) |
| `poetry` | The Poetry toolchain (criterion 2) |
| `pnpm` | The TypeScript pack (criterion 3) |
| `git` | The `git-init` step, in the outcome tests and the generation of the project |
| `hscaffold` | The doctor check (criterion 4), found beside the tests by `console_script()` |

A skip is reported by pytest with its reason, so a run on a machine without `pnpm` shows the TypeScript test as skipped,
and never as passed.

## ⚙️ How it works

Each test calls the helpers of [`generations/helpers.py`](generations/helpers.py). They write a `harness.yaml` in a
temporary folder, build the roots and a console that writes to a buffer, run the generation, and then read the files back.

```mermaid
flowchart TD
    test[Test in TestToolchains or TestOutcomes] --> cfg[write_config: harness.yaml in tmp_path]
    cfg --> roots[roots: the project and home folders]
    roots --> gen[generate: SetupGeneration.generate]
    gen --> project[(Generated project in tmp_path)]
    project --> cmd[run_command: the toolchain commands]
    cmd --> need{Executable on the PATH?}
    need -- no --> skip[pytest.skip with its name]
    need -- yes --> assert[Assert the exit code and the files]
    project --> tree[tree: the bytes of every file]
    tree --> same[Compare two generations]
```

1. **Write the configuration.** [`write_config()`](generations/helpers.py) writes `harness.yaml` in the temporary folder, with the
   languages, the AI tools and the modules the test chooses.
2. **Build the roots and the console.** [`roots()`](generations/helpers.py) gives the project and home folders, and
   [`plain_console()`](generations/helpers.py) gives a console without colour, which the plain-output check reads.
3. **Generate.** [`generate()`](generations/helpers.py) runs `SetupGeneration`, as `hscaffold init` will, on the folder.
4. **Run the commands.** [`run_command()`](generations/helpers.py) runs a command in the generated project. It skips the test
   when the executable is missing, and [`console_script()`](generations/helpers.py) finds the `hscaffold` script of the
   environment that runs the tests.
5. **Compare the bytes.** [`tree()`](generations/helpers.py) reads every file of a folder, so that two generations can be
   compared byte for byte, as the determinism check does.

The folders are the temporary ones of pytest, under its own `tmp_path`.

## 🕸️ Code graph

![graphify graph of e2e](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the tests of this folder: each node is a
test, a helper or a class, each colour a community of tests that use each other, and a dashed edge a link graphify inferred
rather than read. The [graph report](.graphify/GRAPH_REPORT.md) lists its communities and its most connected nodes. Its most
connected nodes are `TestOutcomes`, `generate()`, `TestToolchains`, `write_config()` and `require()`.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder tests/e2e
```

## 📁 Structure

```text
e2e/
├── README.md                 # This page
└── generations/              # The generation of a project, checked end to end
    ├── helpers.py            # write_config, roots, generate, run_command, require, tree
    ├── test_outcomes.py      # TestOutcomes: the plain output, the failures, the skips and the determinism
    └── test_toolchains.py    # TestToolchains: the toolchain commands, doctor, the manifest and the credentials
```

## 🚀 Usage

```bash
uv run pytest tests/e2e/generations -n 2
```

The tests run from the repository root, with the environment of `uv sync`. A test that needs a missing tool is skipped.

## ✅ Testing

The folder is itself the test suite: its tests are the checks above. CI runs them on each platform, where the toolchains
are installed. Run one file at a time while developing:

```bash
uv run pytest tests/e2e/generations/test_outcomes.py -n 2
uv run pytest tests/e2e/generations/test_toolchains.py -n 2
```

## 📖 Related documentation

- [F1, the project setup](../../docs/specs/02-functional/f01-project-setup/README.md), with [UC-F1-07, the generation](../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).
- [The setup module](../../src/hscaffold/modules/setup/README.md), which holds the generation the tests run.
- [T2.07, the generation with progress bars](../../docs/tickets/T2.07/TICKET.md).

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
