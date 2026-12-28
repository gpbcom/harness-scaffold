# F1 Project setup

Project setup is for an empty project. `hscaffold init` asks a few questions in a terminal, shows a summary, and then
writes the skeleton of the project and its harness, step by step, with a progress line for each step. Every answer is
saved in `harness.yaml`, so the same setup can be replayed later with no question, on another machine or in a
continuous integration job. Nothing is written to the folder until you have confirmed the summary.

The capability is specified in [F1 Project setup](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f01-project-setup/README.md).
Its use cases are linked from each section below.

## Start the setup wizard

Run `hscaffold init` in the folder of the new project, or give the folder as an argument. The tool shows its version,
checks the machine (the operating system, the terminal, `git` and write access to the folder), and asks for the name
and a one-line description of the project. The folder must be empty, or hold only a Git repository. A folder that
already holds a project is refused, and the message points to `hscaffold adopt` or `hscaffold upgrade`.

See [UC-F1-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md).

The help of the command lists its arguments and options:

```console
$ hscaffold init --help
Usage: hscaffold init [OPTIONS] [folder]

  Set up the harness and the skeleton of a new project.

Arguments:
  folder <path>  Folder of the new project, the current folder when omitted.

Options:
  --config <path>  Replay the folder's harness.yaml and ask no question.
  --help           Show this message and exit.
```

The `folder` argument is the folder of the new project. It defaults to the current folder. The `--config` option names
a `harness.yaml` file to replay, and the `--help` option shows this help and exits.

> **In a terminal:** the wizard draws a welcome screen with a coloured machine check, one line with a symbol and a word
> for each check, and then one question at a time.

## Choose the languages, the Git host and the tools

The wizard then asks, in turn, which languages the project uses and the toolchain of each, the Git host and the
project-management tool, the AI coding tools and their scope (project or global), and the modules to install. Each
question has a default and a help line. The defaults come from the registry, and each language pack has one default
toolchain.

These steps are described by
[UC-F1-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md),
[UC-F1-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md),
[UC-F1-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md)
and [UC-F1-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md).
The toolchain choices are recorded by [D39](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md).

> **In a terminal:** each choice is a list, with the default marked and its help shown under the question.

## Confirm the summary and save harness.yaml

Before anything is written, the wizard prints a summary of what will be written, and asks you to confirm it. Once you
confirm, the answers are saved in `harness.yaml`, at the root of the folder. Until then, the folder is exactly as it
was ([BR-F1-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)).
If you refuse the summary, nothing is written.

See [UC-F1-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md).

> **In a terminal:** the summary is a table of the files and their status, with the question to confirm under it.

## Generate the skeleton and the harness

After the confirmation, the tool generates the skeleton of each language pack (the layout, the package manager, the
linters, the test runner, the continuous integration, the README and the specifications folder), and the harness of
each AI coding tool you chose. Each step prints one line when it starts and one when it ends, with the number of files
it wrote. Where the output is not a terminal, the progress is plain text, one line per step, with no colour and no
box drawing ([REQ-T09-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)).

See [UC-F1-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).

> **In a terminal:** each step has a progress bar that is redrawn in place, and its status is a coloured icon.

## Replay a setup from harness.yaml

The same setup runs again from its `harness.yaml`, with no question, with `hscaffold init --config harness.yaml`. The file
is the confirmation: the summary is printed, and the generation runs. Replay is the way to set up a project without a
terminal, such as in a continuous integration job. Without a terminal and without `--config`, the wizard stops before
its first question and asks you to give `--config`.

The `--config` option takes the path of the file. The file is validated before anything is written. When the file is
missing, the command logs an error that names the missing path and exits with a non-zero code, and nothing is written.

See [UC-F1-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md).

> **In a terminal:** the replay prints the same summary and the same progress as the wizard, without any question.

## Resume an interrupted setup

When a setup stops part way, for example because the power went off, running `hscaffold init` again in the same folder
finds the setup state and lists the steps with their state. A step that was running or had failed is not done: its
temporary files are removed, and the steps that are not done run again, in order. In a terminal the tool asks whether to
resume. With `--config`, or without a terminal, it resumes with no question.

See [UC-F1-09](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md).

> **In a terminal:** the resume question is asked before the steps run, and answering no leaves the folder unchanged.

## Turn the telemetry on or off

Telemetry is off until you turn it on, for the project you are in. When it is on, the tool counts only the commands you
run and their outcomes: which command, whether it succeeded, and which adapters it used. It never sends code, a path, a
name or any other content ([D50](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/product/d50-telemetry-opt-in-and-off-by-default.md)).
A project that never turns it on sends nothing.

The group `hscaffold telemetry` has two sub-commands, `on` and `off`. Their help is:

```console
$ hscaffold telemetry --help
Usage: hscaffold telemetry [OPTIONS] COMMAND [ARGS]...

  Turn the anonymous usage telemetry of this project on or off.

Options:
  --help  Show this message and exit.

Commands:
  on   Turn the telemetry on, after showing what it sends.
  off  Turn the telemetry off and forget the queued events.
```

`hscaffold telemetry on` shows what it sends, then turns the telemetry on. It needs the project's `harness.yaml`, so in a
folder without one it logs an error and stops with exit code 2. `hscaffold telemetry off` turns the telemetry off and
forgets the events that are waiting to be sent. In a folder with no telemetry set up, it prints what it did:

```console
$ hscaffold telemetry off
[i] information Telemetry is off, and the queued events are deleted. No collector address is set, so nothing is sent or queued yet.
```

Both sub-commands take only the `--help` option, which shows their help and exits:

```console
$ hscaffold telemetry on --help
Usage: hscaffold telemetry on [OPTIONS]

  Turn the telemetry on, after showing what it sends.

Options:
  --help  Show this message and exit.
```

```console
$ hscaffold telemetry off --help
Usage: hscaffold telemetry off [OPTIONS]

  Turn the telemetry off and forget the queued events.

Options:
  --help  Show this message and exit.
```

The `--help` option of each command shows its help and exits. The `hscaffold telemetry` group itself has only the
`--help` option, which is shown in its transcript above.

> **In a terminal:** `hscaffold telemetry on` prints the list of what it sends, and asks you to confirm with a coloured
> question.
