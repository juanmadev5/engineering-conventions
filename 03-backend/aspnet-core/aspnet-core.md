---
tags: [backend, aspnet-core, dotnet, csharp]
---

# ASP.NET Core

Default .NET backend — see [tech-stack-map](../../00-global/tech-stack-map.md). Builds on `00-global/`, [backend architecture](../architecture.md), [backend-conventions](../backend-conventions.md), and (for REST APIs) [rest-api-design](../rest-api-design.md).

## Project structure

Follows [backend architecture](../architecture.md) in one ASP.NET Core application project, using Controllers with `[ApiController]` and attribute routing. Folders use `PascalCase` (`Features/<Feature>/`, `Configuration/`, `Composition/`, `Scheduling/`, `HealthChecks/`, `ErrorHandling/`, `Security/`, `Infrastructure/<Area>/`, `Persistence/`, `Validation/`, `Logging/`, `Utils/`, `Shared/`):

```text
api/
  src/
    Api.csproj
    Program.cs
    Features/Orders/
      OrdersController.cs
      CancelOrder.cs
      Create/
        CreateOrder.cs
        CreateOrderRequest.cs
        CreateOrderRequestValidator.cs
      Shared/
        Order.cs
        OrderResponse.cs
        IOrderRepository.cs
        OrderRepository.cs
    Persistence/AppDbContext.cs
  db/migration/
  tests/
    Api.UnitTests/Orders/
    Infrastructure.IntegrationTests/
    Api.E2ETests/
```

- **`Program.cs` only composes**: reads top to bottom as the list of registrations and middleware order; registration details live in extension methods.

### Stack-specific additions to "Adding something new"

- **New operation**: interface and class (`ICreateOrder`, `CreateOrder`) in the same file, registered in DI behind the `DispatchProxy` logging decorator.
- **New feature with table**: add entity mapping in `AppDbContext` (including query filter when tenant-scoped), and register the repository interface/implementation in DI.
- **New setting**: Options class in `Configuration/` with section name as a constant, bound at startup and injected as `IOptions<T>`, passed to containers as `Section__Key`.

## Configuration & secrets

Builds on [backend-conventions](../backend-conventions.md#configuration--secrets):

- `appsettings.json` is committed (non-secret defaults: log levels, `AllowedHosts`). `appsettings.Development.json` and other environment variants are in `.gitignore` and never committed. Containers pass keys as `Section__Key`.
- Because config is layered across two JSON files (no single `.env.example` covers both), the API's `README.md` holds the placeholder template (e.g. `"Default": "Host=localhost;Port=5432;Database=<db_name>;Username=<user>;Password=<password>"`).
- Use `IOptions<T>`. Every read or binding of `IConfiguration` lives in `Configuration/` — never `IConfiguration["Some:Key"]` or `GetSection` outside it.

## Conventions & coding standards

- **NuGet & dependencies**: exact versions in `.csproj`; enable `packages.lock.json` in `Directory.Build.props`, restore with `--locked-mode` in the Dockerfile; run vulnerability checks with `dotnet list package --vulnerable`.
- **JSON**: `camelCase` is the framework default — no per-property `[JsonPropertyName]`; DTO properties stay `PascalCase`.
- **Enums**: `JsonStringEnumConverter` with `JsonNamingPolicy.SnakeCaseUpper` across API boundaries; stored by name in Postgres with a `CHECK` constraint.
- **Action references**: use `nameof()` (`CreatedAtAction(nameof(GetById), ...)`) instead of magic strings; add explicit `Name = "..."` only when using `CreatedAtRoute`/`LinkGenerator`.
- **Callback/lambda parameters** (LINQ `.Select`/`.Where`/`.GroupBy` chains):

```csharp
// Bad
var errors = validationException.Errors
    .GroupBy(e => e.PropertyName)
    .ToDictionary(g => g.Key, g => g.Select(e => e.ErrorMessage).ToArray());

// Good
var errors = validationException.Errors
    .GroupBy(validationError => validationError.PropertyName)
    .ToDictionary(
        propertyErrors => propertyErrors.Key,
        propertyErrors => propertyErrors.Select(validationError => validationError.ErrorMessage).ToArray());
```

- **Guard clauses**:

```csharp
// Bad
public async Task<Order> ProcessOrderAsync(Order? order)
{
    if (order != null)
    {
        if (order.Items.Count > 0)
        {
            if (order.Status == OrderStatus.Pending)
            {
                return await _repository.SaveAsync(order);
            }
        }
    }
    throw new InvalidOperationException("Cannot process order");
}

// Good
public async Task<Order> ProcessOrderAsync(Order? order)
{
    if (order is null) throw new ArgumentNullException(nameof(order));
    if (order.Items.Count == 0) throw new InvalidOperationException("Order has no items");
    if (order.Status != OrderStatus.Pending) throw new InvalidOperationException("Order is not pending");

    return await _repository.SaveAsync(order);
}
```

- **Doc-comments**: `///` when [engineering-principles](../../00-global/engineering-principles.md) calls for one (e.g. `.Select().GroupBy().Aggregate()` pipelines, nested generics, reflection, expression trees, Strategy/Visitor patterns).

## Authentication & authorization

- Built-in `Microsoft.AspNetCore.Authentication.JwtBearer` for token validation and policy-based `[Authorize]`.

## API documentation

Builds on [rest-api-design](../rest-api-design.md#documented-via-openapi-no-exceptions):

- **`Microsoft.AspNetCore.OpenApi`** (`AddOpenApi()` / `app.MapOpenApi()`, built into .NET 9+) generates the OpenAPI spec — no Swashbuckle for generation.
- **Swagger UI** (`Swashbuckle.AspNetCore.SwaggerUI`) at `/swagger`, wired in the same block as `app.MapOpenApi()`: `app.UseSwaggerUI(options => options.SwaggerEndpoint("../openapi/v1.json", "API v1"))`.
- XML doc comments (`/// <summary>`) on every action (and non-trivial DTO properties), with `<GenerateDocumentationFile>true</GenerateDocumentationFile>` in `.csproj`, plus `[ProducesResponseType]` for every possible status (including `422` whenever the request has a validator):

```csharp
/// <summary>Creates an order placed by the authenticated user.</summary>
[HttpPost("")]
[ProducesResponseType(typeof(CreateOrderResponse), StatusCodes.Status201Created)]
[ProducesResponseType(StatusCodes.Status422UnprocessableEntity)]
[ProducesResponseType(StatusCodes.Status400BadRequest)]
public async Task<IActionResult> Create(CreateOrderRequest request) { ... }
```

## API versioning & pagination

- Put the major version in the controller route (`[Route("api/v1/orders")]`). For a breaking change, add a controller at `api/v2/orders` and keep v1 available during migration.
- Shared pagination request/response types, default/max page size constants, and query-param names live once in `Shared/Pagination/`.

## Static analysis

Mandatory before considering any task done ([engineering-principles](../../00-global/engineering-principles.md)):

- Configure `IDE0005` (unused `using`) and `IDE0130` (namespace matches folder) as warnings in `.editorconfig` with `EnforceCodeStyleInBuild`.
- `dotnet build` — Roslyn analyzers (`Microsoft.CodeAnalysis.NetAnalyzers`) run on every build; zero new warnings.
- `dotnet format --verify-no-changes` — verifies `.editorconfig`/style compliance without modifying files.
- Optional for large projects: `Roslynator` or `SonarAnalyzer.CSharp` (in addition to, never replacing, the commands above).

## Data access & migrations

Builds on [backend-conventions](../backend-conventions.md#data-access--migrations):

- Keep EF Core Fluent API mappings in `AppDbContext.cs`: give each entity a private method called explicitly from `OnModelCreating` (configuring Postgres `snake_case` table/column names, relationships, indexes, conversions, and query filters). Keep shared mapping helpers as typed private methods on the same context (e.g. calling a tenant-filter helper explicitly per tenant-scoped entity so filter scope stays visible during review). Avoid separate `IEntityTypeConfiguration<T>` files, `ApplyConfigurationsFromAssembly`, and reflection.

```csharp
protected override void OnModelCreating(ModelBuilder modelBuilder)
{
    ConfigureOrder(modelBuilder.Entity<Order>());
}

private static void ConfigureOrder(EntityTypeBuilder<Order> order)
{
    order.ToTable("orders");
    order.HasKey(orderEntity => orderEntity.Id);
    order.Property(orderEntity => orderEntity.Id).HasColumnName("id");
}
```

- **DbUp** (`dbup-postgresql`) for SQL migrations — never `dotnet ef migrations`, no `Migrations/` folder, no `dotnet ef database update`:
  - Scripts live in `db/migration/` named `V001__schema.sql`, `V002__performance_indexes.sql`, zero-padded and strictly sequential, embedded via `<EmbeddedResource Include="..\db\migration\**\*.sql" />` in `Api.csproj`.
  - Applied at startup via `DeployChanges.To.PostgresqlDatabase(...).WithScriptsEmbeddedInAssembly(...).WithTransactionPerScript()`, gated behind a config flag (e.g. `RunMigrations`) and wrapped in a Postgres advisory lock (`pg_advisory_lock`/`pg_advisory_unlock` with a stable numeric key) for multi-replica startup safety.

### Repositories & transactions

- An operation never uses `AppDbContext` directly — it calls its feature's repository interface, and the repository executes queries and saves its own writes.
- When several writes must succeed atomically, one repository method opens a transaction (`await using` + `BeginTransactionAsync(ct)`) and calls `CommitAsync(ct)` only after the last write succeeds (disposing before commit rolls back). When the decision between writes belongs to the operation, pass it as a delegate executed inside the repository's transaction. Reads guarding a write under concurrent requests require concurrency control (a lock or concurrency token).

## Caching

- `Microsoft.Extensions.Caching.StackExchangeRedis` (`IDistributedCache`) for key/value caching, or `StackExchange.Redis` directly when pub/sub or specialized data structures are needed.

## Validation

- **FluentValidation**, one validator per request/command, decoupled from the DTO.
- One action filter runs registered validators for every action's arguments automatically — never validate by hand inside controller actions.

## Request flow

- Every operation is injected via its interface and registered behind one logging decorator (`DispatchProxy`) logging start, outcome, and duration.
