---
tags: [flutter, error-handling]
---

# Error Handling & Logging — Flutter

Stack-specific mechanisms building on [error-handling-principles](../../00-global/error-handling-principles.md).

## Exception handling

- The **data layer** (`data/services/`, `data/repositories/`) catches raw platform/HTTP (`dio`/`http`) exceptions and maps them into typed domain exceptions — a Bloc/Cubit never catches `DioException`/`SocketException` directly.
- A Bloc/Cubit maps domain exceptions into a sealed error state; the View reads that state and renders UI — it never catches exceptions itself.

## Global error boundary

- Wire **`FlutterError.onError`** (framework/widget-build errors) and **`PlatformDispatcher.instance.onError`** (uncaught async errors outside the widget tree) at app startup to log and show fallback UI — never a blank/frozen screen or silent crash.
- Override **`ErrorWidget.builder`** in release builds to render a fallback widget instead of the default red error box (keep the default box in debug builds).

## Logging

- **`logger`** package for all logging (`error`/`warning`/`info`/`debug`), replacing `print()`/`debugPrint()`.
- Swap in a no-op `logger` output/filter in release builds so `debug`/`info` never ship to user devices.

## Correlation ID

- Client side of `X-Correlation-Id` applied to every outgoing API request in the HTTP client/interceptor.
