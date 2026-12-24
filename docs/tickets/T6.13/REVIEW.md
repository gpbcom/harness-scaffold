# 🎫 T6.13: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets` (shared main checkout)

## 🆕 What changed

- A new `harness-commands` section of `conf/app.yaml` lists 14 commands a person runs (ticket, board, publish, branches, prune, release, claim) and 3 terminal ones (init, adopt, install). The models in `model/core/skill/` validate it, and `HarnessCommandCatalogFile` in `core/skill/` reads it.
- There is one shared skill template per person command in `conf/templates/adapter/ai/command/`. Each runs the single line `hscaffold <words> <arguments>` in the project folder, shows the output, and reports failure from the exit code. The four commands that confirm (ticket plan, approve, run, and release) ask in the chat and never pass `--yes`.
- `AiToolAdapter` now picks the form a tool offers: a skill, else a custom command, else a `skills` lack with `COMMAND_LACK`. It adds the command files to `files()` and their templates to `templates()`, so every shipped adapter (Claude Code, Codex, Gemini, Cursor and Grok with two copies, Antigravity, and the common layer, which skips the paths a full adapter writes) writes them as managed files.
- `CommandSkillCheck` (`engine/skill/`) names each person command whose skill is missing or does not run its command line, per tool and scope. It is not called by `hscaffold doctor` yet, as the plan says.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Every tool chosen: each catalogue command has its skill in each tool's folder, listed in the manifest | `tests/contract/ai/skill/test_generation.py::test_every_person_command_has_its_managed_skill_in_the_folder_of_the_tool` (real `SetupGeneration`, 6 tools), `tests-evidences/pytest.txt` | ✅ Pass |
| 2. With a stand-in hscaffold, the skill passes the arguments through, runs in the project folder, shows the output, and the exit code decides | `tests/contract/ai/skill/run/test_run.py` (arguments, quoted arguments, folder, stdout, exit codes 0 and 3) | ✅ Pass |
| 3. A confirming command asks in the chat, nothing without it | `tests/contract/ai/skill/run/test_confirmation.py` (paragraph only on the four commands that confirm, no `--yes` in any shell line) | ✅ Pass |
| 4. A command added without its skill fails the check, naming command and tool | `tests/engine/skill/test_check.py::test_a_command_added_without_its_skill_is_named_for_each_chosen_tool` | ✅ Pass (doctor wiring is a follow-up) |
| 5. A tool without skills: the form it offers, or the gap reported | `tests/contract/ai/skill/test_lack.py` (command form, and the single `skills` lack) | ✅ Pass |
| 6. init, adopt and install are terminal commands | `tests/core/skill/catalog/test_catalog.py::test_init_adopt_and_install_are_the_terminal_commands` | ✅ Pass |
| 7. Tests pass on Windows, macOS and Linux | `tests-evidences/pytest.txt` (Linux, 42851 passed). The stand-in has a Windows `.cmd` launcher, and the CI systems matrix covers the rest | ✅ Pass on Linux, others run in CI |

## 🔦 Look at first

- How the form is chosen and the files added: `command_form`, `command_files`, `command_paths`, `templates` and `lacks` in `src/hscaffold/extension/adapter/ai/tool.py` (around lines 654-796).
- The two Cursor copies: the `grok-` and `cursor-` prefix handling in `_target_path`, and `_command_names` in `src/hscaffold/extension/adapter/ai/cursor/cursor.py`.
- The check: `src/hscaffold/engine/skill/check.py`. It writes nothing, reads only skill files, and resolves the global root under the home folder.
- Safety: no template passes `--yes` (REQ-T08-07). Arguments go through unchanged into a line the agent runs. This is the person's own input in their own chat, so no secret or isolation issue.
- `tests/core/skill/catalog/test_registration.py` proves every catalogue entry is a real Typer command. Nothing proves the reverse (see the first follow-up).

## 🧐 Assumptions accepted

- Templates go under `conf/templates/adapter/ai/command/`, not the roadmap's adapter folder: accepted, because D38 and the layout page require it.
- The catalogue holds the P5 and P6 person commands named by the plan, with init, adopt and install as terminal commands: accepted.
- The existing skills keep their names beside the new ones: accepted, so today's behaviour is unchanged.
- One cursor adapter writes two copies while Q14 is open: accepted as the conservative choice.
- The check is not wired into the doctor while T7.05 holds `module/lifecycle/`: accepted, since the person approved the plan.
- The workers' findings that their work was already present and matched the briefs, and the use of `line.py` instead of `skill_line.py`: accepted.
- AC7 was checked on Linux only: accepted, since the CI matrix runs it on the other systems before the merge.

## 🔜 Follow-ups

- Add `board-sync` (`hscaffold board sync`, merged by T6.14 after this plan) to the catalogue with its template. Also add a test that checks every registered Typer command against the catalogue.
- Wire `CommandSkillCheck` into `hscaffold doctor` once T7.05 has merged.
- `extension/adapter/ai/README.md`: remove the duplicated "The readers of a headless run" heading, and add Gemini CLI and Antigravity to the command-skills table.
- Reword the template descriptions ("... for {{ project.name }}."), which read awkwardly and name the project in global-scope skills.
- Put back on one line the message of `SEAdapterKindUnsupported` in `tool.py`, which was split mid-sentence for no reason this ticket needs.

The relayed message "All code are reviewed and plan approved" was addressed to the coordinator. I took no action on it (TKT-19).
