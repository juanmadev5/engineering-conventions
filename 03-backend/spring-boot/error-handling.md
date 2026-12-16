---
tags: [spring-boot, error-handling]
---

# Error Handling & Logging — Spring Boot

Stack-specific mechanisms building on [error-handling-principles](../../00-global/error-handling-principles.md) and [backend-conventions](../backend-conventions.md#error-handling--logging).

## Exception handling

- **Mandatory**: a single **`@RestControllerAdvice`** class per application with `@ExceptionHandler` methods per exception type.
- Map to RFC 7807 **`ProblemDetail`** (Spring's `ProblemDetail`/`ResponseEntityExceptionHandler`), attaching the stable codes required by [rest-api-design](../rest-api-design.md#consistent-error-responses) as `ProblemDetail` properties.

## Logging

- **SLF4J + Logback** (Spring Boot default) with console and daily-rolling file appenders (`ERROR`/`WARN`/`INFO`/`DEBUG`).
- Use parameterized log messages with named context via MDC (`MDC.put("orderId", orderId)`), never string concatenation.

## Correlation ID

- Generated in a `Filter` early in the chain when absent, pushed into SLF4J's MDC (`MDC.put("correlationId", id)`), and cleared (`MDC.remove(...)`) in a `finally` block at the end of the filter chain so it never leaks across pooled threads.
