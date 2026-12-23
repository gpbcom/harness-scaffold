## 🔍 Review of T2.02, round 2 (confirm fixes)

**Verdict:** Approved. The one blocking finding from round 1 is fixed, and the fix diff adds no blocking defect.

### What changed since round 1
- Both `pyproject` templates (uv and Poetry) now write the fixed distribution name `generated-project`, so the project name the user types never reaches the TOML. That name may be any string of 1 to 100 characters (E-F1-01). The package folder still comes from the project name through `package_name()`, for example `my_shop_ltd`.
- The test that runs the generated project's five commands now also uses a project name holding a space, quotes and a backslash, for both toolchains.
- The pack's README explains why the name is fixed.

### Acceptance criteria (only those the fix touches)
- AC 2 and AC 3 (a generated project passes install, format, lint, typecheck and test for each toolchain): `tests-evidences/pytest.txt`, 4159 passed and 10 skipped, where it used to fail. The test is `TestPythonPackGeneratedProject::test_the_generated_project_passes_its_five_commands[*]`. Locally the default toolchain passes with both names. The poetry cases are skipped locally because poetry is not installed; in CI they run, since `ci.yml` installs poetry with pipx and the test fails rather than skips when `CI` is set.

### Look at first
- `src/hscaffold/packs/python/templates/pyproject-default.toml.tpl` and `pyproject-poetry.toml.tpl`, line 2: the fixed name. There is no placeholder left in any template, so nothing the user types reaches a generated file without being escaped.
- `tests/packs/python/python/test_generated_project.py`: the new `name` parameter, and the root folder renamed to `generated`, which no longer depends on the name.

### Assumptions accepted
- A fixed `[project] name`. Neither toolchain builds or publishes the project, so the name is never used beyond being valid, and a fixed name avoids inventing a normalisation rule the specifications do not state.

### Follow-ups
- When the pull request's CI run is green, link it as evidence for the poetry case with the free name.
- Reword the README sentence "a free project name is no valid distribution name".
