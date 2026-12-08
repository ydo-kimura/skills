# TypeScript Monorepo

Open the canonical repository in its Dev Container. For work that needs isolation, create a dedicated Git worktree before coding. The `docs/` directory is the source of the Fumadocs content.

In the worktree, run:

```sh
pnpm install --frozen-lockfile
pnpm check
pnpm docs:dev
```

If you generated a custom version profile without a lockfile, run `pnpm install` to create it, review the result, and use the frozen command afterward.

To preview the production docs image locally, run `docker compose up --build` from the host. Compose listens on loopback only. Deployment is not configured.

The root `pnpm docs:dev` command starts Fumadocs only. Keep application development commands separate.

## Local scans

Inside the Dev Container, run `pnpm trivy:scan` with no arguments to scan dependency files in the current worktree, including the root `pnpm-lock.yaml`. The command skips installed dependencies, generated files, and other worktrees. This checks filesystem dependencies, not the DevContainer or runtime image. On a fresh checkout, install with `pnpm install --frozen-lockfile` first, or run `sh scripts/trivy-scan.sh` with Trivy installed to scan without invoking pnpm.

```sh
pnpm trivy:scan
pnpm trivy:scan fs apps/docs
pnpm trivy:scan image example-docs:local
pnpm trivy:scan archive .cache/trivy/docs-image.tar
```

Directory targets are relative to the worktree root. A subdirectory scan does not include a lockfile stored outside that directory; use the default for the full pnpm dependency scan. Image mode needs Docker and Trivy on the host and only accepts images already built in the selected daemon. For a scan inside the Dev Container, run `mkdir -p .cache/trivy` and `docker save -o .cache/trivy/docs-image.tar example-docs:local` on the host, then use archive mode. No Docker socket or Docker-in-Docker is required in the Dev Container. All modes use `--ignore-unfixed=true` and exit nonzero on a fixable finding or a scan error. The local command does not build, publish, or deploy an image.
