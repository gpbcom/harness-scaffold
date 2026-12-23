🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🧰 [F1 Project setup](../README.md) › 🖥️ [Terminal screens](README.md) › 🖥️ S-F1-02 Wizard step

# 🖥️ S-F1-02 Wizard step

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md).

## 🧭 Purpose

One screen, one question: it lets the person choose each answer of the wizard, with its default and its help. The same screen serves every step: project name, languages, Git host, project-management tool, AI coding tools and scope, and modules.

## 📍 Entry points

The steps of [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md) to [UC-F1-05](../../../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md), in this order, after [S-F1-01](../../../02-functional/f01-project-setup/screens/s-f1-01-welcome-and-machine-check.md).

## 🖼️ Mock-up

The languages step, a multiple choice:

```text
 🧰 Step 2 of 5   Languages
 ----------------------------------------------------------------------------------
 Which languages does the project use?

   [x] Python        uv, ruff, mypy, pytest
   [ ] TypeScript    pnpm, Vite, ESLint, Prettier, Vitest, Playwright
   [ ] (more packs: none installed)

   ℹ️ Help: each language adds its skeleton, its rules and its checks.
            Space selects, Enter confirms, ? shows more help.
   ⚠️ Warning: pnpm was not found, needed only if you choose TypeScript.

 Space select   Enter confirm   b back   ? help   Ctrl+C cancel
```

The toolchain of each chosen pack, a single choice asked right after the languages, once per pack that declares more than one toolchain ([D39](../../../06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md), tools Proposed):

```text
 🧰 Step 2 of 5   Languages · TypeScript toolchain
 ----------------------------------------------------------------------------------
 Which toolchain should the TypeScript pack use?

   (o) default   pnpm, Vite, ESLint, Prettier, Vitest, Playwright
   ( ) npm       npm, Vite, ESLint, Prettier, Vitest, Playwright
   ( ) jest      pnpm, Vite, ESLint, Prettier, Jest, Playwright

   ℹ️ Help: the toolchain gives the project its package manager, linters and test runners.
   ⚠️ Warning: pnpm was not found, needed only by default and jest.

 ↑↓ choose   Enter confirm   b back   ? help   Ctrl+C cancel
```

The AI coding tools step, with a scope question:

```text
 🧰 Step 4 of 5   AI coding tools
 ----------------------------------------------------------------------------------
 Which AI coding tools will you use?

   [x] Claude Code   project or global      found: claude 2.0
   [x] Codex         project                found: codex 1.2
   [ ] Gemini CLI    project or global      not found
   [ ] Cursor        project                not found

 Claude Code scope:  (o) project, shared with the team   ( ) global, for every project of mine
   Specifications, the rule index, hooks and CI always stay in the project.

 Space select   Enter confirm   b back   ? help   Ctrl+C cancel
```

The same step with an answer from the interview (Proposed):

```text
 🧰 Step 2 of 5   Languages                                     [from the interview]
 ----------------------------------------------------------------------------------
   Python, TypeScript   (answered in INTERVIEW.md)
   Keep it? [Y/n]   n changes the answer
```

## <a id="prompts-and-fields"></a>🏷️ Prompts and fields

| Prompt or field | Kind | Default | Rule |
| --- | --- | --- | --- |
| Project name | text | The folder's name | `project.name`, 1 to 100 characters, stripped |
| Project description | text | empty | `project.description`, at most 200 characters |
| Languages | multiple choice | Python | Packs of the registry ([UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md)) |
| Git host | single choice | GitHub | `git.host` ([UC-F1-03](../../../02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md)) |
| Branch names | text, two | `main`, `develop` | Valid, different ([UC-F1-03](../../../02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md)) |
| Project-management tool | single choice | Follows the host | `project-management.tool` |
| Site, project | text | empty | Only for a tool that needs them; never a token ([BR-F1-06](../../../02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)) |
| AI coding tools | multiple choice | Tools found on the path | `ai-tools` ([UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md)) |
| Scope, per tool | single choice | project | Only for tools that support both |
| Modules | multiple choice | tickets, specs, board, rules | `modules` ([UC-F1-05](../../../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md)) |

## 🕹️ Actions

- **Pre-filled step:** a step whose answer is already in `harness.yaml` shows the mark `[from the interview]`, and Enter keeps it. The interview may come before `init` (see [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)).

- **Up, Down:** move. **Space:** select or clear. **Enter:** confirm and go on. **b:** go back one step (Proposed). **?:** show the longer help. **Ctrl+C:** cancel, with nothing written.
- A typed answer is checked when Enter is pressed. A refusal prints the rule and keeps the cursor on the field.
- Every choice that has a key has the same name in `harness.yaml` ([BR-F1-02](../../../02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)).

## ♻️ States

- **Loading:** "Reading the installed packs and adapters..." for the registry, on one line.
- **Empty:** a list with no entry prints "No pack installed. Install one, then run `hscaffold init` again." and stops.
- **Error:** the line under the field, for example `Invalid branch name: "my branch". Use no spaces.`
- **Not available:** a choice whose adapter or module is not built is shown dimmed with `(not available yet)` and cannot be selected.
- **Done:** the answer is shown on the line "Step 2 of 5 Languages: Python" and the next step opens.

## ⌨️ Non-interactive mode

The screen is never shown with `--config`: each answer is read from its `harness.yaml` key ([E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)), and a missing key is an error with exit code 2 ([BR-F1-03](../../../02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [REQ-T09-02](../../../03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)).

## 📟 Narrow terminals and plain output

- Under 80 columns, the toolchain text goes to a second line under each name, and the key help line shortens to "Space, Enter, b, ?".
- With `NO_COLOR` or no terminal, the choices print as numbered lines and the answer is read as a number or a name. The checkbox is `[x]` and `[ ]` in text ([REQ-T09-03](../../../03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T09-05](../../../03-technical/t09-terminal-experience/requirements/req-t09-05-narrow-terminals.md)). In plain output every icon becomes its ASCII marker ([REQ-T09-07](../../../03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md)).

## ♿ Accessibility

- A selection is `[x]` or `(o)`, not a colour.
- A dimmed choice also carries the words `(not available yet)`.
- Each step announces "Step n of 5" and its title first, so a screen reader starts at the question.

## 🔗 Shown in

[UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [UC-F1-02](../../../02-functional/f01-project-setup/use-cases/uc-f1-02-choose-the-languages.md), [UC-F1-03](../../../02-functional/f01-project-setup/use-cases/uc-f1-03-choose-the-git-host-and-the-project-management-tool.md), [UC-F1-04](../../../02-functional/f01-project-setup/use-cases/uc-f1-04-choose-the-ai-coding-tools-and-their-scope.md), [UC-F1-05](../../../02-functional/f01-project-setup/use-cases/uc-f1-05-choose-the-modules.md), [FL-F1-01](../../../02-functional/f01-project-setup/flows/fl-f1-01-set-up-an-empty-project.md).

## ❓ Open questions

None.

---

⬅️ [S-F1-01 Welcome and machine check](s-f1-01-welcome-and-machine-check.md) · ⬆️ [Up](README.md) · ➡️ [S-F1-03 Summary](s-f1-03-summary.md)
