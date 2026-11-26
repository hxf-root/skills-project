# Explain Project

A portable, read-only Agent Skill for understanding a codebase without maintaining a separate manual for every audience. 一个默认只读的通用代码库导览 Skill：按需生成新人、主干、精简、详细或维护视图。

## Install

Copy this entire `explain-project` directory, including `references/`, into a supported skills directory in the **project you want to analyze**. Pick one location for your host:

| Host | Project skills directory |
| --- | --- |
| [Codex](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` |
| [Cursor](https://cursor.com/docs/skills) | `.cursor/skills/` or `.agents/skills/` |
| [GitHub Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills) | `.github/skills/`; see the host guide for other supported locations |
| [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/) | `.gemini/skills/` or `.agents/skills/` |
| [OpenCode](https://opencode.ai/docs/skills/) | `.opencode/skills/` or `.agents/skills/` |

Then select `explain-project` using your agent's skill picker or ask for it by name. Agents without native skill discovery can be given [SKILL.md](SKILL.md) as an instruction file and [the optional reference](references/guidance-and-scenarios.md) when needed. They still need access to the relevant project files. Packaging follows the [Agent Skills specification](https://agentskills.io/specification); runtime behavior depends on the host and its permissions. This package contains only Markdown and has no runtime dependencies.

## Field checks

See the [real-repository evaluation](../../tests/explain-project/README.md) for pinned cJSON and Flask examples, executable behavior probes, and what has not yet been tested in native clients.

## Try it

> Use explain-project. Give me the maintenance view for changing retry behavior in the active configuration. Show callers, invariants, and regression tests. Separate tests that exist from tests that passed. Do not change any files.

> 使用 explain-project，按当前构建配置输出新人版，只讲一条从入口到输出的真实链路，并给出阅读顺序和出处。

The five views answer different questions using the same evidence. The skill distinguishes requirements, implementation, verification, rationale and unknowns. Durable specifications and decisions stay in the repository; generated guides stay in the conversation unless you ask to save one.

## Design references

Independently written, informed by [codebase-summary](https://github.com/smyrick/skills/blob/main/skills/codebase-summary/SKILL.md), [Microsoft wiki-onboarding](https://github.com/microsoft/skills/blob/main/.github/plugins/deep-wiki/skills/wiki-onboarding/SKILL.md), [GitHub doc-and-modernize](https://github.com/github/awesome-copilot/blob/main/skills/doc-and-modernize/SKILL.md), [domain-modeling](https://github.com/mattpocock/skills/blob/main/skills/engineering/domain-modeling/SKILL.md), and [deepwiki-skill](https://github.com/natsu1211/deepwiki-skill).
