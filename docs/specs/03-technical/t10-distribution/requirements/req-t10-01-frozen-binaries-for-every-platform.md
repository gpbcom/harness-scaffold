🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📦 [T10 Distribution](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T10-01 Frozen binaries for every platform

# 📌 REQ-T10-01 Frozen binaries for every platform

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must publish, with every release, one frozen binary of `hscaffold` for each of Windows, macOS and Linux, built by cx_Freeze ([D17](../../../06-decisions/distribution/d17-install-channels.md)), that needs no Python on the machine and holds the engine, the first-party language packs, the adapters and their templates.

## 💭 Why

[U04](../../../01-users/personas/u04-platform-engineer.md) installs the tool on machines where no suitable Python exists, and a team should not have to learn uv or pipx first. The binaries are also what the Homebrew formula, the winget and Scoop manifests and the install scripts download. The first frozen binary is built in P0 (T0.10) so that freezing problems (entry points, data files, hidden imports) show early.

## ☑️ Acceptance criteria

1. Given a release tag, when the pipeline runs, then it attaches to the GitHub release one archive for each of: Windows x86_64, macOS arm64, macOS x86_64 and Linux x86_64 (Proposed: Linux arm64 too), named `hscaffold-<version>-<os>-<arch>.<zip or tar.gz>` (Proposed).
2. Given a clean machine of each system with no Python on the path, when the archive is unpacked and `hscaffold --version` runs, then it prints the version and exits 0.
3. Given the same machine, when `hscaffold init --config sample.yaml` runs on an empty folder, then it generates the project the Python package generates.
4. Given the frozen binary, when the registry lists the packs and adapters, then the first-party ones are found through their entry points ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)) and their templates are found next to the binary.
5. Given the binary, when a third-party pack is installed in a folder given by the configuration (Proposed), then the registry finds it, or says that the frozen binary cannot load third-party packs and that the PyPI package can.
6. Given the binary run twice, when `--version` is asked, then the outputs are the same ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
7. Given the archive, when it is unpacked, then it holds the binary, the `LICENSE` of Apache-2.0 ([D8](../../../06-decisions/vision/d8-apache-2-licence.md)) and the licences of its bundled libraries.
8. Given the binary, when it runs, then it writes nothing outside the folder it was told to write in, and the user's configuration folder.

## 📊 Measure

`hscaffold --version` exits 0 on each system in under 2 seconds on the CI runner (Proposed target). Number of systems with a working binary: 3 of 3. Size of an archive is recorded in the release notes and watched, with no target (Proposed).

## 🚦 Priority

Must: it is the channel every other channel but PyPI downloads.

## 🔗 Capabilities served

[T10 Distribution](../../../03-technical/t10-distribution/README.md) is the capability. It serves [F1 Project setup](../../../02-functional/f01-project-setup/README.md) (a first install, then `init`) and [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md) (`upgrade` of the tool itself is a reinstall by the channel used). [T9 Terminal experience](../../../03-technical/t09-terminal-experience/README.md) checks the same behaviour in the binary.

## <a id="tests"></a>🧪 Tests

- A CI job on a Windows, a macOS and a Linux runner that builds the binary, then runs it from a copy of the archive with a `PATH` that holds no Python (T0.10, T9.01).
- An end-to-end test that runs `init --config sample.yaml` and compares the folder with the one the Python package makes.
- A test that lists the entry points found in the frozen registry against the ones declared in `pyproject.toml`.

## ❓ Open questions

None. Code signing of the binaries is [Q4](../../../07-questions/q4-code-signing-of-the-binaries.md), see [REQ-T10-06](../../../03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md).

---

⬆️ [Up](README.md) · ➡️ [REQ-T10-02 PyPI package](req-t10-02-pypi-package.md)
