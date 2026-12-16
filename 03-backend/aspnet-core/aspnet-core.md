---
tags: [backend, aspnet-core, dotnet, csharp]
---

# ASP.NET Core

Default backend for any project that needs a dedicated backend — see [tech-stack-map](../../00-global/tech-stack-map.md).

## Project structure

Use [Vertical Slice Architecture](architecture-principles.md) in one ASP.NET Core application project. Group endpoints by feature using Controllers with `[ApiController]` and attribute routing. For example, the orders feature owns its controller and entity. At the feature root there are only controllers and operations. An operation with files of its own (request, validator, response) gets a folder with all of them; everything else the operations share (entities, enums, responses, repository interfaces and implementations, rules, exceptions) goes in the feature's `Shared/`. A feature with neither operations nor a controller of its own keeps its files directly in its folder. There is no central repositories folder.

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

- **`Program.cs` only composes**: it reads top to bottom as the list of what is registered and the middleware order. The detail of each registration lives in an extension method.
- **Every namespace follows its folders**, enforced at build time (see [Static analysis](#static-analysis)).

## Where each thing goes

Go down the list and stop at the **first** question answered with yes. It decides the folder in the API project. Each folder is created only when it has a file.

| # | Question about the new code | Folder |
| --- | --- | --- |
| 1 | Is it a SQL schema change? | `db/migration/` |
| 2 | Does it define or read a setting from `appsettings` or the environment? | `Configuration/` |
| 3 | Does it register or wire something at startup? | `Composition/` — a registration may instead stay next to what it registers |
| 4 | Is it a background job that runs on a timer? | `Scheduling/` |
| 5 | Is it a dependency health check? | `HealthChecks/` |
| 6 | Does it turn exceptions into HTTP errors, or define a code for that response? | `ErrorHandling/` |
| 7 | Does it decide, for the API as a whole, who the caller is or what they may do? An access rule of one business area does not count | `Security/` |
| 8 | Does it talk to an external system other than the application database, or wrap a technical library? | `Infrastructure/<Area>/` |
| 9 | Is it EF Core code (context, mappings, converters, query extensions)? | `Persistence/` |
| 10 | Is it request validation or model binding that applies to any feature? | `Validation/` |
| 11 | Is it request logging (correlation ID) or a log setting? | `Logging/` |
| 12 | Is it a helper that keeps no state, knows no feature type, encodes no business rule and touches no database or external system? Yes even if only one feature uses it | `Utils/` |
| 13 | Does it belong to one business area? | `Features/<Feature>/` |
| 14 | Is it a contract or type that several features rely on and none of them owns? | `Shared/` |

If no question gets a yes, ask the developer instead of picking a folder or creating a new one.

Cases that look like two folders at once:

- **A type of one feature that other features also use** stays in its owner's feature. Being used elsewhere never moves it to `Shared/`.
- **An interface and its implementation**: the interface goes where its consumer is (the owning feature, or `Shared/` when it has no owner); an implementation that uses an external system goes in `Infrastructure/`.
- **An exception**: raised by one feature, in that feature; raised by one guard or client, next to it; otherwise `Shared/`.
- **A constant** that no setting changes lives next to what it configures, never in `Configuration/`.

## Adding something new

### A new operation in an existing feature

1. **Operation**: an interface and its class (`ICreateOrder`, `CreateOrder`) in the same file, with its request and validator, placed as in [Project structure](#project-structure).
2. **Response**: a `…Response` record with a `From(...)` mapper that exposes only log-safe fields to the operation log.
3. **Data**: add the method to the repository interface and its implementation.
4. **Register** the operation in the DI container, behind the logging decorator (see [Request flow](#request-flow)).
5. **Endpoint** in the feature's controller: route, authorization and OpenAPI documentation.
6. **Tests**, when warranted — see [testing.md](testing.md).

### A new feature with its own table

1. **Table** in a migration script — see [Data access](#data-access).
2. **Entity** in `Features/<Feature>/Shared/`.
3. **Mapping** in `AppDbContext`, including its query filter when the entity is tenant-scoped.
4. **Repository**: interface and implementation in the feature's `Shared/`, registered in DI.
5. **Controller** at the feature root, then each operation as above.

### A new setting

1. **Options class** in `Configuration/`, with its section name as a constant.
2. **Bind** it at startup and inject `IOptions<T>` where it is used.
3. **Add it** to the configuration template in the README (see [Configuration & secrets](#configuration--secrets)).
4. **Pass it** to the containers as `Section__Key`.

## Configuration & secrets

- `appsettings.json` is committed and holds only non-secret defaults (log levels, `AllowedHosts`). `appsettings.Development.json` and any other environment-specific variant hold real values (connection strings, credentials, API keys): they are listed in `.gitignore` and **never committed** (see [git-conventions](../../00-global/git-conventions.md)). In a container the same keys are set as environment variables (`Section__Key`).
- The API's **`README.md` documents a template** for those files — every key the app expects, with placeholder values (e.g. `"Default": "Host=localhost;Port=5432;Database=<db_name>;Username=<user>;Password=<password>"`) — so a new developer (or agent) can copy the template and fill in real local values without guessing the config's shape. See [readme-conventions](../../00-global/readme-conventions.md).
- This is the ASP.NET Core equivalent of the `.env`/`.env.example` pattern, adapted because JSON config here is layered across two files rather than one — a README is what documents the combined shape, since there isn't a single `.example` file that covers both.

## Conventions

- Endpoint routes, config keys, claim types, cache keys: constants, never magic strings — see [engineering-principles](../../00-global/engineering-principles.md). A route template written in a controller attribute is the framework's own idiom and stays there; a route path built or used anywhere else in code is a constant.
- **`camelCase` JSON, per [rest-api-design](../rest-api-design.md)** — the framework's default, so no per-property `[JsonPropertyName]` attribute. DTO properties stay PascalCase (normal C# convention).
- Enums serialized as `UPPER_SNAKE_CASE` strings (`JsonStringEnumConverter` with `JsonNamingPolicy.SnakeCaseUpper`), never as raw ints, across any API boundary. In the database they are stored by name, in a column with a `CHECK` constraint.
- NuGet packages are referenced with an exact version; `packages.lock.json` is enabled in `Directory.Build.props` and restored with `--locked-mode` in the Dockerfile.
- Use operation-specific request and response DTOs for HTTP bodies, as described in [REST API design](../rest-api-design.md#request-and-response-bodies).
- Use `IOptions<T>` for configuration. Options classes and every read or binding of `IConfiguration` live in `Configuration/`; never `IConfiguration["Some:Key"]` or `GetSection` anywhere else.
- **Every endpoint must be explicitly and clearly identifiable, no exceptions**: every `[HttpGet]`/`[HttpPost]`/`[HttpPut]`/`[HttpDelete]` gets an explicit route template — never left bare relying only on the class-level `[Route("api/[controller]")]` to carry the whole path (e.g. `[HttpGet("{id}")]`, not a parameterless `[HttpGet]` on a method that clearly needs `{id}`). Reference actions via `nameof()` (`CreatedAtAction(nameof(GetById), ...)`), which is compiler-checked, rather than magic strings; add an explicit `Name = "..."` only when using `CreatedAtRoute`/`LinkGenerator` instead of `CreatedAtAction`.

## Authentication & authorization

ASP.NET Core's own built-in authentication/authorization middleware (`Microsoft.AspNetCore.Authentication.JwtBearer` for token validation, policy-based `[Authorize]`) is the default — never a custom auth scheme unless there's a specific reason. **Which identity provider issues the tokens (Keycloak, Auth0, Entra ID, a project's own OIDC server, etc.) is a per-project decision, not fixed by this note** — implement whichever provider the developer specifies, pointed at that provider's own OIDC issuer/metadata endpoint.

## API documentation

Documented via OpenAPI — see [rest-api-design](../rest-api-design.md) for the mandate and the restraint rule on DTO docs; this note only adds ASP.NET Core's own library and mechanism.

- **`Microsoft.AspNetCore.OpenApi`** (`AddOpenApi()` / `app.MapOpenApi()`, built into the SDK since .NET 9) generates the OpenAPI document — no Swashbuckle needed just for generation.
- Use Swagger UI (`Swashbuckle.AspNetCore.SwaggerUI`) at `/swagger`. In the same block as `app.MapOpenApi()`, call `app.UseSwaggerUI(options => options.SwaggerEndpoint("../openapi/v1.json", "API v1"))` to point the UI at the generated document.
- XML doc comments (`/// <summary>`) on every action, plus `[ProducesResponseType]` for every possible response status the action can actually return (including the 422 whenever the request has a validator):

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

- Unnecessary `using` directives (IDE0005) and namespaces that don't match their folder (IDE0130) are warnings in `.editorconfig`, and `EnforceCodeStyleInBuild` makes the build report them.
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
    - Scripts live in `db/migration/`, next to `src/`, named `V{number}__{description}.sql` (e.g. `V001__schema.sql`, `V002__performance_indexes.sql`), zero-padded and strictly sequential. Until the first production deploy the schema is a single `V001__schema.sql` that may be edited in place (recreate local databases afterwards). From that deploy on, a shipped script is never edited — a schema change is a new script.
  - Scripts are embedded as assembly resources (`<EmbeddedResource Include="..\db\migration\**\*.sql" />` in `Api.csproj`). At startup, pass the API assembly to `WithScriptsEmbeddedInAssembly`.
  - Applied at startup via DbUp's `DeployChanges.To.PostgresqlDatabase(...).WithScriptsEmbeddedInAssembly(...).WithTransactionPerScript()`, gated behind a config flag (e.g. `RunMigrations`) so it can be disabled for a given environment/replica when needed.
  - Wrap the upgrade in a Postgres advisory lock (`pg_advisory_lock`/`pg_advisory_unlock` with a stable, arbitrary numeric key) around the DbUp run — this is what makes it safe for multiple replicas to start simultaneously: only one actually runs pending scripts, the rest block on the lock and find nothing pending once they get it.
  - EF Core's `DbContext`/Fluent API configuration must match the schema the SQL scripts already created — the entity mappings describe an existing schema, they never generate one. No `Migrations/` folder, no `dotnet ef database update`.

### Repositories and transactions

An operation never uses `AppDbContext` directly: it depends on the repository interface its feature owns, and the repository implementation does the queries and saves its own writes.

When several writes must succeed together, one repository method performs them: it opens a transaction with `await using` and `BeginTransactionAsync(ct)`, and calls `CommitAsync(ct)` only after the last write succeeds. If an exception leaves the scope before the commit, disposing the transaction rolls it back. When the decision between those writes belongs to the operation, the repository method receives it as a delegate and runs it inside its transaction. Reads that guard a write under concurrent requests also need concurrency control (a lock or a concurrency token).

## Caching

**Redis** — `Microsoft.Extensions.Caching.StackExchangeRedis` (`IDistributedCache`) for straightforward key/value caching, or `StackExchange.Redis` directly when more control is needed (pub/sub, specific data structures).

- Every cached entry has an explicit TTL appropriate to how stale the data is allowed to be — no un-expiring entries unless deliberately intended as a persistent store (which Redis isn't; that's Postgres's job).
- Redis is a cache, not a system of record — never store data there that doesn't also exist, or can't be rebuilt, in Postgres.

## Validation

- **FluentValidation**, one validator per request/command, decoupled from the DTO itself.
- One action filter runs the registered validators for every action's arguments, so no action validates by hand.

## Request flow

- No mediator library is used. Controllers inject feature operations directly via constructor injection (ASP.NET Core's own DI container — no external library needed here) — the idiomatic pattern for this stack, keeping the codebase approachable.
- Every operation is injected through its interface and registered behind one logging decorator (a `DispatchProxy`), so its start, outcome and duration are logged without code in the operation. Requests and responses decide which of their fields are safe to log.

## Error handling & logging

See [error-handling.md](error-handling.md) for the global exception-handling mechanism, structured logging, and correlation ID propagation.

## Testing

See [testing.md](testing.md) for the testing stack, structure, and mocking conventions.
