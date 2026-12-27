---
tags: [backend, conventions]
---

# Backend Conventions

Shared conventions for **every** backend project, building on `00-global/` and [architecture](architecture.md). Each backend stack's folder adds only its framework-specific mechanisms and tooling.

## Configuration & secrets

- The base config file is committed and holds only non-secret defaults. Environment-specific variants hold real values (connection strings, credentials, API keys): they are listed in `.gitignore` and **never committed** (see [git-conventions](../00-global/git-conventions.md)). In containers, the same keys are passed as environment variables.
- The API's **`README.md` documents a configuration template** covering every expected key with placeholder values, so a developer or agent can copy and fill in local values without guessing ([readme-conventions](../00-global/readme-conventions.md)).
- All configuration access goes through typed config classes in `configuration/` — never raw config lookups scattered through feature code.

## Dependencies & conventions

- **Exact dependency versions only** — never version ranges (see [dependency-management](../00-global/dependency-management.md)). Each stack note names its lockfile/manifest mechanism and vulnerability-check command.
- **Explicit endpoint routes, no exceptions**: every HTTP method attribute/annotation gets an explicit route template/path — never left bare relying only on the class-level route. Route templates in controller attributes/annotations are framework idiom and stay there; route paths built or used anywhere else in code are constants.
- **Enums**: serialized as `UPPER_SNAKE_CASE` strings on the wire ([rest-api-design](rest-api-design.md)), and stored in the database by the constant's name exactly as the code declares it, in a column with a `CHECK` constraint.

## Authentication & authorization

- Use the framework's built-in authentication/authorization support — never a custom auth scheme.
- **Which identity provider issues tokens (Keycloak, Auth0, Entra ID, a project's own OIDC server, etc.) is a per-project decision**, not fixed here — point the framework's OIDC/JWT validation at whichever issuer/metadata endpoint the developer specifies.
- **Where the token travels**: a web client's token goes in a cookie the API sets at login (`httpOnly`, `Secure`, `SameSite=Lax`), never in a response body the browser can read; every other client sends `Authorization: Bearer`. Both go through the same JWT validation. An API that accepts the cookie enables the framework's CSRF protection.

## Data access & migrations

- An operation never uses the ORM context/entity manager directly — it depends on the repository interface owned by its feature.
- Table and column names follow PostgreSQL `snake_case`.
- **Schema changes never go through ORM-generated migrations or auto-DDL.** Every SQL database backend uses hand-written, versioned SQL scripts (`V{number}__{description}.sql`, with a three-digit, zero-padded and strictly sequential number) — mandatory, not a per-project choice:
  - Until the first production deploy, the schema lives in a single initial script (`V001__schema.sql`) that may be edited in place (recreate local databases afterwards). From that deploy on, a shipped script is never edited — every schema change is a new script.
  - Migrations run at startup gated behind a config flag so they can be disabled per environment/replica, and must be concurrency-safe when multiple replicas start simultaneously.
  - ORM entity mappings describe the existing schema created by the SQL scripts; they never generate one.

## Caching

**Redis** is the default caching store:

- Every cached entry has an explicit TTL appropriate to how stale the data may be — no un-expiring entries.
- Redis is a cache, not a system of record — never store data there that doesn't also exist in, or can't be rebuilt from, Postgres.

## Validation & request flow

- A well-formed request that fails validation returns **`422 Unprocessable Entity`** ([rest-api-design](rest-api-design.md#status-codes-carry-meaning)), not `400`.
- Per-field validation codes are derived in **one single place** from the rule/constraint that failed — never hand-written per validator or DTO.
- **No mediator library.** Controllers inject the feature's service directly via constructor injection through its interface.
- Every operation (a public method of a feature service) runs behind **one cross-cutting logging wrapper** (decorator/aspect) that logs start, outcome, and duration without logging boilerplate in the operation. Requests and responses decide which of their fields are safe to log.

## Error handling & logging

Builds on [error-handling-principles](../00-global/error-handling-principles.md):

- One central exception handler maps exceptions to **RFC 7807 `ProblemDetails`** responses carrying the stable codes required by [rest-api-design](rest-api-design.md#consistent-error-responses).
- Structured logging uses console and daily-rolling file outputs with parameterized messages / named properties.
- Correlation ID: server side of `X-Correlation-Id`, generated early in the pipeline when absent and attached to request log context.

## Testing

Builds on [testing-principles](../00-global/testing-principles.md):

- **Testcontainers** for integration and E2E tests needing real Postgres/Redis — never a shared manual-dev instance. Each test class/fixture owns ephemeral containers so tests stay isolated and reproducible everywhere, CI included.
- Three test tiers, by what they need:
  - **Unit tests**: organized by feature (or area outside features) without mirroring inner layer folders. Repositories and other dependencies are mocked. Exercise business rules directly (e.g. given five units in stock, reserving six fails and leaves five available).
  - **Integration tests**: schema, ORM mappings, repositories, and external clients against real containers.
  - **End-to-end API tests**: business flows across features and the cross-cutting HTTP contract (status codes, public response fields, access rules, error shape, pagination, OpenAPI). Start the whole API in-process, call it only through HTTP against real containers, authenticate through the real login, and pin time with a replaceable time/clock abstraction. Whatever unit or integration tests cover cheaply stays there.
- **Atomic writes & rollback tests**: apply SQL migrations to a Testcontainers PostgreSQL database and exercise the real operation against it, asserting persisted state outside the operation's transaction/scope.

For example, given a unique order reference, commit a product with five units and an existing order with reference `ORD-001` as setup. Run each scenario from this initial state:

| Operation | Expected persisted state |
| --- | --- |
| Create `ORD-002` for two units. | Stock is three and the new order exists. |
| Create another `ORD-001` for two units. Assert that the database rejects the duplicate reference during save or commit. | Stock is five and exactly one order has reference `ORD-001`. |

To exercise rollback of an earlier write specifically, use a failure that occurs after that write has reached the database. An ORM may issue the failing insert first, in which case the duplicate-reference scenario verifies the final state without exercising that ordering.

## Code review — backend

Adds to [code-review](../00-global/code-review.md):

- **Performance**: N+1 queries, unnecessary loops/allocations, unpaginated large payloads.
- **Security**: SQL/NoSQL/command/LDAP injection (unparameterized or string-concatenated queries) and CORS/CSRF misconfiguration.
- **DTO boundary**: every operation binds and returns DTOs for its HTTP bodies; flag persistence entities exposed by a controller.

## Shared official sources

Consult alongside the stack's own `sources.md` ([sources-policy](../00-global/sources-policy.md)):

- **RFC 7807** — Problem Details for HTTP APIs: <https://www.rfc-editor.org/rfc/rfc7807>
