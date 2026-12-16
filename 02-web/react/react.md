---
tags: [web, react, typescript, vite]
---

# React

See [tech-stack-map](../../00-global/tech-stack-map.md) for when to choose React.

## Scaffolding

- **Vite**, always — `pnpm create vite@latest` to scaffold, **TypeScript** template every time. Never Create React App (unmaintained) or a custom webpack setup.

## Project structure

Feature-first (see [architecture-principles](architecture-principles.md)).

```
src/
  features/
    <feature>/          # kebab-case, plural when it names a collection
      views/            # route-level components
      components/       # components only this feature uses
      hooks/            # the feature's logic, including its forms
      services/         # HTTP implementation of the feature's API
      types/            # <name>Api.ts (interfaces) and <name>Model.ts (data shapes)
      stores/           # <name>.store.ts, when it has global state
      constants/        # fixed values and lookup tables of the feature
      utils/            # pure helpers of the feature
  shared/               # what two or more features use, plus app-wide pieces
    api/                # the HTTP client
    components/         # base inputs, buttons, dialogs and the like
    hooks/
    constants/          # route and storage-key constants
    errors/             # error boundary and fatal error state
    forms/              # the shared form helper and reusable rules
    logging/
    testing/            # test helpers
    types/  utils/
  i18n/                 # setup and locales/<language>.json
  layout/  router/  assets/
```

- This is the shape, not a scaffold: a folder is created only when it has a file, per [engineering-principles](../../00-global/engineering-principles.md). A project with several web apps uses the same folder names in all of them.
- Business logic goes in custom hooks (`useThing.ts`), not inline in component bodies — keeps components thin and logic testable/reusable. The component only draws and forwards events.
- Function components only, no class components (the error boundary is the one exception, see [error-handling.md](error-handling.md)).

## Where each thing goes

Go down the list and stop at the **first** question answered with yes. It decides the folder under `src/`.

| # | Question about the new code | Folder |
| --- | --- | --- |
| 1 | Is it text the user reads? | `i18n/locales/` |
| 2 | Is it a route or an access rule? | `router/` (route names or paths in `shared/constants/`) |
| 3 | Is it the frame around the screens (menu, header)? | `layout/` |
| 4 | Is it how every request is sent or how its errors are read? | `shared/api/` |
| 5 | Is it a fatal or global error state? | `shared/errors/` |
| 6 | Do two or more features use it? | `shared/`, in the folder that matches what it is |
| 7 | Is it a whole screen with a route? | `features/<feature>/views/` |
| 8 | Is it a piece of a screen (it renders JSX)? | `features/<feature>/components/` |
| 9 | Does it use React state or effects, decide something or hold a form? | `features/<feature>/hooks/` |
| 10 | Does it call the API? | `features/<feature>/services/`, with its interface in `types/` |
| 11 | Is it only the shape of data? | `features/<feature>/types/` |
| 12 | Is it state that must survive leaving the screen? | `features/<feature>/stores/` |
| 13 | Is it a value that never changes, or a lookup table? | `features/<feature>/constants/` |
| 14 | Is it a function with no state and no React? | `features/<feature>/utils/` |

If no question gets a yes, ask the developer instead of picking a folder or creating a new one.

Cases that look like two places at once:

- **Something of one feature that another starts using** stays in its feature while it is about that business area; it moves to `shared/` when no feature owns it.
- **A business rule inside a component** (a condition, a calculation, a conversion before sending) belongs in the hook.
- **A constant used by one file** stays in that file, named.

## Adding something new

### A new operation in an existing feature

1. **Shapes**: request and response in `types/<name>Model.ts`, with the API's field names.
2. **Interface**: the method in `types/<name>Api.ts`.
3. **HTTP**: implement it in `services/`, through the shared API client. Never call `fetch` from a hook or a component.
4. **Logic** in a hook that receives the interface, or the part it uses, with the real implementation as default, so a test can replace it.
5. **Form**, if the user types something — see [Forms](#forms).
6. **Texts** in every locale file, including a label for any new code the API sends.
7. **Tests** of the hook, when warranted: the success case and the rejected one.

### A new feature or screen

1. `features/<feature>/`, with only the folders it needs.
2. Data shapes, interface and HTTP implementation, as above.
3. **State**: what only this screen needs stays in its hook; what must survive leaving it goes in a store. A store holding a session's data is cleared when the session ends.
4. **View** in `views/`.
5. **Route**, nested under the layout route that carries its access rule.
6. **Menu** entry, with its text in every locale file.

### A new setting

1. A `VITE_...` variable ends up in the public bundle, so it is **never a secret**.
2. Add it to `.env.example` and type it in `vite-env.d.ts`.
3. If the app is built into an image, declare it as a build argument there too.
4. Document it where the project documents its configuration — see [readme-conventions](../../00-global/readme-conventions.md).

## Conventions

- File names: `PascalCase.tsx` for components, `camelCase.ts` for hooks/utils/services (`useThing.ts`).
- Props typed via an explicit `interface`/`type`, no implicit `any`. No `React.FC` (its implicit `children` typing is imprecise) — type props directly on the function signature.
- Constants and enums per [engineering-principles](../../00-global/engineering-principles.md). Route names and storage keys are constants.
- Asynchronous code uses Promises with `async`/`await` — **no RxJS**. A list keeps only the answer to its latest request, and a component ignores answers that arrive after it unmounts.
- API types are mapped to view models where the UI needs a different shape.
- **Package manager: pnpm**, never `npm`/`yarn` — see [tech-stack-map](../../00-global/tech-stack-map.md).

## Styling

- [tailwind-css](../tailwind-css.md) — no separate CSS Modules/styled-components unless Tailwind genuinely can't express something (rare).

## State management

- **Zustand** for global state — feature-scoped stores (`features/<feature>/stores/<name>.store.ts`, one per feature/domain concern) — avoid Redux-level ceremony unless a specific feature's state is genuinely Redux-shaped (many interdependent actions, need for time-travel debugging), which is a deliberate, documented exception, not the default.
- Local component state (`useState`/`useReducer`) for anything that doesn't need to be shared across features — don't reach for the global store by default.

## Routing

- **React Router**, with auth/permission guards centralized in one place (a loader/wrapper applied at the route level) rather than duplicated inline per component.
- Route paths, slugs, parameter names, and route names are **English**, regardless of the UI language — `/orders/:orderId/edit`, never `/pedidos/:idPedido/editar`. See [engineering-principles](../../00-global/engineering-principles.md)'s `## Language`.

## Forms

**React Hook Form** with **Zod** schemas, joined by `@hookform/resolvers/zod`. Zod says whether the data is valid; React Hook Form holds the form on screen (values, per-field errors, submission).

- Every form goes through one shared helper (`useZodForm` in `shared/forms/`); reusable rules and their messages live next to it. The schema sits with the feature's hook, never in the JSX.
- Fields are bound to the form and show its per-field errors; `<form>` carries `noValidate` so the schema is the only validator.
- Errors the API returns for a field are shown on that field (`setError`).
- Filters and single confirmation inputs have nothing to validate and stay as plain state.

## Testing

See [testing.md](testing.md) for the testing stack, structure, and mocking conventions.

## Error handling & logging

See [error-handling.md](error-handling.md) for the API client's error normalization, the global error boundary, and structured logging.

## Internationalization (i18n)

Follows [internationalization](../internationalization.md): every app is internationalized.

- Library: **react-i18next**.

## Static analysis

Mandatory before considering any task done — see [engineering-principles](../../00-global/engineering-principles.md).

- `tsc --noEmit` — type-checking; plain `tsc` parses `.tsx` directly, no wrapper tool needed.
- `eslint .` (with `eslint-plugin-react-hooks`) — must pass clean.
