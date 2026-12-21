---
tags: [backend, architecture]
---

# Backend Architecture

Applies to **every** backend project, building on [architecture-principles](../00-global/architecture-principles.md). Each backend stack's own note adds its exact folder casing, framework idioms, and concrete layout tree.

## Feature-first layout

Organize code by feature (business area) first, inside one application project/module. There are no top-level layer folders (`controllers/`, `services/`, `repositories/`) shared by every feature: what a feature needs lives inside the feature. Each backend stack's note fixes **one** of these two layouts inside a feature, and every project on that stack uses it:

- **Vertical slices**: the feature is organized by operation.
  - At the feature root live only controllers and operations. An operation with files of its own (request, validator, response) gets its own folder/package containing all of them. Everything else shared by the feature's operations (entities, enums, shared responses, repository interfaces/implementations, rules, exceptions) goes in the feature's `shared` folder/package.
  - Keep the operation, its request/response DTOs, and any operation-specific validation or mapping together.
- **Layers per feature**: the feature is organized by layer, one folder/package per layer, created only once it has a file:
  - `controller/`: the feature's controllers.
  - `service/`: one service per feature (interface and implementation) with one public method per operation, plus the feature's helper components and the interfaces it needs from outside (implemented in `infrastructure/`).
  - `repository/`: the feature's repository interfaces/implementations.
  - `domain/`: entities, enums, value types and business rules.
  - `dto/`: request, response, and result types crossing the service boundary.
  - A feature whose controllers serve clearly separate resources may have one service per resource instead of one per feature.

In both layouts:

- **Feature controllers** handle routing, binding, and HTTP status codes, injecting operations or services via constructor injection.
- A feature with neither operations nor a controller of its own keeps its files directly in its folder/package (vertical slices) or in its layer folders/packages (layers per feature). There is no central repositories folder.
- **Put rules shared by operations on the feature model** (unit-testable without an HTTP server or database); exercise database queries and writes in integration tests.
- **Ownership over convenience**: keep types used by several operations in their owning feature, even when other features also use them. Move a contract or infrastructure component to a shared location only when several features rely on it and none owns it.
- **Entry point only composes/bootstraps**: detailed registration and wiring live in dedicated configuration/composition units.
- **Namespaces/packages match folders**, enforced at build time (see the stack's `## Static analysis`).

## Where each thing goes

Go down the list and stop at the **first** question answered with yes. Folder casing follows the stack's convention (see the stack note's layout tree).

| # | Question about the new code | Area |
| --- | --- | --- |
| 1 | Is it a SQL schema change? | Migrations folder (`db/migration/`) |
| 2 | Does it define or read a setting from config files or the environment? | `configuration/` |
| 3 | Does it register beans/services or wire something at startup? | `composition/` — a registration may instead stay next to what it wires |
| 4 | Is it a background job that runs on a timer? | `scheduling/` |
| 5 | Is it a dependency health check? | `healthchecks/` / `health/` |
| 6 | Does it turn exceptions into HTTP errors, or define a code for that response? | `errorhandling/` |
| 7 | Does it decide, for the API as a whole, who the caller is or what they may do? (A single business area's rule does not count.) | `security/` |
| 8 | Does it talk to an external system other than the application database, or wrap a technical library? | `infrastructure/<area>/` |
| 9 | Is it shared ORM/persistence setup (context, mappings, base entities, converters, naming)? | `persistence/` |
| 10 | Is it request validation or model binding that applies to any feature? | `validation/` |
| 11 | Is it request logging (correlation ID) or a log setting? | `logging/` |
| 12 | Is it a stateless helper that knows no feature type, encodes no business rule, and touches no database or external system? (Yes even if only one feature uses it.) | `utils/` |
| 13 | Does it belong to one business area? | The feature's folder/package |
| 14 | Is it a contract or type that several features rely on and none of them owns? | `shared/` |

If no question gets a yes, ask the developer instead of picking a folder or creating a new one.

Cases that look like two places at once:

- **A type of one feature that other features also use** stays in its owner's feature. Being used elsewhere never moves it to `shared/`.
- **An interface and its implementation**: the interface goes where its consumer is (the owning feature, or `shared/` when it has no owner); an implementation talking to an external system goes in `infrastructure/`.
- **An exception**: raised by one feature, in that feature; raised by one guard or client, next to it; otherwise `shared/`.
- **A constant** that no setting changes lives next to what it configures, never in `configuration/`.

## Adding something new

### A new operation in an existing feature

1. **Operation**: with vertical slices, an interface + implementation with its request (and validator where applicable); with layers per feature, a method on the feature's service interface and implementation, with its request in `dto/`. Placed per the stack's layout.
2. **Response**: a `…Response` record with a `From`/`from` mapper exposing only log-safe fields to the operation log.
3. **Data**: add the query/method to the feature's repository interface (and implementation, if explicit).
4. **Wiring / transaction**: make sure the operation runs behind the cross-cutting logging wrapper and mark its transaction boundary per the stack note.
5. **Endpoint** in the feature's controller: explicit route, authorization, and OpenAPI documentation.
6. **Tests**, when warranted — see [backend-conventions](backend-conventions.md#testing) and the stack's `testing.md`.

### A new feature with its own table

1. **Table** in a SQL migration script (see [backend-conventions](backend-conventions.md#data-access--migrations)).
2. **Entity** in the feature's `shared` (vertical slices) or `domain` (layers per feature) folder/package, tenant-scoped when the app is multi-tenant.
3. **Mapping & repository** per the stack note, the repository owned by the feature (`shared` or `repository` folder/package).
4. **Controller** at the feature root (vertical slices) or in its `controller` folder/package (layers per feature), then each operation as above.

### A new setting

1. **Typed config class** in `configuration/`, with its section/prefix name as a constant.
2. **Bind & inject** it where used — never raw key lookups outside `configuration/`.
3. **Document** it in the configuration template in the service's README.
4. **Pass it** to containers as an environment variable.
