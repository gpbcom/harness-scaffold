---
name: rule-add
description: "Add a rule to {{ project.name }} from the chat, with an enforcer proved on a broken and a clean example. Use when the person asks for a new rule or says what the code must never do."
---

# Add a rule

Add one rule to the project from what the person says in the chat.

## Steps

1. Take the rule in the person's own words, and ask for an example of code that breaks it when they gave none.
2. Choose the simplest kind of enforcer that can judge it: a `pattern`, or a `command` of a tool the team already uses, before a `test` that exists. Never only an `agent` or a `review`.
3. Write the draft as one YAML file in the system's temporary folder, outside the project, with the keys `title`, `statement` (at most three lines), `why`, `check`, `scope` (paths as globs from the project root, such as `src/**/*.java`, and languages), `severity`, `enforcers`, `broken` and `clean`, each of the last two with a `name` and a `text`. Always give the globs with their file extension, as the languages alone do not choose the files. Write a placeholder of a command as `{file}`.
4. Run this command, which proves the rule on both examples and prints the preview, and writes nothing:

```
hscaffold rule add <draft>
```

5. When the rule does not prove itself, change the enforcer or the example and run it again, up to three times, then stop and ask the person.
6. Show the person the whole preview. When they ask for a change, redraft and run it again.
7. Only the person approves: never pass --yes.
   Give them the same command with --yes added at its end, to type themselves.
   Then give them `hscaffold upgrade`, which renders the rule for each tool.

## Example of a draft

```yaml
title: No System.out in the code
statement: |-
  Production code never prints with System.out.
  It logs through the logger of the class.
why: A print is lost in production and cannot be filtered by level.
check: A pattern finds each call of System.out in the production sources.
scope:
  paths:
    - src/main/**/*.java
  languages:
    - java
severity: error
enforcers:
  - kind: pattern
    what: Refuses each call of System.out.
    pattern:
      expression: 'System\.out\.print'
broken:
  name: Broken.java
  text: |-
    class Broken {
        void run() { System.out.println("done"); }
    }
clean:
  name: Clean.java
  text: |-
    class Clean {
        void run() { logger.info("done"); }
    }
```
