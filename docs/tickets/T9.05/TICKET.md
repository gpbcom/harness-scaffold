# 🎫 T9.05: Install scripts

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.05](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S24](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24), no fixed dates: scripts, trust and the one pipeline
- **Epic:** [E9.1 Distribution](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the seven channels and checks of T10, from the binaries to the one pipeline

## 🔭 What it delivers

- `install.sh` for shells, in `packaging/install/`, which detects the system and the architecture, downloads the right release binary over HTTPS, checks its checksum, installs it and says what it did, as [📌 REQ-T10-05 Install scripts](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md).
- `install.ps1` for PowerShell, in `packaging/install/`, which does the same for Windows, as [📌 REQ-T10-05 Install scripts](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md).
- Scripts that write no credential, refuse a download whose checksum differs and leave nothing partial, with messages that say what to do, as [📌 REQ-T09-06 Errors that say what to do](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md).
- Scripts that can run again and change nothing when the version is installed, as [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md).
- End-to-end tests of the scripts on the three systems, in `tests/e2e/packaging/install/`, against a test release served locally, as the Tests section of [📌 REQ-T10-05 Install scripts](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md).

## 📚 Features, use cases and business rules

- [📜 D17 Install channels](../../specs/06-decisions/distribution/d17-install-channels.md)
- [📌 REQ-T10-05 Install scripts](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md)
- [📌 REQ-T10-06 Checksums and signatures](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [📌 REQ-T09-06 Errors that say what to do](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)
- [📌 REQ-T09-02 Non-interactive mode asks nothing](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)
- [📌 REQ-T09-03 Plain output without a TTY or with `NO_COLOR`](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)

## 🏗️ Technical pages it builds on

- [⚙️ T10 Distribution](../../specs/03-technical/t10-distribution/README.md): the install scripts are one channel of the capability.
- [📌 REQ-T10-05 Install scripts](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md): the statement, acceptance criteria and tests of the scripts.
- [📌 REQ-T10-01 Frozen binaries for every platform](../../specs/03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md): the binaries the scripts download.
- [🏗️ Repository layout](../../technical/layout.md): `packaging/` holds the install scripts.

## 🖥️ Screens touched

- ➖ No screen: the ticket delivers two scripts and builds no screen.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): install by script works on 3 systems of 3 from a test release, and a tampered archive is refused 100 % of the time.

## ☑️ Acceptance criteria

1. **Given** a Linux or macOS machine, **when** `install.sh` runs, **then** it detects the system and the architecture, downloads the matching archive of the release over HTTPS and installs the binary in `$HOME/.local/bin` or the folder of `HSCAFFOLD_INSTALL_DIR`. ([📌 REQ-T10-05](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md))
2. **Given** a Windows machine, **when** `install.ps1` runs in PowerShell, **then** it installs in `%LOCALAPPDATA%\Programs\hscaffold` or the folder of `HSCAFFOLD_INSTALL_DIR`, and changes no machine-wide path without an option. ([📌 REQ-T10-05](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md))
3. **Given** a downloaded archive whose SHA-256 differs from `SHA256SUMS`, **when** the script checks it, **then** it stops with a message that names the checksum, installs nothing and leaves no partial file. ([📌 REQ-T10-05](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md), [📌 REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md), [📌 REQ-T09-06](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md))
4. **Given** a system or an architecture with no archive, **when** the script runs, **then** it names them, lists the supported ones and exits non-zero. ([📌 REQ-T10-05](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md))
5. **Given** an install folder that is not on the path, **when** the install ends, **then** the script prints the line to add to the path, for the shell in use. ([📌 REQ-T10-05](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md))
6. **Given** the script run twice, **when** the second run ends, **then** it changes nothing if the version is the installed one. ([📌 REQ-T10-05](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md), [📌 REQ-T01-03](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md))
7. **Given** no terminal, **when** the script runs, **then** it asks no question and prints plain lines. ([📌 REQ-T10-05](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md), [📌 REQ-T09-02](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), [📌 REQ-T09-03](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md))
8. **Given** the script, **when** it runs, **then** it needs no Python, writes nothing but the binary, and writes and reads no credential. ([📌 REQ-T10-05](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md))
9. **Given** a successful install, **when** the script ends, **then** it prints the installed path and `hscaffold --version`. ([📌 REQ-T10-05](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md))
10. **Given** a Linux, a macOS and a Windows system and a test release, **when** the script runs, **then** it installs a working `hscaffold`, and with a tampered binary it installs nothing. ([📌 REQ-T10-05](../../specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md), [📌 REQ-T10-06](../../specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md))

## 🚫 Out of scope

- The binaries the scripts download, see [T9.01](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s23).
- `SHA256SUMS` and signing, see [T9.06](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- Attaching the scripts to a release, see [T9.07](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s24).
- The install page of the manual, see [T9.08](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s25).

## 🧐 Assumptions

- `HSCAFFOLD_VERSION` and `HSCAFFOLD_INSTALL_DIR` are marked (Proposed) in REQ-T10-05: they are taken as the names of the version and folder settings.
- The limit of 200 lines per script and the `shellcheck` and PSScriptAnalyzer runs are (Proposed) in REQ-T10-05, and are kept as the most conservative option.
- Until the binaries of T9.01 and the checksums of T9.06 exist, the tests use a test release served locally.
- The offer of a machine-wide path change in `install.ps1` is an option the script takes; its name is not in the specifications and is left to the plan.
