---
tags: [backend, architecture]
---

# Backend Architecture

Applies to **every** backend project, building on [architecture-principles](../00-global/architecture-principles.md). Each backend stack's own note adds its exact folder names and casing, framework idioms, and concrete layout tree.

## Feature-first layout

Organize code by feature (business area) first, inside one application project/module. Every feature lives under `features/`, so the cross-cutting folders stay apart from business code. There are no top-level layer folders (`controllers/`, `services/`, `repositories/`) shared by every feature: what a feature needs lives inside the feature.

Inside a feature, code is organized by layer, one folder/package per layer, created only once it has a file. The names below are generic: each stack's note fixes the ones idiomatic in its ecosystem.

- `controller/`: the feature's controllers.
- `service/`: one service per feature (interface and implementation), plus the feature's helper components and the interfaces it needs from outside (implemented in `infrastructure/`).
- `repository/`: the feature's repository interfaces/implementations.
- `domain/`: entities, enums, value types and business rules.
- `dto/`: request, response, and result types crossing the service boundary.

Rules for every feature:

- **One service per feature**: its interface declares one public method per operation, named for what it does (create, cancel, list). A feature whose controllers serve clearly separate resources may have one service per resource instead.
- **Between features, go through the service**: services of other features are injected through their interfaces too; a feature never reaches into another feature's repository when that feature's service offers the operation.
- **Helpers stay private to the service** unless several operations of other classes need them; a rule shared by operations goes on the `domain/` model.
- **Feature controllers** handle routing, binding, and HTTP status codes, injecting the feature's service interface via constructor injection.
- A feature without a service or a controller of its own still keeps its files in its layer folders/packages. There is no central repositories folder.
- **Business rules on the `domain/` model are unit-tested directly** (testable without an HTTP server or database); exercise database queries and writes in integration tests.
- **Ownership over convenience**: keep types used by several operations in their owning feature, even when other features also use them. Move a contract or infrastructure component to a shared location only when several features rely on it and none owns it.
- **Entry point only composes/bootstraps**: detailed registration and wiring live in dedicated configuration/composition units.
- **Namespaces/packages match folders**, enforced at build time (see the stack's `## Static analysis`).

## Where each thing goes

Go down the list and stop at the **first** question answered with yes. Folder names and casing follow the stack's convention (see the stack note's layout tree).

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

1. **Operation**: a method on the feature's service interface and implementation, with its request in `dto/` (and its validator, where applicable, per the stack note).
2. **Response**: a `…Response` record in `dto/` with a `From`/`from` mapper exposing only log-safe fields to the operation log.
3. **Data**: add the query/method to the feature's repository interface (and implementation, if explicit).
4. **Wiring / transaction**: make sure the operation runs behind the cross-cutting logging wrapper and mark its transaction boundary per the stack note.
5. **Endpoint** in the feature's controller: explicit route, authorization, and OpenAPI documentation.
6. **Tests**, when warranted — see [backend-conventions](backend-conventions.md#testing) and the stack's `testing.md`.

### A new feature with its own table

1. **Table** in a SQL migration script (see [backend-conventions](backend-conventions.md#data-access--migrations)).
2. **Entity** in the feature's `domain/`, tenant-scoped when the app is multi-tenant.
3. **Mapping & repository** per the stack note, the repository in the feature's `repository/`.
4. **Service** in the feature's `service/` and **controller** in its `controller/`, then each operation as above.

### A new setting

1. **Typed config class** in `configuration/`, with its section/prefix name as a constant.
2. **Bind & inject** it where used — never raw key lookups outside `configuration/`.
3. **Document** it in the configuration template in the service's README.
4. **Pass it** to containers as an environment variable.
