# Skills

Reusable agent skills in the `SKILL.md` format.

| Skill name | Description |
| --- | --- |
| [Product&nbsp;Naming](skills/product-naming/SKILL.md)&nbsp;&nbsp;&nbsp; | Develop and screen short, distinctive names for products, apps, repositories, and internal tools. |
| [TypeScript&nbsp;Monorepo&nbsp;+&nbsp;Fumadocs](skills/typescript-fumadocs-monorepo-setup/SKILL.md)&nbsp;&nbsp;&nbsp; | Fumadocs-enabled TypeScript monorepo starter with version pinning, a Dev Container, worktree tooling, and optional Trivy scans. |

## Product Naming

Copy the `skills/product-naming` directory into the skills directory of a compatible agent.

Example: “Use the Product Naming skill to propose memorable names for a tool that helps teams review browser interactions together.”

The skill is instruction-only. It bundles no executables and does not require network access. It checks public names externally only when asked; it does not send private briefs or customer details.

See [sources and reuse](skills/product-naming/SOURCES.md) for upstream attribution and [the third-party MIT notice](skills/product-naming/THIRD-PARTY-LICENSE).
