🏠 [Harness-Scaffold specifications](../README.md) › 📏 [Non-functional requirements](README.md) › 💻 Platforms

# 🎚️ Platforms

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## <a id="statement"></a>🗣️ Statement

1. **NFR-PLAT-01.** Every command of `hscaffold` must behave the same on Windows, macOS and Linux: same files, same bytes, same output, same exit code, apart from path separators.
2. **NFR-PLAT-02.** The frozen binaries must need no Python, and the PyPI package must run on the Python versions that [Q1](../07-questions/q1-minimum-python-version.md) fixes (Proposed: 3.11 and later). The processor architectures of the binaries are x86-64 and arm64 on macOS and Linux and x86-64 on Windows (Proposed).
3. **NFR-PLAT-03.** Paths must be right on each system: forward slashes in every stored and printed project path, the platform's separator only where the system needs it, no reserved Windows file name, at most 100 characters per generated file name (Proposed), long paths and case-insensitive file systems handled.
4. **NFR-PLAT-04.** Files must be written with the line endings of the project and the encoding of each file; generated text is UTF-8 with `\n` line ends, and a byte-order mark is accepted on reading.
5. **NFR-PLAT-05.** The tool must work in every terminal of the three systems (PowerShell, `cmd`, Windows Terminal, the macOS Terminal and the usual Linux emulators, with `bash`, `zsh` and `fish`), and a stop by `Ctrl+C` or `Ctrl+Break` must leave a state that a re-run finishes.
6. **NFR-PLAT-06.** Hooks must run through the `hscaffold` binary and never through a shell script, so that they work in PowerShell and `cmd` as well as in POSIX shells (Proposed, [Q10](../07-questions/q10-hooks-on-windows.md)).
7. **NFR-PLAT-07.** No command may need an administrator or root right; the home folder, the configuration folder and the keyring are resolved per platform (`%USERPROFILE%` on Windows).
8. **NFR-PLAT-08.** The tool must work with plain Git, with no Git host, no project-management tool and, where the AI coding tool is local, no network.
9. **NFR-PLAT-09.** Continuous integration must run the tests on Windows, macOS and Linux, and a job that fails on one system must block the merge.

## 💭 Why

Harness-Scaffold exists so that any team can use it, whatever its machines ([D17](../06-decisions/distribution/d17-install-channels.md)): the install channels are Windows, macOS and Linux, and a team mixes them. A setup that writes different bytes on two systems would show a drift on every checkout ([REQ-T07-04](../03-technical/t07-templates-and-managed-files/requirements/req-t07-04-drift-check.md)), and a hook that needs a shell would not run on Windows. The behaviours come from the line endings and encodings page [REQ-T07-05](../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md), the terminal page [REQ-T09-04](../03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md) and the use cases that name them ([UC-F1-04](../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md), [UC-F2-02](../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md), [UC-F3-03](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md), [UC-F6-05](../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [UC-F5-11](../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md)).

## ☑️ Acceptance criteria

1. (NFR-PLAT-01) Given the same `harness.yaml` and the same engine version, when `hscaffold init --config harness.yaml` runs on Windows, macOS and Linux, then the generated files are byte-for-byte equal and the exit code is 0 on each ([UC-F1-08](../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [UC-F1-07](../02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md)).
2. (NFR-PLAT-01) Given a command that prints a report, when it runs on the three systems, then its stdout is equal apart from path separators ([UC-F3-05](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-05-diagnose-an-installation.md)).
3. (NFR-PLAT-02) Given a machine with no Python, when the frozen binary of its system runs `hscaffold --version`, then it prints the version and exits 0 ([REQ-T01-01](../03-technical/t01-engine-core/requirements/req-t01-01-one-installable-package-with-one-command.md), [REQ-T10-01](../03-technical/t10-distribution/requirements/req-t10-01-frozen-binaries-for-every-platform.md)).
4. (NFR-PLAT-02) Given a Python below the supported minimum, when `uv tool install harness-scaffold` runs, then the installer refuses with the Python versions needed, and nothing is installed ([REQ-T10-02](../03-technical/t10-distribution/requirements/req-t10-02-pypi-package.md)).
5. (NFR-PLAT-03) Given a repository on Windows, when a scan or a check prints a path, then it prints it with `/` ([UC-F2-01](../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [UC-F4-02](../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md)).
6. (NFR-PLAT-03) Given a page title that would give a reserved Windows name (`CON`, `NUL`) or a name over 100 characters, when a page is created, then the file name is made valid and the same on the three systems (Proposed, [UC-F4-02](../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md)).
7. (NFR-PLAT-03) Given a case-insensitive file system, when two paths differ only by case, then the tool reports the clash and writes neither file over the other ([UC-F6-05](../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md)).
8. (NFR-PLAT-04) Given a file with `\r\n` line ends, when a rule is read, then the line numbers equal those of the same file with `\n` ([UC-F2-02](../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)).
9. (NFR-PLAT-04) Given a project whose Git configuration converts line ends, when a managed file is written and then checked, then the drift check reports no drift ([UC-F3-04](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md), [BR-F7-02](../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).
10. (NFR-PLAT-05) Given PowerShell, `cmd`, `bash` and `zsh`, when the wizard runs, then the prompts, the keys and the summary work, with a rich terminal or a plain one ([REQ-T09-04](../03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md), [UC-F1-01](../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md)).
11. (NFR-PLAT-05) Given a run stopped by `Ctrl+C` on Linux and macOS or `Ctrl+Break` on Windows, when the command is run again, then it finishes what was left and loses at most the task being integrated ([UC-F5-11](../02-functional/f05-tickets/use-cases/uc-f5-11-resume-a-stopped-run.md), [UC-F1-09](../02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)).
12. (NFR-PLAT-06) Given a generated hook, when it runs in PowerShell, in `cmd` and in `bash`, then it calls `hscaffold hook <name>` and exits with the same code (Proposed, [UC-F7-04](../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)).
13. (NFR-PLAT-07) Given a global install, when it runs as an ordinary user, then it writes only inside the user's own folder and asks for no elevation ([UC-F3-03](../02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)).
14. (NFR-PLAT-08) Given a repository with `git.host: plain` and no network, when `hscaffold init`, `check`, `doctor` and `spec check` run, then they succeed, and a command that needs a host says so and exits 1 ([REQ-T03-05](../03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md), [UC-F5-04](../02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)).
15. (NFR-PLAT-09) Given a pull request, when CI runs, then `ruff check`, `ruff format --check`, `mypy` and `pytest` run on the three systems, and a red job blocks the merge ([REQ-T01-06](../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)).

## <a id="measure"></a>📊 Measure

Systems in the CI matrix: 3 (Windows, macOS, Linux). Bytes that differ between two systems for the same generated files: 0. Commands with a test that ran on all three systems: all. Channels whose install is tested on its own system: all of [D17](../06-decisions/distribution/d17-install-channels.md).

## 🚦 Priority

Must for NFR-PLAT-01, 03, 04, 05, 07, 08 and 09. Must for NFR-PLAT-02. Should for NFR-PLAT-06 until [Q10](../07-questions/q10-hooks-on-windows.md) is answered.

## 🔗 Capabilities served

[F1](../02-functional/f01-project-setup/README.md), [F2](../02-functional/f02-project-adoption/README.md), [F3](../02-functional/f03-harness-lifecycle/README.md), [F4](../02-functional/f04-specifications/README.md), [F5](../02-functional/f05-tickets/README.md), [F6](../02-functional/f06-board-gitflow-and-release/README.md), [F7](../02-functional/f07-rules-and-enforcement/README.md), [F8](../02-functional/f08-qa-persona-fleet/README.md), [F9](../02-functional/f09-team-collaboration/README.md), [F10](../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [T1](../03-technical/t01-engine-core/README.md), [T7](../03-technical/t07-templates-and-managed-files/README.md), [T9](../03-technical/t09-terminal-experience/README.md), [T10](../03-technical/t10-distribution/README.md).

## 🧪 Tests

`tests/` runs on the three systems of the CI matrix ([P0](../00-vision/roadmap/phases/01-p0-foundations.md), ticket T0.03). Generation tests compare the bytes of a golden folder. A terminal test runs the kit with and without a TTY. The binaries and the install scripts are run on their own system by the job of [P9](../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md). Hooks are run from PowerShell, `cmd` and `bash` in the CI jobs.

## ❓ Open questions

[Q1](../07-questions/q1-minimum-python-version.md) (the minimum Python version), [Q10](../07-questions/q10-hooks-on-windows.md) (hooks on Windows).

---

⬆️ [Up](README.md) · ➡️ [Reliability and repeatability](reliability-and-repeatability.md)
