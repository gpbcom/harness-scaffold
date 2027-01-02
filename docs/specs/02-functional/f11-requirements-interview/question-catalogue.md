🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › 🎤 [F11 Requirements interview](README.md) › 📋 Question catalogue

# 🎤 Question catalogue

**Status:** ✅ specified

**Built:** ⬜ not yet: `git.branch-prefixes`, `git.ci`, `git.keep-branches`, `git.pull-request.labels`, `orchestrator.heavy-slots`, `orchestrator.tiers`, `project.documentation`, `project.layout`, `project.licence`, `qa.personas-dir`, `qa.scenarios-dir`, `qa.sink`, `qa.surfaces`, `qa.target.build`, `qa.target.url`, `release.cadence`, `release.first-version`, `release.groups`, `release.notes-dir`, `release.versioning`, `rules.efficiency.dir`, `specs.checks`, `specs.folder`, `specs.interview.record`, `specs.interview.topics`, `specs.templates`, `tickets.cost-limits.per-run`, `tickets.customer-issues`, `tickets.fix-rounds-max`, `tickets.folder`, `tickets.push-approval`.

## 📑 Summary

The question catalogue is every topic the requirements interview asks about, in two parts: the functional part
(`FT-nn`), which defines what the product does for whom, and the technical part (`TT-nn`), which defines how the
product is built, delivered and run and how its harness works. The technical part covers every technical topic
the project the engine was extracted from covers, as [the technical coverage](technical-coverage.md) proves topic by topic
([D30](../../06-decisions/product/d30-requirements-interview-skill.md),
[BR-F11-02](../../02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md)).

Each topic lists its questions, its proposed options with the recommended one first, when it is asked, the
`harness.yaml` key its answer sets, if any, and what the answer becomes in the specifications. The interview asks one
question at a time and writes each answer to the interview record, `INTERVIEW.md`
([E-F11-01](../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md)), from which the
specifications are generated
([UC-F4-04](../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md)).

Everything on this page is: the topic IDs, the topics, the questions, the options, the conditions and the
keys, until the owner confirms them. The catalogue's data model is
[E-F11-02](../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md).

## 🗂️ How the catalogue is organised

- **Two parts.** The functional part, `FT-01` to `FT-29`, holds what a product's specifications hold in the source project's
  format, for any product. The technical part, `TT-01` to `TT-76`, is grouped by area: languages and conventions, the
  harness and delivery, architecture, data, interfaces, security and privacy, AI, operations, quality attributes, and
  the front end. The functional part is asked first, because the technical answers depend on it (a graphical interface,
  places, payments, outside users).
- **Topic IDs.** `FT-nn` and `TT-nn`, two digits, never changed and never reused once released, as specification IDs are
  ([BR-F4-02](../../02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md)).
  Each topic has the anchor of its ID in lower case (`#tt-07`), which the record and the coverage link.
- **Questions and options.** One question at a time, each with its proposed options, the recommended one first, and
  the choice of an answer of the person's own
  ([BR-F11-04](../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)).
  A recommendation is a proposal: it stays one until the person chooses it
  ([BR-F11-03](../../02-functional/f11-requirements-interview/business-rules/br-f11-03-only-the-person-answers-a-proposal-stays-a-proposal-until-chosen.md)).
- **When a topic is asked.** Each topic carries one condition, or several joined by "and" or "or":

  | Condition | The topic is asked |
  | --- | --- |
  | `always` | Of every project |
  | `gui` | Only of a project with a web, mobile or desktop graphical interface ([D28](../../06-decisions/product/d28-gui-mock-ups-and-screenshots.md), [BR-F11-05](../../02-functional/f11-requirements-interview/business-rules/br-f11-05-graphical-interface-topics-are-asked-only-of-a-project-that-has-one.md)) |
  | `module:<name>` | Only when that module is on (`modules.tickets`, `modules.specs`, `modules.board`, `modules.rules`, `modules.qa`) |
  | `language:<pack>` | Only the questions and options a language pack adds, when the project uses that pack |
  | `answer:<topic>` | Only when an earlier answer opens it, for example maps only when the product records places |
  | `existing` | Only of an existing project ([UC-F11-07](../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md)), where it confirms what [F2 Project adoption](../../02-functional/f02-project-adoption/README.md) found |

- **What an answer sets.** A topic of the harness sets a key of `harness.yaml`
  ([E-F1-01](../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)), only under
  its top-level keys `project`, `languages`, `git`, `project-management`, `ai-tools`, `modules`, `team`, `gui`, `specs`,
  `rules`, `tickets`, `orchestrator`, `board`, `release` and `qa`, so that `hscaffold init` does not ask it again
  ([BR-F11-07](../../02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md)).
  A topic of the product sets no key: its answer lives only in the specifications.
- **What an answer becomes.** Each topic names the pages its answer is generated into:

  | Becomes | In the specifications |
  | --- | --- |
  | Vision page | A page of `00-vision/` (description, problem, objectives, positioning, business, roadmap, glossary) |
  | Persona | A persona page of `01-users/personas/` |
  | Capability | A functional capability `F<n>` or a technical capability `T<n>`, with its summary and scope |
  | Item | A use case, flow, business rule, entity or screen page of a capability |
  | Requirement | A requirement page of a technical capability |
  | Non-functional page | A page of `05-non-functional/` |
  | Decision | A decision page of `06-decisions/`, one per choice the person made |
  | Rule | A rule of the harness with its page and its enforcers ([F7](../../02-functional/f07-rules-and-enforcement/README.md)) |
  | Open question | A question page of `07-questions/`, for every topic or question left open |
  | Design page | A page of the technical documentation, for a design the decisions fix |

- **A topic left open or not applicable.** Every topic ends answered, left open, or not applicable with its reason
  ([BR-F11-01](../../02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)).
  A topic left open becomes an open question. A topic whose condition is false is marked not applicable by the
  interview itself, with the condition as its reason (`gui: the project has no graphical interface`). The person may mark
  any other topic not applicable, and must then give the reason in one sentence, which the record keeps and the
  specifications write under the capability's out of scope.

## ⚖️ How a language pack adds options

- A language pack ([I-T02-01](../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))
  ships a catalogue fragment, `interview.yaml` in its folder, that adds questions and options to topics of the
  catalogue, for example the toolchain variants of `TT-01`, the conventions of `TT-03` to `TT-09`, the frameworks of
  `TT-28` and `TT-73`, and the migration tools of `TT-35`.
- A fragment only adds: it names an existing topic by its ID, adds options after the catalogue's own, and may propose
  its pack's default as the recommended option for its own language. It never removes or renames a topic, a question
  or an option, and never adds a topic: a new topic comes with a new version of the catalogue, so that the coverage
  stays whole.
- The questions a pack adds carry the condition `language:<pack>`, and are asked once per pack when the project uses
  several ([Q7](../../07-questions/q7-several-language-packs-in-one-project.md)).
- A fragment that names a topic the catalogue does not hold is refused when the pack is loaded, with the pack, the
  file and the unknown ID.

## 🧩 Functional part

### <a id="ft-01"></a>FT-01 Product and vision

- **Asked:** always. **Sets:** `project.name`, `project.description`.
- **Becomes:** the vision page and the product description; a decision for the name.

| Question | Options, the recommended one first |
| --- | --- |
| What is the product's name? | The person's own answer, checked against existing products of the same name |
| What is the product, in one sentence, and its main promise? | The person's own answer, with a draft proposed from what they said |
| Who runs the product: its users themselves, a provider for them, or the publisher as a service? | Self-hosted by its users; run by a provider for several customers; hosted by the publisher; several of these |

### <a id="ft-02"></a>FT-02 Problem, targets and today's alternatives

- **Asked:** always. **Sets:** none.
- **Becomes:** the problem page of the vision.

| Question | Options, the recommended one first |
| --- | --- |
| Which problem does the product solve, and for whom? | The person's own answer |
| How do the targets solve it today? | Spreadsheets and documents; an existing product; several tools stitched together; nothing |
| What is the size of the targets? | Individuals; small teams; small and medium organisations; large organisations; several of these |

### <a id="ft-03"></a>FT-03 Objectives, measures and success criteria

- **Asked:** always. **Sets:** none.
- **Becomes:** the objectives and success criteria pages; each measurable target a requirement or a non-functional page.

| Question | Options, the recommended one first |
| --- | --- |
| What must the first version achieve? | Three to five measurable objectives; one main objective; the person's own list |
| How is each objective measured, and by when? | A number with its date; a pilot with real users before the release; a survey of users |

### <a id="ft-04"></a>FT-04 Positioning and benchmark

- **Asked:** always. **Sets:** none.
- **Becomes:** the positioning page and a benchmark page of the vision.

| Question | Options, the recommended one first |
| --- | --- |
| Which products does this one compete with? | A named list, benchmarked feature by feature; kinds of product only; none, an internal tool |
| What makes it different? | The person's own answer, from the benchmark's gaps |

### <a id="ft-05"></a>FT-05 Licence, business model and editions

- **Asked:** always. **Sets:** `project.licence`.
- **Becomes:** the licence and business model pages of the vision; a decision for each choice.

| Question | Options, the recommended one first |
| --- | --- |
| Which licence does the product carry? | Apache-2.0; MIT; a copyleft licence (GPL, AGPL); proprietary |
| How does it earn money, if it does? | Not at all; support and services; a hosted service; paid extensions; subscriptions |
| Is there more than one edition? | One edition; an open edition and a closed hosted one (open core); community and enterprise editions |
| How do outside contributors contribute? | A sign-off on each commit (DCO); a contributor licence agreement; no outside contributions |

### <a id="ft-06"></a>FT-06 Users, personas and roles

- **Asked:** always. **Sets:** none.
- **Becomes:** one persona page per kind of user; the ready-made roles page.

| Question | Options, the recommended one first |
| --- | --- |
| Which kinds of people use the product, inside and outside the organisation? | The person's own list, one persona each with goals, pains and skill level |
| Which outside people use it (customers, suppliers, partners)? | None; through a portal of their own; through the main application with limited rights |
| Which ready-made roles does it ship? | One role per persona; a few broad roles; roles defined by each customer only |

### <a id="ft-07"></a>FT-07 Example organisations and reference scenarios

- **Asked:** always. **Sets:** none.
- **Becomes:** the example organisations page; the seed data the tests use (`TT-71`).

| Question | Options, the recommended one first |
| --- | --- |
| Which example customers illustrate the product? | One per segment or sector, with fictional data; one typical customer; none |
| Are they used as the seeded data of the tests and mock-ups? | Yes, one seeded customer per example; no |

### <a id="ft-08"></a>FT-08 Capabilities and their scope

- **Asked:** always. **Sets:** none.
- **Becomes:** one functional capability page per capability, with its scope, personas and out of scope.

| Question | Options, the recommended one first |
| --- | --- |
| Which capabilities does the product hold? | The person's own list, grouped by what users do; a list proposed from the personas' goals |
| Which are core and which are optional modules or extensions? | All core; a core with optional modules; a core with plugins |
| Which capabilities does each persona use? | Drawn from the personas and confirmed by the person |

### <a id="ft-09"></a>FT-09 Use cases

- **Asked:** always. **Sets:** none.
- **Becomes:** one use case page per use case, with its flowchart and sequence diagram
  ([D29](../../06-decisions/product/d29-flowcharts-are-mandatory.md)).

| Question | Options, the recommended one first |
| --- | --- |
| What does each persona do in each capability? | A list proposed per capability, confirmed one by one |
| For each use case: its trigger, main flow, alternatives and errors? | Drafted from the answers, each error a step of its own |
| How is each one accepted? | Numbered Given, When, Then criteria |

### <a id="ft-10"></a>FT-10 Business rules

- **Asked:** always. **Sets:** none.
- **Becomes:** one business rule page per rule.

| Question | Options, the recommended one first |
| --- | --- |
| Which rules must the product always enforce? | The person's own list, each with its reason and its examples |
| May a customer change a rule, and within which limits? | Fixed; configurable within limits; configurable freely |

### <a id="ft-11"></a>FT-11 Entities, data and their states

- **Asked:** always. **Sets:** none.
- **Becomes:** one entity page per entity, with its fields, relations and states; a state diagram for each entity with
  states.

| Question | Options, the recommended one first |
| --- | --- |
| Which things does the product record? | A list drawn from the use cases, confirmed by the person |
| For each: its fields, relations and states? | Drafted from the use cases; the person's own answer |
| Does the product record people's personal data, places, money, files or health data? | One answer per kind; each yes opens its technical topic (`TT-52`, `TT-42`, `TT-69`, `TT-39`, `TT-50`) |

### <a id="ft-12"></a>FT-12 Flows across capabilities

- **Asked:** always. **Sets:** none.
- **Becomes:** one flow page per flow, with its flowchart and sequence diagram.

| Question | Options, the recommended one first |
| --- | --- |
| Which journeys cross several capabilities or several personas? | A list proposed from the use cases, for example from an order to its payment |
| For each: its steps and who acts at each? | Drafted from the use cases, confirmed by the person |

### <a id="ft-13"></a>FT-13 Permissions per capability

- **Asked:** always. **Sets:** none.
- **Becomes:** a permissions page per capability; its technical side is `TT-48`.

| Question | Options, the recommended one first |
| --- | --- |
| Who may see and do what, in each capability? | A table of roles against actions, proposed from the personas |
| Are some records visible only to their owner, team or site? | Yes, by record rules; no, rights by capability only |

### <a id="ft-14"></a>FT-14 Screens, views and journeys

- **Asked:** `gui`. **Sets:** none.
- **Becomes:** one screen page per screen with its states; the list views and the journeys of each persona.

| Question | Options, the recommended one first |
| --- | --- |
| Which screens does each use case need? | Drawn from the use cases, one screen with a variant per state |
| Which states does each screen have? | Empty, loading, filled, error and refused, plus the screen's own |
| Does each persona have a home or workspace? | Yes, built from their use cases; one home for everyone |
| How are lists shown? | One aggregated list view per kind of record, with filters, totals and bulk actions; simple tables |

### <a id="ft-15"></a>FT-15 Mock-ups, devices and themes

- **Asked:** `gui`. **Sets:** `gui.interfaces[]`, each with its `name`, `kind`, `devices[]` and `themes` (as [E-F10-01](../f10-ui-mock-ups-and-screenshots/data/e-f10-01-graphical-interface.md) defines them).
- **Becomes:** a decision; the mock-ups and screenshots of every screen state
  ([F10](../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)).

| Question | Options, the recommended one first |
| --- | --- |
| Which graphical interfaces does the product have? | Web; mobile; desktop; several of these |
| At which device sizes are screens drawn? | Desktop, tablet and phone; desktop only; phone only |
| Which themes? | Light and dark; light only |
| Where do mock-ups and screenshots live? | Beside the screen's page in the specifications, large images in Git LFS; in a design tool |

### <a id="ft-16"></a>FT-16 Visual identity and tone of voice

- **Asked:** always; the visual questions `gui`. **Sets:** none.
- **Becomes:** the visual identity pages (brand, logo, colours, typography, icons, imagery, motion) and the tone of
  voice page.

| Question | Options, the recommended one first |
| --- | --- |
| Which tone do texts take, and how are users addressed? | Plain and direct, formal address; friendly, informal address; the person's own |
| Does a logo exist? | Provided by the owner, a placeholder until then; to be designed |
| Which primary colour, typefaces and icon set? | Proposed from the brand, checked for contrast; the person's own |

### <a id="ft-17"></a>FT-17 Notifications

- **Asked:** always. **Sets:** none.
- **Becomes:** a notifications page per capability; its technical side is `TT-70`.

| Question | Options, the recommended one first |
| --- | --- |
| Which events does each persona need to hear about? | Drawn from the use cases, confirmed one by one |
| Through which channels? | In the product and by email; also push to phones; also chat tools |
| May a user choose what they receive? | Yes, per kind and channel; no |

### <a id="ft-18"></a>FT-18 Reports, dashboards and exports

- **Asked:** always. **Sets:** none.
- **Becomes:** a reports page per capability; its technical side is `TT-40`.

| Question | Options, the recommended one first |
| --- | --- |
| Which reports and dashboards does each persona need? | Drawn from the objectives and the use cases |
| In which formats are they exported? | Spreadsheet and PDF; spreadsheet only; none |

### <a id="ft-19"></a>FT-19 Integrations with outside systems

- **Asked:** always. **Sets:** none.
- **Becomes:** an integrations page per capability; its technical side is `TT-46`.

| Question | Options, the recommended one first |
| --- | --- |
| Which outside systems does the product read from or write to? | The person's own list, per capability |
| What flows between them, and who starts it? | Drafted per system, confirmed by the person |

### <a id="ft-20"></a>FT-20 AI features and their autonomy

- **Asked:** always. **Sets:** none.
- **Becomes:** an AI page per capability; decisions; its technical side is `TT-53` to `TT-56`.

| Question | Options, the recommended one first |
| --- | --- |
| Does the product use AI, and for what? | No AI; an assistant over the whole product; AI features in some capabilities |
| May the AI act, or only propose? | It proposes and a person confirms every write; it acts alone on some actions; it acts alone |
| Must the product work with the AI turned off? | Yes; no |

### <a id="ft-21"></a>FT-21 Onboarding and first use

- **Asked:** always. **Sets:** none.
- **Becomes:** a capability or use cases of onboarding; an objective for the time to first use.

| Question | Options, the recommended one first |
| --- | --- |
| How does a new customer or user start? | A guided first run with ready-made settings; an invitation by an administrator; self sign-up |
| How long may it take to be working? | Within a day; within a week; the person's own |

### <a id="ft-22"></a>FT-22 Markets, languages, currencies and countries

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; the localisation page; its technical side is `TT-69`.

| Question | Options, the recommended one first |
| --- | --- |
| In which countries is the product used first, and later? | One country first, then others; worldwide from the start |
| In which languages, at the first version? | English; English and the first market's language; the person's list |
| Which currencies? | One; several, with conversion; none |

### <a id="ft-23"></a>FT-23 Legal and regulatory obligations of the domain

- **Asked:** always. **Sets:** none.
- **Becomes:** a regulatory page per capability; non-functional pages for each body of law; rules by country (`TT-41`);
  open questions for an expert's review.

| Question | Options, the recommended one first |
| --- | --- |
| Which laws and standards govern the domain? | The person's own list, researched per country; none known, to be researched |
| Which records must be kept unchanged, and for how long? | Drawn from the law, per kind of record (`TT-37`, `TT-38`) |
| Does a lawyer or an expert review the specifications before the release? | Yes, a checklist of the items to review; no |
| Does the product give advice it must limit, such as legal, medical or financial advice? | No; yes, with the limits stated and a referral to a professional |

### <a id="ft-24"></a>FT-24 Sectors, segments and variants

- **Asked:** always. **Sets:** none.
- **Becomes:** one sector page per sector, with what it adds; packs of sector data (`TT-41`).

| Question | Options, the recommended one first |
| --- | --- |
| Does the product serve several sectors or segments that need different behaviour? | No, one segment; yes, a list |
| What does each add: capabilities, rules, data, screens? | Drafted per sector, confirmed by the person |
| How is a sector's variant delivered? | As data (a pack); as plugins; as configuration |

### <a id="ft-25"></a>FT-25 Roadmap, phases and first version

- **Asked:** always. **Sets:** none.
- **Becomes:** the roadmap and its phase pages, with their epics, sprints and tickets.

| Question | Options, the recommended one first |
| --- | --- |
| What is in the first version? | Every capability; a core set first; the person's own list |
| In which order are capabilities built? | The foundations first, then by dependency; by value to users; the person's own |
| Which pace and dates? | Open until the team is known; a date per phase |

### <a id="ft-26"></a>FT-26 Out of scope

- **Asked:** always. **Sets:** none.
- **Becomes:** the out of scope section of each capability and of the vision.

| Question | Options, the recommended one first |
| --- | --- |
| What will the product never do? | The person's own list, with a reason each |
| What is left to later versions? | The person's own list |

### <a id="ft-27"></a>FT-27 Glossary and naming

- **Asked:** always. **Sets:** none.
- **Becomes:** the glossary; a naming decision.

| Question | Options, the recommended one first |
| --- | --- |
| Which words of the domain need one meaning? | Drawn from the answers, confirmed term by term |
| Is one wording used for one thing everywhere, in screens, documents and specifications? | Yes; no |

### <a id="ft-28"></a>FT-28 Precedence, reviews and open points

- **Asked:** always. **Sets:** none.
- **Becomes:** a decision on precedence; the list of items waiting for the owner or an expert.

| Question | Options, the recommended one first |
| --- | --- |
| When two pages disagree, which wins? | Decisions, then business rules, then use cases, then the rest; the most recent page |
| Who confirms the proposals, and how are open points tracked? | The owner, with one question page per open point and a waiting list; each capability's owner |

### <a id="ft-29"></a>FT-29 What the existing product already does

- **Asked:** `existing`. **Sets:** none.
- **Becomes:** pages drawn from the code, unconfirmed until the owner confirms them (retro-specs,
  [UC-F4-05](../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md));
  screens drawn from the running application with a GUI
  ([UC-F10-08](../../02-functional/f10-ui-mock-ups-and-screenshots/use-cases/uc-f10-08-draw-the-screen-specifications-from-the-code-and-the-screenshots.md)).

| Question | Options, the recommended one first |
| --- | --- |
| Are the capabilities found in the code the right list? | Confirm the list; correct it |
| Is all of the existing code to be specified, or only what changes from now? | Everything, by retro-specs; only new and changed code |

## ⚙️ Technical part: languages, repository and conventions

### <a id="tt-01"></a>TT-01 Languages, toolchains and commands

- **Asked:** always; variants `language:<pack>`. **Sets:** `languages`.
- **Becomes:** a decision per language and toolchain; the skeleton and the commands of each pack
  ([D3](../../06-decisions/product/d3-language-packs.md),
  [D22](../../06-decisions/product/d22-one-default-toolchain-per-pack.md)).

| Question | Options, the recommended one first |
| --- | --- |
| Which languages does the project use? | The registered packs: Python, TypeScript; Go and Rust later; several of them ([Q7](../../07-questions/q7-several-language-packs-in-one-project.md)) |
| Which toolchain per language? | The pack's default (Python: uv, ruff, mypy, pytest; TypeScript: pnpm, Vite, ESLint, Prettier, Vitest, Playwright); a variant of the pack |
| Which language version? | The pack's current supported version; the person's own |
| Which commands must pass before a change is done? | The pack's install, format, lint, type check and test commands; a subset |

### <a id="tt-02"></a>TT-02 Repository layout and workspaces

- **Asked:** always. **Sets:** `project.layout`.
- **Becomes:** a decision; the repository layout design page; convention tests of the layout.

| Question | Options, the recommended one first |
| --- | --- |
| One repository or several? | One repository with the back end and the front end apart (mono-repo); one repository per deployable; one repository per part |
| One lock file per language for the whole repository? | Yes, one workspace per language; one per package |
| Where do shared code and shared contracts live? | A shared libraries folder with no business rules, and one contracts library; inside each service |
| Where do data packs, infrastructure and repository-level tests live? | Their own top-level folders; beside the code that uses them |
| Where do large binary files live? | Git LFS; outside the repository; in the repository |

### <a id="tt-03"></a>TT-03 Code shape and file layout

- **Asked:** always; options `language:<pack>`. **Sets:** `rules.packs`.
- **Becomes:** rules of the harness, each with its convention test ([F7](../../02-functional/f07-rules-and-enforcement/README.md)).

| Question | Options, the recommended one first |
| --- | --- |
| How many classes per file? | One, but for enums and grouped exceptions; free |
| How many source files per folder at most? | Five, then sub-folders by entity; ten; no limit |
| How are folders and files named? | One folder per entity, each file named after its entity or action, never its layer; by layer or kind |
| In which order are a class's members? | Constants, constructor, validators, then helper methods, then public methods, each with its banner, sync before async; free |
| What may sit at module level? | Nothing but the declarations a framework needs; free |
| Do classes of one layer that share a public method name share a base class? | Yes; no |

### <a id="tt-04"></a>TT-04 Typing, imports, naming, docstrings and prose

- **Asked:** always; options `language:<pack>`. **Sets:** `rules.packs`.
- **Becomes:** rules of the harness with their convention tests; the formatter's settings.

| Question | Options, the recommended one first |
| --- | --- |
| How strict is typing? | Every signature annotated, no catch-all type, one union notation; annotations where useful; none |
| How are imports written? | Absolute, at the top, grouped standard, third-party, first-party; the formatter's default |
| Which naming rules? | Acronyms in title case, units in names of durations and sizes, bounds named after their field, no secret in a field named `_key`; the language's common style |
| Which docstring style, and on what? | A Google-style docstring on every class and method, with its sections; on public items only |
| May code carry inline comments? | Almost none, reasons in the docstring; free |
| In which language and spelling are texts, and which line length and quotes? | Plain British English, no em dash, 120 characters, double quotes; American English; the formatter's defaults |

### <a id="tt-05"></a>TT-05 Errors, exceptions and messages

- **Asked:** always; options `language:<pack>`. **Sets:** `rules.packs`.
- **Becomes:** rules with their convention tests; a decision on the message standard.

| Question | Options, the recommended one first |
| --- | --- |
| How are exceptions named and grouped? | A project prefix, one base per model and one family per domain, grouped in one file each; free |
| Is the cause always kept, and the error logged before it is raised? | Yes; no |
| May code catch every exception? | Only where any failure must be reported rather than end the process; never; freely |
| How are messages written? | Full sentences ending with a full stop, one per line, a field error as "Invalid <field>: <value>. Must be ..."; free |
| How are errors shown to users? | One error message standard: what happened, why, what to do; free |

### <a id="tt-06"></a>TT-06 Logging in the code

- **Asked:** always; options `language:<pack>`. **Sets:** `rules.packs`.
- **Becomes:** rules with their convention tests; the logging configuration file of each service.

| Question | Options, the recommended one first |
| --- | --- |
| How does a class get its logger? | As its last constructor argument, a default one otherwise; a module-level logger |
| What must be logged, at which level? | Every function at each level that applies (debug for decisions, info for what was done, warning for a degraded result, error before raising), with exempt kinds; failures only |
| Are log arguments lazy? | Yes, never formatted strings; free |
| What must never be logged? | Secrets and typed values; personal data too |
| Where do logs go? | A coloured console and a rotating file; standard error only; a log service |

### <a id="tt-07"></a>TT-07 Data models, validation, catalogues and enums

- **Asked:** always; options `language:<pack>`. **Sets:** `rules.packs`.
- **Becomes:** rules with their convention tests; a design page of the models library.

| Question | Options, the recommended one first |
| --- | --- |
| Where are the shared models defined? | Once, in one models library organised by kind; in each package that uses them |
| How is a model validated? | Every field described and validated by its own validator raising its own exception, unknown keys refused; framework defaults |
| May data be written in the code? | No: it goes in catalogue files loaded and validated by a model; yes |
| How is a string that selects behaviour written? | An enumeration, one file per folder, branched on by pattern matching; plain strings |

### <a id="tt-08"></a>TT-08 Application shape: lifecycle, factories and entry points

- **Asked:** always; options `language:<pack>`. **Sets:** `rules.packs`.
- **Becomes:** rules with their convention tests; a design page.

| Question | Options, the recommended one first |
| --- | --- |
| Do runnable classes share one lifecycle? | Yes: initialise, run, close, the close safe after a failed start; no |
| Who builds runnable objects? | Factories in their layer; anyone |
| How does a service start? | An application factory served by the language's application server; a script of its own |
| May the product's packages have command lines? | No: a job runs beside the application, an operation is an endpoint, a check is a test, a CI step is a script; yes |

### <a id="tt-09"></a>TT-09 Tests: layout and style

- **Asked:** always; options `language:<pack>`. **Sets:** `rules.packs`.
- **Becomes:** rules with their convention tests.

| Question | Options, the recommended one first |
| --- | --- |
| Where do tests live, and how are they named? | A tests folder mirroring the sources, `test_<subject>` files, one test class per file, tests named as sentences; free |
| May tests use mocks? | Real things preferred, such as a local test server; mocks allowed |
| Is there a fixed set of tests for every model? | Yes: defaults, full construction, none becomes the default, bad values, unknown keys, round trip; no |
| How are tests run? | One file or one folder at a time, with a set number of workers; the whole suite |

## ⚙️ Technical part: the harness and delivery

### <a id="tt-10"></a>TT-10 Git host

- **Asked:** always. **Sets:** `git.host`.
- **Becomes:** a decision ([D5](../../06-decisions/product/d5-git-hosts-of-the-first-release.md)).

| Question | Options, the recommended one first |
| --- | --- |
| Where is the repository hosted? | GitHub; GitLab; Bitbucket; plain Git with no hosting features |
| Which repository, and is it public? | The person's own answer; private until the owner confirms |

### <a id="tt-11"></a>TT-11 Branches, merges and pull requests

- **Asked:** always. **Sets:** `git.main-branch`, `git.development-branch`, `git.branch-prefixes`,
  `git.automerge-label`, `git.keep-branches`, `git.pull-request.labels`.
- **Becomes:** decisions; rules with their hooks and host settings.

| Question | Options, the recommended one first |
| --- | --- |
| Which branching model? | GitFlow (feature, bugfix, release, hotfix branches, a development and a main branch); trunk-based; one main branch with short branches |
| Do the long-lived branches change only through pull requests? | Yes, protected on the host and refused by hooks; no |
| When is a pull request merged? | By itself once every check passes, labelled for it; by a person |
| How are branches kept current and removed? | Rebased onto the development branch while live, removed with a backup once merged; by hand |
| Which pull request template and commit trailers? | A template of what, why and how tested, with a sign-off; none |

### <a id="tt-12"></a>TT-12 CI/CD pipeline

- **Asked:** always. **Sets:** `git.ci`.
- **Becomes:** decisions; the pipeline of the host ([REQ-T03-06](../../03-technical/t03-git-host-adapters/requirements/req-t03-06-the-ci-pipeline-of-each-host.md)); the CI design page.

| Question | Options, the recommended one first |
| --- | --- |
| What runs on each change? | Only the checks of what the change touches, everything when shared code changes; everything every time |
| In which order? | Checks, then image builds, then end-to-end tests on the built images, then publishing, each step after the last passed; all at once |
| From which branches are artefacts published? | The development and main branches only, tagged with the commit; every branch |
| On which runners? | The host's runners; self-hosted runners in the project's own cluster; both |
| How are dependencies kept up to date? | A weekly update bot opening pull requests to the development branch, actions pinned by commit; by hand |

### <a id="tt-13"></a>TT-13 Environments and stages

- **Asked:** always. **Sets:** none.
- **Becomes:** a decision; the stages design page.

| Question | Options, the recommended one first |
| --- | --- |
| Which environments exist? | An ephemeral stage per change, a long-lived staging, production; staging and production; production only |
| How is a stage started? | From the commit's real images, with a smoke test, API and browser tests, every report kept; by hand |
| Are deployments recorded on the host? | Yes; no |

### <a id="tt-14"></a>TT-14 Project management and board

- **Asked:** `module:board`. **Sets:** `project-management.tool`, `project-management.site`,
  `project-management.project`, `project-management.columns`, `board`.
- **Becomes:** a decision ([D6](../../06-decisions/product/d6-project-management-tools-of-the-first-release.md));
  [F6](../../02-functional/f06-board-gitflow-and-release/README.md).

| Question | Options, the recommended one first |
| --- | --- |
| Which tool holds the roadmap? | GitHub Projects; Jira; GitLab issues and boards; none, the roadmap in files only |
| Which columns, and which of the tool's states do they map to? | Backlog, Ready, Planned, Running, In review, Done; the tool's own |
| What does the board hold? | One item per phase, epic and ticket; tickets only |

### <a id="tt-15"></a>TT-15 Customer issues and intake

- **Asked:** always. **Sets:** `tickets.customer-issues`.
- **Becomes:** decisions; the host's issue forms; rules.

| Question | Options, the recommended one first |
| --- | --- |
| How do users report a bug or ask for a feature? | Issue forms of the host, each with its label; email; a support tool |
| May an agent open an issue? | Yes, marked as waiting for a maintainer's approval and kept in the backlog until approved; no |
| Are requests triaged by an agent? | The agent only answers, and the workflow acts on its answer; by a person only |
| How are security vulnerabilities reported? | Privately, as the security policy says, never in a public issue; by email |

### <a id="tt-16"></a>TT-16 AI coding tools, scope and agent tiers

- **Asked:** always. **Sets:** `ai-tools`, `orchestrator.tiers`, `orchestrator.ci-roles`.
- **Becomes:** decisions ([D7](../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md),
  [D24](../../06-decisions/product/d24-project-or-global-scope.md)).

| Question | Options, the recommended one first |
| --- | --- |
| Which AI coding tools does the team use? | Claude Code; Codex; Gemini CLI; Cursor; several |
| Where is each tool's harness installed? | The project, versioned and shared; the user's global configuration |
| Which model and effort for each kind of agent? | The strongest model for the planner and the reviewer, a balanced one for the coding agents, a light one for documents and fixed commands; one model for all |
| In CI, which tools may each agent role use? | Each role's own list, never merging, deploying or approving; the same for all |
| Which commands may the tool run without asking, and which never? | The read-only harness commands allowed, the Git writes and the person-only actions denied; the tool's defaults ([T13](../../03-technical/t13-ai-tool-settings-and-hooks/README.md)) |
| Does the tool's status line show the branch, the tickets running and the board? | Yes; no |

### <a id="tt-17"></a>TT-17 Rules and enforcement

- **Asked:** `module:rules`. **Sets:** `rules.index-path`, `rules.pages-dir`, `rules.id-prefix`,
  `rules.statement-lines-max`, `rules.budget.index-bytes`, `rules.budget.session-bytes`, `rules.hooks.format`,
  `rules.hooks.check`, `rules.hooks.max-fix-rounds`.
- **Becomes:** the rule index and pages; the enforcement map ([F7](../../02-functional/f07-rules-and-enforcement/README.md)).

| Question | Options, the recommended one first |
| --- | --- |
| Where are the rules, and what does every session load? | A short index loaded by every session, a page per rule with its rule, reason and check; one long file |
| Must every rule name an enforcer other than an agent's reading? | Yes: a test, a script, a hook, a workflow or CI; no |
| Do hooks format and check each edited file? | Format each edited file and run the checks of the touched layers before hand-back, at most twice, a missing tool never a failure; format only; none |
| Do hooks guard Git and file ownership? | Yes, refusing forbidden Git commands and writes to another task's files; no |
| How is a gap found in the harness closed? | With the fix, a test that fails without it, and the rule with its enforcers; the fix only |

### <a id="tt-18"></a>TT-18 Tickets, plans and approvals

- **Asked:** `module:tickets`. **Sets:** `tickets.folder`, `tickets.push-approval`, `tickets.fix-rounds-max`.
- **Becomes:** rules; [F5](../../02-functional/f05-tickets/README.md).

| Question | Options, the recommended one first |
| --- | --- |
| What is a ticket? | A roadmap item with one folder of documents (ticket, plan, progress, explanation, implementation, review, evidence); an issue only |
| What may a ticket state? | Only what the specifications and the roadmap state, each linked by its ID; free |
| Who approves the plan and the push? | A person approves the plan before anything is built and reviews the code before the push; the plan only; nobody |
| What is done? | The checks passing on the change merged onto the development branch, the reviewer's approval, the documents written, browser tests for screens, one commit merged; the checks only |
| How does the review converge? | Findings blocking or follow-up, one full review then confirmations only; until no finding |
| How is a group of tickets planned and run? | Planned at once, approved once, run as fast as the start rule allows; one at a time |

### <a id="tt-19"></a>TT-19 Orchestration of agents

- **Asked:** `module:tickets`. **Sets:** `orchestrator.max-agents`, `orchestrator.report-interval-s`,
  `orchestrator.heavy-slots`, `orchestrator.max-cpu-percent`, `orchestrator.max-memory-percent`.
- **Becomes:** decisions; [T6](../../03-technical/t06-orchestrator/README.md).

| Question | Options, the recommended one first |
| --- | --- |
| How are a plan's tasks run? | In waves, tests first, a file owned by one task per wave, each worker in its own worktree handing off an uncommitted patch; one agent at a time |
| How many agents at once, and with which load limits? | 8 at most, with CPU and memory limits and one slot for heavy checks; the person's own |
| May an agent commit, merge, rebase or push? | No, only the tool's finish step commits once per ticket; yes |
| May several tickets run at once? | Yes, on separate files, when the start rule allows it; no |
| How often is progress reported? | Every 2 minutes, one line per agent with CPU and memory; at the end only |
| What happens to temporary files and worktrees? | Removed by every run, even a failed one, and by the next run after a killed one; kept |

### <a id="tt-20"></a>TT-20 Cost and efficiency of agent runs

- **Asked:** `module:tickets`. **Sets:** `tickets.cost-limits.per-run`, `rules.efficiency.dir`,
  `rules.efficiency.required-before-next-phase`.
- **Becomes:** decisions; [Q11](../../07-questions/q11-cost-limits-of-agent-runs.md) if left open.

| Question | Options, the recommended one first |
| --- | --- |
| Are timings, tokens and costs recorded for every run? | Yes, in the ticket's progress; no |
| Is there a cost limit per run? | Yes, a hard limit that stops the run; a warning only; none |
| Is an efficiency report written after each phase, before the next starts? | Yes; written but not required; no |

### <a id="tt-21"></a>TT-21 Team and approvers

- **Asked:** always. **Sets:** `team.approvers`.
- **Becomes:** decisions ([D27](../../06-decisions/product/d27-several-people-work-with-the-tool.md));
  [F9](../../02-functional/f09-team-collaboration/README.md).

| Question | Options, the recommended one first |
| --- | --- |
| How many people work on the project with the tool? | Several, each claiming the tickets they work on; one |
| Who approves plans, pushes and releases? | Named approvers; any member; the owner only |
| Which actions are reserved to a person? | Merging into the protected branches, releasing, removing an approval label; the person's own list |

### <a id="tt-22"></a>TT-22 Specifications

- **Asked:** `module:specs`. **Sets:** `specs.folder`, `specs.templates`, `specs.owners`, `specs.checks`,
  `specs.retro.gate`, `specs.retro.folder`, `specs.interview.topics`, `specs.interview.record`.
- **Becomes:** [F4](../../02-functional/f04-specifications/README.md); decisions.

| Question | Options, the recommended one first |
| --- | --- |
| In which format are the specifications? | One page per item with its ID, from templates, in SimpleERP's format; free documents |
| Where do they live? | `docs/specs/` in the repository; elsewhere |
| Which checks must pass? | Sections, IDs, links, navigation and a flowchart in every use case and flow; none |
| Is code written before its specification specified from the code, and does the done check refuse unspecified items? | Yes, retro-specs with the gate; retro-specs without the gate; no |
| Do the technical documents hold the target design not built yet, apart from what is built? | Yes, in a section of its own; no |

### <a id="tt-23"></a>TT-23 Release, versioning and changelog

- **Asked:** always. **Sets:** `release.first-version`, `release.groups`, `release.notes-dir`, `release.versioning`, `release.cadence`.
- **Becomes:** decisions; [F6](../../02-functional/f06-board-gitflow-and-release/README.md); the release design page.

| Question | Options, the recommended one first |
| --- | --- |
| Which version scheme? | Semantic versions; calendar versions |
| How often, and is there long-term support? | A release when ready; a monthly minor release with a yearly long-term-support version; the person's own |
| How does a release reach the main branch? | By itself: every suite run, changelog, release notes and test reports written on a release branch, merged, tagged and published; by hand |
| Are parts versioned apart (packs, plugins), each declaring the versions it works with? | Yes; no, one version for everything |
| Which upgrade paths are supported? | From any version of the last 12 months; from the previous release only |

### <a id="tt-24"></a>TT-24 Documentation and READMEs

- **Asked:** always. **Sets:** `project.documentation`.
- **Becomes:** decisions; rules; [T11](../../03-technical/t11-documentation/README.md) for the shapes.

| Question | Options, the recommended one first |
| --- | --- |
| Which folders get a README, and in which shape? | Every package and container folder, in the root README's shape, with a diagram and a code graph; the root only |
| Where are the technical documentation and the user manual? | Markdown in `docs/`, published as a site at each release; a wiki; none |
| Does a ticket update the README of each folder it changes? | Yes, checked; no |
| Does each ticket leave an explanation of how it works and why it was built so? | Yes, with working links to every file and line; no |

### <a id="tt-25"></a>TT-25 QA persona fleet

- **Asked:** `module:qa`. **Sets:** `qa.surfaces`, `qa.target.url`, `qa.target.build`, `qa.personas-dir`,
  `qa.scenarios-dir`, `qa.sink`.
- **Becomes:** [F8](../../02-functional/f08-qa-persona-fleet/README.md); decisions.

| Question | Options, the recommended one first |
| --- | --- |
| Is the product tested black-box by AI agents acting as its personas? | Yes, with deterministic verdicts; no |
| Through which surfaces? | Drawn from the interfaces: graphical, API, command line |
| Against which environment and build? | A test environment with its public address and build identifier; staging |

### <a id="tt-26"></a>TT-26 What the existing project already has

- **Asked:** `existing`. **Sets:** the keys of the topics it confirms.
- **Becomes:** the rules extracted by [F2](../../02-functional/f02-project-adoption/README.md), confirmed or refused;
  the answers of `TT-01` to `TT-25` it confirms.

| Question | Options, the recommended one first |
| --- | --- |
| Are the rules found in the AI tool instructions, linters, CI, hooks, code owners and branch protection right? | Confirm each; correct it; drop it |
| Are the conventions an agent inferred from the code rules of the project? | Confirm each proposal; refuse it |

## ⚙️ Technical part: architecture

### <a id="tt-27"></a>TT-27 Architecture style and services

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; the architecture design page.

| Question | Options, the recommended one first |
| --- | --- |
| Which architecture style? | A modular monolith; services cut by business domain, one image each; serverless functions |
| How do parts talk? | Synchronous HTTP for reads and commands, events for what happened; synchronous only; events only |
| May one service import another? | No: shared code in shared libraries, contracts in the contracts library, calls through the API; yes |
| Which reference sizes must the design serve? | The person's own, for example one customer, a provider's many customers, the hosted service |

### <a id="tt-28"></a>TT-28 Back-end stack and service layering

- **Asked:** always; options `language:<pack>`. **Sets:** none.
- **Becomes:** decisions; the back-end and service-layer design pages; rules with their tests.

| Question | Options, the recommended one first |
| --- | --- |
| Which back-end framework? | Per pack, for example FastAPI for Python; NestJS or Fastify for TypeScript; none, no back end |
| Which layers does a service hold? | API, service and storage, each calling only the one below; free |
| One service class and one repository class per entity, on shared generic bases with the same operations? | Yes; no |
| Are business rules pure functions over the data they read? | Yes, so the same code runs on live data and on a copy; no |
| Are endpoints asynchronous? | Yes; no |

### <a id="tt-29"></a>TT-29 Multi-tenancy and data isolation

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; a technical capability with its requirements; the data isolation non-functional page.

| Question | Options, the recommended one first |
| --- | --- |
| Does one installation serve several customers (tenants)? | No, one per installation; yes |
| How is each tenant's data kept apart? | Its own database, bucket and index; its own schema; a tenant column checked on every query |
| Is the tenant context carried and checked at every layer? | Yes; at the API only |
| May a provider act inside a tenant, and is it visible? | Only through a visible, audited session; never; freely |
| Can a whole tenant be created from a template, exported and deleted? | Yes; export and delete only; no |

### <a id="tt-30"></a>TT-30 Configuration and customisation

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; the configuration design page; a capability if users customise.

| Question | Options, the recommended one first |
| --- | --- |
| Where is the configuration, and in which layers? | A file with every default, overridden per deployment, per tenant and per user; environment variables only |
| Is a tenant's configuration exported, versioned and promoted between environments? | Yes, as code; no |
| May users add fields, statuses, forms, templates and workflows without code? | No; yes, validated against a schema and kept across upgrades |

### <a id="tt-31"></a>TT-31 Modules, plugins and extensions

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; a technical capability; an SDK design page.

| Question | Options, the recommended one first |
| --- | --- |
| Can parts of the product be switched on and off? | No; yes, in one step, with their dependencies, the data kept read-only when off |
| May others extend it with plugins? | No; yes, through the public API only |
| How are plugins trusted and run? | Signed packages only, sandboxed by trust level, with limits and metering, their own migrations and declared screens; in process |
| Which licence must a plugin carry? | Any; the product's own licence; a compatible one |
| Is there an SDK and a local sandbox for plugin authors? | Yes; no |

### <a id="tt-32"></a>TT-32 Events, messaging and webhooks

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; interfaces of the events; requirements.

| Question | Options, the recommended one first |
| --- | --- |
| Does the product publish what happened as events? | Yes, through an outbox to an event bus; no |
| May outside systems subscribe? | No; yes, through signed webhooks with retries and a delivery record |
| Are event contracts versioned and shared? | Yes, in the contracts library; no |

### <a id="tt-33"></a>TT-33 Background jobs, workflows and calculation engines

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; requirements.

| Question | Options, the recommended one first |
| --- | --- |
| How do long or multi-step runs survive failures? | A self-hosted durable workflow engine; a job queue; in the request |
| Where do jobs beside a service run? | Started by the application at startup and closed at shutdown; separate processes |
| Does the product plan or compute with an optimiser or a calculation engine? | No; yes, in workers of their own |

## ⚙️ Technical part: data

### <a id="tt-34"></a>TT-34 Data storage

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; the storage design page.
- **Gate:** asked once the person confirms that the personas (FT-06) and the entities (FT-11) are complete, or when they ask for it now ([BR-F11-09](business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)).

| Question | Options, the recommended one first |
| --- | --- |
| Which main database? | PostgreSQL; another relational database; a document database; files only |
| Where do flexible fields, files, vectors, caches and analytics live? | A JSON column, S3-compatible object storage, a vector database, an in-memory cache, a columnar store, as needed; the main database |
| Is data encrypted at rest, with keys per tenant? | Encrypted disks and backups, keys per tenant in the vault; encrypted disks only |

### <a id="tt-35"></a>TT-35 Data model and schema migrations

- **Asked:** always; tools `language:<pack>`. **Sets:** none.
- **Becomes:** decisions; the data model design page.
- **Gate:** the same as TT-34 ([BR-F11-09](business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)). An agent may draft the model from the confirmed personas and entities, for the person to approve ([UC-F11-09](use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)).

| Question | Options, the recommended one first |
| --- | --- |
| How do entities map to storage? | One table per entity of the specifications, owned by one service; free |
| How is the schema changed? | Versioned migrations, backward-compatible for one release (expand, then contract); migrations with downtime |
| Do identifiers, money and times have value types of their own? | Yes; no |

### <a id="tt-36"></a>TT-36 Data import from other systems

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; use cases of import.

| Question | Options, the recommended one first |
| --- | --- |
| Do customers bring data from the tools they used before? | No; yes, from a list of products and spreadsheets, on one mapping model |
| How is an import checked? | A dry run with a report, then the import; directly |

### <a id="tt-37"></a>TT-37 Audit trail and records that must not change

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; a technical capability; requirements.

| Question | Options, the recommended one first |
| --- | --- |
| Is every action recorded: who, what, when and with which tool? | Yes, AI and agent actions in full; sensitive actions only; no |
| Must some records never change, and be numbered without gaps? | No; yes, append-only and hash-chained, checked |
| Is the audit trail searchable and exportable, its personal data erasable apart? | Yes; no |

### <a id="tt-38"></a>TT-38 Data retention, export and erasure

- **Asked:** always. **Sets:** none.
- **Becomes:** the data retention non-functional page; requirements.

| Question | Options, the recommended one first |
| --- | --- |
| How long is each kind of record kept? | A schedule per kind, set by the law where it exists, defaults otherwise; forever |
| How is an erasure request carried out everywhere (stores, indexes, backups)? | Followed in every store and index; by hand |
| What happens to a leaver's data? | Business records kept, private data deleted; everything kept |

### <a id="tt-39"></a>TT-39 Files, media and archives

- **Asked:** `answer:FT-11`. **Sets:** none.
- **Becomes:** decisions; requirements.

| Question | Options, the recommended one first |
| --- | --- |
| Which files does the product store? | Documents, attachments, images, recordings, videos, archives, as answered |
| Where, and with which lifecycle? | S3-compatible storage per tenant, with lifecycle rules per kind of file; the database |
| Must some files be archived for legal reasons? | No; yes, unchanged, for their legal period |

### <a id="tt-40"></a>TT-40 Reporting, large lists and analytics

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; requirements; performance targets.

| Question | Options, the recommended one first |
| --- | --- |
| How are large lists served? | Paged on the server, totals on the visible rows; loaded at once |
| How are heavy reports computed? | In the background with progress, from read models or a columnar store; on request |

### <a id="tt-41"></a>TT-41 Reference corpora and domain rules by date

- **Asked:** `answer:FT-23`. **Sets:** none.
- **Becomes:** a technical capability; decisions; packs of data.

| Question | Options, the recommended one first |
| --- | --- |
| Does the product apply values or rules that change with time, by country or sector (rates, limits, deadlines)? | No; yes, from versioned, signed data packs read by one rules library by date |
| Does it ingest reference texts (law, standards, catalogues)? | No; yes, versioned, each change flagging the rules it touches |
| May others contribute packs, and may packs ship between releases? | Reviewed contributions, shipped apart; the team only, with each release |
| Are the sources' licences checked before use, AI use included? | Yes, per source; no |

### <a id="tt-42"></a>TT-42 Maps and geodata

- **Asked:** `answer:FT-11`. **Sets:** none.
- **Becomes:** a technical capability; decisions.

| Question | Options, the recommended one first |
| --- | --- |
| Does the product show maps, geocode addresses, route or track positions? | No; yes, which of them |
| From which services? | Self-hosted, on open data and open-source software; a managed map service |
| Are positions tracked live, and under which limits? | No; yes, with a pause, a retention period and rights on every map query |

### <a id="tt-43"></a>TT-43 Copies, sandboxes and simulation

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; requirements.

| Question | Options, the recommended one first |
| --- | --- |
| May users simulate changes on a copy of their data? | No; yes, on an isolated copy or overlay, through the product's own rules |
| Are reproductions of customer problems made on masked copies? | Yes, inside the customer's own space; never on customer data |

## ⚙️ Technical part: interfaces

### <a id="tt-44"></a>TT-44 API style, versioning and contracts

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; a technical capability with its interfaces; the API design page.

| Question | Options, the recommended one first |
| --- | --- |
| Which API style? | REST described by OpenAPI generated from the code; GraphQL; gRPC; no public API |
| How is it versioned and exposed? | A version in the path, behind one gateway with rate limits; unversioned |
| Which conventions? | Paging, filters and idempotency keys on writes, errors as `application/problem+json`; free |
| What is generated from the API description? | Typed clients, agent tools, a request collection and contract tests, breaking changes caught in CI; nothing |

### <a id="tt-45"></a>TT-45 AI agent protocols (MCP and A2A)

- **Asked:** `answer:FT-20`. **Sets:** none.
- **Becomes:** decisions; a technical capability.

| Question | Options, the recommended one first |
| --- | --- |
| Is the product reachable by outside AI agents? | No; as an MCP server with tools generated from the API; also as A2A agents |
| May the product call outside MCP servers or agents? | No; yes, allow-listed |
| Are agents' writes confirmed, audited and metered? | Yes; no |

### <a id="tt-46"></a>TT-46 Connectors to outside systems

- **Asked:** `answer:FT-19`. **Sets:** none.
- **Becomes:** a technical capability; decisions.

| Question | Options, the recommended one first |
| --- | --- |
| How are outside systems reached? | Through their APIs, one action contract for all; also browser automation for systems with no API |
| Are connectors written by hand, or also generated? | By hand; also generated and tested in a sandbox before use |
| How are they kept working? | Health and drift checks and contract tests run daily; on failure only |
| Is collecting data from outside sources lawful and recorded? | Checked per source, with evidence kept; not applicable |
| How many steps may connecting a system take? | As few as possible, the steps counted per connector; free |

## ⚙️ Technical part: security and privacy

### <a id="tt-47"></a>TT-47 Identity and sign-in

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; a technical capability; the security non-functional page.

| Question | Options, the recommended one first |
| --- | --- |
| Who handles sign-in? | A self-hosted identity provider speaking OpenID Connect; a managed one; the product itself; none |
| Which factors? | Two factors for every user, passkeys allowed; passwords only |
| May customers sign in with their own identity provider? | Yes, federated; no |
| How do outside users and machines sign in? | A portal sign-in for outside users, service accounts with least privilege; not applicable |
| What happens to sessions when an account is deactivated? | Revoked at once; at expiry |

### <a id="tt-48"></a>TT-48 Authorisation and rights

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; requirements; its functional side is `FT-13`.

| Question | Options, the recommended one first |
| --- | --- |
| How are rights expressed and checked? | As policies in data, evaluated by one library everywhere (screens, API, agents, search); in the code of each service |
| Which tokens? | Scoped and short-lived; long-lived keys |
| Are refusals recorded? | Every refusal audited; no |

### <a id="tt-49"></a>TT-49 Secrets and credentials

- **Asked:** always. **Sets:** none for the product; the harness's own credentials are in the keyring
  ([D19](../../06-decisions/technical/d19-os-keyring-and-environment-variables.md)).
- **Becomes:** decisions; requirements.

| Question | Options, the recommended one first |
| --- | --- |
| Where do the product's secrets live? | A self-hosted vault with keys per tenant; the platform's secret store; environment variables |
| Where are customers' own credentials for outside systems kept? | In a dedicated vault, never in configuration or logs; not applicable |
| Do configuration fields only name secrets, never hold them? | Yes; no |

### <a id="tt-50"></a>TT-50 Security baseline and compliance frameworks

- **Asked:** always. **Sets:** none.
- **Becomes:** the security non-functional page; decisions; requirements.

| Question | Options, the recommended one first |
| --- | --- |
| Which frameworks must the product be deployable under? | None; the person's list (for example ISO 27001, SOC 2, national cloud schemes, health data hosting, NIS2), with controls built once for all |
| How is traffic protected at the edge? | TLS, rate limits and a web application firewall at one gateway; TLS only |
| How are vulnerabilities in the product disclosed and handled? | A published policy with private reporting and fix times; none |
| May the publisher or a provider access a customer's installation? | Only on request, visible and audited; never |

### <a id="tt-51"></a>TT-51 Supply chain and dependency licences

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; rules with their CI checks.

| Question | Options, the recommended one first |
| --- | --- |
| Are dependencies locked, scanned and checked against a licence allow-list? | Yes; locked only |
| Are built artefacts signed, with a bill of materials and provenance? | Yes; no |
| Are closed parts kept apart from the open code? | Not applicable; yes, in separate private repositories that depend on the open one |
| Which AI models may be used, and are they listed? | Any model, each listed with its licence; open models only |

### <a id="tt-52"></a>TT-52 Privacy and data protection

- **Asked:** `answer:FT-11`. **Sets:** none.
- **Becomes:** the privacy non-functional page; decisions.

| Question | Options, the recommended one first |
| --- | --- |
| Who is the controller and who the processor of the data, for each way the product is run? | Drafted from `FT-01`, confirmed by the person |
| Which subprocessors does a hosted edition use, and where? | The person's list, in the customers' region |
| Is personal data masked before it leaves for an outside service, an AI model included? | Yes; no |
| Are people told and asked when they are recorded or processed by AI? | Yes, with a clear notice and a way to stop; not applicable |

## ⚙️ Technical part: AI

### <a id="tt-53"></a>TT-53 AI providers, models and gateway

- **Asked:** `answer:FT-20`. **Sets:** none.
- **Becomes:** decisions; a technical capability.

| Question | Options, the recommended one first |
| --- | --- |
| Where do the models run? | Locally by default, managed models by choice; managed only; local only |
| Must the product run with no graphics card? | Yes, on CPU; no |
| Through what are models called? | One AI gateway with metering, masking, tracing and fallback; each feature calls its provider |
| Which models may be used, and how are they listed? | Any model, each listed; a fixed list |
| Speech and embeddings? | Local by default; managed |

### <a id="tt-54"></a>TT-54 AI quality, prompts and governance

- **Asked:** `answer:FT-20`. **Sets:** none.
- **Becomes:** the AI governance non-functional page; decisions; requirements.

| Question | Options, the recommended one first |
| --- | --- |
| How is AI quality measured? | An evaluation set per AI feature that gates each release; by users' feedback |
| How are prompts kept? | Versioned with the code and tested like it, rights and confirmations outside the prompt; in the code |
| Which autonomy tiers? | Ask before every write, act alone on chosen actions; free |
| Does the product fall under AI regulation (transparency, high-risk uses, decisions about people)? | Checked per feature, with a person deciding about people; not applicable |

### <a id="tt-55"></a>TT-55 Search and retrieval (RAG)

- **Asked:** `answer:FT-20`. **Sets:** none.
- **Becomes:** a technical capability; decisions.

| Question | Options, the recommended one first |
| --- | --- |
| Does the product search or retrieve over its data for users or AI? | No; yes, over which data |
| With which engine? | A vector database with hybrid search on CPU, a collection per tenant; full-text search only |
| Are rights checked at query time, and changes and erasures followed? | Yes; no |
| Is retrieval quality measured, and can an index be rebuilt? | Yes; no |

### <a id="tt-56"></a>TT-56 AI agents on the code and in operations

- **Asked:** `answer:FT-20` or `module:tickets`. **Sets:** none.
- **Becomes:** decisions; rules; a capability if the agents serve users.

| Question | Options, the recommended one first |
| --- | --- |
| Do agents work in CI (triage, bug reproduction, feature studies, specification pull requests, fixes)? | No; yes, each in its role, never merging, approving or deploying, starting only on an approved work contract |
| May agents read production? | No; read-only, masked, through a granted access |
| May code written by an AI run in production? | No; yes, as a plugin with its tests, checked, reviewed and signed |
| How does a maintainer steer an agent's pull request? | By a comment turned into an approval, a refusal or a revision run; by hand |

## ⚙️ Technical part: operations

### <a id="tt-57"></a>TT-57 Installation and deployment profiles

- **Asked:** always. **Sets:** none.
- **Becomes:** the installation non-functional page; decisions.

| Question | Options, the recommended one first |
| --- | --- |
| How is the product installed? | One command on one server (Compose), a chart for clusters (Helm), from the same images; a package; a hosted service only |
| Is there a laptop profile, and within which memory? | Yes, within a measured budget, checked before install; no |
| Does the installer check the machine first? | Yes; no |

### <a id="tt-58"></a>TT-58 Infrastructure and hosting

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; the infrastructure design page.

| Question | Options, the recommended one first |
| --- | --- |
| Which platform? | Portable, cloud-native components only, on any Kubernetes; one cloud's managed services; a single server |
| How are data services run? | Operators in the cluster; managed services |
| How is the infrastructure described and deployed? | Infrastructure as code (Terraform), cluster contents in Git through GitOps; by hand |
| Which clouds and regions? | The person's list, a second region for recovery; one |

### <a id="tt-59"></a>TT-59 Images and packaging of the product

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; rules with their CI checks.

| Question | Options, the recommended one first |
| --- | --- |
| How is each deployable part packaged? | One container image each, multi-stage, built from the repository root; a package; a binary |
| Where are images published? | A container registry in the customers' region, mirrored; the host's registry |

### <a id="tt-60"></a>TT-60 Backups and recovery

- **Asked:** always. **Sets:** none.
- **Becomes:** the backups non-functional page; decisions.

| Question | Options, the recommended one first |
| --- | --- |
| How much data may be lost, and how fast must service come back? | The person's targets, for example 15 minutes and 4 hours hosted, one day self-hosted |
| How often, how long kept, and where? | Daily, kept 30 days, encrypted per tenant, in another region; the person's own |
| Is a restore tested? | At install and every month; never |

### <a id="tt-61"></a>TT-61 Updates and upgrades

- **Asked:** always. **Sets:** none.
- **Becomes:** the updates non-functional page; decisions.

| Question | Options, the recommended one first |
| --- | --- |
| May an update stop the service? | A few minutes; never, rolling updates |
| Is an upgrade tried on a copy first, with a rollback? | Yes; no |
| Are extensions and data packs upgraded with the product? | Yes, checked for compatibility; apart |

### <a id="tt-62"></a>TT-62 Observability

- **Asked:** always. **Sets:** none.
- **Becomes:** the observability non-functional page; decisions.

| Question | Options, the recommended one first |
| --- | --- |
| Which signals, on which stack? | Logs, metrics and traces on one open stack (for example Loki, Prometheus, OpenTelemetry, Grafana); logs only |
| How are signals tagged, and what never goes in them? | Service, tenant as an opaque id and request; never personal data or secrets |
| Are there service level objectives with error budgets and alerts? | Per user journey; none |
| What do customers see? | A status page and their own health and usage; nothing |
| How long are signals kept? | 13 months; the person's own |

### <a id="tt-63"></a>TT-63 Operations, support and on-call

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; requirements.

| Question | Options, the recommended one first |
| --- | --- |
| Who is paged when something breaks? | An on-call rota paged by the service level alerts; nobody, best effort |
| How does support see a customer's installation? | Through a granted, read-only, audited access; never |

### <a id="tt-64"></a>TT-64 Cost management and metering

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; a capability if customers see their costs.

| Question | Options, the recommended one first |
| --- | --- |
| Does the product make paid calls (AI, data providers, connectors)? | No; yes, which |
| Is every paid call metered where it is made, and checked against a budget before? | Yes, stopping on a budget; recorded only |
| Do customers see their usage and costs? | Yes; no |

## ⚙️ Technical part: quality attributes

### <a id="tt-65"></a>TT-65 Performance and resource profiles

- **Asked:** always. **Sets:** none.
- **Becomes:** the performance non-functional page; decisions.

| Question | Options, the recommended one first |
| --- | --- |
| Which response times? | The person's targets, for example 95 % of screens within 1 second and API calls within 300 ms |
| On which reference hardware profiles? | The person's list, a laptop profile included; production only |
| Is there a cache, and of what? | A self-hosted in-memory cache for sessions, rights and hot reads; none |

### <a id="tt-66"></a>TT-66 Scalability and reference sizes

- **Asked:** always. **Sets:** none.
- **Becomes:** the scalability non-functional page.

| Question | Options, the recommended one first |
| --- | --- |
| How many users at once, and how much data over how long? | The person's targets; no limit set in the design |
| Must nothing in the design stop a larger customer? | Yes; no |

### <a id="tt-67"></a>TT-67 Availability and resilience

- **Asked:** always. **Sets:** none.
- **Becomes:** the availability non-functional page.

| Question | Options, the recommended one first |
| --- | --- |
| Which availability target? | The person's own, per edition |
| Which work must go on without the network or without a part (the AI included)? | The person's list; none |
| Are failures tested? | In staging: a pod, a node, the bus, a database failover; no |

### <a id="tt-68"></a>TT-68 Accessibility

- **Asked:** always; the screen questions `gui`. **Sets:** none.
- **Becomes:** the accessibility non-functional page; decisions.

| Question | Options, the recommended one first |
| --- | --- |
| Which standard? | WCAG 2.2 level AA, plus a national checklist where required; level A |
| How is it checked? | Automated checks in the browser tests, and a review per screen; review only |
| Does text output work with no colour and in plain form? | Yes; not applicable |

### <a id="tt-69"></a>TT-69 Localisation engineering

- **Asked:** always. **Sets:** none.
- **Becomes:** the localisation non-functional page; decisions; its functional side is `FT-22`.

| Question | Options, the recommended one first |
| --- | --- |
| Where do texts live? | In translation catalogues, stores keeping keys never text, reviewed; in the code |
| May others add a language? | Yes, the community or a plugin; no |
| Which language does each user and each document get? | Each user their own, each document its recipient's; one for all |
| How are money, numbers, dates and time zones handled? | Money as exact decimals with its currency, times with their zone; free |

### <a id="tt-70"></a>TT-70 Notifications engineering

- **Asked:** `answer:FT-17`. **Sets:** none.
- **Becomes:** a technical capability; decisions.

| Question | Options, the recommended one first |
| --- | --- |
| How are notifications sent? | One notification service, fed by events, grouped; each capability sends its own |
| Are deliveries recorded and checked? | Yes, with the mail provider's delivery records; no |
| Through which email provider? | One in the customers' region; the platform's |

### <a id="tt-71"></a>TT-71 Testing strategy

- **Asked:** always. **Sets:** none.
- **Becomes:** decisions; the tests design page; rules.

| Question | Options, the recommended one first |
| --- | --- |
| Which test levels? | Unit tests first, contract tests from the API, API collections, browser tests on the real images, acceptance tests from the use cases; unit tests only |
| Which coverage target? | 100 %, every error flow included; a lower number |
| Are load, resilience and upgrade tests run per release? | Yes; no |
| Which test data? | Synthetic only, one seeded example per segment and size, never production data; anonymised copies |
| Are tests written first, and their evidence kept? | Yes; no |
| Are time-dependent rules tested per date in force? | Yes; not applicable |

### <a id="tt-72"></a>TT-72 Browser tests and test reports

- **Asked:** `gui`. **Sets:** none.
- **Becomes:** decisions; rules (a ticket that changes screens lists them and has a browser test task).

| Question | Options, the recommended one first |
| --- | --- |
| Which browser test tool, and against what? | Playwright, against the real images started for the tests, never a development server; another tool |
| Must a ticket that changes screens list them and test them in a browser? | Yes; no |
| Which reports are kept? | The HTML report on failure, and every report of a stage; none |

## ⚙️ Technical part: the front end

### <a id="tt-73"></a>TT-73 Front-end stack and structure

- **Asked:** `gui`; options `language:<pack>`. **Sets:** none.
- **Becomes:** decisions; the front-end design page; rules with their checks.

| Question | Options, the recommended one first |
| --- | --- |
| Which framework, language, build tool and state store? | Per pack, for example Vue 3 with TypeScript, Vite and Pinia; React; another |
| Which applications? | One back-office application, portals for outside users, a mobile application, as the personas need |
| How is front-end code organised? | One folder per entity, shared packages under one package scope, a typed API client generated from the API; free |

### <a id="tt-74"></a>TT-74 Design system

- **Asked:** `gui`. **Sets:** none.
- **Becomes:** the design system pages (tokens, components, patterns, layout grid, responsive behaviour); decisions.

| Question | Options, the recommended one first |
| --- | --- |
| Is there a design system with tokens, components and patterns? | Yes, built for the product; an existing component library |
| Which layout and density? | One application shell, density per role, responsive to every device size; the person's own |
| Is there an assistant panel in the screens? | Not applicable; yes, a side panel on every screen |

### <a id="tt-75"></a>TT-75 Mobile and offline

- **Asked:** `gui` and `answer:FT-06`. **Sets:** none.
- **Becomes:** decisions; requirements.

| Question | Options, the recommended one first |
| --- | --- |
| How is the phone served? | A responsive web application; a progressive web application, in a native shell only where hardware needs it; native applications |
| Must some work go on without a network? | No; yes, offline-first with a local store and synchronisation |
| How are conflicts after synchronisation resolved? | By rules per kind of record, shown to the user; the last write wins |

### <a id="tt-76"></a>TT-76 Screens reverse engineered from an existing application

- **Asked:** `gui` and `existing`. **Sets:** `gui`.
- **Becomes:** screen pages drawn from the running application, unconfirmed until confirmed
  ([F10](../../02-functional/f10-ui-mock-ups-and-screenshots/README.md)).

| Question | Options, the recommended one first |
| --- | --- |
| How is the running application reached and signed into for the screenshots? | A test environment with test accounts; a local start |
| Are the screens found in the code the right list? | Confirm it; correct it |

---

⬅️ [Terminal screens](screens/README.md) · ⬆️ [Up](README.md) · ➡️ [Technical coverage of the source project](technical-coverage.md)
