---
tags: [react, error-handling]
---

# Error Handling & Logging — React

Stack-specific mechanisms building on [error-handling-principles](../../00-global/error-handling-principles.md) and [web-conventions](../web-conventions.md#error-handling--logging).

## Exception handling & correlation ID

- A single shared API client wrapper in `shared/api/` (`axios` instance with a response interceptor, or a `fetch` wrapper) catches raw `AxiosError`/`Response` failures, normalizes them into `ApiError` (with translated user-facing messages), and implements the client side of `X-Correlation-Id`. Feature hooks/components consume `ApiError`, never raw transport errors.

## Global error boundary

- A single top-level **React Error Boundary** (`componentDidCatch`/`static getDerivedStateFromError` — stays a class component since React has no hook equivalent) wraps the app and renders fallback UI for uncaught render/lifecycle errors (never a blank white screen).
- Error Boundaries do not catch event-handler or async errors — catch those at the source (the API client wrapper above, or a local try/catch around async calls) and map them to UI state.
