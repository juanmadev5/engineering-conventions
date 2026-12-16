---
tags: [web, angular, typescript]
---

# Angular

Default for complex web apps with heavy business logic — see [tech-stack-map](../../00-global/tech-stack-map.md). Builds on `00-global/`, [web architecture](../architecture.md), [web-conventions](../web-conventions.md), [tailwind-css](../tailwind-css.md), and [internationalization](../internationalization.md).

## Scaffolding

- **Angular CLI** (`ng new`), always. No SSR unless the project specifically needs it (`ng new --ssr`).

## Project structure

Follows [web architecture](../architecture.md) under `src/app/`, with `<logic>/` = `facades/`:

- `features/<feature>/facades/` — injectable services holding the feature's logic and forms.
- `features/<feature>/types/` — `<name>-api.ts` (abstract classes) and `<name>.model.ts` (data shapes).
- `features/<feature>/stores/` — `<name>.store.ts` (signal services).
- `shared/` adds `directives/` and `pipes/`.
- **Standalone components** by default (no `NgModule` boilerplate unless the project predates it or has a specific reason).

### Stack-specific additions to "Adding something new"

- **New feature/screen**: register the DI provider binding each API abstract class to its HTTP implementation; lazy-load routes under the layout route carrying its guard.
- **New setting**: add to every environment file and read in one place in `shared/`.

## Conventions & coding standards

- **File names**: `kebab-case` with Angular's standard suffixes (`.component.ts`, `.service.ts`, `.guard.ts`, etc.).
- **Reactivity**: RxJS `Observable`s / signals over imperative subscription juggling; always unsubscribe or use `async` pipe / `takeUntilDestroyed()`. Use `switchMap` for lists so only the latest request wins.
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

- **Signals-only**: `signal`/`computed`/`effect` exposed from feature-scoped store services (`features/<feature>/stores/<name>.store.ts`) for shared/global state, `signal`s in facades or components for local state.
- **No NgRx** — if a specific feature's state truly becomes Redux-shaped (many interdependent actions, time-travel debugging), that's a deliberate, documented exception, never the default.

## Routing

- **Angular Router**, with auth/permission guards as functions in `router/`, applied on route definitions rather than inside components.

## Forms

Builds on [web-conventions](../web-conventions.md#forms):

- **Reactive Forms** with custom validators as plain functions (`ValidatorFn`/`AsyncValidatorFn`). No third-party form libraries unless a project has a specific need (e.g. many backend-driven dynamic forms).
- API field errors are applied to the corresponding control via `setErrors`.
- Filters and single confirmation inputs stay as a signal or a lone control.

## Internationalization (i18n)

- **Transloco** — not Angular's built-in extraction-based i18n (which requires a separate build per locale) and not `ngx-translate`.

## Static analysis

Mandatory before considering any task done ([engineering-principles](../../00-global/engineering-principles.md)):

- `tsc --noEmit` — fast type-checking (`ng build` also catches type errors).
- `eslint .` (via `ng lint` if `@angular-eslint` is configured) — must pass clean.
