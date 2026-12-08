# Repository guidance

- Read existing changes and agree on the work scope before editing. Keep the original checkout intact. Do development, dependency installation, checks, and commits in a dedicated worktree inside the Linux Dev Container.
- Create a worktree from the canonical checkout using `sh scripts/new-worktree.sh <type>/<slug> <explicit-base>`. Fetch or resolve the base separately. Do not put a worktree inside another worktree.
- Use one writer for shared config and the root lockfile. Keep dependency installation and built outputs local to each worktree. Verify finished work before removal; preserve uncommitted work and do not force-delete.
- Keep docs in `docs/`. Put runnable apps in `apps/*` and genuinely shared code in `packages/*`. Declare each dependency at its consumer; connect local packages with `workspace:*`.
- Run `pnpm check`, `pnpm typecheck`, and `pnpm build` when relevant. Start OpenWiki from the selected worktree; do not put credentials or internal data in generated indexes. Do not enable deployment or external publishing without authorization.
