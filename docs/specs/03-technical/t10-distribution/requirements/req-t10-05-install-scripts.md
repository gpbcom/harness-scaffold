🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📦 [T10 Distribution](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T10-05 Install scripts

# 📌 REQ-T10-05 Install scripts

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must provide an install script for shells (`install.sh`) and one for PowerShell (`install.ps1`) that detect the platform, download the right release binary, check its checksum, install it, and say what they did, without asking a question and without writing a credential.

## 💭 Why

The one-line install is the shortest path for [U04](../../../01-users/personas/u04-platform-engineer.md) on a new machine or in a CI image ([D17](../../../06-decisions/distribution/d17-install-channels.md): `curl ... | sh` and a PowerShell one-liner). A script run from the network must be small, readable and strict, because the person runs it without reading it.

## ☑️ Acceptance criteria

1. Given a Linux or macOS machine, when `install.sh` runs, then it detects the system and the architecture, downloads the matching archive of the latest release (or the version of `HSCAFFOLD_VERSION`, Proposed) from the GitHub release over HTTPS, and installs the binary in `$HOME/.local/bin` or in the folder of `HSCAFFOLD_INSTALL_DIR` (Proposed).
2. Given a Windows machine, when `install.ps1` runs in PowerShell, then it does the same for Windows and installs in `%LOCALAPPDATA%\Programs\hscaffold` or in `HSCAFFOLD_INSTALL_DIR` (Proposed), and offers no change of the machine-wide path without an option.
3. Given a downloaded archive, when its SHA-256 differs from the one in `SHA256SUMS` of the same release, then the script stops with a message that names the checksum, installs nothing and leaves no partial file ([REQ-T10-06](../../../03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md), [REQ-T09-06](../../../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)).
4. Given a system or an architecture with no archive, when the script runs, then it names them, lists the supported ones and exits non-zero.
5. Given a folder that is not on the path, when the install ends, then the script prints the line to add to the path, for the shell in use.
6. Given the script run twice, when the second run ends, then it changes nothing if the version is the installed one ([REQ-T01-03](../../../03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)).
7. Given no terminal, when the script runs, then it asks no question and prints plain lines ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), [REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)).
8. Given the script, when it runs, then it needs no Python, writes nothing but the binary, and writes and reads no credential.
9. Given the end of the script, when it succeeded, then it prints the installed path and `hscaffold --version`.

## 📊 Measure

Install by script works on 3 systems of 3 from a test release, and a tampered archive is refused 100 % of the time. A script is no longer than 200 lines (Proposed) so that a person can read it.

## 🚦 Priority

Must.

## 🔗 Capabilities served

[T10 Distribution](../../../03-technical/t10-distribution/README.md) is the capability. It serves [F1 Project setup](../../../02-functional/f01-project-setup/README.md) (first install) and [U04](../../../01-users/personas/u04-platform-engineer.md)'s CI images.

## 🧪 Tests

- End-to-end tests on a Linux, a macOS and a Windows runner against a test release served locally, in `tests/e2e/`.
- A tampered-archive test on each system that expects the refusal and an unchanged install folder.
- A `shellcheck` run on `install.sh` and a PSScriptAnalyzer run on `install.ps1` (Proposed).

## ❓ Open questions

None.

---

⬅️ [REQ-T10-04 winget and Scoop](req-t10-04-winget-and-scoop.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T10-06 Checksums and signatures](req-t10-06-checksums-and-signatures.md)
