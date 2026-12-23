🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 📖 [T11 Documentation](../README.md) › 📌 [Requirements](README.md) › 📌 REQ-T11-03 User manual

# 📌 REQ-T11-03 User manual

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

Harness-Scaffold must have a user manual in `docs/manual/`, with one chapter for each functional capability and an install page for every channel, in which every command shown is run by a test and every command of `hscaffold --help` appears.

## 💭 Why

A tool with this many commands is unusable without a manual that is true. [U01](../../../01-users/personas/u01-team-lead.md), [U02](../../../01-users/personas/u02-developer.md) and [U04](../../../01-users/personas/u04-platform-engineer.md) look for what to type and what it prints. A manual chapter that shows output nobody checked goes out of date at the next release.

## ☑️ Acceptance criteria

1. Given the manual, when it is read, then it has one chapter for each of [F1 Project setup](../../../02-functional/f01-project-setup/README.md) to [F8 QA persona fleet](../../../02-functional/f08-qa-persona-fleet/README.md) (the P9 phase page), and one each for [F9 Team collaboration](../../../02-functional/f09-team-collaboration/README.md), [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md) and [F11 Requirements interview](../../../02-functional/f11-requirements-interview/README.md) (Proposed: the T11 page lists them as users), each with the commands to type and what they print.
2. Given the install page, when it is read, then it covers each channel of [D17](../../../06-decisions/distribution/d17-install-channels.md) (binary, PyPI, Homebrew, winget and Scoop, install scripts) with its command and the way to check the install, and the note on signing of [REQ-T10-06](../../../03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md).
3. Given a command written in a chapter, when the test of the manual runs, then it runs on the sample project and its output matches the page, with the volatile parts (times, paths) masked.
4. Given `hscaffold --help` and the help of each command, when the manual is checked, then every command and every option of the help appears in the manual.
5. Given a screen of a chapter, when it is shown, then it is the text a person sees, in the plain form of [REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), and the rich form is described.
6. Given a chapter, when it names a credential, then it points to the keyring and the environment variables of [T8 Credentials and safety](../../../03-technical/t08-credentials-and-safety/README.md) and shows no token.
7. Given the manual, when it is read, then it uses plain British English, no em dash, and each page links the specification page it comes from.
8. Given the manual, when a page is added, then the site navigation of [REQ-T11-02](../../../03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md) lists it.

## 📊 Measure

Commands of the manual that run in the test with a matching output: 100 %. Commands and options of `--help` missing from the manual: 0. Chapters: one for each capability named in criterion 1.

## 🚦 Priority

Must for the first version (phase P9 builds it).

## 🔗 Capabilities served

[T11 Documentation](../../../03-technical/t11-documentation/README.md) is the capability. It serves every functional capability, [F1 Project setup](../../../02-functional/f01-project-setup/README.md) to [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md).

## 🧪 Tests

- A test that extracts the fenced command blocks of `docs/manual/`, runs them on the sample project in a temporary folder, and compares outputs (T9.08).
- A test that compares the command tree of the Typer application with the manual.
- Run on the three systems, because outputs differ (paths, line endings).

## ❓ Open questions

None. Whether [F11 Requirements interview](../../../02-functional/f11-requirements-interview/README.md) gets a chapter is not stated by the T11 page; the criterion leaves it to the ticket (Proposed).

---

⬅️ [REQ-T11-02 Documentation site published at each release](req-t11-02-documentation-site-published-at-each-release.md) · ⬆️ [Up](README.md) · ➡️ [REQ-T11-04 Technical documentation](req-t11-04-technical-documentation.md)
