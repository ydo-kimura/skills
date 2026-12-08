# Starter assets and version profiles

Copy the full skill directory into a compatible agent's skills directory. Run the generator with Python 3.9 or later from the skill directory:

```sh
python3 scripts/bootstrap.py /path/to/new-project --profile resolved-versions.json --with-trivy
```

The generator writes only to a new directory. It does not run Git, install packages, sign in, start containers, or publish anything. Its checked-in [baseline versions](../assets/versions.json) are a tested snapshot, not the latest-release source. Use `--baseline` only when the user opts into that snapshot. The generated project includes:

- A Linux Dev Container with Node.js, TypeScript tooling, pnpm, GitHub CLI, and a worktree helper.
- pnpm workspaces, a frozen baseline lockfile, Turborepo, Biome, Husky, and Fumadocs backed by root Markdown.
- A local Docker image and loopback-only Compose preview.
- Shared agent rules and local OpenWiki configuration for Codex, Claude Code, and Gemini CLI.
- With `--with-trivy`, a scan-only GitHub Actions workflow for docs, the Dev Container, and the optional application Dockerfile at `apps/web/Dockerfile`. It runs daily, excludes unfixed findings, and never pushes or deploys images.

## Override versions

After asking which versions the user requires, populate a fresh JSON profile in the shape of `assets/versions.json`. Resolve every unspecified version from the current stable official releases or the package registry. Verify compatibility across the selected Node, pnpm, Fumadocs, Next.js, React, and TypeScript versions and the target architectures. For Node.js use the newest stable version available in both appropriate pinned image families, unless the user chose LTS, a major line, or a patch. If a newly published package is too young for the repository's release-age gate, explain that rather than disabling the gate. Use `--node`, `--pnpm`, and `--typescript` to override the corresponding exact values in the profile. To change Node.js, supply both matching base-image references with verified SHA-256 digests. Review published tags, supported architectures, and the selected release's dependency compatibility. Both Docker builds fail if their actual Node.js version is different from the selection. For a different Node major, include `"packages": {"@types/node": "<matching exact version>"}` in the profile.

The profile pins GitHub CLI, the local Trivy release and matching image digest, and each direct package through `packages`. If scheduled scanning is selected, it also pins the Dev Containers CLI and both GitHub Actions to commit SHAs. Do not reuse the snapshot's versions merely because a field is not explicitly pinned by the user. For a dependency alias, specify the upstream package version; the generator keeps the alias prefix. A changed Node, pnpm, TypeScript, or package version omits the baseline lockfile: create a new lockfile using `pnpm install` inside the selected Dev Container, review any lifecycle scripts, then verify again with `pnpm install --frozen-lockfile`. No script silently selects another version.

## Run and verify

1. Initialize Git in the generated directory and make the initial commit before creating linked worktrees. Open the canonical repository in its Dev Container.
2. Run `sh scripts/new-worktree.sh feat/first-change HEAD` from the canonical checkout. Supply a known local base; the script does not fetch or clean up. In the new worktree, install dependencies and run `pnpm check`, `pnpm typecheck`, and `pnpm build`.
3. Start the Fumadocs-only server with `pnpm docs:dev`. Run `pnpm trivy:scan` for the current worktree's dependencies, or specify a directory, local image, or image archive. Build and preview the docs runtime with host Docker if requested. To activate the Trivy schedule, review and merge the workflow into the target repository's default branch. GitHub Actions YAML stays outside the Biome gate.
4. Use the templates as input, not as permission to publish or merge. Verify and address scan findings before any deployment. If adding assets to a non-empty repository, inspect and selectively copy what fits instead of using the generator to overwrite.

The Node.js ignore block was sourced from the CC0 [GitHub Node.gitignore template](https://github.com/github/gitignore/blob/8c427eb2060f0249cd285c8c357bfecd8d10ff56/Node.gitignore), also recorded in the asset.
