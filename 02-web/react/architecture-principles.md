---
tags: [react, architecture]
---

# Architecture Principles — React

## Feature-first

Follows [web architecture](../architecture.md). See the [project structure](react.md#project-structure).

## General principles

- **Dependency direction**: business/domain logic never depends on React, the DOM, or infrastructure details. Infrastructure (HTTP clients, browser storage, third-party SDKs) implements interfaces defined by the feature that needs them, not the other way around.

```typescript
  // Bad — the hook depends on a concrete infrastructure type
  class FetchOrderRepository {
    async getById(id: string): Promise<Order | null> { /* ... */ }
  }

  function useOrder(id: string) {
    const repository = new FetchOrderRepository(); // concrete implementation
    // ...
  }

  // Good — the hook depends on an abstraction it owns; infrastructure implements it
  interface OrderRepository {
    getById(id: string): Promise<Order | null>;
  }

  function useOrder(id: string, repository: OrderRepository) {
    // ...
  }
```

- **Testability drives boundaries**: if a piece of logic can't be unit-tested without spinning up a server or rendering a component, the boundary is probably wrong.

```typescript
  // Bad — the business rule can't be tested without a live data source
  function usePricing(customerId: string) {
    const customer = fetchCustomer(customerId);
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

  const smtpEmailSender: EmailSender = {
    send: async (to, body) => { /* ... */ },
  };

  function useOrderConfirmation(emailSender: EmailSender) {
    // Testable in isolation by passing a fake EmailSender — no real SMTP call
    // needed to verify a confirmation gets sent after an order is placed.
  }
```
