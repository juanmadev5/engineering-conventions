---
tags: [react, code-review]
---

# Code Review — React

Stack-specific additions to [code-review](../../00-global/code-review.md) and [web-conventions](../web-conventions.md#code-review--web-security).

## Performance

- Unnecessary re-renders, missing memoization on expensive computations, unpaginated large payloads.

## Security

- Unescaped user content rendered via `dangerouslySetInnerHTML`, or untrusted URLs passed straight into `href`/`src`.

## Anti-patterns

- Raw API/persistence shapes rendered straight in components:

```typescript
// Bad
function CustomerScreen({ id }: { id: string }) {
  const customer = useCustomerRecord(id);
  return <p>{customer.email_address}</p>;
}

// Good — view model decoupled from API response shape
interface CustomerViewModel {
  displayName: string;
  maskedEmail: string;
}

function CustomerScreen({ customer }: { customer: CustomerViewModel }) {
  return <p>{customer.maskedEmail}</p>;
}
```

- Enums persisted/transmitted as numeric indices instead of `UPPER_SNAKE_CASE` strings:

```typescript
// Bad
enum OrderStatus { Pending, Paid, Shipped }
localStorage.setItem(ORDER_STATUS_KEY, String(order.status));

// Good
enum OrderStatus { Pending = "PENDING", Paid = "PAID", Shipped = "SHIPPED" }
localStorage.setItem(ORDER_STATUS_KEY, order.status);
```

## Comment format

- Example stating the fix: *"extract this into a custom hook"* beats *"this component is too big."*
