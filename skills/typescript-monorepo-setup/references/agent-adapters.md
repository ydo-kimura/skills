# Agent adapters

Keep repository-wide instructions in `AGENTS.md`. Put shared skills under `.agents/skills/<name>/` with valid [Agent Skills metadata](https://agentskills.io/specification). If a client has a different discovery path, add an adapter to the shared source, not another maintained copy.

| Client      | Rules entry point                 | Skill discovery                                                   | Project MCP settings    |
| ----------- | --------------------------------- | ----------------------------------------------------------------- | ----------------------- |
| Codex       | `AGENTS.md`                       | `.agents/skills/`                                                 | `.codex/config.toml`    |
| Claude Code | `CLAUDE.md` importing `AGENTS.md` | `.claude/skills/`, with relative symlinks to shared skill folders | `.mcp.json`             |
| Gemini CLI  | `GEMINI.md` importing `AGENTS.md` | `.agents/skills/` on versions that support the workspace alias    | `.gemini/settings.json` |

Use `@AGENTS.md` in Claude Code and `@./AGENTS.md` in Gemini CLI. If a client or checkout does not support the discovery path or symlinks, point it explicitly at the shared `SKILL.md`. Launch from the intended worktree root inside the Dev Container.

For a project-scoped OpenWiki server, run the local pinned dependency with `pnpm exec openwiki mcp`. Use a host identifier supported by the installed command if needed, and set `OPENWIKI_TELEMETRY_DISABLED=1`. Keep model selection, secrets, credentials, remote connectors, and workspace trust approvals out of shared config. Verify that each config starts the local stdio server and returns `initialize` and a read-only tool response. Do not claim the client is authorized or connected if only the command was tested.

References: [Codex skills](https://learn.chatgpt.com/docs/build-skills), [Claude Code skills](https://code.claude.com/docs/en/skills), [Gemini CLI Agent Skills](https://geminicli.com/docs/cli/skills/).
