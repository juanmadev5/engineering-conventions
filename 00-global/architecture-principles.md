---
tags: [global, architecture]
---

# Architecture Principles

Stack-agnostic architecture rules that apply to every project. Each category or stack note adds its concrete architecture pattern, folder layout, and language-specific examples on top of this note and never contradicts it.

## Default architecture, not a per-project choice

- Each stack's default architecture and folder layout are decided in its category/stack notes — not improvised per project unless that note explicitly says otherwise.
- **Consistency within a project beats a "better" pattern mid-stream**: every feature follows the same structure. Add optional layers/abstractions only when a feature's complexity genuinely warrants them, not as an inconsistent style variation.

## Folder discipline

- **Never create a folder/package that ends up empty.** The folder tree shown in a stack's note is the *shape* a project converges toward, not a scaffold to stamp out up front — create a folder only at the moment it gets its first file.
- Corollary: never pre-create the full folder tree for a new feature "so it's ready." An empty folder is dead weight or a placeholder someone has to clean up later.

## Boundaries & dependencies

- **Dependency direction**: business/domain logic never depends on UI frameworks, transport details, or concrete infrastructure. Infrastructure implements abstractions owned by the consumer/feature, never the other way around.
- **Always depend on an abstraction from the first implementation — testability alone justifies it.** Don't wait for a second real implementation before introducing an interface/abstract class; needing to substitute a test double when unit-testing a consumer is reason enough on its own. Applies at every boundary (operations, repositories, services, external clients) — no carve-out for "it's simple" or "there's only one implementation today."
- **Testability drives boundaries**: if a piece of business logic can't be unit-tested without spinning up a database, an HTTP server, or a UI component tree, the boundary is wrong. Keep pure rules separate from I/O and data access.
- **Wrap external systems behind a boundary**: never let an external API's, payment gateway's, or third-party SDK's own field names, shapes, or error codes leak past the layer that talks to it. Define a model this app owns and convert at the edge — if the external service changes its contract, only the adapter changes.
- **Make invalid states unrepresentable**: design types so a value that shouldn't exist can't be constructed, instead of relying on runtime null-checks scattered across consumers (e.g. a dedicated `PaidOrder` with a non-nullable payment timestamp rather than an optional timestamp on every `Order`).
