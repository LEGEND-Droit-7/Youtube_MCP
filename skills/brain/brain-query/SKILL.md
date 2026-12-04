---
name: brain-query
description: Answer project questions and draft SRS or ADR material from the team's second brain, citing the linked notes for every claim. Use when someone asks why a design decision was made, what an API constraint is, or needs a cited draft for an ADR or design document.
license: MIT
metadata:
  requirements: "SK-5"
  version: "1.0"
---

# brain-query (SK-5)

1. From the repository root, run `python skills/brain-query/scripts/brain_query.py "why is search.list limited" --top 5 --no-log`.
2. Read the relevant sections of the top matching notes.
3. Cite the notes that support your answer and identify any gaps in the vault.

Follow the [full skill instructions and examples](../../brain-query/SKILL.md) for operations that
modify vault files. The implementation and evaluation cases live in the same directory
as those instructions.

- [Agent Skills format](../../../brain/resources/agent-skills-format.md)
