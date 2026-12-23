🏠 [Harness-Scaffold specifications](../README.md) › 📏 [Non-functional requirements](README.md) › 📜 Licences of dependencies

# 🎚️ Licences of dependencies

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

1. **NFR-LIC-01.** Harness-Scaffold must be licensed under Apache-2.0 ([D8](../06-decisions/vision/d8-apache-2-licence.md)): the repository holds the `LICENSE` text, and the package metadata of the PyPI package, the binaries and the manifests declare it.
2. **NFR-LIC-02.** Every dependency of the engine, direct or transitive, runtime or bundled in a binary, must have a licence compatible with Apache-2.0, and the licences accepted are an allow-list (Proposed: Apache-2.0, MIT, BSD-2-Clause, BSD-3-Clause, ISC, PSF-2.0, 0BSD, Unlicense, and MPL-2.0 for an unmodified dependency). Strong or network copyleft licences (GPL, AGPL, SSPL) are refused, and LGPL is refused for anything bundled in a frozen binary (Proposed).
3. **NFR-LIC-03.** The allow-list must be checked in CI on every change to the dependencies: a dependency whose licence is unknown or not on the list fails the job and names the package, its version and its licence (Proposed). An exception is a recorded decision, never an edit of the list in passing.
4. **NFR-LIC-04.** Each release must carry a third-party notices file, generated from the lock file, listing every bundled dependency with its licence and its notices (Proposed), as Apache-2.0 requires of a redistribution.
5. **NFR-LIC-05.** SimpleERP's code, which is AGPL-3.0, must not be copied into the engine without a licence check (Proposed); the engine is a dependency of SimpleERP under its own licence.
6. **NFR-LIC-06.** Templates, skeletons and packs that the tool ships must be under Apache-2.0 too, and the tools that a pack installs in a generated project are named with their versions and licences (Proposed). The tool claims no licence over the code of the projects that it generates.
7. **NFR-LIC-07.** Documentation assets, fonts and the logo supplied by the owner ([D23](../06-decisions/distribution/d23-logo-provided-by-the-owner.md)) must be used under a licence that allows it, recorded in the repository (Proposed).

## 💭 Why

Apache-2.0 was chosen so that companies can adopt the tool ([D8](../06-decisions/vision/d8-apache-2-licence.md)); a copyleft dependency, above all in a frozen binary that bundles it, would take that away. The engine uses third-party libraries for the terminal, the commands, the keyring and YAML ([D2](../06-decisions/vision/d2-python-with-rich-and-typer.md), [D19](../06-decisions/technical/d19-os-keyring-and-environment-variables.md), [REQ-T08-01](../03-technical/t08-credentials-and-safety/requirements/req-t08-01-credentials-in-the-operating-system-s-keyring.md)), and a binary built by cx_Freeze redistributes them ([D17](../06-decisions/distribution/d17-install-channels.md)). SimpleERP stays under AGPL-3.0, so copying its harness code into the engine needs a licence check ([Q12](../07-questions/q12-relicensing-simpleerp-s-harness-code.md)).

## ☑️ Acceptance criteria

1. (NFR-LIC-01) Given a clean clone, when the repository is read, then `LICENSE` is the Apache License 2.0 and the project metadata declares `Apache-2.0` ([P0](../00-vision/roadmap/phases/01-p0-foundations.md), ticket T0.01).
2. (NFR-LIC-01) Given a release, when the wheel, the binary archives and the manifests are inspected, then each carries the licence text or declares the licence ([REQ-T10-02](../03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md), [REQ-T10-07](../03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)).
3. (NFR-LIC-02) Given the lock file, when every dependency is resolved to its licence, then each is on the allow-list ([REQ-T10-01](../03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)).
4. (NFR-LIC-03) Given a pull request that adds a dependency under the GPL, when CI runs, then the licence job fails and prints the package, its version and its licence (Proposed).
5. (NFR-LIC-03) Given a dependency with no declared licence, when CI runs, then the job fails until the licence is recorded by a decision (Proposed).
6. (NFR-LIC-03) Given a pull request that changes the allow-list, when it is reviewed, then it links the decision that allows the change (Proposed).
7. (NFR-LIC-04) Given a release, when its artefacts are listed, then a third-party notices file with every bundled dependency and its licence is among them (Proposed).
8. (NFR-LIC-05) Given a change that adds code copied from SimpleERP, when it is reviewed, then a licence check is recorded in the pull request (Proposed, [P10](../00-vision/roadmap/phases/11-p10-simpleerp-on-harness-scaffold.md)).
9. (NFR-LIC-06) Given each pack and each template, when the files are read, then they are under Apache-2.0, and the tools a pack installs are listed with their licences (Proposed, [REQ-T02-02](../03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [REQ-T02-03](../03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)).
10. (NFR-LIC-07) Given the logo and the fonts of the documentation site, when the assets are listed, then each has its licence recorded (Proposed, [REQ-T11-01](../03-technical/t11-documentation/requirements/req-t11-01-readme-in-the-shape-of-simpleerp-s.md)).

## <a id="measure"></a>📊 Measure

Dependencies of the lock file not on the allow-list: 0. Releases without a third-party notices file (Proposed): 0. Copyleft dependencies bundled in a binary: 0. Changes to the allow-list without a linked decision (Proposed): 0.

## 🚦 Priority

Must for NFR-LIC-01, 02 and 03. Should for NFR-LIC-04 to NFR-LIC-07 (Proposed).

## 🔗 Capabilities served

[T1](../03-technical/t01-engine-core/README.md), [T10](../03-technical/t10-distribution/README.md), [T11](../03-technical/t11-documentation/README.md), [T2](../03-technical/t02-language-packs/README.md), and every capability that adds a dependency.

## 🧪 Tests

A CI job (Proposed: `licence-check`, run by `uv` with a licence report tool on the lock file) resolves each locked package to its licence and compares it with the allow-list, on the three systems because the frozen binary of each system bundles its own set (some packages are platform-specific). A fixture with a banned licence proves that the job fails ([P0](../00-vision/roadmap/phases/01-p0-foundations.md), [P9](../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)).

## ❓ Open questions

[Q12](../07-questions/q12-relicensing-simpleerp-s-harness-code.md) (relicensing SimpleERP's harness code), [Q4](../07-questions/q4-code-signing-of-the-binaries.md) (code signing, which shares the release pipeline). The allow-list is a Proposed item for the owner to confirm.

---

⬅️ [Maintainability](maintainability.md) · ⬆️ [Up](README.md)
