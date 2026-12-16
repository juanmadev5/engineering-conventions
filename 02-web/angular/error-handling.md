---
tags: [angular, error-handling]
---

# Error Handling & Logging — Angular

Stack-specific mechanisms building on [error-handling-principles](../../00-global/error-handling-principles.md) and [web-conventions](../web-conventions.md#error-handling--logging).

## Exception handling & correlation ID

- A central **`HttpInterceptor`** in `shared/api/` catches raw `HttpErrorResponse` failures, normalizes them into `ApiError` (with translated user-facing messages), and implements the client side of `X-Correlation-Id`. Feature code consumes `ApiError`, never `HttpErrorResponse`.

## Global error boundary

- A custom **`ErrorHandler`** (`{ provide: ErrorHandler, useClass: GlobalErrorHandler }`) catches unexpected runtime errors outside HTTP normalization, logs them via `loglevel`, and routes the user to a dedicated fallback error UI (never a blank/frozen screen).
