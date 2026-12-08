#!/bin/sh
set -eu

die() {
  printf 'trivy:scan: %s\n' "$*" >&2
  exit 2
}

usage() {
  cat <<'USAGE'
Usage:
  pnpm trivy:scan                    Scan this worktree's dependency files
  pnpm trivy:scan fs DIRECTORY       Scan a directory inside this worktree
  pnpm trivy:scan image IMAGE        Scan a built image on the Docker host
  pnpm trivy:scan archive IMAGE.tar  Scan an image archive without Docker access
USAGE
}

mode=${1:-fs}
case "$mode" in
  -h|--help|help) usage; exit 0 ;;
  fs) [ "$#" -le 2 ] || die 'use fs with at most one directory' ;;
  image|archive) [ "$#" -eq 2 ] && [ -n "$2" ] || die "provide exactly one $mode target" ;;
  *) usage >&2; die "unknown target type: $mode" ;;
esac

command -v trivy >/dev/null 2>&1 ||
  die 'Trivy is not on PATH. Rebuild the Dev Container or install the official CLI on the Docker host.'

root="$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd -P)"
case "$mode" in
  fs)
    input=${2:-.}
    case "$input" in /*) ;; *) input="$root/$input" ;; esac
    target="$(CDPATH='' cd -- "$input" 2>/dev/null && pwd -P)" ||
      die "directory not found: $input"
    case "$target" in
      "$root"|"$root"/*) ;;
      *) die 'choose a directory inside the current worktree' ;;
    esac
    rel=${target#"$root"}
    case "/${rel#/}/" in
      */.worktrees/*|*/node_modules/*|*/.git/*|*/.pnpm-store/*|*/.cache/*|*/.next/*|*/.source/*|*/.turbo/*|*/dist/*|*/out/*|*/captures/*|*/recordings/*)
        die 'choose a source directory, not another worktree or a generated directory' ;;
    esac
    cd "$root"
    exec trivy fs --scanners vuln --ignore-unfixed=true --exit-code 1 --include-dev-deps \
      --skip-dirs '**/.worktrees' --skip-dirs '**/node_modules' --skip-dirs '**/.git' \
      --skip-dirs '**/.pnpm-store' --skip-dirs '**/.cache' --skip-dirs '**/.next' --skip-dirs '**/.source' \
      --skip-dirs '**/.turbo' --skip-dirs '**/dist' --skip-dirs '**/out' \
      --skip-dirs '**/captures' --skip-dirs '**/recordings' "$target"
    ;;
  image)
    case "$2" in -*) die 'image names must not start with a dash' ;; esac
    command -v docker >/dev/null 2>&1 ||
      die 'use image mode on the Docker host or scan an exported image with archive mode'
    docker image inspect "$2" >/dev/null ||
      die 'the image must already exist in the selected Docker daemon'
    exec trivy image --image-src docker --scanners vuln --ignore-unfixed=true --exit-code 1 "$2"
    ;;
  archive)
    file=$2
    [ -f "$file" ] || die "archive not found: $file"
    case "$file" in /*) ;; *) file="$PWD/$file" ;; esac
    exec trivy image --input "$file" --scanners vuln --ignore-unfixed=true --exit-code 1
    ;;
esac
