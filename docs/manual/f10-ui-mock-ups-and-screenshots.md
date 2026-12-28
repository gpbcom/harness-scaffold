# F10 UI mock-ups and screenshots

This chapter is written in P9 of the [roadmap](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md). Its capability is specified in [F10 UI mock-ups and screenshots](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/README.md).

The capability draws the screens of a project with a graphical interface: one HTML mock-up for every state of every
screen, filled with fictional data, one screenshot of each mock-up per device and theme, and a check that each of them
is fresh against the specifications it comes from. It is for the product designer, the product owner and the maintainer
of an existing project. A project without a graphical interface has none of it: a command-line or back-end-only project
has no screen to draw ([BR-F10-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/business-rules/br-f10-01-only-a-project-with-a-graphical-interface-has-mock-ups-and-screenshots.md)).

The commands are grouped under `hscaffold spec gui`, which is run on its own to list them. Each one reads the `harness.yaml` of the project, so each needs
one: without it, a command stops with an error and exits with 2. Drawing and capturing use a headless Chromium, which
Playwright provides; without a browser, `hscaffold spec gui mockups` and `hscaffold spec gui screenshots` exit with 2.
None of the three commands asks for a credential. Where one is needed, it is read from the keyring or from an environment
variable such as `HSCAFFOLD_GITHUB_TOKEN`, as the
[credentials and safety](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/README.md)
specification sets out.

## Declare the graphical interfaces

[UC-F10-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-01-declare-the-graphical-interfaces-of-the-project.md)
declares the interfaces of the project in the `gui` key of `harness.yaml`: each interface, its kind (`web`, `mobile` or
`desktop`), its devices, its themes and its design tokens. No command does it: the person edits the file, or answers the
wizard of `hscaffold init` or `hscaffold adopt`. The capability is on only when `gui.interfaces` lists at least one
interface. Without one, `hscaffold spec gui check` reports that there is nothing to check and exits with 0, and the
two drawing commands print that they are off and change no file.

## Check the mock-ups and screenshots

[UC-F10-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-05-check-that-every-screen-state-has-a-fresh-mock-up-and-screenshot.md)
is the command `hscaffold spec gui check`. It checks that every state of every screen has its mock-up, and every
mock-up its screenshots, and that each is fresh against the specifications it comes from. It prints a report that names
each gap. It writes no file, starts no browser and makes no network call, and it exits with 1 when a finding fails, and
with 2 when it cannot run.

The command takes these options:

- `--screen <ID>` checks only the screen of that ID, such as `S-F1-01`.
- `--changed` checks only what changed since the reference given with `--base`.
- `--base <ref>` names the Git reference the changes are counted from, with `--changed`.
- `--format <json|text>` chooses the format of the report. `text` is the default.
- `--folder <path>` names the folder of the specifications. `docs/specs` is used when it is omitted.

```console
$ hscaffold spec gui check
No graphical interface declared: nothing to check.
```

With `--format json`, the same check prints the report as JSON:

```console
$ hscaffold spec gui check --format json
{
  "failures": 0,
  "findings": [],
  "notes": 0,
  "off": true
}
```

> **In a terminal:** the output of the group is printed with colours, and the option names are highlighted, as Typer's rich help prints them.

## Draw the mock-ups

[UC-F10-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-03-generate-the-mock-up-of-every-screen-state.md)
is the command `hscaffold spec gui mockups`. It draws one HTML mock-up for every state of every screen, from the screen,
entity and persona specifications, in the design tokens of the project. A mock-up is written whole or not at all, and
only once a headless browser has opened it with no error. A mock-up that is already written is kept, unless `--force`
draws it again.

The command takes these options:

- `--screen <ID>` draws only the screen of that ID.
- `--state <state>` draws only that state of the screen.
- `--persona <ID>` draws only for that persona.
- `--interface <name>` draws only for that graphical interface.
- `--force` draws again the mock-ups that are already written.
- `--format <json|text>` chooses the format of the report. `text` is the default.
- `--folder <path>` names the folder of the specifications. `docs/specs` is used when it is omitted.

```console
$ hscaffold spec gui mockups
Mock-ups: off, no graphical interface is declared in harness.yaml.
```

## Take the screenshots

[UC-F10-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-04-take-the-screenshots-of-the-mock-ups.md)
is the command `hscaffold spec gui screenshots`. It renders every mock-up with a headless browser, at each device size and
in each theme of its interface, and writes one screenshot per state, device and theme. A screenshot that is already
written is kept, unless `--force` takes it again.

The command takes these options:

- `--screen <ID>` takes only the screen of that ID.
- `--device <name>` takes only at that device.
- `--theme <name>` takes only in that theme.
- `--force` takes again the screenshots that are already written.
- `--format <json|text>` chooses the format of the report. `text` is the default.
- `--folder <path>` names the folder of the specifications. `docs/specs` is used when it is omitted.

```console
$ hscaffold spec gui screenshots
Screenshots: off, no graphical interface is declared in harness.yaml.
```

## The group and its commands

`hscaffold spec gui` groups the three commands above. Run on its own, it lists them.

```console
$ hscaffold spec gui
Usage: hscaffold spec gui [OPTIONS] COMMAND [ARGS]...

  Draw the mock-ups of the graphical interfaces and take their screenshots.

Options:
  --help  Show this message and exit.

Commands:
  mockups      Draw the mock-up of every state of every screen.
  screenshots  Take the screenshot of every mock-up at each device and...
  check        Check that every screen state has a fresh mock-up and...
```

## Reverse engineering an existing application

[UC-F10-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-06-find-the-screens-of-an-existing-application.md),
[UC-F10-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-07-take-the-screenshots-of-an-existing-application.md)
and
[UC-F10-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md)
are specified as "(Proposed)". This release registers no command for them, so this chapter gives no command for them.
