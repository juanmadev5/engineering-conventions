---
tags: [web, vue, typescript]
---

# Vue.js

Default for medium/small web apps — see [tech-stack-map](../../00-global/tech-stack-map.md). Builds on `00-global/`, [web architecture](../architecture.md), [web-conventions](../web-conventions.md), [tailwind-css](../tailwind-css.md), and [internationalization](../internationalization.md).

## Scaffolding

- **Vite**, always — `pnpm create vue@latest` with TypeScript enabled. Never the legacy webpack-based Vue CLI (maintenance mode).

## Project structure

Follows [web architecture](../architecture.md) under `src/` (with `assets/` alongside `layout/` and `router/`), with `<logic>/` = `composables/`:

- `features/<feature>/composables/` — composables (`useThing.ts`) holding the feature's logic and forms.
- `features/<feature>/types/` — `<name>Api.ts` (interfaces) and `<name>Model.ts` (data shapes).
- `shared/` adds `composables/`.
- **Composition API + `<script setup>`** by default (not Options API), TypeScript throughout.

### Stack-specific additions to "Adding something new"

- **New operation**: the composable accepts the API interface (or the slice it uses) with the real implementation as its default argument, so tests can pass a fake/mock directly.
- **New setting**: `VITE_...` variables go in `.env.example` and are typed in `env.d.ts`.

## Conventions & coding standards

- **File names**: `PascalCase.vue` for components, `camelCase.ts` for composables/utils (`useThing.ts`).
- **Props/emits**: explicitly typed (`defineProps<T>()`, `defineEmits<T>()`), no implicit `any`.
- **Async**: Promises with `async`/`await` — **no RxJS**.
- **Constants**: `RouteNames`, `StorageKeys` in `shared/constants/`.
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

- **Doc-comments**: JSDoc `/** */` when [engineering-principles](../../00-global/engineering-principles.md) calls for one (e.g. `.map().filter().reduce()` pipelines, complex generics, Strategy/Visitor composables).

## State management

- **Pinia** for global state — feature-scoped stores (`features/<feature>/stores/<name>.store.ts`), never one giant app-wide store.

## Routing

- **Vue Router**, with auth/permission guards centralized in `router/guards.ts`, applied to routes via typed meta fields.

## Forms

Builds on [web-conventions](../web-conventions.md#forms):

- **VeeValidate 4** + **Zod 3** schemas via `@vee-validate/zod` (Zod stays on 3.x while the stable VeeValidate adapter doesn't accept Zod 4).
- Every form goes through one shared helper (`useZodForm` in `shared/forms/`). The schema sits in the feature's composable, never in the template.
- Fields bind with `v-model` and `<form>` carries `novalidate`.

## Internationalization (i18n)

- **vue-i18n**.
- `@`, `{`, `}`, and `|` have special meaning in vue-i18n messages: write a literal one as `{'@'}`.

## Static analysis

Mandatory before considering any task done ([engineering-principles](../../00-global/engineering-principles.md)):

- `vue-tsc --noEmit` — plain `tsc` cannot parse `.vue` SFCs.
- `eslint .` (with `eslint-plugin-vue`) — must pass clean.
