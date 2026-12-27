---
tags: [spring-boot, testing]
---

# Testing — Spring Boot

Stack-specific additions to [testing-principles](../../00-global/testing-principles.md) and [backend-conventions](../backend-conventions.md#testing).

## Stack

- **JUnit 5 + Mockito + AssertJ** (`spring-boot-starter-test`, using `assertThat(...)` assertions).
- **Testcontainers** (`testcontainers-postgresql` for Postgres, plain `GenericContainer` with a `redis` image for Redis), managed per test class via `@Testcontainers` + `@Container`.
- Run them with `mvn test`.

## Structure — Given-When-Then

Test method names read as `given_<context>_when_<action>_then_<outcome>`:

```java
@Test
void given_orderHasNoItems_when_processing_then_throwsIllegalStateException() {
    // Given
    var order = new Order(List.of());
    var sut = new OrderServiceImpl(repositoryMock);

    // When
    ThrowingCallable act = () -> sut.processOrder(order);

    // Then
    assertThatThrownBy(act).isInstanceOf(IllegalStateException.class);
}
```

## Test types & mechanics

- `…Test` — unit tests per feature/area with Mockito test doubles.
- `…IntegrationTest` — schema, entity mappings, repositories, and external clients against real Testcontainers.
- `…E2ETest` (in the `e2e` package) — `@SpringBootTest` with random port over HTTP against real containers, pinning time with a replaceable `Clock`.
- **Atomic write tests**: apply Flyway migrations to the Testcontainers Postgres database, inject the service bean in `@SpringBootTest`, leave the test class/method outside `@Transactional` so the service controls commit, and query after the call completes so assertions read persisted values (see the scenario table in [backend-conventions](../backend-conventions.md#testing)).
