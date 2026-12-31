# F9 Team collaboration

Several people work on one project with the harness at the same time, each on their own machine. The project names its
people and who approves what, a person claims a ticket so that everyone sees who works on it, and the shared
configuration changes only through a pull request. Each person keeps their own credentials and personal settings
(BR-F9-06). The capability is specified in
[F9 Team collaboration](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f09-team-collaboration/README.md).

The commands of this chapter are `whoami`, the `claim` group, the `credentials` group and the `company` group. A claim and `whoami` read the
verified account of the person on the Git host, and need the team section of `harness.yaml`, which the sample project
does not have, so the transcripts of `whoami` and of the claim commands show what they print for `--help`.

## Say who you are: whoami

`hscaffold whoami` shows who you are on the project: the verified account and the handle recorded for you. The option
`--set` records a handle as yours in your personal settings. On a host with accounts, the verified account decides, and
the handle only confirms it. Nothing is written except the personal settings, never `harness.yaml`, and no name or
account is printed in the log. The use case is
[UC-F9-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-02-join-a-project-already-on-the-harness.md),
and what counts as a verified account is set by [BR-F5-11](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md).

```console
$ hscaffold whoami --help
Usage: hscaffold whoami [OPTIONS]

  Show who you are on this project, the verified account and the handle, or
  set the handle.

Options:
  --set <str>  Handle to record as yours in the personal settings.
  --help       Show this message and exit.
```

> **In a terminal:** the command prints the person it found, and a host with no account asks once who you are. The
> colours of the terminal are used for the answer, and they go when `NO_COLOR` is set.

## Claim a ticket

`hscaffold claim take TICKETS` claims tickets for you, so that the claim is written on their board items and no one else
can plan or run them. A ticket that someone else holds is not taken unless the option `--take-over` is given, once you
have confirmed it. The use case is
[UC-F9-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-03-claim-a-ticket.md),
and one person holds a ticket at a time ([BR-F9-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-01-one-person-per-ticket-at-a-time.md)).

Take it with `hscaffold claim take T2.04`.

```console
$ hscaffold claim take --help
Usage: hscaffold claim take [OPTIONS] {tickets}...

  Claim tickets for yourself.

Arguments:
  tickets... <list[str]>  Tickets to claim, such as T2.04.  [required]

Options:
  --take-over  Take the ticket over from its holder, once the person confirms.
  --help       Show this message and exit.
```

> **In a terminal:** the colours of the terminal show each step of the claim, and they go when `NO_COLOR` is set.

## Hand a ticket over

`hscaffold claim handover TICKET --to HANDLE` hands a ticket you hold over to another person. The option `--to` names
the person who receives it, by their handle in `team.people`. The use case is
[UC-F9-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-06-hand-a-ticket-over-to-another-person.md).

Hand it to `ada` with `hscaffold claim handover T2.04 --to ada`.

```console
$ hscaffold claim handover --help
Usage: hscaffold claim handover [OPTIONS] {ticket}

  Hand a ticket you hold over to another person.

Arguments:
  ticket <str>  Ticket to hand over, such as T2.04.  [required]

Options:
  --to <str>  Handle of the person who receives the ticket.  [required]
  --help      Show this message and exit.
```

> **In a terminal:** the hand-over prints the new holder of the ticket, and the colours of the terminal show the step.

## Release a claim

`hscaffold claim release TICKET` releases a ticket you hold, so that another person can claim it. The command
`hscaffold claim idle` releases the claims left idle for too long: a claim with no activity for seven days is idle by
default (BR-F9-07, see
[the business rules](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-07-a-claim-left-idle-is-released-after-a-set-time.md)).

```console
$ hscaffold claim release --help
Usage: hscaffold claim release [OPTIONS] {ticket}

  Release a ticket you hold.

Arguments:
  ticket <str>  Ticket to release, such as T2.04.  [required]

Options:
  --help  Show this message and exit.
```

```console
$ hscaffold claim idle --help
Usage: hscaffold claim idle [OPTIONS]

  Release the claims left idle for too long.

Options:
  --help  Show this message and exit.
```

> **In a terminal:** each released claim is printed on its own line, and the colours of the terminal show them.

The group lists its four commands, as its help shows.

```console
$ hscaffold claim --help
Usage: hscaffold claim [OPTIONS] COMMAND [ARGS]...

  Claim tickets, hand them over, release them, or release the idle claims.

Options:
  --help  Show this message and exit.

Commands:
  take      Claim tickets for yourself.
  handover  Hand a ticket you hold over to another person.
  release   Release a ticket you hold.
  idle      Release the claims left idle for too long.
```

> **In a terminal:** the help is the same plain text, and the status lines use the colours of the terminal, unless
> `NO_COLOR` is set.

## Keep your credentials

Each person keeps their own credentials, and the shared configuration never holds one. `hscaffold credentials set NAME`
asks for the token of a tool, with no echo, and stores it in the keyring of the system, so it is never an option or an
argument. `hscaffold credentials show NAME` prints the token masked, with where it came from.
`hscaffold credentials remove NAME` removes it from the keyring, and running it twice does nothing the second time. The
name is the tool, such as `github` or `jira`. An environment variable overrides the keyring, which is how a CI job
supplies a token: the variable of a tool is `HSCAFFOLD_GITHUB_TOKEN` for GitHub. The security rules are in
[T8 Credentials and safety](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t08-credentials-and-safety/README.md).

```console
$ hscaffold credentials --help
Usage: hscaffold credentials [OPTIONS] COMMAND [ARGS]...

  Store, show and remove the tokens of the tools, in the keyring of the
  system.

Options:
  --help  Show this message and exit.

Commands:
  set     Ask for a token, with no echo, and store it in the keyring.
  show    Show a token masked, with its source and its variable.
  remove  Remove a token from the keyring.
```

> **In a terminal:** the prompt of `set` hides what you type, and the colours of the terminal show the lines of `show`
> and `remove`.

```console
$ hscaffold credentials set --help
Usage: hscaffold credentials set [OPTIONS] {name}

  Ask for a token, with no echo, and store it in the keyring.

Arguments:
  name <bitbucket|github|gitlab|jira|linear|notion|shortcut|trello|trello-key>
                                  Name of the credential.  [required]

Options:
  --help  Show this message and exit.
```

```console
$ hscaffold credentials show --help
Usage: hscaffold credentials show [OPTIONS] {name}

  Show a token masked, with its source and its variable.

Arguments:
  name <bitbucket|github|gitlab|jira|linear|notion|shortcut|trello|trello-key>
                                  Name of the credential.  [required]

Options:
  --help  Show this message and exit.
```

```console
$ hscaffold credentials remove --help
Usage: hscaffold credentials remove [OPTIONS] {name}

  Remove a token from the keyring.

Arguments:
  name <bitbucket|github|gitlab|jira|linear|notion|shortcut|trello|trello-key>
                                  Name of the credential.  [required]

Options:
  --help  Show this message and exit.
```

> **In a terminal:** `show` prints the masked token on one line, and `remove` prints whether a token was there to remove.

## Work from several machines

Each person runs tickets from their own clone, and the start rule reads the open tickets and pull requests of every
person, not only one checkout (UC-F9-04 in the
[use cases](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-04-run-tickets-from-several-machines-at-once.md)).
The people and their roles are named in the project, as [UC-F9-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f09-team-collaboration/use-cases/uc-f9-01-name-the-people-of-the-project-and-their-roles.md)
sets out.

## Follow the company configuration

A project can extend a company configuration that the company keeps in its own repository, and its locked keys then
apply to the project. `hscaffold company update` shows the newer version of that configuration: it lists the change of
every resolved key and of every rendered file, and it writes nothing until you confirm. The change then reaches the
project through a pull request, as [BR-F9-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)
says. The option `--rollback` goes back to the previous pin of the configuration instead. The requirement is
[REQ-T01-13](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t01-engine-core/requirements/req-t01-13-a-company-level-by-source.md),
whose criterion 6 sets the rollback.

`hscaffold doctor` reports a newer company version when the company repository holds a newer signed tag whose engine
range fits, and it never fails for it. The update is then taken with `hscaffold company update`, and the person
confirms each change before it is written.

```console
$ hscaffold company --help
Usage: hscaffold company [OPTIONS] COMMAND [ARGS]...

  Manage the company configuration that harness.yaml extends.

Options:
  --help  Show this message and exit.

Commands:
  update  Show the newer company configuration and take it once you confirm.
```

```console
$ hscaffold company update --help
Usage: hscaffold company update [OPTIONS]

  Show the newer company configuration and take it once you confirm.

Options:
  --rollback  Go back to the previous pin of the company configuration.
  --help      Show this message and exit.
```

> **In a terminal:** the changes are printed one per line, and the colours of the terminal show what would be written.
> The colours go when `NO_COLOR` is set.
