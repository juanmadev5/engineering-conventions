---
tags: [angular, architecture]
---

# Architecture Principles — Angular

## Feature-first

Follows [web architecture](../architecture.md). See the [project structure](angular.md#project-structure).

## General principles

- **Dependency direction**: business/domain logic never depends on Angular, the DOM, or infrastructure details. Infrastructure (HTTP clients, storage, browser APIs) implements interfaces defined by the feature that needs them, not the other way around.
  
```typescript
  // Bad — domain depends on a concrete infrastructure type
  @Injectable()
  export class OrderService {
    constructor(private repository: HttpOrderRepository) {} // concrete implementation
  }

  // Good — domain depends on an abstraction it owns; infrastructure implements it
  export abstract class OrderRepository {
    abstract getById(id: string): Observable<Order | null>;
  }

  @Injectable()
  export class OrderService {
    constructor(private repository: OrderRepository) {}
  }
```

- **Testability drives boundaries**: if a piece of logic can't be unit-tested without spinning up a database, an HTTP server, or the component tree, the boundary is probably wrong.

```typescript
  // Bad — the business rule can't be tested without a live data source
  @Injectable()
  export class PricingService {
    constructor(private dataSource: CustomerDataSource) {}

    calculateFinalPrice(customerId: string): Observable<number> {
      return this.dataSource
        .fetchCustomer(customerId)
        .pipe(map((customer) => (customer.isVip ? customer.basePrice * 0.9 : customer.basePrice)));
    }
  }

  // Good — the rule is pure and testable in isolation; data access is separate
  export function calculateFinalPrice(isVip: boolean, basePrice: number): number {
    return isVip ? basePrice * 0.9 : basePrice;
  }
```

- **Always depend on an abstraction, from the first implementation — testability alone justifies it.** Don't wait for a second real implementation before introducing it; needing to substitute a test double when unit-testing a consumer is reason enough on its own. No carve-out for "it's simple" or "there's only one implementation today."

```typescript
  export abstract class EmailSender {
    abstract send(to: string, body: string): Promise<void>;
  }

  @Injectable()
  export class SmtpEmailSender implements EmailSender {
    async send(to: string, body: string): Promise<void> { /* ... */ }
  }

  @Injectable()
  export class OrderConfirmationHandler {
    constructor(private emailSender: EmailSender) {}
    // Testable in isolation with a fake EmailSender — no real SMTP call needed
    // to verify a confirmation gets sent after an order is placed.
  }
```
