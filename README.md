# skills-project

Portable Agent Skills for understanding and maintaining codebases.

| Skill | Purpose |
| --- | --- |
| [explain-project](skills/explain-project/) | Read-only codebase explanations for newcomers, architecture readers, and maintainers. 按需生成新人、主干、精简、详细或维护视图。 |
| [power-embedded-c-framework](skills/power-embedded-c-framework/) | 电力嵌入式 C 工程判断，覆盖 FreeRTOS 与 Linux；包含参考资料和测试提示。 |
| [music-video-creator](skills/music-video-creator/) | 歌词音乐视频制作与音频校验。 |

See the [installation guide](skills/explain-project/README.md) for Codex, Claude Code, Cursor, GitHub Copilot, Gemini CLI, and OpenCode. The skill follows the [Agent Skills specification](https://agentskills.io/specification).

安装电力技能时，将整个 `skills/power-embedded-c-framework/` 目录复制到目标项目的 `.agents/skills/` 或 `.claude/skills/` 下，保留子目录结构。安装后可用其中 [test-prompts.json](skills/power-embedded-c-framework/test-prompts.json) 的示例试用。
