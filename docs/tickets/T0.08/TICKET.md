# 🎫 T0.08: Logging and error messages

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T0.08](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02) in [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Phase:** [🛣️ P0: Foundations](../../specs/00-vision/roadmap/phases/01-p0-foundations.md)
- **Sprint:** [S02](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02), no fixed dates (sprints are ordering groups): The engine's core
- **Epic:** [E0.2 Engine core](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#epics): the package and its command, the `harness.yaml` model, the registry, the logging and the error messages

## 🔭 What it delivers

- The logging set-up: logs on stderr, at a level chosen by an environment variable, so that the stdout of a command is the same at every level, as [REQ-T01-04](../../specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) states.
- The `SE` exception bases and the message shape of the coding rules, as [REQ-T01-06](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md) states.
- Errors that say what to do: a cause and an action, one sentence per line, an exit code, as [REQ-T09-06](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md) states.
- No log line that holds a value typed by the user as a secret, as [REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md) states.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-04: Logs on stderr, a stable stdout for scripts](../../specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)
- [📌 REQ-T09-06: Errors that say what to do](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)
- [📌 REQ-T01-06: The engine's code follows the source project's AGENT.md](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)
- [📌 REQ-T08-03: No credential in a configuration file or a log](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T01-01: Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md): "Logs, progress and prompts go to stderr, at the level of `HSCAFFOLD_LOG_LEVEL`" and the exit codes 0, 1 and 2.
- [⚙️ T1 Engine core](../../specs/03-technical/t01-engine-core/README.md): the technical capability that holds REQ-T01-04 and REQ-T01-06.
- [⚙️ T9 Terminal experience](../../specs/03-technical/t09-terminal-experience/README.md): the capability that holds REQ-T09-06.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds the logging set-up and the error classes of a command line engine, and no front end.

## 📊 Budgets touched

- [🔒 Security](../../specs/05-non-functional/security.md#measure): NFR-SEC-02, no output holds a secret or a typed value, and a log that could quote one holds the exception type name only; secrets found in a DEBUG run: 0.

## ☑️ Acceptance criteria

1. **Given** the same command and input, **when** it runs at the log level `DEBUG` and then at `ERROR`, **then** its stdout is byte-for-byte the same and only stderr differs. ([REQ-T01-04](../../specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md))
2. **Given** no setting, **when** a command runs, **then** it logs `WARNING` and above to stderr. ([REQ-T01-04](../../specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md))
3. **Given** `HSCAFFOLD_LOG_LEVEL` (Proposed name) set to a level name, **when** a command runs, **then** the logs follow it, and an unknown name gives a warning and keeps `WARNING`. ([REQ-T01-04](../../specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md))
4. **Given** a failure the tool foresaw, **when** it is reported, **then** the command exits non-zero and the message on stderr holds a cause that names the file, key, tool or value involved and an action sentence, one sentence per line. ([REQ-T09-06](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md))
5. **Given** a failure, **when** the command ends, **then** the exit code is 1 for a failed run or check and 2 for a usage or configuration error, and stdout holds only what the command prints by design. ([REQ-T09-06](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), [I-T01-01](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md))
6. **Given** the engine's exception classes, **when** a catalogue test lists them, **then** each starts with `SE` and has a cause, an action and an exit code in its message, 100 % of the classes. ([REQ-T09-06](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), [REQ-T01-06](../../specs/03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md))
7. **Given** a secret typed as a value, **when** any level logs or an error is printed, **then** no line holds it, only field names and exception type names. ([REQ-T08-03](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md), [REQ-T01-04](../../specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md))

## 🚫 Out of scope

- The registry error that lists the installed names (REQ-T09-06 criterion 7), see [T0.07](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02).
- The `harness.yaml` model and its validation errors, see [T0.06](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s02).
- The rich and plain rendering of errors, the theme and the no-colour rules, see [T0.09](../../specs/00-vision/roadmap/phases/01-p0-foundations.md#s03).
- The credential store and the keyring, see [P4](../../specs/00-vision/roadmap/phases/05-p4-git-hosts-project-management-and-credentials.md).

## 🧐 Assumptions

- The roadmap row names no use case, business rule, entity or flow, so the acceptance criteria cite the technical requirements that state them.
- The name `HSCAFFOLD_LOG_LEVEL` and the exit code 130 and `--debug` option are Proposed in the specifications; the ticket keeps the name and leaves 130 and `--debug` out of the criteria.
- The "unexpected exception" one-line message (REQ-T09-06 criterion 5) is not in the roadmap row's "done when", so it is left out of the criteria.
- The "no colour code on stderr" rule (REQ-T01-04 criterion 6) belongs to the terminal kit of T0.09 and is left out.
- Pydantic or frozen dataclasses for any model follows the open question Q8; the ticket needs no model.
