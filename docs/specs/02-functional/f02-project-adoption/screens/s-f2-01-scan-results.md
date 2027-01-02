🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F2-01 Scan results

# 🖥️ S-F2-01 Scan results

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet: `rules.adoption.inference.enabled`.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🧭 Purpose

Show what the scan found and what `hscaffold adopt` will read for rules, before anything is extracted or written, and say what leaves the machine if the inference runs.

## 📍 Entry points

`hscaffold adopt` (the first screen) and `hscaffold adopt --scan-only` (the only screen). Shown by [UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).

## 🖼️ Mock-up

```text
🔍 hscaffold adopt                                                    acme-api  [1/4 Scan]
------------------------------------------------------------------------------------------
Scanned /work/acme-api in 1.4 s. Nothing was written.

Languages            Python (uv), TypeScript (pnpm)
Git host             GitHub (origin: github.com/acme/acme-api)
CI                   .github/workflows/ci.yml, .github/workflows/release.yml
Hooks                .pre-commit-config.yaml
Code owners          .github/CODEOWNERS
AI tool files        CLAUDE.md, .cursor/rules/ (3 files), .claude/ (12 files)
Ticket harness       none known (hscaffold adopt --draft-profile harness to describe one)
Specifications       none
GUI                  yes, 1 web front end (screens: see F10 after adoption)

Will be read for rules
  ✅ ok   AI tool instructions     3 tools, 16 files
  ✅ ok   Linter and formatter     ruff, mypy, ESLint, Prettier, tsconfig
  ✅ ok   CI, hooks, owners        2 workflows, 1 hook file, 1 CODEOWNERS
  ⏭️ skip Branch protection        not read: no token (see "hscaffold credentials")
  ✅ ok   Inferred conventions     agent via Claude Code, read-only, sends code to that tool

Not read
  ⚠️ warn legacy/lint.cfg          found, no reader for this tool

💡 Next: continue to the extraction? [Y/n]
```

## 🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Continue to the extraction | Yes or no | Yes | Only in interactive mode; `--scan-only` never asks |
| Inference by an agent | Notice, with the tool named | On | Switched off by `rules.adoption.inference.enabled: false` |
| Ticket harness | Notice, with the profile that matched, or none known | None | Matched by the markers of the harness profiles ([E-F2-04](../data/e-f2-04-harness-profile.md)); the draft option is named only when none matches (Proposed) |

## 🕹️ Actions

- `Enter` or `y` continues to [UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- `n` or `Esc` ends the run with exit code 0 and writes nothing.
- `i` toggles the inference for this run.
- `q` quits.

## ♻️ States

- **Loading:** a progress bar per scanned source: `Scanning CI files [####------] 40%`.
- **Empty:** `Nothing found in /work/empty. Run "hscaffold init" to set up a new project.` Exit code non-zero.
- **Partial:** unread items are listed under "Not read", each with a reason and a `[!!]` mark.
- **Error:** `Cannot read /work/acme-api/CLAUDE.md: permission denied. Fix the right and run again.`
- **Done:** the screen above.

## ⌨️ Non-interactive mode

With no TTY or `--non-interactive` ([REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)), the same findings print as plain lines, nothing is asked, and `--scan-only` ends with exit code 0. A full run continues with the extraction, then waits at the review ([UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md)).

## 📟 Narrow terminals and plain output

Under 80 columns the two columns become one: the label above its value. With `NO_COLOR` or no TTY, marks stay text: `[ok]`, `[--]`, `[!!]`, and no colour is used ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)). In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

Status is carried by the marks `[ok]`, `[--]` and `[!!]` and by the words after them, never by colour alone. Each line reads as a sentence for a screen reader. No spinner is the only sign of progress.

## 🔗 Shown in

[UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md) (the notice on the inference), [FL-F2-01](../../../02-functional/f02-project-adoption/flows/fl-f2-01-adopt-an-existing-project.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [S-F2-02 Rule review](s-f2-02-rule-review.md)
