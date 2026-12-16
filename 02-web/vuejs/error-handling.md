---
tags: [vuejs, error-handling]
---

# Error Handling & Logging — Vue.js

Stack-specific mechanisms building on [error-handling-principles](../../00-global/error-handling-principles.md) and [web-conventions](../web-conventions.md#error-handling--logging).

## Exception handling & correlation ID

- A single shared API client wrapper in `shared/api/` (`axios` instance with a response interceptor, or a `fetch` wrapper used by every HTTP service in `services/`) catches raw `AxiosError`/`Response` failures, normalizes them into `ApiError` (with translated user-facing messages), and implements the client side of `X-Correlation-Id`. Feature composables/components consume `ApiError`, never raw transport errors.

## Global error boundary

- **`app.config.errorHandler`** (registered once at app creation) catches unexpected render/watcher errors, logs them via `loglevel`, and routes the user to a dedicated fallback error UI (never a blank/frozen screen).
- Use **`onErrorCaptured`** in top-level components to contain a child-tree failure to a local widget/section fallback instead of tearing down the whole app when local recovery is enough.
