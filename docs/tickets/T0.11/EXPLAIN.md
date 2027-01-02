# 🎫 T0.11: README skeleton with the logo placeholder, and the MkDocs Material site skeleton

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The root README now has the shape of the source project's: a centred header with the placeholder logo, a status note, 13 sections in order, a Mermaid diagram and a footer.
- What is not built yet is marked as coming with its phase, so the README states only real counts, commands and versions.
- A MkDocs Material site skeleton builds with `uv run mkdocs build --strict`: a home page, a manual home, an install page, one empty chapter for each of F1 to F11 and a technical home, all in the navigation.
- The site shows the logo mark placeholder, and the specifications, tickets and READMEs are left out of it.

## 🏗️ How it works

1. **The README header and note:** the centred block holds the placeholder logo [`assets/logo.svg`](../../../assets/logo.svg), the title, the badges and the pitch, in [`README.md:1-16`](../../../README.md#L1-L16). The status note that tells the reader the engine is in P0 is in [`README.md:18-20`](../../../README.md#L18-L20).
2. **The README sections:** 13 `##` sections follow, from [`README.md:22`](../../../README.md#L22) (Table of contents) to [`README.md:229`](../../../README.md#L229) (Licence). Quick start has the sub-headings Prerequisites, Install and First run, from [`README.md:78`](../../../README.md#L78). The Security sentence says secrets "will be" read from the keyring or the environment (coming in P4), in [`README.md:225-227`](../../../README.md#L225-L227).
3. **The site pages:** [`docs/index.md`](../../../docs/index.md) is the home page. The manual has [`docs/manual/index.md`](../../../docs/manual/index.md), [`docs/manual/install.md`](../../../docs/manual/install.md) and one chapter for each capability, from [`docs/manual/f01-project-setup.md`](../../../docs/manual/f01-project-setup.md) to [`docs/manual/f11-requirements-interview.md`](../../../docs/manual/f11-requirements-interview.md). The technical part has [`docs/technical/index.md`](../../../docs/technical/index.md). Each page says it is written in P9 and links the specification by its absolute GitHub URL.
4. **The site configuration:** [`mkdocs.yml`](../../../mkdocs.yml) reads `docs/` ([`mkdocs.yml:3`](../../../mkdocs.yml#L3)), uses the Material theme with a light and a dark palette ([`mkdocs.yml:4-17`](../../../mkdocs.yml#L4-L17)) and the search plugin ([`mkdocs.yml:18-19`](../../../mkdocs.yml#L18-L19)).
5. **The logo:** `custom_dir: assets` ([`mkdocs.yml:6`](../../../mkdocs.yml#L6)) lets `logo: logo-mark.svg` find [`assets/logo-mark.svg`](../../../assets/logo-mark.svg) as the site logo and favicon ([`mkdocs.yml:7-8`](../../../mkdocs.yml#L7-L8)).
6. **Strictness and exclusions:** missing nav pages and broken links warn ([`mkdocs.yml:20-26`](../../../mkdocs.yml#L20-L26)), and `--strict` turns each warning into a failure. `exclude_docs` leaves out every README, `specs/`, `tickets/`, `harness/` and two long documents ([`mkdocs.yml:27-34`](../../../mkdocs.yml#L27-L34)).
7. **The navigation:** Home, User manual (13 pages) and Technical documentation, in [`mkdocs.yml:35-52`](../../../mkdocs.yml#L35-L52). The file stays plain YAML, so `yaml.safe_load` reads it.
8. **The dependencies:** `mkdocs>=1.6` and `mkdocs-material>=9.5,<9.7` join the dev group in [`pyproject.toml:26-27`](../../../pyproject.toml#L26-L27), and `/site/` is ignored in [`.gitignore:23-24`](../../../.gitignore#L23-L24).
9. **The tests:** the session fixture [`tests/layout/documentation/conftest.py:15`](../../../tests/layout/documentation/conftest.py#L15) builds the site once, with `--strict`, into a temporary folder. [`tests/layout/documentation/test_documentation_site.py:16`](../../../tests/layout/documentation/test_documentation_site.py#L16) checks the configuration, the navigation, the build, the excluded folders and that the built logo is byte for byte [`assets/logo-mark.svg`](../../../assets/logo-mark.svg) ([`test_documentation_site.py:121-127`](../../../tests/layout/documentation/test_documentation_site.py#L121-L127)). [`tests/layout/documentation/test_root_readme.py:10`](../../../tests/layout/documentation/test_root_readme.py#L10) checks the header, the note, the sections in order, the Mermaid fence, the footer, the links and the absence of em dashes.

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.gitignore`](../../../.gitignore) | Modified | [22-24](../../../.gitignore#L22) | +3 | −0 |
| [`README.md`](../../../README.md) | Modified | [1-3](../../../README.md#L1), [7-114](../../../README.md#L7), [116](../../../README.md#L116), [118](../../../README.md#L118), [120-205](../../../README.md#L120), [223-237](../../../README.md#L223) | +214 | −9 |
| [`docs/README.md`](../../../docs/README.md) | Modified | [3-5](../../../docs/README.md#L3) | +3 | −1 |
| [`docs/index.md`](../../../docs/index.md) | Added | [1-3](../../../docs/index.md#L1) | +3 | −0 |
| [`docs/manual/README.md`](../../../docs/manual/README.md) | Modified | [3](../../../docs/manual/README.md#L3), [5-11](../../../docs/manual/README.md#L5) | +8 | −2 |
| [`docs/manual/f01-project-setup.md`](../../../docs/manual/f01-project-setup.md) | Added | [1-3](../../../docs/manual/f01-project-setup.md#L1) | +3 | −0 |
| [`docs/manual/f02-project-adoption.md`](../../../docs/manual/f02-project-adoption.md) | Added | [1-3](../../../docs/manual/f02-project-adoption.md#L1) | +3 | −0 |
| [`docs/manual/f03-harness-lifecycle.md`](../../../docs/manual/f03-harness-lifecycle.md) | Added | [1-3](../../../docs/manual/f03-harness-lifecycle.md#L1) | +3 | −0 |
| [`docs/manual/f04-specifications.md`](../../../docs/manual/f04-specifications.md) | Added | [1-3](../../../docs/manual/f04-specifications.md#L1) | +3 | −0 |
| [`docs/manual/f05-tickets.md`](../../../docs/manual/f05-tickets.md) | Added | [1-3](../../../docs/manual/f05-tickets.md#L1) | +3 | −0 |
| [`docs/manual/f06-board-gitflow-and-release.md`](../../../docs/manual/f06-board-gitflow-and-release.md) | Added | [1-3](../../../docs/manual/f06-board-gitflow-and-release.md#L1) | +3 | −0 |
| [`docs/manual/f07-rules-and-enforcement.md`](../../../docs/manual/f07-rules-and-enforcement.md) | Added | [1-3](../../../docs/manual/f07-rules-and-enforcement.md#L1) | +3 | −0 |
| [`docs/manual/f08-qa-persona-fleet.md`](../../../docs/manual/f08-qa-persona-fleet.md) | Added | [1-3](../../../docs/manual/f08-qa-persona-fleet.md#L1) | +3 | −0 |
| [`docs/manual/f09-team-collaboration.md`](../../../docs/manual/f09-team-collaboration.md) | Added | [1-3](../../../docs/manual/f09-team-collaboration.md#L1) | +3 | −0 |
| [`docs/manual/f10-ui-mock-ups-and-screenshots.md`](../../../docs/manual/f10-ui-mock-ups-and-screenshots.md) | Added | [1-3](../../../docs/manual/f10-ui-mock-ups-and-screenshots.md#L1) | +3 | −0 |
| [`docs/manual/f11-requirements-interview.md`](../../../docs/manual/f11-requirements-interview.md) | Added | [1-3](../../../docs/manual/f11-requirements-interview.md#L1) | +3 | −0 |
| [`docs/manual/index.md`](../../../docs/manual/index.md) | Added | [1-16](../../../docs/manual/index.md#L1) | +16 | −0 |
| [`docs/manual/install.md`](../../../docs/manual/install.md) | Added | [1-3](../../../docs/manual/install.md#L1) | +3 | −0 |
| [`docs/technical/index.md`](../../../docs/technical/index.md) | Added | [1-3](../../../docs/technical/index.md#L1) | +3 | −0 |
| [`mkdocs.yml`](../../../mkdocs.yml) | Added | [1-52](../../../mkdocs.yml#L1) | +52 | −0 |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [26-27](../../../pyproject.toml#L26) | +2 | −0 |
| [`tests/layout/documentation/conftest.py`](../../../tests/layout/documentation/conftest.py) | Added | [1-37](../../../tests/layout/documentation/conftest.py#L1) | +37 | −0 |
| [`tests/layout/documentation/test_documentation_site.py`](../../../tests/layout/documentation/test_documentation_site.py) | Added | [1-143](../../../tests/layout/documentation/test_documentation_site.py#L1) | +143 | −0 |
| [`tests/layout/documentation/test_root_readme.py`](../../../tests/layout/documentation/test_root_readme.py) | Added | [1-123](../../../tests/layout/documentation/test_root_readme.py#L1) | +123 | −0 |
| [`uv.lock`](../../../uv.lock) | Modified | 🔄 generated | +593 | −7 |
| **25 files** | | | **+1236** | **−19** |
<!-- /changes -->

- [`README.md`](../../../README.md): rewritten in the shape of the source project's, lines [`1-237`](../../../README.md#L1-L237). The old "Working on tickets" table is kept as a sub-section of Contributing so that the bootstrap harness commands stay documented.
- [`mkdocs.yml`](../../../mkdocs.yml): new, the whole site configuration, lines [`1-52`](../../../mkdocs.yml#L1-L52).
- [`docs/index.md`](../../../docs/index.md), [`docs/manual/`](../../../docs/manual/index.md) pages and [`docs/technical/index.md`](../../../docs/technical/index.md): 14 new empty pages, one for each navigation entry.
- [`docs/README.md`](../../../docs/README.md) and [`docs/manual/README.md`](../../../docs/manual/README.md): they now say how the site is built and list the manual's pages. The READMEs stay for GitHub and are left out of the site.
- [`pyproject.toml`](../../../pyproject.toml), [`uv.lock`](../../../uv.lock) and [`.gitignore`](../../../.gitignore): the MkDocs dev dependencies with their lock, and the ignored `/site/` build folder.
- [`tests/layout/documentation/`](../../../tests/layout/documentation/test_documentation_site.py): the two test files and the `conftest.py` that builds the site. A sub-folder because `tests/layout/` already held three test files.

## 🧪 How to test it

```bash
uv run mkdocs build --strict
uv run pytest tests/layout/documentation -n 2
uv run ruff check src tests
```

The build prints no warning. The tests check the README and the site.

## 🧾 Evidence

- [Pytest](tests-evidences/pytest.txt): 1385 passed, 10 skipped.
- [Pytest of the harness](tests-evidences/pytest-harness.txt): 2507 passed.
- [Ruff check](tests-evidences/ruff-check.txt): passes.
- [Ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): run on the ticket's files.
- [Ticket references](tests-evidences/ticket-refs.txt), [the plan view](tests-evidences/plan-view.txt), [the check onto develop](tests-evidences/onto-develop.txt) and the [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`README.md`](../../../README.md) | The Documentation section ends with "The site comes with the documentation work of P9. Until then, the commands above name the setup it will use." This ticket makes `uv run mkdocs build --strict` work today, and a test runs it. Say that the skeleton builds now and that its content and publication come in P9. |
| [`README.md`](../../../README.md) | The Project structure tree leaves out [`mkdocs.yml`](../../../mkdocs.yml), which this ticket adds at the root. Add it on its own line beside `docs/`. |
| [`README.md`](../../../README.md) | In Key features, the bullet "adapters for the AI coding tools, Git hosts and project managers (coming in P2, P4 and P1)" lists phases whose order does not match the list before them. Give each item its own phase: packs P2, AI coding tools P1, Git hosts and project managers P4. |
| [`README.md`](../../../README.md) | First run shows two commands (`--version` and `--help`), but "The output today" gives the output of `--version` only. Say that this is the output of `--version`. |
| [`docs/tickets/T0.11/IMPLEMENTATION.md`](IMPLEMENTATION.md) | The pin and the theme override that no agent reported are recorded here as D4 and D5. |
