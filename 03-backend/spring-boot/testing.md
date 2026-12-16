---
tags: [spring-boot, testing]
---

# Testing — Spring Boot

Stack-specific additions to [testing-principles](../../00-global/testing-principles.md) — read that first; this note only adds Spring Boot's own libraries, naming format, and mocking mechanics and never contradicts it.

## Stack

- **JUnit 5 + Mockito** (`spring-boot-starter-test` bundles both, plus AssertJ for readable assertions — `assertThat(result).isEqualTo(...)`).
- **Testcontainers** for integration tests that need a real Postgres/Redis — never a shared manual-dev instance. Postgres uses the dedicated `testcontainers-postgresql` module; Redis has no dedicated official module, so it's a plain `GenericContainer` pointed at a `redis` image. Each integration test class spins up its own ephemeral container via `@Testcontainers` + `@Container`, so tests stay isolated and reproducible on any machine, CI included, with no state shared between runs.

## Structure — Given-When-Then

- Test method names read as `given<Context>_when<Action>_then<Outcome>` (e.g. `given_orderHasNoItems_when_processing_then_throwsIllegalStateException`).

```java
@Test
void given_orderHasNoItems_when_processing_then_throwsIllegalStateException() {
    // Given
    var order = new Order(List.of());
    var sut = new OrderService(repositoryMock);

    // When
    ThrowingCallable act = () -> sut.processOrder(order);

    // Then
    assertThatThrownBy(act).isInstanceOf(IllegalStateException.class);
}
```

## Mocking

- Use Mockito for dependencies that need a test double, such as an external payment gateway.

## Tests by feature and operation

Three kinds of test, by what they need:

- `…Test` — unit tests, in a package named after the feature of the class under test (or its area for code outside a feature), without repeating inner subpackages (`shared/`, operation packages). Repositories and other dependencies are mocked.
- `…IntegrationTest` — the schema, the entity mappings, the repositories and the external clients against real containers.
- `…E2ETest`, in the `e2e` package — business flows over HTTP, as below.

- Exercise business rules directly with JUnit. Given five units in stock, reserving six should fail and leave five available.
- Exercise the HTTP contract in the end-to-end tests. POST a create-order request to `/api/v1/orders` and assert the 201 status and the fields in the public response.
- End-to-end API tests, for business flows across features and the cross-cutting contract (access rules, error shape, pagination, OpenAPI): start the whole application (`@SpringBootTest` with a random port), call it only through HTTP against real containers, authenticate through the real login and pin time with a replaceable `Clock`. Whatever a unit or integration test can cover cheaply stays there.
- Exercise atomic writes through the real operation. Apply Flyway migrations to the Testcontainers PostgreSQL database. Inject the service bean in a `@SpringBootTest` and leave the test method and class outside `@Transactional` so the service controls the commit.

For example, given a unique order reference, commit a product with five units and an existing order with reference `ORD-001` as setup. Run each scenario from this initial state:

| Operation | Expected persisted state |
|---|---|
| Create `ORD-002` for two units. | Stock is three and the new order exists. |
| Create another `ORD-001` for two units. Assert that the database rejects the duplicate reference during save or commit. | Stock is five and exactly one order has reference `ORD-001`. |

Query after the service call completes, outside its transaction, so the assertions read persisted values. To exercise rollback of an earlier write specifically, use a failure that occurs after that write has reached the database. An ORM may issue the failing insert first, in which case the duplicate-reference scenario verifies the final state without exercising that ordering.
