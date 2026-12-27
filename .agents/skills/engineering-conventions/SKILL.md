---
name: engineering-conventions
description: >-
  Bootstrap, sync, and verify project engineering conventions from engineering-conventions.
  Use when initializing a new project's AGENTS.md, CONTRIBUTING.md, and docs/conventions/,
  when syncing an existing project with upstream rule updates from engineering-conventions,
  or when auditing a project's conventions and day-1 mechanical checks.
---

# Engineering Conventions Skill

Automates copying verbatim rules from `engineering-conventions` into a target project and generating a thin, task-routed project overlay — avoiding paraphrasing drift and keeping every consuming project self-contained.

All file lists, task triggers, and day-1 mechanical checks live in [stacks.json](./resources/stacks.json) and are executed by [compose.py](./scripts/compose.py) (Python 3 standard library only, zero external dependencies).

## Workflow 1: Bootstrap a new project

1. **Ask the developer the required per-project questions before generating code** (never assume them):
   - **Web / Mobile**: which UI language(s) the app supports (and for Flutter, whether multi-language i18n is needed).
   - **Backend**: whether it exposes a REST API, and which identity provider issues auth tokens (e.g. Keycloak, Auth0, Entra ID, custom OIDC).
   - **Git**: whether to initialize a git repository and (separately) add a remote.
2. **Run `compose.py compose`** with the project's stacks, pointing at the target project root:

```bash
python3 <engineering-conventions>/.agents/skills/engineering-conventions/scripts/compose.py compose \
  --target <project-root> \
  --stacks <comma-separated-stacks> \
  [--no-rest-api]
```

This creates:
- `docs/conventions/base/` — verbatim copies of only the selected layers (`00-global/`, applicable category notes, and selected stack folders) with relative links preserved intact.
- `docs/conventions/base/.conventions-origin.json` — origin commit SHA, selected stacks, and exact copied file list with SHA-256 hashes.
- `AGENTS.md` — concise entry point with always-on rules, links to the checks that must pass, and a **Before doing X, read Y** trigger table scoped strictly to the project's stacks.
- `CONTRIBUTING.md` — points new contributors at `AGENTS.md` and `docs/conventions/`.
- `docs/conventions/project.md` — project overlay with per-project answers, real paths, reference features, and the **Day-1 mechanical enforcement checklist**.

3. **Fill in the `<TODO: ...>` placeholders** in `<project-root>/AGENTS.md` and `<project-root>/docs/conventions/project.md`:
   - Set the project name and the real service directories.
   - Record the developer's answers to every per-project question.
   - Leave no rule paraphrased or duplicated from `docs/conventions/base/`.
   - Record any exception the developer ordered, and only those, under `## Deliberate deviations` in `AGENTS.md` — **never edit files inside `docs/conventions/base/`**.
4. **Wire up the Day-1 mechanical enforcement checklist** in `docs/conventions/project.md` during initial project scaffolding (linters, `.editorconfig`/Checkstyle rules, lockfiles, `.gitignore`, locale parity test, global error handlers) so tooling catches violations automatically instead of relying on prompt memory. Check off each item as it is verified.
5. **Verify** the generated conventions:

```bash
python3 <engineering-conventions>/.agents/skills/engineering-conventions/scripts/compose.py verify \
  --target <project-root>
```

Confirm exit code `0` (all relative links stay inside the project, `base/` matches its origin SHA-256 hashes, and no `<TODO: ...>` remains; while the developer still owes an answer, `--allow-todo` turns that last check into a warning). Once the first canonical feature is built, link it under `## Reference features` in `docs/conventions/project.md`.

## Workflow 2: Sync an existing project with upstream updates

1. **Inspect what changed** for this project's exact stacks since its origin commit:

```bash
python3 <engineering-conventions>/.agents/skills/engineering-conventions/scripts/compose.py diff \
  --target <project-root> --patch
```

2. **Apply the update** to `docs/conventions/base/` and to the conventions block of `AGENTS.md` (keeps the rest of `AGENTS.md`, `CONTRIBUTING.md`, and `docs/conventions/project.md`):

```bash
python3 <engineering-conventions>/.agents/skills/engineering-conventions/scripts/compose.py sync \
  --target <project-root>
```

3. If `sync` warns that `AGENTS.md` has no conventions block, add the two marker lines it names and run it again. If it reports added or removed notes, check whether `docs/conventions/project.md` needs a new mechanical check.
4. **Verify**:

```bash
python3 <engineering-conventions>/.agents/skills/engineering-conventions/scripts/compose.py verify \
  --target <project-root>
```

## Workflow 3: Audit / verify a project's conventions

Run `compose.py verify --target <project-root>` to confirm:
- No relative link escapes the project or points back to `engineering-conventions`.
- No broken file links or heading anchors exist across `AGENTS.md`, `CONTRIBUTING.md`, and `docs/conventions/`.
- No files inside `docs/conventions/base/`, nor the conventions block of `AGENTS.md`, were edited directly (deviations go in the `## Deliberate deviations` section of `AGENTS.md`).
- No `CLAUDE.md` keeps Claude Code from reading `AGENTS.md`.
- No unresolved `<TODO: ...>` placeholders remain.
