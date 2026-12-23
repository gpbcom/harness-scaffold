🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🖥️ [T9 Terminal experience](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T09-06 Errors that say what to do

# 📌 REQ-T09-06 Errors that say what to do

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must report every error with its cause and the action that fixes it, in plain words, on standard error, with an exit code that tells a script what kind of failure it was, and no stack trace unless the person asks for one.

## 💭 Why

A person who reads "permission denied" with no file name cannot act on it. The screens already show the shape: `Cannot write .claude/settings.json: permission denied.` then `Fix the permission, then run `hscaffold init` again: finished steps are skipped.` ([S-F1-04](../../../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md)), and "Git was not found. Install Git, then run `hscaffold init` again." ([S-F1-01](../../../02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md)). The install scripts use the same shape ([REQ-T10-05](../../../03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md)). The coding rules of [REQ-T01-06](../../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md) give each message a field, a value and a rule.

## ☑️ Acceptance criteria

1. Given a failure the tool foresaw, when it is reported, then the message holds a cause that names the file, the key, the tool or the value involved, and an action sentence that says what to do next.
2. Given a message of several sentences, when it is printed, then it is one sentence per line and ends with a full stop.
3. Given a failure, when it is reported, then the exit code is `1` for a failed run or check, `2` for a usage or configuration error (a bad option, an invalid `harness.yaml`, no terminal where one is needed), and `130` for Ctrl+C (Proposed numbers, from the screens of F1).
4. Given an error, when it is printed, then it goes to standard error, standard output keeps its stable lines ([REQ-T01-04](../../../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)), and in rich mode it is shown in the colour and layout of the theme, in plain mode as text only ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)).
5. Given an unexpected exception, when it ends the command, then the person sees one line that says the tool failed unexpectedly, the log file or the option that shows the details, and where to report it; the stack trace is printed only at the log level `DEBUG` or with `--debug` (Proposed).
6. Given an error that quotes a value the person typed, when it is printed, then it quotes the value of a field, never a secret, and for an exception whose text could hold one it prints the type of the exception only ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).
7. Given a name that is not in the registry, when it is reported, then the message names it and lists the installed ones ([REQ-T01-05](../../../03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
8. Given the same failure, when it happens in rich and in plain mode, then the cause, the action and the exit code are the same.

## 📊 Measure

A catalogue test lists every error class of the engine and checks that each has a cause and an action in its message and an exit code: 100 % of the classes. A review of each new error message is part of its ticket.

## 🚦 Priority

Must: the first phase builds the error base classes and the message shape (T0.08).

## 🔗 Capabilities served

[T9 Terminal experience](../../../03-technical/t09-terminal-experience/README.md) is the capability. It is used by every capability, and by [T10 Distribution](../../../03-technical/t10-distribution/README.md) (install scripts) and [T1 Engine core](../../../03-technical/t01-engine-core/README.md) (error classes).

## 🧪 Tests

- A convention test over the exception classes: each raises with a message that has a cause and an action sentence.
- Command tests that cause each foreseen failure (missing Git, unwritable file, invalid key, unknown pack, no terminal) and assert message, stream and exit code.
- A test that plants a secret in a typed value and expects it neither in the message nor in the log.

## ❓ Open questions

None.

---

⬅️ [REQ-T09-05 Narrow terminals](req-t09-05-narrow-terminals.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T09-07 Colours and icons in every output](req-t09-07-colours-and-icons-in-every-output.md)
