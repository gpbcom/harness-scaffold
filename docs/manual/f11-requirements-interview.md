# F11 Requirements interview

This chapter is written in P9 of the [roadmap](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md). Its capability is specified in [F11 Requirements interview](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f11-requirements-interview/README.md).

The requirements interview defines the functional requirements of a project (vision, users, capabilities, use cases,
rules, data and screens) and its technical requirements, one question at a time, with proposed options. A skill that
Harness-Scaffold installs for each AI coding tool asks the questions, and the answers are written to `INTERVIEW.md`,
the interview record. The specifications are generated from that record once it is confirmed
([UC-F4-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)).
It is for the product owner, the team lead and the maintainer of an existing project.

The interview is held by an AI coding tool, so it needs one: the questions are asked in the tool, from the `interview`
skill. The command `hscaffold interview` installs that skill and creates the record. It starts no interactive session
itself, and it needs a terminal to run. The sample project of this manual declares no AI coding tool and has no
interview record, so the transcript of `--report` below shows the missing record. The help of the command is shown
in its section, since its run needs a terminal and an AI coding tool.

## Start the interview

[UC-F11-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md)
starts the interview, on an empty project or an existing one. The person runs `/interview` in Claude Code, or runs
`hscaffold interview` in a terminal. The command finds or creates `INTERVIEW.md`, installs the `interview` skill of each
AI coding tool of `harness.yaml` when it is missing, prints each proposal found in the folder, and prints the step to
start the skill in each tool. Without a `harness.yaml`, it writes no skill and prints the command to run first, which is
`hscaffold init`, then `hscaffold upgrade`. With no terminal, it stops with an error and changes nothing.

The command takes these options:

- `--tool <name>` interviews with one AI coding tool only: `claude-code`, `codex`, `gemini`, `cursor`, `antigravity`,
  `opencode` or `agents-md`. Each tool of `harness.yaml` is used when it is omitted.

The other options each run one mode of the record instead of starting the interview:

- `--report` prints the coverage report of `INTERVIEW.md`. It needs no terminal.
- `--resume` resumes an interview that was interrupted, where it stopped. The record is the only state, so nothing is
  asked twice.
- `--review` reviews the whole record and confirms it. Only a confirmed record is given to the generation of the
  specifications.
- `--topic <str>` revisits one topic of the interview after a change to the project.

Only one of `--report`, `--resume`, `--review` and `--topic` can be given at a time: with two, the command stops with an
error and changes nothing. With `--report` and no record yet, the command stops with an error that says to start the
interview with `hscaffold interview`. The record is kept in `docs/INTERVIEW.md`.

With no record yet, `hscaffold interview --report` stops with an error that names the record and the command to run:

```console
$ hscaffold interview --report
Reading docs/INTERVIEW.md...
ERROR There is no interview record at <project>/docs/INTERVIEW.md.
There is no interview record at <project>/docs/INTERVIEW.md.
Start the interview with hscaffold interview.
```

The help of `hscaffold interview` is shown below, because the interview itself needs a terminal and an AI coding tool.

```console
$ hscaffold interview --help
Usage: hscaffold interview [OPTIONS]

  Start the requirements interview: install its skill, create INTERVIEW.md and
  propose what the folder shows.

Options:
  --tool <claude-code|codex|gemini|cursor|antigravity|opencode|agents-md>
                                  AI coding tool to interview with, one of the
                                  ai-tools of harness.yaml. Every one when
                                  omitted.
  --report                        Show the coverage report of INTERVIEW.md. It
                                  needs no terminal.
  --resume                        Resume the interrupted interview where it
                                  stopped.
  --review                        Review the interview record and confirm it.
  --topic <str>                   Revisit one topic of the interview after a
                                  change.
  --help                          Show this message and exit.
```

> **In a terminal:** the help is printed with colours, and the option names are highlighted, as Typer's rich help prints them.

## Define the functional requirements

[UC-F11-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md)
is held in the AI coding tool. The person answers the functional topics of the
[question catalogue](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f11-requirements-interview/question-catalogue.md)
one question at a time: vision, users, capabilities, use cases, rules, data and screens. Each answer is written to
`INTERVIEW.md` as it is given. The screen topics are asked only of a project with a graphical interface
([F10](f10-ui-mock-ups-and-screenshots.md)).

## Define the technical requirements

[UC-F11-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)
is held in the AI coding tool too. The person answers the technical topics of the question catalogue one question at a
time: stack, architecture, data, security, quality, delivery and the harness's own set-up. The answers that set up the
harness (languages, Git host, project management, AI tools and scope, modules, team and graphical interface) also go to
`harness.yaml`, so that `hscaffold init` does not ask them again. The interview asks for no credential. Where a
credential is needed, it is read from the keyring or from an environment variable such as `HSCAFFOLD_GITHUB_TOKEN`, as
the [credentials and safety](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/README.md)
specification sets out.

## Review and confirm the record

[UC-F11-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)
is `hscaffold interview --review`. The person reviews the whole record, confirms or changes each proposal, settles each
open topic or leaves it open on purpose, and confirms the record. Only a confirmed record is given to
`hscaffold spec generate`.

## Pause, resume and revisit

[UC-F11-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md)
is `hscaffold interview --resume`: the person stops an interview, in the middle of a topic or between two, and resumes
it from the record. [UC-F11-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md)
is `hscaffold interview --topic <str>`, which revisits one topic after a change to the project.

## Other use cases

[UC-F11-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md),
[UC-F11-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-08-facilitate-the-interview.md)
and
[UC-F11-09](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)
are specified as "(Proposed)" and are held by the AI coding tool and its skill. This release has no command of their own.
