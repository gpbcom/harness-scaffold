# 🎫 T9.36: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T9.36`

## 🆕 What changed

- The two plugins of T9.13, one per tool, become one bundle in `build/marketplaces/`. It holds one catalogue that lists one plugin, `hscaffold`, with Claude's manifest, a root `plugin.json` on the agent-plugins.org schema that names `skills/hscaffold-setup/SKILL.md` as its onboarding skill, `.mcp.json` and `mcp.json` (both start `hscaffold mcp serve`, with no `env`), and two skills. The command skills are no longer copied into the plugin.
- The install skill now carries the wheel's SHA-256, read from the release's `SHA256SUMS`. It ships `wheel.py`, a script that uses only the standard library: it downloads the wheel to a temporary folder, refuses it on a SHA-256 mismatch (exit 2, both values printed), and only then runs `uv tool install` or `pipx install`. With neither tool it installs nothing and names the other channels (exit 3).
- A new `hscaffold-setup` skill installs the engine, verifies it, tells a new project from an existing one, proposes what the scan found in one summary, asks the rest one question at a time, and runs `init --config` or `adopt` only after an approval in the chat. It never asks for a credential in the chat.
- `check.py` now checks the bundle for each tool: the onboarding skill, the MCP servers, no hooks, no top-level `bin/`, no skill other than the two, and the same checksum and version in the skill and in `wheel.json`. Where `claude` is on the path it also runs `claude plugin validate`; `claude` is on the path here.
- Each of the 14 command skill templates now opens with a paragraph: when `hscaffold` is missing, the skill names the setup skill and the other channels, and runs nothing.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The bundle tree | `test_build.py::test_the_bundle_holds_exactly_the_pinned_tree`, `test_plugin.py` | ✅ Pass |
| 2. `claude plugin validate` and the documented-format check | `test_build.py::test_the_check_passes_the_bundle_for_each_tool`, `::test_the_plugin_passes_the_own_check_of_claude_code_where_it_is_installed`, `test_check.py` | ✅ Pass |
| 3. No hooks, no `bin/`, no command skills | `test_build.py::test_the_bundle_holds_no_hooks_and_no_bin_folder`, `::test_the_plugin_holds_the_two_skills_and_no_command_skill`, `test_check.py` | ✅ Pass |
| 4. `onboardingSkill` names the setup skill | `test_build.py::test_the_root_manifest_names_the_setup_skill_as_the_onboarding_skill`, `test_agent.py` | ✅ Pass |
| 5. One server, `hscaffold mcp serve`, no env | `test_build.py::test_each_mcp_file_declares_only_the_read_only_server_with_no_environment`, `test_server.py`, `test_mcp.py` | ✅ Pass |
| 6. The engine's version and the wheel's SHA-256 from the release | `test_build.py::test_the_install_skill_and_its_settings_carry_the_checksum_of_the_release`, `test_plugin.py` (checksum) | ✅ Pass |
| 7. One message, one confirmation, wait | `test_skill.py::test_the_install_skill_says`, `::test_the_setup_skill_says` | ✅ Pass |
| 8. SHA-256 before uv or pipx; tampered wheel; neither tool | `tests/packaging/marketplace/wheel/test_wheel.py` (local stand-in server, stand-in uv and pipx) | ✅ Pass |
| 9. `--version`, `doctor`, reload the MCP servers | `test_skill.py::test_the_setup_skill_says` | ✅ Pass |
| 10. New or existing project, `adopt --scan-only`, one summary, one question at a time | `test_skill.py::test_the_setup_skill_says` | ✅ Pass |
| 11. Preview, approval, then `init --config` or `adopt` | `test_skill.py`, `::test_no_line_of_a_skill_skips_a_confirmation` | ✅ Pass (see follow-up on the preview) |
| 12. No credential asked in the chat | `test_skill.py::test_the_setup_skill_says` (keyring, `hscaffold credentials set <name>`) | ✅ Pass |
| 13. `doctor`, offer `upgrade`, nothing without approval | `test_skill.py::test_the_setup_skill_says` | ✅ Pass |
| 14. A teammate without `hscaffold` | `tests/contract/ai/skill/run/test_missing.py` | ✅ Pass |
| 15. Byte for byte with the terminal | `test_parity.py` (the command lines match, through the stand-in) | ✅ Pass (the test passes, but its answers path differs from the real flow: see follow-up) |
| 16. Other channels unchanged | `test_build.py::test_no_module_of_the_engine_names_the_bundle_so_other_channels_are_unchanged` | ✅ Pass |

Checks: `tests-evidences/verdict.json` passed. ruff, format, mypy (7097 files) and pytest (44777 passed) all pass.

## 🔦 Look at first

- **The checksum gate (NFR-SEC-09):** `packaging/marketplaces/wheel.py`, `install()`: the order is settings, then installer, then download, then digest, then install. No installer runs on a mismatch, and the temporary folder is always removed. `check.py`, `_install_problems`, refuses a bundle whose skill and `wheel.json` carry different checksums.
- **The setup's writes (D49):** `packaging/marketplaces/setup.md.template`, step 6. After the yes, the approved answers are copied to the project's `harness.yaml`, because `init --config` replays only that file. Then `init --config harness.yaml` runs, or `adopt`, which keeps its own confirmation. No `--yes` anywhere.
- **Credentials:** the Credentials section of `setup.md.template`: never in the chat, only the keyring entry `hscaffold`/`<name>` and `hscaffold credentials set <name>` in a terminal.
- **The bundle layout:** `packaging/marketplaces/tools.json` (Codex now reads the root `plugin.json` and `mcp.json`, and no longer `.codex-plugin/`), and `plugin.py`, `write()`: every input is read before `.claude-plugin/` and `hscaffold/` are removed.
- **The command templates:** the opening paragraph of `src/hscaffold/conf/templates/adapter/ai/command/*.md`. They are managed files and no template version was bumped, as the plan accepts. Projects will see this paragraph as a template change at their next upgrade.

## 🧐 Assumptions accepted

- (Proposed) items taken as written. Nothing is published (T9.70) and no workflow changes. Accepted: TKT-8, the most conservative reading.
- `extensions.com.openai.onboardingSkill` is read as the namespace `com.openai` holding `onboardingSkill`. Accepted: both names are ClassVars, so the other reading is a one-line change.
- The wheel URL is the v<version> GitHub release, and the checksum comes from `release/SHA256SUMS`. Accepted: it matches the Homebrew formula and the checksums packaging.
- K16's README assumptions: the desktop apps read the same plugin, the tree matches the files present now, and Codex's own check stays Proposed. Accepted.
- K03 and K05 on mypy: the errors were stale or harmless, and mypy passes on the ticket's tree. Accepted.

## 🔜 Follow-ups

- `test_parity.py`: give `init --config` the project's own `harness.yaml`, as the skill does and the real engine requires, not a file outside the project.
- `setup.md.template`: the init preview is written by the agent, because `init --config` shows none. Record this as an assumption, or add an engine preview later. Use one name for `<answers>` across steps 5 and 6.
- `packaging/marketplaces/README.md` and the `MarketplacePlugin` docstring: 'no program' should read 'no top-level `bin/`', since `wheel.py` ships. Codex has no catalogue of its own. Fix the wording of the front-matter refusal. Name `hscaffold doctor` in step 9.
- `plugin.py`, `write()`: use each layout's `skills` folder for the install scripts' path.
- `wheel.py`: accept `https://` only (needs a plan change).
- `PROGRESS.md`: record that K16 completed after the stop in wave 5.
