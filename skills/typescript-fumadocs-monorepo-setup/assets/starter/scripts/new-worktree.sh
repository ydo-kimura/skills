#!/bin/sh
# Create a dedicated worktree from the canonical checkout in a Linux DevContainer.
# Usage: sh scripts/new-worktree.sh <type>/<slug> <base-commit-or-ref>
set -eu

die() {
  printf 'new-worktree: %s\n' "$*" >&2
  exit 1
}

[ "$#" -eq 2 ] || die 'usage: new-worktree.sh <type>/<slug> <base-commit-or-ref>'
[ "${MONOREPO_DEVCONTAINER:-}" = 1 ] && [ "$(uname -s)" = Linux ] ||
  die 'run inside the Linux DevContainer (MONOREPO_DEVCONTAINER=1)'
command -v flock >/dev/null 2>&1 || die 'flock is required (util-linux)'
[ -z "${GIT_DIR:-}${GIT_COMMON_DIR:-}${GIT_WORK_TREE:-}${GIT_INDEX_FILE:-}" ] ||
  die 'unset Git environment overrides before launching this helper'

branch=$1
base=$2
[ -n "$base" ] || die 'an explicit base commit or ref is required'
[ "${#branch}" -le 120 ] || die 'branch name exceeds 120 characters'
printf '%s\n' "$branch" | LC_ALL=C grep -Eq '^[a-z][a-z0-9]*/[a-z0-9]+(-[a-z0-9]+)*$' ||
  die 'use a branch such as feat/session-list'
git check-ref-format --branch "$branch" >/dev/null || die 'invalid Git branch name'

root=$(git rev-parse --show-toplevel) || die 'not in a Git checkout'
cd -P "$root"
root=$(pwd -P)
git_dir=$(git rev-parse --absolute-git-dir)
common_dir=$(git rev-parse --path-format=absolute --git-common-dir)
[ "$git_dir" = "$common_dir" ] ||
  die 'run from the canonical checkout, not from a linked worktree'
commit=$(git rev-parse --verify --end-of-options "$base^{commit}") ||
  die 'the base does not resolve to a local commit; fetch separately if needed'

lock=$common_dir/new-worktree.lock
[ ! -L "$lock" ] || die 'refusing a symlinked worktree lock'
exec 9>>"$lock"
flock -w 30 9 || die 'another worktree creation is in progress; retry later'

worktrees=$root/.worktrees
target=$worktrees/${branch%/*}-${branch#*/}
[ ! -L "$worktrees" ] || die 'refusing a symlinked .worktrees directory'
[ ! -e "$worktrees" ] || [ -d "$worktrees" ] ||
  die '.worktrees exists and is not a directory'
git check-ignore -q -- .worktrees/ ||
  die 'add /.worktrees/ to the canonical checkout ignore rules before continuing'
[ -z "$(git ls-files -- .worktrees)" ] ||
  die 'refusing to use a directory with tracked files'
[ ! -e "$target" ] && [ ! -L "$target" ] || die "target already exists: $target"
if git show-ref --verify --quiet "refs/heads/$branch"; then
  die "branch already exists: $branch"
fi

mkdir -p "$worktrees"
# Skip checkout hooks for creation only; no hooks configuration is changed.
# Install project dependencies and initialize hooks separately in the new worktree.
git -c core.hooksPath=/dev/null worktree add --no-track -b "$branch" "$target" "$commit" ||
  die 'Git could not add the worktree; inspect git worktree list before retrying'
[ "$(git -C "$target" symbolic-ref --short HEAD)" = "$branch" ] &&
  [ "$(git -C "$target" rev-parse HEAD)" = "$commit" ] ||
  die 'verification failed; inspect the new worktree before continuing'
printf 'Branch: %s\nBase: %s\nWorktree: %s\n' "$branch" "$commit" "$target"
