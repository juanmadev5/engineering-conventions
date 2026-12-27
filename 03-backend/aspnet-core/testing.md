---
tags: [aspnet-core, testing]
---

# Testing — ASP.NET Core

Stack-specific additions to [testing-principles](../../00-global/testing-principles.md) and [backend-conventions](../backend-conventions.md#testing).

## Stack

- **xUnit v3** as the test runner, **Moq** for mocking, and xUnit's built-in `Assert` (no separate assertion library — FluentAssertions v8+ requires a commercial license, violating [dependency-management](../../00-global/dependency-management.md)).
- **Testcontainers** (`Testcontainers.PostgreSql`, `Testcontainers.Redis`), shared within a test class via `IClassFixture`.
- Run them with `dotnet test`.

## Structure — Given-When-Then

Test method names read as `Given_<context>_When_<action>_Then_<outcome>`:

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

## Test projects & mechanics

- `Api.UnitTests` — unit tests per feature/area (`Features/<Feature>/`) with Moq test doubles.
- `Infrastructure.IntegrationTests` — schema, EF Core mappings, repositories, and external clients against real Testcontainers (`IClassFixture`).
- `Api.E2ETests` — full in-process API over HTTP against real containers, pinning time with a replaceable `TimeProvider`.
- **Atomic write tests**: apply DbUp migrations to the Testcontainers Postgres database, resolve the real feature service and its `AppDbContext` in a fresh service scope, dispose that scope, and query through a new `AppDbContext` so assertions read persisted values (see the scenario table in [backend-conventions](../backend-conventions.md#testing)).
