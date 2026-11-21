---
name: library-skills
description: Find skill instructions shipped by a dependency already installed in this project.
---

For a dependency-specific question, inspect the installed package's own `.agents/skills/` directory and open the relevant `SKILL.md`. For example, check `node_modules/<package>/.agents/skills/` or its workspace-local equivalent. Compare the local package version with the lockfile. Review any referenced scripts and hook configuration before deciding to use them.

For general frontend design or motion, select the entry that fits the task using the [project catalog](../../../agent-skills/README.md). It includes pinned sources, selective setup instructions and local inventory checks.
