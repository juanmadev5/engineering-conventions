---
tags: [flutter, code-review]
---

# Code Review — Flutter

Stack-specific additions to [code-review](../../00-global/code-review.md).

## Performance

- Unnecessary rebuilds, unbounded lists without pagination/lazy loading, heavy work on the UI thread.

## Security

On top of [code-review](../../00-global/code-review.md)'s security checklist:

- Sensitive tokens/credentials stored in plain `SharedPreferences` instead of secure storage.
- Insecure network calls — TLS/certificate validation bypass, secrets embedded in request URLs.

## Anti-patterns

- Data-layer/API models leaking into the widget tree:

```dart
// Bad — raw data-layer model rendered straight in a widget
class CustomerScreen extends StatelessWidget {
  Widget build(BuildContext context) {
    final customer = customerDataSource.fetchCustomer(id);
    return Text(customer.email);
  }
}

// Good — UI-shaped model decoupled from data layer
class CustomerViewModel {
  final String displayName;
  final String maskedEmail;
  CustomerViewModel({required this.displayName, required this.maskedEmail});
}
```

- Enums persisted/transmitted by `.index` instead of `.name`:

```dart
// Bad
enum OrderStatus { pending, paid, shipped }
prefs.setInt('order_status', order.status.index);

// Good
prefs.setString('order_status', order.status.name);
```

## Comment format

- Example stating the fix: *"extract this into a named widget"* beats *"this build method is too big."*
