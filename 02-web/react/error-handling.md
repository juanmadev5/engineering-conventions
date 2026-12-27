---
tags: [react, error-handling]
---

# Error Handling & Logging — React

Stack-specific mechanisms building on [error-handling-principles](../../00-global/error-handling-principles.md) and [web-conventions](../web-conventions.md#error-handling--logging).

## Exception handling & correlation ID

- A single shared API client wrapper in `shared/api/` (one **`axios`** instance with a response interceptor, never `fetch`) catches raw `AxiosError` failures, normalizes them into `ApiError` (with translated user-facing messages), and implements the client side of `X-Correlation-Id`. Feature hooks/components consume `ApiError`, never raw transport errors.

## Global error boundary

- A single top-level **React Error Boundary** (`componentDidCatch`/`static getDerivedStateFromError` — stays a class component since React has no hook equivalent) wraps the app and renders fallback UI for uncaught render/lifecycle errors (never a blank white screen).
- Error Boundaries do not catch event-handler or async errors — the API client wrapper above normalizes them, and the feature's hook catches the `ApiError` and exposes it as state, per [web-conventions](../web-conventions.md#error-handling--logging).
