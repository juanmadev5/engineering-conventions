---
tags: [jetpack-compose, code-review]
---

# Code Review — Jetpack Compose

Stack-specific additions to [code-review](../../00-global/code-review.md).

## Performance

- Unnecessary recompositions, unbounded lists without paging/lazy loading, heavy work off the appropriate coroutine dispatcher.

## Security

On top of [code-review](../../00-global/code-review.md)'s security checklist:

- Sensitive tokens/credentials stored in plain `SharedPreferences` instead of encrypted `DataStore`/`EncryptedSharedPreferences`.
- Insecure network calls — TLS/certificate validation bypass, secrets embedded in request URLs.

## Anti-patterns

- Data-layer entities/DTOs rendered straight in a Composable:

```kotlin
// Bad — raw data-layer model rendered straight in the Composable
@Composable
fun CustomerScreen(customerId: String, dataSource: CustomerDataSource) {
    val customer = dataSource.fetchCustomer(customerId)
    Text(customer.email)
}

// Good — UI state decoupled from the data layer
data class CustomerUiState(val displayName: String, val maskedEmail: String)

@Composable
fun CustomerScreen(uiState: CustomerUiState) {
    Text(uiState.maskedEmail)
}
```

- Enums persisted/transmitted by `.ordinal` instead of `.name`:

```kotlin
// Bad
enum class OrderStatus { PENDING, PAID, SHIPPED }
sharedPreferences.edit { putInt(ORDER_STATUS_KEY, order.status.ordinal) }

// Good
sharedPreferences.edit { putString(ORDER_STATUS_KEY, order.status.name) }
```

## Comment format

- Example stating the fix: *"extract this into a named Composable"* beats *"this composable is too big."*
