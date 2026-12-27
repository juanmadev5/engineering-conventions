---
tags: [backend, aspnet-core, dotnet, csharp]
---

# ASP.NET Core

ASP.NET Core + C# backend stack. Builds on `00-global/`, [backend architecture](../architecture.md), [backend-conventions](../backend-conventions.md), and (for REST APIs) [rest-api-design](../rest-api-design.md).

## Project structure

Follows [backend architecture](../architecture.md) in one ASP.NET Core application project, using Controllers with `[ApiController]` and attribute routing. Folders use `PascalCase`. This is the complete tree, read per [folder discipline](../../00-global/architecture-principles.md#folder-discipline):

```text
api/
  src/
    Api.csproj
    Program.cs
    Features/
      Orders/
        Controllers/
          OrdersController.cs
        Services/
          IOrderService.cs
          OrderService.cs
          IPaymentGateway.cs
        Repositories/
          IOrderRepository.cs
          OrderRepository.cs
        Domain/
          Order.cs
          OrderStatus.cs
          OrderNotCancellableException.cs
        Dtos/
          CreateOrderRequest.cs
          OrderResponse.cs
        Validators/
          CreateOrderRequestValidator.cs
    Configuration/
      PaymentOptions.cs
    Composition/
      OrdersRegistration.cs
      AuthenticationRegistration.cs
    Scheduling/
      ExpireOrdersJob.cs
    HealthChecks/
      RedisHealthCheck.cs
    ErrorHandling/
      GlobalExceptionHandler.cs
      ErrorCodes.cs
    Security/
      AuthorizationPolicies.cs
      CurrentUser.cs
    Infrastructure/
      Payments/
        HttpPaymentGateway.cs
    Persistence/
      AppDbContext.cs
      DatabaseMigrator.cs
    Validation/
      ValidationFilter.cs
    Logging/
      CorrelationIdMiddleware.cs
      OperationLoggingProxy.cs
    Utils/
      TextNormalizer.cs
    Shared/
      Pagination/
        PageRequest.cs
        PagedResponse.cs
  db/migration/
    V001__schema.sql
  tests/
    Api.UnitTests/Features/Orders/OrderTests.cs
    Infrastructure.IntegrationTests/Features/Orders/OrderRepositoryTests.cs
    Api.E2ETests/OrdersTests.cs
```

### Folders of a feature

What each layer must never contain is in [backend architecture](../architecture.md#feature-first-layout).

| Folder | Files that go in it | Name pattern → example |
| --- | --- | --- |
| `Controllers/` | `[ApiController]` classes inheriting `ControllerBase`, with the routes, `[Authorize]` and OpenAPI attributes. Each action delegates to the feature's service. | `<Feature>Controller.cs` → `OrdersController.cs` |
| `Services/` | The service interface, with one method per operation, and the class that implements it, each in its own file. | `I<Entity>Service.cs`, `<Entity>Service.cs` → `IOrderService.cs`, `OrderService.cs` |
| `Services/` | The interface of an external system the feature needs. Its implementation goes in `Infrastructure/<Area>/`. | `I<Capability>.cs` → `IPaymentGateway.cs` |
| `Repositories/` | The repository interface and its EF Core class. This class is the only code of the feature that uses `AppDbContext`. | `I<Entity>Repository.cs`, `<Entity>Repository.cs` → `IOrderRepository.cs`, `OrderRepository.cs` |
| `Domain/` | Entities with their business rules. | `<Entity>.cs` → `Order.cs` |
| `Domain/` | Enums and value types. | `<Entity><Concept>.cs` → `OrderStatus.cs` |
| `Domain/` | Exceptions raised by the feature's rules. | `<Problem>Exception.cs` → `OrderNotCancellableException.cs` |
| `Dtos/` | `record`s with what the client sends, one per operation that has a body or filters. | `<Operation><Entity>Request.cs` → `CreateOrderRequest.cs` |
| `Dtos/` | `record`s with what the API returns, including their `From` mapper. | `<Entity>Response.cs` → `OrderResponse.cs` |
| `Validators/` | FluentValidation `AbstractValidator<T>` classes, one per request. Only the shape of the request is checked here; business rules go in `Domain/`. | `<Request>Validator.cs` → `CreateOrderRequestValidator.cs` |

### Folders outside the features

| Folder | Files that go in it | Example |
| --- | --- | --- |
| `Configuration/` | One Options class per section of `appsettings.json`, with the section name as a constant, and its binding. | `PaymentOptions.cs` |
| `Composition/` | Extension methods over `IServiceCollection` or `WebApplication` that `Program.cs` calls: one file per feature or area it registers. | `OrdersRegistration.cs` |
| `Scheduling/` | `BackgroundService` classes that run on a timer and call a feature's service. | `ExpireOrdersJob.cs` |
| `HealthChecks/` | `IHealthCheck` classes, one per dependency. | `RedisHealthCheck.cs` |
| `ErrorHandling/` | The `IExceptionHandler` and the stable error codes. | `GlobalExceptionHandler.cs`, `ErrorCodes.cs` |
| `Security/` | Authorization policies and access to the authenticated user. | `AuthorizationPolicies.cs`, `CurrentUser.cs` |
| `Infrastructure/<Area>/` | Clients of external systems and wrappers of technical libraries, implementing an interface owned by a feature or by `Shared/`. | `Payments/HttpPaymentGateway.cs` |
| `Persistence/` | `AppDbContext` with every entity mapping, and the DbUp runner. No feature repositories. | `AppDbContext.cs`, `DatabaseMigrator.cs` |
| `Validation/` | The action filter that runs the validators, and the single place that derives validation codes. No validators of a feature. | `ValidationFilter.cs` |
| `Logging/` | Correlation ID middleware, the `DispatchProxy` logging decorator, and the Serilog setup. | `CorrelationIdMiddleware.cs`, `OperationLoggingProxy.cs` |
| `Utils/` | Stateless helpers that know no feature. | `TextNormalizer.cs` |
| `Shared/` | Contracts several features use and none owns. | `Pagination/PagedResponse.cs` |
| `db/migration/` | DbUp SQL scripts. | `V001__schema.sql` |
| `tests/` | The three test projects described in [testing](testing.md#test-projects--mechanics). | `Api.UnitTests/Features/Orders/OrderTests.cs` |

- **`Program.cs` only composes**: reads top to bottom as the list of registrations and middleware order; registration details live in the extension methods of `Composition/`.
- **Method names of a service** say what the operation does: `CreateAsync`, `CancelAsync`, `ListAsync`.

### Stack-specific additions to "Adding something new"

- **New operation**: a method on the feature's service interface and its implementation, with its request record in `Dtos/` and its FluentValidation validator in `Validators/`.
- **New feature with table**: entity in `Features/<Feature>/Domain/`, its mapping in `AppDbContext` (including query filter when tenant-scoped), and repository interface and implementation in `Features/<Feature>/Repositories/`. Register the repository in DI, and the service behind the `DispatchProxy` logging decorator.
- **New setting**: Options class in `Configuration/` with section name as a constant, bound at startup and injected as `IOptions<T>`, passed to containers as `Section__Key`.

## Configuration & secrets

Builds on [backend-conventions](../backend-conventions.md#configuration--secrets):

- `appsettings.json` is committed (non-secret defaults: log levels, `AllowedHosts`). `appsettings.Development.json` and other environment variants are in `.gitignore` and never committed. Containers pass keys as `Section__Key`.
- Because config is layered across two JSON files (no single `.env.example` covers both), the API's `README.md` holds the placeholder template (e.g. `"Default": "Host=localhost;Port=5432;Database=<db_name>;Username=<user>;Password=<password>"`).
- Use `IOptions<T>`. Every read or binding of `IConfiguration` lives in `Configuration/` — never `IConfiguration["Some:Key"]` or `GetSection` outside it.

## Conventions & coding standards

- **NuGet & dependencies**: exact versions in `.csproj`; enable `packages.lock.json` in `Directory.Build.props`, restore with `--locked-mode` in the Dockerfile; run vulnerability checks with `dotnet list package --vulnerable`.
- **JSON**: `camelCase` is the framework default — no per-property `[JsonPropertyName]`; DTO properties stay `PascalCase`.
- **Enums**: `JsonStringEnumConverter` with `JsonNamingPolicy.SnakeCaseUpper` across API boundaries (`PENDING`); stored by name in Postgres with `HasConversion<string>()` (`Pending`) and a `CHECK` constraint.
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
public void Cancel(DateTimeOffset cancelledAt)
{
    if (Status == OrderStatus.Pending)
    {
        if (cancelledAt <= CancellableUntil)
        {
            Status = OrderStatus.Cancelled;
            return;
        }
    }
    throw new InvalidOperationException("Cannot cancel order");
}

// Good
public void Cancel(DateTimeOffset cancelledAt)
{
    if (Status != OrderStatus.Pending) throw new OrderNotCancellableException(Id, Status);
    if (cancelledAt > CancellableUntil) throw new OrderCancellationExpiredException(Id, CancellableUntil);

    Status = OrderStatus.Cancelled;
}
```

- **Doc-comments**: `///` when [engineering-principles](../../00-global/engineering-principles.md) calls for one (e.g. `.Select().GroupBy().Aggregate()` pipelines, nested generics, reflection, expression trees, Strategy/Visitor patterns).

## Authentication & authorization

- Built-in `Microsoft.AspNetCore.Authentication.JwtBearer` for token validation and policy-based `[Authorize]`. The web client's cookie ([backend-conventions](../backend-conventions.md#authentication--authorization)) is read in `JwtBearerEvents.OnMessageReceived`, with the built-in antiforgery services for CSRF.

## API documentation

Builds on [rest-api-design](../rest-api-design.md#documented-via-openapi-no-exceptions):

- **`Microsoft.AspNetCore.OpenApi`** (`AddOpenApi()` / `app.MapOpenApi()`, built into .NET 9+) generates the OpenAPI spec — no Swashbuckle for generation.
- **Swagger UI** (`Swashbuckle.AspNetCore.SwaggerUI`) at `/swagger`, wired in the same block as `app.MapOpenApi()`: `app.UseSwaggerUI(options => options.SwaggerEndpoint("../openapi/v1.json", "API v1"))`.
- XML doc comments (`/// <summary>`) on every action (and non-trivial DTO properties), with `<GenerateDocumentationFile>true</GenerateDocumentationFile>` and `<NoWarn>$(NoWarn);CS1591</NoWarn>` in `.csproj` (without it, every public member that needs no comment raises a warning), plus `[ProducesResponseType]` for every possible status (including `422` whenever the request has a validator):

```csharp
/// <summary>Creates an order placed by the authenticated user.</summary>
[HttpPost("")]
[ProducesResponseType(typeof(OrderResponse), StatusCodes.Status201Created)]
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
- `Roslynator` and `SonarAnalyzer.CSharp` only when the developer asks for them, in addition to the commands above.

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
- When several writes must succeed atomically, one repository method opens a transaction (`await using` + `BeginTransactionAsync(ct)`) and calls `CommitAsync(ct)` only after the last write succeeds (disposing before commit rolls back). When the decision between writes belongs to the operation, pass it as a delegate executed inside the repository's transaction. A write that belongs to another feature goes in that same delegate, through the other feature's service: both share the request's `AppDbContext`, so a repository method joins the transaction already open and begins one only when there is none. Reads guarding a write under concurrent requests require concurrency control (a lock or concurrency token).

## Caching

- `Microsoft.Extensions.Caching.StackExchangeRedis` (`IDistributedCache`) for key/value caching, or `StackExchange.Redis` directly when pub/sub or specialized data structures are needed.

## Validation

- **FluentValidation**, one validator per request/command, decoupled from the DTO.
- One action filter runs registered validators for every action's arguments automatically — never validate by hand inside controller actions.

## Request flow

- Every feature service is injected via its interface and registered behind one logging decorator (`DispatchProxy`), recording the operation (`OrderService.CreateAsync`), start, outcome, and duration.
