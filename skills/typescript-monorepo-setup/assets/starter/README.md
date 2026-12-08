# TypeScript Monorepo

Open the canonical repository in its Dev Container. For work that needs isolation, create a dedicated Git worktree before coding. The `docs/` directory is the source of the Fumadocs content.

In the worktree, run:

```sh
pnpm install --frozen-lockfile
pnpm check
pnpm dev
```

If you generated a custom version profile without a lockfile, run `pnpm install` to create it, review the result, and use the frozen command afterward.

To preview the production docs image locally, run `docker compose up --build` from the host. Compose listens on loopback only. Deployment is not configured.
