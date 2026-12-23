---
tags: [backend, spring-boot, java, maven]
---

# Spring Boot

Default Java backend. Builds on `00-global/`, [backend architecture](../architecture.md), [backend-conventions](../backend-conventions.md), and (for REST APIs) [rest-api-design](../rest-api-design.md).

## Build tool

- **Maven**, always — never Gradle. `pom.xml` is the single source of truth; never mix in `build.gradle`.
- Standard lifecycle: `mvn compile`, `mvn test`, `mvn package`, `mvn verify` — scripts, docs, and CI call these directly without wrappers hiding which phase runs.

## Project structure

Follows [backend architecture](../architecture.md) with the **layers per feature** layout in one Spring Boot Maven module, using `@RestController` classes with class-level `@RequestMapping`. Packages use `lowercase` (`features/<feature>/`, `configuration/`, `composition/`, `scheduling/`, `health/`, `errorhandling/`, `security/`, `infrastructure/<area>/`, `persistence/`, `validation/`, `logging/`, `utils/`, `shared/`), with every feature under `features/` so the cross-cutting packages stay apart from business code, and inside a feature the layer packages are `controller/`, `service/`, `repository/`, `domain/` and `dto/`:

```text
pom.xml
src/main/java/com/example/api/
  ApiApplication.java
  configuration/
  security/
  infrastructure/
  features/
    orders/
      controller/
        OrdersController.java
      service/
        OrderService.java
        OrderServiceImpl.java
      repository/
        OrderRepository.java
      domain/
        Order.java
        OrderStatus.java
      dto/
        CreateOrderRequest.java
        OrderResponse.java
src/main/resources/db/migration/
src/test/java/com/example/api/
  features/orders/OrderTest.java
  e2e/
```

- **`ApiApplication` only bootstraps**: bean wiring lives in `@Configuration` classes.
- **One service per feature**: the `OrderService` interface declares one method per operation, named for what it does (`create`, `cancel`, `list`), and the `@Service` class `OrderServiceImpl` implements it. Controllers inject the interface. Services of other features are injected through their interfaces too; a feature never reaches into another feature's repository when that feature's service offers the operation.
- **Helpers stay private to the service** unless several operations of other classes need them; a rule shared by operations goes on the `domain/` model.

### Stack-specific additions to "Adding something new"

- **New operation**: a method on the feature's service interface and its implementation, annotated per [Service transactions](#service-transactions), with its request record in `dto/`.
- **New feature with table**: entity (tenant-scoped when multi-tenant) in `features/<feature>/domain/` and repository interface in `features/<feature>/repository/`.
- **New setting**: `@ConfigurationProperties` class in `configuration/` with its prefix as a constant.

## Configuration & secrets

Builds on [backend-conventions](../backend-conventions.md#configuration--secrets):

- `application.yml` is committed (non-secret defaults). Environment variants (`application-dev.yml`, `application-prod.yml`) are in `.gitignore` and never committed. Containers pass overrides as environment variables.
- Typed config via `@ConfigurationProperties` in `configuration/` — never `@Value("${some.key}")` or `Environment.getProperty("some.key")` outside it.

## Conventions & coding standards

- **Maven & dependencies**: exact versions in `pom.xml` (inherited from the Spring Boot parent where managed — never version ranges); verify resolved tree with `mvn dependency:tree` and audit vulnerabilities with `mvn org.owasp:dependency-check:check`.
- **JSON**: `camelCase` is Jackson's default — no custom naming strategy or per-field `@JsonProperty`.
- **Enums**: Jackson serializes by `Enum.name()` (`UPPER_SNAKE_CASE` by Java convention) — never override to ordinal; persist with `@Enumerated(EnumType.STRING)` and a Postgres `CHECK` constraint.
- **Controller methods & URIs**: match controller method names to what they do (`getCustomerById`, not `get2`/`handle`). Build `Location` URIs via `ServletUriComponentsBuilder` or a named route helper, never hand-concatenated strings.
- **Lombok**: every project includes it (`org.projectlombok:lombok`, `optional`, version managed by the Spring Boot parent, `<proc>full</proc>` in `maven-compiler-plugin`), used per [Lombok](#lombok).
- **Callback/lambda parameters** (Stream `.map`/`.filter`/`.collect` pipelines):

```java
// Bad
var errors = validationErrors.stream()
    .collect(Collectors.groupingBy(
        e -> e.getField(),
        Collectors.mapping(e -> e.getMessage(), Collectors.toList())));

// Good
var errorsByField = validationErrors.stream()
    .collect(Collectors.groupingBy(
        validationError -> validationError.getField(),
        Collectors.mapping(validationError -> validationError.getMessage(), Collectors.toList())));
```

- **Guard clauses**:

```java
// Bad
public Order processOrder(Order order) {
    if (order != null) {
        if (!order.getItems().isEmpty()) {
            if (order.getStatus() == OrderStatus.PENDING) {
                return repository.save(order);
            }
        }
    }
    throw new IllegalStateException("Cannot process order");
}

// Good
public Order processOrder(Order order) {
    if (order == null) throw new IllegalArgumentException("order must not be null");
    if (order.getItems().isEmpty()) throw new IllegalStateException("Order has no items");
    if (order.getStatus() != OrderStatus.PENDING) throw new IllegalStateException("Order is not pending");

    return repository.save(order);
}
```

- **Doc-comments**: Javadoc `/** ... */` when [engineering-principles](../../00-global/engineering-principles.md) calls for one (e.g. `.stream().map().collect()` pipelines, complex generics, reflection, Strategy/Visitor patterns).

## Lombok

Outside `domain/`, never hand-write what Lombok generates:

| Need | Use |
|---|---|
| Logger | `@Slf4j` on the class, logging through `log` — never `LoggerFactory.getLogger(...)` |
| Constructor that only assigns injected `final` fields | `@RequiredArgsConstructor` |
| Constants/utility class that is never instantiated | `final class` with `@NoArgsConstructor(access = AccessLevel.PRIVATE)` |

- **Never in `domain/`**: entities, value types, enums and domain exceptions are plain Java. The same goes for the base entities in `persistence/`. Entities have `private` fields, only the getters and setters something uses, and methods named for the business action (`cancel()`, `reschedule(...)`) for rules and state changes — never public fields.
- **DTOs and settings are `record`s**, never `@Data`/`@Value` classes.
- Keep a hand-written constructor when it does more than assign its parameters (derives a value, builds a client, calls `super`).
- Avoid `@Data`, `@SneakyThrows`, `@Builder` on a type with a clear constructor, and field injection (`@Autowired`).

```java
// Bad
@Service
public class OrderServiceImpl implements OrderService {
    private static final Logger LOGGER = LoggerFactory.getLogger(OrderServiceImpl.class);

    private final OrderRepository orderRepository;

    public OrderServiceImpl(OrderRepository orderRepository) {
        this.orderRepository = orderRepository;
    }
}

// Good
@Slf4j
@Service
@RequiredArgsConstructor
public class OrderServiceImpl implements OrderService {
    private final OrderRepository orderRepository;
}
```

## Authentication & authorization

- **Spring Security** for the filter chain, method security (`@PreAuthorize`), CORS, and OAuth2 Resource Server (JWT/opaque bearer token validation against the project's OIDC issuer).

## API documentation

Builds on [rest-api-design](../rest-api-design.md#documented-via-openapi-no-exceptions):

- Use `springdoc-openapi-starter-webmvc-ui` to generate OpenAPI and serve Swagger UI at `/swagger-ui.html`.
- `@Tag(name = "...", description = "...")` on every `@RestController`; `@Operation(summary = "...")` + `@ApiResponse` per possible response status (including `422` whenever validated) on every endpoint; `@Schema(description = "...")` on non-trivial DTO properties:

```java
@Operation(summary = "Creates an order placed by the authenticated user.")
@ApiResponse(responseCode = "201", description = "Order created",
    content = @Content(schema = @Schema(implementation = CreateOrderResponse.class)))
@ApiResponse(responseCode = "422", description = "Validation failed")
@ApiResponse(responseCode = "400", description = "Invalid request")
@PostMapping("")
public ResponseEntity<CreateOrderResponse> create(@Valid @RequestBody CreateOrderRequest request) { ... }
```

## API versioning & pagination

- Put the major version in the controller mapping (`@RequestMapping("/api/v1/orders")`). A breaking change gets a new controller class (`OrdersV2Controller` at `/api/v2/orders`) rather than branching inside the same controller.
- Use Spring Data `Pageable`/`Page<T>` (`@PageableDefault`) internally, converting the API's 1-based `page` to Spring's 0-based `Pageable` and mapping `Page<T>` into the shared envelope (never expose Spring's native `Page` JSON). Translate filters into `Specification`/`Predicate` or derived query methods. Shared pagination types and constants live once in the shared `pagination` package.

## Static analysis

Mandatory before considering any task done ([engineering-principles](../../00-global/engineering-principles.md)):

- Enable Checkstyle's `UnusedImports` and `PackageDeclaration` (package matches directory) checks, and enforce the [Lombok](#lombok) rules with `IllegalImport`: `org.slf4j.Logger`/`LoggerFactory` everywhere, and `lombok` under `domain/`.
- `mvn compile` — zero new compiler warnings.
- `mvn checkstyle:check` (`maven-checkstyle-plugin`) — style/convention enforcement; must pass clean.
- Optional for large projects: **SpotBugs** or **PMD** as Maven plugins (in addition to, never replacing, the commands above).

## Data access & migrations

Builds on [backend-conventions](../backend-conventions.md#data-access--migrations):

- **Spring Data JPA** (`JpaRepository` owned by each feature; operations never use `EntityManager` directly) with Hibernate.
- Direct JPA annotations (`@Entity`, `@Table`, `@Column`) on entity classes are the idiomatic default; configure a `PhysicalNamingStrategy` (`spring.jpa.hibernate.naming.physical-strategy`) for Postgres `snake_case` instead of annotating every column.
- `spring.jpa.hibernate.ddl-auto` is always `validate` (or `none`) in every environment, including local dev.
- **Flyway** (`flyway-core` + `org.flywaydb:flyway-database-postgresql`) for SQL migrations:
  - Scripts live in `src/main/resources/db/migration/` named `V001__schema.sql`, `V002__performance_indexes.sql`, zero-padded and strictly sequential.
  - Spring Boot auto-configures Flyway at startup, gated behind `spring.flyway.enabled`. Flyway handles multi-replica concurrency locking via `flyway_schema_history`.

## Caching

- Spring Boot's caching abstraction (`@Cacheable`/`@CacheEvict`, backed by `spring-boot-starter-data-redis` `CacheManager`), or `RedisTemplate` directly when pub/sub or specialized data structures are needed.

## Validation

- **Bean Validation** (`jakarta.validation.constraints` directly on request DTOs + `@Valid` on controller parameters, via `spring-boot-starter-validation`) — idiomatic for Spring Boot; do not fight the framework with a forced separate validator layer.
- For cross-field checks or rules needing a repository lookup, use a custom `@Constraint`/`ConstraintValidator` or a dedicated service method invoked before the write.
- `@RestControllerAdvice` maps `MethodArgumentNotValidException` to `422` (not Spring's default `400`).

## Service transactions

- Annotate public write methods on services with `@Transactional` (e.g. `OrderServiceImpl.create()`). With default propagation, all repositories participate in the transaction; unchecked exceptions and `Error` trigger rollback (specify `rollbackFor` for checked exceptions).
- Annotate query-only methods (or query-only service classes) with `@Transactional(readOnly = true)` to pass the read-only hint to the persistence provider.

## Request flow

- Every feature service is injected via its interface and logged by one `@Aspect` around the public methods of the `service` packages, recording the operation (`OrderService.create`), outcome, and duration.
