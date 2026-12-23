# 🎫 T2.02: Python pack: uv, ruff, mypy, pytest

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Adds the Python language pack, registered under the name `python`, so the engine finds it with the other packs.
- Declares two toolchains, `default` (uv, ruff, mypy, pytest) and `poetry` (Poetry, ruff, mypy, pytest), `default` first.
- Gives the five commands of each toolchain and refuses a toolchain the pack does not declare, naming the declared ones.
- Lists the skeleton of a project (a project file, a package and a first test) whose generated project passes its own five commands.
- CI installs Poetry, so that the `poetry` toolchain is run on every system.

## 🏗️ How it works

1. **Registration:** the entry-point group `hscaffold.language_packs` points `python` at the pack class, in [`pyproject.toml:21-22`](../../../pyproject.toml#L21-L22), so the T2.01 contract suite finds it unchanged.
2. **Data of the pack:** the toolchains, the heavy commands and the template names are `ClassVar`s of [`PythonPack`](../../../src/hscaffold/packs/python/python.py#L29), from [`python.py:52-81`](../../../src/hscaffold/packs/python/python.py#L52-L81).
3. **Description:** `describe()` builds the `PackDescription` from those constants, with the toolchain names in declaration order, in [`python.py:117-129`](../../../src/hscaffold/packs/python/python.py#L117-L129).
4. **Commands:** `commands(toolchain)` checks the toolchain, then builds the five `ToolchainCommand`s in the order of `COMMAND_NAMES`, `install`, `typecheck` and `test` heavy and the others light, in [`python.py:197-223`](../../../src/hscaffold/packs/python/python.py#L197-L223). An unknown toolchain is logged at `ERROR`, then raised by [`_unknown_toolchain`](../../../src/hscaffold/packs/python/python.py#L96-L111), which lists the declared names.
5. **Skeleton:** `skeleton()` always uses the `default` toolchain ([`python.py:142-152`](../../../src/hscaffold/packs/python/python.py#L142-L152)). It calls `toolchain_skeleton()`, which checks the toolchain, refuses a folder that is not relative, then gives three files per folder, in [`python.py:154-195`](../../../src/hscaffold/packs/python/python.py#L154-L195).
6. **Package folder:** `package_name()` lower-cases the project name, turns each run of other characters into one underscore, and guards an empty name, a leading digit and a keyword, in [`python.py:308-326`](../../../src/hscaffold/packs/python/python.py#L308-L326).
7. **Templates:** the generated project file of each toolchain holds the fixed `[project] name`, the Python version and the ruff, mypy and pytest tables. The name is on line 2 of [`pyproject-default.toml.tpl`](../../../src/hscaffold/packs/python/templates/pyproject-default.toml.tpl#L2) and of [`pyproject-poetry.toml.tpl`](../../../src/hscaffold/packs/python/templates/pyproject-poetry.toml.tpl#L2). `template_path()` gives where they sit ([`python.py:328-337`](../../../src/hscaffold/packs/python/python.py#L328-L337)).
8. **Other operations:** `recognise`, `checks`, `hook_commands`, `ci_steps`, `config_files`, `read_settings`, `rules`, `agent_instructions` and `scan` give the empty answer the interface allows, in [`python.py:131-306`](../../../src/hscaffold/packs/python/python.py#L131-L306).
9. **Proof:** the generated-project test renders the skeleton into a folder, then runs the five commands of the toolchain, for the names `demo` and `My "Shop" \ Ltd`, in [`test_generated_project.py:70-95`](../../../tests/packs/python/python/test_generated_project.py#L70-L95). It skips when the program is missing locally and fails when `CI` is set ([`test_generated_project.py:81-83`](../../../tests/packs/python/python/test_generated_project.py#L81-L83)).
10. **CI:** the `checks` job installs Poetry with `pipx` before the tests, in [`ci.yml:126-127`](../../../.github/workflows/ci.yml#L126-L127).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/.graphify/GRAPH_REPORT.md`](../../../.github/workflows/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +1 | −1 |
| [`.github/workflows/.graphify/graph.svg`](../../../.github/workflows/.graphify/graph.svg) | Modified | 🔄 generated | +6 | −6 |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Modified | [51-56](../../../.github/workflows/README.md#L51), [70](../../../.github/workflows/README.md#L70), [77-79](../../../.github/workflows/README.md#L77), [138](../../../.github/workflows/README.md#L138), [140-142](../../../.github/workflows/README.md#L140) | +14 | −4 |
| [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml) | Modified | [9](../../../.github/workflows/ci.yml#L9), [126-127](../../../.github/workflows/ci.yml#L126) | +3 | −0 |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [21-23](../../../pyproject.toml#L21) | +3 | −0 |
| [`src/hscaffold/packs/python/README.md`](../../../src/hscaffold/packs/python/README.md) | Modified | [1-3](../../../src/hscaffold/packs/python/README.md#L1), [5-10](../../../src/hscaffold/packs/python/README.md#L5), [12-164](../../../src/hscaffold/packs/python/README.md#L12) | +162 | −3 |
| [`src/hscaffold/packs/python/python.py`](../../../src/hscaffold/packs/python/python.py) | Added | [1-337](../../../src/hscaffold/packs/python/python.py#L1) | +337 | −0 |
| [`src/hscaffold/packs/python/templates/package-init.py.tpl`](../../../src/hscaffold/packs/python/templates/package-init.py.tpl) | Added | [1](../../../src/hscaffold/packs/python/templates/package-init.py.tpl#L1) | +1 | −0 |
| [`src/hscaffold/packs/python/templates/pyproject-default.toml.tpl`](../../../src/hscaffold/packs/python/templates/pyproject-default.toml.tpl) | Added | [1-30](../../../src/hscaffold/packs/python/templates/pyproject-default.toml.tpl#L1) | +30 | −0 |
| [`src/hscaffold/packs/python/templates/pyproject-poetry.toml.tpl`](../../../src/hscaffold/packs/python/templates/pyproject-poetry.toml.tpl) | Added | [1-31](../../../src/hscaffold/packs/python/templates/pyproject-poetry.toml.tpl#L1) | +31 | −0 |
| [`src/hscaffold/packs/python/templates/test-project.py.tpl`](../../../src/hscaffold/packs/python/templates/test-project.py.tpl) | Added | [1-5](../../../src/hscaffold/packs/python/templates/test-project.py.tpl#L1) | +5 | −0 |
| [`tests/packs/python/python/test_commands.py`](../../../tests/packs/python/python/test_commands.py) | Added | [1-86](../../../tests/packs/python/python/test_commands.py#L1) | +86 | −0 |
| [`tests/packs/python/python/test_description.py`](../../../tests/packs/python/python/test_description.py) | Added | [1-65](../../../tests/packs/python/python/test_description.py#L1) | +65 | −0 |
| [`tests/packs/python/python/test_generated_project.py`](../../../tests/packs/python/python/test_generated_project.py) | Added | [1-95](../../../tests/packs/python/python/test_generated_project.py#L1) | +95 | −0 |
| [`tests/packs/python/python/test_other_operations.py`](../../../tests/packs/python/python/test_other_operations.py) | Added | [1-94](../../../tests/packs/python/python/test_other_operations.py#L1) | +94 | −0 |
| [`tests/packs/python/python/test_skeleton.py`](../../../tests/packs/python/python/test_skeleton.py) | Added | [1-119](../../../tests/packs/python/python/test_skeleton.py#L1) | +119 | −0 |
| **16 files** | | | **+1052** | **−14** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), lines [`21-22`](../../../pyproject.toml#L21-L22): the entry point of the pack.
- [`src/hscaffold/packs/python/python.py`](../../../src/hscaffold/packs/python/python.py): the pack class described above.
- [`src/hscaffold/packs/python/templates/`](../../../src/hscaffold/packs/python/templates/pyproject-default.toml.tpl): the four templates. Both `pyproject` templates carry the fixed name `generated-project` (line 2), `requires-python` (line 4), ruff `py311` and mypy `3.11`. The Poetry one has `package-mode = false` ([line 8](../../../src/hscaffold/packs/python/templates/pyproject-poetry.toml.tpl#L8)). The [package template](../../../src/hscaffold/packs/python/templates/package-init.py.tpl) and the [first test](../../../src/hscaffold/packs/python/templates/test-project.py.tpl) are one line each and one short file.
- [`src/hscaffold/packs/python/README.md`](../../../src/hscaffold/packs/python/README.md), lines [`89-90`](../../../src/hscaffold/packs/python/README.md#L89-L90): the pack's README, with the reason for the fixed name.
- [`.github/workflows/ci.yml`](../../../.github/workflows/ci.yml), lines [`9`](../../../.github/workflows/ci.yml#L9) and [`126-127`](../../../.github/workflows/ci.yml#L126-L127): the Poetry step. [`.github/workflows/README.md`](../../../.github/workflows/README.md) says so, and the folder's graph in [`GRAPH_REPORT.md`](../../../.github/workflows/.graphify/GRAPH_REPORT.md) and [`graph.svg`](../../../.github/workflows/.graphify/graph.svg) is redrawn.
- [`tests/packs/python/python/`](../../../tests/packs/python/python/test_description.py): five test files, one per concern: [`test_description.py`](../../../tests/packs/python/python/test_description.py) (description and registration), [`test_commands.py`](../../../tests/packs/python/python/test_commands.py), [`test_skeleton.py`](../../../tests/packs/python/python/test_skeleton.py), [`test_other_operations.py`](../../../tests/packs/python/python/test_other_operations.py) and [`test_generated_project.py`](../../../tests/packs/python/python/test_generated_project.py) (the five commands for both toolchains and both names, lines 52-95).

## 🧪 How to test it

```bash
uv run pytest tests/packs/python -rs
uv run pytest tests/conventions -n 2
uv run ruff check src tests && uv run mypy src tests --exclude "^tests/(harness|ci)/"
```

The first shows which generated-project cases run and which skip (the Poetry ones skip where Poetry is not installed).

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 4159 passed, 10 skipped.
- [pytest of the harness](tests-evidences/pytest-harness.txt), [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt).
- [The branch merged onto develop](tests-evidences/onto-develop.txt), [the ticket's references](tests-evidences/ticket-refs.txt), [the rendered plan](tests-evidences/plan-view.txt), [the planner's facts](tests-evidences/planner-facts.md) and [the review findings](tests-evidences/review-findings.json).

## 🧐 Assumptions accepted

- The generated project's `[project] name` is the fixed `generated-project`. Neither toolchain builds the project: the uv template has no build-system and the Poetry one has `package-mode = false`. So the distribution name is never published, and a fixed valid name meets E-F1-01 (any project name of 1 to 100 characters) without inventing a normalisation rule the specifications do not state.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`pyproject-default.toml.tpl`](../../../src/hscaffold/packs/python/templates/pyproject-default.toml.tpl) and [`pyproject-poetry.toml.tpl`](../../../src/hscaffold/packs/python/templates/pyproject-poetry.toml.tpl) | The Python version 3.11 is written six times (requires-python, target-version and python_version in each template). When Q1 is answered, all six must change in step. Keep it in one place, or record why it cannot be, and note it in IMPLEMENTATION.md. |
| [`python.py`](../../../src/hscaffold/packs/python/python.py) | TOOLCHAINS, HEAVY_COMMANDS and PYPROJECT_TEMPLATES are data hard-coded as ClassVars. Consider a catalogue in the pack's folder when T2.03 adds the TypeScript toolchains, so that adding a variant does not need a code change (REQ-T02-05). |
| [`python.py`](../../../src/hscaffold/packs/python/python.py) | `skeleton()` always uses `default`, and the poetry skeleton is reachable only through the extra public method `toolchain_skeleton()`. Acceptable while HarnessConfig has no `{id, toolchain}` entry (T2.06). Record it in IMPLEMENTATION.md so that T2.06 and T2.07 switch `skeleton()` to read the entry. |
| [`README.md`](../../../src/hscaffold/packs/python/README.md) | The Status note says the empty operations are filled "from P2 of the roadmap on". TICKET.md places rules, adopt reading and hooks in P3 and P7. Name those phases. Also check that `ticket_tree.py finish` commits the new `.graphify/` graph of the folder: it is untracked today and outside the ticket's diff, while the README links to it. |
| [`pytest.txt`](tests-evidences/pytest.txt) | The run reports "10 skipped" with no names, so the evidence does not show whether the `default` case of the five-commands test ran. Keep a verbose (`-rs`) run of `tests/packs/python` as evidence for criteria 2 and 3. |
| [`ci.yml`](../../../.github/workflows/ci.yml) | Poetry picks the Python on PATH, and on the nightly Windows and macOS runners that is not pinned to the matrix Python. Consider `poetry env use` with the matrix Python, or set POETRY_PYTHON. Also watch the job's 20-minute timeout now that two real installs run in it. |
| [`test_generated_project.py`](../../../tests/packs/python/python/test_generated_project.py) | The poetry cases skip on a machine without poetry, so the poetry case with `My "Shop" \ Ltd` only runs in CI. When the CI run of this pull request is green, link it as evidence. Owner: test-writer of this file. |
| [`README.md`](../../../src/hscaffold/packs/python/README.md) | "a free project name is no valid distribution name" reads oddly. Suggest: "a project name may hold spaces or quotes that no distribution name allows". Owner: K07 documentation. |
