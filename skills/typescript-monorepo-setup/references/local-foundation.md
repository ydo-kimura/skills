# Local foundation

## Workspace ownership

```text
.devcontainer/   # container definition, dependencies needed outside pnpm
apps/docs/      # Fumadocs app
docs/           # authoritative Markdown/MDX source; no generated mirror
packages/       # reusable code once there are concrete consumers
openwiki/       # optional generated implementation index
```

Declare workspace globs, any shared version ranges, and the pnpm supply-chain policy in `pnpm-workspace.yaml`. Prefer exact tool versions and a single generated lockfile. If pnpm reports that a version is inside the minimum release age, choose a compatible mature release or obtain approval for a narrow, documented exception. Do not commit an auto-generated exclusion just to make the install pass. Verify installation without the unintended exception. Treat dependency lifecycle scripts as code: approve a specific script only when necessary and verified; confirm the binaries still work with unwanted scripts disabled.

A devcontainer's base image may supply TypeScript globally; project builds should use the compatible compiler declared in the workspace. Check peer ranges before combining a TypeScript linter with a newer compiler. When working on a new Dev Container version, preserve any running shared work environment. A separate validation build or container can prove the new image without interrupting parallel work.

## Fumadocs and Turborepo

For a Fumadocs MDX version that supports the macro API, a typical root collection in `apps/docs/lib/source.ts` is:

```ts
import { loader } from "fumadocs-core/source";
import { defineDocs } from "fumadocs-mdx/macro";

const collection = defineDocs({
  dir: "../../docs",
  docs: { postprocess: { includeProcessedMarkdown: false } },
});

export const source = loader({
  baseUrl: "/docs",
  source: collection.toFumadocsSource(),
});
```

Check the options against the installed version. Processed Markdown can emit a runtime import relative to the content file; with pnpm and docs outside the viewer, that importer might not resolve viewer-only dependencies. Disable processed Markdown when it is not used and verify the build. If it is required, give the source an explicit dependency boundary instead of making hidden imports work by hoisting.

For a Next.js docs app, include `$TURBO_ROOT$/docs/**` as an input alongside `$TURBO_DEFAULT$`, and cache the relevant app outputs (for example `.next/**` without `.next/cache/**`). Keep dev tasks persistent and uncached. Explicitly set an in-worktree cache directory if Turbo would otherwise share the checkout's default cache, and scope app-specific build outputs and docs inputs to the docs task. Keep remote caching off unless approved. Source and search should work without publishing the project, uploading docs, or downloading build-time fonts.

## Local checks

- Use supported formatter and staged globs. With Biome 2.6, enable front-matter parsing, preserve prose wrapping when requested, and disable embed formatting to leave examples unchanged. For the equivalent of markdownlint MD001 and MD040, enable `nursery.useConsistentHeadingLevel` and `nursery.useFencedCodeLanguage` explicitly and verify both reject a bad fixture. Avoid a second tool if all required rules are covered. Keep MDX validation in the Fumadocs build.
- When checking YAML, enable the desired YAML rules (for example, `nursery.noDuplicateMapKeys`) and match both extensions. If GitHub Actions YAML is excluded, explicitly exclude the workflow and composite-action YAML paths, not all files under `.github/`. Generic YAML linting does not validate GitHub Actions semantics. Verify any tracked generated lockfile with a frozen install; do not reformat it.
- Initialize Husky with the worktree's `prepare` script and verify `core.hooksPath` plus the generated pre-commit hook. A sibling worktree can share Git configuration without sharing generated hooks or `node_modules`; do a frozen install in each. Use a disposable fixture to prove the hook formats an intended staged file and rejects an intentional lint failure. Do not skip verification with `--no-verify`. If the staged hook tool uses the shared Git stash, serialize that hook across worktrees with a lock under the absolute Git common directory. Leave edits and builds parallel. Exclude generated wiki and vendored integration files from staged checks and repo-wide formatting.
- Test `gh --version`, GitHub identity, the intended repository, and only the intended project. Use interactive sign-in or inject an existing approved token into the process at runtime. Do not mount a personal credential store or set a persistent token by default. Do not run the sign-in flow or change scopes just by applying this skill.
- For OpenWiki, test the pinned CLI and the repository-scoped MCP process with `initialize` and `tools/list` without calling a model or importing external sources. If the installer points the client at a global binary but the tool is a local dependency, use the workspace package manager to invoke the pinned executable instead. Keep a generated wiki distinct from reviewed requirements. If generation has not run yet, say so.

## Docker hosting

Keep the production image separate from the TypeScript Dev Container. For Next.js standalone output in a monorepo, set the tracing root to include the workspace, copy standalone output and static assets to their expected paths, and run the generated server as a non-root user. The build must include the canonical docs even if the app lives in a different package. Verify local HTTP serving and assets with loopback-only publication; ask separately before any external deployment or publication. Do not mount the host Docker socket into the AI workspace. Use a host build or a dedicated builder rather than running another privileged Docker daemon for ordinary hosting.

## Scheduled image scans

When requested, use a scan-only GitHub Actions workflow on a hosted runner. Build separate docs runtime, Dev Container (including Features), and deployable app images; report app images without a Dockerfile as not scanned. Fail when a configured image cannot build or scan. Scan mounted workspace dependencies separately if required; image scans do not include them.

Pin Actions and Trivy. Use read-only repository permissions, no image push, and no deployment. Apply `--ignore-unfixed=true` only when requested; an excluded vulnerability is not an assertion of safety. Report a local build and scan separately from a hosted run and confirm that the workflow is on the default branch before describing its schedule as active.

## References

- [Dev Container images](https://github.com/devcontainers/images/tree/main/src/typescript-node) and [official features](https://github.com/devcontainers/features)
- [pnpm workspaces](https://pnpm.io/workspaces) and [catalogs](https://pnpm.io/catalogs)
- [Turborepo configuration](https://turborepo.dev/docs/reference/configuration)
- [Fumadocs collections](https://www.fumadocs.dev/docs/mdx/collections)
- [Biome language support](https://biomejs.dev/introduction/language-support/)
- [Husky setup](https://typicode.github.io/husky/get-started.html)
- [GitHub CLI Projects](https://cli.github.com/manual/gh_project)
- [OpenWiki](https://github.com/langchain-ai/openwiki)
