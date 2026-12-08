#!/usr/bin/env python3
"""Generate a new monorepo from a version profile, without running installers."""
import argparse
import json
import re
from pathlib import Path


SKILL = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL / "assets" / "starter"
DEFAULTS = json.loads((SKILL / "assets" / "versions.json").read_text(encoding="utf-8"))
VERSION = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")
PINNED_IMAGE = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._:/-]*@sha256:[0-9a-f]{64}")
PROJECT_NAME = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def update_json(raw, desired):
    """Change requested strings without losing the template's formatting."""
    prior = json.loads(raw)

    def changes(before, after):
        for key, old in before.items():
            new = after[key]
            if isinstance(old, dict):
                yield from changes(old, new)
            elif old != new:
                label = json.dumps(key) + ": "
                yield label + json.dumps(old), label + json.dumps(new)

    for before, after in changes(prior, desired):
        if raw.count(before) != 1:
            raise ValueError(f"template key is missing or ambiguous: {before}")
        raw = raw.replace(before, after, 1)
    if json.loads(raw) != desired:
        raise ValueError("template values did not render as requested")
    return raw


def version(value, field):
    if not isinstance(value, str) or not VERSION.fullmatch(value):
        raise ValueError(f"{field} must be an exact major.minor.patch version")


def profile_for(args):
    custom = load_json(args.profile) if args.profile else {}
    if not isinstance(custom, dict):
        raise ValueError("profile must be a JSON object")
    unknown = set(custom) - set(DEFAULTS)
    if unknown:
        raise ValueError("unknown profile fields: " + ", ".join(sorted(unknown)))
    if not args.baseline:
        required = {"node", "pnpm", "typescript", "github_cli", "devcontainer_image", "runtime_image", "trivy", "trivy_image", "packages"}
        if args.with_trivy:
            required |= {"devcontainers_cli", "checkout_sha", "trivy_action_sha"}
        missing = required - set(custom)
        missing -= {k for k in ("node", "pnpm", "typescript") if getattr(args, k) is not None}
        if missing:
            raise ValueError("resolve these fields first: " + ", ".join(sorted(missing)))
    profile = DEFAULTS | custom
    if args.baseline and isinstance(custom.get("packages", {}), dict):
        profile["packages"] = DEFAULTS["packages"] | custom.get("packages", {})
    for field in ("node", "pnpm", "typescript"):
        selected = getattr(args, field)
        if selected is not None:
            profile[field] = selected
    for key in ("node", "pnpm", "typescript", "github_cli", "trivy", "devcontainers_cli"):
        version(profile[key], key)
    if int(profile["node"].split(".")[0]) < 22 or int(profile["pnpm"].split(".")[0]) < 11:
        raise ValueError("this template needs Node.js 22 or later and pnpm 11 or later")
    for image in ("devcontainer_image", "runtime_image"):
        if not isinstance(profile[image], str) or not PINNED_IMAGE.fullmatch(profile[image]):
            raise ValueError(f"{image} must include an OCI SHA-256 digest")
        if profile["node"] != DEFAULTS["node"] and profile[image] == DEFAULTS[image]:
            raise ValueError(f"provide a verified {image} when changing the Node.js version")
    if not isinstance(profile["trivy_image"], str) or not PINNED_IMAGE.fullmatch(profile["trivy_image"]):
        raise ValueError("trivy_image must include an OCI SHA-256 digest")
    if profile["trivy"] != DEFAULTS["trivy"] and profile["trivy_image"] == DEFAULTS["trivy_image"]:
        raise ValueError("provide a verified trivy_image when changing the Trivy version")
    packages = profile.get("packages", {})
    if not isinstance(packages, dict):
        raise ValueError("packages must map dependency names to exact versions")
    missing_packages = set(DEFAULTS["packages"]) - set(packages)
    if missing_packages:
        raise ValueError("resolve these direct packages first: " + ", ".join(sorted(missing_packages)))
    for name, selected in packages.items():
        version(selected, name)
    for key in ("checkout_sha", "trivy_action_sha"):
        if not isinstance(profile[key], str) or not re.fullmatch(r"[0-9a-f]{40}", profile[key]):
            raise ValueError(f"{key} must be a full Git commit SHA")
    if profile["node"].split(".")[0] != DEFAULTS["node"].split(".")[0]:
        if packages.get("@types/node", "").split(".")[0] != profile["node"].split(".")[0]:
            raise ValueError("provide a matching @types/node version when changing the Node.js major")
    return profile


def render(profile, project, include_trivy):
    root = load_json(TEMPLATE / "package.json")
    docs = load_json(TEMPLATE / "apps/docs/package.json")
    root.update(name=project, packageManager=f"pnpm@{profile['pnpm']}")
    root["engines"]["node"] = profile["node"]
    root["scripts"]["docs:dev"] = root["scripts"]["docs:dev"].replace("@monorepo-starter/docs", f"@{project}/docs")
    docs["name"] = f"@{project}/docs"
    manifests = [root["devDependencies"], docs["dependencies"], docs["devDependencies"]]
    versions = profile.get("packages", {})
    for name, selected in versions.items():
        if name == "@types/node":
            continue
        targets = [deps for deps in manifests if name in deps and deps[name] != "catalog:"]
        if not targets:
            raise ValueError(f"{name} is not a direct template dependency; use the typescript field for TypeScript")
        for deps in targets:
            prior = deps[name]
            deps[name] = prior.rsplit("@", 1)[0] + "@" + selected if prior.startswith("npm:") else selected

    dev = load_json(TEMPLATE / ".devcontainer/devcontainer.json")
    dev["name"] = project
    dev["features"]["ghcr.io/devcontainers/features/github-cli:1.1.3"]["version"] = profile["github_cli"]
    omit_lock = versions != DEFAULTS["packages"] or any(profile[k] != DEFAULTS[k] for k in ("node", "pnpm", "typescript"))
    files = {}
    for item in sorted(TEMPLATE.rglob("*")):
        if not item.is_file():
            continue
        relative = item.relative_to(TEMPLATE).as_posix()
        if relative == "pnpm-lock.yaml" and omit_lock:
            continue
        data = item.read_text(encoding="utf-8")
        if relative == "package.json":
            data = update_json(data, root)
        elif relative == "apps/docs/package.json":
            data = update_json(data, docs)
        elif relative == ".devcontainer/devcontainer.json":
            data = update_json(data, dev)
        elif relative in ("Dockerfile", ".devcontainer/Dockerfile"):
            image = "runtime_image" if relative == "Dockerfile" else "devcontainer_image"
            data = data.replace(DEFAULTS[image], profile[image], 1)
            data = data.replace("EXPECTED_NODE_VERSION=" + DEFAULTS["node"], "EXPECTED_NODE_VERSION=" + profile["node"], 1)
            data = data.replace("pnpm@" + DEFAULTS["pnpm"], "pnpm@" + profile["pnpm"], 1)
            if relative == ".devcontainer/Dockerfile":
                data = data.replace(DEFAULTS["trivy_image"], profile["trivy_image"], 1)
                data = data.replace("EXPECTED_TRIVY_VERSION=" + DEFAULTS["trivy"], "EXPECTED_TRIVY_VERSION=" + profile["trivy"], 1)
            data = data.replace("@monorepo-starter/docs", f"@{project}/docs")
        elif relative == "turbo.json":
            data = data.replace("@monorepo-starter/docs", f"@{project}/docs")
        elif relative == "pnpm-workspace.yaml":
            data = re.sub(r"(?m)^  typescript: .+$", f"  typescript: {profile['typescript']}", data)
            if "@types/node" in versions:
                data = re.sub(r'(?m)^  "@types/node": .+$', f'  "@types/node": {versions["@types/node"]}', data)
        files[relative] = (data, item.stat().st_mode & 0o777)
    if include_trivy:
        yaml = (SKILL / "assets" / "optional" / "trivy.yml").read_text(encoding="utf-8")
        yaml = yaml.replace("monorepo-starter-", project + "-")
        yaml = yaml.replace("version: 'v" + DEFAULTS["trivy"] + "'", "version: 'v" + profile["trivy"] + "'")
        yaml = yaml.replace("@devcontainers/cli@" + DEFAULTS["devcontainers_cli"], "@devcontainers/cli@" + profile["devcontainers_cli"])
        for action, field in (("actions/checkout", "checkout_sha"), ("aquasecurity/trivy-action", "trivy_action_sha")):
            if profile[field] != DEFAULTS[field]:
                yaml = re.sub(rf"(?m)(uses: {re.escape(action)}@)[0-9a-f]{{40}}[ \t]*(?:#[^\n]*)?$", rf"\g<1>{profile[field]}", yaml)
        files[".github/workflows/trivy.yml"] = (yaml, 0o644)
    return files, omit_lock


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="a new directory; existing paths are never overwritten")
    parser.add_argument("--name", help="lowercase kebab-case package name (defaults to destination name)")
    parser.add_argument("--profile", type=Path, help="JSON resolved versions and verified image pins")
    parser.add_argument("--baseline", action="store_true", help="explicitly use the bundled tested snapshot")
    parser.add_argument("--node", help="exact Node.js version")
    parser.add_argument("--pnpm", help="exact pnpm version")
    parser.add_argument("--typescript", help="exact TypeScript version")
    parser.add_argument("--with-trivy", action="store_true", help="include the daily scan-only GitHub Actions workflow")
    args = parser.parse_args()
    if args.profile is None and not args.baseline:
        parser.error("provide a resolved --profile or explicitly choose --baseline")
    project = "monorepo-starter" if args.name is None else args.name
    if args.name is None and PROJECT_NAME.fullmatch(args.destination.name):
        project = args.destination.name
    if len(project) > 50 or not PROJECT_NAME.fullmatch(project):
        parser.error("name must be lowercase kebab-case (at most 50 characters)")
    try:
        profile = profile_for(args)
        files, omit_lock = render(profile, project, args.with_trivy)
        args.destination.mkdir(parents=True, exist_ok=False)
        for relative, (content, mode) in files.items():
            output = args.destination / relative
            output.parent.mkdir(parents=True, exist_ok=True)
            with output.open("x", encoding="utf-8", newline="\n") as f:
                f.write(content)
            output.chmod(mode)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Generated {project} with Node.js {profile['node']}, pnpm {profile['pnpm']}, TypeScript {profile['typescript']}.")
    print("No dependencies were installed. Initialize Git and run " +
          ("pnpm install to generate a new lockfile." if omit_lock else "pnpm install --frozen-lockfile.") +
          " Run the install inside the chosen Dev Container.")
    print("Trivy: " + ("included (scan only)." if args.with_trivy else "not enabled."))


if __name__ == "__main__":
    main()
