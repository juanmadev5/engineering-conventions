---
tags: [flutter, testing]
---

# Testing — Flutter

Stack-specific additions to [testing-principles](../../00-global/testing-principles.md) — read that first; this note only adds Flutter's own libraries, naming format, and mocking mechanics and never contradicts it.

## Stack

- **`flutter_test`** for unit and widget tests, **mocktail** for mocking, **`bloc_test`** for testing Cubit state transitions instead of driving them manually through mocktail alone.
- Run them with `flutter test`.

## Structure — Given-When-Then

- Nested with `group`, the expectation in the innermost `test`:

```dart
group('given a shipped order', () {
  group('when cancelling it', () {
    test('then throws OrderNotCancellableException', () {
      // Given
      const shippedOrder = Order(id: 'ORD-001', status: OrderStatus.shipped);

      // When
      Order act() => shippedOrder.cancel();

      // Then
      expect(act, throwsA(isA<OrderNotCancellableException>()));
    });
  });
});
```

- For Cubit, `bloc_test`'s own `blocTest(...)` already expresses Given-When-Then structurally (`build`/`seed` = Given, `act` = When, `expect` = Then) — use its built-in shape, without the three comment blocks, rather than nesting `group`/`test` manually for state-transition tests.

## Mocking

- Dependencies arrive via constructor/GetIt injection.
- Widget tests use `pumpWidget` with mocked ViewModels (Cubit) provided via `BlocProvider`; the Cubit's state logic has its own unit test.
