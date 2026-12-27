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

// Good — UI-shaped Cubit state decoupled from data layer
class CustomerLoaded extends CustomerState {
  final String displayName;
  final String maskedEmail;
  const CustomerLoaded({required this.displayName, required this.maskedEmail});
}
```

- Enums persisted/transmitted by `.index` or `.name` instead of their `code` ([Enums](flutter.md#conventions--coding-standards)):

```dart
// Bad
prefs.setInt(orderStatusKey, order.status.index);

// Good
prefs.setString(orderStatusKey, order.status.code);
```

## Comment format

- Example stating the fix: *"extract this into a named widget"* beats *"this build method is too big."*
