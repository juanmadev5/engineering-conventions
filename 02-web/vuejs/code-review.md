---
tags: [vuejs, code-review]
---

# Code Review — Vue.js

Stack-specific additions to [code-review](../../00-global/code-review.md) and [web-conventions](../web-conventions.md#code-review--web-security).

## Performance

- Unnecessary re-renders/watchers, unbounded lists without pagination/virtualization, heavy work outside a `computed`/memoized boundary.

## Security

- Raw HTML injected via `v-html` from user-controlled data without sanitization; CSRF/CORS misconfiguration where applicable.

## Anti-patterns

- Raw API/persistence types returned straight into components:

```typescript
// Bad
function useCustomer(id: string) {
  return customerApi.fetchCustomer(id);
}

// Good — view model decoupled from API shape
interface CustomerViewModel {
  displayName: string;
  maskedEmail: string;
}

function useCustomer(id: string): Promise<CustomerViewModel> {
  return customerApi.fetchCustomer(id).then(toCustomerViewModel);
}
```

- Enums persisted/transmitted as numeric indices instead of `UPPER_SNAKE_CASE` strings:

```typescript
// Bad
enum OrderStatus { Pending, Paid, Shipped }
localStorage.setItem('order_status', String(order.status));

// Good
enum OrderStatus { Pending = 'PENDING', Paid = 'PAID', Shipped = 'SHIPPED' }
localStorage.setItem('order_status', order.status);
```

## Comment format

- Example stating the fix: *"extract this into a composable"* beats *"this component is doing too much."*
