🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🖥️ [T9 Terminal experience](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T09-04 Every terminal of Windows, macOS and Linux

# 📌 REQ-T09-04 Every terminal of Windows, macOS and Linux

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must work in the usual terminal of Windows, macOS and Linux, and its tests and its CI must run on the three systems, for both the Python package and the frozen binary.

## 💭 Why

[U04](../../../01-users/personas/u04-platform-engineer.md) installs the tool "the same way on every platform". The first phase puts CI on Windows, macOS and Linux (T0.03), so that a test that fails on one system turns that job red. The terminal is where systems differ most: the Windows console, the encodings, the colour support and the way a pseudo-terminal is made.

## ☑️ Acceptance criteria

1. Given Windows Terminal, PowerShell and `cmd.exe`, when `hscaffold --version` and a wizard screen run, then they show correctly, and a terminal with a legacy console is handled by the kit (no raw escape code shown).
2. Given macOS Terminal and iTerm2 (Proposed list), when the same commands run, then they show correctly.
3. Given a Linux terminal (GNOME Terminal, xterm), a `tmux` or `screen` session and an SSH session, when the same commands run, then they show correctly.
4. Given the terminal of Visual Studio Code and a CI log, when the same commands run, then they show correctly in rich mode where the terminal is interactive and in plain mode where it is not.
5. Given an output encoding that is not UTF-8 (for example a Windows code page), when a command prints, then it prints no character the encoding cannot hold: it falls back to ASCII and does not raise an encoding error.
6. Given paths with spaces or non-ASCII letters and either `\` or `/` separators, when a command prints them, then they are printed as the system writes them.
7. Given the CI of the repository, when a pull request is opened, then the terminal tests run on a Windows, a macOS and a Linux job, and a failure on one blocks the merge.
8. Given the frozen binary of [REQ-T10-01](../../../03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md), when the same commands run on a clean machine of each system, then they behave as the Python package does.

## 📊 Measure

Number of systems where the terminal tests pass: 3 of 3 on every pull request. A short manual check of the list in criteria 1 to 4 once before each release (Proposed).

## 🚦 Priority

Must: the first phase delivers the three-system CI, and every later phase relies on it.

## 🔗 Capabilities served

[T9 Terminal experience](../../../03-technical/t09-terminal-experience/README.md) is the capability. It serves every command of [F1 Project setup](../../../02-functional/f01-project-setup/README.md) to [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md), and [T10 Distribution](../../../03-technical/t10-distribution/README.md) (the same behaviour in the frozen binary).

## 🧪 Tests

- CI matrix of three jobs (T0.03), each running the terminal tests of `tests/core/terminal/` with a pseudo-terminal on Linux and macOS and the console API or a redirected stream on Windows.
- Tests that set `LANG`, `PYTHONIOENCODING` and the Windows code page to a non-UTF-8 value.
- The smoke tests of the installed binary in P9 ([REQ-T10-07](../../../03-technical/t10-distribution/requirements/req-t10-07-one-release-pipeline-for-every-channel.md)).

## ❓ Open questions

None. The minimum Python version of the PyPI package is [Q1](../../../07-questions/q1-minimum-python-version.md); it does not change this requirement.

---

⬅️ [REQ-T09-03 Plain output without a TTY or with `NO_COLOR`](req-t09-03-plain-output-without-a-tty-or-with-no-color.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T09-05 Narrow terminals](req-t09-05-narrow-terminals.md)
