🏠 [Harness-Scaffold specifications](../README.md) › ❓ [Questions](README.md) › ❓ Q15 Syntax-tree engine of structural rules

# ❓ Q15 Syntax-tree engine of structural rules

**Status:** ❓ open

## ❓ Question

Which multi-language syntax-tree engine does the `structure` enforcer use to judge a rule on the code's structure?

## 💭 Why it matters

The `structure` kind of [D45](../06-decisions/product/d45-rules-in-any-language-and-rule-packs.md) lets a team write a rule such as "a controller never calls a SQL client" for any language the engine parses, with no code of its own ([BR-F7-07](../02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)). The engine decides which languages that covers, its licence, its install size and whether it needs a compiler. [T3.24 of P3](../00-vision/roadmap/phases/04-p3-rules-and-specifications.md) builds it, and the other four kinds work without it.

## ⚖️ Options

No option is chosen. The families to compare, with what each costs (Proposed):

- **A tree-sitter based engine**, used through a Python binding or a command line: many languages, one query language, but each grammar is a package to install and pin.
- **A rule engine built on a syntax-tree engine** (for example a pattern-matching scanner that already ships rules for many languages): less to write, but its rule format becomes part of ours.
- **One parser per language pack**, through the standard library or the ecosystem's own tool: exact for its language, but no single query format and one more thing for each pack to ship.

## 🖋️ Owner

The owner of Harness-Scaffold.

## 🔑 Answer

Open.

---

⬅️ [Q14 Gemini CLI and Cursor changed in 2026](q14-gemini-cli-and-cursor-changed-in-2026.md) · ⬆️ [Up](README.md) · ➡️ [Q16 Domains and programmes over several repositories](q16-domains-and-programmes-over-several-repositories.md)
