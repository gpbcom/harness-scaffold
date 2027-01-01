# 🧰 Harness-Scaffold

Harness-Scaffold sets up, and keeps up to date, the whole AI-agent harness of a project: its specifications, its rules,
its tickets run by parallel agents, its board and its release. It is one command line, `hscaffold`, and one Python
package, and the [repository](https://github.com/gpbcom/harness-scaffold) holds its source.

This is the documentation of Harness-Scaffold 1.0.0.

The engine is compared with BMAD and OpenSpec in the [head-to-head](head-to-head/result.md), which lists every criterion
it does not strictly win as a gap.

This site has three parts. Start with the one that matches your task.

```mermaid
flowchart LR
    start([You start here]) --> choose{What do you want to do?}
    choose -->|Use the tool in a project| manual["User manual"]
    choose -->|Understand how it is built| technical["Technical documentation"]
    choose -->|Extend it with your own language or tool| guides["Guides"]
    manual --> install["Install"]
    technical --> guides
```

- [User manual](manual/index.md) describes what a user can do with Harness-Scaffold, one chapter per feature, from the
  project setup to the rules and their enforcement.
- [Install](manual/install.md) shows how to install the `hscaffold` command and check that it runs.
- [Technical documentation](technical/index.md) describes how the engine is built: its layers, its repository layout,
  its configuration and its coding rules.
- [Write a language pack](technical/guides/pack.md) is a guide that builds a language pack step by step, and checks it
  against the contract tests of the language pack interface.
- [Write an adapter](technical/guides/adapter.md) is a guide that builds an adapter for a Git host, a project manager or
  an AI coding tool, and checks it against the contract tests of its kind.
- [Demo page](demo/index.md) plays a short screencast of the tool at work, with the manual chapter of each scene.
