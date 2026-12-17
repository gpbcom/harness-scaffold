# Graph Report - extension

## Corpus Check
- 179 files · ~99,116 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3254 nodes · 5795 edges · 301 communities (21 shown, 280 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 24 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- NotionReader
- GitHubAnswer
- TrelloReader
- NoToolAdapter
- JiraReader
- GitLabReader
- Registry
- LanguagePack
- GitHubApiClient
- PlainRepository
- HttpClient
- JsonEnvelopeReader
- LinearIssueReader
- ShortcutStoryReader
- TypeScriptCodeItemScanner
- ToolVersionProbe
- GitHubProjectAdapter
- ProjectToolAdapter
- ClaudeCodeAdapter
- NotionAdapter
- PackRepository
- GitLabApi
- GitHostClient
- AdapterLookup
- SEPackSourceError
- TrelloAdapter
- PackStore
- PackSource
- BitbucketApi
- CodexAdapter
- ProviderCatalogFile
- RuleLayout
- BitbucketAdapter
- anthropic.yaml
- google.yaml
- openai.yaml
- EslintSettingReader
- TypeScriptPack
- CursorAdapter
- bug-report.yml
- feature-request.yml
- GitHostAdapter
- ClaudeCodeOutputReader
- hscaffold_extension_adapter_ai_layout
- AiToolAdapter
- BitbucketReader
- PlainGitAdapter
- catalog_errors.py
- TypeScriptToolchain
- PackManifestFile
- GeminiAdapter
- GitHubClient
- NotionClient
- TsconfigSettingReader
- PackLockFile
- CodexOutputReader
- AgentOutputReader
- GitHubAdapter
- JiraAdapter
- ProjectToolClient
- LinearAdapter
- models
- checks
- checks
- TypeScriptSkeleton
- ShortcutAdapter
- PrettierSettingReader
- SettingReader
- SERegistryError
- AntigravityRuleCheck
- GitLabAdapter
- JiraClient
- PackRuleCatalog
- options
- templates
- CursorOutputReader
- templates
- templates
- LinearGraphqlClient
- PythonPack
- topics
- ClaudeCodeRuleLayout
- SELookupError
- rules
- rules
- vendor.yaml

## God Nodes (most connected - your core abstractions)
1. `GitHubProjectAdapter` - 56 edges
2. `AiToolAdapter` - 53 edges
3. `GitHostAdapter` - 53 edges
4. `ShortcutAdapter` - 51 edges
5. `JiraAdapter` - 42 edges
6. `LinearAdapter` - 42 edges
7. `NotionAdapter` - 42 edges
8. `TrelloAdapter` - 41 edges
9. `GitHubAdapter` - 39 edges
10. `GitLabAdapter` - 38 edges

## Surprising Connections (you probably didn't know these)
- `AiToolAdapter` --uses--> `ProviderCatalogFile`  [INFERRED]
  adapter/ai/tool.py → catalog/provider/provider.py
- `AdapterLookup` --uses--> `Registry`  [INFERRED]
  adapter/lookup/lookup.py → registry/registry.py
- `ClaudeCodeAdapter` --uses--> `ClaudeCodeRuleLayout`  [INFERRED]
  adapter/ai/claude/claude.py → adapter/ai/claude/rule/layout.py
- `AiToolAdapter` --uses--> `ToolVersionProbeFactory`  [INFERRED]
  adapter/ai/tool.py → adapter/ai/version/factory/factory.py
- `AdapterLookup` --uses--> `AiToolAdapter`  [INFERRED]
  adapter/lookup/lookup.py → adapter/ai/tool.py

## Import Cycles
- None detected.

## Communities (301 total, 280 thin omitted)

### Community 16 - "JsonEnvelopeReader"
Cohesion: 0.08
Nodes (4): AntigravityAdapter, AntigravityOutputReader, JsonEnvelopeReader, GeminiOutputReader

### Community 32 - "SEPackSourceError"
Cohesion: 0.12
Nodes (11): SEPackSourceCredentialError, SEPackSourceEngineRangeError, SEPackSourceError, SEPackSourceLockError, SEPackSourceManifestError, SEPackSourceNotNeutralError, SEPackSourceReadError, SEPackSourceSignatureError (+3 more)

### Community 50 - "anthropic.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 51 - "google.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 52 - "openai.yaml"
Cohesion: 0.11
Nodes (17): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, reasoning (+9 more)

### Community 56 - "bug-report.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 57 - "feature-request.yml"
Cohesion: 0.12
Nodes (16): description, label, options, value, body, attributes, id, type (+8 more)

### Community 61 - "hscaffold_extension_adapter_ai_layout"
Cohesion: 0.12
Nodes (3): CodexRuleLayout, CursorRuleLayout, GeminiRuleLayout

### Community 66 - "catalog_errors.py"
Cohesion: 0.17
Nodes (5): SECatalogError, SECatalogInvalid, SECatalogMissing, SECatalogUnparsable, SECatalogUnreadable

### Community 97 - "models"
Cohesion: 0.15
Nodes (12): models, context-tokens, input-usd-per-token, name, output-usd-per-token, turn-limit, provider, tiers (+4 more)

### Community 98 - "checks"
Cohesion: 0.15
Nodes (12): checks, command, cost-class, name, needs, pattern, formatters, command (+4 more)

### Community 99 - "checks"
Cohesion: 0.15
Nodes (12): checks, command, cost-class, name, needs, pattern, formatters, command (+4 more)

### Community 118 - "SERegistryError"
Cohesion: 0.18
Nodes (5): SERegistryContractError, SERegistryDuplicateNameError, SERegistryError, SERegistryImportError, SERegistryUnknownNameError

### Community 130 - "options"
Cohesion: 0.20
Nodes (9): TT-01.2, TT-28.1, TT-73.1, topics, options, topic, label, label (+1 more)

### Community 131 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 133 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 134 - "templates"
Cohesion: 0.22
Nodes (8): templates, file, id, kind, name, repository-only, scopes, version

### Community 156 - "topics"
Cohesion: 0.25
Nodes (7): TT-01.2, TT-28.1, topics, options, topic, label, label

### Community 196 - "rules"
Cohesion: 0.40
Nodes (4): rules, enforcers, name, statement

### Community 197 - "rules"
Cohesion: 0.40
Nodes (4): rules, enforcers, name, statement

### Community 206 - "vendor.yaml"
Cohesion: 0.50
Nodes (3): models, providers, tools

## Knowledge Gaps
- **280 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ProjectToolAdapter` connect `ProjectToolAdapter` to `TrelloAdapter`, `.assign`, `NoToolAdapter`, `._error`, `jira.py`, `.link`, `ShortcutAdapter`, `BoardItem`, `GitHubProjectAdapter`, `.describe`, `.ensure_project`, `JiraAdapter`, `NotionAdapter`, `.__init__`, `AdapterLookup`, `LinearAdapter`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `AiToolAdapter` (e.g. with `ToolVersionProbeFactory` and `ProviderCatalogFile`) actually correct?**
  _`AiToolAdapter` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `NotionReader` be split into smaller, more focused modules?**
  _Cohesion score 0.05487269534679543 - nodes in this community are weakly interconnected._
- **Why does `GitHostAdapter` connect `GitHostAdapter` to `PlainGitAdapter`, `.start_workflow`, `.set_branch_protection`, `gitlab.py`, `BitbucketAdapter`, `Degradation`, `.check_caller`, `.current_account`, `.pipeline_files`, `._push_with_git`, `.create_issue`, `.push_branch`, `GitHubAdapter`, `.merge_pull_request`, `GitLabAdapter`, `.__init__`, `AdapterLookup`?**
  _High betweenness centrality (0.093) - this node is a cross-community bridge._
- **Should `GitHubAnswer` be split into smaller, more focused modules?**
  _Cohesion score 0.06778846153846153 - nodes in this community are weakly interconnected._
- **Why does `AiToolAdapter` connect `AiToolAdapter` to `CodexAdapter`, `GeminiAdapter`, `.scopes`, `.headless_command`, `.setting_for_reasoning`, `RuleLayout`, `.catalog`, `ProviderCatalogFile`, `JsonEnvelopeReader`, `ai/tool.py`, `.scope`, `._derived_lack`, `ToolVersionProbe`, `CursorAdapter`, `ClaudeCodeAdapter`, `.files`, `AdapterLookup`, `.check_available`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Should `TrelloReader` be split into smaller, more focused modules?**
  _Cohesion score 0.05136612021857923 - nodes in this community are weakly interconnected._