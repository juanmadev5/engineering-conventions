---
tags: [global, engineering-principles]
---

# Engineering Principles

Rules that apply to every project, whatever its technology — written once here. More specific conventions build on this note and never contradict it.

## Language

- All code, identifiers, comments, commit messages, and documentation are written in **English**.
- The only exception is user-facing UI text (labels, messages, validation text), which follows the project's target language(s).
- **URLs are not user-facing text.** Route paths, URL slugs, path/query parameter names, route names, and navigation constants are always English, even when the UI is entirely in another language — `/users/:id/edit?page=2`, never `/usuarios/:id/editar?pagina=2`. The only exception is a localized-URL requirement the user explicitly asks for (e.g. per-locale SEO slugs on a public multi-language site); never assume it.
- Semantic codes/keys returned by a backend (e.g. `ERROR_INVALID_CREDENTIALS`) are always English constants — only the mapped UI text is localized.

## Naming

- Every identifier must be understandable **at first glance**, with no need to trace back through the code to figure out what it represents. This includes variables, parameters, and — just as strictly — **callback/lambda parameters** in collection, stream, and reactive chains (`map`/`filter`/`reduce`/`fold`-style).
- Never name a callback parameter after a generic placeholder (`e`, `x`, `el`, `arr`) when a descriptive name is one keystroke away.
- The one broadly accepted exception is a raw numeric index in a tight loop (`i`). Everything else — including nested callback parameters shadowing an outer one — gets a real, descriptive name.
- Avoid generic, content-free names (`data`, `result`, `item`, `obj`, `temp`) whenever a name describing what the value actually represents is available — `pendingOrder`, not `order`, once there's more than one order-shaped value in scope.

## Control flow

- Use **guard clauses**, not nested conditionals: check failure/exit conditions first and return or throw immediately, so the happy path reads top to bottom with no more than one level of nesting.

## No magic values

- Never inline literal strings or numbers that carry meaning (status codes, role names, config keys, thresholds, route paths, storage keys, etc.).
- Always extract them to named constants, or to an enum when the value represents a closed set of options.
- When persisting or transmitting an enum (DB, JSON, local storage, query params), always use its **name** (or a stable string value), never its ordinal/index/numeric value. Ordinals silently break when a member is added, removed, or reordered; names are stable and self-documenting across boundaries.

## DRY

- Duplication is a defect, not a style preference. If the same logic (not just similar-looking code) appears more than once, extract it — a function, a shared component, a base class, a utility module, whatever fits.
- DRY applies to logic and business rules, not to superficial structural similarity. Do not force an abstraction over code that merely looks alike but represents different concerns — that creates false coupling.

## SOLID

Applied together with DRY and [architecture-principles](architecture-principles.md):

- **Single Responsibility**: a class/module/component/function has one reason to change. If describing what something does requires "and", it's a candidate to split.
- **Open/Closed**: extend behavior by adding new code (a new implementation of an interface, a new case), not by modifying working code to special-case a new scenario — especially across module boundaries.
- **Liskov Substitution**: a subtype/implementation must be usable anywhere its base type/interface is expected, without the caller needing to know which concrete type it got. If a caller has to type-check or special-case a specific implementation, the abstraction is wrong.
- **Interface Segregation**: don't force a consumer to depend on methods it doesn't use. Prefer several small, focused interfaces/abstractions over one large one.
- **Dependency Inversion**: high-level/business logic depends on abstractions, not on concrete infrastructure (see [architecture-principles](architecture-principles.md)).

Apply these pragmatically: follow [architecture-principles](architecture-principles.md) for DI interfaces, and split a unit when its responsibilities have distinct reasons to change.

## Comments

- Default to no comments. Code should be self-explanatory through naming. This stays the default for trivial code — getters, direct mappings, anything a well-named signature already explains.
- Write a comment when it captures a **non-obvious why**: a hidden constraint, a workaround for a specific bug/API quirk, a business rule that isn't derivable from the code itself.
- **Exception to "never comment on what"**: add a short doc-comment above a function when it's genuinely complex or abstract enough that a competent reader can't infer its purpose/approach from the name + signature + a read of the body alone:
  - Recursive logic or non-trivial algorithms (backtracking, graph traversal, DP).
  - Multi-step chains of higher-order functions or operators with several transformations stacked.
  - Generic/abstract code (complex generics, reflection, metaprogramming, Strategy/Visitor-style patterns where intent isn't clear without seeing how it's used).
  - Rule of thumb: if describing what the function does in one sentence would require walking through more than 2-3 chained steps, or the function's name doesn't communicate *how* it achieves its result, it qualifies.
  - Format: the language's doc-comment syntax above the declaration — 1-3 lines, summarizing purpose and approach, not a line-by-line narration. Comments inside the function body are still off the table for this case.
- **Never point a comment at a project document** — no `// see docs/auth-flow.md`, `// per the PRD section 2`, `// per RFC-123`, ticket/issue IDs, or any other pointer to a README, spec, ADR, or ticket. Docs and tickets get renamed, moved, or closed; the reference rots silently. Extra context belongs in the PR description or commit message, never baked into source code.

## Conditional expressions

- Avoid the ternary operator except for the simplest case: a single, short condition assigning or returning one of two plain values or variables, with no nested ternary and no compound boolean logic embedded in the condition.
- Once a ternary would embed a compound condition (`&&`/`||`), return something other than a plain literal/variable (a function call, a new object, a side effect), or chain/nest another ternary inside either branch, rewrite it as `if`/`else` (or the language's equivalent) even though it's longer — the goal is readability at a glance, not line count.
- Never nest ternaries. Rewrite as `if`/`else if`/`else`, `switch`/`match`, or a small well-named function.

## Error handling

- Validate and handle errors at system boundaries (user input, external API responses, I/O). Don't add defensive checks for states that are impossible given internal invariants already enforced by the type system or framework.
- Fail loudly in development; degrade gracefully (with proper logging) in production paths that face end users.
- Policy for error shapes, logging, and correlation IDs lives in [error-handling-principles](error-handling-principles.md).

## Testing

- Tests **are mandatory** for delicate business logic: money/billing calculations, complex state transitions, permission/authorization logic, concurrency-sensitive code, and anything where a silent bug would corrupt data or show a user someone else's data.
- For everything else (listing records, editing a name, a CRUD wrapper, glue code), **don't write tests unless the developer asks for them**. The only other tests to write are the ones a convention requires by name (such as a check that two files stay in sync).
- Structure and mocking policy live in [testing-principles](testing-principles.md).

## Definition of done

A task is never "done" just because it behaves correctly or compiles. Before finishing any task/feature, verify every applicable item:

- **Static analysis** — the project's static analysis passes clean, with no new errors or warnings. Never skip it because the change looks small.
- **Tests** — pass locally; if the change touches logic covered by [Testing](#testing), new tests were written.
- **Self-review** — the full diff was read start to finish before calling the task done (see [code-review](code-review.md)).
- **Docs** — the project's README was updated if affected ([readme-conventions](readme-conventions.md)); `docs/SOURCES.md` was updated if a source the conventions don't list was consulted ([sources-policy](sources-policy.md)).
- **Scope check** — the change matches exactly what was asked, with no unrelated edits left in.
- **No residue** — no leftover debug code, commented-out blocks, or unowned TODOs.

## Scope discipline

- Implement what the task requires. Don't add speculative flexibility, extra config options, or abstractions for hypothetical future needs.
- No half-finished implementations: either a feature is complete for its intended scope, or it isn't started.

## Ask vs. assume

- **Follow the conventions exactly as written.** Never replace a rule, library, pattern, folder, or name with one you consider better, more modern, or simpler, and never treat a rule as optional because the task is small.
- **If the conventions don't cover something, or a rule has more than one reading, ask** and wait for the answer.
- **Only the developer authorizes a deviation.** Never record one in `AGENTS.md` on your own initiative.
- **Ask, and don't proceed until answered**, when: the decision is business/domain-specific and not inferable from existing code or conventions (e.g. what should happen when a field is null in a specific business flow); or multiple reasonable interpretations exist with materially different outcomes (breaking vs. additive change, data model shape). Check the project's `AGENTS.md` first — don't ask what's already documented there.
- **Proceed without asking** only when the conventions / `AGENTS.md` already resolve it, or when it's a detail inside a function that follows existing patterns (naming a variable, extracting a duplicate).
- **Never guess an API, method, or parameter** that hasn't been verified against real code or official documentation ([sources-policy](sources-policy.md)) — always check, never fabricate.
