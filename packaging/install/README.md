<p align="center">
  <h1 align="center">📥 <code>packaging/install/</code></h1>
</p>

<p align="center">
  <img alt="Platforms: Linux, macOS and Windows" src="https://img.shields.io/badge/platforms-Linux%20%7C%20macOS%20%7C%20Windows-555555">
  <img alt="Shell: POSIX sh" src="https://img.shields.io/badge/shell-POSIX%20sh-4EAA25?logo=gnubash&logoColor=white">
  <img alt="Shell: PowerShell" src="https://img.shields.io/badge/shell-PowerShell-5391FE?logo=powershell&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
</p>

<p align="center">
  <b>The install scripts</b> of <b>Harness-Scaffold</b> let a person install the <code>hscaffold</code> command with
  <b>one</b> line: <code>install.sh</code> on Linux and macOS, <code>install.ps1</code> on Windows. Each script downloads the
  frozen archive of a release, checks it against its <b>SHA-256</b> sum and refuses it when the sum differs. No Python,
  no account and no credential is needed.
</p>

> [!NOTE]
> **Status:** both scripts are built and their tests run in the `package-binaries.yml` workflow, in the `Install scripts`
> step, against a local stand-in for the release. Attaching the scripts to a release comes with T9.07, and the install page
> of the manual with T9.08. The generation of the `SHA256SUMS` file (T9.06) is built, and the scripts rely on it.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [🔧 Configuration](#-configuration)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the two install scripts of the `hscaffold` command. [`install.sh`](install.sh) is a POSIX `sh` script for
Linux (x86_64 and arm64) and macOS (x86_64 and arm64). [`install.ps1`](install.ps1) is a PowerShell script for Windows
(x86_64). A person runs the script once to install the program, and runs it again to update it or to find it already in
place. The scripts are read by people who install the engine, and their tests are run by the maintainers of the release
pipeline.

The scripts are one of the install channels of [D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md).
They install the frozen programs built by [`packaging/freeze/`](../freeze/), not a Python package, so a user does not need
Python. They are specified by [REQ-T10-05](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md),
and the checksum they rely on by [REQ-T10-06](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md).
The messages they print follow [REQ-T09-06](../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md),
their output is plain as [REQ-T09-03](../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)
asks, and their run asks nothing as [REQ-T09-02](../../docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)
asks. Running them again does nothing twice, as [REQ-T01-03](../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
asks. The whole distribution capability is [T10](../../docs/specs/03-technical/t10-distribution/README.md).

| Delivers | Specification |
| --- | --- |
| A one-line install on Linux and macOS, from `install.sh` | [REQ-T10-05](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md) |
| A one-line install on Windows, from `install.ps1`, with the user Path option | [REQ-T10-05](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md) |
| The refusal of an archive whose SHA-256 sum differs | [REQ-T10-06](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md) |
| The install channels the scripts are one of | [D17](../../docs/specs/06-decisions/distribution/d17-install-channels.md) |

## 💼 Business logic

- **One line to install.** On Linux or macOS, `curl -fsSL <url>/install.sh | sh` installs the engine. On Windows,
  `irm <url>/install.ps1 | iex` does, or `& ([scriptblock]::Create((irm <url>/install.ps1))) -AddToPath` also adds the
  folder to the user Path.
- **A changed archive is refused.** Each archive is checked against its line of the `SHA256SUMS` of the release. A
  different digest stops the install before anything is written, so a tampered download is never run
  ([REQ-T10-06](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)).
- **Nothing partial is left.** The program is unpacked in a staging folder and moved into place only when it is whole.
  A failure removes the temporary files and leaves the earlier install as it was.
- **Run again, nothing twice.** When the requested version is already installed, the script says so and changes nothing.
  The Path line is printed, or the user Path changed, only once.
- **No question is asked.** The scripts never read input, so they run the same in a terminal, in CI and in a pipe.
- **Plain output.** The output has no colour and no escape code, so it can be read in a log.
- **No Python and no credential.** The scripts never run a Python found on the machine, and they send no token. They
  read only the settings listed under [Configuration](#-configuration).
- **Exit codes.** `0` means the program is installed, or was already installed. `1` means the install failed for a reason
  outside the settings, such as a missing archive, a refused digest or a network error. `2` means a setting is invalid, and
  the script stops before any request.

## ⚙️ How it works

```mermaid
flowchart LR
    settings[Settings: version, URL, install folder] --> platform[Platform check]
    platform --> sums[SHA256SUMS of the release]
    sums --> archive[Archive of the platform]
    archive --> checksum{SHA-256 equal?}
    checksum -- no --> refuse[Exit 1, nothing written]
    checksum -- yes --> unpack[Unpack into a staging folder]
    unpack --> entry[Program folder and entry script]
    entry --> path[PATH line printed, or user Path set]
```

1. **The settings are read.** `HSCAFFOLD_VERSION`, `HSCAFFOLD_DOWNLOAD_URL` and `HSCAFFOLD_INSTALL_DIR` are checked before
   any request. A version that is not a version, or an address that is neither `https://` nor the local host, exits with
   code 2 ([`install.sh`](install.sh), [`install.ps1`](install.ps1)).
2. **The platform is checked.** `install.sh` maps `uname` to `linux-x86_64`, `linux-arm64`, `macos-x86_64` or
   `macos-arm64`. `install.ps1` accepts `windows-x86_64` only. Any other system exits with code 1 before a request.
3. **The sums are read.** The `SHA256SUMS` file of the release is downloaded, and the line of the platform's archive is
   picked: the named version when one is set, the latest otherwise.
4. **The archive is checked.** The archive is downloaded and its SHA-256 is computed with `sha256sum` or `shasum`, or with
   `Get-FileHash` on Windows. A different digest exits with code 1 and the archive is not used.
5. **The program is unpacked.** `install.sh` unpacks the archive into a staging folder and moves it to
   `${XDG_DATA_HOME:-$HOME/.local/share}/hscaffold`. `install.ps1` does the same into `%LOCALAPPDATA%\Programs\hscaffold`,
   keeping the previous folder aside until the new one is in place.
6. **The entry script is written.** `install.sh` writes a `hscaffold` wrapper in the install folder, `~/.local/bin` by
   default, which runs the program. `install.ps1` leaves `hscaffold.exe` in its folder.
7. **The Path is set.** When the folder is not on the Path, the script prints the line to add (`export PATH=...` for
   bash and zsh, `fish_add_path` for fish, `$env:Path = ...` for PowerShell). With `-AddToPath`, `install.ps1` also adds
   the folder to the user Path, once, and never the machine Path.

## 🕸️ Code graph

![graphify graph of install](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder packaging/install
```

## 📁 Structure

```text
install/
├── README.md        # This page
├── install.sh       # The POSIX sh installer for Linux and macOS, with no Python
└── install.ps1      # The PowerShell installer for Windows x86_64, with the -AddToPath switch
```

## 🚀 Usage

On Linux and macOS:

```bash
curl -fsSL https://github.com/gpbcom/harness-scaffold/releases/latest/download/install.sh | sh
```

A given version, with the install folder of your choice:

```bash
HSCAFFOLD_VERSION=1.2.3 HSCAFFOLD_INSTALL_DIR="$HOME/bin" sh install.sh
```

On Windows, in PowerShell:

```powershell
irm https://github.com/gpbcom/harness-scaffold/releases/latest/download/install.ps1 | iex
```

With the folder added to the user Path:

```powershell
& ([scriptblock]::Create((irm https://github.com/gpbcom/harness-scaffold/releases/latest/download/install.ps1))) -AddToPath
```

## 🔧 Configuration

| Setting | Does | Default |
| --- | --- | --- |
| `HSCAFFOLD_VERSION` | The release to install, as `1.2.3` or `v1.2.3`. The latest release when unset | Unset |
| `HSCAFFOLD_INSTALL_DIR` | The folder of the entry script (`install.sh`) or of `hscaffold.exe` (`install.ps1`). `install.ps1` replaces only the entries the release archive holds and leaves every other file of an existing folder as it is. It refuses (exit 2) a drive root such as `C:` or `C:\` | `~/.local/bin` on Linux and macOS, `%LOCALAPPDATA%\Programs\hscaffold` on Windows |
| `HSCAFFOLD_DOWNLOAD_URL` | The base address of the release. It must start with `https://`, or with `http://` on `127.0.0.1` or `localhost` | `https://github.com/gpbcom/harness-scaffold/releases` |
| `XDG_DATA_HOME` | Where `install.sh` puts the program, under `hscaffold` | `~/.local/share` |
| `-AddToPath` | An option of `install.ps1`: adds the install folder to the user Path, and never the machine Path | Off |

## ✅ Testing

The tests live in [`tests/e2e/packaging/install/`](../../tests/e2e/packaging/install/README.md). They run each script
against a local stand-in for the release, with a temporary home and a temporary folder, and check the files written, the
output, the exit codes and the refusals. The `Install scripts` step of `package-binaries.yml` runs them with
`HSCAFFOLD_FROZEN_ARCHIVE`, so they install the frozen archive that was built. `shellcheck` checks `install.sh`, and
`PSScriptAnalyzer` checks `install.ps1`; `test_lint.py` also checks that the shell script starts with its shebang and stops
on errors, and that neither script holds Python or a credential word.

```bash
uv run pytest tests/e2e/packaging/install -n 2
```

## 📖 Related documentation

- [D17, the install channels](../../docs/specs/06-decisions/distribution/d17-install-channels.md)
- [REQ-T10-05, the install scripts](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md)
- [REQ-T10-06, the checksums and signatures](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md)
- [T10, the distribution capability](../../docs/specs/03-technical/t10-distribution/README.md)
- [The e2e tests](../../tests/e2e/README.md)

---

<p align="center">
  <sub>Harness-Scaffold, install scripts. Attaching them to a release is T9.07, and the manual's install page is T9.08.</sub>
</p>
