🏠 [Harness-Scaffold specifications](../README.md) › 📏 [Non-functional requirements](README.md) › ♿ Accessibility

# ♿ Accessibility

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

1. **NFR-ACC-01.** Meaning must never be carried by colour alone: every status is a word or a symbol first (`ok`, `warn`, `fail`, `[x]`, `FAIL`), and colour only adds to it, so that the tool is safe for colour-blind people.
2. **NFR-ACC-02.** Without a terminal, or with `NO_COLOR`, the output must be plain text: no colour code, no cursor movement, no box drawing, no bar redrawn in place, and one line per step.
3. **NFR-ACC-03.** Screens must read well to a screen reader: lines in reading order, each step announced first ("Step n of 5" and its title), each problem followed by its fix, no animation or spinner as the only sign of progress.
4. **NFR-ACC-04.** Every interaction must work from the keyboard alone, on every terminal of the three systems, with a printed help line; a choice has a numbered form when there is no rich terminal.
5. **NFR-ACC-05.** Screens must fit narrow terminals: forms and tables reflow under 80 columns and the tool stays readable down to 40 columns; no screen is wider than 100 columns.
6. **NFR-ACC-06.** An error must say what happened and what to do, in a full sentence, and a question must have a default and a help text; non-interactive mode asks nothing.
7. **NFR-ACC-07.** The colours used must keep a contrast of at least 4.5 to 1 on dark and light terminal backgrounds (Proposed), and the documentation site and the screenshots must meet WCAG 2.2 level AA, with a text alternative for every image (Proposed).
8. **NFR-ACC-08.** The icons of the colourised terminal ([D32](../06-decisions/product/d32-colourised-terminal-with-icons.md)) must never carry a meaning alone: each goes with its word, so that a screen reader reads the word, and each becomes an ASCII marker where emoji cannot be shown ([REQ-T09-07](../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), Proposed). The icons of the documents the engine writes ([D53](../06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)) go with their words too ([REQ-T07-09](../03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)).

## 💭 Why

The tool's users are developers, and some of them are colour-blind, use a screen reader or a braille line, work over SSH on a narrow terminal, or read CI logs where there is no colour at all. A report that only says "red" fails them. The terminal screens of [F1](../02-functional/f01-project-setup/README.md) to [F6](../02-functional/f06-board-gitflow-and-release/README.md) each say how they behave without colour and in 80 columns, and [T9](../03-technical/t09-terminal-experience/README.md) fixes the kit ([REQ-T09-02](../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), [REQ-T09-03](../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T09-05](../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), [REQ-T09-06](../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md)). SimpleERP's own accessibility page asks for WCAG 2.2 AA for its screens, and the documentation site of [D18](../06-decisions/distribution/d18-mkdocs-material-site.md) is the one place of Harness-Scaffold that a browser renders.

## ☑️ Acceptance criteria

1. (NFR-ACC-01) Given any report, when it is read with all colour stripped, then each line still starts with its word or symbol and no meaning is lost ([S-F4-01](../02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md), [S-F3-02](../02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md), [S-F2-01](../02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md), [S-F6-01](../02-functional/f06-board-gitflow-and-release/screens/s-f6-01-board-in-the-terminal.md)).
2. (NFR-ACC-01) Given the selection of languages, when it prints, then a selected item is `[x]` or `(o)` and not only a colour ([S-F1-02](../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md)).
3. (NFR-ACC-02) Given the output piped to a file, when a command runs, then the file holds no escape code ([REQ-T09-03](../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T01-04](../03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)).
4. (NFR-ACC-02) Given `NO_COLOR=1`, when a progress bar would be drawn, then one line prints when a step starts and one when it ends, for example `step 4/8 Claude Code (project): done, 38 files, 0.6 s` ([S-F1-04](../02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md)).
5. (NFR-ACC-03) Given the setup wizard, when it moves to a new step, then it prints "Step n of 5" and the title before the question ([S-F1-02](../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md)).
6. (NFR-ACC-03) Given a doctor report, when it is read top to bottom, then each problem is followed by its fix on the next line, and no line is redrawn in place ([S-F3-02](../02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md), [S-F1-01](../02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md)).
7. (NFR-ACC-04) Given each interactive screen, when it is shown, then every action has a key and a printed help line, and the screen can be driven with the keyboard only ([S-F2-02](../02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md), [UC-F2-06](../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md)).
8. (NFR-ACC-04) Given a terminal with no rich support, when a choice is asked, then the choices are numbered lines, and the answer is a number or a name ([S-F1-02](../02-functional/f01-project-setup/screens/s-f1-02-wizard-step.md)).
9. (NFR-ACC-05) Given a terminal of 79 columns, when each screen prints, then it uses its narrow form with nothing cut ([REQ-T09-05](../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md), [S-F5-01](../02-functional/f05-tickets/screens/s-f5-01-progress-report.md)).
10. (NFR-ACC-05) Given a terminal of 40 columns, when the kit prints a prompt, a summary and a progress line, then each wraps without losing a word or a path ([P0](../00-vision/roadmap/phases/01-p0-foundations.md) acceptance of the terminal kit).
11. (NFR-ACC-06) Given a refused input, when the message is read, then it names the problem and the action to take ([REQ-T09-06](../03-technical/t09-terminal-experience/requirements/req-t09-06-errors-that-say-what-to-do.md), [REQ-T01-02](../03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)).
12. (NFR-ACC-06) Given a CI job with no terminal, when a command that has a question runs, then it asks nothing and uses its default or fails with the option to pass ([REQ-T09-02](../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md), [UC-F1-08](../02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md)).
13. (NFR-ACC-07) Given the built documentation site, when an automated accessibility check runs, then it reports no WCAG 2.2 AA failure, and every image has a text alternative (Proposed, [REQ-T11-02](../03-technical/t11-documentation/requirements/req-t11-02-documentation-site-published-at-each-release.md)).
14. (NFR-ACC-08) Given any screen with icons, when it is read by a screen reader or printed with `--plain`, then each icon is followed by its word or replaced by its ASCII marker and its word, and the line loses no meaning ([REQ-T09-07](../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md), Proposed).

## <a id="measure"></a>📊 Measure

Screens whose meaning depends on colour alone: 0. Escape codes in a piped output or a `NO_COLOR` run: 0. Screens with a narrow form, checked at 79 and 40 columns: all of them. Errors without an action: 0. Automated accessibility violations on the documentation site (Proposed): 0.

## 🚦 Priority

Must for NFR-ACC-01 to NFR-ACC-06 and NFR-ACC-08 (Proposed). Should for NFR-ACC-07 (Proposed).

## 🔗 Capabilities served

[F1](../02-functional/f01-project-setup/README.md), [F2](../02-functional/f02-project-adoption/README.md), [F3](../02-functional/f03-harness-lifecycle/README.md), [F4](../02-functional/f04-specifications/README.md), [F5](../02-functional/f05-tickets/README.md), [F6](../02-functional/f06-board-gitflow-and-release/README.md), [T9](../03-technical/t09-terminal-experience/README.md), [T11](../03-technical/t11-documentation/README.md).

## 🧪 Tests

Terminal-kit tests render every screen to a captured stream with a TTY, without a TTY, with `NO_COLOR` and at 79 and 40 columns, and fail on an escape code or a lost word, on the three systems ([REQ-T09-04](../03-technical/t09-terminal-experience/requirements/req-t09-04-every-terminal-of-windows-macos-and-linux.md)). A screen-reader pass is done by hand once per release on Windows (Narrator), macOS (VoiceOver) and Linux (Orca) with the wizard (Proposed). The site check is an automated accessibility tool in the documentation job ([P9](../00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)).

## ❓ Open questions

None: the accessibility standard for the documentation site is a Proposed item of this page for the owner to confirm.

---

⬅️ [Privacy](privacy.md) · ⬆️ [Up](README.md) · ➡️ [Performance](performance.md)
