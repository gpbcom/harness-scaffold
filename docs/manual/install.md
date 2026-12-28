# Install

Harness-Scaffold reaches you through the channels of [D17](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/distribution/d17-install-channels.md).
Each channel installs the same `hscaffold` command. Choose the one that fits your system, then check the install with
the command at the end of this page.

The binary and the Windows channels install the frozen programs, so no Python is needed. The PyPI channel installs the
Python package, so it needs a Python environment and a tool such as `uv` or `pipx`. The channels that publish a release
are completed in the release of the engine: until then, the commands below describe what each channel runs.

## Binary

Download the archive of your system from the [releases page](https://github.com/gpbcom/harness-scaffold/releases), with
the `SHA256SUMS` file of the same release. Unpack the archive, and put the `hscaffold` program on your `PATH`.
Check the archive first, as described under [Signing](#signing).

```shell
sha256sum -c SHA256SUMS
```

## PyPI

The Python package is `harness-scaffold`. Install it with `uv` or with `pipx`, which gives you the `hscaffold` command
in its own environment.

```shell
uv tool install harness-scaffold
```

```shell
pipx install harness-scaffold
```

The package declares the Python version it requires in its metadata. Which Python versions are supported is still open
([Q1](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/07-questions/q1-minimum-python-version.md)),
so the install stops on a Python that the package does not accept.

## Homebrew

On macOS and Linux, install from the Homebrew tap. The formula installs the frozen program and refuses an archive whose
SHA-256 sum has changed.

```shell
brew tap gpbcom/tap
brew install gpbcom/tap/hscaffold
```

## winget

On Windows, install with winget from the package identifier of the manifest.

```powershell
winget install Gpbcom.HarnessScaffold
```

## Scoop

On Windows, install with Scoop from the bucket that holds the manifest of the release.

```powershell
scoop install hscaffold
```

## Install scripts

The install scripts download the frozen archive of a release, check it against its `SHA256SUMS` line and install the
program only when the check passes. Linux and macOS use `install.sh`, and Windows uses `install.ps1`. Each script
installs the version you name in `HSCAFFOLD_VERSION`, or the latest one, into the folder you name in
`HSCAFFOLD_INSTALL_DIR`. Running a script again changes nothing when the version is already installed.

```shell
curl -fsSL https://github.com/gpbcom/harness-scaffold/releases/latest/download/install.sh | sh
```

```powershell
irm https://github.com/gpbcom/harness-scaffold/releases/latest/download/install.ps1 | iex
```

The scripts send no token and store no credential. Nothing the engine keeps for you, such as a token, goes into the
install folder: the engine stores its credentials in the system keyring, as the
[credentials and safety](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/README.md)
capability sets out.

## Check the install

Run the version command. It prints the version of the program you installed.

```console
$ hscaffold --version
hscaffold <version>
```

> **In a terminal:** the version line is printed in colour when the terminal supports it. Piped or logged output is
> plain text, with no colour code, as the output above shows.

## Signing

Every artefact of a release is listed in the `SHA256SUMS` file, with one SHA-256 sum per archive, wheel and source
package. Check a downloaded file against its line before you run it:

```shell
sha256sum -c SHA256SUMS
```

On macOS, use `shasum -a 256 -c SHA256SUMS`. On Windows, compare the `Get-FileHash` of the file with its line. The
checksums are specified by
[REQ-T10-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md).

The programs are not signed yet. Signing the binaries, for Apple and for Windows, waits for
[Q4](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/07-questions/q4-code-signing-of-the-binaries.md),
which is open. macOS and Windows may warn you when you open an unsigned program, so check its checksum first.

The engine collects no telemetry unless you opt in, and it is off by default, as
[D50](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md)
sets out.
