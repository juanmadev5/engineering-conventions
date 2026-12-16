---
tags: [global, dependencies]
---

# Dependency Management

Applies to every project, regardless of stack — how a dependency is chosen, versioned, and kept up to date.

## Before adding a new dependency

- **Check an existing dependency doesn't already solve it.** Adding a second library for something already covered is duplication at the dependency level.
- **Maintenance is active.** Recent commits/releases, issues getting responses — not a project that has gone quiet for a year or more.
- **No commercial or paid licenses, ever.** Never add a library, package, tool, or image that requires a commercial license or a per-seat/per-usage fee — including one that was free in an earlier version and went paid in a later one (check the license of the exact version being added, not just the project's reputation). If the only good option is commercial, find an alternative or write the code; don't ask for an exception.
- If a dependency fails any of these, it's a question for the developer, not a judgment call to make silently.

## Versioning

- **Never use a version range that allows a major version bump**, since that's where breaking changes live. Whether manifests use exact versions or minor/patch ranges depends on the ecosystem and is specified in the category/stack note.
- **Always commit the lockfile** (or verified resolved dependency manifest) so installs are reproducible across machines and CI.
- **Pin the package manager / build tool version** per project (and use the same version in its Dockerfile).
- Bumping a major version is a deliberate, reviewed change (read the changelog, check breaking changes) — never an incidental side effect of a routine update or restore.

## Keeping dependencies current

- Run vulnerability and staleness checks with each ecosystem's native tooling (named in the category/stack note), manually or in CI.
- No centralized bot/service (Snyk, Dependabot, Renovate) across projects at this point — a deliberate choice, not an oversight, changeable per project if context calls for it.
