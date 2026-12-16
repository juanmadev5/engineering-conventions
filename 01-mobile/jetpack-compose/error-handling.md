---
tags: [jetpack-compose, error-handling]
---

# Error Handling & Logging — Jetpack Compose

Stack-specific mechanisms building on [error-handling-principles](../../00-global/error-handling-principles.md).

## Exception handling

- The **data layer** (`feature/<feature>/data/`) catches raw platform/network exceptions and maps them into typed domain exceptions — a ViewModel never catches `IOException` or Retrofit exceptions directly.
- A ViewModel maps domain exceptions into an error state inside the single immutable `StateFlow` it exposes; the Composable reads that state and renders UI — it never catches exceptions itself.
- User-facing error text comes from string resources (`stringResource(R.string.xxx)`), never hardcoded strings.

## Global error boundary

- Install a custom **`Thread.UncaughtExceptionHandler`** at app startup to log uncaught process-level exceptions before the default OS crash dialog takes over.
- Wrap top-level Compose content in an error boundary Composable showing a fallback screen for caught, unrecoverable states (paired with ViewModel error states for recoverable errors).

## Logging

- **Timber** for all logging (never raw `android.util.Log`), auto-deriving tags from the calling class.
- Plant a release `Timber.Tree` that no-ops `d`/`v`/`i` so only `w`/`e` ship (adjust per project if `i` is needed for release diagnostics).

## Correlation ID

- Client side of `X-Correlation-Id` applied to every outgoing API request; request-related client log lines go through Timber.
