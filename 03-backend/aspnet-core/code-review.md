---
tags: [aspnet-core, code-review]
---

# Code Review — ASP.NET Core

Stack-specific additions to [code-review](../../00-global/code-review.md) and [backend-conventions](../backend-conventions.md#code-review--backend).

## Anti-patterns

- EF Core persistence entities returned straight from a controller instead of a response DTO:

```csharp
// Bad
[HttpGet("{id}")]
public async Task<Customer> Get(Guid id) => await _dbContext.Customers.FindAsync(id);

// Good
[HttpGet("{id:guid}")]
public Task<CustomerResponse> Get(Guid id) => _customerService.GetAsync(id);
```

- Enums persisted or transmitted by integer/ordinal instead of as strings ([Enums](aspnet-core.md#conventions--coding-standards)):

```csharp
// Bad
order.Property(orderEntity => orderEntity.Status).HasConversion<int>();

// Good
order.Property(orderEntity => orderEntity.Status).HasConversion<string>();
```
