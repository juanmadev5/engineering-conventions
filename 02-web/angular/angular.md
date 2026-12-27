---
tags: [web, angular, typescript]
---

# Angular

Angular + TypeScript web stack. Builds on `00-global/`, [web architecture](../architecture.md), [web-conventions](../web-conventions.md), [tailwind-css](../tailwind-css.md), and [internationalization](../internationalization.md).

## Scaffolding

- **Angular CLI** (`ng new`), always. No SSR (`ng new --ssr`) unless the developer asks for it.

## Project structure

Follows [web architecture](../architecture.md) under `src/app/`, with `<logic>/` = `facades/`. This is the complete tree, read per [folder discipline](../../00-global/architecture-principles.md#folder-discipline):

```text
src/
  main.ts
  environments/
    environment.ts
    environment.development.ts
  app/
    app.component.ts
    app.config.ts
    features/
      orders/
        views/
          orders-view.component.ts
          orders-view.component.html
          order-detail-view.component.ts
          order-detail-view.component.html
        components/
          order-card.component.ts
          order-card.component.html
        facades/
          orders.facade.ts
          order-form.facade.ts
          __tests__/
            orders.facade.spec.ts
        services/
          orders-http-api.service.ts
        types/
          orders-api.ts
          order.model.ts
        stores/
          order-draft.store.ts
        constants/
          order-status-labels.ts
        utils/
          group-orders-by-day.ts
    shared/
      api/
        api-error.interceptor.ts
        api-error.ts
      components/
        base-button.component.ts
        base-input.component.ts
      config/
        app-config.ts
      directives/
        autofocus.directive.ts
      pipes/
        local-date.pipe.ts
      constants/
        route-paths.ts
        storage-keys.ts
      errors/
        global-error-handler.ts
        fatal-error-view.component.ts
      forms/
        validators.ts
      logging/
        logger.ts
      testing/
        render-with-providers.ts
      types/
        paged-response.ts
      utils/
        to-query-params.ts
    i18n/
      transloco.config.ts
      locales/
        en.json
    layout/
      app-layout.component.ts
    router/
      app.routes.ts
      auth.guard.ts
```

### Folders of a feature

What each folder must never contain is in [web architecture](../architecture.md#folder-layout).

| Folder | Files that go in it | Name pattern → example |
| --- | --- | --- |
| `views/` | Standalone components, one per route, with their template. | `<screen>-view.component.ts` → `orders-view.component.ts` |
| `components/` | Standalone components used by the feature's views, without a route, with their template. | `<entity>-<piece>.component.ts` → `order-card.component.ts` |
| `facades/` | Injectable classes that load data, save it and expose the state of a screen as signals. | `<thing>.facade.ts` → `orders.facade.ts` |
| `facades/` | Injectable classes that own a reactive form and its validators. | `<entity>-form.facade.ts` → `order-form.facade.ts` |
| `services/` | The injectable class that extends the API abstract class and calls `HttpClient`. | `<feature>-http-api.service.ts` → `orders-http-api.service.ts` |
| `types/` | The abstract class with one method per API operation, also used as DI token. | `<name>-api.ts` → `orders-api.ts` |
| `types/` | Request, response and view model shapes, and the enums of the feature. | `<name>.model.ts` → `order.model.ts` |
| `stores/` | Injectable signal stores. | `<name>.store.ts` → `order-draft.store.ts` |
| `constants/` | Fixed values and lookup tables, one topic per file. | `<topic>.ts` → `order-status-labels.ts` |
| `utils/` | Pure functions, one per file. | `<verb>-<thing>.ts` → `group-orders-by-day.ts` |

### Folders outside the features

| Folder | Files that go in it | Example |
| --- | --- | --- |
| `src/environments/` | One settings file per environment. | `environment.development.ts` |
| `shared/api/` | HTTP interceptors, the `ApiError` type and its normalization. No endpoints of a feature. | `api-error.interceptor.ts`, `api-error.ts` |
| `shared/components/` | Base components that know no feature. | `base-button.component.ts` |
| `shared/config/` | The only file that imports `environment`, exporting typed settings. | `app-config.ts` |
| `shared/directives/`, `shared/pipes/` | Directives and pipes that know no feature. | `autofocus.directive.ts`, `local-date.pipe.ts` |
| `shared/constants/` | Route paths and storage keys. | `route-paths.ts`, `storage-keys.ts` |
| `shared/errors/` | The global `ErrorHandler` and the fatal error screen. | `global-error-handler.ts` |
| `shared/forms/` | Reusable `ValidatorFn`s with their messages. No form of a feature. | `validators.ts` |
| `shared/logging/` | The loglevel setup. | `logger.ts` |
| `shared/testing/` | Helpers used only by tests. | `render-with-providers.ts` |
| `shared/types/`, `shared/utils/` | Shapes and pure functions that belong to no feature. | `paged-response.ts`, `to-query-params.ts` |
| `i18n/` | The Transloco setup and one JSON file per language. | `transloco.config.ts`, `locales/en.json` |
| `layout/` | The frame around the screens: menu, header. | `app-layout.component.ts` |
| `router/` | The route table and the access guards. | `app.routes.ts`, `auth.guard.ts` |

- **Tests** go in a `__tests__/` folder next to the code they cover, per [web-conventions](../web-conventions.md#testing).
- **Standalone components**, always — never `NgModule`.

### Stack-specific additions to "Adding something new"

- **New feature/screen**: register the DI provider binding each API abstract class to its HTTP implementation; lazy-load routes under the layout route carrying its guard.
- **New setting**: add it to every environment file and read it only in `shared/config/app-config.ts` — never import `environment` outside it.

## Conventions & coding standards

- **File names**: `kebab-case` with Angular's standard suffixes (`.component.ts`, `.service.ts`, `.guard.ts`, etc.).
- **Reactivity**: `services/` return `Observable`s and facades turn them into signals with `toSignal`, so components only read signals — never the `async` pipe. When a facade has to subscribe, it uses `takeUntilDestroyed()`. Use `switchMap` for lists so only the latest request wins.
- **Callback/lambda parameters** (`.filter`/`.map`/`.reduce` and RxJS `.pipe(map(...), filter(...))`):

```typescript
// Bad
const errorsByField = validationErrors
  .filter((e) => e.severity === 'error')
  .reduce<Record<string, string[]>>((acc, e) => {
    (acc[e.field] ??= []).push(e.message);
    return acc;
  }, {});

// Good
const errorsByField = validationErrors
  .filter((validationError) => validationError.severity === 'error')
  .reduce<Record<string, string[]>>((accumulated, validationError) => {
    (accumulated[validationError.field] ??= []).push(validationError.message);
    return accumulated;
  }, {});
```

- **Doc-comments**: JSDoc `/** */` when [engineering-principles](../../00-global/engineering-principles.md) calls for one (e.g. `.pipe(switchMap(...), map(...), catchError(...))` pipelines, complex generics, decorator metaprogramming, Strategy/Visitor services).

## State management

- **Signals-only** (`signal`/`computed`/`effect`): feature-scoped store services (`features/<feature>/stores/<name>.store.ts`) for the state that [web architecture](../architecture.md#where-each-thing-goes) sends to `stores/`, the facade for the state of the screen, and the component for its purely visual state (open, expanded).
- **No NgRx**.

## Routing

- **Angular Router**, with auth/permission guards as functions in `router/`, applied on route definitions rather than inside components.

## Forms

Builds on [web-conventions](../web-conventions.md#forms):

- **Reactive Forms** with custom validators as plain functions (`ValidatorFn`/`AsyncValidatorFn`). No third-party form libraries.
- API field errors are applied to the corresponding control via `setErrors`.
- Filters and single confirmation inputs stay as a signal or a lone control.

## Internationalization (i18n)

- **Transloco** — not Angular's built-in extraction-based i18n (which requires a separate build per locale) and not `ngx-translate`.

## Static analysis

Mandatory before considering any task done ([engineering-principles](../../00-global/engineering-principles.md)):

- `pnpm tsc -b --noEmit` — type-checking. Never without `-b`: the root `tsconfig.json` only references the others, so plain `tsc` checks no files. Templates are type-checked by `ng build`.
- `pnpm eslint .` (with `@angular-eslint`) — must pass clean.
