---
tags: [web, angular, typescript]
---

# Angular

Default for complex web apps with heavy business logic — see [tech-stack-map](../../00-global/tech-stack-map.md). Organized by feature (see [architecture-principles](architecture-principles.md)).

## Scaffolding

- **Angular CLI** (`ng new`), always. No server-side rendering unless the project specifically needs SSR (`ng new --ssr`).

## Project structure

``` text
src/app/
  features/
    <feature>/          # kebab-case, plural when it names a collection
      views/            # routed components
      components/       # components only this feature uses
      facades/          # injectable services with the feature's logic, including its forms
      services/         # HTTP implementation of the feature's API
      types/            # <name>-api.ts (abstract classes) and <name>.model.ts (data shapes)
      stores/           # <name>.store.ts, signal services, when it has global state
      constants/        # fixed values and lookup tables of the feature
      utils/            # pure helpers of the feature
  shared/               # what two or more features use, plus app-wide pieces
    api/                # HTTP interceptors and error normalization
    components/         # base inputs, buttons, dialogs and the like
    directives/  pipes/
    constants/          # route and storage-key constants
    errors/             # global error handler and fatal error state
    forms/              # reusable validators and their messages
    logging/
    testing/            # test helpers
    types/  utils/
  i18n/                 # setup and locales/<language>.json
  layout/  router/
```

- This is the shape, not a scaffold: a folder is created only when it has a file, per [engineering-principles](../../00-global/engineering-principles.md). A project with several web apps uses the same folder names in all of them.
- Standalone components by default (no `NgModule` boilerplate unless the project predates it or has a specific reason to keep modules).
- Business logic goes in facades, not in component classes. A view takes what it needs from its facade; the components under it only take inputs and emit outputs.

## Where each thing goes

Go down the list and stop at the **first** question answered with yes. It decides the folder under `src/app/`.

| # | Question about the new code | Folder |
| --- | --- | --- |
| 1 | Is it text the user reads? | `i18n/locales/` |
| 2 | Is it a route or a guard? | `router/` (route names or paths in `shared/constants/`) |
| 3 | Is it the frame around the screens (menu, header)? | `layout/` |
| 4 | Is it how every request is sent or how its errors are read? | `shared/api/` |
| 5 | Is it the global error handler or a fatal error state? | `shared/errors/` |
| 6 | Do two or more features use it? | `shared/`, in the folder that matches what it is |
| 7 | Is it a whole screen with a route? | `features/<feature>/views/` |
| 8 | Is it a piece of a screen (it has a template)? | `features/<feature>/components/` |
| 9 | Does it decide something, coordinate a screen's data or hold a form? | `features/<feature>/facades/` |
| 10 | Does it call the API? | `features/<feature>/services/`, with its abstract class in `types/` |
| 11 | Is it only the shape of data? | `features/<feature>/types/` |
| 12 | Is it state that must survive leaving the screen? | `features/<feature>/stores/` |
| 13 | Is it a value that never changes, or a lookup table? | `features/<feature>/constants/` |
| 14 | Is it a function with no state and no Angular? | `features/<feature>/utils/` |

If no question gets a yes, ask the developer instead of picking a folder or creating a new one.

Cases that look like two places at once:

- **Something of one feature that another starts using** stays in its feature while it is about that business area; it moves to `shared/` when no feature owns it.
- **A business rule inside a component** (a condition, a calculation, a conversion before sending) belongs in the facade.
- **A constant used by one file** stays in that file, named.

## Adding something new

### A new operation in an existing feature

1. **Shapes**: request and response in `types/<name>.model.ts`, with the API's field names.
2. **Abstraction**: the method in the abstract class in `types/<name>-api.ts`.
3. **HTTP**: implement it in `services/`. Never call `HttpClient` from a facade or a component.
4. **Logic** in a facade that injects the abstraction, so a test can replace it. The view only draws and forwards events.
5. **Form**, if the user types something — see [Forms](#forms).
6. **Texts** in every locale file, including a label for any new code the API sends.
7. **Tests** of the facade, when warranted: the success case and the rejected one.

### A new feature or screen

1. `features/<feature>/`, with only the folders it needs.
2. Data shapes, abstraction and HTTP implementation, as above, and the provider that binds the abstraction to its implementation.
3. **State**: what only this screen needs stays in its facade; what must survive leaving it goes in a store. A store holding a session's data is cleared when the session ends.
4. **View** in `views/`.
5. **Route**, lazy-loaded, nested under the layout route that carries its guard.
6. **Menu** entry, with its text in every locale file.

### A new setting

1. A value built into the bundle is public, so it is **never a secret**.
2. Add it to every environment file, and read it in one place in `shared/`.
3. If the app is built into an image, pass it to the build there too.
4. Document it where the project documents its configuration — see [readme-conventions](../../00-global/readme-conventions.md).

## Conventions

- File names: `kebab-case`, Angular's standard suffixes (`.component.ts`, `.service.ts`, `.guard.ts`, etc.).
- Strong typing everywhere — avoid `any`; prefer `unknown` + narrowing when the type genuinely isn't known yet.
- Reactive state (RxJS `Observable`s / signals) over imperative subscription juggling; always unsubscribe or use `async` pipe / `takeUntilDestroyed()`.
- A list keeps only the answer to its latest request (`switchMap`), and a component ignores answers that arrive after it is destroyed.
- API types are mapped to view models where the UI needs a different shape.
- Constants and enums per [engineering-principles](../../00-global/engineering-principles.md) — no magic strings for route paths, HTTP header names, storage keys, etc.
- **Package manager: pnpm**, never `npm`/`yarn` — see [tech-stack-map](../../00-global/tech-stack-map.md).

## Styling

- [tailwind-css](../tailwind-css.md) — no separate component-scoped CSS files unless Tailwind genuinely can't express something (rare).

## State management

- **Signals-only**: `signal`/`computed`/`effect` exposed from feature-scoped store services (`features/<feature>/stores/<name>.store.ts`) for shared/global state, `signal`s in the facade or component for local state. No NgRx — it adds more ceremony than these projects need. If a specific feature's state truly becomes Redux-shaped (many interdependent actions, need for time-travel debugging), that's a deliberate, documented exception, not the default.

## Routing

- **Angular Router**, with auth/permission guards as functions in `router/`, applied in the route definitions rather than duplicated inside components.
- Route paths, slugs, parameter names, and route names are **English**, regardless of the UI language — `/orders/:orderId/edit`, never `/pedidos/:idPedido/editar`. See [engineering-principles](../../00-global/engineering-principles.md)'s `## Language`.

## Forms

- **Reactive Forms** with custom validators written as plain functions (`ValidatorFn`/`AsyncValidatorFn`), reused across forms via [engineering-principles](../../00-global/engineering-principles.md)'s DRY rule. No third-party form libraries unless a project has a specific need (e.g. many backend-driven dynamic forms) that justifies the added dependency.
- Reusable validators and their messages live in `shared/`. Validation is declared on the form in TypeScript, never with validation attributes in the template.
- Fields show their control's error.
- Errors the API returns for a field are shown on that field (`setErrors` on its control).
- Filters and single confirmation inputs have nothing to validate and stay as a signal or a lone control.

## Testing

See [testing.md](testing.md) for the testing stack, structure, and mocking conventions.

## Error handling & logging

See [error-handling.md](error-handling.md) for the HTTP interceptor's error normalization, the global error handler, and structured logging.

## Internationalization (i18n)

Follows [internationalization](../internationalization.md): every app is internationalized.

- Library: **Transloco**, not Angular's built-in extraction-based i18n (which requires a separate build per locale) and not ngx-translate.

## Static analysis

Mandatory before considering any task done — see [engineering-principles](../../00-global/engineering-principles.md).

- `tsc --noEmit` — type-checking. `ng build` also catches type errors, but `tsc --noEmit` is faster when a full build isn't needed.
- `eslint .` (via `ng lint` if `@angular-eslint` is set up in the project) — must pass clean.
