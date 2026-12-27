# Engineering Conventions

A personal knowledge base of engineering decisions I've already made — architecture, naming, git hygiene, per-stack conventions — so AI coding agents write code the way I actually want it written instead of improvising a fresh, "reasonable" convention on every project.

## What this is

This is **not** a software application — it's a repository of plain Markdown notes with no dependency manifest or build tooling, accompanied by one portable agent skill (`.agents/skills/engineering-conventions/`) and a standard-library Python helper (`compose.py`) to copy selected notes into a project and keep them synced. "Working on it" means editing notes accurately and keeping them internally consistent.

Every note reflects a decision I've actually made and stand behind — never a generic best-practices checklist copied from somewhere else. Agents follow these notes exactly as written: they never choose a library, a folder, or a pattern on their own. If a rule is missing, that's a question for me, not something for an agent to infer or fill in.

## How an agent should use this repository

1. **Give the agent read access to this directory** (or activate the bundled [engineering-conventions](.agents/skills/engineering-conventions/SKILL.md) skill, which works with any agent supporting `SKILL.md` or able to run Python 3).
2. **During a new project's Spec-Driven Development phase**, ask the per-project questions each stack requires (UI languages, identity provider, REST API, git setup).
3. **Compose the project's conventions verbatim — don't paraphrase the rules by hand.** Run [compose.py](.agents/skills/engineering-conventions/scripts/compose.py):

```bash
python3 .agents/skills/engineering-conventions/scripts/compose.py compose \
  --target /path/to/project \
  --stacks react,aspnet-core
```

This copies **verbatim** only the layers that project uses (`00-global/`, applicable category notes, and the chosen stack folders) into `docs/conventions/base/` with relative links preserved and origin commit tracked in `.conventions-origin.json`, and generates three thin project files:
- `AGENTS.md` — the entry point every agent reads. It has two parts: the **conventions block** (always-on rules, links to the checks that must pass, and the **Before doing X, read Y** table), which `sync` keeps up to date, and the project's own part (name, stacks, and deliberate deviations).
- `CONTRIBUTING.md` — points contributors to `AGENTS.md` and `docs/conventions/`.
- `docs/conventions/project.md` — real paths, per-project answers, reference features to copy, and the **Day-1 mechanical enforcement checklist** (linters, analyzer flags, lockfiles, locale/error-code tests) to wire up during scaffolding.
4. **Fill in `<TODO: ...>` placeholders**, wire up the Day-1 mechanical checks, and run `compose.py verify --target /path/to/project` to confirm zero broken links, zero links escaping the project, and zero manual edits to `docs/conventions/base/` or the conventions block of `AGENTS.md`. It also warns when a `CLAUDE.md` in the project or a folder above keeps Claude Code from reading `AGENTS.md`. From that point the project is completely self-contained.
5. **Sync later when rules here change**: run `compose.py diff --target /path/to/project --patch` to inspect only the upstream changes affecting that project's stacks, then `compose.py sync --target /path/to/project` to update `docs/conventions/base/` and the conventions block of `AGENTS.md`. The rest of `AGENTS.md` (project data and deviations), `CONTRIBUTING.md`, and `docs/conventions/project.md` are never touched. A project whose `AGENTS.md` predates the conventions block needs two marker lines added once; `sync` prints them.

### Reading order (when reading notes directly)

If reading without the skill, read from most general to most specific — each layer adds to the previous one and never contradicts it:

1. **`00-global/`** — every file listed under `00-global/` in [Structure](#structure) below (skip [responsive-design](00-global/responsive-design.md) for non-UI projects).
2. **The category's shared notes** (when applicable):
   - **Web**: [architecture](02-web/architecture.md), [web-conventions](02-web/web-conventions.md), [tailwind-css](02-web/tailwind-css.md), [internationalization](02-web/internationalization.md).
   - **Backend**: [architecture](03-backend/architecture.md), [backend-conventions](03-backend/backend-conventions.md), and (for REST APIs) [rest-api-design](03-backend/rest-api-design.md).
3. **The stack's own folder** — `<stack>.md`, `testing.md`, `error-handling.md`, `code-review.md`, `sources.md`.

This deliberately replaces an earlier version of this system that used Claude Code's `@path` import syntax to pull content live into a project's `CLAUDE.md`. Plain files in `docs/conventions/` plus an open `AGENTS.md` and portable `SKILL.md` work with any coding agent.

## Structure

- `00-global/` — stack-agnostic notes written once and shared by every stack:
  - [architecture-principles](00-global/architecture-principles.md)
  - [engineering-principles](00-global/engineering-principles.md)
  - [code-review](00-global/code-review.md)
  - [testing-principles](00-global/testing-principles.md)
  - [error-handling-principles](00-global/error-handling-principles.md)
  - [responsive-design](00-global/responsive-design.md) *(UI stacks)*
  - [sources-policy](00-global/sources-policy.md)
  - [git-conventions](00-global/git-conventions.md)
  - [dependency-management](00-global/dependency-management.md)
  - [docker](00-global/docker.md)
  - [readme-conventions](00-global/readme-conventions.md)
- `01-mobile/` — [flutter](01-mobile/flutter/flutter.md), [jetpack-compose](01-mobile/jetpack-compose/jetpack-compose.md).
- `02-web/` — shared [architecture](02-web/architecture.md), [web-conventions](02-web/web-conventions.md), [tailwind-css](02-web/tailwind-css.md), [internationalization](02-web/internationalization.md), plus stacks: [angular](02-web/angular/angular.md), [react](02-web/react/react.md).
- `03-backend/` — shared [architecture](03-backend/architecture.md), [backend-conventions](03-backend/backend-conventions.md), [rest-api-design](03-backend/rest-api-design.md), plus stacks: [aspnet-core](03-backend/aspnet-core/aspnet-core.md), [spring-boot](03-backend/spring-boot/spring-boot.md).
- `.agents/skills/engineering-conventions/` — portable [SKILL.md](.agents/skills/engineering-conventions/SKILL.md), manifest & templates (`resources/`), and zero-dependency [compose.py](.agents/skills/engineering-conventions/scripts/compose.py) (`compose`, `diff`, `sync`, `verify`).

Each stack folder bundles exactly five stack-specific notes: `<stack>.md`, `testing.md`, `error-handling.md`, `code-review.md`, and `sources.md`. They add only what's specific to that stack (framework choices, complete folder tree with the files that go in each folder, language examples, tooling, doc-comment format, mocking mechanics, official docs index) and link *up* to the category/global notes.

## How this repository is maintained

- **Every note reflects a decision I've actually made** — a missing rule is a question for me, never something to infer.
- **Frontmatter + cross-links**: each note opens with `--- tags: [...] ---`. Related notes are referenced inline, where actually relevant, via plain relative Markdown links with a display alias — `[git-conventions](00-global/git-conventions.md)` — resolved relative to the file containing the link, so an agent reading raw Markdown can follow the reference with a direct file read, no search needed.
- **New note, renamed file, or new stack** → update both this README's "Structure" section and [stacks.json](.agents/skills/engineering-conventions/resources/stacks.json).
- **Commands live in the stack's notes** (`## Static analysis` in `<stack>.md`, `## Stack` in `testing.md`), never in `stacks.json` or the templates: the generated `AGENTS.md` links to those headings, so renaming one means updating [compose.py](.agents/skills/engineering-conventions/scripts/compose.py).
- **No empty scaffolding**: don't create a new folder or stub note "for later." A folder/note is added at the moment it has real content — the rule in [architecture-principles](00-global/architecture-principles.md), applied reflexively to itself.
- **Single source of truth, no duplication.** A rule lives in exactly one layer (`00-global/`, the category shared notes, or the stack folder); if another note needs it, link to it instead of restating it. Global notes are fully generic: they never name a stack, language, framework, or library, carry no language-specific code, and never point to a category or stack note, not even in general terms; category notes never name individual stacks; stack notes link *up* to category/global notes, never sideways to another stack.

### Why the rules are layered

Three layers preserve both **isolation** (an agent working on one stack never sees code or idioms from a competing stack) and **single source of truth** (a rule is edited in one place, never copied across six folders):

1. `00-global/` holds rules that apply to every stack, with no code examples and no stack names.
2. Category notes (`02-web/*.md`, `03-backend/*.md`) hold rules shared by every stack in that category (feature-first layout, pnpm, Tailwind, i18n, backend layers per feature, SQL migrations, Redis, Testcontainers, REST contract).
3. Each stack folder holds only the delta specific to its language and framework.

### Git

This repository itself is worked directly on `main` with plain, imperative Conventional Commits (`docs: …` for nearly everything, since content here is documentation) — it does not follow the two-branch (`main`/`dev`) workflow that [git-conventions](00-global/git-conventions.md) prescribes for the projects *consuming* this repository. Match the existing commit style (`git log`) rather than that note's prescriptive policy when committing here.

## Why it's public

This lives on my GitHub so it never gets lost — it's the accumulated result of a lot of trial and error — and so anyone curious, a recruiter included, can see exactly how I think about architecture, conventions, and working with AI agents day to day.

Plain, dependency-free Markdown throughout — notes cross-link with relative Markdown links, so it reads fine directly on GitHub or in any editor, no special tooling required.
