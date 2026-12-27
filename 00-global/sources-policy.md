---
tags: [global, documentation, sources]
---

# Sources Policy

Which documentation an agent may rely on, in every project. The project's conventions include a curated index of official documentation, with the domains that count as official.

## Official documentation only

- **Only the source's own official documentation** — the vendor/maintainer's docs site, the package's own repo (README, wiki, official guide), or a relevant standard/spec.
- **Never** blogs, Medium/dev.to posts, Stack Overflow, random tutorials, or AI-generated summary/aggregator sites — even if one of those turns up first in a search.

## If a source isn't listed in the index

The index covers the libraries/topics the conventions actually name — it isn't exhaustive. If a task needs an official documentation source that isn't listed there:

- Look it up directly — same rule applies: only the vendor/maintainer's own official docs, never a blog/tutorial/Stack Overflow/AI-summary site.
- Record it in that project's own `docs/SOURCES.md` (created the first time it's actually needed, per [architecture-principles](architecture-principles.md)'s "no empty folders" reasoning applied to documentation), grouped by library under a `##` heading, one bullet per source:

```markdown
## some-new-package

- What the page covers: https://...
```
