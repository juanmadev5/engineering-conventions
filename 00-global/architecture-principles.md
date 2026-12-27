---
tags: [global, architecture]
---

# Architecture Principles

Architecture rules that apply to every project, whatever its technology. More specific conventions build on this note and never contradict it.

## Default architecture, not a per-project choice

- The architecture and folder layout are already decided in the project's conventions, and are the same in every project of the same kind.
- **Consistency within a project beats a "better" pattern mid-stream**: every feature follows the same structure. Never add a layer or abstraction the project's conventions don't list, and add one they mark as optional only when its stated condition is met.

## Folder discipline

- **Never create a folder/package that ends up empty.** The folder tree shown in the project's conventions is the *shape* a project converges toward, not a scaffold to stamp out up front — create a folder only at the moment it gets its first file.
- Corollary: never pre-create the full folder tree for a new feature "so it's ready." An empty folder is dead weight or a placeholder someone has to clean up later.
- **The folder tree is closed**: it lists every folder a project may have. Never add another one (`helpers/`, `common/`, `managers/`, `misc/`) or rename one. If a file fits none of them, ask the developer.
- **How to read the folder tree**: `orders` is a sample feature that shows the shape and the file names. Replace it with the real feature's names, and create only the files the task needs, never the sample ones.
- **One main type per file**, in a file named after it, following the name pattern the conventions give for that folder.

## Boundaries & dependencies

- **Dependency direction**: business/domain logic never depends on UI frameworks, transport details, or concrete infrastructure. Infrastructure implements abstractions owned by the consumer/feature, never the other way around.
- **Always depend on an abstraction from the first implementation — testability alone justifies it.** Don't wait for a second real implementation before introducing an interface/abstract class; needing to substitute a test double when unit-testing a consumer is reason enough on its own. Applies at every boundary (operations, repositories, services, external clients) — no carve-out for "it's simple" or "there's only one implementation today." In-memory UI state (the unit that holds a screen's state, a store) is not a boundary and has no interface.
- **Testability drives boundaries**: if a piece of business logic can't be unit-tested without spinning up a database, an HTTP server, or a UI component tree, the boundary is wrong. Keep pure rules separate from I/O and data access.
- **Wrap external systems behind a boundary**: never let an external API's, payment gateway's, or third-party SDK's own field names, shapes, or error codes leak past the layer that talks to it. Define a model this app owns and convert at the edge — if the external service changes its contract, only the adapter changes.
- **Make invalid states unrepresentable**: design types so a value that shouldn't exist can't be constructed, instead of relying on runtime null-checks scattered across consumers (e.g. a dedicated `PaidOrder` with a non-nullable payment timestamp rather than an optional timestamp on every `Order`).
