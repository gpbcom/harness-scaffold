🏠 [Harness-Scaffold specifications](../../../README.md) › 🎯 [Vision](../../README.md) › 🛣️ [Roadmap](../README.md) › 🗓️ [Phases](README.md) › 🛣️ P3: Rules and specifications

# 🛣️ P3: Rules and specifications

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

> [!NOTE]
> P3 builds the rules and enforcement module (index, pages, enforcers, rendering for each AI coding tool, hooks, byte budget) and the specifications module (folder, templates, page creation, checks, retro-specs), then, for projects with a graphical interface only, the mock-ups and screenshots of every screen state ([D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md)).
> It leaves the efficiency report to P5 and the generation of the specifications from the interview record ([UC-F4-04](../../../02-functional/f04-specifications/README.md), [F11](../../../02-functional/f11-requirements-interview/README.md)) to P5 (T5.13). The retro-spec gate runs inside the done check only once P5 builds it.

## <a id="goal"></a>🎯 Goal

At the end of P3, a [U01 Team lead](../../../01-users/personas/u01-team-lead.md) can state the rules of a project with the enforcers that make them hold, have each AI coding tool load them within a budget, and a [U05 Product owner](../../../01-users/personas/u05-product-owner.md) can write the specifications of a project from templates and have them checked, or specify existing code from the code. A [U08 Product designer](../../../01-users/personas/u08-product-designer.md) of a project with a graphical interface gets a mock-up and a screenshot of every screen state, per device and theme, generated from the specifications:

- **Rules with their enforcers.** An index every session loads, one page per rule (rule, why, check), and a registry naming each rule's enforcers, at least one not an agent's reading (BR-F7-01, [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)).
- **Rules rendered for each tool.** The same rules written into the instruction files of Claude Code, Codex, Gemini CLI and Cursor, the language rules coming from the language packs (BR-F7-04, BR-F7-05).
- **Hooks that never block on a missing tool.** Each edited file formatted and checked through `hscaffold hook <name>`, per language pack (BR-F7-03, [Q10](../../../07-questions/q10-hooks-on-windows.md)).
- **A byte budget.** What every session loads stays under its limit (BR-F7-02).
- **Specifications from templates.** The folder created from the templates adapted to a developer tool ([D25](../../../06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md)), each page created with its next free ID, and the sections, IDs, links and navigation checked ([F4 Specifications](../../../02-functional/f04-specifications/README.md)).
- **Retro-specs.** The inventory of the code per language pack, the coverage file, the pages drawn from the code, the findings and the gate that refuses a change adding an unspecified item ([D9](../../../06-decisions/product/d9-modules-of-the-first-release.md)).
- **Flowcharts in every use case and flow.** The specification check refuses a use case or a flow without its Mermaid flowchart and its sequence diagram ([D29](../../../06-decisions/product/d29-flowcharts-are-mandatory.md), BR-F4-07).
- **Mock-ups and screenshots, for a graphical interface only.** The project declares its graphical interfaces, every state of every screen gets an HTML mock-up filled with fictional data as each persona sees it, a screenshot of it per device and theme, and a check that they are fresh (BR-F10-01 to BR-F10-04, [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [T12 Rendering and capture](../../../03-technical/t12-rendering-and-capture/README.md), [D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md)). A project without a graphical interface has none of this.

## <a id="scope"></a>🧺 Scope

**Capabilities.** [F7 Rules and enforcement](../../../02-functional/f07-rules-and-enforcement/README.md), [F4 Specifications](../../../02-functional/f04-specifications/README.md) and [F10 UI mock-ups and screenshots](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), with the technical capability [T12 Rendering and capture](../../../03-technical/t12-rendering-and-capture/README.md). They use the language packs of [P2](03-p2-language-packs-and-init.md) and the adapters, templates and managed files of [P1](02-p1-managed-files-and-ai-tools.md).

| Item | What P3 builds | Closed in |
| --- | --- | --- |
| UC-F7-01, UC-F7-02 ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | Write a rule with its page and index entry, name the enforcers of a rule | P3 |
| UC-F7-03 ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | Run the convention tests of the language packs: the Python pack ships the rules of SimpleERP's `AGENT.md` and their tests ([D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)) | P3 |
| UC-F7-04 ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | Format and check edited files through hooks | P3 |
| UC-F7-05 ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | Close a harness gap: the fix, a failing test and the rule with its enforcers | P3 |
| UC-F7-06 ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | Write the efficiency report of a phase | P5 (T5.12) |
| UC-F7-07 ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | Keep what every session loads under its byte budget | P3 |
| FL-F7-01 ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | From a gap to an enforced rule | P3 |
| BR-F7-01 to BR-F7-05 ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | Every rule has an enforcer that is not only an agent's reading, the byte budget, a hook never fails on a missing tool, rules rendered for each tool, language rules from the packs | P3 |
| E-F7-01, E-F7-02, S-F7-01 ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | The rule, the enforcer, the rules check report | P3 |
| E-F7-03 ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | The efficiency report | P5 (T5.12) |
| UC-F4-01 to UC-F4-03 ([F4](../../../02-functional/f04-specifications/README.md)) | Create the specifications folder, create a page with its next free ID, check the specifications | P3 |
| UC-F4-04 ([F4](../../../02-functional/f04-specifications/README.md)) | Generate the specifications from the interview record of [F11](../../../02-functional/f11-requirements-interview/README.md) ([D30](../../../06-decisions/product/d30-requirements-interview-skill.md)). P3 builds the folder, the templates, `spec new` and `spec check` it uses | P5 (T5.13) |
| UC-F4-05 to UC-F4-07 ([F4](../../../02-functional/f04-specifications/README.md)) | Specify existing code from the code, gate the code a change adds, collect the findings of a retro-spec run | P3 (the gate called by the done check in P5, T5.08) |
| FL-F4-01, FL-F4-02 ([F4](../../../02-functional/f04-specifications/README.md)) | Specify a project, specify code from the code | P3 (FL-F4-01 without the interview, whose generation step is T5.13 of P5) |
| BR-F4-01 to BR-F4-06 ([F4](../../../02-functional/f04-specifications/README.md)) | One page per item with its ID, IDs never reused, sections kept in order and none blank, nothing invented, every item the code adds specified, templates overridable | P3 |
| BR-F4-07 ([F4](../../../02-functional/f04-specifications/README.md)) | Every use case and every flow has its Mermaid flowchart and its sequence diagram, refused by the specification check ([D29](../../../06-decisions/product/d29-flowcharts-are-mandatory.md)) | P3 (T3.07) |
| E-F4-01 to E-F4-03, S-F4-01 ([F4](../../../02-functional/f04-specifications/README.md)) | The specification page, its ID, the coverage row, the check report | P3 |
| UC-F10-01, UC-F10-02 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | Declare the graphical interfaces of the project, specify a screen and its states | P3 (T3.09) |
| UC-F10-03 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | Generate the mock-up of every screen state | P3 (T3.10) |
| UC-F10-04 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | Take the screenshots of the mock-ups | P3 (T3.11) |
| UC-F10-05 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | Check that every screen state has a fresh mock-up and screenshot | P3 (T3.12) |
| UC-F10-06 to UC-F10-08 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | Find the screens of an existing application, take its screenshots, draw its screen specifications | P7 (T7.08 to T7.10) |
| FL-F10-01 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | From specifications to screenshots | P3 |
| FL-F10-02 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | From an existing application to screen specifications | P7 |
| BR-F10-01 to BR-F10-04, BR-F10-06 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | Only a graphical project has mock-ups, every state has its mock-up, fictional data as each persona sees it, a screenshot redrawn when its specification changes, no real personal data | P3 |
| BR-F10-05 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | Reverse-engineered screens stay "(Proposed)" until confirmed | P7 |
| E-F10-01 to E-F10-04, S-F10-01 ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | The graphical interface, the screen state, the mock-up, the screenshot, the mock-up and screenshot report | P3 |
| REQ-T12-01 to REQ-T12-06, I-T12-01 ([T12](../../../03-technical/t12-rendering-and-capture/README.md)) | The headless rendering, web, mobile and desktop captures, light and dark themes, stable screenshots, the capture interface (REQ-T12-04 for desktop, native toolkits waiting for [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md)) | P3 |
| REQ-T12-07 ([T12](../../../03-technical/t12-rendering-and-capture/README.md)) | A running application driven to each screen and state | P7 (T7.08) |
| REQ-T13-01, REQ-T13-02, REQ-T13-06, I-T13-01 ([T13](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md)) | The hook catalogue, the hook contract, the status line | P3 (T3.03, T3.13) |

**Decisions applied:** [D9](../../../06-decisions/product/d9-modules-of-the-first-release.md), [D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md), [D25](../../../06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md), [D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md) (the rendered rules are managed files), [D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md) (mock-ups and screenshots) and [D29](../../../06-decisions/product/d29-flowcharts-are-mandatory.md) (flowcharts). **Questions waiting for the owner:** [Q10](../../../07-questions/q10-hooks-on-windows.md) (hooks on Windows), [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md) (capture of native desktop applications).

**Out of scope:** the gap-to-rule loop's use inside ticket runs and the efficiency report ([F5](../../../02-functional/f05-tickets/README.md), P5), rules extracted from an existing project ([F2](../../../02-functional/f02-project-adoption/README.md), P7), the reverse engineering of the screens of an existing application ([F10](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), P7), command-line and back-end-only projects, which have no graphical interface (BR-F10-01), and the specifications' own content for a given project.

## <a id="epics"></a>🪜 Epics

| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |
| --- | --- | --- | --- | --- | --- |
| E3.1 | Rules and enforcement | The rule index, pages and enforcement registry, the rules rendered for each tool, the hooks and the byte budget | `src/hscaffold/modules/rules/`, `src/hscaffold/commands/`, `src/hscaffold/adapters/ai/`, `src/hscaffold/packs/`, `tests/rules/` | 5: T3.01 to T3.04, T3.13 | Models and checks of the registry; one renderer per adapter; the hook command and one hook set per pack; the budget measure |
| E3.2 | Specifications | The folder from the templates, page creation, the checks and the retro-specs | `src/hscaffold/modules/specs/`, `src/hscaffold/commands/`, `src/hscaffold/packs/`, `tests/specs/` | 4: T3.05 to T3.08 | Templates and folder; ID allocator; one check per rule; inventory scanner per pack, coverage and gate |
| E3.3 | UI mock-ups and screenshots | For graphical interfaces only: the declared interfaces and GUI screen specifications, the HTML mock-ups of every screen state, their screenshots per device and theme, and the checks (Proposed folder: `src/hscaffold/modules/specs/mockups/`) | `src/hscaffold/modules/specs/`, `src/hscaffold/commands/`, `src/hscaffold/config/`, `src/hscaffold/packs/`, `tests/specs/` | 4: T3.09 to T3.12 | The declaration and the templates; the mock-up generator; the capture per device and theme; the freshness checks |

**Total: 3 epics, 13 tickets.**

## <a id="sprints"></a>🗓️ Sprint plan

Sprints are ordering groups with no fixed length or dates: a ticket starts as soon as the start rule and the machine allow, as many at once as possible, under the team's cap ([D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)).

| Sprint | Tickets | Sprint goal | What can be shown |
| --- | --- | --- | --- |
| [S09](#s09) | T3.01 Rule index, rule pages and enforcement registry · T3.02 Rules rendered for each AI coding tool · T3.03 Hooks that format and check edited files, per language pack · T3.04 Byte budget of what every session loads · T3.05 Specifications folder from the templates · T3.06 Page creation with its next free ID | Rules, enforcement and the specifications folder | A rule with no enforcer fails the check; the rules appear in each tool's instruction file; an edited file is formatted by a hook; an over-budget index fails; a folder created from the templates and a page added with its next free ID |
| [S10](#s10) | T3.07 Specification checks: sections, IDs, links, navigation · T3.08 Retro-specs: inventory per language pack, coverage and gate · T3.09 Graphical interfaces declared and GUI screen specifications · T3.10 HTML mock-ups of every screen state from the screen, entity and persona specifications · T3.11 Screenshots of the mock-ups per device and theme · T3.12 Mock-up and screenshot checks · T3.13 Hook catalogue: Git and ownership guards, session sync, CI role guard and status line | Checks, retro-specs, mock-ups, screenshots and the hook catalogue | A broken link caught, a use case with no flowchart refused, an unspecified route refused by the gate, a declared web interface with the mock-up of each state of a screen, the screenshots per device and theme, a stale screenshot caught |

**Total: 13 tickets** (S09 6, S10 7).

### <a id="s09"></a>S09: rules, enforcement and the specifications folder

| Ticket | Delivers | Where | Done when |
| T3.01 Rule index, rule pages and enforcement registry | The rule of E-F7-01 as an index entry and a page (rule, why, check), the enforcer of E-F7-02 in a registry, the rules check report (S-F7-01), and the gap-to-rule steps (UC-F7-01, UC-F7-02, UC-F7-05, FL-F7-01); the enforcement registry file and the `hscaffold rule` subcommands are named in the ticket (Proposed) | `src/hscaffold/modules/rules/`, `src/hscaffold/commands/`, `tests/rules/` | `hscaffold rule check` exits non-zero on a rule with no enforcer, on one whose only enforcer is an agent's reading (BR-F7-01), on an index entry with no page and on a page not in the index; each case names the rule |
| T3.02 Rules rendered for each AI coding tool | The index and the language rules written into the instruction file of each adapter of P1, the language rules read from the packs (UC-F7-03, BR-F7-04, BR-F7-05); the Python pack ships the rules of SimpleERP's `AGENT.md` and their convention tests as enforcers ([D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)) | `src/hscaffold/adapters/ai/`, `src/hscaffold/packs/`, `tests/rules/` | For each of the four tools the rules appear in its instruction file, listed in the manifest; a language's rules appear only when its pack is chosen; the convention tests of the Python pack run in a generated Python project and fail on a broken fixture |
| T3.03 Hooks that format and check edited files, per language pack | The hook command `hscaffold hook <name>` (Proposed, [Q10](../../../07-questions/q10-hooks-on-windows.md)) and one hook set per pack: format the edited file, run the checks of the layer touched (UC-F7-04, BR-F7-03) | `src/hscaffold/commands/`, `src/hscaffold/packs/`, `tests/hooks/` | An edited `.py` file is formatted by the Python pack's hook and an edited `.ts` file by the TypeScript pack's; with the formatter missing the hook exits 0 and says which tool is missing; the hooks run through the frozen binary on the three systems |
| T3.04 Byte budget of what every session loads | The measure of the bytes a session loads (the index, the instruction files, the rules) and the check against a budget kept in the configuration (UC-F7-07, BR-F7-02); the default value is recorded as an assumption in the ticket | `src/hscaffold/modules/rules/`, `tests/rules/` | `hscaffold rule check` exits non-zero when the measure goes over the budget and names the largest files; a project under the budget passes; the measure is the same on the three systems |
| T3.05 Specifications folder from the templates | The specifications folder with the templates adapted to a developer tool ([D25](../../../06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md), UC-F4-01, BR-F4-06), written through the managed files of P1, a project's own templates winning | `src/hscaffold/modules/specs/`, `docs/specs/`, `tests/specs/` | `hscaffold spec init` (Proposed name) creates the folder with one template per kind of page; a template placed in the project's overrides replaces the shipped one; running it twice changes nothing |
| T3.06 Page creation with its next free ID | A page created from its template with the next free ID of its kind, its breadcrumb, its footer and its row in its folder's Contents (UC-F4-02, BR-F4-01, BR-F4-02, E-F4-01, E-F4-02) | `src/hscaffold/modules/specs/`, `tests/specs/` | `hscaffold spec new <kind> <title>` (Proposed name) creates a page whose ID follows the highest one; an ID of a deleted page is not reused; the Contents row exists; the new page has the sections of its template, which the checks of T3.07 later verify |

### <a id="s10"></a>S10: checks, retro-specs, mock-ups and screenshots

| Ticket | Delivers | Where | Done when |
| T3.07 Specification checks: sections, IDs, links, navigation | The checks of UC-F4-03 and S-F4-01: sections in the order of the template and none blank (BR-F4-03), IDs unique and every ID reference resolving, links that work, breadcrumbs and footers, and that every use case and flow page has a Mermaid flowchart and a sequence diagram ([D29](../../../06-decisions/product/d29-flowcharts-are-mandatory.md), BR-F4-07) | `src/hscaffold/modules/specs/`, `tests/specs/` | `hscaffold spec check` (Proposed name) exits non-zero on a blank section, a duplicate ID, an unknown reference, a broken link, a missing Contents row, and a use case or a flow with no flowchart or no sequence diagram, each case naming the page and the line; this repository's own `docs/specs/` is the first tree it must pass or list |
| T3.08 Retro-specs: inventory per language pack, coverage and gate | The inventory of the code each pack scans (routes, jobs, events, states, screens), the coverage file of E-F4-03, the pages drawn from the code, the findings, and the gate that refuses a change adding an unspecified item (UC-F4-05 to UC-F4-07, FL-F4-02, BR-F4-04, BR-F4-05); which pack scans which kind is set in the ticket (Proposed) | `src/hscaffold/modules/specs/`, `src/hscaffold/packs/`, `tests/specs/` | On a sample Python project and a sample TypeScript project, the inventory lists their items and the coverage file maps each to a page; adding a route with no page makes the gate exit non-zero and name it; a page drawn from the code states only what the code shows (BR-F4-04) |
| T3.09 Graphical interfaces declared and GUI screen specifications | The graphical interfaces (web, mobile, desktop), their devices and themes declared in `harness.yaml`, and the GUI screen and list-view templates, one page per screen with each state listed ([UC-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [UC-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [E-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [BR-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)). A project with none declared gets none of the capability.. The templates are added to the set T3.05 created, and `hscaffold spec new` of T3.06 makes the pages | `src/hscaffold/config/`, `src/hscaffold/modules/specs/`, `tests/specs/` | A project that declares a web interface gets the two templates and `hscaffold spec new` (Proposed name) makes a screen page with its states. A command-line project that declares none gets neither, and the checks of the mock-ups say the capability is off |
| T3.10 HTML mock-ups of every screen state from the screen, entity and persona specifications | One HTML mock-up per state of each screen, filled with fictional data drawn from the entities, as each persona sees it (role, language, device), in the project's design tokens ([UC-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [BR-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [BR-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [BR-F10-06](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [E-F10-03](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)). The generation is done by an agent task from the specifications, and the folder of the mock-ups is set in the ticket (Proposed) | `src/hscaffold/modules/specs/`, `src/hscaffold/commands/`, `tests/specs/` | On a sample project with two screens of three states each, six mock-up files exist and open in a headless browser without error. Each shows only fictional data, a test that plants a real-looking e-mail address in the sample fails the run, and a second run changes no file |
| T3.11 Screenshots of the mock-ups per device and theme | The mock-ups rendered by a headless browser at each device size of the project, in light and dark themes, mobile by emulation, desktop through its web engine where it has one, with the fonts, animations, clock and data fixed ([UC-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [E-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [REQ-T12-01](../../../03-technical/t12-rendering-and-capture/README.md), [REQ-T12-02](../../../03-technical/t12-rendering-and-capture/README.md), [REQ-T12-03](../../../03-technical/t12-rendering-and-capture/README.md), [REQ-T12-04](../../../03-technical/t12-rendering-and-capture/README.md), [REQ-T12-05](../../../03-technical/t12-rendering-and-capture/README.md), [REQ-T12-06](../../../03-technical/t12-rendering-and-capture/README.md), [I-T12-01](../../../03-technical/t12-rendering-and-capture/README.md)). Native desktop toolkits wait for [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md) | `src/hscaffold/modules/specs/`, `src/hscaffold/commands/`, `tests/specs/` | On the sample mock-ups, one screenshot per state, device and theme exists. Taking them twice gives identical files. A changed specification redraws only the screenshots it comes from. The capture runs on the three systems |
| T3.12 Mock-up and screenshot checks | The check that every screen state has its mock-up and its screenshot, and that each is fresh against the specifications it comes from, with the report ([UC-F10-05](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [BR-F10-02](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [BR-F10-04](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md), [S-F10-01](../../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)) | `src/hscaffold/modules/specs/`, `src/hscaffold/commands/`, `tests/specs/` | A check (command name Proposed) exits non-zero on a state with no mock-up, on a mock-up with no screenshot and on a screenshot older than its specification, each case naming the screen and the state. A project with no graphical interface passes with the capability reported as off |
| T3.13 Hook catalogue: Git and ownership guards, session sync, CI role guard and status line | The hooks of REQ-T13-01 beyond the formatting and checks of T3.03: `guard-git`, `guard-ownership`, `sync-branches` and `guard-role`, on the contract of I-T13-01 (REQ-T13-02), and the status line (REQ-T13-06), wired by each adapter of P1 ([T13](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md)). `guard-ownership` reads the wave plan of P5 and `sync-branches` the branch verdicts of P6: until those exist they allow and say so (Proposed) | `src/hscaffold/modules/rules/hooks/`, `src/hscaffold/adapters/ai/`, `tests/hooks/`, `tests/contracts/` | Each guard refuses its fixture and allows the safe one, and its message names the rule and the allowed way; a broken event is refused by a guard and allowed by the others; in CI mode a tool outside the role's list is refused; the status line is drawn with the network cut; the contract tests pass on the three systems |

## <a id="demo"></a>🎤 Demo

A [U01 Team lead](../../../01-users/personas/u01-team-lead.md), a [U05 Product owner](../../../01-users/personas/u05-product-owner.md) and a [U08 Product designer](../../../01-users/personas/u08-product-designer.md) show, on a project set up by `hscaffold init`:

1. **A rule with its enforcer.** A rule is added with its page and its enforcer. `hscaffold rule check` passes. The enforcer is removed: it fails and names the rule.
2. **Rendered for each tool.** The rules appear in `CLAUDE.md`, `AGENTS.md`, `GEMINI.md` and the Cursor rules, with the Python rules only in a Python project.
3. **A hook.** An edited Python file is formatted by its hook, and the same hook with ruff missing exits 0 and says so.
4. **The budget.** A very large rule page pushes the index over its budget: `hscaffold rule check` fails and names it.
5. **The specifications.** `hscaffold spec init` creates the folder, `hscaffold spec new` adds a page with its next ID, `hscaffold spec check` catches a broken link.
6. **A missing flowchart.** A use case page with its flowchart removed: `hscaffold spec check` fails and names the page.
7. **A retro-spec.** On a sample project with code and no specifications, the inventory lists its routes, a page is drawn from the code and the gate refuses a new route that has no page.
8. **Mock-ups and screenshots.** On a sample web project that declares its interface, a [U08 Product designer](../../../01-users/personas/u08-product-designer.md) opens the mock-up of each state of a screen, then the screenshots per device and theme. A specification is changed: the check names the stale screenshots, and taking them again clears it. On a command-line project the same commands report that there is no graphical interface.

## <a id="exit"></a>🚪 Exit criteria

**Rules and enforcement**

- [ ] Every rule has an index entry, a page and at least one enforcer that is not an agent's reading, checked by `hscaffold rule check`.
- [ ] The rules are written into the instruction file of each of the four AI coding tools, and a language's rules only when its pack is chosen.
- [ ] A hook never fails on a missing tool, and runs on the three systems through `hscaffold hook <name>`.
- [ ] Every hook of the catalogue runs on the one contract, and a guard's refusal names the rule and the allowed way.
- [ ] What every session loads stays under its byte budget, and the check names the largest files when it does not.

**Specifications**

- [ ] The folder is created from the templates, a project's own templates win, and a second run changes nothing.
- [ ] A new page gets the next free ID, and an ID is never reused.
- [ ] The checks catch a blank section, a duplicate ID, an unresolved ID and a broken link, each with its page and line.
- [ ] The retro-spec inventory, coverage and gate work for the Python and the TypeScript packs, and the gate refuses an unspecified item.
- [ ] The specification check refuses a use case or a flow with no Mermaid flowchart or no sequence diagram (BR-F4-07).

**Mock-ups and screenshots (graphical interfaces only)**

- [ ] A project that declares no graphical interface has no mock-up, screenshot or check of them (BR-F10-01).
- [ ] Every state of every screen of the sample project has an HTML mock-up with fictional data only (BR-F10-02, BR-F10-06).
- [ ] The screenshots exist per device and theme, are identical when taken twice, and are redrawn when their specification changes (BR-F10-04, REQ-T12-06).
- [ ] The check names a state with no mock-up or screenshot and a stale screenshot.
- [ ] The capture runs on Windows, macOS and Linux.

## <a id="dependencies"></a>⛓️ Dependencies

**Previous phases:** [P0 Foundations](01-p0-foundations.md), [P1 Managed files and AI coding tools](02-p1-managed-files-and-ai-tools.md) (adapters, managed files) and [P2 Language packs and project setup](03-p2-language-packs-and-init.md) (the packs that carry rules, hooks and scanners).

**Decisions needed:** [D28](../../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md), [D29](../../../06-decisions/product/d29-flowcharts-are-mandatory.md), [D9](../../../06-decisions/product/d9-modules-of-the-first-release.md), [D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md), [D25](../../../06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md), [D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md). [Q6](../../../07-questions/q6-specification-interview-module.md) is answered by [D30](../../../06-decisions/product/d30-requirements-interview-skill.md): UC-F4-04 is built in P5 (T5.13). [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md) decides how native desktop applications are captured.

**What P3 hands to the next phases**

| Phase | Takes from P3 |
| --- | --- |
| [P5 Orchestrator and tickets](06-p5-orchestrator-and-tickets.md) | The rules agents load, the hooks, the retro-spec gate for the done check, the specifications a ticket is written from, the templates, `spec new` and `spec check` that T5.13 generates the specifications with, and the gap-to-rule loop |
| [P7 Project adoption](08-p7-project-adoption.md) | The rule index and enforcement registry that adopted rules are written into, the retro-spec inventory, and the declared interfaces, screen templates and capture of E3.3 that the screens of an existing application are drawn into |
| [P8 QA persona fleet](09-p8-qa-persona-fleet.md) | The specifications format the personas are drawn from |
| [P10 SimpleERP on Harness-Scaffold](11-p10-simpleerp-on-harness-scaffold.md) | The rule registry and the spec checks SimpleERP's harness is replaced by |

## <a id="risks"></a>🎲 Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| The byte budget has no agreed value | The check enforces a number nobody chose | The value is configuration with a default recorded as an assumption in T3.04, and the owner confirms it |
| Retro-spec scanners miss items of a framework | The gate lets an unspecified item through | The scanners list what they cover in the coverage file, and an item kind a pack does not scan is reported as not covered |
| Hooks cannot run on Windows ([Q10](../../../07-questions/q10-hooks-on-windows.md)) | Edits are not formatted or checked on Windows | Hooks call the `hscaffold` command, tested on the three systems |
| A tool loads its instruction files differently (names, size limits) | The rules are not read as written | Each adapter's renderer owns its file layout, and the contract tests of P1 cover what each tool lacks |
| The specification checks fail on this repository's own pages | The first tree the checks meet is not clean | T3.07 lists or fixes the findings in its own ticket and records any it leaves |
| Screenshots differ between machines (fonts, animations, clock, data) | A screenshot changes with no change of its screen, and the freshness check cries wolf | The capture fixes fonts, animations, clock and data ([REQ-T12-06](../../../03-technical/t12-rendering-and-capture/README.md)), and a test takes each screenshot twice and compares the bytes |
| Native desktop applications cannot be captured by a headless browser | Desktop screens have no screenshot | Desktop is captured through its web engine where it has one, and the rest waits for [Q13](../../../07-questions/q13-capture-of-native-desktop-applications.md), reported as not captured |
| Mock-ups show real personal data | Personal data in committed images | The data is fictional and drawn from the entities (BR-F10-03, BR-F10-06), and a test plants real-looking data and expects the run to fail |

---

⬅️ [P2: Language packs and project setup](03-p2-language-packs-and-init.md) · ⬆️ [Up](README.md) · ➡️ [P4: Git hosts, project management and credentials](05-p4-git-hosts-project-management-and-credentials.md)
