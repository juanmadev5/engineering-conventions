---
tags: [web, react, typescript, vite]
---

# React

See [tech-stack-map](../../00-global/tech-stack-map.md) for when to choose React. Builds on `00-global/`, [web architecture](../architecture.md), [web-conventions](../web-conventions.md), [tailwind-css](../tailwind-css.md), and [internationalization](../internationalization.md).

## Scaffolding

- **Vite**, always — `pnpm create vite@latest` with the **TypeScript** template. Never Create React App (unmaintained) or a custom webpack setup.

## Project structure

Follows [web architecture](../architecture.md) under `src/` (with `assets/` alongside `layout/` and `router/`), with `<logic>/` = `hooks/`:

- `features/<feature>/hooks/` — custom hooks (`useThing.ts`) holding the feature's logic and forms.
- `features/<feature>/types/` — `<name>Api.ts` (interfaces) and `<name>Model.ts` (data shapes).
- `shared/` adds `hooks/`.
- **Function components only** — no class components (the top-level Error Boundary in [error-handling.md](error-handling.md) is the sole exception).

### Stack-specific additions to "Adding something new"

- **New operation**: the hook accepts the API interface (or the slice it uses) with the real implementation as its default argument, so tests can pass a fake/mock directly.
- **New setting**: `VITE_...` variables go in `.env.example` and are typed in `vite-env.d.ts`.

## Conventions & coding standards

- **File names**: `PascalCase.tsx` for components, `camelCase.ts` for hooks/utils/services (`useThing.ts`).
- **Props**: typed via an explicit `interface`/`type` directly on the function signature — **no `React.FC`** (its implicit `children` typing is imprecise).
- **Async**: Promises with `async`/`await` — **no RxJS**.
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

- **Zustand** for global state — feature-scoped stores (`features/<feature>/stores/<name>.store.ts`). Avoid Redux unless a specific feature's state is genuinely Redux-shaped (documented exception, never default).
- Local component state (`useState`/`useReducer`) for state that doesn't need to be shared across features.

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

- `tsc --noEmit` — type-checking (plain `tsc` parses `.tsx` directly).
- `eslint .` (with `eslint-plugin-react-hooks`) — must pass clean.
