🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D45 Rules in any language, and rule packs

# 📜 D45 Rules in any language, and rule packs

**Status:** ✅ decided by the owner on 2026-12-11

## 🗺️ Context

[F7](../../02-functional/f07-rules-and-enforcement/README.md) lets a team write a rule with its page and its index entry, and name its enforcers, which are files the team writes by hand ([E-F7-02](../../02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md)). The rules of a language come from its language pack, and `init` writes the pack's convention tests into the project ([BR-F7-05](../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)). A team that wants a rule of its own, in the language it uses, must write its enforcer by hand. The owner asked for a developer to add a convention or a code rule in minutes, in any language, without writing a test framework.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| **Rules as data with enforcer kinds that work in any language, beside the language packs' convention tests kept on by default** | A team adds rules easily, and a project gets today's conventions unless it turns a rule off with its reason. Today's behaviour does not change |
| House conventions become an optional pack, off unless chosen | A lighter default, but it changes what a project gets today |
| Keep hand-written enforcers only | Nothing to build, but a rule in another language stays costly |

## 🔑 Choice

A rule is a data file beside its page, and its enforcer is one of five kinds ([BR-F7-07](../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)):

| Kind | What it does |
|---|---|
| `command` | Runs a tool the team already uses, its exit code deciding and its findings read from SARIF, JSON or a line pattern |
| `pattern` | A text or path pattern that must not, or must, appear in the files of the rule's scope |
| `structure` | A query on the syntax tree, through a multi-language engine (which one: [Q15](../../07-questions/q15-syntax-tree-engine-of-structural-rules.md)) |
| `test` | A test written in the project's own framework, run by its pack's test command |
| `review` | A checklist item for the reviewer agent, never alone ([BR-F7-01](../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)) |

- **Every rule proves itself**: its enforcer must fail on its broken example, naming the file, and pass on its clean one. A rule whose enforcer never fails is not saved ([BR-F7-06](../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)).
- **`rule-add` is a skill** called from the chat: the developer says the rule, an agent drafts it, the preview is shown and nothing is written before the developer approves ([UC-F7-08](../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md)).
- **Rule packs** are versioned sets of rules from a Git repository or the registry, pinned in `harness.yaml` ([UC-F7-09](../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), [REQ-T01-07](../../03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)).
- **The language packs' convention tests stay on by default, exactly as today** (BR-F7-05 is kept). A team adds its own rules in any language, and may turn a pack's rule off, with its reason written beside it. The pack is not optional.
- **A new rule on existing code starts as a warning**, with a backlog of the files that break it, which only shrinks. The team turns it into an error when it chooses. The rules a project has today keep their severity ([BR-F7-08](../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)).

The owner's rule of [D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) holds: a project that adds no rule and no pack sees no change.

## 🖋️ Decided by

The owner, on 2026-12-11, accepting the recommended option of the proposal but with one change: the house conventions of the language packs stay on by default, instead of becoming an optional pack.

## 🌱 Consequences

- [📏 BR-F7-05](../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [E-F7-01](../../02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) and [E-F7-02](../../02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md) are amended, and [E-F7-04](../../02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md) describes the rule pack.
- [🔌 I-T02-01](../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) lists the ecosystem's tools and the syntax-tree languages a pack supports, and [REQ-T02-06](../../03-technical/t02-language-packs/requirements/req-t02-06-a-generic-language-pack.md) adds a generic language pack for any language.
- [🛣️ P3](../../00-vision/roadmap/phases/04-p3-rules-and-specifications.md) builds it (T3.23 to T3.26, T3.28).
- It rules out a house style imposed on a project that did not choose it, and a rule that passes for nothing.

## 🔗 Related

[D3 Language packs](d3-language-packs.md), [D21 Harness-Scaffold's own code follows the source project's AGENT.md](../vision/d21-own-rules-are-simpleerp-s-agent-md.md), [D47](../vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [Q15](../../07-questions/q15-syntax-tree-engine-of-structural-rules.md), [F7 Rules and enforcement](../../02-functional/f07-rules-and-enforcement/README.md)

---

⬅️ [D44 A verified assignee before a ticket is planned or run](d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md) · ⬆️ [Up](README.md) · ➡️ [D48 Each ticket names its real prerequisites](d48-each-ticket-names-its-real-prerequisites.md)
