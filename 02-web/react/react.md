---
tags: [web, react, typescript, vite]
---

# React

React + TypeScript + Vite web stack. Builds on `00-global/`, [web architecture](../architecture.md), [web-conventions](../web-conventions.md), [tailwind-css](../tailwind-css.md), and [internationalization](../internationalization.md).

## Scaffolding

- **Vite**, always — `pnpm create vite@latest` with the **TypeScript** template. Never Create React App (unmaintained) or a custom webpack setup.
- Set `erasableSyntaxOnly` to `false` in `tsconfig.app.json`: the template enables it, and it rejects the `enum`s that [web-conventions](../web-conventions.md#typescript--runtime-conventions) requires.

## Project structure

Follows [web architecture](../architecture.md) under `src/`, with `<logic>/` = `hooks/`. This is the complete tree, read per [folder discipline](../../00-global/architecture-principles.md#folder-discipline):

```text
src/
  main.tsx
  App.tsx
  vite-env.d.ts
  assets/
  features/
    orders/
      views/
        OrdersView.tsx
        OrderDetailView.tsx
      components/
        OrderCard.tsx
        OrderForm.tsx
      hooks/
        useOrders.ts
        useOrderForm.ts
        __tests__/
          useOrders.test.ts
      services/
        ordersHttpApi.ts
      types/
        ordersApi.ts
        orderModel.ts
      stores/
        orderDraft.store.ts
      constants/
        orderStatusLabels.ts
      utils/
        groupOrdersByDay.ts
  shared/
    api/
      httpClient.ts
      apiError.ts
    components/
      BaseButton.tsx
      BaseInput.tsx
    config/
      env.ts
    hooks/
      useDebouncedValue.ts
    constants/
      routePaths.ts
      storageKeys.ts
    errors/
      AppErrorBoundary.tsx
      FatalErrorView.tsx
    forms/
      useZodForm.ts
      validators.ts
    logging/
      logger.ts
    testing/
      renderWithProviders.tsx
    types/
      pagedResponse.ts
    utils/
      formatDate.ts
  i18n/
    index.ts
    locales/
      en.json
  layout/
    AppLayout.tsx
  router/
    index.tsx
    RequireAuth.tsx
```

### Folders of a feature

What each folder must never contain is in [web architecture](../architecture.md#folder-layout).

| Folder | Files that go in it | Name pattern → example |
| --- | --- | --- |
| `views/` | Function components, one per route. | `<Screen>View.tsx` → `OrdersView.tsx`, `OrderDetailView.tsx` |
| `components/` | Function components used by the feature's views, without a route. | `<Entity><Piece>.tsx` → `OrderCard.tsx`, `OrderForm.tsx` |
| `hooks/` | Custom hooks that load data, save it and expose the state of a screen. | `use<Thing>.ts` → `useOrders.ts` |
| `hooks/` | Custom hooks that own a form, with its Zod schema in the same file. | `use<Entity>Form.ts` → `useOrderForm.ts` |
| `services/` | The implementation of the API interface, calling the shared client. | `<feature>HttpApi.ts` → `ordersHttpApi.ts` |
| `types/` | The interface with one method per API operation. | `<name>Api.ts` → `ordersApi.ts` |
| `types/` | Request, response and view model shapes, and the enums of the feature. | `<name>Model.ts` → `orderModel.ts` |
| `stores/` | Zustand stores. | `<name>.store.ts` → `orderDraft.store.ts` |
| `constants/` | Fixed values and lookup tables, one topic per file. | `<topic>.ts` → `orderStatusLabels.ts` |
| `utils/` | Pure functions, one per file. | `<verb><Thing>.ts` → `groupOrdersByDay.ts` |

### Folders outside the features

| Folder | Files that go in it | Example |
| --- | --- | --- |
| `assets/` | Images, fonts and icons imported by the code. | `logo.svg` |
| `shared/api/` | The HTTP client wrapper, the `ApiError` type and its normalization. No endpoints of a feature. | `httpClient.ts`, `apiError.ts` |
| `shared/components/` | Base components that know no feature. | `BaseButton.tsx` |
| `shared/config/` | The only file that reads `import.meta.env`, exporting typed settings. | `env.ts` |
| `shared/hooks/` | Hooks that know no feature. | `useDebouncedValue.ts` |
| `shared/constants/` | Route paths and storage keys. | `routePaths.ts`, `storageKeys.ts` |
| `shared/errors/` | The top-level Error Boundary and the fatal error screen. | `AppErrorBoundary.tsx` |
| `shared/forms/` | `useZodForm` and the reusable validators with their messages. No schema of a feature. | `useZodForm.ts`, `validators.ts` |
| `shared/logging/` | The loglevel setup. | `logger.ts` |
| `shared/testing/` | Helpers used only by tests. | `renderWithProviders.tsx` |
| `shared/types/`, `shared/utils/` | Shapes and pure functions that belong to no feature. | `pagedResponse.ts`, `formatDate.ts` |
| `i18n/` | The react-i18next setup and one JSON file per language. | `index.ts`, `locales/en.json` |
| `layout/` | The frame around the screens: menu, header. | `AppLayout.tsx` |
| `router/` | The route table and the access guards. | `index.tsx`, `RequireAuth.tsx` |

- **Tests** go in a `__tests__/` folder next to the code they cover, per [web-conventions](../web-conventions.md#testing).
- **Function components only** — no class components (the top-level Error Boundary in [error-handling.md](error-handling.md) is the sole exception).

### Stack-specific additions to "Adding something new"

- **New operation**: the hook accepts the API interface (or the slice it uses) with the real implementation as its default argument, so tests can pass a fake/mock directly.
- **New setting**: `VITE_...` variables go in `.env.example`, are typed in `vite-env.d.ts`, and are read only in `shared/config/env.ts` — never `import.meta.env` outside it.

## Conventions & coding standards

- **File names**: `PascalCase.tsx` for components, `camelCase.ts` for hooks/utils/services (`useThing.ts`).
- **Props**: typed via an explicit `interface`/`type` directly on the function signature — **no `React.FC`** (its implicit `children` typing is imprecise).
- **Async**: Promises with `async`/`await`, always.
- **Callback/lambda parameters** (`.map`/`.filter`/`.reduce` chains):

```typescript
// Bad
const errorsByField = validationErrors.reduce((acc, e) => {
  acc[e.field] = [...(acc[e.field] ?? []), e.message];
  return acc;
}, {} as Record<string, string[]>);

// Good
const errorsByField = validationErrors.reduce((accumulated, validationError) => {
  accumulated[validationError.field] = [
    ...(accumulated[validationError.field] ?? []),
    validationError.message,
  ];
  return accumulated;
}, {} as Record<string, string[]>);
```

- **Doc-comments**: JSDoc `/** */` when [engineering-principles](../../00-global/engineering-principles.md) calls for one (e.g. `.map().filter().reduce()` pipelines, complex generics, HOCs, render-prop or Strategy patterns).

## State management

- **Zustand** for the state that [web architecture](../architecture.md#where-each-thing-goes) sends to `stores/` — feature-scoped stores (`features/<feature>/stores/<name>.store.ts`). Never Redux.
- `useState`/`useReducer` for the rest: in the feature's hook for the state of the screen, in the component for its purely visual state (open, expanded).

## Routing

- **React Router**, with auth/permission guards centralized in one place (a loader/wrapper applied at the route level).

## Forms

Builds on [web-conventions](../web-conventions.md#forms):

- **React Hook Form** + **Zod** schemas via `@hookform/resolvers/zod`.
- Every form goes through one shared helper (`useZodForm` in `shared/forms/`). The schema sits with the feature's hook, never in JSX.
- `<form>` carries `noValidate`; API field errors are applied via `setError`.

## Internationalization (i18n)

- **react-i18next**.

## Static analysis

Mandatory before considering any task done ([engineering-principles](../../00-global/engineering-principles.md)):

- `pnpm tsc -b` — type-checking. Never without `-b`: the root `tsconfig.json` only references the others, so plain `tsc` checks no files.
- `pnpm eslint .` (with `eslint-plugin-react-hooks`) — must pass clean.
