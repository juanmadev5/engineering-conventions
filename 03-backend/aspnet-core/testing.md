---
tags: [aspnet-core, testing]
---

# Testing — ASP.NET Core

Stack-specific additions to [testing-principles](../../00-global/testing-principles.md) — read that first; this note only adds ASP.NET Core's own libraries, naming format, and mocking mechanics and never contradicts it.

## Stack

- **xUnit v3** as the test runner, **Moq** for mocking, and xUnit's built-in `Assert` for assertions — no separate assertion library (FluentAssertions v8+ requires a commercial license, see [dependency-management](../../00-global/dependency-management.md)).
- **Testcontainers** (`Testcontainers.PostgreSql`, `Testcontainers.Redis`) for integration tests that need a real Postgres/Redis — never a shared manual-dev instance. Each integration test class spins up its own ephemeral container, so tests stay isolated and reproducible on any machine, CI included, with no state shared between runs.

## Structure — Given-When-Then

- Test method names read as `Given_<context>_When_<action>_Then_<outcome>` (e.g. `Given_OrderHasNoItems_When_Processing_Then_ThrowsInvalidOperationException`).

```csharp
[Fact]
public async Task Given_OrderHasNoItems_When_Processing_Then_ThrowsInvalidOperationException()
{
    // Given
    var order = new Order(items: []);
    var sut = new OrderService(_repositoryMock.Object);

    // When
    var act = () => sut.ProcessOrderAsync(order);

    // Then
    await Assert.ThrowsAsync<InvalidOperationException>(act);
}
```

## Mocking

- Use Moq for dependencies that need a test double, such as an external payment gateway.

## Tests by feature and operation

Three test projects, by what they need:

- `Api.UnitTests` — a folder named after the feature of the class under test (or its area under `src/` for code outside `Features/`), without repeating inner subfolders (`Shared/`, operation folders). Repositories and other dependencies are mocked.
- `Infrastructure.IntegrationTests` — the schema, the EF Core mapping, the repositories and the external clients against real containers, shared within a test class through an `IClassFixture`.
- `Api.E2ETests` — business flows over HTTP, as below.

- Exercise business rules directly with xUnit. Given five units in stock, reserving six should fail and leave five available.
- Exercise the HTTP contract in the end-to-end tests with an HTTP test client. POST a create-order request to `/api/v1/orders` and assert the 201 status and the fields in the public response.
- End-to-end API tests, for business flows across features and the cross-cutting contract (access rules, error shape, pagination, OpenAPI): start the whole API in-process, call it only through HTTP against real containers, authenticate through the real login and pin time with a replaceable `TimeProvider`. Whatever a unit or integration test can cover cheaply stays there.
- Exercise atomic writes through the real operation. Apply DbUp migrations to the Testcontainers PostgreSQL database. Resolve the real operation and its AppDbContext in a fresh service scope.

For example, given a unique order reference, commit a product with five units and an existing order with reference `ORD-001` as setup. Run each scenario from this initial state:

| Operation | Expected persisted state |
|---|---|
| Create `ORD-002` for two units. | Stock is three and the new order exists. |
| Create another `ORD-001` for two units. Assert that the database rejects the duplicate reference during save or commit. | Stock is five and exactly one order has reference `ORD-001`. |

Dispose the operation's scope and query through a new AppDbContext so the assertions read persisted values. To exercise rollback of an earlier write specifically, use a failure that occurs after that write has reached the database. An ORM may issue the failing insert first, in which case the duplicate-reference scenario verifies the final state without exercising that ordering.
