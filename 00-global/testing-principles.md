---
tags: [global, testing]
---

# Testing Principles

How a test is written once it's warranted — the same for every stack. *When* a test is mandatory is decided in [engineering-principles](engineering-principles.md)'s `## Testing`. Category and stack `testing.md` notes add libraries, naming formats, examples, and mocking mechanics, and never contradict this note.

## Structure — Given-When-Then

- Every test reads as Given → When → Then, and its body is split into three commented blocks in that order (`// Given`, `// When`, `// Then`), replacing Arrange/Act/Assert.
- Where the framework lets blocks nest (`describe`/`group`), nest by scenario read top-to-bottom as Given → When → Then, with the expectation in the innermost block. Where it doesn't, the test name carries the same structure — exact format is in the stack's `testing.md`.
- One test per scenario — don't cram multiple Given/When combinations and unrelated assertions into a single test.

## Mocking & test boundaries

- **Mock every injected dependency in a unit test** — repositories, services, external clients, clock/time providers, everything the unit under test receives via injection. A unit test never touches a real database, network call, platform channel, or filesystem.
- **Integration tests** exercise real infrastructure — trading mock isolation for confidence that persistence mappings and schemas behave correctly against the real thing. Don't mix the two styles in the same test class.
- **Test observable behavior through the public API, never private implementation details.** For logic, a test that breaks when an internal helper is renamed without changing behavior is testing the wrong thing. For UI/component tests, assert on what the user actually sees (rendered text, roles, accessible labels) for a given state — never private state, internal fields, or CSS classes; state logic has its own unit test.

## Sources

Record any testing-library API verified against official docs in `docs/SOURCES.md` per [sources-policy](sources-policy.md).
