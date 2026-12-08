---
name: typescript-monorepo-setup
description: Bootstrap or standardize a TypeScript application repository with a pinned Dev Container, pnpm workspaces, Turborepo, and local Fumadocs. Use for development foundations and shared coding-agent workflows, not for implementing product features or publishing an app.
---

# TypeScript Monorepo Setup

## Ask before scaffolding

Ask one short question covering only unresolved choices: the target repository and which versions (or LTS/major lines) the user wants for Node.js, pnpm, TypeScript, or other tools, and whether to include the scan-only Trivy workflow. Do not ask again for requirements already supplied. Use exact requested versions; for everything the user leaves unspecified, look up the newest compatible stable release at generation time. Exclude previews. Resolve and verify OCI image digests for the selected exact Node.js version. Explain any compatibility or supply-chain conflict instead of silently changing a requested version. Use the bundled snapshot only when explicitly chosen.

## Build the foundation

1. Read the target repository's `AGENTS.md`, manifests, and existing container configuration. Preserve approved runtimes, package managers, worktree rules, and access boundaries. If using a dedicated worktree, resolve and verify the base before editing. Never replace a working checkout to bootstrap another.
2. Pin a compatible TypeScript Dev Container, Node.js version, and pnpm version. Prefer the maintained `typescript-node` variant and a verified OCI index digest covering the target architectures. Install the GitHub CLI as a pinned Feature when required. Do not install agent clients or add credentials without authorization.
3. Use `apps/*` for runnable apps and `packages/*` for shared code. Keep one root lockfile. Each package explicitly declares what it consumes. Use `workspace:*` for private local packages and a pnpm catalog for versions shared across real consumers. Start with local Turbo caching.
4. Put the Fumadocs app in `apps/docs/`. Keep the canonical content in `docs/`, not a second copy inside the app. Make content outside the app part of the Turbo cache inputs. Verify the actual docs render before reporting a working site.
5. Use Biome for supported languages and enable the requested Markdown rules explicitly. Keep MDX validation in the docs build rather than treating MDX as plain Markdown. If using Husky, check staged files and initialize hooks separately in each worktree. Use the official GitHub Node.js ignore template with a source URL, then append a clearly separated project section.
6. Put shared repository rules in `AGENTS.md` and portable skills in `.agents/skills/`. Add thin adapters only for the requested agent clients. No client-specific settings file should be the sole source of shared rules. If using OpenWiki, pin it at the workspace, use the worktree root, and keep generated implementation notes separate from reviewed specs.

Use [the implementation reference](references/local-foundation.md) for the configuration details and acceptance checks. Use [the agent adapters reference](references/agent-adapters.md) when adding client discovery or MCP configuration.

## Reuse the starter

For a new repository, read [Starter assets and version profiles](references/starter.md) and use `scripts/bootstrap.py` to generate an isolated project from the bundled assets. Pass a resolved version profile containing the user's pins and the current stable selections, or use the bundled snapshot only by request. Never fall back silently. Add `--with-trivy` to include scan-only GitHub Actions. For an existing repository, adapt only the needed assets after reviewing its rules.

## Verify and hand back

Run a frozen install and the lint, format, type, build, and hook checks relevant to the change. When adding hosting, boot the separate runtime image without mounting the checkout and verify a real docs route and a static asset. Do not add Docker-in-Docker, a host Docker socket, a registry push, deployment, or publishing to solve local hosting. Add scan-only CI only when requested. Separate local proof from hosted runs and confirmed permissions from missing credentials.
