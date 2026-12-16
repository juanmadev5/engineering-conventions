---
tags: [global, code-review]
---

# Code Review

Rules for reviewing code in any project — human or agent. Category and stack `code-review.md` notes only add stack-specific checks (performance, stack-specific security, language anti-pattern examples) and never contradict this note.

## Review pass order

Review in this order — earlier passes catch the issues that matter most and can make later passes moot:

1. **Correctness** — does it do what it claims to do? Edge cases, null/undefined handling, off-by-one errors, incorrect conditionals.
2. **Security** — see [Security checklist](#security-checklist) below.
3. **Architecture/consistency** — does it respect [architecture-principles](architecture-principles.md) and the stack's layout/conventions?
4. **Performance** — see the category/stack `code-review.md`.
5. **Tests** — is coverage present where [engineering-principles](engineering-principles.md)'s testing criteria call for it?
6. **Style** — lowest priority, never blocking on its own.

## Severity & approval

- **Blocking**: correctness bugs, security vulnerabilities, magic values, duplicated logic, architecture-boundary violations, broken build/tests, missing error handling at a system boundary.
- **Non-blocking (nit)**: naming preferences, micro-optimizations, suggested comments, pure style.
- Any blocking item open → **request changes**. Only non-blocking comments (or nothing outstanding) → **approve** (nits optional to address).

## Security checklist

Before flagging or clearing a change on security grounds, check it against the current **[OWASP Top 10](https://owasp.org/Top10/2025/)** — fetch the page rather than relying on a remembered list, since categories and examples get revised. Record the lookup in `docs/SOURCES.md` if it shaped a finding.

At minimum, always check for:

- **Broken access control** — missing or incorrect authorization checks per endpoint/route/resource (authentication alone isn't enough).
- **Sensitive data exposure** — secrets, tokens, or credentials hardcoded, logged, or stored insecurely.
- **Missing input validation** at system boundaries (see [engineering-principles](engineering-principles.md)).

Category and stack `code-review.md` notes add only the checks specific to them (injection, XSS, insecure storage, CORS, etc.).

## Anti-patterns to always flag

Flag violations of [engineering-principles](engineering-principles.md) and [architecture-principles](architecture-principles.md), especially:

- God classes/functions/components doing more than one thing (Single Responsibility violation).
- Domain/persistence/API objects leaking across layer boundaries (see the stack's `code-review.md` for examples).
- Premature abstraction — extra internal splitting or indirection with no real boundary or reason to change. **Never** flag a mandatory DI interface as premature just because there's only one concrete implementation today (see [architecture-principles](architecture-principles.md)).
- Non-descriptive callback/lambda parameter names, enums persisted/transmitted by ordinal, complex/nested ternaries, non-English route paths, or comments pointing at docs/tickets/ADRs (all defined in [engineering-principles](engineering-principles.md)).

## Comment format

- One comment per issue: location, the problem, the concrete fix. Don't narrate the whole diff back to the author.
- State the fix, don't just point out the problem — "use a parameterized query here" beats "this looks unsafe."

## Self-review before opening a PR

- Read your own full diff before requesting review — don't rely on CI alone to catch what a human eye would.
- Confirm the stack's static analysis and test suite pass locally (see [engineering-principles](engineering-principles.md)'s Definition of Done).
