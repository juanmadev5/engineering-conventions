---
tags: [web, conventions, typescript]
---

# Web Conventions

Shared conventions for **every** web project, building on `00-global/`. Each web stack's folder adds only what is specific to its framework.

## Package manager & dependencies

Builds on [dependency-management](../00-global/dependency-management.md):

- **pnpm**, always — never `npm` or `yarn`, across every project with a `package.json` and any Node-based tooling.
- `^`/`~` ranges are allowed in `package.json` for minor/patch versions (never a major-bump range). `pnpm-lock.yaml` is always committed — never let a stray `package-lock.json` or `yarn.lock` creep in.
- Pin `packageManager` in `package.json` (and match that exact version in the Dockerfile).
- Scripts, docs, and CI use `pnpm install`, `pnpm run <script>` (or `pnpm <script>`) — never `npm`.
- Run vulnerability checks with `pnpm audit`.

## TypeScript & runtime conventions

- **Strong typing everywhere**: never `any`; use `unknown` + narrowing when the type isn't known yet.
- **Closed sets of options**: use TypeScript `enum` with `UPPER_SNAKE_CASE` string values — never numeric enums, string-literal unions, or `const` objects.
- **Doc-comment format**: JSDoc `/** */` (only when [engineering-principles](../00-global/engineering-principles.md)'s Comments rule calls for one).
- **Async race conditions**: a list keeps only the answer to its latest request, and a view/component ignores answers that arrive after it unmounts/is destroyed.
- **View models**: map API types to view models whenever the UI needs a different shape.
- **Constants**: route names/paths and storage keys live in `shared/constants/`.
- **Styling**: always [tailwind-css](tailwind-css.md) — no component-scoped CSS files/blocks. If Tailwind can't express something, ask the developer.

## Forms

- Reusable validators/rules and their messages live in `shared/forms/`.
- Validation is declared in TypeScript (form/schema in the feature's `<logic>/`), never with HTML validation attributes in the template (`noValidate` / `novalidate` on `<form>` where applicable).
- Fields show their own control/field errors.
- Errors returned by the API for a specific field are attached to and shown on that field.
- Filters and single confirmation inputs have nothing to validate and stay as plain reactive state.

## Error handling & logging

Builds on [error-handling-principles](../00-global/error-handling-principles.md):

- **Error normalization**: one central HTTP layer (`shared/api/`) catches raw HTTP errors and normalizes them into a common `ApiError` type before they reach feature logic or components.
- **Where `ApiError` is caught**: in the feature's `<logic>/` unit, which exposes it as error state — never in a view or component.
- **User-facing translation**: that normalization layer also turns API codes into user-facing text using the app's own translations — never the server's `detail` message. An unknown code falls back to a generic translated message.
- **Logging**: **loglevel** set up in `shared/logging/` — leveled wrapper (`error`/`warn`/`info`/`debug`) over `console.*`, minimum level configured per environment (`debug`/`info` in development, `warn`/`error` only in production builds).
- **Correlation ID**: client side of `X-Correlation-Id`, implemented in `shared/api/`.

## Testing

Builds on [testing-principles](../00-global/testing-principles.md):

- Tests live in a `__tests__/` folder next to the code they cover, never beside the source file.
- **Playwright** for e2e tests, only when the developer asks for them.
- Component tests query by role/text/accessible label, never by CSS class or internal state.

## Code review — web security

Adds to [code-review](../00-global/code-review.md)'s security checklist:

- **Route guards**: enforce access control in the router, never only by hiding links/buttons in the UI.
- **Token storage**: never store secrets, tokens, or credentials in `localStorage`/`sessionStorage`; use an `httpOnly` cookie. If the backend doesn't support one, ask the developer.
- **XSS**: flag any raw HTML injection or untrusted URL passed straight into `href`/`src` without sanitization.

## Shared official sources

Consult alongside the stack's own `sources.md` ([sources-policy](../00-global/sources-policy.md)):

- **TypeScript Handbook**: <https://www.typescriptlang.org/docs/handbook/intro.html>
- **loglevel** (official README): <https://github.com/pimterry/loglevel>
- **Playwright** (docs & intro): <https://playwright.dev/>, <https://playwright.dev/docs/intro>
- **ESLint** (getting started): <https://eslint.org/docs/latest/use/getting-started>
