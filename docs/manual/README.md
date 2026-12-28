<h1 align="center">📖 User manual</h1>

<p align="center">
  <strong>The chapters of the documentation site that tell a person how to install and use Harness-Scaffold.</strong>
</p>

The user manual of **Harness-Scaffold** is the first half of the documentation site. It is not a code folder: it holds
Markdown pages and no source file, so this README has no badges and no code graph. It is specified in
[T11 Documentation](../specs/03-technical/t11-documentation/README.md) and written in P9 of the
[roadmap](../specs/00-vision/roadmap/README.md).

> [!NOTE]
> **Status:** the manual is written. Each chapter names the commands it documents, and the install page names the channels
> of D17 with their commands. A `console` block that runs offline on the sample project shows the real output of the
> command, masked. A command that needs an AI coding tool, a Git host, an account or the network shows `--help` instead,
> since the tests cannot run it. The tests described in
> [the user manual of `tests/layout/`](../../tests/layout/README.md#the-user-manual) keep each page true: they run the
> `console` commands of the manual on a sample project, and they check that every command and option of `hscaffold --help`
> is documented.

## 📑 Table of contents

- [Overview](#-overview)
- [Business logic](#-business-logic)
- [How it works](#️-how-it-works)
- [Code graph](#️-code-graph)
- [Structure](#-structure)
- [Pages](#-pages)

## 🔭 Overview

There are thirteen pages: the home page, the install page, and one chapter for each functional capability F1 to F11 of
[`docs/specs/02-functional/`](../specs/02-functional/README.md). A chapter takes the name of its capability, so a reader
who knows the specification finds the chapter, and a person who writes the chapter knows which specification to follow.

## 💼 Business logic

- **One chapter per capability.** What a user can do is specified once, in the capability's use cases, flows and
  screens. The chapter tells it as a guide. It does not restate a rule: it links the specification instead.
- **Install comes first.** The channels are fixed by [D17](../specs/06-decisions/distribution/d17-install-channels.md): a
  frozen binary, PyPI, Homebrew, winget and Scoop, and install scripts.
- **Every console command is checked against the program.** Only a `console` block is run: a `$ hscaffold` line in it is
  run on a sample project and its output is compared with the lines under it. A `shell` block never holds an `hscaffold`
  command, which the tests refuse (`ManualTranscript.shell_commands()`), and commands in prose are not run, so the manual
  states only what `hscaffold` does for each `console` block (TKT-8).
- **No credential appears on a page.** A chapter that names a credential points to the keyring, and no page shows a
  token.

## ⚙️ How it works

```mermaid
flowchart LR
    Index[index.md] --> Install[install.md]
    Index --> Chapters[f01 to f11]
    Chapters -->|link to| Specs[docs/specs F1 to F11]
    Mkdocs[mkdocs.yml nav] -->|lists every page| Site[(Documentation site)]
    Chapters -->|console blocks| Transcript[ManualTranscript]
    Transcript -->|runs each command in| Sandbox[ManualSandbox]
    Sandbox -->|output compared after| Mask[OutputMask]
    Mask --> Run[TestManualRun]
    Chapters -->|every command and option| Help[CommandTree]
    Help --> Coverage[TestManualHelpCoverage]
    Chapters --> Chapter[TestManualChapters]
    Chapters --> Credentials[TestManualCredentials]
    Install --> InstallTest[TestInstallPage]
    Mkdocs --> Navigation[TestManualNavigation]
```

1. **The navigation lists the pages.** [`mkdocs.yml`](../../mkdocs.yml) names each page under "User manual", in the order
   of the table below. A page missing from the navigation, or a navigation entry without a page, fails the build.
2. **A page is a Markdown file starting with `# `.** Every navigation page must start with a title line.
3. **The site is built with `uv run mkdocs build --strict`.** The `validation` levels of `mkdocs.yml` are `warn`, and
   `--strict` turns each warning into a failure. A link to a specification is an absolute GitHub URL, since `specs/` is
   not part of the site.
4. **The console blocks are run.** A ```` ```console ```` block holds lines that start with `$ hscaffold`, and the lines
   under them are what the command prints. [`ManualTranscript`](../../tests/layout/documentation/manual/transcript/transcript.py)
   reads them, and [`TestManualRun`](../../tests/layout/documentation/manual/run/test_run.py) runs each one in a
   [`ManualSandbox`](../../tests/layout/documentation/manual/sandbox/sandbox.py): a sample Git project, a home folder of
   its own and the installed `hscaffold`.
5. **The output is masked before it is compared.** [`OutputMask`](../../tests/layout/documentation/manual/mask/mask.py)
   replaces the project folder, the home folder and the installed version, and the times, dates and durations, by
   `<project>`, `<home>`, `<version>`, `<time>`, `<date>` and `<duration>`, on both the page and the run. It also reduces
   each log record of `conf/logger.yaml` to its level and its message. A page and a run that differ fail the test, which
   names the page, the line and both outputs.
6. **The sandbox keeps the run closed.** [`ManualSandbox`](../../tests/layout/documentation/manual/sandbox/sandbox.py)
   drops from the caller's environment `NO_PROXY`, `FORCE_COLOR`, the `GIT_DIR` family (`GIT_DIR`, `GIT_WORK_TREE`,
   `GIT_INDEX_FILE`, `GIT_COMMON_DIR`, `GIT_OBJECT_DIRECTORY`), and every `HSCAFFOLD_*` and `XDG_*` variable. It keeps the
   other variables of the caller, and sets its own: `PATH` to the folder of Git alone, so that no AI coding tool beside it
   runs, `HOME` and `USERPROFILE` to the sample's home folder, `NO_COLOR`, `COLUMNS` and the encoding, a stand-in
   `HSCAFFOLD_GITHUB_TOKEN`, a closed local proxy for `HTTPS_PROXY` and `https_proxy`, and the author and committer of the
   sample commit. The sample's `harness.yaml` names no AI coding tool and a plain Git host, so an offline command reads it
   without an account.
7. **Every command and option is documented.** [`CommandTree`](../../tests/layout/documentation/manual/help/tree.py) reads
   the commands of `hscaffold --help` and their options, and
   [`TestManualHelpCoverage`](../../tests/layout/documentation/manual/help/test_coverage.py) checks that each one appears in
   the manual, beside its command.
8. **The other chapter tests read the pages.** [`TestManualChapters`](../../tests/layout/documentation/manual/test_chapter.py)
   checks that each page starts with a title, links its specification, shows a command with what it prints, and holds
   no em dash. [`TestInstallPage`](../../tests/layout/documentation/manual/test_install.py) checks the channels and the
   version check, [`TestManualCredentials`](../../tests/layout/documentation/manual/test_credential.py) the credentials, and
   [`TestManualNavigation`](../../tests/layout/documentation/manual/test_navigation.py) that the navigation lists every page.
9. **The site tests read it.** [`tests/layout/documentation/test_site.py`](../../tests/layout/documentation/test_site.py)
   holds the list of the thirteen pages, builds the site, and checks that each page is built at `manual/<page>/index.html`.
   Adding a chapter means adding it to `mkdocs.yml` and to that list.
10. **`README.md` is not a page.** `exclude_docs` leaves every `README.md` out of the site, so this file is read on GitHub
    only.

## 🕸️ Code graph

> No code graph: this folder holds documentation pages and no code.

## 📁 Structure

```text
docs/manual/
├── README.md                               # This page
├── index.md                                # The manual's home: the list of chapters
├── install.md                              # The install channels (D17) and the check of the install
├── f01-project-setup.md                    # F1 Project setup
├── f02-project-adoption.md                 # F2 Project adoption
├── f03-harness-lifecycle.md                # F3 Harness lifecycle
├── f04-specifications.md                   # F4 Specifications
├── f05-tickets.md                          # F5 Tickets
├── f06-board-gitflow-and-release.md        # F6 Board, GitFlow and release
├── f07-rules-and-enforcement.md            # F7 Rules and enforcement
├── f08-qa-persona-fleet.md                 # F8 QA persona fleet
├── f09-team-collaboration.md               # F9 Team collaboration
├── f10-ui-mock-ups-and-screenshots.md      # F10 UI mock-ups and screenshots
└── f11-requirements-interview.md           # F11 Requirements interview
```

## 📄 Pages

| Page | Chapter | Its specification | What it shows |
| --- | --- | --- | --- |
| [index.md](index.md) | The manual's home, with the list of chapters | [T11 Documentation](../specs/03-technical/t11-documentation/README.md) | The thirteen chapters, in the order of the site |
| [install.md](install.md) | Install | [D17, install channels](../specs/06-decisions/distribution/d17-install-channels.md) | The binary, PyPI, Homebrew, winget, Scoop and the install scripts, then the check of the install and the signing |
| [f01-project-setup.md](f01-project-setup.md) | F1 Project setup | [F1](../specs/02-functional/f01-project-setup/README.md) | The setup wizard, the languages, the Git host and the tools, the summary, the skeleton, a replay and a resume |
| [f02-project-adoption.md](f02-project-adoption.md) | F2 Project adoption | [F2](../specs/02-functional/f02-project-adoption/README.md) | Scanning an existing project, its rules, the review of the proposed rules and the install beside what exists |
| [f03-harness-lifecycle.md](f03-harness-lifecycle.md) | F3 Harness lifecycle | [F3](../specs/02-functional/f03-harness-lifecycle/README.md) | The upgrade of the managed files, the uninstall, the diagnosis and the workflow packs |
| [f04-specifications.md](f04-specifications.md) | F4 Specifications | [F4](../specs/02-functional/f04-specifications/README.md) | The specifications folder and its pages, the checks, the changes and deltas, the retro-specification and the gate |
| [f05-tickets.md](f05-tickets.md) | F5 Tickets | [F5](../specs/02-functional/f05-tickets/README.md) | Opening, planning, approving and running a ticket, and a group of tickets |
| [f06-board-gitflow-and-release.md](f06-board-gitflow-and-release.md) | F6 Board, GitFlow and release | [F6](../specs/02-functional/f06-board-gitflow-and-release/README.md) | The board, its cards, the branch verdicts, the automerge pull requests, a release, a customer issue and the Git host token |
| [f07-rules-and-enforcement.md](f07-rules-and-enforcement.md) | F7 Rules and enforcement | [F7](../specs/02-functional/f07-rules-and-enforcement/README.md) | Writing a rule, naming its enforcers, checking the rules, the byte budget, the rule packs, the hooks and the status line |
| [f08-qa-persona-fleet.md](f08-qa-persona-fleet.md) | F8 QA persona fleet | [F8](../specs/02-functional/f08-qa-persona-fleet/README.md) | The personas drawn from the specifications, the isolation of the runner, a replayed bug and the scenarios of the fleet |
| [f09-team-collaboration.md](f09-team-collaboration.md) | F9 Team collaboration | [F9](../specs/02-functional/f09-team-collaboration/README.md) | Saying who you are, claiming and handing over a ticket, releasing a claim, keeping credentials and several machines |
| [f10-ui-mock-ups-and-screenshots.md](f10-ui-mock-ups-and-screenshots.md) | F10 UI mock-ups and screenshots | [F10](../specs/02-functional/f10-ui-mock-ups-and-screenshots/README.md) | Declaring the graphical interfaces, checking and drawing the mock-ups, the screenshots and reverse engineering |
| [f11-requirements-interview.md](f11-requirements-interview.md) | F11 Requirements interview | [F11](../specs/02-functional/f11-requirements-interview/README.md) | Starting, pausing, resuming and revisiting the interview, and the functional and technical requirements it records |

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
