# F8 QA persona fleet

This chapter is written in P9 of the [roadmap](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md). Its capability is specified in [F8 QA persona fleet](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f08-qa-persona-fleet/README.md).

The QA persona fleet is for a QA lead who wants the product tested black-box, the way its users would use it. Agents play personas drawn from the product's own specifications, scripts give the verdicts, and a bug that a script reproduces is filed with the specification it contradicts and the command that replays it. The fleet never sees the code. The commands of this chapter are the `hscaffold qa` group: `personas`, `doctor` and `replay`.

Several of the steps of the fleet call an AI coding tool, the Git host or the network, and an isolated runner is needed before any run. The sandbox of this manual has none of them, so this chapter shows the `--help` of each command and describes what the command does.

## Draw the personas from the specifications

`hscaffold qa personas` draws one persona for each kind of user that the product's specifications describe. Each persona is a validated record that cites the specification items it uses. The specification is [UC-F8-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-01-draw-the-personas-from-the-specifications.md).

```console
$ hscaffold qa personas --help
Usage: hscaffold qa personas [OPTIONS]

  Draw the personas of the product from its specifications.

Options:
  --dry-run  Print the inventory and write nothing.
  --help     Show this message and exit.
```

> **In a terminal:** the text is printed in colour when the output is a terminal. Setting `NO_COLOR` to any value gives the plain form, with the same layout.

The only option is `--dry-run`. It prints the inventory of the personas and writes nothing. Without it, the command draws the personas as the specification describes. The command reads the project's `harness.yaml`.

## Check the isolation of the runner

`hscaffold qa doctor` checks the QA runner before any run: the egress allowlist, the spec canary and the container runtime. Each check is printed as passed or failed. The specification is [UC-F8-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-03-run-the-fleet-against-a-test-environment.md), and the runs are refused without these checks, as [BR-F8-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f08-qa-persona-fleet/business-rules/br-f8-04-the-fleet-runs-isolated.md) requires.

```console
$ hscaffold qa doctor --help
Usage: hscaffold qa doctor [OPTIONS]

  Check the egress allowlist, the spec canary and the container runtime of the
  QA runner.

Options:
  --allowlist <path>  Egress allowlist file to check. The shipped allowlist
                      when omitted.
  --help              Show this message and exit.
```

The only option is `--allowlist <path>`, the egress allowlist file to check. The shipped allowlist is checked when it is left out. Its result depends on the machine it runs on, so this chapter shows only its `--help`.

## Replay a reported bug

`hscaffold qa replay` replays a reported bug once. It takes either the fingerprint of the bug or the item that filed it on the project-management tool, never both. The stored script runs again against a restored environment, and the script alone decides the result. No agent takes part in the replay. The specification is [UC-F8-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-06-replay-a-reported-bug.md).

```console
$ hscaffold qa replay --help
Usage: hscaffold qa replay [OPTIONS] [fingerprint]

  Replay a reported bug from its fingerprint or its filed item.

Arguments:
  fingerprint <str>  Fingerprint of the reported bug. Give it or --item, not
                     both.

Options:
  --item <str>    Item of the project tool that filed the bug. Give it or a
                  fingerprint, not both.
  --target <str>  Test environment told to the script.
  --build <str>   Name of the build replayed against.
  --local         Run the script on this machine, outside the isolated runner.
                  Needed for now.
  --help          Show this message and exit.
```

The options of `hscaffold qa replay` are:

- `--item <str>` is the item of the project tool that filed the bug. Give it, or a fingerprint, not both.
- `--target <str>` is the test environment told to the script.
- `--build <str>` is the name of the build replayed against.
- `--local` runs the script on this machine, outside the isolated runner. It is needed for now.

Without a fingerprint and without `--item`, the command refuses the replay and says that it needs exactly one of them.

## Plan the scenarios, run the fleet and judge the results

The group holds three commands in this release. The steps that plan the scenarios of a release, run the fleet against a test environment, judge the results and report the bugs are specified in [UC-F8-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-02-plan-the-scenarios-of-a-release.md), [UC-F8-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-04-judge-the-results-deterministically.md) and [UC-F8-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f08-qa-persona-fleet/use-cases/uc-f8-05-report-bugs-and-usability-issues.md). Their commands are proposed and are not in the `hscaffold qa` group yet, so this chapter does not describe them as commands.

## Group overview

```console
$ hscaffold qa --help
Usage: hscaffold qa [OPTIONS] COMMAND [ARGS]...

  Run the QA persona fleet of this project.

Options:
  --help  Show this message and exit.

Commands:
  personas  Draw the personas of the product from its specifications.
  doctor    Check the egress allowlist, the spec canary and the container...
  replay    Replay a reported bug from its fingerprint or its filed item.
```
