# Dev Context System

A personal knowledge base of engineering decisions I've already made — architecture, naming, git hygiene, per-stack conventions — so AI coding agents write code the way I actually want it written instead of improvising a fresh, "reasonable" convention on every project.

## What this is

This is **not** a software project — it's a repository of plain Markdown notes, with no application code, no dependency manifest, and no build/lint/test tooling. "Working on it" means editing notes accurately and keeping them internally consistent.

Every note reflects a decision I've actually made and stand behind — never a generic best-practices checklist copied from somewhere else. If a rule is missing, that's a question for me, not something for an agent to infer or fill in.

## How an agent should use this repository

1. **Give the agent read access to this directory.** It doesn't get imported live into a project — it's a library an agent consults once, at project-definition time.
2. **During a new project's Spec-Driven Development phase**, once the project's shape and stack are understood, use [tech-stack-map](00-global/tech-stack-map.md) to confirm (or pick) the stack.
3. **Read the layers, from most general to most specific** — each layer adds to the one before it and never contradicts it:
   1. **`00-global/`** — every file listed under `00-global/` in [Structure](#structure) below (skip [responsive-design](00-global/responsive-design.md) for non-UI projects; [tech-stack-map](00-global/tech-stack-map.md) was already read in step 2).
   2. **The category's shared notes** (when applicable):
      - **Web**: [architecture](02-web/architecture.md), [web-conventions](02-web/web-conventions.md), [tailwind-css](02-web/tailwind-css.md), [internationalization](02-web/internationalization.md).
      - **Backend**: [architecture](03-backend/architecture.md), [backend-conventions](03-backend/backend-conventions.md), and (for REST APIs) [rest-api-design](03-backend/rest-api-design.md).
   3. **The stack's own folder** — list it (e.g. `ls 01-mobile/flutter/`) and read it in this order: `<stack>.md`, `testing.md`, `error-handling.md`, `code-review.md`, `sources.md`.
4. **Write the project's own conventions from what was read** — its `docs/conventions/` folder with an index, an `AGENTS.md` that gives the reading order, the decisions already made (deliberate deviations included), the commands that must pass and the git rules, and a `CONTRIBUTING.md` that points at both, all with plain relative links and never back at this repository. The conventions are written for that project alone: only the stacks it uses, with its real paths and names, and a reference feature to copy in each "Adding something new" guide. Then **verify against the source notes more than once** that no rule was dropped, weakened, or contradicted along the way. From that point the project is self-contained: no live dependency on this repo, no cross-repo imports. If a rule here changes later, redo the affected part when it's relevant to do so.

This deliberately replaces an earlier version of this system that used Claude Code's `@path` import syntax to pull content live into a project's `CLAUDE.md`. That tied every consuming project to one tool's import mechanism; plain files in `/docs/` work with any agent that can read a directory.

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
  - [tech-stack-map](00-global/tech-stack-map.md) *(decision map, read once per project)*
- `01-mobile/` — [flutter](01-mobile/flutter/flutter.md), [jetpack-compose](01-mobile/jetpack-compose/jetpack-compose.md).
- `02-web/` — shared [architecture](02-web/architecture.md), [web-conventions](02-web/web-conventions.md), [tailwind-css](02-web/tailwind-css.md), [internationalization](02-web/internationalization.md), plus stacks: [angular](02-web/angular/angular.md), [vuejs](02-web/vuejs/vuejs.md), [react](02-web/react/react.md).
- `03-backend/` — shared [architecture](03-backend/architecture.md), [backend-conventions](03-backend/backend-conventions.md), [rest-api-design](03-backend/rest-api-design.md), plus stacks: [aspnet-core](03-backend/aspnet-core/aspnet-core.md), [spring-boot](03-backend/spring-boot/spring-boot.md).

Each stack folder bundles exactly five stack-specific notes: `<stack>.md`, `testing.md`, `error-handling.md`, `code-review.md`, and `sources.md`. They add only what's specific to that stack (framework choices, layout tree, language examples, tooling, doc-comment format, mocking mechanics, official docs index) and link *up* to the category/global notes.

## How this repository is maintained

- **Every note reflects a decision I've actually made** — a missing rule is a question for me, never something to infer.
- **Frontmatter + cross-links**: each note opens with `--- tags: [...] ---`. Related notes are referenced inline, where actually relevant, via plain relative Markdown links with a display alias — `[git-conventions](00-global/git-conventions.md)` — resolved relative to the file containing the link, so an agent reading raw Markdown can follow the reference with a direct file read, no search needed.
- **New note or renamed file** → add the corresponding entry to this README's "Structure" section (and, if it's a new top-level category, describe it there too).
- **No empty scaffolding**: don't create a new folder or stub note "for later." A folder/note is added at the moment it has real content — the rule in [architecture-principles](00-global/architecture-principles.md), applied reflexively to itself.
- **Single source of truth, no duplication.** A rule lives in exactly one layer (`00-global/`, the category shared notes, or the stack folder); if another note needs it, link to it instead of restating it. Global notes never name a stack and carry no language-specific code (except [tech-stack-map](00-global/tech-stack-map.md), whose purpose is picking a stack); category notes never name individual stacks; stack notes link *up* to category/global notes, never sideways to another stack.

### Why the rules are layered

Three layers preserve both **isolation** (an agent working on one stack never sees code or idioms from a competing stack) and **single source of truth** (a rule is edited in one place, never copied across seven folders):

1. `00-global/` holds rules that apply to every stack, with no code examples and no stack names.
2. Category notes (`02-web/*.md`, `03-backend/*.md`) hold rules shared by every stack in that category (feature-first layout, pnpm, Tailwind, i18n, Vertical Slice, SQL migrations, Redis, Testcontainers, REST contract).
3. Each stack folder holds only the delta specific to its language and framework.

### Git

This repository itself is worked directly on `main` with plain, imperative Conventional Commits (`docs: …` for nearly everything, since content here is documentation) — it does not follow the two-branch (`main`/`dev`) workflow that [git-conventions](00-global/git-conventions.md) prescribes for the projects *consuming* this repository. Match the existing commit style (`git log`) rather than that note's prescriptive policy when committing here.

## Why it's public

This lives on my GitHub so it never gets lost — it's the accumulated result of a lot of trial and error — and so anyone curious, a recruiter included, can see exactly how I think about architecture, conventions, and working with AI agents day to day.

Plain, dependency-free Markdown throughout — notes cross-link with relative Markdown links, so it reads fine directly on GitHub or in any editor, no special tooling required.
