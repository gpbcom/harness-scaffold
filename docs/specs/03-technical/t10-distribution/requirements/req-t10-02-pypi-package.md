🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📦 [T10 Distribution](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T10-02 PyPI package

# 📌 REQ-T10-02 PyPI package

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must publish the package `harness-scaffold` on PyPI, as a wheel and a source distribution with its metadata, its Apache-2.0 licence and its `hscaffold` entry point, installable by `uv tool install harness-scaffold` and `pipx install harness-scaffold`.

## 💭 Why

Teams that already have Python prefer a package they can pin and upgrade with their own tools ([D17](../../../06-decisions/distribution/d17-install-channels.md)). Third-party packs and adapters are Python packages that register through entry points ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)), so they are installed beside the tool by the same installer.

## ☑️ Acceptance criteria

1. Given a release tag, when the pipeline publishes, then the wheel and the source distribution of the version are on PyPI, the version equals the tag, and the metadata holds the licence `Apache-2.0` ([D8](../../../06-decisions/vision/d8-apache-2-licence.md)), the Python versions that [Q1](../../../07-questions/q1-minimum-python-version.md) decides (Proposed: 3.11 and later), the project URLs and the `hscaffold` entry point.
2. Given a clean environment on each of Windows, macOS and Linux, when `uv tool install harness-scaffold` and, separately, `pipx install harness-scaffold` run, then `hscaffold --version` prints the version.
3. Given a Python version outside the supported ones, when the installer runs, then it refuses with the supported versions, and does not install a broken tool.
4. Given the built files, when `twine check` runs, then it reports no problem.
5. Given a third-party pack installed in the same tool environment (`uv tool install --with` or `pipx inject`), when the registry lists packs, then it finds it.
6. Given the release pipeline, when it runs before a real release, then it publishes to the test index first (Proposed) and installs from there before it publishes to PyPI.
7. Given a published version, when the pipeline runs again for the same tag, then it publishes nothing twice and reports that the version exists ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).

## 📊 Measure

Install from PyPI works on 3 systems of 3, for both `uv tool` and `pipx`, in a clean environment, with a wheel of no more than the size recorded in the release notes (no target).

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T10 Distribution](../../../03-technical/t10-distribution/README.md) is the capability. It serves [F1 Project setup](../../../02-functional/f01-project-setup/README.md) and [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), and the authors of packs and adapters ([U07](../../../01-users/personas/u07-adapter-contributor.md)).

## 🧪 Tests

- A job per system that creates a clean environment, installs from the built wheel and then from the test index, and runs `hscaffold --version` and `hscaffold --help`.
- `twine check` on the built files, and a check that the metadata names the Apache-2.0 licence.
- A test with a throw-away third-party pack, as for [REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md).

## ❓ Open questions

[Q1](../../../07-questions/q1-minimum-python-version.md): the minimum Python version of the package.

---

⬅️ [REQ-T10-01 Frozen binaries for every platform](req-t10-01-frozen-binaries-for-every-platform.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T10-03 Homebrew tap](req-t10-03-homebrew-tap.md)
