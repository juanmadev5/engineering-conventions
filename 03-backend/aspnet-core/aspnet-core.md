---
tags: [backend, aspnet-core, dotnet, csharp]
---

# ASP.NET Core

Default backend for any project that needs a dedicated backend — see [tech-stack-map](../../00-global/tech-stack-map.md).

## Project structure

Use [Vertical Slice Architecture](architecture-principles.md) in one ASP.NET Core application project. Group endpoints by feature using Controllers with `[ApiController]` and attribute routing. For example, the orders feature owns its controller and entity. Its create and cancel operations each have their own folder as they grow.

```text
src/Api/
  Api.csproj
  Program.cs
  Features/Orders/
    OrdersController.cs
    Order.cs
    Create/
      CreateOrder.cs
      CreateOrderRequest.cs
      CreateOrderResponse.cs
    Cancel/
      CancelOrder.cs
  Persistence/AppDbContext.cs
  db/migration/
tests/Api.Tests/Features/Orders/Cancel/CancelOrderTests.cs
```

## Configuration & secrets

- `appsettings.json`, `appsettings.Development.json`, and any other environment-specific variant hold **real, environment-specific values** (connection strings, credentials, API keys) — they are never committed with those values in place, same as `.env` on the frontend (see [git-conventions](../../00-global/git-conventions.md)). Add them to `.gitignore`.
- Instead, the backend project root has a **`README.md` documenting a template** for both `appsettings.json` and `appsettings.Development.json` — every key the app expects, with placeholder values (e.g. `"Default": "Host=localhost;Port=5432;Database=<db_name>;Username=<user>;Password=<password>"`) — so a new developer (or agent) can copy the template and fill in real local values without guessing the config's shape. See [readme-conventions](../../00-global/readme-conventions.md) for when a per-service README like this one is warranted.
- This is the ASP.NET Core equivalent of the `.env`/`.env.example` pattern, adapted because JSON config here is layered across two files rather than one — a README is what documents the combined shape, since there isn't a single `.example` file that covers both.

## Conventions

- Endpoint routes, config keys, claim types, cache keys: constants, never magic strings — see [engineering-principles](../../00-global/engineering-principles.md).
- **`snake_case` JSON, per [rest-api-design](../rest-api-design.md)** — set `JsonNamingPolicy.SnakeCaseLower` as the global `PropertyNamingPolicy` via `AddControllers().AddJsonOptions(...)`, instead of the framework's camelCase default. DTO properties themselves stay PascalCase (normal C# convention) — the naming policy is what converts them at the wire boundary, not a per-property `[JsonPropertyName]` attribute.
- Enums serialized as strings (`.name` equivalent — `JsonStringEnumConverter`), never as raw ints, across any API boundary.
- Use operation-specific request and response DTOs for HTTP bodies, as described in [REST API design](../rest-api-design.md#request-and-response-bodies).
- Use `IOptions<T>` (or equivalent) for configuration, never `IConfiguration["Some:Key"]` scattered through the codebase.
- **Every endpoint must be explicitly and clearly identifiable, no exceptions**: every `[HttpGet]`/`[HttpPost]`/`[HttpPut]`/`[HttpDelete]` gets an explicit route template — never left bare relying only on the class-level `[Route("api/[controller]")]` to carry the whole path (e.g. `[HttpGet("{id}")]`, not a parameterless `[HttpGet]` on a method that clearly needs `{id}`). Reference actions via `nameof()` (`CreatedAtAction(nameof(GetById), ...)`), which is compiler-checked, rather than magic strings; add an explicit `Name = "..."` only when using `CreatedAtRoute`/`LinkGenerator` instead of `CreatedAtAction`.

## Authentication & authorization

ASP.NET Core's own built-in authentication/authorization middleware (`Microsoft.AspNetCore.Authentication.JwtBearer` for token validation, policy-based `[Authorize]`) is the default — never a custom auth scheme unless there's a specific reason. **Which identity provider issues the tokens (Keycloak, Auth0, Entra ID, a project's own OIDC server, etc.) is a per-project decision, not fixed by this note** — implement whichever provider the developer specifies, pointed at that provider's own OIDC issuer/metadata endpoint.

## API documentation

Documented via OpenAPI — see [rest-api-design](../rest-api-design.md) for the mandate and the restraint rule on DTO docs; this note only adds ASP.NET Core's own library and mechanism.

- **`Microsoft.AspNetCore.OpenApi`** (`AddOpenApi()` / `app.MapOpenApi()`, built into the SDK since .NET 9) generates the OpenAPI document — no Swashbuckle needed just for generation.
- Use Swagger UI (`Swashbuckle.AspNetCore.SwaggerUI`) at `/swagger`. In the same block as `app.MapOpenApi()`, call `app.UseSwaggerUI(options => options.SwaggerEndpoint("../openapi/v1.json", "API v1"))` to point the UI at the generated document.
- XML doc comments (`/// <summary>`) on every action, plus `[ProducesResponseType]` for every possible response status the action can actually return:

  ```csharp
  /// <summary>Creates an order placed by the authenticated user.</summary>
  [HttpPost("")]
  [ProducesResponseType(typeof(CreateOrderResponse), StatusCodes.Status201Created)]
  [ProducesResponseType(StatusCodes.Status400BadRequest)]
  public async Task<IActionResult> Create(CreateOrderRequest request) { ... }
  ```

  Set `<GenerateDocumentationFile>true</GenerateDocumentationFile>` in the `.csproj` so XML comments actually flow into the generated OpenAPI document.
- DTO property docs: XML doc comments, where [rest-api-design](../rest-api-design.md)'s restraint rule calls for one.

## API versioning

Put the major version directly in the controller route, for example `[Route("api/v1/orders")]`. For a breaking change, add a controller at `api/v2/orders` and keep v1 available during migration, per [rest-api-design](../rest-api-design.md).

## API conventions — pagination & filtering

Paginated and filtered per [rest-api-design](../rest-api-design.md) — this note only adds where the shared types live in ASP.NET Core's own layout.

- The pagination request/response types, the default/max page size constants, and the query-param names are defined once, in `Shared/Pagination/`, and reused by every paginated endpoint — never redefined per feature, per [engineering-principles](../../00-global/engineering-principles.md)'s DRY rule.

## Static analysis

Mandatory before considering any task done — see [engineering-principles](../../00-global/engineering-principles.md).

- `dotnet build` — Roslyn analyzers (`Microsoft.CodeAnalysis.NetAnalyzers`) are enabled by default in SDK-style projects and run on every build; must be clean, no new warnings.
- `dotnet format --verify-no-changes` — validates style/`.editorconfig` compliance without modifying files; fails if anything would need reformatting.
- For deeper checks on large projects, add `Roslynator` or `SonarAnalyzer.CSharp` as analyzer packages — optional, not a substitute for the two commands above.

## Data access

Keep EF Core Fluent API mappings in `AppDbContext.cs`. Give each entity a private method and call it explicitly from `OnModelCreating`. Configure table and column names in PostgreSQL `snake_case`, relationships, indexes, conversions and query filters there. The DbUp SQL scripts define the schema.

```csharp
protected override void OnModelCreating(ModelBuilder modelBuilder)
{
    ConfigureOrder(modelBuilder.Entity<Order>());
}

private static void ConfigureOrder(EntityTypeBuilder<Order> order)
{
    order.ToTable("orders");
    order.HasKey(o => o.Id);
    order.Property(o => o.Id).HasColumnName("id");
}
```

Keep shared mapping rules in typed private helpers on the same context. For tenant-scoped entities, call the helper explicitly from each applicable mapping and have the query filter read the current tenant from the context. This keeps the scope of each filter visible during review. Avoid separate `IEntityTypeConfiguration<T>` files, assembly scanning with `ApplyConfigurationsFromAssembly`, and reflection to attach mappings or filters.

- **Schema changes never go through `dotnet ef migrations` / EF Core Migrations.** Every SQL database backend uses **DbUp** (`dbup-postgresql`) with hand-written, versioned SQL scripts instead — this is mandatory, not a per-project choice:
  - Scripts live in `db/migration/` in the API project, named `V{number}__{description}.sql` (e.g. `V001__schema.sql`, `V002__performance_indexes.sql`), zero-padded and strictly sequential. Once a script has shipped (merged, let alone deployed), it's never edited — a schema change after the fact is a new script, same as an immutable migration in any system.
  - Scripts are embedded as assembly resources (`<EmbeddedResource Include="db\migration\**\*.sql" />` in `Api.csproj`). At startup, pass the API assembly to `WithScriptsEmbeddedInAssembly`.
  - Applied at startup via DbUp's `DeployChanges.To.PostgresqlDatabase(...).WithScriptsEmbeddedInAssembly(...).WithTransactionPerScript()`, gated behind a config flag (e.g. `RunMigrations`) so it can be disabled for a given environment/replica when needed.
  - Wrap the upgrade in a Postgres advisory lock (`pg_advisory_lock`/`pg_advisory_unlock` with a stable, arbitrary numeric key) around the DbUp run — this is what makes it safe for multiple replicas to start simultaneously: only one actually runs pending scripts, the rest block on the lock and find nothing pending once they get it.
  - EF Core's `DbContext`/Fluent API configuration must match the schema the SQL scripts already created — the entity mappings describe an existing schema, they never generate one. No `Migrations/` folder, no `dotnet ef database update`.

### Transactions in feature operations

The operation that coordinates a business change owns the save. For example, `CreateOrder` updates a tracked product's stock and adds the order using the same `AppDbContext`, then calls `SaveChangesAsync(ct)` once. Helpers stage their changes on that context and leave the save to the caller. A read-only operation needs no save.

EF Core wraps the writes from that save in one transaction. If inserting the order fails, the stock update rolls back too. Reads performed before the save are outside its automatic transaction, so stock reservations under concurrent requests also need concurrency control.

When an operation requires multiple saves that must succeed together, open a transaction with `await using` and `BeginTransactionAsync(ct)` before the first save. Call `CommitAsync(ct)` only after the final save succeeds. If an exception exits the scope before commit, disposing the transaction rolls it back.

## Caching

**Redis** — `Microsoft.Extensions.Caching.StackExchangeRedis` (`IDistributedCache`) for straightforward key/value caching, or `StackExchange.Redis` directly when more control is needed (pub/sub, specific data structures).

- Every cached entry has an explicit TTL appropriate to how stale the data is allowed to be — no un-expiring entries unless deliberately intended as a persistent store (which Redis isn't; that's Postgres's job).
- Redis is a cache, not a system of record — never store data there that doesn't also exist, or can't be rebuilt, in Postgres.

## Validation

- **FluentValidation**, one validator per request/command, decoupled from the DTO itself.

## Request flow

- No mediator library is used. Controllers inject feature operations directly via constructor injection (ASP.NET Core's own DI container — no external library needed here) — the idiomatic pattern for this stack, keeping the codebase approachable.

## Error handling & logging

See [error-handling.md](error-handling.md) for the global exception-handling mechanism, structured logging, and correlation ID propagation.

## Testing

See [testing.md](testing.md) for the testing stack, structure, and mocking conventions.
