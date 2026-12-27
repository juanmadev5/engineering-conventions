---
tags: [global, dependencies]
---

# Dependency Management

Applies to every project, whatever its technology — how a dependency is chosen, versioned, and kept up to date.

## Before adding a new dependency

- **Never add a dependency the project's conventions don't name without the developer's approval.** Propose it with the result of the checks below, and wait for the answer.
- **Check an existing dependency doesn't already solve it.** Adding a second library for something already covered is duplication at the dependency level.
- **Maintenance is active.** Recent commits/releases, issues getting responses — not a project that has gone quiet for a year or more.
- **No commercial or paid licenses, ever.** Never add a library, package, tool, or image that requires a commercial license or a per-seat/per-usage fee — including one that was free in an earlier version and went paid in a later one (check the license of the exact version being added, not just the project's reputation). If the only good option is commercial, propose a free alternative or write the code; don't ask for an exception.

## Versioning

- **Never use a version range that allows a major version bump**, since that's where breaking changes live. Whether manifests use exact versions or minor/patch ranges is fixed in the project's conventions.
- **Always commit the lockfile** (or verified resolved dependency manifest) so installs are reproducible across machines and CI.
- **Pin the package manager / build tool version** per project (and use the same version in its Dockerfile).
- Bumping a major version is a deliberate, reviewed change (read the changelog, check breaking changes) — never an incidental side effect of a routine update or restore.

## Keeping dependencies current

- Run vulnerability and staleness checks with the ecosystem's native tooling, manually or in CI.
- No centralized dependency-update bot or scanning service across projects at this point — a deliberate choice, not an oversight.
