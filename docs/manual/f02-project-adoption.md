# F2 Project adoption

Project adoption brings a project that already has code under the harness. `hscaffold adopt` scans the folder and names
what it finds: the languages, the package managers, the Git host, the continuous integration, the files of the AI
coding tools and the specifications, if there are any. It then reads the rules the project already has, from four
sources, and proposes them as rules, each with the file and line it came from. Nothing is installed until you have
confirmed the rules you want to keep.

The capability is specified in [F2 Project adoption](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f02-project-adoption/README.md).
Its use cases are linked from each section below.

## Scan an existing project

Run `hscaffold adopt` in the project's folder. The tool finds the project root, checks that the project is not already
managed, and scans the folder. Each finding is shown with its path, and each source that the later extraction reads is
listed. The scan changes nothing: the folder is the same before and after.

With `--scan-only`, the command stops after the scan, with exit code 0. A project that is already managed, that is, one
that holds a manifest of an earlier adoption or of `hscaffold init`, is reported as such, and nothing is changed.

See [UC-F2-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).

The sample project of the manual is already managed, so the scan reports that and changes nothing. Its output is the
same with `--scan-only`, which stops after the scan:

```console
$ hscaffold adopt --scan-only
[i] information Nothing to change. The project is already adopted.
[i] information This project is already managed. Run "hscaffold upgrade" to update it, or "hscaffold doctor" to check it.
```

The `--dry-run` option shows the files the installation would write and replace, and writes nothing. On the same managed
sample project it reports the same thing:

```console
$ hscaffold adopt --dry-run
[i] information Nothing to change. The project is already adopted.
[i] information This project is already managed. Run "hscaffold upgrade" to update it, or "hscaffold doctor" to check it.
```

The `--scan-only` option scans the project and writes nothing. The `--from` option takes `bmad` or `openspec`, and imports
a project specified with that tool into the specifications: it needs such a project, so it is not run in the manual. The
`--yes` option confirms the installation without a question. The `--dry-run` option shows the files the installation
would write and replace, and writes nothing. The `--help` option shows the options of the command and exits.

> **In a terminal:** the scan result is a list of findings, each with its path, and the sources to be read are marked
> with a coloured icon.

## Extract the rules the project already has

The adoption reads four sources, and proposes one rule for each instruction, enforced setting or check it finds:

- the instruction files of the AI coding tools (`CLAUDE.md`, `AGENTS.md` and similar), see
  [UC-F2-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md);
- the configuration of the linter and the formatter, see
  [UC-F2-03](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md);
- what the continuous integration, the hooks, the `CODEOWNERS` file and the branch protection enforce, see
  [UC-F2-04](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md);
- the conventions that the code follows without a written rule, which a read-only agent infers, see
  [UC-F2-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md).

Each proposed rule cites its file and line. The conventions inferred from the code are marked "(Proposed)", because the
tool does not know whether they are wanted.

> **In a terminal:** each proposed rule is shown with its source, and the inferred ones are marked as proposed.

## Review and confirm the proposed rules

You review the proposed rules, and confirm, edit or reject each one
([UC-F2-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md)).
The scan reports how many rules are confirmed and how many are waiting for review. Run `hscaffold adopt` in a terminal to
review them.

The `--yes` option of `hscaffold adopt` confirms the installation without a question. Use it only once the proposed
rules have been reviewed.

> **In a terminal:** the review shows each proposed rule with its source, and asks what to do with it.

## Install the harness beside what exists

Once the rules are confirmed, the harness is installed beside the files the project already has. Each file that the
installation would replace is backed up before it is replaced. The `--dry-run` option of `hscaffold adopt` shows the
files the installation would write and replace, and writes nothing, so use it first on a project you care about.

See [UC-F2-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md).

> **In a terminal:** the installation report lists each file with a coloured marker for written, replaced and backed up.

## Import a BMAD or OpenSpec project

A project specified with BMAD or OpenSpec can be imported into the specifications with the `--from` option, which takes
`bmad` or `openspec`. Every source identifier is kept as an alias. This import is part of the second version, as set by
[D46](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md).

See [UC-F2-08](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md).

> **In a terminal:** the import is shown with the files it reads, as the installation is.

## Carry the open tickets of another harness over

The `--tickets` option of `hscaffold adopt` moves the open tickets of another harness onto the engine, at the step each one reached. It runs alone, without the scan or the installation. It asks before it writes, and it backs up each file it changes first. Add `--dry-run` to see what would be carried over and write nothing.

See [UC-F2-10](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md).
