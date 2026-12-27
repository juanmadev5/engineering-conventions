---
tags: [global, error-handling, logging]
---

# Error Handling & Logging Principles

The policy that's the same for every project. *Where* boundary validation happens is in [engineering-principles](engineering-principles.md)'s `## Error handling`; this note covers what errors and logs must look like once they exist. More specific conventions add the concrete mechanisms and never contradict this note.

## Exception handling

- Unexpected failures are caught and mapped in **one central place** (the project's global error handler) — never try/catch scattered per endpoint, screen, or component.
- **On client apps, expected failures are handled in two fixed places and nowhere else**: the data/API layer converts raw errors into typed ones, and the unit that holds the screen's state catches those typed errors and exposes them as error state. A view or component only renders that state; it never catches.
- Domain/application errors are specific types, never a generic exception caught and stringly-typed.
- Any error surfaced to a caller (API response, exception message reaching a client or log) carries a stable, predictable code (e.g. `ORDER_NOT_FOUND`, never a raw exception message) plus a human-readable message with relevant context (which order, which field) — never a generic "something went wrong".
- Never surface a raw exception message or stack trace in end-user-facing UI — map it to a stable, human-readable message.
- Never include sensitive data (passwords, tokens, secrets, full card numbers) in an error message, log entry, or exception payload — not even at debug level.

## Logging

- Every service/app can answer "what happened to this request" without attaching a debugger — leveled, structured logging through the project's logging library, never bare stdout/console print statements scattered through the code.
- Levels: `error` for failures that need attention (unhandled exceptions, failed external calls), `warn` for recoverable/unexpected situations (a retried request, falling back to a default), `info` for business-relevant events (order created, user logged in), `debug` for development-only detail. Never let `debug`/`info` volume drown out `error`/`warn` in production.
- Structured logging always: named fields, never string-interpolated messages — fields need to stay queryable in the log sink, not buried in a formatted string.
- The minimum level is configured per environment; on client apps, `debug`/`info` output is stripped or no-op'd in release/production builds and never shipped to a real user's device.

## Correlation ID

The `X-Correlation-Id` header is the contract that lets one failure be traced end-to-end, client to backend.

- **Backend**: every request carries `X-Correlation-Id`. If the client doesn't send one, the backend generates it early in the request pipeline and includes it in the response, so the caller can reuse it for related/retried requests. It's attached to the log context for the lifetime of the request, so every log line emitted while handling it — including from any downstream service it calls — traces back to the same request.
- **Client**: attaches the current `X-Correlation-Id` to every outgoing request if one is already known for the ongoing user flow (e.g. carried over from a previous response for a multi-step operation); otherwise it's left for the backend to generate. The response's `X-Correlation-Id` is read and included in any client-side log line related to that request, and reused for an immediate retry of the same logical operation.

## Crash reporting

No crash-reporting service is wired up yet — the global error handler logs locally and shows fallback UI. This is a deliberate current scope, not an oversight.
