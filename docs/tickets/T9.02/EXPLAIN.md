# 🎫 T9.02: PyPI package

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- The package `harness-scaffold` now carries the classifiers, project URLs, Apache-2.0 licence and `hscaffold` entry point that a PyPI release needs.
- Four small checking scripts read the built wheel and source package, ask an index whether a version exists, inspect an installed tool environment and write a sample pack.
- A workflow builds the package, checks it with `twine`, proves a Python 3.10 install is refused and a Python 3.11 install works with uv and pipx on three systems, then publishes to the test index and, on a tag only, to PyPI.
- A version already on an index is skipped and reported, so the workflow can run again.

## 🏗️ How it works

1. **Metadata:** the project table gains seven classifiers and the `Homepage` and `Issues` URLs in [`pyproject.toml:9-17`](../../../pyproject.toml#L9-L17), beside the `>=3.11` bound Q1 proposes.
2. **Build job:** [`.github/workflows/package-pypi.yml:31`](../../../.github/workflows/package-pypi.yml#L31) runs `uv build`, `twine check --strict`, then the metadata check, and uploads `dist` as an artefact.
3. **Metadata check:** `DistributionMetadata.problems` ([`packaging/pypi/metadata.py:264`](../../../packaging/pypi/metadata.py#L264)) reads the wheel and the sdist and lists each problem as a sentence: name, licence, Python bound, URLs, licence file, console script and version. `main` ([`packaging/pypi/metadata.py:303`](../../../packaging/pypi/metadata.py#L303)) prints them and returns 1 if any.
4. **Install job:** [`.github/workflows/package-pypi.yml:61`](../../../.github/workflows/package-pypi.yml#L61) runs on a matrix of systems and of `uv` and `pipx`. Its `Refusal` step ([line 84](../../../.github/workflows/package-pypi.yml#L84)) installs on Python 3.10 and requires a failure that names `>=3.11` and leaves nothing installed.
5. **Sample pack and registry:** `SamplePack.write` ([`packaging/pypi/sample.py:82`](../../../packaging/pypi/sample.py#L82)) writes a third-party pack; `ToolEnvironment.listing` ([`packaging/pypi/environment.py:64`](../../../packaging/pypi/environment.py#L64)) asks the tool's own interpreter to list packs, and `lists` ([line 90](../../../packaging/pypi/environment.py#L90)) tells whether the sample is found.
6. **Idempotence:** `PackageIndex.has` ([`packaging/pypi/index.py:73`](../../../packaging/pypi/index.py#L73)) returns True on 200, False on 404 and raises otherwise. `main` ([line 117](../../../packaging/pypi/index.py#L117)) writes the answer so a later step publishes only when the version is absent.
7. **Test index:** job `test-index` ([`.github/workflows/package-pypi.yml:143`](../../../.github/workflows/package-pypi.yml#L143)) publishes by trusted publishing (`id-token: write`, environment `testpypi`).
8. **Test index install:** job `test-install` ([`.github/workflows/package-pypi.yml:176`](../../../.github/workflows/package-pypi.yml#L176)) has `contents: read` only. It downloads the wheel alone with `--no-deps`, installs it with `uv tool install`, so every dependency comes from PyPI, and runs `hscaffold --version`.
9. **PyPI:** job `pypi` ([`.github/workflows/package-pypi.yml:211`](../../../.github/workflows/package-pypi.yml#L211)) needs all three jobs, runs only on a tag with `publish` on, and publishes unless `index.py` found the version.

```mermaid
flowchart LR
  build --> install --> testindex[test-index] --> testinstall[test-install] -->|tag| pypi
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Modified | [25-28](../../../.github/workflows/README.md#L25), [51](../../../.github/workflows/README.md#L51), [59-63](../../../.github/workflows/README.md#L59), [94-102](../../../.github/workflows/README.md#L94), [115-119](../../../.github/workflows/README.md#L115), [262-313](../../../.github/workflows/README.md#L262), [326-331](../../../.github/workflows/README.md#L326), [339](../../../.github/workflows/README.md#L339), [347-349](../../../.github/workflows/README.md#L347), [356-357](../../../.github/workflows/README.md#L356), [374-379](../../../.github/workflows/README.md#L374), [384-386](../../../.github/workflows/README.md#L384) | +97 | −4 |
| [`.github/workflows/package-pypi.yml`](../../../.github/workflows/package-pypi.yml) | Added | [1-241](../../../.github/workflows/package-pypi.yml#L1) | +241 | −0 |
| [`packaging/README.md`](../../../packaging/README.md) | Modified | [8](../../../packaging/README.md#L8), [60-67](../../../packaging/README.md#L60), [82-83](../../../packaging/README.md#L82), [86-87](../../../packaging/README.md#L86), [91-139](../../../packaging/README.md#L91), [196-199](../../../packaging/README.md#L196) | +66 | −0 |
| [`packaging/pypi/environment.py`](../../../packaging/pypi/environment.py) | Added | [1-129](../../../packaging/pypi/environment.py#L1) | +129 | −0 |
| [`packaging/pypi/index.py`](../../../packaging/pypi/index.py) | Added | [1-152](../../../packaging/pypi/index.py#L1) | +152 | −0 |
| [`packaging/pypi/metadata.py`](../../../packaging/pypi/metadata.py) | Added | [1-330](../../../packaging/pypi/metadata.py#L1) | +330 | −0 |
| [`packaging/pypi/sample.py`](../../../packaging/pypi/sample.py) | Added | [1-120](../../../packaging/pypi/sample.py#L1) | +120 | −0 |
| [`pyproject.toml`](../../../pyproject.toml) | Modified | [9-17](../../../pyproject.toml#L9), [52](../../../pyproject.toml#L52), [54](../../../pyproject.toml#L54) | +11 | −0 |
| [`tests/packaging/pypi/index/stand_in_index.py`](../../../tests/packaging/pypi/index/stand_in_index.py) | Added | [1-60](../../../tests/packaging/pypi/index/stand_in_index.py#L1) | +60 | −0 |
| [`tests/packaging/pypi/index/test_index.py`](../../../tests/packaging/pypi/index/test_index.py) | Added | [1-127](../../../tests/packaging/pypi/index/test_index.py#L1) | +127 | −0 |
| [`tests/packaging/pypi/test_build.py`](../../../tests/packaging/pypi/test_build.py) | Added | [1-107](../../../tests/packaging/pypi/test_build.py#L1) | +107 | −0 |
| [`tests/packaging/pypi/test_environment.py`](../../../tests/packaging/pypi/test_environment.py) | Added | [1-113](../../../tests/packaging/pypi/test_environment.py#L1) | +113 | −0 |
| [`tests/packaging/pypi/test_metadata.py`](../../../tests/packaging/pypi/test_metadata.py) | Added | [1-249](../../../tests/packaging/pypi/test_metadata.py#L1) | +249 | −0 |
| [`tests/packaging/pypi/test_sample.py`](../../../tests/packaging/pypi/test_sample.py) | Added | [1-100](../../../tests/packaging/pypi/test_sample.py#L1) | +100 | −0 |
| [`tests/packaging/pypi/test_workflow.py`](../../../tests/packaging/pypi/test_workflow.py) | Added | [1-340](../../../tests/packaging/pypi/test_workflow.py#L1) | +340 | −0 |
| **15 files** | | | **+2242** | **−4** |
<!-- /changes -->

- [`pyproject.toml`](../../../pyproject.toml), lines [`9-17`](../../../pyproject.toml#L9-L17): classifiers and URLs. No License classifier, as PEP 639 forbids it beside a licence expression.
- [`packaging/pypi/metadata.py`](../../../packaging/pypi/metadata.py), [`index.py`](../../../packaging/pypi/index.py), [`environment.py`](../../../packaging/pypi/environment.py), [`sample.py`](../../../packaging/pypi/sample.py): the four scripts described above, each one class with a static `main` and an entry block.
- [`.github/workflows/package-pypi.yml`](../../../.github/workflows/package-pypi.yml): the new workflow, lines [`31-60`](../../../.github/workflows/package-pypi.yml#L31-L60) build, [`61-141`](../../../.github/workflows/package-pypi.yml#L61-L141) install, [`143-175`](../../../.github/workflows/package-pypi.yml#L143-L175) test index, [`176-209`](../../../.github/workflows/package-pypi.yml#L176-L209) test install, [`211-`](../../../.github/workflows/package-pypi.yml#L211) PyPI.
- [`tests/packaging/pypi/`](../../../tests/packaging/pypi/test_metadata.py): [`test_metadata.py`](../../../tests/packaging/pypi/test_metadata.py), [`test_sample.py`](../../../tests/packaging/pypi/test_sample.py), [`test_environment.py`](../../../tests/packaging/pypi/test_environment.py), [`test_build.py`](../../../tests/packaging/pypi/test_build.py) (a real `uv build`), [`test_workflow.py`](../../../tests/packaging/pypi/test_workflow.py), and [`index/test_index.py`](../../../tests/packaging/pypi/index/test_index.py) with its [`stand-in server`](../../../tests/packaging/pypi/index/stand_in_index.py).
- [`.github/workflows/README.md`](../../../.github/workflows/README.md) (sections 9 to 12 for the new jobs) and [`packaging/README.md`](../../../packaging/README.md) (the PyPI path, a second flowchart and the classes table), with their redrawn graphs [`workflows`](../../../.github/workflows/.graphify/graph.svg) and [`packaging`](../../../packaging/.graphify/graph.svg).

## 🧪 How to test it

```bash
uv run pytest tests/packaging/pypi -n 2
uv build --out-dir dist && uvx twine check --strict dist/*
HSCAFFOLD_DIST=dist python3 packaging/pypi/metadata.py
```

The first runs every test of the ticket, the second builds and checks the archives, the third lists problems of the metadata.

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 23225 passed, 30 skipped.
- [pytest harness](tests-evidences/pytest-harness.txt), [mypy](tests-evidences/mypy.txt), [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt): all pass.
- [Onto develop](tests-evidences/onto-develop.txt): merges cleanly. [Verdict](tests-evidences/verdict.json): every check passes.
- [Ticket references](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt), [planner facts](tests-evidences/planner-facts.md), [structure with open tickets](tests-evidences/structure-with-open-tickets.txt).

## 🧐 Assumptions accepted

None.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`.github/workflows/README.md`](../../../.github/workflows/README.md) | Number the package-pypi sections 10 to 13. Say five workflows in the Status note and the Overview, or fold the "Status (T9.02)" blockquote into the first one after the merge. The Mermaid diagram leaves out `test-install` (add `ptest --> pinst[test-install, contents: read] -->|tag| ppypi`), and section 12 should name its permissions (`contents: read`, `id-token: write`). |
| [`packaging/README.md`](../../../packaging/README.md) | Add `pypi/` with metadata.py, index.py, environment.py and sample.py, one comment each, to the Structure tree. |
| [`.github/workflows/package-pypi.yml`](../../../.github/workflows/package-pypi.yml), [`tests/packaging/pypi/test_workflow.py`](../../../tests/packaging/pypi/test_workflow.py) | Compare the printed version with the build job's version output, for example `hscaffold --version \| grep -F "$VERSION"`. In `test-install` add `--only-binary :all:` to `uvx pip download`, drop the checkout or set `persist-credentials: false`, and extend the assertions. |
| [`.github/workflows/package-pypi.yml`](../../../.github/workflows/package-pypi.yml) | After the merge, dispatch the workflow by hand with publish off and keep the run as evidence. Optionally add a paths-filtered `pull_request` trigger, as package-binaries.yml has. Pin the publish action to a release tag or a commit SHA. |
| [`tests/packaging/pypi/test_build.py`](../../../tests/packaging/pypi/test_build.py) | Move the `dist` fixture to `tests/packaging/pypi/conftest.py` as a class- or module-scoped fixture. |
