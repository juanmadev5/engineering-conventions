---
tags: [backend, spring-boot, java, maven]
---

# Spring Boot

Alternative default backend to [aspnet-core](../aspnet-core/aspnet-core.md) for any project that needs a dedicated backend — see [tech-stack-map](../../00-global/tech-stack-map.md). Pick whichever of the two matches the team/project's existing language ecosystem; neither is a "smaller" or "bigger" choice than the other, they're equivalent defaults in different languages.

## Build tool

- **Maven**, always — never Gradle. Applies to every Spring Boot project, no exceptions.
- `pom.xml` is the single source of truth for dependencies/plugins; no mixing in a `build.gradle` alongside it.
- Standard lifecycle: `mvn compile`, `mvn test`, `mvn package`, `mvn verify` — scripts/docs/CI reference these, never a wrapper that hides which one is actually running.

## Project structure

Use [Vertical Slice Architecture](architecture-principles.md) in one Spring Boot Maven module. Group endpoints by feature using `@RestController` classes with class-level request mappings. For example, the orders feature owns its controller and entity. At the feature root there are only controllers and operations. An operation with files of its own (request, response) gets a package with all of them; everything else the operations share (entities, enums, responses, repository interfaces, rules, exceptions) goes in the feature's `shared/`. A feature with neither operations nor a controller of its own keeps its files directly in its package. There is no central repositories package.

```text
pom.xml
src/main/java/com/example/api/
  ApiApplication.java
  orders/
    OrdersController.java
    CancelOrder.java
    CancelOrderService.java
    create/
      CreateOrder.java
      CreateOrderService.java
      CreateOrderRequest.java
    shared/
      Order.java
      OrderResponse.java
      OrderRepository.java
src/main/resources/db/migration/
src/test/java/com/example/api/
  orders/CancelOrderTest.java
  e2e/
```

- **`ApiApplication` only bootstraps**: wiring lives in `@Configuration` classes.
- **Every package follows its folders**, enforced at build time (see [Static analysis](#static-analysis)).

## Where each thing goes

Go down the list and stop at the **first** question answered with yes. It decides the package under the application's root package. Each package is created only when it has a file.

| # | Question about the new code | Folder |
| --- | --- | --- |
| 1 | Is it a SQL schema change? | `src/main/resources/db/migration/` |
| 2 | Does it define or read a setting from `application.yml` or the environment? | `configuration/` |
| 3 | Does it declare beans or wire something at startup? | `composition/` — a `@Configuration` may instead stay next to what it wires |
| 4 | Is it a background job that runs on a timer (`@Scheduled`)? | `scheduling/` |
| 5 | Is it a dependency health check (`HealthIndicator`)? | `health/` |
| 6 | Does it turn exceptions into HTTP errors, or define a code for that response? | `errorhandling/` |
| 7 | Does it decide, for the API as a whole, who the caller is or what they may do? An access rule of one business area does not count | `security/` |
| 8 | Does it talk to an external system other than the application database, or wrap a technical library? | `infrastructure/<area>/` |
| 9 | Is it JPA code common to several features (base entities, converters, naming strategy)? | `persistence/` |
| 10 | Is it a validation constraint that applies to any feature? | `validation/` |
| 11 | Is it request logging (correlation ID) or a log setting? | `logging/` |
| 12 | Is it a helper that keeps no state, knows no feature type, encodes no business rule and touches no database or external system? Yes even if only one feature uses it | `utils/` |
| 13 | Does it belong to one business area? | `<feature>/` |
| 14 | Is it a contract or type that several features rely on and none of them owns? | `shared/` |

If no question gets a yes, ask the developer instead of picking a folder or creating a new one.

Cases that look like two packages at once:

- **A type of one feature that other features also use** stays in its owner's feature. Being used elsewhere never moves it to `shared/`.
- **An interface and its implementation**: the interface goes where its consumer is (the owning feature, or `shared/` when it has no owner); an implementation that uses an external system goes in `infrastructure/`.
- **An exception**: raised by one feature, in that feature; raised by one guard or client, next to it; otherwise `shared/`.
- **A constant** that no setting changes lives next to what it configures, never in `configuration/`.

## Adding something new

### A new operation in an existing feature

1. **Operation**: an interface (`CreateOrder`) and its `@Service` implementation (`CreateOrderService`), with its request, placed as in [Project structure](#project-structure).
2. **Response**: a `…Response` record with a `from(...)` mapper that exposes only log-safe fields to the operation log.
3. **Data**: add the query or method to the feature's repository interface.
4. **Transaction**: annotate the implementation as in [Service transactions](#service-transactions).
5. **Endpoint** in the feature's controller: path, authorization and OpenAPI documentation.
6. **Tests**, when warranted — see [testing.md](testing.md).

### A new feature with its own table

1. **Table** in a migration script — see [Data access](#data-access).
2. **Entity** in the feature's `shared/`, scoped to its tenant when the application is multi-tenant.
3. **Repository**: interface in the feature's `shared/`.
4. **Controller** at the feature root, then each operation as above.

### A new setting

1. **Properties class** (`@ConfigurationProperties`) in `configuration/`, with its prefix as a constant.
2. **Inject** it where it is used.
3. **Add it** to the configuration template in the README (see [Configuration & secrets](#configuration--secrets)).
4. **Pass it** to the containers as an environment variable.

## Configuration & secrets

- `application.yml` is committed and holds only non-secret defaults. Environment-specific variants (`application-dev.yml`, `application-prod.yml`) hold real values (connection strings, credentials, API keys): they are listed in `.gitignore` and **never committed** (see [git-conventions](../../00-global/git-conventions.md)). In a container the same keys are set as environment variables.
- The API's **`README.md` documents a template** for those files — every key the app expects, with placeholder values — so a new developer (or agent) can copy it and fill in real local values without guessing. See [readme-conventions](../../00-global/readme-conventions.md).
- Typed config via `@ConfigurationProperties` classes in `configuration/`, never `@Value("${some.key}")` or `Environment.getProperty("some.key")` anywhere else.

## Conventions

- Endpoint routes, config keys, claim types, cache keys: constants, never magic strings — see [engineering-principles](../../00-global/engineering-principles.md). A path written in a mapping annotation is the framework's own idiom and stays there; a path built or used anywhere else in code is a constant.
- **`camelCase` JSON, per [rest-api-design](../rest-api-design.md)** — Jackson's default, so no naming strategy or per-field `@JsonProperty` annotation.
- Enums serialized by name: Jackson does this by default (`Enum.name()`), so no extra configuration is needed here — just never override it to serialize by ordinal. In the database they are stored by name (`@Enumerated(EnumType.STRING)`), in a column with a `CHECK` constraint.
- Dependency versions are exact, taken from the Spring Boot parent where it manages them — never version ranges.
- Use operation-specific request and response DTOs for HTTP bodies, as described in [REST API design](../rest-api-design.md#request-and-response-bodies).
- **Every endpoint must be explicitly and clearly identifiable, no exceptions** — every `@GetMapping`/`@PostMapping`/`@PutMapping`/`@DeleteMapping` gets its own explicit path (e.g. `@GetMapping("/{id}")`), never left bare relying only on the class-level `@RequestMapping` to carry the whole path. Naming clarity (see [engineering-principles](../../00-global/engineering-principles.md)) applies to the controller method name too — match it to what it does (`getCustomerById`, not `get2` or `handle`).
- Build response location URIs (e.g. after a `POST`) via `ServletUriComponentsBuilder` or a named route helper, not hand-concatenated strings.

## Authentication & authorization

**Spring Security** is the default security framework — the filter chain, method security (`@PreAuthorize`), and CORS configuration all go through it. **Which identity provider issues the tokens (Keycloak, Auth0, Entra ID, a project's own OIDC server, etc.) is a per-project decision, not fixed by this note** — implement whichever provider the developer specifies, typically via Spring Security's OAuth2 Resource Server support (JWT/opaque bearer token validation) pointed at that provider's own issuer.

## API documentation

Documented via OpenAPI — see [rest-api-design](../rest-api-design.md) for the mandate and the restraint rule on DTO docs; this note only adds Spring Boot's own library and mechanism.

- Use `springdoc-openapi-starter-webmvc-ui` to generate the OpenAPI document and serve Swagger UI at `/swagger-ui.html`.
- Every `@RestController` gets `@Tag(name = "...", description = "...")`; every endpoint method gets `@Operation(summary = "...")` plus an `@ApiResponse` per possible response status the method can actually return, including error responses mapped by the `@RestControllerAdvice` (the 422 whenever the request is validated):

```java
  @Operation(summary = "Creates an order placed by the authenticated user.")
  @ApiResponse(responseCode = "201", description = "Order created",
      content = @Content(schema = @Schema(implementation = CreateOrderResponse.class)))
  @ApiResponse(responseCode = "400", description = "Invalid request body")
  @PostMapping
  public ResponseEntity<CreateOrderResponse> create(@Valid @RequestBody CreateOrderRequest request) { ... }
```

- DTO property docs: `@Schema(description = "...")`, where [rest-api-design](../rest-api-design.md)'s restraint rule calls for one.

## API versioning

Put the major version directly in the controller mapping, for example `@RequestMapping("/api/v1/orders")`, following [rest-api-design](../rest-api-design.md).

- When a breaking change forces a `v2`, it's a **new controller class** (`OrdersV2Controller` mapped to `/api/v2/orders`), not a version parameter branching inside the same controller — keeps each version's logic independently readable and removable once the old version is retired.

## API conventions — pagination & filtering

Paginated and filtered per [rest-api-design](../rest-api-design.md) — this note only adds Spring Boot's own mechanism.

- Spring Data's own `Pageable`/`Page<T>` are the natural source of pagination (`page`, `size` query params map onto them directly via `@PageableDefault`) — but map `Page<T>` into the shared envelope shape, not Spring's native `Page` JSON structure. `page` stays 1-based on the API surface — convert to Spring's 0-based `Pageable` internally, don't leak the 0-based convention into the API.
- Filters translate into a Spring Data `Specification`/`Predicate` or a derived query method.
- The envelope DTO, default/max page size constants, and query-param names are defined once (in the shared `pagination` package) and reused by every paginated endpoint — never redefined per feature, per [engineering-principles](../../00-global/engineering-principles.md)'s DRY rule.

## Static analysis

Mandatory before considering any task done — see [engineering-principles](../../00-global/engineering-principles.md).

- Checkstyle's `UnusedImports` and `PackageDeclaration` (package matches directory) checks are enabled.
- `mvn compile` — must be clean, no new compiler warnings introduced by the change.
- **Checkstyle** (`mvn checkstyle:check`, via the `maven-checkstyle-plugin`) — style/convention enforcement, the Java equivalent of `dotnet format --verify-no-changes`. Must pass clean.
- For deeper checks on large projects, add **SpotBugs** or **PMD** as additional Maven plugins — optional, not a substitute for the two commands above.

## Data access

- **Spring Data JPA** (repository interfaces extending `JpaRepository`) with Hibernate as the underlying provider. Each feature owns its repository interfaces; an operation never uses `EntityManager` directly.
- **JPA annotations directly on entity classes** (`@Entity`, `@Table`, `@Column`) are the idiomatic default here and are fine to use — externalized ORM mapping (`.hbm.xml`) is legacy/unusual in modern Spring, so annotating entities directly is the current, actively-maintained idiom, not a shortcut. Table/column naming still follows Postgres's `snake_case` convention (set a `PhysicalNamingStrategy`/`spring.jpa.hibernate.naming.physical-strategy` if the default doesn't already produce it, rather than annotating every single column).
- **Schema changes never go through Hibernate auto-DDL.** `spring.jpa.hibernate.ddl-auto` is always `validate` (or `none`) in every environment, including local dev — Hibernate must never create or update the schema itself. Every SQL database backend uses **Flyway** with hand-written, versioned SQL scripts instead — this is mandatory, not a per-project choice:
  - Scripts live in `db/migration/` under `src/main/resources/`, named `V{number}__{description}.sql` (e.g. `V1__schema.sql`, `V2__performance_indexes.sql`), strictly sequential. Until the first production deploy the schema is a single `V1__schema.sql` that may be edited in place (recreate local databases afterwards). From that deploy on, a shipped script is never edited — a schema change is a new script.
  - `flyway-core` (plus `org.flywaydb:flyway-database-postgresql` for Postgres) as a dependency is all that's needed — Spring Boot auto-configures Flyway to run pending migrations at startup, gated behind `spring.flyway.enabled` so it can be disabled for a given environment/replica when needed.
  - Flyway already handles concurrent-replica-safety internally for Postgres (its own locking via the `flyway_schema_history` table) — no manual advisory-lock wiring needed.
  - Entity mappings describe an existing schema, they never generate one — the JPA annotations must match what the Flyway scripts already created.

## Caching

**Redis** — Spring Boot's caching abstraction (`@Cacheable`/`@CacheEvict`, with Redis configured as the `CacheManager` via `spring-boot-starter-data-redis`) for straightforward key/value caching, or `RedisTemplate` directly when more control is needed (pub/sub, specific data structures).

- Every cached entry has an explicit TTL appropriate to how stale the data is allowed to be — no un-expiring entries unless deliberately intended as a persistent store (which Redis isn't; that's Postgres's job).
- Redis is a cache, not a system of record — never store data there that doesn't also exist, or can't be rebuilt, in Postgres.

## Validation

- A rejected request body is a `422`, not Spring's default `400`: the `@RestControllerAdvice` maps `MethodArgumentNotValidException`.
- **Bean Validation** (`jakarta.validation.constraints` — `@NotBlank`, `@Email`, `@Size`, etc.) directly on request DTOs, combined with `@Valid` on the controller method parameter. This is a deliberate, stack-appropriate choice: it's the dominant, actively-maintained idiom in modern Spring Boot (built into `spring-boot-starter-validation`), even though it means validation lives on the DTO rather than in a separate validator class. Don't try to force a decoupled-validator pattern here just for the sake of a "cleaner" separation — it would fight the framework.
- For validation rules that genuinely can't be expressed as an annotation (cross-field checks, rules needing a repository lookup), use a custom `@Constraint`/`ConstraintValidator` pair, or a small dedicated method in the service layer invoked before the write — not ad-hoc `if` checks scattered through controller code.

## Service transactions

- Annotate a public service method that writes to the database with Spring's `@Transactional`. For example, `CreateOrderService.execute()` saves the order and updates stock in the same transaction. With default propagation, both repositories participate in the service transaction. An unchecked exception or `Error` that escapes the method rolls back both writes. Specify `rollbackFor` when a checked exception should also cause rollback.
- Use `@Transactional(readOnly = true)` for a service method that only queries the database, such as `GetOrderService.execute()`. This still uses a transaction and gives the persistence provider a read-only hint. A service containing only queries can declare the annotation on the class.

## Request flow

- No mediator library is used. `@RestController` classes inject operations directly via constructor injection (Spring's own DI container — no external DI library needed here) — the idiomatic Spring pattern, keeping the codebase approachable.
- Every operation is injected through its interface and logged by one `@Aspect` around the operations, so its start, outcome and duration are logged without code in the operation. Requests and responses decide which of their fields are safe to log.

## Error handling & logging

See [error-handling.md](error-handling.md) for the global exception-handling mechanism, structured logging, and correlation ID propagation.

## Testing

See [testing.md](testing.md) for the testing stack, structure, and mocking conventions.
