# Frontend skills and resources

| ID | Use | How it is supplied |
| --- | --- | --- |
| `taste` | Art direction for a new public site | Pinned external skill, read as a reference |
| `impeccable` | Critique, accessibility and refinement of an interface | Pinned external skill with an optional manual copy |
| `gsap` | A specific React animation, timeline or scroll interaction | Pinned GreenSock skill guides |
| `r3f` | A React scene for a spatial task | Pinned OpenAI Game Studio reference |
| `playwright` | Browser interactions, screenshots and HTTP metadata | Project test dependency in `frontend/package.json` |
| `react-bits` | A selected component in a consuming client application | External component resource with redistribution restrictions |
| `motion` | Component state transitions where animation adds meaning | Optional runtime library |

The [registry](registry.yaml) pins sources, records licenses and describes verification. Priorities apply within the task phase and a smaller number wins among equivalent matches. Use the [decision matrix](../docs/skill-selection.md) for sequencing.

```sh
bun scripts/agent-skills.mjs                # validate catalog and show project-local inventory
bun scripts/agent-skills.mjs impeccable     # print only the selected entry
bun scripts/agent-skills.mjs --verify-links # explicitly check the pinned source URLs online
```

## Discovery

In Codex, open the project root or a subdirectory and choose `$select-ui-skill`. The entry point is `.agents/skills/select-ui-skill/SKILL.md`. Root `AGENTS.md` points to this catalog regardless of whether any external skill has been installed. The inventory scans project-local skills only. Restart an existing client if its skill list is stale. [Codex skills](https://developers.openai.com/codex/skills/) · [AGENTS.md discovery](https://developers.openai.com/codex/guides/agents-md/)

Claude Code can load the existing project adapter at `.claude/skills/library-skills/SKILL.md`. In another agent, open this catalog and its pinned links manually. [Claude Code project skills](https://code.claude.com/docs/en/skills)

## Selective setup and updates

Reading the linked Markdown in place works for every skill in this registry. For a local, offline Codex copy, select **one** redistributable skill and review the exact pinned revision in a separate, empty directory. The example below prepares the GreenSock React guide for review on Windows, macOS or Linux. Run it from the directory that should contain the temporary review checkout.

```sh
git init gsap-review
git -C gsap-review fetch --depth=1 https://github.com/greensock/gsap-skills.git aed9cfd3277740755f6bfc1155c7aa645403b760
git -C gsap-review rev-parse FETCH_HEAD
git -C gsap-review restore --source=FETCH_HEAD --worktree -- LICENSE skills/gsap-react
```

Compare the printed SHA with the registry. Inspect the skill text, frontmatter, references and license. In the consuming project create `.agents/skills/gsap-react/` and copy the reviewed `SKILL.md` and `LICENSE` into it. Choose `gsap-timeline` or `gsap-scrolltrigger` in those same paths if the project needs that guide instead. Check the skill appears by name in Codex. Adding a skill has no effect on the frontend's runtime dependencies.

For Impeccable, the equivalent source path is `.agents/skills/impeccable/`. For text-only critique, copy its reviewed `SKILL.md`, the relevant files under `reference/`, and upstream `LICENSE` and `NOTICE.md` to the local skill directory. Omit the executable scripts, engine and agent hook configuration. Use the critique or audit references in the current chat and apply the selected fixes as ordinary reviewed edits. If a team separately enables the live tool, set `IMPECCABLE_LIVE_COPY_AGENT=off` **before launching** it. Its upstream Apply fallback can run an agent outside the normal approval and sandbox checks. [Pinned upstream live and hook notes](https://github.com/pbakaus/impeccable/blob/b49177d32788f2dc585c42831d845dacf1ebed2c/README.md)

Taste's pinned `SKILL.md` contains a command hook in its frontmatter. Keep it outside tool discovery and consult the Markdown in place. For R3F, follow the linked Game Studio guide and its relative references in the original repository. The registry records its license uncertainty. Review the renderer and its peer compatibility when adding a 3D runtime. [Taste skill source](https://github.com/Leonxlnx/taste-skill/blob/f6b76575f949707b4e3c37cd86cb44b0b98643e8/skills/taste-skill/SKILL.md) · [R3F skill source](https://github.com/openai/plugins/blob/981b02c0c44058b595f3b4180002c3ae3c806d40/plugins/game-studio/skills/react-three-fiber-game/SKILL.md)

To update a pin, review the old-to-new source diff including licenses, notices, frontmatter, new referenced scripts, hooks and execution permissions. Update the revision and URL together, repeat the checks above, and reopen the selector in the intended agent. Evaluate runtime dependencies separately in the consumer's package manifest and lockfile.
