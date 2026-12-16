---
tags: [vuejs, architecture]
---

# Architecture Principles — Vue.js

## Feature-first

Follows [web architecture](../architecture.md). See the [project structure](vuejs.md#project-structure).

## General principles

- **Dependency direction**: business/domain logic never depends on Vue components, browser APIs, or infrastructure details. Infrastructure (HTTP clients, storage SDKs) implements interfaces defined by the feature that needs them, not the other way around.
  
```typescript
  // Bad — domain logic depends on a concrete infrastructure implementation
  function useOrder() {
    const repository = new HttpOrderRepository(); // concrete, fetch-based implementation
    return { getOrder: (id: string) => repository.getById(id) };
  }

  // Good — domain logic depends on an abstraction it owns; infrastructure implements it
  interface OrderRepository {
    getById(id: string): Promise<Order | null>;
  }

  function useOrder(repository: OrderRepository) {
    return { getOrder: (id: string) => repository.getById(id) };
  }
  
```

- **Testability drives boundaries**: if a piece of logic can't be unit-tested without spinning up a server or mounting a component, the boundary is probably wrong.

```typescript
  // Bad — the business rule can't be tested without a live data source
  function useCustomerPricing(customerId: string) {
    const customer = fetchCustomer(customerId); // hits a live API
    return customer.isVip ? customer.basePrice * 0.9 : customer.basePrice;
  }

  // Good — the rule is pure and testable in isolation; data access is separate
  function calculateFinalPrice(isVip: boolean, basePrice: number): number {
    return isVip ? basePrice * 0.9 : basePrice;
  }
```

- **Always depend on an interface, from the first implementation — testability alone justifies it.** Don't wait for a second real implementation before introducing the abstraction; needing to substitute a test double when unit-testing a consumer is reason enough on its own. No carve-out for "it's simple" or "there's only one implementation today."
  
```typescript
  interface EmailSender {
    send(to: string, body: string): Promise<void>;
  }

  class SmtpEmailSender implements EmailSender {
    async send(to: string, body: string): Promise<void> { /* ... */ }
  }

  class OrderConfirmationHandler {
    constructor(private emailSender: EmailSender) {}
    // Testable in isolation with a fake EmailSender — no real SMTP call needed
    // to verify a confirmation gets sent after an order is placed.
  }
  
```
