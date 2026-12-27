---
tags: [angular, code-review]
---

# Code Review — Angular

Stack-specific additions to [code-review](../../00-global/code-review.md) and [web-conventions](../web-conventions.md#code-review--web-security).

## Performance

- Unnecessary change detection cycles, unbounded lists without pagination/virtual scrolling, missing `OnPush`/signal-based reactivity where it matters.

## Security

- Unsafe HTML binding: `[innerHTML]` or `bypassSecurityTrust*` used on unsanitized content.

## Anti-patterns

- Raw HTTP response models bound straight into templates:

```typescript
// Bad
@Component({
  selector: 'app-customer',
  template: `<span>{{ customer()?.email }}</span>`,
})
export class CustomerComponent {
  customer = toSignal(this.http.get<CustomerDto>(`/api/customers/${this.id}`));
}

// Good — view model shaped for UI, decoupled from HTTP response
export interface CustomerViewModel {
  displayName: string;
  maskedEmail: string;
}
```

- Enums persisted/transmitted as numeric indices instead of `UPPER_SNAKE_CASE` strings:

```typescript
// Bad
enum OrderStatus { Pending, Paid, Shipped }
localStorage.setItem(ORDER_STATUS_KEY, String(order.status));

// Good
enum OrderStatus { Pending = 'PENDING', Paid = 'PAID', Shipped = 'SHIPPED' }
localStorage.setItem(ORDER_STATUS_KEY, order.status);
```

## Comment format

- Example stating the fix: *"extract this into a shared component"* beats *"this template is too big."*
