---
name: brain-refine
description: Organise second-brain notes into PARA folders (projects, areas, resources, archive), mark them distilled, merge duplicates, fix broken wikilinks and regenerate brain/index.md. Use after notes have been ingested and reviewed, or when the vault validator reports broken links or duplicates.
license: MIT
metadata:
  requirements: "SK-4"
  version: "1.0"
---

# brain-refine (SK-4)

1. From the repository root, run `python skills/brain-refine/scripts/brain_refine.py report`.
2. Review the source and requirement links, then move the note to its PARA destination.
3. Merge reviewed duplicates, repair links, and regenerate the vault index.
4. Run `python scripts/validate_brain.py` and review the vault log and changes.

Follow the [full skill instructions and examples](../../brain-refine/SKILL.md) for operations that
modify vault files. The implementation and evaluation cases live in the same directory
as those instructions.

- [Agent Skills format](../../../brain/resources/agent-skills-format.md)
