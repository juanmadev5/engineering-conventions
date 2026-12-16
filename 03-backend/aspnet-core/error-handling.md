---
tags: [aspnet-core, error-handling]
---

# Error Handling & Logging — ASP.NET Core

Stack-specific mechanisms building on [error-handling-principles](../../00-global/error-handling-principles.md) and [backend-conventions](../backend-conventions.md#error-handling--logging).

## Exception handling

- **Mandatory**: a single **`IExceptionHandler`** implementation (or one per exception category if cleaner), registered via `AddExceptionHandler<T>()` + `app.UseExceptionHandler()`.
- Map to RFC 7807 **`ProblemDetails`** (`AddProblemDetails()`, `Results.Problem(...)`), attaching the stable codes required by [rest-api-design](../rest-api-design.md#consistent-error-responses) as `ProblemDetails` extension members.

## Logging

- **Serilog** with console and daily-rolling file sinks (`Error`/`Warning`/`Information`/`Debug`).
- Use message templates with named properties (`Log.Information("Order {OrderId} created for {CustomerId}", orderId, customerId)`), never string interpolation.

## Correlation ID

- Generated in middleware early in the pipeline when absent, and pushed onto Serilog's log context (`LogContext.PushProperty("CorrelationId", id)`) for the lifetime of the request.
